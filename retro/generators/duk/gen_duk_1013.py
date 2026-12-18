#!/usr/bin/env python3
"""Extend retro/facts/DUK.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2009 sheet (gen_duk.py; retro/README.md, "DUK", "DUK 2010-2013"): every raw figure from its own row by label,
every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist
written. Run (the downloads, CIK 1326160):

    python3 retro/tools/edgar.py index 1326160 <dir>
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/duk/gen_duk_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/DUK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_duk_1013.json

--facts-in is the 2008-2009 sheet (default: retro/facts/DUK.json, which must then hold no fact published in 2010 or later; the generator
refuses a sheet that already holds one). What it appends: four history vintages (the FY2009-FY2012 10-Ks; the years a 10-K's five-year data
no longer print carried from the latest earlier vintage with their own sources and publication dates, `carried_from`, `eps_published`,
`shares_published`); the sixteen earnings releases of Q4 2009 to Q3 2013 (each a print, the Q4 ones with their full year until the 10-K;
operating revenues, pre-tax income from continuing operations and net income from each release's condensed consolidated statement of
operations, a Q4 quarter being the year less the Q3 release's nine months; from Q1 2012 the segment measure is segment income, so U.S.
Franchised Electric and Gas EBIT is derived as the segment's operating income plus its other income and expenses, the old definition);
every adjusted EPS guidance range (display only) and the date from which a filing states that its measure removes the mark-to-market of
economic hedges ('basis_statements'); the dividend rates; the 1-for-3 reverse split of 2012-07-03 ('splits'); and, for the vintages, the
reading of the CLOUD theme on the 10-K's own words. Extending it (2014 on): a gen_duk_1417.py that reads this sheet, asserts every fact to
2013 unchanged and appends (the same pattern).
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/DUK.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DUK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_duk_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 1326160
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DUK.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
OLD_TEXT = json.dumps(old, sort_keys=True)
assert all(s["published"] < START for s in old["sources"].values()), "the input sheet already holds a fact of 2010 or later"
COMPANY = "Duke Energy Corporation"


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
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sentence(p, pattern):
    """The first sentence of the filing matching `pattern` (a regex), quoted and on the checklist."""
    m = re.search(r"[^.]*" + pattern + r"[^.]*\.", " ".join(lines(p)))
    assert m, (p, pattern)
    return quote(p, m.group(0).strip())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---", "―"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*\([a-z]\)(\s*\([a-z]\))*$")


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def canon(label):
    """A label with its '(Loss)' marks dropped: '(Loss) Income From Continuing Operations ...' reads as 'Income From Continuing ...'."""
    return re.sub(r"\s+", " ", re.sub(r"\((Loss|loss)\)\s*|\s*\((Loss|loss)\)(?=\s)", " ", label)).strip()


def row(p, labels, start=0, cols=None, stop=None):
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if (label_of(cells[0]) in labels or canon(label_of(cells[0])) in labels) and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def findp(p, prefix, start=0, nth=0, ci=False):
    f = (lambda x: x.lower().startswith(prefix.lower())) if ci else (lambda x: x.startswith(prefix))
    return [i for i, x in enumerate(lines(p)) if i >= start and f(x)][nth]


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})", when


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


PENDING = []


def source(acc, p, title, supports):
    PENDING.append((published(acc)[0], acc, p, title, supports))
    return acc


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)

# ── sources: the 10-Ks, the releases, the guidance and merger 8-Ks (ids DK18.. assigned in publication order below) ───────────────
TENK = {2009: ("0001193125-10-043083", "10-K__d10k.rows.txt"), 2010: ("0001193125-11-047229", "10-K__d10k.rows.txt"),
        2011: ("0001193125-12-085533", "10-K__d265218d10k.rows.txt"), 2012: ("0001326160-13-000009", "10-K__form10k.rows.txt")}
P_K = {fy: path(*v) for fy, v in TENK.items()}
for fy, (acc, _) in TENK.items():
    source(acc, P_K[fy], f"Duke Energy Corporation FY{fy} Form 10-K",
           f"five-year selected data {fy - 4}-{fy}, the statements of operations and cash flows, the segment note, Item 7's U.S. Franchised "
           "Electric and Gas table, Items 1, 1A and 5")
RELEASES = [((2009, 4), "0001193125-10-030419"), ((2010, 1), "0001193125-10-105367"), ((2010, 2), "0001193125-10-174496"),
            ((2010, 3), "0001193125-10-238829"), ((2010, 4), "0001193125-11-038391"), ((2011, 1), "0001193125-11-122837"),
            ((2011, 2), "0001193125-11-205499"), ((2011, 3), "0001193125-11-294015"), ((2011, 4), "0001193125-12-064346"),
            ((2012, 1), "0001193125-12-210024"), ((2012, 2), "0001193125-12-330265"), ((2012, 3), "0001193125-12-458871"),
            ((2012, 4), "0001193125-13-053348"), ((2013, 1), "0001193125-13-197473"), ((2013, 2), "0001193125-13-322925"),
            ((2013, 3), "0001193125-13-428929")]
REL_P, REL_ACC = {}, {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    REL_P[(fy, q)], REL_ACC[(fy, q)] = p, acc
    source(acc, p, f"Duke Energy Q{q} {fy} earnings release (8-K Item 2.02, exhibit 99.1)",
           f"Q{q} {fy} quarterly highlights (EPS, shares, dividends, U.S. Franchised Electric and Gas, GWh sales), the condensed "
           "consolidated statement of operations and the reconciliation of reported to adjusted earnings" + (", the full year" if q == 4 else ""))
G10 = "0001104659-10-007097"
P_G10 = path(G10, "8-K__*.rows.txt")
source(G10, P_G10, "Duke Energy 8-K of 2010-02-16 (Item 8.01): the investor and analyst meeting presentation",
       "the 2010 adjusted diluted EPS outlook range of $1.25 to $1.30")
SPLIT8K = "0001104659-11-048825"
P_SPL = path(SPLIT8K, "8-K__*.rows.txt")
source(SPLIT8K, P_SPL, "Duke Energy 8-K of 2011-08-26 (Item 5.07): the special meeting's vote on the merger proposals",
       "the shareholders' approval of the 1-for-3 reverse stock split in connection with the Progress Energy merger")
MERGE8K = "0001193125-12-293901"
P_M8 = path(MERGE8K, "8-K__*.rows.txt")
P_M99 = path(MERGE8K, "EX-99.2__*.rows.txt")
source(MERGE8K, P_M99, "Duke Energy 8-K of 2012-07-03 (Items 2.01, 5.03, 7.01, 8.01; exhibit 99.2): the Progress Energy merger completed",
       "the merger's completion, the 1-for-3 reverse stock split effected immediately before it, the combined 2012 guidance range")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def selected(p, fy):
    """Item 6's five-year selected data (FY2009-FY2011 10-Ks): {year: {rev_m, pt_m, tax_m, inc_m, eps, shares, div}}."""
    s = [i for i, x in enumerate(lines(p)) if x.startswith("Item 6. Selected Financial Data.")][-1]
    yrs_line = lines(p)[s + 1]
    yrs = [int(y) for y in re.findall(r"\b(\d{4})\b", yrs_line)][:5]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs_line)
    CHECK.setdefault(p, []).append(yrs_line)
    rev = row(p, "Total operating revenues", s, 5, s + 8)
    pt = row(p, "Income from continuing operations before income taxes", s, 5, s + 14)
    tax = row(p, "Income tax expense from continuing operations", s, 5, s + 15)
    inc = row(p, "Income from continuing operations", s, 5, s + 16)
    sh = row(p, "Weighted average—diluted", s, 5, s + 30)
    k = findp(p, "Income from continuing operations attributable to Duke Energy Corporation common shareholders", s)
    assert k < s + 34, (fy, k)
    eps = row(p, "Diluted", k, 5, k + 3)
    div = row(p, ["Dividends declared per share", "Dividends per share"], s, 5, s + 50)
    return {y: {"rev_m": rev[j], "pt_m": pt[j], "tax_m": tax[j], "inc_m": inc[j], "eps": eps[j], "shares": sh[j], "div": div[j]}
            for j, y in enumerate(yrs)}


SEL = {fy: selected(P_K[fy], fy) for fy in (2009, 2010, 2011)}


def selected12(p):
    """The FY2012 10-K: Item 6 gives revenue, continuing EPS and dividends for 2008-2012 (on the post-split basis); pre-tax income, tax,
    income from continuing operations and diluted shares come from the statement of operations (2010-2012)."""
    s = findp(p, "ITEM 6. SELECTED FINANCIAL DATA")
    yl = lines(p)[s + 1]
    assert [int(y) for y in re.findall(r"\b(\d{4})\b", yl)] == [2012, 2011, 2010, 2009, 2008], yl
    CHECK.setdefault(p, []).append(yl)
    rev = row(p, "Total operating revenues", s, 5, s + 5)
    k = findp(p, "Income from continuing operations attributable to Duke Energy Corporation common shareholders", s)
    eps = row(p, "Diluted", k, 5, k + 3)
    div = row(p, "Dividends declared per share", s, 5, s + 16)
    st = [i for i, x in enumerate(lines(p)) if x == "Income From Continuing Operations Before Income Taxes" or
          x.startswith("Income From Continuing Operations Before Income Taxes |")]
    st = [i for i in st if "| 2,451 | 2,465 | 2,210" in lines(p)[i]][0]
    pt = row(p, "Income From Continuing Operations Before Income Taxes", st, 3, st + 1)
    tax = row(p, ["Income Tax Expense From Continuing Operations", "Income Tax Expense from Continuing Operations"], st, 3, st + 2)
    inc = row(p, "Income From Continuing Operations", st, 3, st + 3)
    w = findp(p, "Weighted-average shares outstanding", st)
    sh = row(p, "Diluted", w, 3, w + 3)
    out = {}
    for j, y in enumerate([2012, 2011, 2010, 2009, 2008]):
        out[y] = {"rev_m": rev[j], "eps": eps[j], "div": div[j]}
        if j < 3:
            out[y].update(pt_m=pt[j], tax_m=tax[j], inc_m=inc[j], shares=sh[j])
    return out


SEL[2012] = selected12(P_K[2012])
assert [SEL[2009][y]["eps"] for y in (2005, 2006, 2007, 2008, 2009)] == [0.92, 0.91, 1.20, 1.01, 0.82], SEL[2009]
assert [SEL[2012][y]["eps"] for y in (2008, 2009, 2010, 2011, 2012)] == [3.03, 2.46, 2.99, 3.83, 3.01]
for fy in (2010, 2011):
    for y in (2010, 2011):
        if y in SEL[fy] and y in SEL[2012]:
            assert SEL[fy][y]["rev_m"] == SEL[2012][y]["rev_m"] and SEL[fy][y]["pt_m"] == SEL[2012][y]["pt_m"], (fy, y)


def segblock(p, year):
    """The segment note's rows for one year: {segment: unaffiliated revenues} and the consolidated total."""
    out = {}
    if "form10k" in p:          # FY2012: one row per measure, segments across
        s = find(p, f"Year Ended December 31, {year}", findp(p, "Business Segment Data"))
        hdr = [label_of(c) for c in lines(p)[s + 3].split("|")]
        assert hdr[:4] == ["(in millions)", "USFE&G", "Power", "Energy"], hdr
        v = row(p, "Unaffiliated revenues", s, 7, s + 6)
        names = ["U.S. Franchised Electric and Gas", "Commercial Power", "International Energy", "Total reportable", "Other", "Eliminations", "Total consolidated"]
        return dict(zip(names, v))
    # the block (from a 'U.S. Franchised Electric and Gas' row of seven columns to 'Total consolidated') whose total is the year's
    # operating revenues in Item 6; its year heading is one or two lines above it (a page header can fall between)
    for k in [i for i, x in enumerate(lines(p)) if label_of(x.split("|")[0]) == "U.S. Franchised Electric and Gas" and x.count("|") == 7]:
        head = [lines(p)[k - j].replace(" ", "") for j in range(1, 11)]
        head = [x for x in head if x.startswith("YearEndedDecember31,")]
        if not head or head[0] != f"YearEndedDecember31,{year}":
            continue
        out = {}
        for x in lines(p)[k:k + 14]:
            c = [y.strip() for y in x.split("|")]
            if len(c) >= 5:
                out[label_of(c[0])] = num(c[1])
            if label_of(c[0]) == "Total consolidated":
                break
        for x in lines(p)[k:k + 14]:
            CHECK.setdefault(p, []).append(x)
            if x.startswith("Total consolidated"):
                break
        return out                       # its total is asserted against Item 6 below
    raise AssertionError((p, year))


SEG = {fy: {y: segblock(P_K[fy], y) for y in (fy, fy - 1)} for fy in (2009, 2010, 2011, 2012)}
for fy in SEG:
    for y, b in SEG[fy].items():
        assert b["Total consolidated"] == SEL[fy][y]["rev_m"], (fy, y, b)


def usfeg_table(p, fy):
    """Item 7's U.S. Franchised Electric and Gas table: EBIT (derived as operating income plus other income and expense from the FY2012
    10-K, which prints segment income) and Duke Energy Carolinas GWh sales, for fy, fy-1 and fy-2."""
    s = [i for i, x in enumerate(lines(p)) if re.match(r"Duke Energy Carolinas.{0,2} GWh sales", x)][0]
    g = row(p, label_of(lines(p)[s].split("|")[0]), s, 5, s + 1)
    if fy < 2012:
        e = row(p, "EBIT", s - 3, 5, s)
    else:
        oi = row(p, "Operating income", s - 9, 5, s)
        ot = row(p, "Other income and expense, net", s - 9, 5, s)
        e = [oi[j] + ot[j] for j in range(5)]
    return {"ebit": {fy: e[0], fy - 1: e[1], fy - 2: e[3]}, "gwh": {fy: g[0], fy - 1: g[1], fy - 2: g[3]}}


UT = {fy: usfeg_table(P_K[fy], fy) for fy in (2009, 2010, 2011, 2012)}
assert UT[2009]["ebit"][2008] == old["history_vintages"][-1]["prev_fy_usfeg_m"], UT[2009]
# from 2012 the segment carries governance costs that Other carried before (the 8-K of 2012-04-09's footnote), so the EBIT derived from the
# FY2012 10-K for 2010-2011 is lower than the FY2011 10-K printed: a seam (each print compares two columns on one basis)
Q_GOV = quote(path("0001104659-12-024336", "EX-99.1__*.rows.txt"), "(a) Includes governance costs of $186 million in USFE&G, $24 million in Commercial Power, and $8 million in International Energy which were previously reflected in the Other Segment.")
assert (UT[2012]["ebit"][2011], UT[2011]["ebit"][2011]) == (2422, 2604), "the derived EBIT on the new allocation"


def cashflow(p):
    s = findp(p, "CASH FLOWS FROM OPERATING ACTIVITIES", 0, 0, True)
    g = lambda labels: row(p, labels, s, 3)[0]
    return {"ocf": g("Net cash provided by operating activities"), "capex": -g("Capital expenditures"),
            "div": -g("Dividends paid"), "cash": g(["Cash and cash equivalents at end of period"]),
            "rep": -g(["Repurchase of common shares", "Purchases of treasury shares"]) if any(
                label_of(x.split("|")[0]) in ("Repurchase of common shares", "Purchases of treasury shares") for x in lines(p)[s:s + 120]) else 0.0}


CF = {fy: cashflow(P_K[fy]) for fy in (2009, 2010, 2011, 2012)}

Q_BIZ = {2009: sentence(P_K[2009], r"Duke Energy Corporation \(collectively with its subsidiaries, Duke Energy\),? is an energy company"),
         2010: quote(P_K[2010], "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy) is an energy company primarily located in the Americas."),
         2011: quote(P_K[2011], "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy) is an energy company headquartered in Charlotte, North Carolina."),
         2012: quote(P_K[2012], "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy) is an energy company headquartered in Charlotte, North Carolina.")}
Q_CYC11 = quote(P_K[2011], "Duke Energy’s business model provides diversification between relatively stable regulated businesses like those in USFE&G, and the commodity cyclical and contracted businesses like Commercial Power and International Energy.")
CYC = {fy: [norm(m) for m in re.findall(r"[^.]*cyclical[^.]*\.", " ".join(lines(P_K[fy])))] for fy in P_K}
assert CYC[2009] == [] and CYC[2010] == [] and CYC[2011] == [Q_CYC11] and CYC[2012] == [], CYC
CLOUD = {fy: len(re.findall(r"\bcloud", " ".join(lines(P_K[fy])), re.I)) for fy in P_K}
assert all(v == 0 for v in CLOUD.values()), CLOUD
Q_GHG = {2009: quote(P_K[2009], "There is growing consensus that some form of regulation will be forthcoming at the federal level with respect to greenhouse gas emissions (including CO2) and such regulation could result in the creation of substantial additional costs in the form of taxes or emission allowances."),
         2010: quote(P_K[2010], "A subsequent EPA regulation of GHGs from mobile sources issued in 2010 resulted in GHGs being pollutants subject to regulation under the CAA, thereby subjecting newly constructed and modified stationary sources to CAA’s Prevention of Significant Deterioration (PSD) permitting program for increases in GHGs."),
         2011: quote(P_K[2011], "A subsequent EPA regulation of GHGs from mobile sources issued in 2010 resulted in GHGs being pollutants subject to regulation under the CAA, thereby subjecting newly constructed and modified stationary sources to the CAA’s Prevention of Significant Deterioration (PSD) permitting program for increases in GHGs."),
         2012: quote(P_K[2012], "The Duke Energy Registrants believe it is unlikely that legislation mandating reductions in GHG emissions or establishing a carbon tax will be passed by the 113th Congress which began on January 3, 2013.")}
Q_LIST = {fy: sentence(P_K[fy], r"common stock is listed for trading on the New York Stock Exchange") for fy in P_K}
BUSINESS = {2009: old["history_vintages"][-1]["business_line"], 2010: old["history_vintages"][-1]["business_line"],
            2011: old["history_vintages"][-1]["business_line"],
            2012: ("U.S. Franchised Electric and Gas (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky, Progress "
                   "Energy's from 2012-07-02; gas distribution in Ohio and Kentucky), Commercial Power (Midwest non-regulated generation and "
                   "renewables) and International Energy (Latin American generation)")}
Q_PGN = quote(P_K[2012], "Duke Energy’s consolidated financial statements include Progress Energy, Progress Energy Carolinas and Progress Energy Florida activity from July 2, 2012, forward.")
Q_RSPL = quote(P_K[2012], "All share and earnings per share amounts are presented as if the one-for-three reverse stock split had been effective at the beginning of the earliest period presented.")

# ── releases: the highlights, the statement of operations and the reconciliations ─────────────────────────────────────────────────
MONTH = {1: "March", 2: "June", 3: "September", 4: "December"}


def recon(p, fy, q, kind):
    end = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}[q]
    titles = ([f"{MONTH[q]} {fy} Quarter-to-date", f"{MONTH[q]} {fy} Quarter-to-Date", f"Three Months Ended {end}, {fy}"]
              if kind == "qtd" and q != 1 else
              [f"{MONTH[q]} {fy} Year-to-date", f"{MONTH[q]} {fy} Year-to-Date", f"Twelve Months Ended {end}, {fy}"]
              + ([f"Three Months Ended {end}, {fy}"] if q == 1 else []))
    s = next(i for i, x in enumerate(lines(p)) if x in titles)
    CHECK.setdefault(p, []).append(lines(p)[s])
    hdr = " ".join(lines(p)[s + 1:s + 5])
    eps = row(p, ["EARNINGS PER SHARE, DILUTED", "EARNINGS PER SHARE ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED",
                  "EPS ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED"], s, None, s + 40)[0]
    return eps, "MarktoMarket" in hdr.replace(" ", "").replace("-", ""), hdr


def statement(p, q):
    """The condensed consolidated statement of operations: (operating revenues, pre-tax income from continuing operations, net income
    attributable to Duke) per column (quarter, year-ago quarter[, year to date, year-ago year to date]; a Q4 release: the years)."""
    s = findp(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS", 0, 0, True) if any(
        x.upper().startswith("CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS") for x in lines(p)) else findp(p, "CONSOLIDATED STATEMENTS OF OPERATIONS")
    n = {1: 2, 2: 4, 3: 4, 4: None}[q]
    rv = row(p, ["Total operating revenues", "Operating Revenues"], s, n, s + 30)
    pt = row(p, ["Income From Continuing Operations Before Income Taxes", "Income Before Income Taxes"], s, n, s + 45)
    ni = row(p, "Net Income Attributable to Duke Energy Corporation", s, n, s + 52)
    return rv, pt, ni


def hl(p, fy, q):
    s = find(p, "QUARTERLY HIGHLIGHTS")
    n = 2 if q == 1 else 4
    k = findp(p, "COMMON STOCK DATA", s, 0, True)
    eps = row(p, "Diluted", k, n, k + 4)
    sh = row(p, "Diluted", findp(p, "Weighted-Average Shares Outstanding", s), n)
    dv = row(p, ["Dividends Per Share", "Dividends Declared Per Share"], s, n)
    u = find(p, "U.S. FRANCHISED ELECTRIC AND GAS", s)
    if any(label_of(x.split("|")[0]) == "EBIT" for x in lines(p)[u:u + 8]):
        ue, ebit_from = row(p, "EBIT", u, n, u + 8), "the segment's EBIT row"
    else:
        oi = row(p, ["Operating Income", "Operating Income (Loss)"], u, n, u + 6)
        ot = row(p, "Other Income and Expenses", u, n, u + 7)
        ue, ebit_from = [oi[j] + ot[j] for j in range(n)], "the segment's operating income plus its other income and expenses (EBIT, the old definition)"
    gw = row(p, "Duke Energy Carolinas GWh sales", u, n, u + 14)
    hrev = None
    i = [j for j, x in enumerate(lines(p)[s:s + 40]) if x.upper() == "INCOME"]
    if i:
        try:
            hrev = row(p, "Operating Revenues", s + i[0], n, s + i[0] + 2)
        except AssertionError:
            hrev = None
    return {"eps": eps, "sh": sh, "div": dv, "ue": ue, "gw": gw, "ebit_from": ebit_from, "hrev": hrev}


NEXT = {(2009, 4): "Q1 2010 print (early May)", (2010, 1): "Q2 2010 print (early August)", (2010, 2): "Q3 2010 print (late October or early November)",
        (2010, 3): "Q4 2010 print (February)", (2010, 4): "Q1 2011 print (early May)", (2011, 1): "Q2 2011 print (early August)",
        (2011, 2): "Q3 2011 print (early November)", (2011, 3): "Q4 2011 print (February)", (2011, 4): "Q1 2012 print (early May)",
        (2012, 1): "Q2 2012 print (early August)", (2012, 2): "Q3 2012 print (early November)", (2012, 3): "Q4 2012 print (February)",
        (2012, 4): "Q1 2013 print (early May)", (2013, 1): "Q2 2013 print (early August)", (2013, 2): "Q3 2013 print (early November)",
        (2013, 3): "Q4 2013 print (February)"}
ST, HLS = {}, {}
for k in REL_P:
    ST[k] = statement(REL_P[k], k[1])
    HLS[k] = hl(REL_P[k], *k)

PRINTS = []
for (fy, q), acc in RELEASES:
    p = REL_P[(fy, q)]
    day, filed, when = published(acc)
    h = HLS[(fy, q)]
    rv, pt, ni = ST[(fy, q)]
    if q == 4:      # the year less the Q3 release's nine months (both years' columns)
        rv9, pt9, ni9 = ST[(fy, 3)] if (fy, 3) in ST else (None, None, None)
        if rv9 is None:                                   # Q4 2009: the Q3 2009 release is in the 2008-2009 sheet's filings
            assert h["hrev"] is not None
            rev, revp = h["hrev"][0], h["hrev"][1]
            seg_q = None
        else:
            rev, revp = rv[0] - rv9[2], rv[1] - rv9[3]
        fig_src = "the year in the release's statement of operations less the Q3 release's nine months"
    else:
        rev, revp = rv[0], rv[1]
        fig_src = "the release's condensed consolidated statement of operations"
    if h["hrev"] is not None:
        assert (rev, revp) == (h["hrev"][0], h["hrev"][1]), (fy, q, rev, revp, h["hrev"])
    if q == 4 and (fy, 3) not in ST:
        # Q4 2009: pre-tax and net income from the highlights' quarter columns (the release's EBIT table and income section)
        ptq = row(p, "Income From Continuing Operations Before Income Taxes", find(p, "EBIT BY BUSINESS SEGMENT"), 4)
        niq = row(p, "Net Income Attributable to Duke Energy Corporation", find(p, "QUARTERLY HIGHLIGHTS"), 4)
        ptv, ptp, niv, nip = ptq[0], ptq[1], niq[0], niq[1]
        assert (ptq[2], niq[2]) == (pt[0], ni[0]), (ptq, pt)
        fig_src = "the release's quarterly highlights (the year agreeing with its statement of operations)"
    elif q == 4:
        ptv, ptp, niv, nip = pt[0] - pt9[2], pt[1] - pt9[3], ni[0] - ni9[2], ni[1] - ni9[3]
    else:
        ptv, ptp, niv, nip = pt[0], pt[1], ni[0], ni[1]
    e_now, m_now, _ = recon(p, fy, q, "qtd")
    e_pri, m_pri, _ = recon(p, fy - 1, q, "qtd")
    mtm_def = "includes the impact of special items and the mark-to-market impacts of economic hedges in the Commercial Power segment" in " ".join(lines(p)) \
        or "Mark-to-market adjustments reflect the mark-to-market impact of derivative contracts" in " ".join(lines(p))
    assert (m_now or m_pri) and mtm_def, (fy, q, "the adjusted measure removes the mark-to-market of economic hedges")
    eq, eqp = h["eps"][0], h["eps"][1]
    m, m0 = ptv / rev * 100, ptp / revp * 100
    split_note = " (both on the post-split basis, the release's own year-ago figure restated for the 1-for-3 reverse split)" if (fy, q) >= (2012, 2) else ""
    note = (f"reported diluted EPS from continuing operations ${eq:.2f} vs ${eqp:.2f}{split_note} (the release's highlights); the release's "
            f"adjusted ${e_now:.2f} vs ${e_pri:.2f} also removes the mark-to-market of Commercial Power's economic hedges, a recurring "
            f"mark, so the reported figure stands")
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day,
          "source": acc,
          "raw": {"rev_m": rev, "rev_prior_m": revp, "usfeg_m": h["ue"][0], "usfeg_prior_m": h["ue"][1], "gwh": h["gw"][0],
                  "gwh_prior": h["gw"][1], "pt_m": ptv, "pt_prior_m": ptp, "ni_m": niv, "ni_prior_m": nip},
          "sales_b": round(rev / 1000, 3), "sales_pct": pct(revp, rev), "usfeg_pct": pct(h["ue"][1], h["ue"][0]),
          "gwh_pct": pct(h["gw"][1], h["gw"][0]), "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": eqp, "eps_pct": pct(eqp, eq) if eqp > 0 else round(round((eq - eqp) / abs(eqp) * 100, 2), 1), "eps_basis": "as-reported", "eps_gaap": eq, "eps_gaap_prior": eqp,
          "eps_op": e_now, "eps_op_prior": e_pri, "op_measure": "adjusted",
          "diluted_shares_m": h["sh"][0], "next_print": NEXT[(fy, q)], "eps_note": note,
          "figures_source": fig_src + f"; U.S. Franchised Electric and Gas EBIT from {h['ebit_from']}"}
    if eqp < 0:
        pr["eps_note"] += (f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value ((${eq:.2f} - ${eqp:.2f}) / "
                           f"${abs(eqp):.2f}; the CAT and SPGI rule)")
    PRINTS.append(pr)

# Q4 full years (until the 10-K)
for pr in PRINTS:
    fy, q = pr["fy"], pr["q"]
    if q != 4:
        continue
    h = HLS[(fy, 4)]
    rv, pt, ni = ST[(fy, 4)]
    rev, revp = rv[0], rv[1]
    m = pt[0] / rev * 100
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": h["eps"][2], "eps_basis": "as-reported",
         "normalization_note": (f"FY{fy % 100:02d} reported diluted EPS from continuing operations ${h['eps'][2]:.2f} from the Q4 {fy} release "
                                f"({pr['source']}): the release's adjusted figure also removes the mark-to-market of Commercial Power's "
                                "economic hedges, a recurring mark, so the reported figure stands; the 10-K replaces it"),
         "restates": {}, "revenue_usd_b": round(rev / 1000, 3), "diluted_shares_m": h["sh"][2], "margin": round(m, 2),
         "margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes ${pt[0]:,.0f}M on "
                        f"operating revenues ${rev:,.0f}M (the release's statement of operations, {pr['source']})",
         "sales_growth": pct(revp, rev), "usfeg_pct": pct(h["ue"][3], h["ue"][2]), "usfeg_m": h["ue"][2], "gwh_pct": pct(h["gw"][3], h["gw"][2]),
         "carried_note": "the tax rate for the EPS check stays the vintage's: the release prints no tax note",
         "raw": {"rev_m": [revp, rev], "pt_m": pt[0], "usfeg_m": [h["ue"][3], h["ue"][2]], "gwh": [h["gw"][3], h["gw"][2]]}}
    pr["fy_actual"] = a

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLDV = old["history_vintages"][-1]          # the FY2008 vintage


def groups(fy):
    b, b0 = SEG[fy][fy], SEG[fy][fy - 1]
    names = ["U.S. Franchised Electric and Gas", "Commercial Power", "International Energy"]
    out, rest, rest0 = [], b["Total consolidated"], b0["Total consolidated"]
    for n in names:
        a, a0 = b[n], b0[n]
        rest, rest0 = rest - a, rest0 - a0
        out.append([n, round(a / 1000, 3), pct(a0, a)])
    out.append(["Other and eliminations", round(rest / 1000, 3), pct(rest0, rest) if rest0 > 0 and rest > 0 else None])
    return out


V_SRC = {}
VINTAGES = []
prev = OLDV
prev_pub = {}         # year -> (value, source id, publication date) for eps, revenue and shares carried
for fy in (2009, 2010, 2011, 2012):
    acc = TENK[fy][0]
    S_ = SEL[fy]
    last = fy
    pub_day = published(acc)[0]
    eps, eps_src, eps_pub = {}, {}, {}
    rev, rev_src = {}, {}
    sh, sh_src, sh_pub = {}, {}, {}
    # carried first, then this 10-K's own years
    for y, v in prev["eps_normalized"].items():
        eps[y], eps_src[y] = v, prev["eps_sources"][y]
        eps_pub[y] = prev.get("eps_published", {}).get(y, prev["published"])
    for y, v in prev["revenue_usd_b"].items():
        rev[y], rev_src[y] = v, prev["revenue_sources"][y]
    for y, v in prev["diluted_shares_m"].items():
        sh[y], sh_src[y] = v, prev.get("shares_sources", {}).get(y, prev["sources"][0])
        sh_pub[y] = prev.get("shares_published", {}).get(y, prev["published"])
    for y, d in S_.items():
        ys = str(y)
        if ys in ("2006", "2007"):
            pass                                         # the company's ongoing figures, carried (one-offs only)
        else:
            eps[ys], eps_src[ys], eps_pub[ys] = d["eps"], acc, pub_day
        rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 3), acc
        if "shares" in d:
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares"], acc, pub_day
    keep = lambda dd: {k: v for k, v in dd.items() if int(k) > last - 10 or k == "2003" and False}
    eps, eps_pub = keep(eps), keep(eps_pub)
    rev = {k: v for k, v in rev.items() if int(k) > last - 10 or k == "2003"}
    sh, sh_pub = keep(sh), keep(sh_pub)
    eps_src = {k: eps_src[k] for k in eps}
    rev_src = {k: rev_src[k] for k in rev}
    sh_src = {k: sh_src[k] for k in sh}
    pt_last, rev_last = S_[last]["pt_m"], S_[last]["rev_m"]
    m = pt_last / rev_last * 100
    cf = CF[fy]
    ue = UT[fy]
    if fy == 2011:
        cyc_txt = f"'{Q_CYC11}' ({acc}), read as the regulated franchise, by far the larger business, being the stable one"
    else:
        cyc_txt = f"no sentence of the FY{fy} 10-K calls a business of Duke's cyclical (asserted)"
    why = (f"'{Q_BIZ[fy]}' ({acc}); {cyc_txt}; the greenhouse gas words: '{Q_GHG[fy]}' ({acc})"
           + (f"; '{Q_PGN}' ({acc})" if fy == 2012 else ""))
    norm_note = ("EPS: GAAP diluted EPS from continuing operations attributable to Duke's common shareholders, each year from the latest "
                 "filing that reports it (2004-2005 and 2008 on), the company's ongoing figures for 2006 ($0.99, DK7) and 2007 ($1.24, DK15) "
                 "as decided in 2008 (every item they exclude a one-off); from 2008 the company's adjusted measure also removes the "
                 "mark-to-market of Commercial Power's economic hedges, a recurring mark, so it is unused")
    if fy == 2012:
        norm_note += ("; the FY2012 10-K prints every year on the post-split basis ('" + Q_RSPL + "'), the years it no longer prints "
                      "carried and restated by the split rule from their own publication dates")
    v = {"published": pub_day, "sources": [acc], "company": COMPANY, "exchange": "NYSE", "business_line": BUSINESS[fy],
         "fy_label": f"FY{last % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(int(min(eps)), last + 1)},
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub,
         "eps_excluded": dict(prev["eps_excluded"]), "normalization": norm_note,
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src, "shares_published": sh_pub,
         "shares_note": f"weighted average diluted shares, each year from the latest filing that reports it ({acc} for its own years)",
         "carried_from": {k: eps_src[k] for k in eps if eps_src[k] != acc},
         "prev_fy_margin": round(m, 2),
         "prev_fy_margin_note": f"FY{last % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes "
                                f"${pt_last:,.0f}M on operating revenues ${rev_last:,.0f}M ({acc})",
         "check_pretax_margin": round(m, 2),
         "check_pretax_note": f"FY{last % 100:02d} income from continuing operations before income taxes ${pt_last:,.0f}M on ${rev_last:,.0f}M ({acc})",
         "tax_rate": round(S_[last]["tax_m"] / pt_last, 3),
         "tax_note": f"FY{last % 100:02d} income tax expense ${S_[last]['tax_m']:,.0f}M on pre-tax ${pt_last:,.0f}M ({acc})",
         "prev_fy_sales_growth": pct(S_[last - 1]["rev_m"], rev_last),
         "prev_fy_usfeg_m": ue["ebit"][last], "prev_fy_usfeg_pct": pct(ue["ebit"][last - 1], ue["ebit"][last]),
         "prev_fy_gwh_pct": pct(ue["gwh"][last - 1], ue["gwh"][last]),
         "dividend_annual": S_[last]["div"],
         "dividend_note": f"FY{last % 100:02d} dividends declared per share ${S_[last]['div']:.2f} (Item 6 of {acc})",
         "cash_b": round(cf["cash"] / 1000, 3), "fcf_b": round((cf["ocf"] - cf["capex"]) / 1000, 3), "fcf_label": f"FY{last % 100:02d}",
         "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less capital expenditures ${cf['capex']:,.0f}M ({acc})",
         "cash_return_text": (f"repurchases of common shares ${cf['rep']:,.0f}M and dividends paid ${cf['div']:,.0f}M in {last} ({acc} cash flows)"
                              if cf["rep"] else f"dividends paid ${cf['div']:,.0f}M in {last}, no share repurchases ({acc} cash flows)"),
         "groups": groups(fy),
         "groups_basis": f"FY{last % 100:02d} unaffiliated revenues by segment ({acc}'s segment note; Other and eliminations the rest of the total)",
         "margin_signal_name": "Pre-tax margin", "why": why,
         "listing_quote": Q_LIST[fy],
         "theme_note": f"the FY{fy} 10-K does not contain the word 'cloud' (asserted)"}
    assert all(int(y) > 2003 for y in v["eps_normalized"]), v["eps_normalized"]
    VINTAGES.append(v)
    prev = v

# the one-off tests on the years kept at GAAP: each year's special items, as the Q4 release's year-to-date reconciliation lists them
def special_items(fy):
    p = REL_P[(fy, 4)]
    s = next(i for i, x in enumerate(lines(p)) if x in (f"December {fy} Year-to-Date", f"December {fy} Year-to-date", f"Twelve Months Ended December 31, {fy}"))
    hdr = lines(p)[s + 2] if "Adjusted" in lines(p)[s + 2] else lines(p)[s + 3]
    CHECK.setdefault(p, []).append(hdr)
    eps = row(p, ["EPS ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED", "EARNINGS PER SHARE ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED"], s, None, s + 40)
    names = [c.strip() for c in hdr.split("|")]
    return dict(zip(names, eps)), hdr


TESTS = {}
for fy in (2009, 2010, 2011, 2012):
    items, hdr = special_items(fy)
    one_offs = {k: v for k, v in items.items() if "MarktoMarket" not in k.replace(" ", "").replace("-", "") and k not in ("AdjustedEarnings", "TotalAdjustments", "ReportedEarnings")
                and not k.startswith("Discontinued")}
    net = -sum(one_offs.values())
    rep = HLS[(fy, 4)]["eps"][2]
    assert net < rep and -net < rep, (fy, net, rep)      # under the AAPL FY2002 test (charges against income) and its mirror
    TESTS[str(fy)] = {"items_per_share": one_offs, "net_charges_per_share": round(net, 2), "eps_continuing": rep, "quote": hdr,
                      "source": REL_ACC[(fy, 4)],
                      "note": (f"FY{fy}'s special items per diluted share (the Q4 release's year-to-date reconciliation, the economic hedges "
                               f"and discontinued operations left out) net ${net:.2f} of charges against reported diluted EPS from continuing "
                               f"operations of ${rep:.2f}: far from the AAPL FY2002 test and its mirror, so the year is kept at GAAP")}

# ── guides (display only) and the basis statements ───────────────────────────────────────────────────────────────────────────────
Q_G10 = quote(P_G10, "Additionally, the presentation will include a discussion of the Company’s 2010 per share earnings outlook of $1.25 to $1.30, based upon adjusted diluted earnings.")
Q_G10b = quote(REL_P[(2010, 2)], "2010 adjusted diluted earnings per share (EPS) outlook range increased from $1.25 - $1.30 to $1.30 - $1.35")
Q_G10c = quote(REL_P[(2010, 3)], "Company increases 2010 adjusted diluted EPS outlook range from $1.30 - $1.35 to $1.40 - $1.45")
Q_G11 = quote(REL_P[(2010, 4)], "The company has established its 2011 adjusted diluted earnings guidance range at $1.35 to $1.40 per share.")
Q_G11b = quote(REL_P[(2011, 3)], "Adjusted Diluted EPS Outlook Range for 2011 Increased to $1.40-$1.45 per share")
Q_G12 = quote(REL_P[(2011, 4)], "The company has established its 2012 adjusted diluted EPS guidance range at $1.40 to $1.45. This range does not contemplate the effects of the proposed Progress Energy merger.")
Q_G12b = quote(P_M99, "The combined company continues to target a 2012 adjusted diluted EPS guidance range of $4.20 to $4.35.")
Q_G13 = quote(REL_P[(2013, 1)], "Company affirms its 2013 adjusted earnings guidance range of $4.20 to $4.45 per share")
Q_G13b = quote(REL_P[(2013, 3)], "Company narrows its 2013 adjusted diluted earnings guidance range from $4.20 to $4.45 per share to $4.25 to $4.45 per share")
Q_ADJ = quote(P_G10, "Additionally, the presentation will include a discussion of the Company’s 2010 per share earnings outlook of $1.25 to $1.30, based upon adjusted diluted earnings.")
Q_DEF = {k: quote(REL_P[k], "The most directly comparable GAAP measure for adjusted diluted EPS is reported diluted EPS from continuing operations attributable to Duke Energy Corporation common shareholders, which includes the impact of special items and the mark-to-market impacts of economic hedges in the Commercial Power segment.")
         for k in ((2010, 4), (2011, 4), (2012, 4))}
Q_MTM09 = quote(REL_P[(2009, 4)], "Mark-to-market adjustments reflect the mark-to-market impact of derivative contracts, which is recognized in GAAP earnings immediately as such derivative contracts do not qualify for hedge accounting or regulatory accounting treatment, used in Duke Energy’s hedging of a portion of the economic value of its generation assets in the Commercial Power segment.")
BASIS = "adjusted diluted EPS (special items and the mark-to-market of Commercial Power's economic hedges excluded)"
GUIDE_LIST = [
    (2010, G10, "the 8-K of 2010-02-16", 1.25, 1.30, Q_G10),
    (2010, REL_ACC[(2010, 2)], "the Q2 2010 release", 1.30, 1.35, Q_G10b),
    (2010, REL_ACC[(2010, 3)], "the Q3 2010 release", 1.40, 1.45, Q_G10c),
    (2011, REL_ACC[(2010, 4)], "the Q4 2010 release", 1.35, 1.40, Q_G11),
    (2011, REL_ACC[(2011, 3)], "the Q3 2011 release", 1.40, 1.45, Q_G11b),
    (2012, REL_ACC[(2011, 4)], "the Q4 2011 release", 1.40, 1.45, Q_G12),
    (2012, MERGE8K, "the 8-K of 2012-07-03", 4.20, 4.35, Q_G12b),
    (2013, REL_ACC[(2013, 1)], "the Q1 2013 release", 4.20, 4.45, Q_G13),
    (2013, REL_ACC[(2013, 3)], "the Q3 2013 release", 4.25, 4.45, Q_G13b),
]
GUIDES = [{"fy": fy, "published": published(acc)[0], "source": acc, "doc": doc, "eps_lo": lo, "eps_hi": hi, "display": f"'{q_}'",
           "basis": BASIS} for fy, acc, doc, lo, hi, q_ in GUIDE_LIST]
BASIS_STATEMENTS = []
for fy in (2010, 2011, 2012, 2013):
    g = next(x for x in GUIDES if x["fy"] == fy)
    BASIS_STATEMENTS.append({"fy": fy, "published": g["published"], "source": g["source"], "quote": g["display"].strip("'"),
                             "note": (f"the {fy} range is on adjusted diluted EPS, which also excludes the mark-to-market of Commercial "
                                      f"Power's economic hedges ('{Q_MTM09}', the Q4 2009 release), a recurring mark (the NEE, WMB and AEP "
                                      "reading of such marks); no GAAP range is published, so the last full year's EPS stands (the "
                                      "rollover rule, the D 2008 encoding)")})

# ── dividends ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DIVIDENDS = []
for pr in PRINTS:
    h = HLS[(pr["fy"], pr["q"])]
    if pr["q"] == 3 or h["div"][0] == 0:
        continue
    if pr["q"] == 2:
        base = round(h["div"][2] - h["div"][0], 4)
        rate = round(h["div"][0] - base, 4)
        note = (f"the {pr['quarter']} release's ${h['div'][0]:.3f} for the quarter is two declarations, the ${base:.3f} rate (the six "
                f"months' ${h['div'][2]:.3f} less the quarter's) and the raised ${rate:.3f} ({pr['source']}): ${rate * 4:.2f} a year")
    else:
        rate = h["div"][0]
        note = f"the {pr['quarter']} release's dividends per share for the quarter ${rate:.3f} ({pr['source']}): ${rate * 4:.2f} a year"
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate, "note": note})
assert [d["quarterly"] for d in DIVIDENDS] == [0.24, 0.24, 0.245, 0.245, 0.245, 0.25, 0.25, 0.25, 0.765, 0.765, 0.78], [d["quarterly"] for d in DIVIDENDS]

# ── the reverse split ────────────────────────────────────────────────────────────────────────────────────────────────────────────
Q_SPV = quote(P_SPL, "Proposal to approve the amendment of the amended and restated certificate of incorporation of Duke Energy to provide for a 1-for-3 reverse stock split with respect to the issued and outstanding Duke Energy common stock in connection with the Merger")
Q_SP = quote(P_M8, "Effective immediately prior to the effective time of the Merger, Duke Energy amended its Amended and Restated Certificate of Incorporation to provide for a 1-for-3 reverse stock split with respect to the issued and outstanding Duke Energy Common Stock (the “Reverse Stock Split”).")
Q_SP2 = quote(P_M99, "Due to the effect of the 1-for-3 reverse stock split, which was completed in connection with this merger transaction, this guidance range is the equivalent of $4.20 to $4.35 per share.")
Q_LIST12 = quote(P_M99, "Duke Energy will trade on the New York Stock Exchange under the symbol DUK.")
SPLITS = [{"effective": "2012-07-03", "ratio": 1 / 3, "per_share_multiplier": 3, "published": published(MERGE8K)[0], "source": MERGE8K,
           "approved": published(SPLIT8K)[0], "approved_source": SPLIT8K,
           "note": (f"'{Q_SP}' ({MERGE8K}); approved by the shareholders on 2011-08-23 ('{Q_SPV}', {SPLIT8K}); Yahoo's 1-for-3 factor of "
                    "2012-07-03, the first day DUK traded on the new basis; every per-share fact published before it times 3, every share "
                    "count divided by 3, each by its own filing's date; prices as traded")}]

# ── sources: ids in publication order ────────────────────────────────────────────────────────────────────────────────────────────
start_id = max(int(k[2:]) for k in old["sources"]) + 1
ID = {}
for i, (day, acc, p, title, supports) in enumerate(sorted(PENDING, key=lambda x: (x[0], FILINGS[x[1]][1]))):
    sid = f"DK{start_id + i}"
    ID[acc] = sid
    d, filed, _ = published(acc)
    SOURCES[sid] = {"published": d, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}


def remap(x):
    if isinstance(x, dict):
        return {k: remap(v) for k, v in x.items()}
    if isinstance(x, list):
        return [remap(v) for v in x]
    if isinstance(x, str):
        for acc, sid in ID.items():
            x = x.replace(acc, sid)
        return x
    return x


PRINTS, VINTAGES, GUIDES, BASIS_STATEMENTS, DIVIDENDS, SPLITS, TESTS = map(remap, (PRINTS, VINTAGES, GUIDES, BASIS_STATEMENTS, DIVIDENDS, SPLITS, TESTS))

f = json.loads(json.dumps(old))
f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] += VINTAGES
f["prints"] += PRINTS
f["guides"] += GUIDES
f["basis_statements"] += BASIS_STATEMENTS
f["dividends"] += DIVIDENDS
f["splits"] += SPLITS
f["one_off_tests"].update(TESTS)
f["listings"][0]["note_later"] = f"'{Q_LIST12}' ({ID[MERGE8K]}, the merger's completion)"
f["no_change_8k"] = [{"published": published(a)[0], "accession": a, "note": t} for a, t in (
    ("0001104659-12-024336", "recasts the 2010-2011 segment income statements on the new segment measure (net income basis): segment data only, no vintage"),
    ("0001104659-12-038435", "the First Quarter 2012 Statistical Supplement: segment reconciliation only, no print"),
    ("0001104659-12-059280", "the Second Quarter 2012 Statistical Supplement: segment reconciliation only, no print"),
    ("0001104659-12-081348", "the Third Quarter 2012 Statistical Supplement: segment reconciliation only, no print"),
    ("0001104659-13-021542", "the 2012 Statistical Supplement: segment reconciliation only, no vintage"),
    ("0001104659-13-043187", "the First Quarter 2013 Statistical Supplement: supplemental detail, no print"),
    ("0001104659-13-065347", "the Second Quarter 2013 Statistical Supplement (Item 2.02): supplemental detail, no print"),
    ("0001104659-13-085450", "the Third Quarter 2013 Statistical Supplement (Item 2.02): supplemental detail, no print"))]
f["price_basis"] = ("Yahoo DUK, split-adjusted: Yahoo's 1-for-3 reverse split of 2012-07-03 is the 'splits' record (before it Yahoo's series "
                    "times 1/3, the price as traded; per-share facts published before it times 3 on dates from it), and its 10000:5811 "
                    "factor of 2007-01-03 is the Spectra Energy distribution, undone for the days before it (prices as traded); the 2001 "
                    "two-for-one split precedes every fact")
for k, v in old.items():                     # every earlier fact unchanged
    if k in ("price_basis", "listings"):
        continue
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k not in ("sources", "one_off_tests"):
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
assert {k: v for k, v in f["listings"][0].items() if k != "note_later"} == old["listings"][0]
f["_doc"] = old["_doc"] + (" The 2010-2013 facts were appended by retro/generators/duk/gen_duk_1013.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'DUK 2010-2013'): the 1-for-3 reverse split of 2012-07-03 is a 'splits' record; a vintage carries "
                           "the years its 10-K no longer prints with their own sources and dates ('carried_from', 'eps_published', "
                           "'shares_published'); 'no_change_8k' lists the segment recasts and statistical supplements read that add no fact.")
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
out = A.out or os.path.join(REPO, "retro", "facts", "DUK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_duk_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["release_time"], p["eps_q"], p["eps_q_prior"], p["sales_pct"], p["usfeg_pct"], p["gwh_pct"],
          p["margin_bp"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_usfeg_pct"], v["prev_fy_gwh_pct"], v["prev_fy_margin"])
for k, t in TESTS.items():
    print(k, t["net_charges_per_share"], t["eps_continuing"])
