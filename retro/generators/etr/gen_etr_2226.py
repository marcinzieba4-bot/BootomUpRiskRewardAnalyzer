#!/usr/bin/env python3
"""Extend retro/facts/ETR.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is unchanged.

The discipline of the 2008-2021 sheet (gen_etr.py, gen_etr_1013.py, gen_etr_1417.py, gen_etr_1821.py; retro/README.md, "ETR" to
"ETR 2022-2026"): every raw figure from its own row by label, every growth rate, margin and margin change computed, every quoted sentence
asserted present in its own filing, and a verbatim checklist written. Run (the downloads, CIK 65984):

    python3 retro/tools/edgar.py index 65984 <dir>
    python3 retro/tools/edgar.py fetch 65984 <dir> --from 2022-01-01 --to 2026-11-30 --forms 10-K 10-K/A 8-K 8-K/A
    for m in 2022-11 2023-11 2024-11 2026-11; do python3 retro/tools/edgar.py fetch 65984 <dir> --from $m-01 --to $m-30 --forms 10-Q; done
    python3 retro/tools/edgar.py fetch 65984 <dir> --from 2025-10-31 --to 2025-10-31 --forms 10-Q
    python3 -I retro/generators/etr/gen_etr_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/ETR.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_etr_2226.json

--facts-in is the 2008-2021 sheet (default: retro/facts/ETR.json, which must then hold no fact published in 2022 or later; the generator
refuses a sheet that already holds one). What it appends: five history vintages (the FY2021-FY2025 10-Ks; Item 6 is reserved, so each takes
the three years of its statements of income and carries the rest from the latest earlier vintage, the ten fiscal years to the latest one);
the twenty earnings releases of Q4 2021 to Q3 2026 (each a print, the Q4 ones with their full year until the 10-K); every EPS guide of the
range with its basis; the dividends; the two-for-one split effective 2024-12-13 ('splits'); the 2021 and 2022 one-off tests; and, for every
vintage, the reading of each live theme on the 10-K's own words. The EPS basis (retro/README.md, "ETR 2022-2026"): a year whose adjustments
still remove the EWC business's own results (2021, 2022) is GAAP, as 2019-2020 were; a year whose adjustments are all one-offs (from 2023,
the EWC business gone) is the company's adjusted EPS, the company's figure excluding only one-offs (the ACN rule of 2008-2018); a guide
whose year's adjustments remove EWC (2022) is display only, the 2023-2026 adjusted ranges are fields. This is ETR's last range.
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/ETR.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ETR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_etr_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2022 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT_ID = max(int(k[2:]) for k in SOURCES) + 1          # ET126 on (ET1-ET125 in the 2008-2021 sheet)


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


FULL = {}


def full(p):
    if p not in FULL:
        FULL[p] = norm(" ".join(lines(p)))
    return FULL[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in full(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    t = full(p)
    if start.endswith((".", ";", ":")):      # a whole sentence (or a list's lead-in) given
        return quote(p, start)
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", t)
    assert m, (p, start)
    return quote(p, m.group(0))


def absent(p, word):
    assert word.lower() not in full(p).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and not re.fullmatch(r"\([a-z]{1,2}\)", c.strip())]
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
# EPS growth on a year-ago loss is measured on its absolute value (the CAT rule, ETR 2018-2021)
eps_growth = lambda a, b: pct(a, b) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)
COMPANY = "Entergy Corporation"
SPLIT_DAY = "2024-12-13"                 # the two-for-one split, effective with trading on this day (the 'splits' record below)


# ── the 10-Ks: Item 6 is reserved, so the three-year consolidated income statements; the Utility's billed GWh from the MD&A ──────────
TENK = {2021: "0000065984-22-000017", 2022: "0000065984-23-000014", 2023: "0000065984-24-000012", 2024: "0000065984-25-000012",
        2025: "0000065984-26-000174"}
TK, TENK_ID = {}, {}
for fy, acc in TENK.items():
    p = path(acc, "10-K__etr-*.rows.txt")
    TENK_ID[fy] = source(acc, p, f"Entergy Corporation FY{fy} Form 10-K",
                         f"FY{fy} annual report (combined filing with the System's utility operating companies): Entergy Corporation's "
                         f"consolidated income statements and cash flows (Item 6 reserved), the Utility's billed GWh, segment "
                         f"information, Items 1, 1A and 5")
    TK[fy] = p
    assert any(x in ("Item 6. Reserved", "Item 6. [Reserved]") for x in lines(p)), (fy, "Item 6 is not reserved")


def statements(fy):
    """Entergy Corporation's consolidated income statements: {year: {rev_k, opinc_k, pretax_k, tax_k, shares_dil, eps}}."""
    p = TK[fy]
    yrs = [fy, fy - 1, fy - 2]
    s = next(i for i in range(len(lines(p)) - 3) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1] in ("CONSOLIDATED STATEMENTS OF INCOME", "CONSOLIDATED INCOME STATEMENTS"))
    hdr = next(i for i in range(s, s + 6) if lines(p)[i].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
    CHECK.setdefault(p, []).append(lines(p)[hdr])
    rev = row(p, "TOTAL", hdr, 3)
    opi = row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], s, 3)
    pti = row(p, ["INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], s, 3)
    tax = row(p, ["Income taxes", "Income taxes (benefit)"], s, 3)
    k = next(i for i in range(s, s + 80) if lines(p)[i] == "Earnings per average common share:")
    eps = row(p, "Diluted", k, 3)
    sh = row(p, "Diluted average number of common shares outstanding", s, 3)
    return {y: {"rev_k": rev[i], "opinc_k": opi[i], "pretax_k": pti[i], "tax_k": tax[i], "shares_dil": sh[i], "eps": eps[i]}
            for i, y in enumerate(yrs)}


def gwh_10k(fy):
    """The Utility's retail GWh for the year and the year before (the MD&A's 'Billed electric energy sales for Utility' in the FY2021
    10-K, 'Total electric energy sales for Utility' from the FY2022 10-K), with the table's own title."""
    p = TK[fy]
    L = lines(p)
    i = next(k for k, x in enumerate(L) if x.startswith(("Billed electric energy sales for Utility for the years ended",
                                                         "Total electric energy sales for Utility for the years ended")))
    CHECK.setdefault(p, []).append(L[i])
    hdr = L[i + 1]
    assert hdr.replace(" ", "") == f"{fy}|{fy - 1}|%Change", (fy, hdr)
    v = row(p, "Total retail", i, 3, stop=i + 12)
    return {fy: v[0], fy - 1: v[1]}


def en_price(fy):
    """The merchant nuclear fleet's 'Average energy price ($/MWh)' (display only) where the 10-K still prints the fleet's table (FY2021,
    FY2022: 'With the sale of Palisades in June 2022, Entergy completed its multi-year strategy to exit the merchant nuclear power
    business'); None from the FY2023 10-K."""
    p = TK[fy]
    L = lines(p)
    hit = [i for i, x in enumerate(L) if x == "Entergy Wholesale Commodities Nuclear Fleet"]
    if not hit:
        return None, None
    i = next(k for k in range(hit[0], hit[0] + 8) if L[k].startswith("Average energy price ($/MWh) |"))
    hdr = next(L[k] for k in range(i - 1, i - 12, -1) if re.fullmatch(r"\d{4} \| \d{4}", L[k]))
    yrs = [int(c) for c in hdr.split(" | ")]
    vals = row(p, "Average energy price ($/MWh)", i, 2)
    CHECK.setdefault(p, []).append(hdr)
    return dict(zip(yrs, vals)), "Average energy price ($/MWh)"


def segments(fy):
    """Operating revenues by segment {year: [(name, $k)...], consolidated}: the business segment note; Utility, Entergy Wholesale
    Commodities, All Other, Eliminations (FY2021-FY2022), Utility, Parent & Other, Eliminations (FY2023), and from the FY2024 10-K
    the single-segment reconciliation (Utility operating revenues, other revenues, eliminations)."""
    p = TK[fy]
    L = lines(p)
    out = {}
    for y in (fy, fy - 1):
        if fy <= 2022:
            k = next(i for i, x in enumerate(L) if x.replace(" ", "") ==
                     f"{y}|Utility|EntergyWholesaleCommodities|AllOther|Eliminations|Consolidated")
            CHECK.setdefault(p, []).append(L[k])
            u, e, a, el, c = row(p, "Operating revenues", k, 5)
            assert round(u + e + a + el, 0) == round(c, 0), (fy, y)
            out[y] = ([("Utility", u), ("Entergy Wholesale Commodities", e), ("Parent & Other", c - u - e)], c)
        elif fy <= 2023:
            k = next(i for i, x in enumerate(L) if x.replace(" ", "") == f"{y}|Utility|Parent&Other|Eliminations|Consolidated")
            CHECK.setdefault(p, []).append(L[k])
            u, o, el, c = row(p, "Operating revenues", k, 4)
            assert round(u + o + el, 0) == round(c, 0), (fy, y)
            out[y] = ([("Utility", u), ("Parent & Other", c - u)], c)
        else:
            k = next(i for i, x in enumerate(L) if x.startswith("Utility operating revenues |"))
            hdr = next(L[j] for j in range(k - 1, k - 12, -1) if L[j].replace(" ", "") == f"{fy}|{fy - 1}|{fy - 2}")
            CHECK.setdefault(p, []).append(hdr)
            col = fy - y
            u = row(p, "Utility operating revenues", k, 3)[col]
            o = row(p, "Other revenues (a)", k, 3)[col] if any(x.startswith("Other revenues (a) |") for x in L[k:k + 4]) else \
                row(p, "Other revenues", k, 3)[col]
            el = row(p, "Elimination of intersegment revenues", k, 3)[col]
            c = row(p, "Consolidated operating revenues", k, 3)[col]
            assert round(u + o + el, 0) == round(c, 0), (fy, y)
            out[y] = ([("Utility", u), ("Parent & Other", c - u)], c)
    return out


def cashflow(fy):
    p = TK[fy]
    s = next(i for i in range(len(lines(p)) - 2) if lines(p)[i] == "ENTERGY CORPORATION AND SUBSIDIARIES"
             and lines(p)[i + 1].upper().startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    ocf = row(p, "Net cash flow provided by operating activities", s, 3)[0]
    capex = row(p, "Construction/capital expenditures", s, 3)[0]
    afudc = row(p, "Allowance for equity funds used during construction", s + 20, 3)[0]
    fuel = row(p, "Nuclear fuel purchases", s, 3)[0]
    e = next(i for i in range(s, s + 140) if lines(p)[i].startswith("Cash and cash equivalents at end of period"))
    buy = row(p, "Repurchase of common stock", s, 3)[0] if any(x.startswith("Repurchase of common stock |") for x in lines(p)[s:e]) else 0.0
    j = next(i for i in range(s, e) if lines(p)[i] == "Proceeds from the issuance of:")
    jj = [i for i in range(j, j + 10) if lines(p)[i].startswith("Common stock |")]
    issue = row(p, "Common stock", jj[0], 3)[0] if jj else 0.0     # the equity issues and forward sale settlements
    k = next(i for i in range(s, s + 120) if lines(p)[i] == "Dividends paid:")
    div = row(p, "Common stock", k, 3)[0]
    cash = row(p, "Cash and cash equivalents at end of period", s, 3)[0]
    return {"ocf": ocf, "capex": capex, "afudc": afudc, "fuel": fuel, "buy": buy, "issue": issue, "div": div, "cash": cash}


STM = {fy: statements(fy) for fy in TENK}
GWH = {fy: gwh_10k(fy) for fy in TENK}
PRICE = {fy: en_price(fy) for fy in TENK}
SEG = {fy: segments(fy) for fy in TENK}
CF = {fy: cashflow(fy) for fy in TENK}
for fy in TENK:                                 # a year two statements report is the same in both, unless the split lies between
    for y in STM[fy]:
        if y in STM.get(fy + 1, {}):
            a, b = STM[fy][y], STM[fy + 1][y]
            assert a["rev_k"] == b["rev_k"], (fy, y, "revenue restated: decide its reading")
            k = 2 if SOURCES[TENK_ID[fy]]["published"] < SPLIT_DAY <= SOURCES[TENK_ID[fy + 1]]["published"] else 1
            assert abs(a["eps"] / k - b["eps"]) < 0.006, (fy, y, a["eps"], b["eps"], "EPS restated: decide its reading")
if os.environ.get("ETR_DEBUG"):
    for fy in TENK:
        print("STM", fy, STM[fy]); print("GWH", fy, GWH[fy]); print("PRICE", fy, PRICE[fy]); print("SEG", fy, SEG[fy]); print("CF", fy, CF[fy])


# ── the earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def ytd(p, y):
    """The release's full-year statement label ('Year to Date December 31, 2021'; 'Year to Date Ended December 31, ...' from the Q4 2022
    release)."""
    for lab in (f"Year to Date December 31, {y}", f"Year to Date Ended December 31, {y}"):
        if lab in lines(p):
            return lab
    raise AssertionError((p, y))


def stmt(p, period):
    """The consolidated column (the last) of the release's 'Consolidating Income Statement' for `period`: revenue, operating income,
    pre-tax income, income taxes (thousands), diluted EPS, diluted shares, and each business's diluted EPS under the column header (Utility,
    Parent & Other, EWC to 2022; Utility, Parent & Other from 2023, EWC's remaining activity inside Parent & Other)."""
    L = lines(p)
    i = next(k for k in range(len(L) - 1) if L[k] == "Consolidating Income Statement" and L[k + 1] == period)
    CHECK.setdefault(p, []).append(period)
    j = next(k for k in range(i + 2, len(L)) if L[k].startswith(("Consolidating Income Statement", "Consolidating Balance Sheet",
                                                                   "Entergy Corporation", "*Totals may not foot")))
    blk = L[i:j]
    hdr = next(x for x in blk if x.startswith("Utility |"))
    names = [c.strip() for c in hdr.split("|")]
    assert names[-1] == "Consolidated" and len(names) in (3, 4), (p, period, names)
    CHECK.setdefault(p, []).append(hdr)
    n = len(names)
    rev = row(p, "Total", i, stop=j)[-1]
    opi = row(p, ["OPERATING INCOME", "OPERATING INCOME (LOSS)"], i, stop=j)[-1]
    pti = row(p, ["BEFORE INCOME TAXES", "INCOME BEFORE INCOME TAXES", "INCOME (LOSS) BEFORE INCOME TAXES"], i, stop=j)[-1]
    tax = row(p, ["Income taxes", "Income taxes (benefit)"], i, stop=j)[-1]
    dil = [x for x in blk if x.startswith("DILUTED |")]
    per = [num(c) for c in dil[0].split("|")[1:]]
    assert len(per) == n, (p, period, dil[0])
    sh = [num(x.split("|")[1]) for x in dil if len(x.split("|")) == 2]
    assert len(sh) == 1, (p, period, dil)
    CHECK.setdefault(p, []).extend([dil[0], [x for x in dil if len(x.split("|")) == 2][0]])
    biz = dict(zip(names[:-1], per[:-1]))
    assert abs(sum(per[:-1]) - per[-1]) < 0.025, (p, period, per)
    return {"rev_k": rev, "opinc_k": opi, "pretax_k": pti, "tax_k": tax, "eps_cont": per[-1], "shares": sh[0], "biz": biz}


SECTIONS = ("Utility", "Parent & Other", "EWC")
EWC_TOTAL = "EWC earnings (the whole business, excluded from adjusted earnings)"
EWC_2022 = "2022 EWC earnings (the whole business's 2022 results, excluded from adjusted earnings; inside Parent & Other from 2023)"


def special_items(p):
    """Appendix A-2's per-share block, 'Adjustments by driver' (the reconciliation to adjusted earnings): to the Q3 2023 release the 2022 EWC
    business's results are an adjustment ('Total EWC', 'Total 2022 EWC', '2022 EWC Earnings'), read as EWC_TOTAL or EWC_2022. Returns
    [(section: name, [quarter, year-ago quarter, change(, year to date, year-ago year to date, change)])]."""
    L = lines(p)
    i = [k for k, x in enumerate(L) if re.match(r"Appendix A-2: Adjustments by [Dd]river \(shown as positive", x)][0]
    hdr = next(k for k in range(i, i + 10) if re.match(r"20\d\d \| 20\d\d \| Change", L[k]))
    ncol = len(L[hdr].split("|"))
    CHECK.setdefault(p, []).extend([L[i], L[hdr]])
    s = next(k for k in range(i, i + 80) if L[k].startswith("(After-tax, per share in $)"))
    end = next(k for k in range(s + 1, len(L)) if L[k].startswith(("Calculations may differ", "Appendix A-3")))
    out, sec = [], None
    for k in range(s + 1, end):
        x = L[k]
        if "|" not in x:
            assert x in SECTIONS, (p, x)
            sec = x
            continue
        c = [y.strip() for y in x.split("|")]
        v = [num(y) for y in c[1:]]
        assert len(v) == ncol, (p, x)
        name = re.sub(r"\s*\([a-z]{1,2}\)$", "", c[0])
        if name == "Total EWC":
            name = EWC_TOTAL
        elif name in ("Total 2022 EWC", "2022 EWC Earnings", "2022 EWC earnings"):
            name = EWC_2022
        elif name.startswith("Total"):
            continue
        assert sec, (p, x)
        if any(v):
            out.append((f"{sec}: {name}", v))
            CHECK.setdefault(p, []).append(x)
    return out


# the adjustments of 2021-2026 that are one-offs, each with its reading (the 2008-2021 readings: a listed regulatory charge, settlement,
# write-off, a sale's gain, an earlier period's tax resolution or a tax rate change is a one-off; the DOE spent fuel litigation awards for
# earlier years' costs, as in 2014-2017); the EWC business's own results, while an adjustment removes them (to 2022), recur
EWC_WHY = ("the Entergy Wholesale Commodities business's own results (its revenues, operating costs, decommissioning and trust earnings as "
           "well as its impairments and sale gains), which the adjusted measure leaves out in full as the company completes its exit: a "
           "business's recurring results (the 2004 Entergy-Koch Trading and Gulf South, the 2006 ENOI and the 2019-2021 reading)")
RECURRING = {EWC_TOTAL: EWC_WHY, EWC_2022: EWC_WHY}
_REG = "a regulatory charge or credit from a listed settlement, decision or securitization (a one-off)"
_TAX = "an earlier period's income tax resolution or a tax rate change (a one-off)"
# each adjustment's reading by its own words (the first pattern that matches; every name must match one): the 2008-2021 readings
ONE_OFF_RULES = [
    (r"^Gain on sale$", "a gain on a sale (a one-off)"),
    (r"valuation allowance", "a tax valuation allowance (a one-off)"),
    (r"uncertain tax position", "a provision for an uncertain tax position of an earlier period (a one-off)"),
    (r"income tax rate change", _TAX),
    (r"IRS (settlement|audit resolution)", _TAX),
    (r"retroactive to 2015", "a refund provision for earlier years (a one-off)"),
    (r"securitization|carrying costs .*2020 storms|carrying costs on storm expenditures", _REG),
    (r"^SERI |SERI order", _REG),
    (r"write-off of", "a write-off from a listed settlement or court decision (a one-off)"),
    (r"FRP extension filing", _REG),
    (r"DOE spent nuclear fuel litigation", "the DOE spent fuel litigation awards for earlier years' costs (a one-off, the 2014-2017 reading)"),
    (r"pension lift out", "the settlement charge of the 2024 pension lift-out (a group annuity purchase; a one-off)"),
    (r"impairment related to the (expected )?sale of a non-utility business interest",
     "the impairment on the sale of a non-utility interest in a power plant (a listed sale; a one-off)")]


def recurring(name):
    bare = name.split(": ", 1)[1]
    if bare in RECURRING:
        return RECURRING[bare]
    hits = [w for r, w in ONE_OFF_RULES if re.search(r, bare)]
    assert hits, ("an adjustment the generator has no reading for", name)
    return None


def one_off_why(name):
    bare = name.split(": ", 1)[1]
    return next(w for r, w in ONE_OFF_RULES if re.search(r, bare))


def why_of(name):
    return recurring(name) or one_off_why(name)


Q_END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NEXT = {1: "Q2 {y} print (late July or early August)", 2: "Q3 {y} print (late October or early November)", 3: "Q4 {y} print (February)",
        4: "Q1 {y1} print (late April or early May)"}
RELEASES = [((2021, 4), "0000065984-22-000013"), ((2022, 1), "0000065984-22-000058"), ((2022, 2), "0000065984-22-000126"),
            ((2022, 3), "0000065984-22-000178"), ((2022, 4), "0000065984-23-000007"), ((2023, 1), "0000065984-23-000030"),
            ((2023, 2), "0000065984-23-000069"), ((2023, 3), "0000065984-23-000090"), ((2023, 4), "0000065984-24-000008"),
            ((2024, 1), "0000065984-24-000044"), ((2024, 2), "0000065984-24-000090"), ((2024, 3), "0000065984-24-000108"),
            ((2024, 4), "0000065984-25-000009"), ((2025, 1), "0000065984-25-000042"), ((2025, 2), "0000065984-25-000082"),
            ((2025, 3), "0000065984-25-000126"), ((2025, 4), "0000065984-26-000164"), ((2026, 1), "0000065984-26-000217"),
            ((2026, 2), "0000065984-26-000279"), ((2026, 3), "0000065984-26-000322")]
REL_ID, REL_P = {}, {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    REL_P[acc] = p
    ex = "99" if os.path.basename(p).startswith("EX-99__") else "99.1"
    REL_ID[acc] = source(acc, p, f"Entergy Q{q} {fy} earnings release (8-K, Items 2.02 and 7.01, exhibit {ex})",
                         f"Q{q} {fy}: the consolidating income statements, the as-reported and adjusted earnings, the adjustments "
                         f"appendix, the Utility's GWh billed" + (" and the merchant nuclear fleet's average energy/capacity revenue per MWh"
                                                                   if fy <= 2022 else ""))
    assert "before the open" in SOURCES[REL_ID[acc]]["filed"], (acc, "a release not before the open: decide its date")


def retail_gwh(p):
    """Appendix C's Utility total retail GWh row ('Total retail sales', 'Total retail' from the Q1 2025 release): quarter, year-ago
    quarter, change, weather-adjusted change(, year to date, year-ago, change, weather-adjusted)."""
    L = lines(p)
    i = next(k for k, x in enumerate(L) if re.match(r"Appendix C: Utility [Oo]perating and [Ff]inancial [Mm]easures", x))
    return row(p, ["Total Retail Sales", "Total retail sales", "Total retail"], i, stop=i + 30)


def eps_rows(p):
    """The summary table's per-share rows (quarter, year-ago quarter, change[, year to date, year-ago, change]): as-reported, adjusted."""
    L = lines(p)
    k = next(i for i, x in enumerate(L) if x.startswith("(After-tax, per share in $)"))
    return row(p, "As-reported earnings", k, stop=k + 6), row(p, "Adjusted earnings (non-GAAP)", k, stop=k + 6)


def nuclear_price(p):
    """The merchant nuclear fleet's average energy/capacity revenue per MWh (to the Q4 2022 release: the fleet's table under 'EWC
    Nuclear Fleet' or 'EWC nuclear fleet'); a dash (no generation in the quarter) or no table (from the Q1 2023 release) is None."""
    L = lines(p)
    hit = [k for k, x in enumerate(L) if x in ("EWC Nuclear Fleet", "EWC nuclear fleet")]
    if not hit:
        return None, None
    k = next(k for k in range(hit[0], hit[0] + 14) if re.search(r"revenue per MWh( \([a-z]{1,2}\))? \|", L[k]))
    x = L[k]
    CHECK.setdefault(p, []).append(x)
    v = [None if c.strip() in ("—", "-", "–", "n/a") else num(c) for c in x.split("|")[1:] if c.strip()]
    lab = re.sub(r" \([a-z]{1,2}\)$", "", x.split(" |")[0])
    return v, "Entergy Wholesale Commodities' nuclear fleet " + lab[0].lower() + lab[1:]


PRINTS = []
for (fy, q), acc in RELEASES:
    p = REL_P[acc]
    sid = REL_ID[acc]
    pub = SOURCES[sid]["published"]
    label = f"Q{q} {fy}"
    cur = stmt(p, f"Three Months Ended {Q_END[q]}, {fy}")
    ago = stmt(p, f"Three Months Ended {Q_END[q]}, {fy - 1}")
    ar, ng = eps_rows(p)
    if set(cur["biz"]) != set(ago["biz"]):      # from 2023 EWC's remaining activity is in Parent & Other; the year-ago statement still
        assert set(ago["biz"]) - set(cur["biz"]) == {"Entergy Wholesale Commodities"} and fy == 2023, label    # prints EWC's column, folded in for display
        ago["biz"] = {"Utility": ago["biz"]["Utility"], "Parent & Other": round(ago["biz"]["Parent & Other"] + ago["biz"]["Entergy Wholesale Commodities"], 2)}
    biz = [(n, cur["biz"][n], ago["biz"][n]) for n in cur["biz"]]
    gwh = retail_gwh(p)
    prc, plabel = nuclear_price(p)
    sp = special_items(p)
    rec = sorted({n for n, v in sp if recurring(n) and (v[0] or v[1])})
    one = sorted({n for n, v in sp if not recurring(n) and (v[0] or v[1])})
    adjusted = not rec              # every adjustment of both quarters a one-off: the company's adjusted EPS (the ACN rule)
    eps_q, eps_p = (ng[0], ng[1]) if adjusted else (cur["eps_cont"], ago["eps_cont"])
    assert ar[0] == cur["eps_cont"] and ar[1] == ago["eps_cont"], (label, ar, cur["eps_cont"], ago["eps_cont"])
    for c in (0, 1):
        assert abs(round(ar[c] - sum(v[c] for _, v in sp), 2) - ng[c]) < 0.025, (label, c, "the items do not bridge", ar, ng, sp)
    rel_time = published(acc)[1]
    m, m0 = cur["opinc_k"] / cur["rev_k"] * 100, ago["opinc_k"] / ago["rev_k"] * 100
    price, price_prior = (prc[0], prc[1]) if prc else (None, None)
    seg = pct(price_prior, price) if price is not None and price_prior is not None else None
    pr = {"quarter": label, "fy": fy, "q": q, "published": pub, "filed": rel_time, "release_time": "before the open",
          "release": pub, "source": sid,
          "raw": {"rev_m": round(cur["rev_k"] / 1000, 3), "rev_prior_m": round(ago["rev_k"] / 1000, 3),
                  "opinc_m": round(cur["opinc_k"] / 1000, 3), "opinc_prior_m": round(ago["opinc_k"] / 1000, 3),
                  "gwh": gwh[0], "gwh_prior": gwh[1], "price": price, "price_prior": price_prior,
                  "biz": [list(b) for b in biz], "price_label": plabel or "Entergy Wholesale Commodities' nuclear fleet price"},
          "sales_b": round(cur["rev_k"] / 1e6, 3), "sales_pct": pct(ago["rev_k"], cur["rev_k"]),
          "kwh_pct": pct(gwh[1], gwh[0]), "seg_pct": seg,
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eps_q, "eps_q_prior": eps_p, "eps_pct": eps_growth(eps_p, eps_q),
          "eps_basis": "adjusted" if adjusted else "as-reported",
          "eps_gaap": cur["eps_cont"], "eps_gaap_prior": ago["eps_cont"], "eps_op": ng[0], "eps_op_prior": ng[1],
          "eps_nongaap_label": "adjusted",
          "special_items": [[n, v[0], v[1]] for n, v in sp if v[0] or v[1]],
          "recurring_items": rec,
          "diluted_shares_m": round(cur["shares"] / 1e6, 1),
          "next_print": NEXT[q].format(y=fy, y1=fy + 1)}
    if seg is None:
        pr["seg_note"] = ("n/r: " + ("the release prints a dash for the quarter's price (no merchant nuclear generation: Palisades shut down "
                                     "on 2022-05-20 and was sold in June 2022)" if prc else
                                     "from the Q1 2023 release the earnings materials carry no EWC table (the business's wind down was "
                                     "completed in 2022 and its remaining activity is in Parent & Other)"))
    if adjusted:
        pr["eps_note"] = (f"adjusted EPS ${ng[0]:.2f} vs ${ng[1]:.2f}, the company's figure excluding only its adjustments "
                          + (f"({'; '.join(f'{n}: {why_of(n)}' for n in one)}: one-offs)" if one else "(none in either quarter)")
                          + f"; diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}")
    else:
        pr["eps_note"] = (f"diluted EPS as reported ${cur['eps_cont']:.2f} vs ${ago['eps_cont']:.2f}; the release's adjusted EPS "
                          f"${ng[0]:.2f} vs ${ng[1]:.2f} also removes {', '.join(rec)} (" + "; ".join(recurring(n) for n in rec)
                          + "), so the as-reported figure stands")
    if eps_p <= 0:
        pr["eps_note"] += f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value ({pr['eps_pct']:+.1f}%, the CAT rule)"
    PRINTS.append(pr)
    if os.environ.get("ETR_DEBUG"):
        print(label, pub, pr["sales_pct"], pr["kwh_pct"], pr["seg_pct"], pr["margin_bp"], pr["eps_basis"], eps_q, eps_p, pr["eps_pct"],
              biz, round(cur["shares"] / 1e6, 1), [n for n, _ in sp])


# ── each year's EPS from the Q4 releases: adjusted where every adjustment of the year is a one-off, GAAP where one removes EWC ─────────
YEAR = {}           # year -> [{release_fy, adjusted, as_reported, items, item_values, recurring, source, published}]
for (fy, q), acc in RELEASES:
    if q != 4:
        continue
    p, sid = REL_P[acc], REL_ID[acc]
    a, v = eps_rows(p)
    sp = special_items(p)
    for yy, k in ((fy, 3), (fy - 1, 4)):
        its = [(n, s[k]) for n, s in sp if s[k]]
        assert abs(round(a[k] - sum(x for _, x in its), 2) - v[k]) < 0.025, (yy, "the items do not bridge")
        YEAR.setdefault(yy, []).append({"release_fy": fy, "adjusted": v[k], "as_reported": a[k], "items": [n for n, _ in its],
                                        "item_values": [x for _, x in its], "recurring": sorted({n for n, _ in its if recurring(n)}),
                                        "source": sid, "published": SOURCES[sid]["published"]})
if os.environ.get("ETR_DEBUG"):
    for yy in sorted(YEAR):
        print("YEAR", yy, YEAR[yy])


# ── the GAAP years (2021, 2022): the one-off tests on the items each Q4 release lists, every line summed (the AMD FY2011, NEM and EIX
#    rule), with the EWC block's pre-tax 'Asset write-off(s) and impairments' line (an upper bound on its after-tax effect) ─────────────
def ewc_writeoff_m(p, k=3):
    L = lines(p)
    i = [j for j, x in enumerate(L) if re.match(r"Appendix A-3: (Total a|A)djustments by [Ii]ncome [Ss]tatement [Ll]ine [Ii]tem", x)][0]
    e = next(j for j in range(i, i + 50) if L[j] == "EWC")
    return row(p, ["Asset write-off and impairments", "Asset write-offs and impairments"], e, 6)[k]


ONE_OFF_TESTS = {}
for (fy, q), acc in RELEASES:
    if q != 4 or fy > 2022:
        continue
    p, sid = REL_P[acc], REL_ID[acc]
    o = [x for x in YEAR[fy] if x["release_fy"] == fy][0]
    assert o["recurring"], fy
    listed = [(n, x) for n, x in zip(o["items"], o["item_values"]) if not recurring(n)]
    t = stmt(p, ytd(p, fy))
    imp = ewc_writeoff_m(p)
    imp_ps = round(imp / (t["shares"] / 1e6), 2)       # pre-tax, signed: an upper bound on its after-tax effect
    gaap = o["as_reported"]
    assert gaap == t["eps_cont"] == STM[fy][fy]["eps"]
    net = round(sum(x for _, x in listed) + imp_ps, 2)
    without = round(gaap - net, 2)
    if net < 0:
        assert gaap >= without / 2, (fy, "the AAPL FY2002 test is met: decide")
        verdict = (f"the listed items net to a charge of ${-net:.2f}, and the reported ${gaap:.2f} is above half of the ${without:.2f} "
                   f"without them (${without / 2:.2f}), so the AAPL FY2002 test is not met")
    else:
        assert net < without / 2, (fy, "the mirror of the AAPL FY2002 test is met: decide")
        verdict = (f"the listed items net to a benefit of ${net:.2f}, under half of the ${without:.2f} without them (${without / 2:.2f}), "
                   f"so the mirror of the AAPL FY2002 test is not met")
    ben = round(sum(x for _, x in listed if x > 0) + max(imp_ps, 0), 2)
    chg = round(-sum(x for _, x in listed if x < 0) - min(imp_ps, 0), 2)
    ONE_OFF_TESTS[str(fy)] = {
        "gaap": gaap, "adjusted": o["adjusted"], "source": sid, "listed": [[n, x] for n, x in listed], "ewc_writeoffs_pretax_m": imp,
        "net_per_share": net, "gross_benefits": ben, "gross_charges": chg,
        "note": (f"{fy} at GAAP ${gaap:.2f}: the release's adjusted ${o['adjusted']:.2f} also removes {', '.join(o['recurring'])} "
                 f"({EWC_WHY}); the one-off tests on the items it lists, every line summed (the AMD FY2011, NEM and EIX rule): "
                 + "; ".join(f"{n} {x:+.2f}" for n, x in listed)
                 + f", and inside the EWC block 'Asset write-off(s) and impairments' {imp:+,.0f}M before tax ({imp_ps:+.2f} a share, an "
                   f"upper bound on its after-tax effect); {verdict} (gross: benefits ${ben:.2f}, charges ${chg:.2f}) ({sid})")}
if os.environ.get("ETR_DEBUG"):
    print("ONE_OFF_TESTS", json.dumps(ONE_OFF_TESTS, indent=1))


# ── the history vintages: the FY2021-FY2025 10-Ks ────────────────────────────────────────────────────────────────────────────────────
V20 = old["history_vintages"][-1]
assert V20["fy_label"] == "FY20", "the last 2008-2021 vintage must be the FY2020 10-K"
VINTAGES = []


def latest_tenk(y, by):
    """The latest new 10-K public by `by` whose statements report year y."""
    for fy in sorted(TENK, reverse=True):
        if SOURCES[TENK_ID[fy]]["published"] <= by and y in STM[fy]:
            return fy
    return None


def eps_year(y, by, prev):
    """A year's EPS on the vintage's date: from 2023 the company's adjusted EPS from the latest Q4 release public by then that prints it,
    where every adjustment of the year is a one-off; 2019-2022 GAAP diluted EPS from the latest 10-K reporting it (their adjustments
    remove the EWC business's own results; 2021-2022 tested, ONE_OFF_TESTS); earlier years carried from the previous vintage. Returns
    (value, source, published, note)."""
    rel = [o for o in YEAR.get(y, []) if o["published"] <= by]
    if rel:
        o = max(rel, key=lambda o: o["release_fy"])
        if not o["recurring"]:
            its = "; ".join(f"{n} ({why_of(n)})" for n in o["items"]) or "none"
            return (o["adjusted"], o["source"], o["published"],
                    f"{y} ${o['adjusted']:.2f} adjusted ({o['source']}: its adjustments, {its}, are one-offs; as reported "
                    f"${o['as_reported']:.2f})")
    g = latest_tenk(y, by)
    if g and y >= 2019:
        pub = SOURCES[TENK_ID[g]]["published"]
        v = STM[g][y]["eps"]
        tst = f": {ONE_OFF_TESTS[str(y)]['note']}" if str(y) in ONE_OFF_TESTS else " (tested in the 2018-2021 sheet's 'one_off_tests')"
        return v, TENK_ID[g], pub, f"{y} ${v:.2f} GAAP ({TENK_ID[g]}){tst}"
    src = prev["eps_sources"][str(y)]
    pub = prev.get("eps_published", {}).get(str(y), prev["published"])
    return prev["eps_normalized"][str(y)], src, pub, f"{y} ${prev['eps_normalized'][str(y)]:.2f} as in the FY{prev['fy_label'][2:]} vintage ({src})"


def why_sentence(p, starts):
    for s in starts:
        if s in full(p):
            return sent(p, s)
    raise AssertionError((p, starts))


TAXONOMY = json.load(open(os.path.join(REPO, "retro", "taxonomy_eras.json"), encoding="utf-8"))["themes"]
DIV_SENT = {2021: ("At its January 2022 meeting, the Board declared a dividend of $1.01 per share.", 1.01),
            2022: ("At its January 2023 meeting, the Board declared a dividend of $1.07 per share.", 1.07),
            2023: ("At its January 2024 meeting, the Board declared a dividend of $1.13 per share.", 1.13),
            2024: ("In January 2025, the Board declared a dividend of $0.60 per share.", 0.60),
            2025: ("In January 2026 the Board declared a dividend of $0.64 per share.", 0.64)}
prev = V20
for V in sorted(TENK):
    sid, p = TENK_ID[V], TK[V]
    by = SOURCES[sid]["published"]
    yrs = list(range(V - 9, V + 1))
    eps, eps_src, eps_pub, notes = {}, {}, {}, []
    for y in yrs:
        v, s_, pb, n_ = eps_year(y, by, prev)
        eps[str(y)], eps_src[str(y)], eps_pub[str(y)] = v, s_, pb
        notes.append(n_)
    rev, rev_src, sh, sh_src, sh_pub = {}, {}, {}, {}, {}
    for y in yrs:
        g = latest_tenk(y, by)
        if g:
            rev[str(y)], rev_src[str(y)] = round(STM[g][y]["rev_k"] / 1e6, 3), TENK_ID[g]
            sh[str(y)], sh_src[str(y)], sh_pub[str(y)] = (round(STM[g][y]["shares_dil"] / 1e6, 1), TENK_ID[g],
                                                          SOURCES[TENK_ID[g]]["published"])
        else:
            rev[str(y)], rev_src[str(y)] = prev["revenue_usd_b"][str(y)], prev["revenue_sources"][str(y)]
            sh[str(y)], sh_src[str(y)] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
            sh_pub[str(y)] = prev.get("shares_published", {}).get(str(y), prev["published"])
    st = STM[V][V]
    cf = CF[V]
    seg = SEG[V]
    (parts, c), (parts0, c0) = seg[V], seg[V - 1]
    p0 = dict(parts0)
    price, price_lab = PRICE[V]
    gw = GWH[V]
    div_sent, div_q = DIV_SENT[V]
    for w in ("e-commerce", "ecommerce", "streaming", "crypto", "bitcoin", "blockchain", "digital currenc", "generative",
              "glp-1", "weight-loss", "weight loss", "obesity", "cloud",
              "coal reserves", "gas reserves", "oil reserves", "oil and gas reserves", "lignite reserves", "mineral reserves"):
        absent(p, w)
    seg_sent = why_sentence(p, ["Entergy operates primarily through two business segments:", "Entergy operates primarily through a single "
                                "reportable segment"])
    weather = why_sentence(p, ["Weather, economic conditions, technological developments, and other factors may have a material impact"])
    cyc = sent(p, "Some of these factors are inherently cyclical or temporary in nature")
    co2 = quote(p, re.search(r"low-emitting generation technologies, Entergy has a (relatively )?low overall carbon dioxide emission[^.]*\.",
                             full(p)).group(0))       # the sentence's opening words sit across a page break in some 10-Ks: its clause
    why = (f"{COMPANY}: '{seg_sent}'; among its risk factors, '{weather}' (its own FY{V} 10-K, whose one use of 'cyclical' is about "
           f"weather and economic conditions: '{cyc}'; read as not calling the business cyclical, so DURABLE stands)")
    ev = [s for s in ("The key issues addressed included the appropriate return on equity, generation plant deactivations, depreciation "
                      "rates, and proposed tariffs related to electric vehicles.",
                      "The proposed programs consist of: (1) for residential customers, smart thermostat DR, battery energy storage DR, and an "
                      "electric vehicle behavioral charging offering;") if norm(s) in full(p)]
    ev_extra = [full(p)[full(p).rfind(".", 0, m.start()) + 1:full(p).find(".", m.end()) + 1] for m in re.finditer("electric vehicle", full(p))]
    assert ev_extra or V == 2021, V
    ev_q = quote(p, ev[0]) if ev else quote(p, ev_extra[0].strip())
    AI_FRAGMENTS = ("the emergence of artificial intelligence (including machine learning), which may present ethical, security, legal, "
                    "operational, or regulatory challenges",
                    "the emergence of artificial intelligence (including machine learning), which may present increased electricity demand, "
                    "as well as ethical, security, legal, operational, or regulatory challenges",
                    "advances in artificial intelligence (including machine learning) technologies that could reduce the expected "
                    "electricity demand for these technologies and data centers",
                    "to provide power for new data centers being constructed to support artificial intelligence and other technology "
                    "capabilities",
                    "including threats fueled by artificial intelligence")
    ai_q = [quote(p, x) for x in AI_FRAGMENTS if x in full(p)]          # clauses, quoted as fragments ('...')
    n_ai = full(p).count("artificial intelligence")
    assert bool(ai_q) == bool(n_ai), (V, "an artificial intelligence mention without a read clause")
    theme_reads = {
        "CLOUD": f"the FY{V} 10-K does not contain the word 'cloud' (asserted)",
        "ECOMMERCE": f"the FY{V} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted)",
        "STREAMING": f"the FY{V} 10-K does not contain the word 'streaming' (asserted)",
        "ENERGY_TRANSITION": (f"the FY{V} 10-K names no oil, gas, coal or lignite reserves of Entergy's own and no refinery of its own "
                              f"('coal reserves', 'gas reserves', 'oil reserves' and 'lignite reserves' are absent, asserted): it burns gas "
                              f"in its plants and says '... {co2}' (text only), so a scope of stranded reserves and refining does not name it"),
        "EV": (f"the FY{V} 10-K names electric vehicles only as a load the Utility serves: '{ev_q}' (an electric utility sells the power "
               f"vehicles use and makes no engines, parts or fuel at retail, so a scope of ICE powertrains, auto parts and fuel retail does "
               f"not name it)"),
        "CRYPTO": (f"the FY{V} 10-K contains none of 'crypto', 'bitcoin', 'blockchain' or 'digital currenc' (asserted): a scope of payments "
                   f"networks, banks, exchanges and remittance does not name an electric utility"),
        "GENAI": ((f"the FY{V} 10-K contains neither 'generative' nor 'artificial intelligence' (asserted)" if not ai_q else
                   f"the FY{V} 10-K uses 'artificial intelligence' {n_ai} times, about technology and cyber risks"
                   + (" and about others' data centers as new load for the Utility" if V >= 2024 else "")
                   + " ('... " + " ...'; '... ".join(ai_q) + f" ...'); 'generative' "
                   f"is absent (asserted): AI is " + ("demand for Entergy's power and " if V >= 2024 else "") + "a risk to its own systems, "
                   "not a substitute for its product")
                  + ": a scope of software seats, IT services and BPO hours does not name an electric utility"),
        "GLP1": (f"the FY{V} 10-K contains none of 'GLP-1', 'weight-loss', 'weight loss' or 'obesity' (asserted): a scope of snacks, "
                 f"beverages and sleep-apnea, diabetes and cardio devices does not name an electric utility")}
    if not ai_q:
        absent(p, "artificial intelligence")
    assert set(theme_reads) | {"OFFSHORE"} >= {k for k, t in TAXONOMY.items() if t["live_from"] <= CUT}, "a live theme without a reading"
    fcf = (cf["ocf"] + cf["capex"] + cf["afudc"] + cf["fuel"]) / 1e6
    ret = (f"repurchases of common stock ${abs(cf['buy']) / 1000:,.0f}M" if cf["buy"] else "no repurchases of common stock") + (
        f", common stock issued ${cf['issue'] / 1000:,.0f}M" if cf["issue"] else "") + f" and common dividends ${-cf['div'] / 1000:,.0f}M in {V}"
    gwh_pct = pct(gw[V - 1], gw[V])
    seg_pct = pct(price[V - 1], price[V]) if price and V - 1 in price else None
    vin = {
        "published": by, "sources": sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()}, key=lambda x: int(x[2:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": ("the Utility (regulated electric utilities in Arkansas, Louisiana, Mississippi, Texas and New Orleans)"
                          + (" and Entergy Wholesale Commodities (the merchant nuclear business, whose exit was completed in 2022)"
                             if V <= 2022 else "")),
        "fy_label": f"FY{V % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
        "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub, "eps_excluded": {},
        "normalization": (("EPS: the company's operational (to 2018) or adjusted (from 2023) EPS where every adjustment of the year is a "
                           "one-off, GAAP diluted EPS where the company's figure also removes the EWC business's own results (2019-2022), "
                           if V >= 2023 else
                           f"EPS: the company's operational EPS where every special item of the year is a one-off (to 2018), GAAP diluted EPS "
                           f"where the company's only non-GAAP figure, adjusted EPS, also removes the EWC business's own results (2019-{V}), ")
                          + 
                          "each year from the latest filing public by the vintage that reports it; a year the vintage's own filings do not "
                          "print is carried from the previous vintage, per-share figures on the basis of their own publication: "
                          + "; ".join(notes)),
        "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src, "shares_published": sh_pub,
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
        "prev_fy_sales_growth": pct(STM[V][V - 1]["rev_k"], st["rev_k"]),
        "prev_fy_kwh_pct": gwh_pct, "prev_fy_seg_pct": seg_pct,
        "prev_fy_price": price[V] if price else None, "prev_fy_gwh": gw[V],
        "price_label": ("Entergy Wholesale Commodities' nuclear fleet average energy price ($/MWh)" if price else
                        "Entergy Wholesale Commodities' nuclear fleet price (n/r: the 10-K prints no merchant nuclear fleet from FY2023)"),
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"'{quote(p, div_sent)}' ({sid}): ${div_q:.2f} a quarter",
        "cash_b": round(cf["cash"] / 1e6, 3), "fcf_b": round(fcf, 3), "fcf_label": f"FY{V % 100:02d}",
        "fcf_note": (f"net cash flow provided by operating activities ${cf['ocf'] / 1000:,.0f}M less construction/capital expenditures "
                     f"${-cf['capex'] / 1000:,.0f}M (net of the allowance for equity funds used during construction, "
                     f"${cf['afudc'] / 1000:,.0f}M) and nuclear fuel purchases ${-cf['fuel'] / 1000:,.0f}M ({sid})"),
        "cash_return_text": f"{ret} ({sid} cash flows)",
        "groups": [[n, round(v / 1e6, 3), pct(p0[n], v) if p0.get(n) else None] for n, v in parts],
        "groups_basis": (f"FY{V % 100:02d} operating revenues by segment ({sid}, the business segment note; Parent & Other the "
                         f"consolidated total less the " + ("two segments)" if V <= 2022 else "Utility segment)")),
        "margin_signal_name": "Operating margin change",
        "why": why,
        "theme_note": theme_reads["CLOUD"],
        "theme_reads": theme_reads,
        "raw": {"opinc_k": st["opinc_k"], "rev_k": st["rev_k"], "pretax_k": st["pretax_k"], "tax_k": st["tax_k"],
                "rev_prior_k": STM[V][V - 1]["rev_k"], "gwh": [gw[V - 1], gw[V]],
                "price": [price[V - 1], price[V]] if price else None, "cashflow": cf,
                "segments": {str(k): [list(x) for x in v[0]] + [["Consolidated", v[1]]] for k, v in seg.items()}}}
    VINTAGES.append(vin)
    prev = vin
    if os.environ.get("ETR_DEBUG"):
        print("VINTAGE", V, by, eps, eps_pub, rev, sh, vin["prev_fy_margin"], vin["groups"], gwh_pct, seg_pct, vin["fcf_b"])


# ── a Q4 print's full year (until its 10-K) ───────────────────────────────────────────────────────────────────────────────────────────
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    acc = next(a for (fy, q), a in RELEASES if (fy, q) == (pr["fy"], 4))
    p = REL_P[acc]
    y = pr["fy"]
    t, t0 = stmt(p, ytd(p, y)), stmt(p, ytd(p, y - 1))
    gwh = retail_gwh(p)
    prc, plab = nuclear_price(p)
    o = [x for x in YEAR[y] if x["release_fy"] == y][0]
    assert t["eps_cont"] == o["as_reported"], y
    if not o["recurring"]:
        its = "; ".join(f"{n} ({why_of(n)})" for n in o["items"]) or "none"
        e, enote = o["adjusted"], (f"FY{y % 100:02d} ${o['adjusted']:.2f} adjusted from the Q4 {y} release ({pr['source']}): its adjustments "
                                   f"({its}) are one-offs; as reported ${t['eps_cont']:.2f}; the 10-K replaces it")
    else:
        e, enote = t["eps_cont"], (f"FY{y % 100:02d} ${t['eps_cont']:.2f} GAAP from the Q4 {y} release ({pr['source']}); the 10-K "
                                   f"replaces it: {ONE_OFF_TESTS[str(y)]['note']}")
    yp = (prc[3], prc[4]) if prc and len(prc) == 6 and prc[3] is not None and prc[4] is not None else (None, None)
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
        "sales_growth": pct(t0["rev_k"], t["rev_k"]), "kwh_pct": pct(gwh[5], gwh[4]),
        "seg_pct": pct(yp[1], yp[0]) if yp[0] is not None else None,
        "price": yp[0], "gwh": gwh[4],
        "price_label": plab or "Entergy Wholesale Commodities' nuclear fleet price (n/r: no EWC table from the Q4 2023 release)",
        "raw": {"rev_k": t["rev_k"], "rev_prior_k": t0["rev_k"], "opinc_k": t["opinc_k"], "pretax_k": t["pretax_k"], "tax_k": t["tax_k"],
                "gwh": [gwh[5], gwh[4]], "price": [yp[1], yp[0]], "eps_as_reported": t["eps_cont"]}}
    if y in TENK:                     # a Q4 print's full year equals its 10-K's (asserted)
        assert round(STM[y][y]["rev_k"] / 1e6, 3) == pr["fy_actual"]["revenue_usd_b"] and STM[y][y]["eps"] == t["eps_cont"], (y, "10-K")
        assert GWH[y][y] == gwh[4], (y, "GWh")
    if os.environ.get("ETR_DEBUG"):
        print("FY_ACTUAL", y, e, pr["fy_actual"]["revenue_usd_b"], pr["fy_actual"]["margin"], pr["fy_actual"]["kwh_pct"],
              pr["fy_actual"]["seg_pct"], pr["fy_actual"]["tax_rate"])


# ── guides: every EPS range of the range, its basis decided ─────────────────────────────────────────────────────────────────────────
# (accession, exhibit, title) of the guide filings that are not earnings releases: the 8-Ks (Item 7.01) that affirm a year's range in numbers
EXTRA = {"0000065984-22-000100": ("8-K__etr-*.rows.txt", "Entergy SERI settlement update (8-K, Items 7.01 and 8.01)"),
         "0000065984-23-000047": ("8-K__etr-*.rows.txt", "Entergy UPSA complaint initial decision update (8-K, Items 7.01 and 8.01)")}
EXTRA_ID, EXTRA_P = {}, {}
for acc, (ex, title) in EXTRA.items():
    EXTRA_P[acc] = path(acc, ex)
    EXTRA_ID[acc] = source(acc, EXTRA_P[acc], title, "the affirmation of the year's adjusted EPS guidance range")

UNUSED = ("the company's adjusted EPS for 2022 still leaves out the whole Entergy Wholesale Commodities business, its own results (Palisades' "
          "revenues and costs to its May 2022 shutdown, decommissioning and trust earnings, the sale's gain), a business's recurring results "
          "(the 2004 Entergy-Koch Trading and Gulf South, the 2006 ENOI and the 2019-2021 reading), so the range gives no field and the last "
          "full year's EPS stands (the rollover rule); no GAAP range is published (the release's estimate of EWC's contribution to as-reported "
          "EPS is words beside a non-GAAP range, so nothing is derived)")
BA = "adjusted EPS: display only"
BU = ("the company's adjusted EPS, which from 2023 excludes only listed adjustments, each a one-off (the release's own words on the "
      "potential adjustments quoted below; the EWC business's wind down was completed in 2022, so no business's results are removed): used "
      "(the ACN rule, as the operational ranges of 2007-2008 and 2012-2018)")
GUIDES = []


def guide(fy, acc, starts, lo, hi, basis, words=None, unused=None, ewc=None, why=None, cut=None):
    """cut: the words of a sentence quoted only to the current year's range (the rest names later years' outlooks, not encoded: each
    year's own guide supersedes them before it is current, the ETR 2018-2021 reading), marked '...'."""
    p = REL_P.get(acc) or EXTRA_P[acc]
    sid = REL_ID.get(acc) or EXTRA_ID[acc]
    disp = " ".join(f"'{sent(p, s)}'" for s in starts) + (f" '{quote(p, cut)} ...'" if cut else "")
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" (")[0],
         "eps_lo": lo, "eps_hi": hi, "display": disp.strip(), "basis": basis}
    for v in (lo, hi):
        assert f"${v:.2f}" in g["display"], (acc, v)
    if why:
        g["basis"] += f"; '{sent(p, why)}'"
    if words:
        g["words"] = f"'{sent(p, words)}' (words: the last numeric range stands)"
    if unused:
        g["unused"] = unused + (f"; '{sent(p, ewc)}'" if ewc else "")
    GUIDES.append(g)


R = {f"{fy}Q{q}": a for (fy, q), a in RELEASES}
EW = "We currently estimate that the contribution of EWC to Entergy’s as-reported EPS will be approximately"
guide(2022, R["2021Q4"], ["Entergy initiated its 2022 adjusted EPS guidance range of $6.15 to $6.45."], 6.15, 6.45, BA, unused=UNUSED, ewc=EW)
guide(2022, R["2022Q1"], ["Entergy affirmed its 2022 adjusted EPS guidance range of $6.15 to $6.45."], 6.15, 6.45, BA, unused=UNUSED,
      ewc=EW if EW in full(REL_P[R["2022Q1"]]) else None)
guide(2022, "0000065984-22-000100", ["Entergy’s forward-looking adjusted earnings per share expectations take into account"], 6.15, 6.45, BA,
      unused=UNUSED, cut="Entergy affirms its previously disclosed adjusted earnings per share guidance range of $6.15 to $6.45 for 2022")
guide(2022, R["2022Q2"], ["Entergy affirmed its 2022 adjusted EPS guidance range of $6.15 to $6.45, and the company expects results to be in the "
                          "top half of the range."], 6.15, 6.45, BA, unused=UNUSED, ewc=EW if EW in full(REL_P[R["2022Q2"]]) else None)
guide(2022, R["2022Q3"], ["Entergy narrowed its 2022 adjusted EPS guidance to a range of $6.25 to $6.45."], 6.25, 6.45, BA, unused=UNUSED,
      ewc=EW if EW in full(REL_P[R["2022Q3"]]) else None)
POT = ["Potential adjustments include, among other things,", "Potential adjustments include"]


def pot(acc):
    t = full(REL_P[acc])
    s = next((x for x in POT if x in t), None)
    assert s, (acc, "no words on the potential adjustments: decide the guide's basis")
    return s


guide(2023, R["2022Q4"], ["Entergy initiated its 2023 adjusted EPS guidance range of $6.55 to $6.85."], 6.55, 6.85, BU, why=pot(R["2022Q4"]))
guide(2023, R["2023Q1"], ["Entergy affirmed its 2023 adjusted EPS guidance range of $6.55 to $6.85."], 6.55, 6.85, BU, why=pot(R["2023Q1"]))
guide(2023, "0000065984-23-000047", ["Based on this assumption, Entergy affirms its guidance and outlooks, as follows:",
                                     "•2023 adjusted earnings per share guidance range of $6.55 to $6.85;"], 6.55, 6.85,
      BU + "; the 8-K affirms the range of the Q4 2022 release")
guide(2023, R["2023Q2"], ["Entergy affirms its 2023 adjusted EPS guidance range of $6.55 to $6.85."], 6.55, 6.85, BU, why=pot(R["2023Q2"]))
guide(2023, R["2023Q3"], ["Entergy narrowed its 2023 adjusted EPS guidance to a range of $6.65 to $6.85."], 6.65, 6.85, BU, why=pot(R["2023Q3"]))
guide(2024, R["2023Q4"], ["Entergy initiated its 2024 adjusted EPS guidance range of $7.05 to $7.35."], 7.05, 7.35, BU, why=pot(R["2023Q4"]))
guide(2024, R["2024Q1"], ["Entergy affirmed its 2024 adjusted EPS guidance range of $7.05 to $7.35."], 7.05, 7.35, BU, why=pot(R["2024Q1"]))
guide(2024, R["2024Q2"], ["Entergy affirmed its 2024 adjusted EPS guidance range of $7.05 to $7.35."], 7.05, 7.35, BU, why=pot(R["2024Q2"]))
guide(2024, R["2024Q3"], ["Entergy narrowed its 2024 adjusted EPS guidance to a range of $7.15 to $7.35 (pre-split)."], 7.15, 7.35,
      BU + "; stated before the two-for-one split the release announces ('pre-split': the builder's split basis halves it from the split's "
           "effective day)",
      why=pot(R["2024Q3"]))
guide(2025, R["2024Q4"], ["Entergy initiated its 2025 adjusted earnings per share guidance range of $3.75 to $3.95."], 3.75, 3.95, BU,
      why=pot(R["2024Q4"]))
guide(2025, R["2025Q1"], ["Entergy affirmed its 2025 adjusted earnings per share guidance range of $3.75 to $3.95."], 3.75, 3.95, BU,
      why=pot(R["2025Q1"]))
guide(2025, R["2025Q2"], ["Entergy affirmed its 2025 adjusted earnings per share guidance range of $3.75 to $3.95."], 3.75, 3.95, BU,
      why=pot(R["2025Q2"]))
guide(2025, R["2025Q3"], ["Entergy narrowed its 2025 adjusted earnings per share guidance to a range of $3.85 to $3.95."], 3.85, 3.95, BU,
      why=pot(R["2025Q3"]))
guide(2026, R["2025Q4"], ["Entergy initiated its 2026 adjusted earnings per share guidance range of $4.25 to $4.45."], 4.25, 4.45, BU,
      why=pot(R["2025Q4"]))
guide(2026, R["2026Q1"], ["Entergy affirmed its 2026 adjusted earnings per share guidance range of $4.25 to $4.45."], 4.25, 4.45, BU,
      why=pot(R["2026Q1"]))
guide(2026, R["2026Q2"], ["Entergy affirmed its 2026 adjusted earnings per share guidance range of $4.25 to $4.45."], 4.25, 4.45, BU,
      why=pot(R["2026Q2"]))
guide(2026, R["2026Q3"], ["Entergy narrowed its 2026 adjusted earnings per share guidance to a range of $4.35 to $4.45."], 4.35, 4.45, BU,
      why=pot(R["2026Q3"]))
for g in GUIDES:                                # the 2023-2026 guides name no EWC exclusion
    if g["fy"] >= 2023:
        assert "EWC" not in g["basis"].split("used (the ACN")[1], g
        acc = SOURCES[g["source"]]["accession"]
        assert EW not in full(REL_P.get(acc) or EXTRA_P[acc]), (g["doc"], "an EWC estimate beside a 2023-2026 guide: decide")
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ── the dividend: the first filing read that states each new regular quarterly rate (the third-quarter releases; for 2025 the Q3 10-Q,
#    the release stating none) ───────────────────────────────────────────────────────────────────────────────────────────────────────────
DIVIDENDS = []
for key, rate, txt in (("2022Q3", 1.07, "$1.07"), ("2023Q3", 1.13, "$1.13"), ("2024Q3", 1.20, "$1.20"), ("2026Q3", 0.68, "68 cents")):
    pq, did = REL_P[R[key]], REL_ID[R[key]]
    DIVIDENDS.append({"published": SOURCES[did]["published"], "source": did, "quarterly": rate,
                      "note": "'" + sent(pq, f"Entergy’s Board of Directors declared a quarterly dividend of {txt} per share") + f"' ({did})"
                              + (" (before the two-for-one split the same release announces: $0.60 after it)" if rate == 1.20 else "")})
q25 = "0000065984-25-000132"
pq = path(q25, "10-Q__etr-*.rows.txt")
did = source(q25, pq, "Entergy Corporation Form 10-Q for the third quarter of 2025", "the regular quarterly dividend of $0.64")
assert "quarterly dividend" not in full(REL_P[R["2025Q3"]]).lower(), "the Q3 2025 release states a dividend: use it"
DIVIDENDS.append({"published": SOURCES[did]["published"], "source": did, "quarterly": 0.64,
                  "note": "'" + sent(pq, "On October 31, 2025, Entergy Corporation’s Board of Directors declared a common stock dividend of $0.64")
                          + f"' ({did})"})
DIVIDENDS.sort(key=lambda d: d["published"])

# ── the split: two-for-one, effective with trading on 2024-12-13 (the Q3 2024 release; Yahoo's split date) ───────────────────────────
ps, ss = REL_P[R["2024Q3"]], REL_ID[R["2024Q3"]]
SPLITS = [{"effective": SPLIT_DAY, "ratio": 2, "published": SOURCES[ss]["published"], "source": ss,
           "note": "'" + sent(ps, "Entergy’s Board of Directors approved a two-for-one stock split of Entergy’s common stock, effective with "
                                  "trading starting December 13, 2024.") + "' "
                   + "'" + sent(ps, "Trading is expected to commence on a split-adjusted basis at market open on December 13, 2024.") + f"' ({ss})"}]
p24 = REL_P[R["2024Q4"]]
sent(p24, "Entergy executed a two-for-one forward stock split that was effective with trading on December 13, 2024;")

# ── the listing: NYSE: ETR on every date (each 10-K's Item 5) ─────────────────────────────────────────────────────────────────────────
for fy in TENK:
    assert "under the ticker symbol ETR" in full(TK[fy]), fy
    sent(TK[fy], "The shares of Entergy Corporation")

# ── write: the 2008-2021 facts unchanged, the 2022-2026 facts appended ─────────────────────────────────────────────────────────────────
f["history_vintages"] = old["history_vintages"] + VINTAGES
f["prints"] = old["prints"] + PRINTS
f["guides"] = old["guides"] + GUIDES
f["dividends"] = old["dividends"] + DIVIDENDS
f["splits"] = old["splits"] + SPLITS
f["one_off_tests"] = {**old["one_off_tests"], **ONE_OFF_TESTS}
f["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
f["_doc"] = old["_doc"] + (" Extended to 2026 by retro/generators/etr/gen_etr_2226.py (retro/README.md, 'ETR 2022-2026'): 2021 and 2022 GAAP "
                           "(their adjustments still remove the EWC business's own results; each tested, 'one_off_tests', every line "
                           "summed); from 2023 the company's adjusted EPS, whose adjustments are all one-offs once the EWC wind down was "
                           "completed, and the adjusted guides of 2023-2026 as fields (2022's display only, 'unused'); the two-for-one "
                           "split effective 2024-12-13 ('splits': per-share facts published before it halved by the builder, prices as "
                           "traded); the merchant nuclear price n/r once the fleet is gone.")
for k in old:                           # every earlier fact is unchanged
    if k in ("history_vintages", "prints", "guides", "dividends", "splits"):
        assert f[k][:len(old[k])] == old[k], k
    elif k in ("sources", "one_off_tests"):
        assert all(f[k][s] == v for s, v in old[k].items()), k
    elif k != "_doc":
        assert f[k] == old[k], k
assert json.dumps(old, sort_keys=True) == OLD_TEXT
out = A.out or os.path.join(REPO, "retro", "facts", "ETR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_etr_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, "
      f"+{len(SPLITS)} split, {len(SOURCES)} sources; checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
