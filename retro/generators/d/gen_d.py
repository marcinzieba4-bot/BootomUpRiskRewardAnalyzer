#!/usr/bin/env python3
"""Generate retro/facts/D.json (2008-2009) from Dominion Resources, Inc.'s own filings (edgar.py's converted rows and the raw text of
the pre-2001 annual reports).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its own
filing, every growth rate, margin, tax rate and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are read (the last one is the 8-K of 2009-11-05). Run (the
downloads, CIK 715957):

    edgar.py index 715957 <dir>
    edgar.py fetch 715957 <dir> --from 1998-01-01 --to 2010-03-15 --forms 10-K 10-K405 10-K/A
    edgar.py fetch 715957 <dir> --from 2006-10-01 --to 2010-02-01 --forms 8-K 8-K/A
    edgar.py fetch 715957 <dir> --from 1999-01-01 --to 2006-12-31 --acc 0000715957-02-000007 0000715957-03-000014 \
        0000715957-04-000004 0000715957-05-000002 0000715957-06-000002          # the Q4 releases of 2001-2005
    python3 -I retro/generators/d/gen_d.py --filings <dir> [--out retro/facts/D.json] [--checklist <dir>/checklist_d.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_d.json

What the sheet holds (retro/README.md, "D"): three history vintages (the FY2006, FY2007 and FY2008 10-Ks), each the ten fiscal years to the
latest one, each year's EPS from the latest filing that reports it (the company's operating EPS from the latest Q4 release that prints it
where every item it excludes is a one-off; GAAP diluted EPS before the extraordinary item and cumulative effects, from continuing
operations, otherwise: 1997-1999, which no filing prints an operating figure for, and 2008, whose operating figure also removes Peoples'
and Hope's own earnings); the ten earnings releases from Q2 2007 to Q3 2009 (each a print, the Q4 ones with their full year until the
10-K); the operating EPS guides (each with the date from which a filing states that its basis leaves Peoples and Hope out); the dividends;
the 2007 split; the listing; and rule T over 1997-2006 as the FY2001-FY2006 annual reports tabulate it. Extending it (2010 on): a
gen_d_1013.py that reads this sheet, asserts every earlier fact unchanged and appends the later vintages and prints (the FANG, TRGP, PYPL,
MRNA and ETR pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/d -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/D.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_d.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 715957
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
COMPANY = "Dominion Resources, Inc."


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


def absent(p, word):
    """Assert a word is nowhere in a filing (a durability reading that rests on its absence)."""
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*(\(\d\)|\d(, \d)*\.?)$")      # a footnote mark after a label: 'Dominion Generation (1)', 'Earnings: 1', '2, 4.'


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def row(p, labels, start=0, cols=None, stop=None, foot=False):
    """The first row from line `start` whose first cell is one of `labels` (exact; with foot=True a footnote mark after the label is
    dropped first), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        first = label_of(cells[0]) if foot else cells[0]
        if first in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


TNUM = re.compile(r"\(?\$?\s?[\d,]*\.?\d+\)?")


def trow(p, label, start=0, cols=None, stop=None):
    """A row of a plain-text table (the pre-2001 annual reports): the first line from `start` that begins with `label` followed by
    numbers. The line, whitespace collapsed, goes on the checklist."""
    for x in lines(p)[start:stop]:
        if x.startswith(label + " ") and TNUM.search(x[len(label):]):
            vals = [num(v) for v in TNUM.findall(x[len(label):].replace("$ ", "$")) if re.search(r"\d", v)]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, label))


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def findp(p, prefix, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x.startswith(prefix)][nth]


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day. EDGAR
    records no time before 2003 (a date at 00:00 ET is treated as that day)."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    if t.hour == 0 and t.minute == 0 or r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):
        day = r[0]
        assert day in TDAYS, acc
        return day, f"{day} (time not recorded by EDGAR)"
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    if "." not in doc or re.fullmatch(r"\d{4}\.txt", doc):      # a pre-2002 submission: the full submission's text
        return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}.txt"
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)


# ── the annual reports: Item 6's five-year selected data, the statements of income and cash flows, the segment tables ────────────────
# fiscal year -> (accession, document holding the financial statements)
TENK = {1999: ("0000916641-00-000216", "EX-13__5"), 2000: ("0000916641-01-000361", "EX-13__0005.txt"),
        2001: ("0000916641-02-000388", "EX-13__dex13.rows.txt"), 2002: ("0000928385-03-000725", "10-K__d10k.rows.txt"),
        2003: ("0001193125-04-031543", "10-K__d10k.rows.txt"), 2004: ("0001193125-05-038704", "10-K__d10k.rows.txt"),
        2005: ("0001193125-06-043336", "10-K__d10k.rows.txt"), 2006: ("0001193125-07-042607", "10-K__d10k.rows.txt"),
        2007: ("0001193125-08-041046", "10-K__d10k.rows.txt"), 2008: ("0001193125-09-039102", "10-K__d10k.rows.txt")}
TENK_ID = {fy: f"D{i + 1}" for i, fy in enumerate(sorted(TENK))}        # D1 (FY1999 annual report) .. D10 (FY2008 10-K)
TK = {}
for fy, (acc, doc) in TENK.items():
    p = path(acc, doc)
    form = FILINGS[acc][2]
    ex13 = " (the annual report, exhibit 13)" if "EX-13" in doc else ""
    source(TENK_ID[fy], acc, p, f"Dominion Resources, Inc. FY{fy} Form {form}{ex13}",
           f"FY{fy} annual report: selected financial data, consolidated statements of income and cash flows, the segment tables"
           + (", Item 1 and Item 1A" if fy >= 2006 else ""))
    TK[fy] = p
TK_10K = {fy: path(TENK[fy][0], "10-K__d10k.rows.txt") for fy in (2006, 2007, 2008)}      # the 10-K documents themselves


def selected(fy):
    """Item 6's five-year selected data (FY2001-FY2008): {year: {rev_m, inc_m, eps}}: operating revenue, income before the
    extraordinary item and cumulative effects (from continuing operations from FY2003), diluted EPS on the same line (FY2003 on) or
    'Earnings per common share—diluted' (FY2001-FY2002)."""
    p = TK[fy]
    hdr = {2001: "SELECTED CONSOLIDATED FINANCIAL DATA", 2002: "Item 6. | Selected Financial Data", 2003: "Item 6. Selected Financial Data",
           2004: "Item 6. Selected Financial Data", 2005: "Item 6. Selected Financial Data", 2006: "ITEM 6. SELECTED FINANCIAL DATA",
           2007: "Item 6. Selected Financial Data", 2008: "Item 6. Selected Financial Data"}[fy]
    s = [i for i, x in enumerate(lines(p)) if x == hdr][-1]
    yrs_line = next(x for x in lines(p)[s:s + 4] if re.search(r"\b%d\b" % fy, x))
    yrs = [int(y) for y in re.findall(r"\b(\d{4})(?:\(\d\))?\b", yrs_line)][:5]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs_line)
    CHECK.setdefault(p, []).append(yrs_line)
    rev = row(p, ["Operating revenue", "Operating revenue(6)"], s, 5, s + 20)
    labs = ["Income before extraordinary item and cumulative effect of a change in accounting principle",
            "Income from continuing operations before extraordinary item and cumulative effect of changes in accounting principles",
            "Income from continuing operations before cumulative effect of changes in accounting principles"]
    inc_lab = next(l for l in labs if any(x.startswith(l + " |") for x in lines(p)[s:s + 20]))
    inc = row(p, inc_lab, s, 5, s + 20)
    if fy <= 2002:
        eps = row(p, "Earnings per common share—diluted", s, 5, s + 20)
    else:
        eps_lab = next(x.split(" |")[0] for x in lines(p)[s:s + 20]
                       if x.split(" |")[0].startswith("Income") and x.split(" |")[0].endswith("per common share—diluted"))
        eps = row(p, eps_lab, s, 5, s + 20)
    return {y: {"rev_m": rev[k], "inc_m": inc[k], "eps": eps[k]} for k, y in enumerate(yrs)}


SEL = {fy: selected(fy) for fy in range(2001, 2009)}


def shares(fy):
    """The statement of income's (or its EPS note's) diluted average shares for its three years."""
    p = TK[fy]
    if fy == 1999:          # the FY1999 annual report prints one average share count (basic and diluted EPS before 1999 equal)
        v = trow(p, "Average common shares outstanding", 0, 3)
    elif fy == 2000:
        v = trow(p, "Average shares of common stock-- diluted", 0, 3)
    else:
        v = row(p, "Average shares of common stock outstanding—diluted", 0, 3)
    return {fy - k: v[k] for k in range(3)}


SHR = {fy: shares(fy) for fy in (1999, 2000, 2002, 2003, 2004, 2005, 2006, 2007, 2008)}

# FY2001 annual report, statement of income: 1999 diluted EPS before the extraordinary item (the selected data print net income per share,
# $1.48, on its 'Earnings per common share—diluted' row; the FY2002 and FY2003 10-Ks repeat it, the FY2003 10-K on a row labelled before
# the extraordinary item, though its own figures show the $255 million extraordinary charge in it)
_p01 = TK[2001]
_s = findp(_p01, "Earnings Per Common Share—Diluted")
EPS99 = row(_p01, "Income before extraordinary item and cumulative effect of a change in accounting principle", _s, 3)
assert EPS99[2] == 2.81 and SEL[2002][1999]["eps"] == 1.48 and SEL[2003][1999]["eps"] == 1.48, (EPS99, SEL[2003][1999])
_x = row(_p01, "Extraordinary item", _s, 3)
assert _x[2] == -1.33, _x
assert SEL[2003][1999]["inc_m"] == 552 and row(TK[2003], "Net income", findp(TK[2003], "Item 6. Selected Financial Data"), 5)[4] == 297


def segments(fy):
    """The 10-K's table of contributions to net income by operating segment (three years): {year: {segment: net income $M}}."""
    p = TK[fy]
    s = findp(p, "Dominion Generation | ")
    hdr = next(lines(p)[k] for k in range(s - 6, s) if lines(p)[k].startswith("Year Ended"))
    CHECK.setdefault(p, []).append(hdr)
    names = {"Dominion Generation": "Generation", "Dominion Energy": "Energy", "Dominion Delivery": "Delivery", "DVP": "Delivery"}
    out = {fy - k: {} for k in range(3)}
    for k in range(s - 3, s + 4):
        c = [x.strip() for x in lines(p)[k].split("|")]
        if c[0] in names:
            v = [num(x) for x in c[1:]]
            assert len(v) == 6, (fy, c)
            CHECK[p].append(lines(p)[k])
            for j in range(3):
                out[fy - j][names[c[0]]] = v[2 * j]
    assert all(len(d) == 3 for d in out.values()), (fy, out)
    return out


SEG = {fy: segments(fy) for fy in (2003, 2004, 2005, 2006, 2007, 2008)}


def stmt(fy):
    """FY2006-FY2008 10-Ks: pre-tax income from continuing operations, income tax expense, year-end cash, operating cash flow, plant
    construction, repurchases, common dividends ($M, the fiscal year)."""
    p = TK[fy]
    pti = row(p, {2006: "Income from continuing operations before income tax expense",
                  2007: "Income from continuing operations before income tax expense, minority interest, extraordinary item and cumulative effect of change in accounting principle",
                  2008: "Income from continuing operations before income taxes, minority interest and extraordinary item"}[fy], 0, 3)
    i = [k for k, x in enumerate(lines(p)) if x.startswith(("Income from continuing operations before income tax", "Income from continuing operations before income taxes"))
         and x.count("|") == 3][0]
    tax = row(p, "Income tax expense", i, 3)
    ocf = row(p, ["Net cash provided by operating activities", "Net cash provided by (used in) operating activities"], 0, 3)
    cap = row(p, "Plant construction and other property additions", 0, 3)
    rep = row(p, "Repurchase of common stock", 0, 3)
    div = row(p, "Common dividend payments", 0, 3)
    cash = row(p, "Cash and cash equivalents at end of year(1)", 0, 3)
    return {"pretax_m": pti[0], "tax_m": tax[0], "ocf_m": ocf[0], "capex_m": -cap[0], "rep_m": -rep[0], "div_m": -div[0], "cash_m": cash[0]}


STM = {fy: stmt(fy) for fy in (2006, 2007, 2008)}


def groups(fy):
    """The segment note: total revenue from external customers by segment for the year and the year before."""
    p = TK[fy]
    i0 = [k for k, x in enumerate(lines(p)) if x.startswith("Total revenue from external customers |")]
    hdr = next(lines(p)[k] for k in range(i0[0] - 6, i0[0]) if lines(p)[k].startswith("Year Ended December 31"))
    CHECK.setdefault(p, []).append(hdr)
    names = [label_of(n) for n in hdr.split("|")[1:]]
    out = {}
    for j, y in ((0, fy), (1, fy - 1)):
        assert re.fullmatch(r"%d(\(\d\))?" % y, lines(p)[i0[j] - 1]), (fy, y, lines(p)[i0[j] - 1])
        v = row(p, "Total revenue from external customers", i0[j], len(names))
        out[y] = dict(zip(names, v))
    return out


GRP = {fy: groups(fy) for fy in (2006, 2007, 2008)}


# ── the Q4 releases of 2001-2006: each year's operating earnings and operating EPS ──────────────────────────────────────────────────
OLDREL = {2000: ("0000715957-02-000007", "EX-99.2__exhibit992.rows.txt", "Q4 2001"), 2001: ("0000715957-03-000014", "EX-99.1__ex991.rows.txt", "Q4 2002"),
          2002: ("0000715957-04-000004", "EX-99__ex99.rows.txt", "Q4 2003"), 2003: ("0000715957-05-000002", "EX-99__ex99.rows.txt", "Q4 2004"),
          2004: ("0000715957-06-000002", "EX-99__ex99.rows.txt", "Q4 2005"), 2005: ("0000023738-07-000004", "EX-99__news_release.rows.txt", "Q4 2006")}
OLD_ID = {y: f"D{11 + i}" for i, y in enumerate(sorted(OLDREL))}          # D11 (the Q4 2001 release) .. D16 (the Q4 2006 release)
OPE = {}           # year -> (operating earnings $M, operating EPS, source id, path)
for y, (acc, ex, q) in OLDREL.items():
    p = path(acc, ex)
    nxt = y + 1
    yrs = f"{nxt} and {y}" if y < 2005 else f"{nxt} and {y}"
    source(OLD_ID[y], acc, p, f"Dominion {q} earnings release (8-K, exhibit 99)",
           f"operating earnings and operating EPS for {yrs}, the items excluded from operating earnings")
    if y == 2000:
        e = row(p, "OPERATING EARNINGS (EXCLUDING SPECIA ITEMS)", 0, 4)
        s = row(p, "OPERATING EPS (EXCLUDING SPECIAL ITEMS)", 0, 4)
        vals = {nxt: (e[2], s[2]), y: (e[3], s[3])}
    elif y == 2001:
        e = row(p, "OPERATING EARNINGS (EXCLUDING SPECIAL ITEMS)", 0, 4)
        s = row(p, "OPERATING EARNINGS (EXCLUDING SPECIAL ITEMS)", findp(p, "Earnings Per Share (EPS):"), 4)
        vals = {nxt: (e[2], s[2]), y: (e[3], s[3])}
    elif y in (2002, 2003):
        e = row(p, "OPERATING EARNINGS", 0, 4)
        s = row(p, ["OPERATING EARNINGS", "OPERATING EPS"], findp(p, "Earnings Per Share (EPS)"), 4)
        vals = {nxt: (e[2], s[2]), y: (e[3], s[3])}
    else:                               # the Q4 2005 and Q4 2006 releases: the three-month block, then the twelve-month block
        t = findp(p, "Twelve months ended December 31")
        e = row(p, "OPERATING EARNINGS", t, 3)
        s = row(p, "OPERATING EARNINGS", findp(p, "Earnings Per Share (EPS):", t), 3)
        vals = {nxt: (e[0], s[0]), y: (e[1], s[1])}
    for yy, (ee, ss) in vals.items():
        OPE[yy] = (ee, ss, OLD_ID[y], p)                          # a later release's figure replaces an earlier one's (latest filing)
assert {k: v[1] for k, v in OPE.items()} == {2000: 3.33, 2001: 4.17, 2002: 4.83, 2003: 4.55, 2004: 4.61, 2005: 4.56, 2006: 5.16}, OPE

# each year's excluded items, read in its latest release: every one is a one-off (impairments, gains and losses on sales, hurricane
# restoration and hedge de-designations, contract terminations and NUG buyouts, merger, restructuring and severance costs, litigation,
# discontinued operations, accounting changes); none is a business's own recurring results in continuing operations
ITEMS_TXT = {
    2000: quote(OPE[2000][3].replace("EX-99.2__exhibit992", "EX-99.1__exhibit991"),
                "Operating earnings for 2000 exclude special after-tax charges of $198 million (84 cents per share) in restructuring and merger-related expenses; $187 million (79 cents per share) associated with the write-down of Dominion Capital assets; as well as after-tax gains of $13 million (6 cents per share) from the sale of Corby Power Station and $21 million (9 cents per share) from the cumulative effect of pension accounting changes."),
    2001: quote(OPE[2001][3], "Operating earnings for 2001 exclude special after-tax charges of $97 million (38 cents per share) resulting from Dominion's estimated Enron exposure; $136 million (54 cents per share) related to the buyout of power purchase contracts and non-utility generating units previously serving the company under long-term contracts; $25 million (10 cents per share) associated with the divestiture of Saxon Capital Inc.; $68 million (27 cents per share) in restructuring charges associated with a senior management restructuring initiative announced in November of 2001 and other restructuring costs;"),
    2002: quote(OPE[2001][3], "Operating earnings for 2002 exclude an after-tax charge of $8 million (3 cents per share) related to a Dominion Capital asset impairment partially offset by the effect of a $5 million after-tax adjustment (2 cents per share) to restructuring liabilities accrued in 2001, reflecting a reduction in the amounts originally expected to be incurred."),
    2003: quote(OPE[2003][3], "$750 million of charges related to our investment in and planned sale of Dominion Telecom;"),
    2004: quote(OPE[2004][3].replace("0000715957-06-000002", "0000715957-05-000002"),
                "$112 million charge resulting from a planned divestiture and updated valuation of a long-term power-tolling contract that had been used in connection with trading activities;"),
    2005: quote(OPE[2005][3], "$375 million in charges related to the impacts of Hurricanes Katrina and Rita, primarily reflecting the de-designation of hedge contracts resulting from the delay of natural gas and oil production following the hurricanes;"),
    2006: quote(OPE[2006][3], "$183 million in net charges reflecting the impairment of assets ($164 million) and loss from normal operations ($19 million) of three merchant generation plants (Troy, Pleasants, Armstrong) for which an agreement to sell was executed in December 2006;"),
}
ITEM_NAMES = {
    2000: "restructuring and merger-related expenses, the write-down of Dominion Capital assets, the gain on the sale of Corby Power Station, the cumulative effect of pension accounting changes",
    2001: "the estimated Enron exposure, the buyout of power purchase contracts and non-utility generating units, the divestiture of Saxon Capital, restructuring charges, the write-down of Dominion Capital assets",
    2002: "a Dominion Capital asset impairment, an adjustment to the 2001 restructuring liabilities",
    2003: "the charges for Dominion Telecom, Hurricane Isabel restoration, Dominion Capital and CNG International impairments, a power purchase contract termination, accounting changes and related items, severance",
    2004: "the power-tolling contract, Hurricane Ivan's oil hedge de-designation, Dominion Capital charges, NUG buyouts, discontinued telecommunications, the expenses related to the sale of E&P assets (British Columbia), a class action settlement, impairments, the Hurricane Isabel true-up, the CNG International assets held for sale",
    2005: "Hurricanes Katrina and Rita (the hedge de-designations), the Calpine note impairment and merchant generation equity sales, NUG buyouts, exiting businesses (Dominion Capital, discontinued trading activities, telecommunications), the discontinued merchant generation plants, accounting changes",
    2006: "the discontinued merchant generation plants (impairment and operations), Dominion Capital impairments, the pending Peoples and Hope sale's charges, the interest rate swaps' SFAS 133 charge, impairments, Hurricanes Katrina and Rita, a contract write-off, the storage project gain, other",
}
# the Q4 2007 release (D19) restates 2006's operating EPS to $2.53: its list adds the discontinued operations of the Canadian E&P business
ITEM_NAMES_D19 = {2006: ITEM_NAMES[2006].replace("(impairment and operations), ", "(impairment and operations), the discontinued operations of the Canadian E&P business, ")}
quote(REL_P_Q407 := path("0001193125-08-015008", "EX-99*.rows.txt"), "$33 million in income from the discontinued operations of our Canadian E&P business sold in June 2007;")


# ── the earnings releases of Q2 2007 to Q3 2009: Schedule 1 (segment operating earnings) and the reconciliations ───────────────────
Q_WORD = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
RELEASES = [((2007, 2), "0000715957-07-000048", "EX-99*.rows.txt", "Q3 2007 print (early November)"),
            ((2007, 3), "0000715957-07-000074", "EX-99*.rows.txt", "Q4 2007 print (late January or early February)"),
            ((2007, 4), "0001193125-08-015008", "EX-99*.rows.txt", "Q1 2008 print (late April or early May)"),
            ((2008, 1), "0000715957-08-000012", "EX-99*.rows.txt", "Q2 2008 print (late July or early August)"),
            ((2008, 2), "0000715957-08-000015", "EX-99*.rows.txt", "Q3 2008 print (late October or early November)"),
            ((2008, 3), "0000103682-08-000011", "EX-99*.rows.txt", "Q4 2008 print (late January or early February)"),
            ((2008, 4), "0000103682-09-000002", "EX-99*.rows.txt", "Q1 2009 print (late April or early May)"),
            ((2009, 1), "0001140361-09-010607", "EX-99*.rows.txt", "Q2 2009 print (late July or early August)"),
            ((2009, 2), "0000715957-09-000016", "EX-99*.rows.txt", "Q3 2009 print (late October or early November)"),
            ((2009, 3), "0000715957-09-000022", "EX-99*.rows.txt", "Q4 2009 print (late January or early February)")]
REL_ID = {acc: f"D{17 + i}" for i, (_, acc, _, _) in enumerate(RELEASES)}       # D17 (Q2 2007) .. D26 (Q3 2009)
REL_P = {}
# items the company excludes from operating earnings that are a business's own recurring results: the operating figure that removes them
# is not the company's figure 'excluding only one-offs', so the as-reported figure stands (the WM 'Further Adjusted', ETR 2004 and 2006
# and PEP 2008 core rules; retro/README.md, "D")
RECURRING = {"Peoples and Hope operations": "the earnings of Peoples Natural Gas and Hope Gas, two gas distribution subsidiaries held for "
                                            "a pending sale and kept in continuing operations (their own recurring results)"}
SEGS = {"Delivery": ("Dominion Delivery", "Dominion Virginia Power"), "Energy": ("Dominion Energy",), "Generation": ("Dominion Generation",)}


def sched1(p):
    """Schedule 1's three-month block: revenue, segment earnings, operating and GAAP earnings ($M), operating and GAAP EPS, shares."""
    s = findp(p, "Schedule 1")
    end = next(k for k in range(s + 3, len(lines(p))) if lines(p)[k].startswith(("Six months ended", "Nine months ended", "Twelve months ended",
                                                                                  "(millions, except earnings per share) | Six", "(millions, except earnings per share) | Nine",
                                                                                  "Schedule 2")))
    e = findp(p, "Earnings Per Share (EPS)", s)
    assert e < end
    rev = row(p, ["Operating Revenue (GAAP Based)", "Operating Revenue (GAAP Based 1)"], s, 3, end, foot=True)
    seg = {}
    for k, names in SEGS.items():
        seg[k] = row(p, list(names), s, 3, e, foot=True)
    op = row(p, "OPERATING EARNINGS", s, 3, e)
    gaap = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], s, 3, e, foot=True)
    sh_line = next(x for x in lines(p)[s:e] if x.startswith("Common Shares Outstanding (average, diluted)"))
    CHECK.setdefault(p, []).append(sh_line)
    sh = [num(c) for c in sh_line.split("|")[1:] if c.strip() and c.strip() != "(3)"]
    ope = row(p, "OPERATING EARNINGS", e, 3, end)
    gpe = row(p, ["GAAP EARNINGS", "REPORTED EARNINGS"], e, 3, end, foot=True)
    return {"rev": rev[:2], "seg": {k: v[:2] for k, v in seg.items()}, "op_m": op[:2], "gaap_m": gaap[:2], "shares": sh[0],
            "eps_op": ope[:2], "eps_gaap": gpe[:2]}


def recurring_rows(p, fy, q):
    """The quarterly reconciliation tables (Schedules 2 and 3): a recurring item's after-tax amount in this quarter and the year-ago one.
    A row's blank quarters are dropped by the row conversion, so only a row with a figure for every reported quarter plus the year to
    date is read by position (the recurring rows of 2008-2009 are such rows); the year-ago year's items are all one-offs (asserted)."""
    out = {}
    for name in RECURRING:
        for x in lines(p):
            c = [y.strip() for y in x.split("|")]
            if c[0] == name:
                v = [num(y) for y in c[1:]]
                hdr = None
                k = lines(p).index(x)
                for j in range(k, 0, -1):
                    if lines(p)[j].startswith("(millions, except per share amounts) |"):
                        hdr = lines(p)[j]
                        break
                year = int(re.search(r"YTD (\d{4})", hdr).group(1))
                nq = len(v) - 1                     # quarters reported in that table (the year to date last)
                CHECK.setdefault(p, []).extend([x, hdr])
                if year == fy:
                    assert nq == q, (p, name, v, q)
                    out.setdefault(name, [0.0, 0.0])[0] = v[q - 1]
                elif year == fy - 1:
                    assert nq == 4, (p, name, v)
                    out.setdefault(name, [0.0, 0.0])[1] = v[q - 1]
    return out


PRINTS = []
for (fy, q), acc, ex, nxt in RELEASES:
    p = path(acc, ex)
    REL_P[(fy, q)] = p
    label = f"Q{q} {fy}"
    day = source(REL_ID[acc], acc, p, f"Dominion {label} earnings release (8-K, Item 2.02, exhibit 99)",
                 f"{label}: Schedule 1's operating revenue, segment and consolidated operating earnings and EPS, GAAP earnings and EPS, "
                 f"the diluted share count, and the reconciliations of operating to GAAP earnings")
    s1 = sched1(p)
    rec = recurring_rows(p, fy, q)
    rec_on = sorted(n for n, (a, b) in rec.items() if a or b)
    if fy == 2007 or (fy, q) == (2008, 1) and False:
        assert not rec_on, (label, rec)
    operational = not rec_on
    (r1, r0), seg = s1["rev"], s1["seg"]
    infra1, infra0 = seg["Delivery"][0] + seg["Energy"][0], seg["Delivery"][1] + seg["Energy"][1]
    m, m0 = s1["op_m"][0] / r1 * 100, s1["op_m"][1] / r0 * 100
    eq, ep = (s1["eps_op"] if operational else s1["eps_gaap"])
    epct = pct(ep, eq) if ep > 0 else round(round((eq - ep) / abs(ep) * 100, 2), 1)
    rel_time = published(acc)[1]
    seg_names = "Dominion Delivery and Dominion Energy" if (fy, q) < (2007, 4) else "Dominion Virginia Power and Dominion Energy"
    pr = {"quarter": label, "fy": fy, "q": q, "published": day, "filed": rel_time,
          "release_time": rel_time.split("(")[1].rstrip(")"), "release": day, "source": REL_ID[acc],
          "raw": {"rev_m": r1, "rev_prior_m": r0, "gen_m": seg["Generation"][0], "gen_prior_m": seg["Generation"][1],
                  "infra_m": infra1, "infra_prior_m": infra0, "infra_parts": [[k, seg[k][0], seg[k][1]] for k in ("Delivery", "Energy")],
                  "op_m": s1["op_m"][0], "op_prior_m": s1["op_m"][1], "gaap_m": s1["gaap_m"][0], "gaap_prior_m": s1["gaap_m"][1]},
          "infra_label": seg_names,
          "sales_b": round(r1 / 1000, 3), "sales_pct": pct(r0, r1),
          "gen_pct": pct(seg["Generation"][1], seg["Generation"][0]), "infra_pct": pct(infra0, infra1),
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": ep, "eps_pct": epct, "eps_basis": "operational" if operational else "as-reported",
          "eps_gaap": s1["eps_gaap"][0], "eps_gaap_prior": s1["eps_gaap"][1], "eps_op": s1["eps_op"][0], "eps_op_prior": s1["eps_op"][1],
          "recurring_items": [[n, rec[n][0], rec[n][1]] for n in rec_on],
          "diluted_shares_m": s1["shares"], "next_print": nxt}
    if operational:
        pr["eps_note"] = (f"operating EPS ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f}, the company's figure excluding only its listed items "
                          f"(every item excluded in either quarter a one-off); reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f}")
    else:
        pr["eps_note"] = (f"reported EPS ${s1['eps_gaap'][0]:.2f} vs ${s1['eps_gaap'][1]:.2f} (the release's GAAP earnings per share); the "
                          f"release's operating ${s1['eps_op'][0]:.2f} vs ${s1['eps_op'][1]:.2f} also removes "
                          + "; ".join(f"{n} (${rec[n][0]:.0f}M in the quarter, ${rec[n][1]:.0f}M a year earlier: {RECURRING[n]})" for n in rec_on)
                          + ", so the reported figure stands")
    PRINTS.append(pr)

# the dates and times: every release before the open but Q2 2007 (during the session, before the range) and Q1 2009 (accepted 09:32 ET)
assert [p["release_time"] for p in PRINTS] == ["during the session", "before the open", "before the open", "before the open",
                                               "before the open", "before the open", "before the open", "during the session",
                                               "before the open", "before the open"], [p["release_time"] for p in PRINTS]

# P&H's exclusion as the releases state it (the basis of the 2008 and 2009 operating measures and guides)
PH_2008 = quote(REL_P[(2008, 1)], "are excluded from our 2008 operating earnings and guidance.")
PH_2008b = quote(REL_P[(2008, 1)], "Earnings for the Peoples Natural Gas Company (Peoples) and Hope Gas, Inc. (Hope)")
PH_2009 = quote(REL_P[(2008, 4)], "These positives were partially offset by the exclusion of Peoples Natural Gas and Hope Gas, Inc. from operating earnings beginning in 2008.")
PH_2009b = quote(REL_P[(2009, 1)], "Earnings for the Peoples Natural Gas Company (Peoples) and Hope Gas, Inc. (Hope) are excluded from our 2009 and 2008 operating earnings.")
for (fy, q) in ((2008, 1), (2008, 2), (2008, 3), (2008, 4), (2009, 1), (2009, 2), (2009, 3)):
    pp = [x for x in PRINTS if (x["fy"], x["q"]) == (fy, q)][0]
    assert pp["eps_basis"] == "as-reported", (fy, q)
for (fy, q) in ((2007, 2), (2007, 3), (2007, 4)):
    pp = [x for x in PRINTS if (x["fy"], x["q"]) == (fy, q)][0]
    assert pp["eps_basis"] == "operational", (fy, q)


# ── the Q4 prints' full years (until the 10-K) ───────────────────────────────────────────────────────────────────────────────────────
def twelve(p):
    """The Q4 release's twelve-month block of Schedule 1."""
    t = findp(p, "Twelve months ended December 31")
    rev = row(p, ["Operating Revenue (GAAP Based)", "Operating Revenue (GAAP Based) 1"], t, 3, foot=True)
    seg = {k: row(p, list(v), t, 3, foot=True) for k, v in SEGS.items()}
    op = row(p, "OPERATING EARNINGS", t, 3)
    e = findp(p, "Earnings Per Share (EPS)", t)
    sh = row(p, "Common Shares Outstanding (average, diluted)", t, 2, foot=True)
    ope = row(p, "OPERATING EARNINGS", e, 3)
    gpe = row(p, "GAAP EARNINGS", e, 3)
    return {"rev": rev[:2], "seg": {k: v[:2] for k, v in seg.items()}, "op_m": op[:2], "shares": sh, "eps_op": ope[:2], "eps_gaap": gpe[:2]}


q407, q408 = [x for x in PRINTS if x["quarter"] == "Q4 2007"][0], [x for x in PRINTS if x["quarter"] == "Q4 2008"][0]
T7, T8 = twelve(REL_P[(2007, 4)]), twelve(REL_P[(2008, 4)])
assert (T7["eps_op"], T7["eps_gaap"]) == ([2.56, 2.53], [3.88, 1.96]), T7
assert (T8["eps_op"], T8["eps_gaap"]) == ([3.16, 2.56], [3.16, 3.88]), T8


def fy_actual(pr, T, fy, basis, eps, note, restates, vintage_stm):
    r1, r0 = T["rev"]
    infra1, infra0 = T["seg"]["Delivery"][0] + T["seg"]["Energy"][0], T["seg"]["Delivery"][1] + T["seg"]["Energy"][1]
    m = T["op_m"][0] / r1 * 100
    pr["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps, "eps_basis": basis,
        "revenue_usd_b": round(r1 / 1000, 3), "diluted_shares_m": T["shares"][0],
        "normalization_note": note, "restates": restates,
        "margin": round(m, 2), "margin_note": f"FY{fy % 100:02d} operating earnings margin {m:.2f}%: operating earnings ${T['op_m'][0]:,.0f}M on "
                                               f"operating revenue ${r1:,.0f}M ({pr['source']})",
        "sales_growth": pct(r0, r1), "gen_pct": pct(T["seg"]["Generation"][1], T["seg"]["Generation"][0]), "infra_pct": pct(infra0, infra1),
        "gen_m": T["seg"]["Generation"][0], "infra_m": infra1,
        "carried_note": f"the pre-tax margin and tax rate for the EPS check stay the FY{fy - 1} 10-K's: the release prints no income statement",
        "raw": {"rev_m": [r0, r1], "op_m": T["op_m"], "gen_m": [T["seg"]["Generation"][1], T["seg"]["Generation"][0]],
                "infra_m": [infra0, infra1], "eps_op": T["eps_op"], "eps_gaap": T["eps_gaap"]}}


fy_actual(q407, T7, 2007, "operational", 2.56,
          "FY07 $2.56 operating from the Q4 2007 release (D19): every item it excludes is a one-off (the non-Appalachian E&P sales' gain and "
          "related charges, the debt tender offer, tax valuation allowance releases, merchant generation impairments (Dresden), the State "
          "Line contract termination, the extraordinary item of SFAS 71's reapplication, Dominion Capital impairments, litigation reserves, "
          "other charges with discontinued operations' losses); reported $3.88; FY06 restated to the release's $2.53 (its Canadian E&P "
          "discontinued operations out of operating earnings); the 10-K replaces them",
          {"eps": {"2006": 2.53}}, 2006)
fy_actual(q408, T8, 2008, "as-reported", 3.16,
          "FY08 $3.16 as reported from the Q4 2008 release (D23): the release's operating $3.16 also removes Peoples' and Hope's own earnings "
          "($78M), a business's recurring results, so the reported figure stands (equal by the release's own table: the year's excluded "
          "items net to $0); FY07 revenue restated to the release's $14,816M (the revised derivative classification); the 10-K replaces "
          "them", {"revenue_usd_b": {"2007": round(T8["rev"][1] / 1000, 3)}}, 2007)


# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def latest_rev(y, by):
    """Operating revenue for year y from the latest annual report public by vintage `by` that tabulates it (Item 6)."""
    for fy in range(by, 2000, -1):
        if fy in SEL and y in SEL[fy]:
            return SEL[fy][y]["rev_m"], TENK_ID[fy]
    raise AssertionError(y)


def latest_shares(y, by):
    for fy in range(by, 1998, -1):
        if fy in SHR and y in SHR[fy]:
            return SHR[fy][y], TENK_ID[fy]
    raise AssertionError(y)


EPS_GAAP_OLD = {1997: (SEL[2001][1997]["eps"], TENK_ID[2001]), 1998: (SEL[2002][1998]["eps"], TENK_ID[2002]), 1999: (EPS99[2], TENK_ID[2001])}
assert EPS_GAAP_OLD == {1997: (2.22, "D3"), 1998: (2.81, "D4"), 1999: (2.81, "D3")}, EPS_GAAP_OLD

# 1997 and 1998: the listed one-offs (the FY1999 annual report's segment table) against the year's income (the AAPL FY2002 test and its
# mirror): neither is met, so both stay at GAAP
_p99 = TK[1999]
_w = trow(_p99, "(windfall profits tax)", 0, 4)            # East Midlands: 1998 gain on sale $201M, 1997 windfall profits tax $(157)M
_r = trow(_p99, "Rate case settlement", 0, 2)               # 1998 Virginia Power rate case settlement $(201)M
_i = trow(_p99, "regulatory assets", 0, 2)                  # 1997 impairment of regulatory assets $(24)M
assert (_w[0], _w[2], _r[0], _i[0]) == (201, -157, -201, -24), (_w, _r, _i)
TEST97 = {"charges_m": 157 + 24, "income_m": SEL[2001][1997]["inc_m"],
          "note": "FY1997 at GAAP $2.22 (D3): its listed one-offs, the East Midlands windfall profits tax $(157)M and the impairment of "
                  "regulatory assets $(24)M (the FY1999 annual report's segment table, D1), $181M, are under its $412M income (D3), so "
                  "reported EPS is over half the EPS without them (the AAPL FY2002 test is not met); no filing prints an operating figure "
                  "for it"}
TEST98 = {"charges_m": 201, "benefits_m": 201, "income_m": SEL[2002][1998]["inc_m"],
          "note": "FY1998 at GAAP $2.81 (D4): its listed items, the Virginia Power rate case settlement $(201)M and the East Midlands gain on "
                  "sale $201M (D1), net to zero; the charges are under its $548M income and the gain under the $548M without the items "
                  "(neither the AAPL FY2002 test nor its mirror is met); no filing prints an operating figure for it"}
assert TEST97["charges_m"] < TEST97["income_m"] / 2 * 2 and TEST97["income_m"] == 412 and TEST98["income_m"] == 548


def vintage(fy, eps_over):
    """The history vintage of the FY`fy` 10-K: the ten fiscal years to `fy`."""
    yrs = list(range(fy - 9, fy + 1))
    eps, src, pub = {}, {}, {}
    for y in yrs:
        if y in eps_over:
            e, s = eps_over[y]
        elif y in EPS_GAAP_OLD:
            e, s = EPS_GAAP_OLD[y]
        else:
            e, s = OPE[y][1], OPE[y][2]
        eps[str(y)], src[str(y)], pub[str(y)] = e, s, SOURCES[s]["published"]
    rev, rsrc = {}, {}
    for y in yrs:
        v, s = latest_rev(y, fy)
        rev[str(y)], rsrc[str(y)] = round(v / 1000, 3), s
    sh, ssrc, spub = {}, {}, {}
    for y in yrs:
        v, s = latest_shares(y, fy)
        sh[str(y)], ssrc[str(y)], spub[str(y)] = v, s, SOURCES[s]["published"]
    return eps, src, pub, rev, rsrc, sh, ssrc, spub


def basis_txt(eps, src, fy):
    out = []
    for y, e in eps.items():
        y = int(y)
        if y in EPS_GAAP_OLD and src[str(y)] == EPS_GAAP_OLD[y][1]:
            out.append(f"{y} ${e:.2f} GAAP ({src[str(y)]}; no filing prints an operating figure for it)")
        elif y == 2008:
            out.append(f"2008 ${e:.2f} GAAP ({src[str(y)]}): the release's operating $3.16 also removes Peoples' and Hope's own earnings")
        else:
            nm = (ITEM_NAMES_D19 if src[str(y)] == "D19" else ITEM_NAMES).get(y, "the non-Appalachian E&P sales and related items, the debt tender offer, tax valuation releases, merchant generation impairments, the State Line termination, the extraordinary item, Dominion Capital impairments, litigation reserves, other charges")
            out.append(f"{y} ${e:.2f} operating ({src[str(y)]}: its excluded items, {nm}, are one-offs)")
    return "; ".join(out)


WHY_BASE = {}
for fy in (2006, 2007, 2008):
    p = TK_10K[fy]
    absent(p, "cyclical")
    WHY_BASE[fy] = p
SEG_Q = {2006: quote(TK_10K[2006], "We manage our operations through four primary operating segments: Dominion Delivery, Dominion Energy, Dominion Generation and Dominion E&P."),
         2007: quote(TK_10K[2007], "During the fourth quarter of 2007, we realigned our business units to reflect our strategic refocusing and began managing our daily operations through three primary operating segments: Dominion Virginia Power (DVP), Dominion Generation and Dominion Energy."),
         2008: quote(TK_10K[2008], "We manage our daily operations through three primary operating segments: Dominion Virginia Power (DVP), Dominion Energy and Dominion Generation.")}
MERCH_Q = {2006: quote(TK_10K[2006], "Variability in earnings provided by the merchant fleet relates to changes in market-based prices received for electricity and the demand for electricity, which is primarily weather driven."),
           2007: quote(TK_10K[2007], "Variability in earnings provided by the merchant fleet relates to changes in market-based prices received for electricity and the demand for electricity, which is primarily dependent upon weather."),
           2008: quote(TK_10K[2008], "Variability in earnings provided by the merchant fleet relates to changes in market-based prices received for electricity and capacity.")}
GHG_Q = {2006: quote(TK_10K[2006], "Congress have in the past and are likely in the future to include provisions seeking to target the reductions of greenhouse gas emissions"),
         2007: quote(TK_10K[2007], "Given that new generation units have useful lives of up to 50 years, we will give full consideration to CO2 and other greenhouse gas emissions when making long-term investment decisions"),
         2008: quote(TK_10K[2008], "There is no current economically viable technological solution to retro-fit existing fossil-fueled technology to capture and store greenhouse gas (GHG) emissions")}
DIV_Q = {2006: quote(TK_10K[2006], "In January 2007, our quarterly dividend rate increased from 69 cents per share to 71 cents per share, for an annual rate in 2007 of $2.84."),
         2007: quote(TK_10K[2007], "The quarterly dividend rate was increased to 39.5 cents per share, an 11% increase over our existing quarterly dividend rate of 35.5 cents per share."),
         2008: quote(TK_10K[2008], "In fact, in December 2008, our Board of Directors approved a quarterly dividend of 43.75 cents per share to be paid in March 2009, raising the quarterly dividend approximately 11%, from the existing quarterly dividend rate of 39.5 cents per share.")}
DIV_A = {2006: 2.84, 2007: 1.58, 2008: 1.75}
LIST_Q = quote(TK_10K[2006], "Our common stock is listed on the New York Stock Exchange.")
BUSINESS = {2006: "Dominion Delivery (electric and gas distribution in Virginia, North Carolina, Ohio, Pennsylvania and West Virginia, retail energy marketing), Dominion Energy (gas and electric transmission, gas storage, Cove Point LNG), Dominion Generation (the utility and merchant generation fleets) and Dominion E&P (gas and oil exploration and production)",
            2007: "Dominion Virginia Power (electric transmission and distribution, retail energy marketing), Dominion Energy (gas transmission, storage and distribution, Cove Point LNG, Appalachian E&P) and Dominion Generation (the utility and merchant generation fleets)",
            2008: "Dominion Virginia Power (electric transmission and distribution, retail energy marketing), Dominion Energy (gas transmission, storage and distribution, Cove Point LNG, Appalachian E&P) and Dominion Generation (the utility and merchant generation fleets)"}

VINTAGES = []
EPS_OVER = {2006: {}, 2007: {2006: (2.53, "D19"), 2007: (2.56, "D19")}, 2008: {2006: (2.53, "D19"), 2007: (2.56, "D23"), 2008: (SEL[2008][2008]["eps"], "D10")}}
assert SEL[2008][2008]["eps"] == 3.16 and SEL[2008][2007]["eps"] == 4.13
OPM = {2006: (OPE[2006][0], "D16"), 2007: (T7["op_m"][0], "D19"), 2008: (T8["op_m"][0], "D23")}
for fy in (2006, 2007, 2008):
    eps, src, pub, rev, rsrc, sh, ssrc, spub = vintage(fy, EPS_OVER[fy])
    st, g = STM[fy], GRP[fy]
    seg_cols = [n for n in g[fy] if n not in ("Corporate", "CorporateandOther", "Corporate and Other", "Adjustments &Eliminations",
                                             "Adjustments & Eliminations", "ConsolidatedTotal", "Consolidated Total")]
    tot1, tot0 = g[fy][[n for n in g[fy] if "Consolidated" in n][0]], g[fy - 1][[n for n in g[fy] if "Consolidated" in n][0]]
    grp = []
    for n in seg_cols:
        nice = {"DominionDelivery": "Dominion Delivery", "DominionEnergy": "Dominion Energy", "DominionGeneration": "Dominion Generation",
                "DominionE&P": "Dominion E&P", "DVP": "Dominion Virginia Power"}[n]
        grp.append([nice, round(g[fy][n] / 1000, 3), pct(g[fy - 1][n], g[fy][n])])
    rest1 = tot1 - sum(g[fy][n] for n in seg_cols)
    rest0 = tot0 - sum(g[fy - 1][n] for n in seg_cols)
    grp.append(["Corporate and eliminations", round(rest1 / 1000, 3), pct(rest0, rest1) if rest0 > 0 else None])
    grp.sort(key=lambda x: -x[1])
    opm, opm_src = OPM[fy]
    r_last = rev[str(fy)] * 1000
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted(set([TENK_ID[fy]] + list(src.values()) + list(rsrc.values()) + list(ssrc.values()) + [opm_src]),
                          key=lambda s: int(s[1:])),
        "company": COMPANY, "exchange": "NYSE",
        "business_line": BUSINESS[fy],
        "fy_label": f"FY{fy % 100:02d}",
        "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": eps, "eps_sources": src, "eps_published": pub,
        "normalization": ("EPS: the company's operating EPS where every item it excludes is a one-off, GAAP diluted EPS before the "
                          "extraordinary item and cumulative effects (from continuing operations where reported) otherwise, each year from "
                          "the latest filing public by the vintage that reports it: " + basis_txt(eps, src, fy)),
        "revenue_usd_b": rev, "revenue_sources": rsrc,
        "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published": spub,
        "shares_note": ("diluted average shares, each year from the latest statement of income that reports it (1997: the FY1999 annual "
                        "report's one average count)"),
        "prev_fy_margin": round(opm / r_last * 100, 2),
        "prev_fy_margin_note": f"FY{fy % 100:02d} operating earnings margin {opm / r_last * 100:.2f}%: operating earnings ${opm:,.0f}M ({opm_src}) on operating revenue ${r_last:,.0f}M ({rsrc[str(fy)]})",
        "check_pretax_margin": round(st["pretax_m"] / r_last * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${st['pretax_m']:,.0f}M on ${r_last:,.0f}M ({TENK_ID[fy]}; display only)",
        "tax_rate": round(st["tax_m"] / st["pretax_m"], 3),
        "tax_note": f"FY{fy % 100:02d} income tax expense ${st['tax_m']:,.0f}M on pre-tax ${st['pretax_m']:,.0f}M ({TENK_ID[fy]}; display only)",
        "prev_fy_sales_growth": pct(rev[str(fy - 1)], rev[str(fy)]),
        "prev_fy_gen_m": SEG[fy][fy]["Generation"], "prev_fy_gen_pct": pct(SEG[fy][fy - 1]["Generation"], SEG[fy][fy]["Generation"]),
        "prev_fy_infra_m": SEG[fy][fy]["Delivery"] + SEG[fy][fy]["Energy"],
        "prev_fy_infra_pct": pct(SEG[fy][fy - 1]["Delivery"] + SEG[fy][fy - 1]["Energy"], SEG[fy][fy]["Delivery"] + SEG[fy][fy]["Energy"]),
        "dividend_annual": DIV_A[fy], "dividend_note": f"'{DIV_Q[fy]}' ({TENK_ID[fy]})",
        "cash_b": round(st["cash_m"] / 1000, 3), "fcf_b": round((st["ocf_m"] - st["capex_m"]) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${st['ocf_m']:,.0f}M less plant construction and other property additions ${st['capex_m']:,.0f}M ({TENK_ID[fy]})",
        "cash_return_text": f"repurchases of common stock ${st['rep_m']:,.0f}M and common dividends ${st['div_m']:,.0f}M in {fy} ({TENK_ID[fy]} cash flows)",
        "groups": grp, "groups_basis": f"FY{fy % 100:02d} total revenue from external customers by segment ({TENK_ID[fy]}; Corporate and the adjustments and eliminations as the rest of the consolidated total)",
        "margin_signal_name": "Operating earnings margin",
        "why": (f"'{SEG_Q[fy]}' ({TENK_ID[fy]}); '{MERCH_Q[fy]}' ({TENK_ID[fy]}); no FY{fy} 10-K word 'cyclical' (asserted); among the "
                f"rules it faces: '{GHG_Q[fy]}' ({TENK_ID[fy]})"),
    }
    if fy == 2006:
        v["fy1997_note"] = TEST97["note"]
        v["fy1998_note"] = TEST98["note"]
    VINTAGES.append(v)

# the FY2008 vintage's 2008: GAAP from continuing operations equals the Q4 release's reported and operating $3.16
assert VINTAGES[2]["eps_normalized"]["2008"] == 3.16 and VINTAGES[1]["eps_normalized"]["2007"] == 2.56


# ── the guides: operating EPS ranges, each with the date from which a filing states its basis leaves Peoples and Hope out ───────────
def g_quote(p, s):
    return quote(p, s)


PH_NOTE_08 = ("the Q1 2008 release states that Peoples' and Hope's earnings 'are excluded from our 2008 operating earnings and "
              "guidance': the range leaves out a business's own recurring results, so it is not the company's figure excluding "
              "only one-offs (the ETR reading of an adjusted range that also removes a recurring item) and no GAAP range is published; the last full year's EPS stands (the rollover rule)")
PH_NOTE_09 = ("the Q4 2008 release states 'the exclusion of Peoples Natural Gas and Hope Gas, Inc. from operating earnings beginning in 2008' "
              "(the sale still pending): the 2009 range leaves out a business's own recurring results, so it is not the company's figure "
              "excluding only one-offs and no GAAP range is published; the last full year's EPS stands (the rollover rule)")
GUIDES = [
    {"fy": 2008, "published": PRINTS[1]["published"], "source": "D18", "doc": "Dominion Q3 2007 earnings release",
     "eps_lo": 6.10, "eps_hi": 6.25,
     "display": "'" + g_quote(REL_P[(2007, 3)], "Company affirms 2008 operating earnings outlook of $6.10 to $6.25 per share and at least 6 percent annual growth thereafter") + "'",
     "basis": "operating earnings, as published (before the split; its basis as to Peoples and Hope not stated in a filing on its date)"},
    {"fy": 2008, "published": PRINTS[2]["published"], "source": "D19", "doc": "Dominion Q4 2007 earnings release",
     "eps_lo": 3.05, "eps_hi": 3.15,
     "display": "'" + g_quote(REL_P[(2007, 4)], "The company is providing operating earnings guidance of $3.05 to $3.15 per share for the full year 2008") + "'",
     "basis": "operating earnings, as published (its basis as to Peoples and Hope not stated in a filing on its date: used until a filing states it)"},
    {"fy": 2009, "published": PRINTS[2]["published"], "source": "D19", "doc": "Dominion Q4 2007 earnings release",
     "eps_lo": 3.25, "eps_hi": 3.40,
     "display": "'" + g_quote(REL_P[(2007, 4)], "Additionally, the company is introducing its initial 2009 operating earnings outlook of $3.25 to $3.40 per share.") + "'",
     "basis": "operating earnings, as published (an outlook for the year after next; superseded before its year is current)"},
    {"fy": 2008, "published": PRINTS[3]["published"], "source": "D20", "doc": "Dominion Q1 2008 earnings release",
     "eps_lo": 3.05, "eps_hi": 3.15,
     "display": "'" + g_quote(REL_P[(2008, 1)], "Company affirms 2008 operating earnings guidance of $3.05 to $3.15 per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings: '" + PH_2008b + " " + PH_2008 + "' (footnote 4)"},
    {"fy": 2008, "published": PRINTS[4]["published"], "source": "D21", "doc": "Dominion Q2 2008 earnings release",
     "eps_lo": 3.10, "eps_hi": 3.15,
     "display": "'" + g_quote(REL_P[(2008, 2)], "Company tightens 2008 operating earnings guidance to $3.10 to $3.15 per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings (the Q1 2008 release)"},
    {"fy": 2009, "published": PRINTS[4]["published"], "source": "D21", "doc": "Dominion Q2 2008 earnings release",
     "eps_lo": 3.30, "eps_hi": 3.45,
     "display": "'" + g_quote(REL_P[(2008, 2)], "Company raises 2009 operating earnings outlook to $3.30 to $3.45 per share") + "'",
     "basis": "operating earnings (an outlook for the year after next; superseded before its year is current)"},
    {"fy": 2008, "published": PRINTS[5]["published"], "source": "D22", "doc": "Dominion Q3 2008 earnings release",
     "eps_lo": 3.10, "eps_hi": 3.15,
     "display": "'" + g_quote(REL_P[(2008, 3)], "Affirms 2008 annual guidance of $3.10 to $3.15 operating earnings per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings (the Q1 2008 release)"},
    {"fy": 2009, "published": PRINTS[6]["published"], "source": "D23", "doc": "Dominion Q4 2008 earnings release",
     "eps_lo": 3.20, "eps_hi": 3.30,
     "display": "'" + g_quote(REL_P[(2008, 4)], "Provides 2009 operating earnings guidance of $3.20 to $3.30 per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings: '" + PH_2009 + "' (D23)"},
    {"fy": 2010, "published": PRINTS[6]["published"], "source": "D23", "doc": "Dominion Q4 2008 earnings release",
     "eps_lo": 3.33, "eps_hi": 3.50,
     "display": "'" + g_quote(REL_P[(2008, 4)], "Introduces 2010 operating earnings outlook of $3.33 to $3.50 per share") + "'",
     "basis": "operating earnings (an outlook for the year after next)"},
    {"fy": 2009, "published": PRINTS[7]["published"], "source": "D24", "doc": "Dominion Q1 2009 earnings release",
     "eps_lo": 3.20, "eps_hi": 3.30,
     "display": "'" + g_quote(REL_P[(2009, 1)], "Company affirms 2009 operating earnings guidance of $3.20 to $3.30 per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings: '" + PH_2009b + "' (D24)"},
    {"fy": 2009, "published": PRINTS[8]["published"], "source": "D25", "doc": "Dominion Q2 2009 earnings release",
     "eps_lo": 3.20, "eps_hi": 3.30,
     "display": "'" + g_quote(REL_P[(2009, 2)], "The strong quarterly financial performance reaffirms our view that we will achieve our 2009 operating earnings guidance of $3.20 to $3.30 per share.") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings (the Q1 2009 release)"},
    {"fy": 2010, "published": PRINTS[8]["published"], "source": "D25", "doc": "Dominion Q2 2009 earnings release",
     "eps_lo": 3.20, "eps_hi": 3.40,
     "display": "'" + g_quote(REL_P[(2009, 2)], "Company revises 2010 outlook from $3.33 to $3.50 per share") + " to $3.20 to $3.40 per share' (the release's bullet)",
     "basis": "operating earnings (an outlook for the year after next)"},
    {"fy": 2009, "published": PRINTS[9]["published"], "source": "D26", "doc": "Dominion Q3 2009 earnings release",
     "eps_lo": 3.20, "eps_hi": 3.30,
     "display": "'" + g_quote(REL_P[(2009, 3)], "we are affirming our 2009 operating earnings guidance range of $3.20 to $3.30 per share") + "'",
     "basis": "operating earnings, excluding Peoples' and Hope's earnings (the Q1 2009 release)"},
]
quote(REL_P[(2009, 2)], "to $3.20 to $3.40 per share")
# the 8-K of 2009-11-05 (Item 7.01, the proposed Virginia rate settlement): it affirms the 2009 range
_p8k = path("0000715957-09-000025", "EX-99*.rows.txt")
source("D27", "0000715957-09-000025", _p8k, "Dominion 8-K (Item 7.01, exhibit 99): the proposed Virginia rate settlement",
       "affirms the 2009 operating earnings guidance and the 2010 outlook")
GUIDES.append({"fy": 2009, "published": SOURCES["D27"]["published"], "source": "D27", "doc": "Dominion 8-K of 2009-11-05",
               "eps_lo": 3.20, "eps_hi": 3.30,
               "display": "'" + quote(_p8k, "Company affirms 2009 operating earnings guidance of $3.20 to $3.30 per share") + "'",
               "basis": "operating earnings, excluding Peoples' and Hope's earnings (the Q1 2009 release)"})
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))
# the filings that state the operating measure and guidance leave Peoples' and Hope's earnings out, by the year they concern: from each, a
# guide for that year is not the company's figure excluding only one-offs (no GAAP range is published), so the last full year's EPS
# stands (the rollover rule; retro/README.md, "D")
BASIS_STATEMENTS = [
    {"fy": 2008, "published": PRINTS[3]["published"], "source": "D20", "quote": PH_2008b + " " + PH_2008, "note": PH_NOTE_08},
    {"fy": 2009, "published": PRINTS[6]["published"], "source": "D23", "quote": PH_2009, "note": PH_NOTE_09},
]

# ── the 2007 split and the dividends ─────────────────────────────────────────────────────────────────────────────────────────────────
_pdiv = path("0000715957-07-000063", "8-K*.rows.txt")
_pdx = path("0000715957-07-000063", "EX-99*.rows.txt")
source("D28", "0000715957-07-000063", _pdiv, "Dominion 8-K (Items 5.02 and 8.01, exhibit 99): the two-for-one stock split and the dividend increase",
       "the two-for-one split of the common stock and the quarterly dividend rate of $0.79 (39.5 cents after the split)")
SPLIT_Q = quote(_pdiv, "On October 26, 2007, the Company’s Board of Directors approved a two-for-one split of the Common Stock (the “Stock Split”).")
SPLIT_Q2 = quote(_pdiv, "Each holder of record at the close of business on November 9, 2007 will receive one additional share of the Company’s Common Stock for each share of the Company’s Common Stock held at the close of business on that da")
SPLITS = [{"effective": "2007-11-20", "ratio": 2, "published": SOURCES["D28"]["published"], "source": "D28",
           "note": f"'{SPLIT_Q}' '{SPLIT_Q2}...' (D28); the effective date is Yahoo's split date in its D series, the first day of trading on the split basis"}]
DIVIDENDS = [
    {"published": SOURCES["D28"]["published"], "source": "D28", "quarterly": 0.79,
     "note": "'" + quote(_pdx, "The board increased the quarterly dividend rate to 79 cents per share, an 11 percent increase over the company’s existing quarterly dividend rate of 71 cents per share.") + "' (D28)"},
    {"published": PRINTS[6]["published"], "source": "D23", "quarterly": 0.4375,
     "note": "'" + quote(REL_P[(2008, 4)], "who recently declared a nearly 11 percent dividend increase for 2009 to a rate of $1.75 per share") + "' (D23): $1.75 a year, $0.4375 a quarter"},
]
LISTINGS = [{"symbol": "D", "exchange": "NYSE", "published": PRINTS[0]["published"], "effective": "1990-01-01", "source": "D17",
             "note": "'" + quote(REL_P[(2007, 2)], "Dominion (NYSE: D)") + "' (the Q2 2007 release); '" + LIST_Q + "' (the FY2006 10-K, Item 5)"}]


# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04) ─────────────────────────────────────────────
def thresholds(vals, unit, lower=False):
    import math
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


RULE_T = {}
# Dominion Generation's and Dominion Delivery plus Dominion Energy's net income contributions: each change from the latest 10-K published by
# 2008-01-04 that tabulates both years (the segment exists from the FY2003 10-K, which recasts 2001-2002)
src_for = {2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}
for k, parts in (("gen", ("Generation",)), ("infra", ("Delivery", "Energy"))):
    vals, raw, srcs = {}, {}, {}
    for y, fy in src_for.items():
        a = sum(SEG[fy][y - 1][x] for x in parts)
        b = sum(SEG[fy][y][x] for x in parts)
        raw[str(y)], vals[str(y)], srcs[str(y)] = [a, b], pct2(a, b), TENK_ID[fy]
    RULE_T[k] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw, "thresholds": thresholds(vals, 1)}
# revenue: each change from the latest annual report published by 2008-01-04 that tabulates both years
vals, raw, srcs = {}, {}, {}
for y in range(1998, 2007):
    fy = next(f for f in range(2006, 2000, -1) if y in SEL[f] and y - 1 in SEL[f])
    a, b = SEL[fy][y - 1]["rev_m"], SEL[fy][y]["rev_m"]
    raw[str(y)], vals[str(y)], srcs[str(y)] = [a, b], pct2(a, b), TENK_ID[fy]
RULE_T["revenue"] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw, "thresholds": thresholds(vals, 1)}
# EPS on the FY2006 history
h6 = VINTAGES[0]["eps_normalized"]
vals = {str(y): pct2(h6[str(y - 1)], h6[str(y)]) for y in range(1998, 2007)}
RULE_T["eps"] = {"unit": 1, "lower_is_better": False, "values": vals, "value_sources": {k: "the FY2006 history" for k in vals},
                 "raw": {str(y): [h6[str(y - 1)], h6[str(y)]] for y in range(1998, 2007)}, "thresholds": thresholds(vals, 1)}
# the earnings margin: the history's earnings (GAAP income before the extraordinary item to 1999, operating earnings from 2000) on the
# FY2006 vintage's revenue
earn = {1997: (SEL[2001][1997]["inc_m"], "D3"), 1998: (SEL[2002][1998]["inc_m"], "D4"), 1999: (SEL[2003][1999]["inc_m"], "D5")}
earn.update({y: (OPE[y][0], OPE[y][2]) for y in range(2000, 2007)})
r6 = VINTAGES[0]["revenue_usd_b"]
vals, raw, srcs = {}, {}, {}
for y in range(1998, 2007):
    (e0, s0), (e1, s1) = earn[y - 1], earn[y]
    r0, r1 = r6[str(y - 1)] * 1000, r6[str(y)] * 1000
    raw[str(y)] = [[e0, r0], [e1, r1]]
    vals[str(y)] = round((e1 / r1 - e0 / r0) * 10000, 1)
    srcs[str(y)] = f"{s0}, {s1}; revenue {VINTAGES[0]['revenue_sources'][str(y - 1)]}, {VINTAGES[0]['revenue_sources'][str(y)]}"
RULE_T["margin"] = {"unit": 10, "lower_is_better": False, "values": vals, "value_sources": srcs, "raw": raw, "thresholds": thresholds(vals, 10)}
if os.environ.get("D_DEBUG"):
    for k, v in RULE_T.items():
        print("RULE_T", k, v["values"], v["thresholds"])

# ── write ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
facts = {
    "_doc": ("Point-in-time fact sheet for D retrospectives (retro/build_d.py): Dominion Resources, Inc. (NYSE: D), a holding company of "
             "regulated electric and gas utilities with merchant generation and gas pipelines. Every value is tied to a source and becomes "
             "visible only on or after that source's 'published' date: a filing accepted after the 16:00 ET close is dated the next trading "
             "day ('filed' keeps the acceptance time, US Eastern; EDGAR records no time before 2003). EPS is the company's operating EPS "
             "(GAAP earnings 'adjusted for certain items') where every item it excludes in the year or quarter is a one-off, and GAAP "
             "diluted EPS (before the extraordinary item and cumulative effects, from continuing operations where reported) where no filing "
             "prints an operating figure (1997-1999) or the operating figure also removes a business's recurring results (Peoples' and "
             "Hope's earnings from 2008). The EPS guides are operating ranges, each unused from the date a filing states it leaves Peoples "
             "and Hope out. No filing guides revenue or a margin in numbers. Per-share figures published before the 2007-11-20 two-for-one "
             "split are on the pre-split basis (the builder restates them). Generated by retro/generators/d/gen_d.py from the filings' "
             "converted rows (each checked with retro/tools/verbatim.py); every growth rate, margin and rule-T value is computed, not typed "
             "(retro/README.md, 'D')."),
    "ticker": "D", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][1:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVIDENDS, "events": [], "company_names": [],
    "basis_statements": BASIS_STATEMENTS,
    "splits": SPLITS, "listings": LISTINGS, "distributions": [], "rule_t": RULE_T,
    "fy1997_test": TEST97, "fy1998_test": TEST98,
    "operating_items": {str(y): {"items": ITEM_NAMES[y], "quote": ITEMS_TXT[y], "source": OPE[y][2] if y != 2000 else "D11"} for y in ITEM_NAMES},
    "price_basis": ("Yahoo D, split-adjusted: every built date follows the 2007-11-20 two-for-one split (and the 1992 three-for-two one), so "
                    "Yahoo's close is the NYSE close as traded and the window's earlier days are on the AS_OF share basis"),
}
out = A.out or os.path.join(REPO, "retro", "facts", "D.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_d.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
