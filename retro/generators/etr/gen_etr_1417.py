#!/usr/bin/env python3
"""Extend retro/facts/ETR.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2013 sheet (gen_etr.py, gen_etr_1013.py; retro/README.md, "ETR", "ETR 2010-2013", "ETR 2014-2017"): every raw
figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own
filing, and a verbatim checklist written. Run (the downloads, CIK 65984):

    python3 retro/tools/edgar.py index 65984 <dir>
    python3 retro/tools/edgar.py fetch 65984 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    for m in 2015-11 2016-11 2017-11; do python3 retro/tools/edgar.py fetch 65984 <dir> --from $m-01 --to $m-30 --forms 10-Q; done
    python3 -I retro/generators/etr/gen_etr_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/ETR.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_etr_1417.json

--facts-in is the 2008-2013 sheet (default: retro/facts/ETR.json, which must then hold no fact published in 2014 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2013-FY2016 10-Ks, each the ten fiscal years to the
latest one; a year a new 10-K no longer reports is carried from the FY2012 vintage, as published there); the sixteen earnings releases of
Q4 2013 to Q3 2017 (each a print, the Q4 ones with their full year until the 10-K); every EPS guide of the range with its basis; the $0.85,
$0.87 and $0.89 dividends (the third-quarter 10-Qs, the first filings read that state them); the 2015 and 2016 tax-item tests; and, for
every vintage, the reading of each live theme on the 10-K's own words. Extending it (2018 on): a gen_etr_1821.py that reads this sheet,
asserts every fact to 2017 unchanged and appends (the same pattern).
"""
import argparse
import copy
import datetime as dt
import glob
import html
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/etr -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/ETR.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ETR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_etr_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2014 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT_ID = max(int(k[2:]) for k in SOURCES) + 1          # ET74 on (ET1-ET73 in the 2008-2013 sheet)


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
TENK = {2013: "0000065984-14-000065", 2014: "0000065984-15-000102", 2015: "0000065984-16-000436", 2016: "0000065984-17-000067"}
TK, TENK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__etr-*.rows.txt")
    TENK_ID[fy] = source(acc, p, f"Entergy Corporation FY{fy} Form 10-K",
                         f"FY{fy} annual report (combined filing with the System's utility operating companies): Entergy Corporation's "
                         f"selected financial data, consolidated statements of income and cash flows, segment information, Items 1, 1A "
                         f"and 5")
    TK[fy] = p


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
    """Entergy Corporation's consolidated statements of income (of operations from the FY2015 10-K): {year: {rev_k, opinc_k, pretax_k,
    tax_k, shares_dil}}."""
    p = TK[fy]
    yrs = [fy, fy - 1, fy - 2]
    s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] in ("CONSOLIDATED STATEMENTS OF INCOME", "CONSOLIDATED INCOME STATEMENTS",
                                     "CONSOLIDATED STATEMENTS OF OPERATIONS"))
    hdr = next(i for i in range(s, s + 6) if lines(p)[i].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
    CHECK.setdefault(p, []).append(lines(p)[hdr])
    rev = row(p, "TOTAL", hdr, 3)
    opi = row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], s, 3)
    pti = row(p, ["INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], s, 3)
    tax = row(p, ["Income taxes", "Income taxes (benefit)"], s, 3)
    sh = row(p, "Diluted average number of common shares outstanding", s, 3)
    return {y: {"rev_k": rev[k], "opinc_k": opi[k], "pretax_k": pti[k], "tax_k": tax[k], "shares_dil": sh[k]} for k, y in enumerate(yrs)}


def en_price(fy):
    """The merchant nuclear fleet's average revenue per MWh as the 10-K's MD&A prints it under 'Entergy Wholesale Commodities Nuclear
    Fleet' (the row above it covers every EWC plant, non-nuclear ones included), {year: $}, with the row's own label."""
    p = TK[fy]
    L = lines(p)
    fleet = [i for i, x in enumerate(L) if x == "Entergy Wholesale Commodities Nuclear Fleet"]
    i0 = fleet[0]
    i = next(k for k in range(i0, i0 + 12) if "revenue per MWh |" in L[k] or "price per MWh |" in L[k])
    hdr = next(L[k] for k in range(i - 1, i - 12, -1) if re.fullmatch(r"\d{4} \| \d{4}", L[k]))
    yrs = [int(c) for c in hdr.split(" | ")]
    lab = L[i].split(" |")[0]
    vals = row(p, lab, i, 2)
    CHECK.setdefault(p, []).append(hdr)
    return dict(zip(yrs, vals)), lab


def segments(fy):
    """Operating revenues by segment {year: (utility, merchant, consolidated)}: the business segment note (Utility, Entergy Wholesale
    Commodities, All Other, Eliminations, Consolidated)."""
    p = TK[fy]
    L = lines(p)
    out = {}
    for y in (fy, fy - 1):
        k = next(i for i, x in enumerate(L) if x.replace(" ", "") ==
                 f"{y}|Utility|EntergyWholesaleCommodities*|AllOther|Eliminations|Consolidated")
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
    """The consolidated column (the last) of the release's 'Consolidating Income Statement' for `period`: revenue, operating income,
    pre-tax income, income taxes (thousands), diluted EPS, diluted shares, and each business's diluted EPS under the column header."""
    L = lines(p)
    i = next(k for k in range(len(L) - 1) if L[k] == "Consolidating Income Statement" and L[k + 1] == period)
    CHECK.setdefault(p, []).append(period)
    j = next(k for k in range(i + 2, len(L)) if L[k].startswith(("Consolidating Income Statement", "Consolidating Balance Sheet",
                                                                   "Entergy Corporation", "*Totals may not foot")))
    blk = L[i:j]
    hdr = next(x for x in blk if x.startswith("Utility |"))
    names = [c.strip() for c in hdr.split("|")]
    assert names[-1] == "Consolidated" and len(names) == 4, (p, period, names)
    CHECK.setdefault(p, []).append(hdr)
    rev = last(row(p, "Total", i, stop=j))
    opi = last(row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], i, stop=j))
    pti = last(row(p, ["BEFORE INCOME TAXES", "INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], i, stop=j))
    tax = last(row(p, ["Income taxes", "Income taxes (benefit)"], i, stop=j))
    dil = [x for x in blk if x.startswith("DILUTED |")]
    per = [num(c) for c in dil[0].split("|")[1:]]
    assert len(per) == 4, (p, period, dil[0])
    sh = [num(x.split("|")[1]) for x in dil if len(x.split("|")) == 2]
    assert len(sh) == 1, (p, period, dil)
    CHECK.setdefault(p, []).extend([dil[0], [x for x in dil if len(x.split("|")) == 2][0]])
    biz = dict(zip(names[:3], per[:3]))
    assert abs(sum(per[:3]) - per[3]) < 0.025, (p, period, per)
    return {"rev_k": rev, "opinc_k": opi, "pretax_k": pti, "tax_k": tax, "eps_cont": per[3], "shares": sh[0], "biz": biz}


def html_cells(p, label, nth):
    """A table row of the release's HTML whose first cell is `label`, every cell kept (the row conversion drops empty cells, so a row with
    a blank zero cell loses its column positions): the `nth` such row after the special items appendix's heading."""
    t = open(p.replace(".rows.txt", ".htm"), encoding="utf-8", errors="replace").read()
    a = [m.start() for m in re.finditer(r"Special Items(?:\s|&#160;|&nbsp;)+(?:by(?:\s|&#160;|&nbsp;)+Driver(?:\s|&#160;|&nbsp;)+)?\(shown", t)][0]
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t[a:], re.S | re.I):
        cells = [norm(html.unescape(re.sub(r"<[^>]+>", " ", c))) for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S | re.I)]
        cells = [c for k, c in enumerate(cells) if k == 0 or c not in ("$", ")", "%")]
        if cells and norm(cells[0]) == label:
            out.append(cells)
    return out[nth]


def special_items(p):
    """The special items appendix, per share: [(name, [quarter, year-ago quarter, change(, year to date, year-ago year to date, change)])].
    From the Q4 2016 release the appendix prints a $ block first and the per-share block second; before, the per-share block comes first.
    A row whose blank cells the row conversion dropped is read by position from the HTML (its non-blank cells asserted equal)."""
    L = lines(p)
    i = [k for k, x in enumerate(L) if re.match(r"Appendix [AB]-[23]: Special Items (by Driver )?\(shown as positive", x)][0]
    hdr = next(k for k in range(i, i + 12) if re.match(r"20\d\d \| 20\d\d \| Change", L[k]))
    ncol = len(L[hdr].split("|"))
    s = next(k for k in range(i, i + 40) if L[k].startswith(("(Per share in U.S. $)", "(After-tax, per share in $)")))
    end = next(k for k in range(s + 1, len(L)) if L[k].startswith(("(U.S. $ in millions)", "Appendix A-4", "Totals may not foot",
                                                                  "Calculations may differ")))
    out, seen = [], {}
    pend = ""
    for k in range(s + 1, end):
        x = L[k]
        if "|" not in x:
            pend = x if x not in ("Utility", "EWC", "Entergy Wholesale Commodities", "Parent & Other", "Fourth Quarter", "Third Quarter",
                                  "Second Quarter", "First Quarter") else ""
            continue
        c = [y.strip() for y in x.split("|")]
        name = norm(f"{pend} {c[0]}") if pend and c[0][:1].islower() else c[0]
        pend = ""
        if name.startswith(("Total", "20", "(Per share", "Consolidated Special", "Subtotal", "Income tax effect")) or \
                name in ("Fourth Quarter", "Third Quarter", "Second Quarter", "First Quarter", "Parent & Other"):
            continue
        v = [num(y) for y in c[1:]]
        if len(v) != ncol:                       # blank cells dropped: read the row's cells by position from the HTML
            n = seen.get(name, 0)
            hc = html_cells(p, name, n + (1 if L[s].startswith("(After-tax") and "(Pre-tax" in " ".join(L[i:s]) else 0))
            hv = [num(y) if y else 0.0 for y in hc[1:]]
            assert len(hv) == ncol and [y for y in hv if y] == [y for y in v if y], (p, name, hv, v)
            v = hv
        seen[name] = seen.get(name, 0) + 1
        if any(v):
            out.append((re.sub(r"\s*\([a-z]{1,2}\)$", "", name), v))
            CHECK.setdefault(p, []).append(x)
    return out


# every special item of the range is a one-off: the costs of a listed decision (to close or sell a merchant plant, the impairments and
# the severance, retention and expensed capital that follow it), an impairment, a gain or tax effect of a sale, a litigation award for
# earlier years, a pending transaction's costs or a listed program (retro/README.md, "ETR 2014-2017"); none is a business's own results
RECURRING = {"Non-utility nuclear spin-off dis-synergies": "the spin-off dis-synergies, operating expenses incurred at Entergy Nuclear in "
                                                          "every quarter (the 2008-2009 reading)"}
ONE_OFF_WHY = {"Transmission business spin-merge expenses": "the costs of the proposed spin-off and merger of the transmission business "
                                                            "with ITC (a terminated transaction's costs)",
               "VY asset impairments / related charges": "the Vermont Yankee impairments and related charges",
               "HCM implementation expenses": "the implementation of the human capital management program (a listed restructuring)",
               "Decision to close VY": "the costs of the decision to close Vermont Yankee (a listed decision's exit costs)",
               "Pilgrim/FitzPatrick asset impairments and related write-offs": "the Pilgrim and FitzPatrick impairments and write-offs",
               "Decisions to close VY, FitzPatrick and Pilgrim": "the costs of the decisions to close Vermont Yankee, FitzPatrick and "
                                                                 "Pilgrim (listed decisions' impairments and exit costs)",
               "Palisades asset impairment and related write-offs": "the Palisades impairment and write-offs",
               "Top Deer investment impairment": "the impairment of the Top Deer wind investment",
               "Gain on the sale of RISEC": "the gain on the sale of the Rhode Island State Energy Center (a sale)",
               "DOE litigation awards for VY and FitzPatrick": "the DOE spent fuel litigation awards for earlier years' costs",
               "Decisions to close VY and Pilgrim and decision to sell or close FitzPatrick": "the costs of the decisions to close or sell "
                                                                                              "the merchant nuclear plants",
               "EWC Nuclear plant impairments and costs associated with decisions to close or sell plants":
                   "the merchant nuclear plants' impairments and the costs of the decisions to close or sell them",
               "Items associated with decisions to close or sell EWC nuclear plants":
                   "the impairments and costs that follow the decisions to close or sell the merchant nuclear plants",
               "DOE litigation awards": "the DOE spent fuel litigation awards for earlier years' costs",
               "Gain on the sale of FitzPatrick": "the gain on the sale of FitzPatrick (a sale)",
               "Income tax benefit resulting from FitzPatrick transaction": "the income tax benefit of the FitzPatrick sale (a sale)"}


def recurring(name, pub):
    if name in RECURRING:
        return RECURRING[name]
    assert name in ONE_OFF_WHY, ("a special item the generator has no reading for", name)
    return None


Q_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
# (quarter, accession, exhibit, next print)
RELEASES = [((2013, 4), "0000065984-14-000053", "EX-99.1__a00214991.rows.txt", "Q1 2014 print (late April)"),
            ((2014, 1), "0000065984-14-000139", "EX-99.1__a02414991.rows.txt", "Q2 2014 print (late July or early August)"),
            ((2014, 2), "0000065984-14-000225", "EX-99.1__a05314991.rows.txt", "Q3 2014 print (late October or early November)"),
            ((2014, 3), "0000065984-14-000253", "EX-99.1__a06014991.rows.txt", "Q4 2014 print (late January or early February)"),
            ((2014, 4), "0000065984-15-000089", "EX-99.1__a00315991.rows.txt", "Q1 2015 print (late April)"),
            ((2015, 1), "0000065984-15-000141", "EX-99.1__a01515991.rows.txt", "Q2 2015 print (late July or early August)"),
            ((2015, 2), "0000065984-15-000232", "EX-99.1__a05015991.rows.txt", "Q3 2015 print (late October or early November)"),
            ((2015, 3), "0000065984-15-000306", "EX-99.1__a06715991.rows.txt", "Q4 2015 print (February)"),
            ((2015, 4), "0000065984-16-000426", "EX-99.1__a00716991.rows.txt", "Q1 2016 print (late April)"),
            ((2016, 1), "0000065984-16-000533", "EX-99.1__a04216991.rows.txt", "Q2 2016 print (late July or early August)"),
            ((2016, 2), "0000065984-16-000618", "EX-99.1__a07216991.rows.txt", "Q3 2016 print (late October or early November)"),
            ((2016, 3), "0000065984-16-000713", "EX-99.1__a10616991a.rows.txt", "Q4 2016 print (February)"),
            ((2016, 4), "0000065984-17-000058", "EX-99.1__a00617991.rows.txt", "Q1 2017 print (late April)"),
            ((2017, 1), "0000065984-17-000105", "EX-99__a01717991.rows.txt", "Q2 2017 print (late July or early August)"),
            ((2017, 2), "0000065984-17-000170", "EX-99.1__a03817991.rows.txt", "Q3 2017 print (late October or early November)"),
            ((2017, 3), "0000065984-17-000210", "EX-99.1__a04317991.rows.txt", "Q4 2017 print (February)")]
REL_ID, REL_P = {}, {}
for (fy, q), acc, ex, nxt in RELEASES:
    p = path(acc, ex)
    REL_P[acc] = p
    REL_ID[acc] = source(acc, p, f"Entergy Q{q} {fy} earnings release (8-K, Items 2.02 and 7.01, exhibit 99" + ("" if ex.startswith("EX-99__")
                         else ".1") + ")",
                         f"Q{q} {fy}: the consolidating income statements, the as-reported and operational earnings, the special items "
                         f"appendix, the Utility's GWh billed and the merchant nuclear fleet's average revenue per MWh")

AR_LAB = ["Consolidated As-Reported Earnings", "Consolidated As-Reported Earnings (Loss)", "Consolidated as-reported earnings"]
OP_LAB = ["Consolidated Operational Earnings", "Consolidated operational earnings"]


def eps_rows(p):
    """The consolidated as-reported and operational EPS rows (quarter, year-ago quarter, change[, year to date, year-ago, change]): Table
    2's consolidated rows where printed, else the summary table's per-share block (the Q2 and Q3 2017 releases)."""
    L = lines(p)
    if any(x.split(" |")[0] in AR_LAB for x in L):
        return row(p, AR_LAB, 0), row(p, OP_LAB, 0)
    k = next(i for i, x in enumerate(L) if x.startswith("(After-tax, per share in $)"))
    return row(p, "As-reported earnings", k), row(p, "Operational earnings (non-GAAP)", k)


def nuclear_price(p):
    """The merchant nuclear fleet's average revenue per MWh: the first row under 'EWC Nuclear Fleet' whose label names a revenue per MWh
    (the row above it covers every EWC plant). Its label changes with the releases: 'Average realized revenue per MWh' to Q4 2014,
    'As-reported average total revenue per MWh' from Q1 2015, 'Average energy/capacity revenue per MWh' from Q1 2017; each print reads its
    quarter against the year-ago column its own release prints."""
    L = lines(p)
    i0 = [k for k, x in enumerate(L) if x == "EWC Nuclear Fleet"][0]
    k = next(k for k in range(i0, i0 + 14) if re.search(r"revenue per MWh( \([a-z]{1,2}\))? \| \$", L[k]))
    x = L[k]
    CHECK.setdefault(p, []).append(x)
    v = [num(c) for c in x.split("|")[1:] if c.strip()]
    lab = re.sub(r" \([a-z]{1,2}\)$", "", x.split(" |")[0])
    return v, "Entergy Wholesale Commodities' nuclear fleet " + lab[0].lower() + lab[1:]


PRINTS = []
for (fy, q), acc, ex, nxt in RELEASES:
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    label = f"Q{q} {fy}"
    cur = stmt(p, f"Three Months Ended {Q_END[q]}, {fy}")
    ago = stmt(p, f"Three Months Ended {Q_END[q]}, {fy - 1}")
    ar, op = eps_rows(p)
    biz = [(n, cur["biz"][n], ago["biz"][n]) for n in cur["biz"]]
    assert set(cur["biz"]) == set(ago["biz"]), label
    gwh = row(p, ["Total Retail Sales", "Total retail sales"], 0)
    prc, plabel = nuclear_price(p)
    sp = special_items(p)
    rec = sorted({n for n, v in sp if recurring(n, pub) and (v[0] or v[1])})
    one = sorted({n for n, v in sp if not recurring(n, pub) and (v[0] or v[1])})
    operational = not rec
    eps_q, eps_p = (op[0], op[1]) if operational else (cur["eps_cont"], ago["eps_cont"])
    assert ar[0] == cur["eps_cont"] and ar[1] == ago["eps_cont"], (label, ar, cur["eps_cont"], ago["eps_cont"])
    assert abs(round(ar[0] - sum(v[0] for _, v in sp), 2) - op[0]) < 0.025, (label, "special items do not bridge", ar, op, sp)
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
              pr["special_items"], biz, plabel, prc)


# ── each year's operational EPS from the Q4 releases of the range, with that year's special items ────────────────────────────────────
OPER = {}          # year -> [{release_fy, value, items, recurring, source, published}]
for (fy, q), acc, ex, _ in RELEASES:
    if q != 4:
        continue
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    a, v = eps_rows(p)
    sp = special_items(p)
    for yy, k in ((fy, 3), (fy - 1, 4)):
        its = [n for n, s in sp if s[k]]
        assert abs(round(a[k] - sum(s[k] for _, s in sp), 2) - v[k]) < 0.025, (yy, "special items do not bridge")
        OPER.setdefault(yy, []).append({"release_fy": fy, "value": v[k], "as_reported": a[k], "items": its,
                                        "recurring": sorted({n for n in its if recurring(n, pub)}), "source": sid, "published": pub,
                                        "why": [recurring(n, pub) or ONE_OFF_WHY[n] for n in its]})
if os.environ.get("ETR_DEBUG"):
    for yy in sorted(OPER):
        print("OPER", yy, OPER[yy])


# ── the tax items the company keeps in both bases (the 2011 reading): the mirror of the AAPL FY2002 test on each year's stated figures ──
p15 = REL_P[RELEASES[8][1]]                 # the Q4 2015 release: Appendix C-1, Utility, Parent & Other's tax items for the year
TAX15 = row(p15, "Tax Items, net of customer sharing", 0, 6)[3]
p16 = REL_P[RELEASES[12][1]]                # the Q4 2016 release: Appendix C-1
TAX16_UPO = row(p16, "UP&O tax items, net of customer sharing", 0, 6)[3]
p16q2 = REL_P[RELEASES[10][1]]              # the Q2 2016 release: the quarter's tax items by business
TAX16_Q2 = row(p16q2, "Income Taxes, Net of Sharing", 0, 3)
assert TAX15 == 1.70 and TAX16_UPO == 0.66 and TAX16_Q2 == [0.68, 1.33, 2.01], (TAX15, TAX16_UPO, TAX16_Q2)
OP15 = [o for o in OPER[2015] if o["release_fy"] == 2015][0]["value"]
OP16 = [o for o in OPER[2016] if o["release_fy"] == 2016][0]["value"]
T16 = round(TAX16_UPO + TAX16_Q2[1], 2)
assert TAX15 < (OP15 - TAX15) / 2 and T16 < (OP16 - T16) / 2
TAX_TESTS = {
    "2015": {"tax_items_per_share": TAX15, "operational": OP15, "source": REL_ID[RELEASES[8][1]],
             "note": (f"2015 kept at the operational ${OP15:.2f}: its income tax items (the ELL business combination's, net of the customer "
                      f"sharing) are not special items (they are in both bases, the 2011 reading); the Q4 2015 release's Appendix C-1 puts "
                      f"Utility, Parent & Other's tax items, net of customer sharing, at ${TAX15:.2f} a share for the year, under half of the "
                      f"${OP15 - TAX15:.2f} without them (${(OP15 - TAX15) / 2:.2f}), so the mirror of the AAPL FY2002 test is not met; EWC's "
                      f"tax items of the year are not stated as a per-share figure ({REL_ID[RELEASES[8][1]]})")},
    "2016": {"tax_items_per_share": T16, "operational": OP16,
             "sources": [REL_ID[RELEASES[12][1]], REL_ID[RELEASES[10][1]]],
             "note": (f"2016 kept at the operational ${OP16:.2f}: its income tax items are not special items (in both bases); Utility, "
                      f"Parent & Other's ${TAX16_UPO:.2f} for the year (the Q4 2016 release's Appendix C-1) and EWC's ${TAX16_Q2[1]:.2f} of "
                      f"the second quarter (the Q2 2016 release's 'Income Taxes, Net of Sharing' row), ${T16:.2f} in all, are under half of "
                      f"the ${OP16 - T16:.2f} without them (${(OP16 - T16) / 2:.2f}), so the mirror of the AAPL FY2002 test is not met "
                      f"({REL_ID[RELEASES[12][1]]}, {REL_ID[RELEASES[10][1]]})")}}


# ── the history vintages: the FY2013-FY2016 10-Ks ────────────────────────────────────────────────────────────────────────────────────
V12 = old["history_vintages"][-1]
assert V12["fy_label"] == "FY12", "the last 2008-2013 vintage must be the FY2012 10-K"
OLD_10K = {f"ET{i}" for i in range(1, 13)} | {"ET34", "ET35", "ET36", "ET37"}     # the FY1997-FY2012 10-Ks of the 2008-2013 sheet
assert all(old["sources"][s]["title"].endswith(("Form 10-K", "Form 10-K405")) for s in OLD_10K if s in old["sources"]), "OLD_10K must name 10-Ks"


def latest(d, y, by, field=None):
    """The latest new 10-K public by `by` whose table `d` reports year y."""
    for fy in sorted(d, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in d[fy] and (field is None or d[fy][y][field] is not None):
            return fy
    return None


def eps_year(y, by):
    """A year's EPS on the vintage's date (the 2008-2013 rule): the company's operational EPS from the latest Q4 release public by then
    that prints it, where every special item of the year is a one-off; GAAP diluted EPS from the latest 10-K reporting it otherwise. A
    year the new filings do not print is carried from the FY2012 vintage, as published there. Returns (value, source, note)."""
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
                            f"{', '.join(o['recurring'])}")
    src = V12["eps_sources"][str(y)]
    if src in OLD_10K and g_fy:            # a GAAP year of the 2008-2013 sheet: from the latest 10-K reporting it
        gaap = SEL[g_fy][y]["eps"]
        assert gaap == V12["eps_normalized"][str(y)], (y, gaap, "a GAAP year restated: decide its reading first")
        return gaap, TENK_ID[g_fy], f"{y} ${gaap:.2f} GAAP ({TENK_ID[g_fy]}; as in the FY2012 vintage, {src})"
    return V12["eps_normalized"][str(y)], src, f"{y} ${V12['eps_normalized'][str(y)]:.2f} as in the FY2012 vintage ({src})"


def why_sentence(p, starts):
    for s in starts:
        if s in norm(" ".join(lines(p))):
            return sent(p, s)
    raise AssertionError((p, starts))


TAXONOMY = json.load(open(os.path.join(REPO, "retro", "taxonomy_eras.json"), encoding="utf-8"))["themes"]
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
                                        (V12["revenue_usd_b"][str(y)], V12["revenue_sources"][str(y)]))
        s_fy = latest(STM, y, by)
        sh[str(y)], sh_src[str(y)] = ((round(STM[s_fy][y]["shares_dil"] / 1e6, 1), TENK_ID[s_fy]) if s_fy else
                                      (V12["diluted_shares_m"][str(y)], V12["shares_sources"][str(y)]))
    st, st0 = STM[V][V], STM[V][V - 1]
    cf = cashflow(V)
    seg, (n1, n2) = segments(V)
    u, n, c = seg[V]
    u0, n0, c0 = seg[V - 1]
    sel_v = SEL[V]
    price, price_lab = PRICE[V]
    div_sent, div_q = {
        2013: ("Quarterly dividends of $0.83 per share were paid in 2013 and 2012.", 0.83),
        2014: ("Quarterly dividends of $0.83 per share were paid in 2014 and 2013.", 0.83),
        2015: ("In fourth quarter 2015, dividends of $0.85 per share were paid.", 0.85),
        2016: ("In fourth quarter 2016, dividends of $0.87 per share were paid.", 0.87)}[V]
    for w in ("cloud", "e-commerce", "ecommerce", "streaming", "coal reserves", "gas reserves", "oil reserves", "oil and gas reserves",
              "lignite reserves", "mineral reserves"):
        absent(p, w)
    seg_sent = why_sentence(p, ["Entergy operates primarily through two business segments:"])
    weather = why_sentence(p, ["The effects of weather and economic conditions"])
    price_risk = quote(p, "Entergy Wholesale Commodities nuclear power plants are exposed to price risk.")
    rggi = next(quote(p, s) for s in ("changes in Federal and state energy and environmental laws and regulations and other initiatives, "
                                      "including but not limited to, the price impacts of proposed emission controls such as the Regional "
                                      "Greenhouse Gas Initiative (RGGI);",
                                      "changes in Federal and state energy and environmental laws and regulations and other initiatives, "
                                      "such as the Regional Greenhouse Gas Initiative, including but not limited to, the price impacts of "
                                      "proposed emission controls;") if norm(s) in norm(" ".join(lines(p))))
    cyc = sent(p, "Some of these factors are inherently cyclical or temporary in nature")
    co2 = sent(p, "By virtue of its proportionally large investment in low-emitting gas-fired and nuclear generation technologies")
    why = (f"{COMPANY}: '{seg_sent}'; among its risk factors, '{weather}' and '{price_risk}', and among the factors in its markets "
           f"'{rggi}' (its own FY{V} 10-K, whose one use of 'cyclical' is about weather and economic conditions: '{cyc}'; read as not "
           f"calling the business cyclical, so DURABLE stands)")
    theme_reads = {
        "CLOUD": f"the FY{V} 10-K does not contain the word 'cloud' (asserted)",
        "ECOMMERCE": f"the FY{V} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted)",
        "STREAMING": f"the FY{V} 10-K does not contain the word 'streaming' (asserted)",
        "ENERGY_TRANSITION": (f"the FY{V} 10-K names no oil, gas, coal or lignite reserves of Entergy's own and no refinery of its own "
                              f"('coal reserves', 'gas reserves', 'oil reserves' and 'lignite reserves' are absent, asserted): it burns gas "
                              f"and coal in its plants and says '{co2}' (text only), so a scope of stranded reserves and refining does not "
                              f"name it")}
    assert set(theme_reads) | {"OFFSHORE"} >= {k for k, t in TAXONOMY.items() if t["live_from"] <= CUT}, "a live theme without a reading"
    fcf = (cf["ocf"] + cf["capex"] + cf["afudc"] + cf["fuel"]) / 1e6
    vin = {
        "published": by, "sources": sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()}, key=lambda x: int(x[2:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": ("the Utility (regulated electric utilities in Arkansas, Louisiana, Mississippi, Texas and New Orleans) and "
                          "Entergy Wholesale Commodities (the merchant nuclear plants of the Northeast and Michigan and interests in "
                          "non-nuclear plants)"),
        "fy_label": f"FY{V % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
        "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {},
        "normalization": ("EPS: the company's operational EPS where every special item of the year is a one-off, GAAP diluted EPS "
                          "(from continuing operations where reported) otherwise, each year from the latest filing public by the vintage "
                          "that reports it; a year the vintage's filings no longer print is carried from the FY2012 vintage: "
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
        "price_label": "Entergy Wholesale Commodities' nuclear fleet " + price_lab[0].lower() + price_lab[1:],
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
        "groups_basis": (f"FY{V % 100:02d} operating revenues by segment ({sid}, the business segment note; Parent & Other the "
                         f"consolidated total less the two segments)"),
        "margin_signal_name": "Operating margin change",
        "why": why,
        "theme_note": theme_reads["CLOUD"],
        "theme_reads": theme_reads,
        "raw": {"opinc_k": st["opinc_k"], "rev_k": st["rev_k"], "pretax_k": st["pretax_k"], "tax_k": st["tax_k"],
                "rev_prior_k": sel_v[V - 1]["rev_k"], "gwh": [sel_v[V - 1]["gwh"], sel_v[V]["gwh"]], "price": [price[V - 1], price[V]],
                "cashflow": cf, "segments": {str(k): list(v) for k, v in seg.items()}}}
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
    t, t0 = stmt(p, f"Year to Date December 31, {y}"), stmt(p, f"Year to Date December 31, {y - 1}")
    gwh = row(p, ["Total Retail Sales", "Total retail sales"], 0)
    prc, plab = nuclear_price(p)
    o = [x for x in OPER[y] if x["release_fy"] == y][0]
    assert t["eps_cont"] == o["as_reported"], y
    assert not o["recurring"]
    its = "; ".join(f"{n} ({w})" for n, w in dict.fromkeys(zip(o["items"], o["why"]))) or "none"
    e, enote = o["value"], (f"FY{y % 100:02d} ${o['value']:.2f} operational from the Q4 {y} release ({pr['source']}): its special items "
                            f"({its}) are one-offs; as reported ${t['eps_cont']:.2f}; the 10-K replaces it")
    if str(y) in TAX_TESTS:
        enote += "; " + TAX_TESTS[str(y)]["note"]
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
        "price": prc[3], "gwh": gwh[4], "price_label": plab,
        "raw": {"rev_k": t["rev_k"], "rev_prior_k": t0["rev_k"], "opinc_k": t["opinc_k"], "pretax_k": t["pretax_k"], "tax_k": t["tax_k"],
                "gwh": [gwh[5], gwh[4]], "price": [prc[4], prc[3]], "eps_as_reported": t["eps_cont"]}}
    if os.environ.get("ETR_DEBUG"):
        print("FY_ACTUAL", y, pr["fy_actual"]["eps_normalized"], pr["fy_actual"]["revenue_usd_b"], pr["fy_actual"]["margin"],
              pr["fy_actual"]["kwh_pct"], pr["fy_actual"]["seg_pct"], pr["fy_actual"]["tax_rate"])
for pr in PRINTS:                         # a Q4 print's full year equals its 10-K's (asserted)
    if pr.get("fy_actual"):
        y, a = pr["fy"], pr["fy_actual"]
        assert round(SEL[y][y]["rev_k"] / 1e6, 3) == a["revenue_usd_b"] and SEL[y][y]["eps"] == a["raw"]["eps_as_reported"], (y, "10-K")


# ── guides: every EPS range of the range, its basis decided ─────────────────────────────────────────────────────────────────────────
# (accession, exhibit, title) of the guide filings that are not earnings releases: the preliminary-results 8-Ks of 2014 (Item 2.02)
EXTRA = {"0000065984-14-000002": ("EX-99.1__a00114991.rows.txt", "Entergy preliminary fourth quarter 2013 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-14-000133": ("EX-99.1__a02214991.rows.txt", "Entergy preliminary first quarter 2014 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-14-000222": ("EX-99.1__a05214991.rows.txt", "Entergy preliminary second quarter 2014 earnings (8-K, Item 2.02, exhibit 99.1)"),
         "0000065984-14-000250": ("EX-99.1__a05814991.rows.txt", "Entergy preliminary third quarter 2014 earnings (8-K, Item 2.02, exhibit 99.1)")}
EXTRA_ID, EXTRA_P = {}, {}
for acc, (ex, title) in EXTRA.items():
    EXTRA_P[acc] = path(acc, ex)
    EXTRA_ID[acc] = source(acc, EXTRA_P[acc], title, "an EPS guidance range for the current fiscal year")

B14 = ("the operational range excludes only the special items (the human capital management implementation expenses and the costs of "
       "the decision to close Vermont Yankee, both one-offs; the ACN rule): used")
B14r = ("the raised and widened operational range (higher Northeast power prices and favorable weather in the first quarter) excludes only "
        "the special items, all one-offs (the ACN rule): used")
B15 = ("the operational range excludes only the special items, all one-offs (the ACN rule), and includes the updated assumptions for "
       "Northeast power prices and effective income tax rates: used")
B15r = ("the updated operational range includes the year's expected tax benefits at Utility, Parent & Other, which the company does not list "
        "as special items (they are in both bases, the 2011 reading; the year's test is the fact sheet's 'tax_tests'), and excludes only "
        "the special items, all one-offs (the Pilgrim and FitzPatrick impairments among them): used as published")
B16 = ("the consolidated operational range excludes only the special items, all one-offs (the ACN rule): used; the Utility, Parent & Other "
       "Adjusted EPS range is a component (it leaves out the EWC business and normalizes income taxes and weather): display only (the MSFT "
       "segment rule)")
B16r = ("the updated consolidated operational range includes the tax benefits recorded in the second quarter of 2016, which the company "
        "does not list as special items (in both bases, the 2011 reading; the year's test is 'tax_tests'): used as published; the Utility, "
        "Parent & Other Adjusted EPS range is a component: display only")
B17 = ("the consolidated operational range excludes only the special items, all one-offs (the merchant nuclear plants' impairments and the "
       "costs of the decisions to close or sell them, the FitzPatrick sale): used; the Utility, Parent & Other adjusted EPS range is a "
       "component: display only")
B17r = ("the consolidated operational range is shifted up by $2.05 a share for a tax item recorded in the second quarter of 2017, not a "
        "special item (in both bases, the 2011 reading); $2.05 is under half of the range's midpoint without it ($5.05), so the mirror of "
        "the AAPL FY2002 test is not met and the range is used as published; the Utility, Parent & Other adjusted EPS range is a component: "
        "display only")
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
guide(2014, "0000065984-14-000002", ["Entergy affirmed its previously issued 2014 operational earnings guidance to be in the range"], 4.60, 5.40, B14)
guide(2014, R["2013Q4"], ["Entergy affirmed its previously issued 2014 operational earnings guidance in the range of $4.60 to $5.40"],
      4.60, 5.40, B14)
GUIDES[-1]["words"] = ("'" + quote(REL_P[R["2013Q4"]], "noted that indications are near the upper end of the guidance range")
                       + "' (words: the last numeric range stands)")
guide(2014, "0000065984-14-000133", ["As a result of higher northeast spot and forward prices and market volatility at EWC"], 5.55, 6.75, B14r)
guide(2014, R["2014Q1"], ["Entergy affirmed its 2014 operational earnings guidance in the range of $5.55 to $6.75"], 5.55, 6.75, B14r)
guide(2014, "0000065984-14-000222", ["Entergy also affirmed its 2014 operational earnings guidance range of $5.55 to $6.75"], 5.55, 6.75, B14r)
guide(2014, R["2014Q2"], ["Entergy affirmed its previously issued 2014 operational earnings guidance to be in the range of $5.55"], 5.55, 6.75, B14r)
guide(2014, "0000065984-14-000250", ["Entergy affirmed its 2014 operational earnings guidance range of $5.55 to $6.75"], 5.55, 6.75, B14r)
guide(2014, R["2014Q3"], ["Entergy affirmed its previously-issued 2014 operational earnings guidance to be in the range of $5.55"], 5.55, 6.75, B14r,
      words="Current indications point to full-year results below the midpoint of the guidance range.")
guide(2015, R["2014Q4"], ["Entergy is initiating 2015 operational earnings guidance in the range of $5.10 to $5.90"], 5.10, 5.90, B15)
guide(2015, R["2015Q1"], ["Entergy affirmed its 2015 operational earnings guidance in the range of $5.10 to $5.90"], 5.10, 5.90, B15)
guide(2015, R["2015Q2"], ["Entergy affirmed its 2015 operational earnings guidance in the range of $5.10 to $5.90"], 5.10, 5.90, B15)
guide(2015, R["2015Q3"], ["Entergy updated its 2015 operational earnings guidance to be $5.50 to $6.10", "The updated guidance range reflects"],
      5.50, 6.10, B15r, words="Current expectations are around $6.00 per share.")
guide(2016, R["2015Q4"], ["Entergy is initiating 2016 operational earnings guidance in the range of $4.95 to $5.75"], 4.95, 5.75, B16)
guide(2016, R["2016Q1"], ["Entergy affirmed its 2016 operational earnings guidance in the range of $4.95 to $5.75"], 4.95, 5.75, B16)
guide(2016, R["2016Q2"], ["Entergy updated its 2016 operational guidance to be $6.60 to $7.40", "The updated guidance range for Entergy includes"],
      6.60, 7.40, B16r)
guide(2016, R["2016Q3"], ["Entergy affirmed its 2016 operational guidance in the range of $6.60 to $7.40"], 6.60, 7.40, B16r)
guide(2017, R["2016Q4"], ["Entergy initiated its 2017 operational guidance in the range of $4.75 to $5.35"], 4.75, 5.35, B17)
guide(2017, R["2017Q1"], ["Entergy affirmed its 2017 operational guidance in the range of $4.75 to $5.35"], 4.75, 5.35, B17)
guide(2017, R["2017Q2"], ["Entergy updated its 2017 operational earnings guidance range to be $6.80 to $7.40",
                          "The updated consolidated operational earnings guidance range was increased by $2.05"], 6.80, 7.40, B17r)
guide(2017, R["2017Q3"], ["Entergy affirmed its 2017 operational earnings guidance range of $6.80 to $7.40"], 6.80, 7.40, B17r)
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
# the 2017 shift's amount, as the release states it (B17r's arithmetic)
assert "increased by $2.05 per share" in [g for g in GUIDES if g["fy"] == 2017][2]["display"] and round((6.80 + 7.40) / 2 - 2.05, 2) == 5.05

# ── the dividend: the first filing read that states each new regular quarterly rate (the third-quarter 10-Qs: no release or 8-K states
#    them; the vintages' 10-Ks state each after the 10-Q) ──────────────────────────────────────────────────────────────────────────────
DIVIDENDS = []
for acc, rate, day in (("0000065984-15-000319", 0.85, "October 30, 2015"), ("0000065984-16-000716", 0.87, "October 28, 2016"),
                       ("0000065984-17-000216", 0.89, "October 27, 2017")):
    pq = path(acc, "10-Q__etr-*.rows.txt")
    did = source(acc, pq, f"Entergy Corporation Form 10-Q for the third quarter of {day[-4:]}", f"the regular quarterly dividend of ${rate:.2f}")
    DIVIDENDS.append({"published": SOURCES[did]["published"], "source": did, "quarterly": rate,
                      "note": "'" + sent(pq, f"On {day}, Entergy Corporation’s Board of Directors declared a common stock dividend of ${rate:.2f}")
                              + f"' ({did})"})

# ── the listing: NYSE: ETR on every date (each 10-K's Item 5) ─────────────────────────────────────────────────────────────────────────
for fy in TENK:
    sent(TK[fy], "The shares of Entergy Corporation")
    assert "under the ticker symbol ETR" in norm(" ".join(lines(TK[fy]))), fy

# ── write: the 2008-2013 facts unchanged, the 2014-2017 facts appended ─────────────────────────────────────────────────────────────────
f["history_vintages"] = old["history_vintages"] + VINTAGES
f["prints"] = old["prints"] + PRINTS
f["guides"] = old["guides"] + GUIDES
f["dividends"] = old["dividends"] + DIVIDENDS
f["tax_tests"] = TAX_TESTS
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
f["_doc"] = old["_doc"] + (" Extended to 2017 by retro/generators/etr/gen_etr_1417.py (retro/README.md, 'ETR 2014-2017'): every special "
                           "item of 2013-2017 is a one-off (the costs of the decisions to close or sell the merchant nuclear plants among "
                           "them), so the operational EPS stands for each year; the income tax items the company keeps in both bases stay "
                           "in, each year tested ('tax_tests'); every vintage reads each live theme on its 10-K's own words ('theme_reads').")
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
ck = A.checklist or os.path.join(SP, "checklist_etr_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, "
      f"{len(SOURCES)} sources; checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
