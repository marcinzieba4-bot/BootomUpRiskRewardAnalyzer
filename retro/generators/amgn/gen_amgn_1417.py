#!/usr/bin/env python3
"""
Extend retro/facts/AMGN.json (Amgen Inc., Nasdaq: AMGN, CIK 318154) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from Amgen's own filings.

    python3 -I retro/generators/amgn/gen_amgn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/amgn/gen_amgn_1013.py FILINGS_DIR       # + 2010-2013, the base (byte for byte)
    python3 -I retro/generators/amgn/gen_amgn_1417.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amgn_1417.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 318154 DIR
    python3 retro/tools/edgar.py fetch 318154 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-K 10-K/A
    (plus the fetches gen_amgn.py and gen_amgn_1013.py name, for the base)
The base is retro/facts/AMGN.json as gen_amgn_1013.py writes it (the 2008-2013 sheet): every earlier source, vintage, print, guide,
dividend and the rule-T block are asserted unchanged, and this script only appends. As in the earlier generators, every raw figure is
read from its own labelled row (a release's statement of income, product sales table and EPS guidance reconciliation, a 10-K's
five-year summary, statement of income, product sales table, cash flow statement and balance sheet, the recast exhibits of the 8-K of
2016-10-31), every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_amgn_1417.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, public before the open; during the
session, that day. Only filings accepted on or before 2017-12-31 are read. --check compares the output with the committed fact sheet
(which must then hold the 2014-2017 facts already: the base is cut back to 2013 first).
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "AMGN.json")
ET = ZoneInfo("America/New_York")
CIK = "318154"
CUT = "2017-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMGN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base (everything published before 2014)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 54},
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2014_2017", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 54


def dated(acc):
    """(published, filed text, timing) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close", "after"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open", "before"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session", "during"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_T = {}


def text(p):
    if p not in _T:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _T[p] = fh.read()
    return _T[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


def nums(row):
    """The numbers of a converted row's cells after the label (footnote markers and dashes dropped)."""
    out = []
    for c in row.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?(\s*\(?[a-z]\)?)?", c)
        if m:
            out.append(num(re.sub(r"\s*\(?[a-z]\)?$", "", c) if re.search(r"[a-z]\)?$", c) else c))
    return out


def dollars(row):
    """The whole-number dollar cells of a product sales row (the change cells are percents)."""
    return [num(c) for c in (c.strip() for c in row.split("|")[1:]) if re.fullmatch(r"[\d,]+", c)]


def lines_of(p):
    return text(p).split("\n")


def first(p, label, start=0, exact=False, nth=0):
    """The nth row at or after line `start` whose first cell starts with (or equals) label: (line index, row)."""
    ls = lines_of(p)
    if label.endswith(" |"):           # a label ending in ' |' is the whole first cell
        label, exact = label[:-2], True
    hits = [(i, l) for i, l in enumerate(ls) if i >= start and "|" in l and
            ((l.split("|")[0].strip() == label) if exact else l.split("|")[0].strip().startswith(label))]
    assert len(hits) > nth, (p, label, start)
    i, l = hits[nth]
    quote(p, l)
    return i, l


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports=""):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    assert os.path.exists(p.replace(".rows.txt", ".htm")), p
    pub, filed, _ = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The filings of 2014-2017, in publication order (source ids continue the base's AM1-AM54)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2013", "0001193125-14-024276", "AM55", "Q1 2014 print (late April)"),
    ("Q1 2014", "0001193125-14-152687", "AM57", "Q2 2014 print (late July)"),
    ("Q2 2014", "0001193125-14-284628", "AM58", "Q3 2014 print (late October)"),
    ("Q3 2014", "0001193125-14-383227", "AM59", "Q4 2014 print (late January)"),
    ("Q4 2014", "0001193125-15-021824", "AM60", "Q1 2015 print (late April)"),
    ("Q1 2015", "0001193125-15-140118", "AM62", "Q2 2015 print (late July)"),
    ("Q2 2015", "0001193125-15-270826", "AM63", "Q3 2015 print (late October)"),
    ("Q3 2015", "0001193125-15-356290", "AM64", "Q4 2015 print (late January)"),
    ("Q4 2015", "0001193125-16-441832", "AM65", "Q1 2016 print (late April)"),
    ("Q1 2016", "0001193125-16-563872", "AM67", "Q2 2016 print (late July)"),
    ("Q2 2016", "0001193125-16-660035", "AM68", "Q3 2016 print (late October)"),
    ("Q3 2016", "0001193125-16-749786", "AM69", "Q4 2016 print (late January or early February)"),
    ("Q4 2016", "0001193125-17-029270", "AM71", "Q1 2017 print (late April)"),
    ("Q1 2017", "0001193125-17-139540", "AM73", "Q2 2017 print (late July)"),
    ("Q2 2017", "0001193125-17-235011", "AM74", "Q3 2017 print (late October)"),
    ("Q3 2017", "0001193125-17-319303", "AM75", "Q4 2017 print (late January or early February)"),
]
TENK = {2013: ("0000318154-14-000004", "AM56"), 2014: ("0000318154-15-000005", "AM61"),
        2015: ("0000318154-16-000031", "AM66"), 2016: ("0000318154-17-000004", "AM72")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Amgen FY{fy} 10-K",
                   "history vintage: five-year summary, statements of income and cash flows, balance sheet, product sales table, "
                   "Items 1 and 1A")
        for fy, (acc, sid) in TENK.items()}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Amgen {q} earnings release (8-K, Exhibit 99.1)")
        for q, acc, sid, _ in REL}
# the 8-K of 2016-10-31 recasting the FY2015 10-K's Items 6, 7, 7A, 8 and 9A for ASU 2015-03 and ASU 2016-09: a vintage of its own
# (the MSFT recast rule); its exhibits 99.1 (Item 6), 99.2 (Item 7) and 99.4 (Item 8)
RECAST_ACC, RECAST_SID = "0000318154-16-000055", "AM70"
P8K_RECAST = source(RECAST_SID, RECAST_ACC, "eightk", "8-K__*.rows.txt",
                    "Amgen 8-K recasting the FY2015 10-K (Items 6, 7, 7A, 8 and 9A) for ASU 2015-03 and ASU 2016-09",
                    "history vintage: the recast five-year summary (Exhibit 99.1), MD&A product sales table (Exhibit 99.2), "
                    "statements of income and cash flows and balance sheet (Exhibit 99.4)")
RECAST_QUOTE = quote(P8K_RECAST, "Amgen Inc. (the Company) is filing this Current Report on Form 8-K solely to recast certain "
                                 "information in the Company's Annual Report on Form 10-K for the year ended December 31, 2015 (the "
                                 "2015 Form 10-K) in connection with its adoption of Accounting Standards Update No. 2015-03 (ASU "
                                 "2015-03), “Interest - Imputation of Interest (Subtopic 835-30): Simplifying the Presentation of Debt "
                                 "Issuance Costs,” and Accounting Standards Update No. 2016-09 (ASU 2016-09), \"Compensation - Stock "
                                 "Compensation (Topic 718): Improvements to Employee Share-Based Payment Accounting,\" beginning in the "
                                 "first quarter of 2016.")
RECAST_EX = {k: path("eightk", RECAST_ACC, f"EX-99.{n}__*.rows.txt") for k, n in (("item6", 1), ("item7", 2), ("item8", 4))}
# the Item 7.01 8-K of 2017-12-22 on U.S. tax reform: a GAAP net tax expense in dollars and words on the 2017 GAAP EPS guidance, no
# EPS range (the numbers-only rule keeps the Q3 2017 range)
TAX_ACC, TAX_SID = "0001193125-17-377669", "AM76"
P8K_TAX = source(TAX_SID, TAX_ACC, "eightk", "8-K__*.rows.txt", "Amgen 8-K (Item 7.01) on the expected impact of U.S. tax reform",
                 "the expected GAAP net tax expense of the tax reform legislation (in dollars) and its words on the 2017 GAAP EPS "
                 "guidance (no EPS range)")
TAX_QUOTES = [quote(P8K_TAX, s) for s in (
    "The Company expects to incur Generally Accepted Accounting Principles (“GAAP”) net tax expense of between $6 billion and $6.5 "
    "billion, recorded as the nominal amount or the present value of such amount with the balance accreting over time.",
    "This charge will impact the Company’s previously provided 2017 GAAP earnings per share (“EPS”) and tax rate guidance.",
    "However, this charge has no impact on the Company’s previously provided non-GAAP guidance.")]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2013-FY2016 10-Ks and the recast 8-K of 2016-10-31, each year from the latest filing that reports it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(p, fy):
    """Item 6, five-year summary: product sales, total revenues, net income, diluted EPS (newest first), and the listed 'Other'
    operating expense line where the summary prints it (the FY2016 10-K's summary does not: None)."""
    ls = lines_of(p)
    i = next(j for j, l in enumerate(ls) if re.match(r"Consolidated Statement of (Operations|Income) Data:", l))
    hdr = [int(x) for x in re.findall(r"\b(20\d\d)\b", ls[i])]
    quote(p, ls[i])
    assert hdr == list(range(fy, fy - 5, -1)), (fy, hdr)
    blk = ls[i:i + 16]
    g = lambda lab: nums(quote(p, next(l for l in blk if l.startswith(lab))))
    v = {"product": g("Product sales"), "revenues": g("Total revenues"), "net_income": g("Net income"),
         "eps": g("Diluted earnings")}
    oth = [l for l in blk if re.match(r"Other(\(\d+\))? \|", l)]
    v["other"] = nums(quote(p, oth[0])) if oth else None
    assert not [l for l in blk if l.startswith("Write-off of acquired in-process")], fy
    assert all(len(x) == 5 for x in v.values() if x is not None), (fy, v)
    return hdr, v


def statement(p, fy):
    """The statement of income (three years, newest first)."""
    ls = lines_of(p)
    k = [j for j, l in enumerate(ls) if l.startswith("Income before income taxes |")][0]
    blk = ls[k - 25:k]
    pick = lambda lab: nums(quote(p, [l for l in blk if l.startswith(lab)][-1]))
    after = ls[k:k + 12]
    s = {"product": pick("Product sales"), "revenues": pick("Total revenues"), "cos": pick("Cost of sales"),
         "other": pick("Other |"),
         "pretax": nums(quote(p, ls[k])),
         "tax": nums(quote(p, next(l for l in after if l.startswith("Provision for income taxes")))),
         "net_income": nums(quote(p, next(l for l in after if l.startswith("Net income |")))),
         "eps": nums(quote(p, [l for l in after if l.startswith("Diluted |")][0])),
         "shares": nums(quote(p, [l for l in after if l.startswith("Diluted |")][1]))}
    assert all(len(v) == 3 for v in s.values()), (fy, s)
    return s


PRODUCTS = ("Aranesp", "EPOGEN", "Neulasta/NEUPOGEN", "Neulasta", "NEUPOGEN", "ENBREL", "Sensipar/Mimpara", "XGEVA", "Prolia",
            "Other products")


def product_table(p, fy):
    """The MD&A product sales table: (product, $M this year, $M last year), and the U.S. and ROW totals."""
    ls = lines_of(p)
    i = next(j for j, l in enumerate(ls) if l.startswith("Total product sales |") and ls[j + 1].startswith("Total U.S. |"))
    grp, j = [], i - 1
    while True:
        cells = [c.strip() for c in ls[j].split("|")]
        name = re.sub(r"\s+", "", re.sub(r"[®™]|tm$", "", cells[0]))
        name = {"Otherproducts": "Other products"}.get(name, name)
        if name not in PRODUCTS:
            break
        quote(p, ls[j])
        v = dollars(ls[j])
        grp.insert(0, (name, v[0], v[1]))
        j -= 1
    tot = dollars(quote(p, ls[i]))
    us = dollars(quote(p, ls[i + 1]))
    assert ls[i + 2].startswith("Total ROW |"), (fy, ls[i + 2])
    intl = dollars(quote(p, ls[i + 2]))
    assert abs(sum(g[1] for g in grp) - tot[0]) < 1.5, (fy, "products add to total product sales", grp, tot)
    assert abs(us[0] + intl[0] - tot[0]) < 1.5 and abs(us[1] + intl[1] - tot[1]) < 1.5, (fy, "U.S. + ROW")
    return grp, us, intl, tot


def cashflow(p, fy):
    _, ocf = first(p, "Net cash provided by operating activities")
    _, capex = first(p, "Purchases of property, plant and equipment")
    rep = [l for l in lines_of(p) if l.startswith("Repurchases of common stock |") and "—" in l]
    quote(p, rep[-1])
    _, cash = first(p, "Cash and cash equivalents |")
    _, mkt = first(p, "Marketable securities |")
    return {"ocf": nums(ocf)[0], "capex": nums(capex)[0], "repurchase": nums(rep[-1])[-1], "cash": nums(cash)[0],
            "mkt": nums(mkt)[0]}


WHY = {   # each 10-K's Item 1 opening, its segment sentence, its reimbursement risk factor and its biosimilar sentence
    fy: ["Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is a global "
         "biotechnology pioneer that discovers, develops, manufactures and delivers innovative human therapeutics.",
         "We operate in one business segment: human therapeutics.",
         {2013: "Our sales depend on coverage and reimbursement from third-party payers.",
          2014: "Our sales depend on coverage and reimbursement from third-party payers.",
          2015: "Our sales depend on coverage and reimbursement from third-party payers, and pricing and reimbursement pressures "
                "may affect our profitability.",
          2016: "Our sales depend on coverage and reimbursement from third-party payers, and pricing and reimbursement pressures "
                "may affect our profitability."}[fy],
         {2013: "Certain of the existing patents on our principal products have recently expired or will expire over the next few "
                "years, and we expect to face increasing competition thereafter, including from biosimilars.",
          2014: "Certain of the existing patents on our principal products have recently expired or will expire this year or over "
                "the next few years, and we expect to face increasing competition thereafter, including from biosimilars.",
          2015: "Certain of the existing patents on our principal products have recently expired and we face new and increasing "
                "competition, including from biosimilars.",
          2016: "Certain of the existing patents on our principal products have expired, and we face new and increasing "
                "competition, including from biosimilars."}[fy]]
    for fy in (2013, 2014, 2015, 2016)}
DIV_10K = {   # the quarterly dividend each 10-K states as declared in December
    2013: (0.61, "Additionally, on December 13, 2013, the Board of Directors declared a quarterly cash dividend of $0.61 per share of "
                 "common stock, which will be paid on March 7, 2014 to all stockholders of record as of the close of business on "
                 "February 13, 2014."),
    2014: (0.79, "Additionally, on December 17, 2014, the Board of Directors declared a quarterly cash dividend of $0.79 per share of "
                 "common stock, which will be paid on March 6, 2015, to all stockholders of record as of the close of business on "
                 "February 12, 2015."),
    2015: (1.00, "Additionally, on December 15, 2015, the Board of Directors declared a quarterly cash dividend of $1.00 per share of "
                 "common stock, which will be paid on March 8, 2016, to all stockholders of record as of the close of business on "
                 "February 16, 2016."),
    2016: (1.15, "Additionally, on December 20, 2016, the Board of Directors declared a quarterly cash dividend of $1.15 per share of "
                 "common stock, which will be paid on March 8, 2017, to all stockholders of record as of the close of business on "
                 "February 15, 2017."),
}
# the theme words: no 10-K of the range names cloud computing, e-commerce, streaming, climate change or greenhouse gases (asserted
# below on each vintage's own 10-K text; the README names the scan)
THEME_RE = re.compile(r"cloud|e-commerce|ecommerce|streaming|climate|greenhouse", re.I)
VSPEC = [  # (fiscal year, source id, Item 6 path, Item 7 path, Item 8 path, the 10-K for Items 1 and 1A, recast?)
    (2013, "AM56", P10K[2013], P10K[2013], P10K[2013], P10K[2013], False),
    (2014, "AM61", P10K[2014], P10K[2014], P10K[2014], P10K[2014], False),
    (2015, "AM66", P10K[2015], P10K[2015], P10K[2015], P10K[2015], False),
    (2015, RECAST_SID, RECAST_EX["item6"], RECAST_EX["item7"], RECAST_EX["item8"], P10K[2015], True),
    (2016, "AM72", P10K[2016], P10K[2016], P10K[2016], P10K[2016], False),
]
VINTAGES = []
prev_v = BASE["history_vintages"][-1]
assert prev_v["fy_label"] == "FY12"
for fy, sid, p6, p7, p8, p1, recast in VSPEC:
    hdr, fv = five_year(p6, fy)
    st = statement(p8, fy)
    # the five-year summary and the statement agree on the years both report
    for j in range(3):
        assert (fv["eps"][j], fv["revenues"][j], fv["product"][j], fv["net_income"][j]) == \
            (st["eps"][j], st["revenues"][j], st["product"][j], st["net_income"][j]), (fy, j)
        if fv["other"] is not None:
            assert fv["other"][j] == st["other"][j], (fy, j)
    eps, rev, shares = dict(prev_v["eps_gaap"]), dict(prev_v["revenue_usd_b"]), dict(prev_v["diluted_shares_m"])
    eps_src, rev_src, sh_src = dict(prev_v["eps_sources"]), dict(prev_v["revenue_sources"]), dict(prev_v["shares_sources"])
    for j, y in enumerate(hdr):
        if str(y) in eps:
            assert eps[str(y)] == fv["eps"][j], (fy, y, "a restated EPS year: encode it first")
        if str(y) in rev:
            assert rev[str(y)] == round(fv["revenues"][j] / 1000, 3), (fy, y, "a restated revenue year: encode it first")
        eps[str(y)], rev[str(y)], eps_src[str(y)], rev_src[str(y)] = fv["eps"][j], round(fv["revenues"][j] / 1000, 3), sid, sid
    for j in range(3):
        y = str(fy - j)
        if y in shares:
            assert shares[y] == st["shares"][j], (fy, y, "a restated share count")
        shares[y], sh_src[y] = st["shares"][j], sid
    # the ten fiscal years to the latest one
    keep = lambda d: {k: v for k, v in d.items() if int(k) > fy - 10}
    eps, rev, shares, eps_src, rev_src, sh_src = map(keep, (eps, rev, shares, eps_src, rev_src, sh_src))
    # one-off tests (the AAPL FY2002 test and its mirror) on the listed 'Other' operating expense line (restructuring, legal and
    # acquisition items; the five-year summary's, or, where it prints none, the statement of income's three years) against each
    # year's net income: each under half, and no listed gain, so neither test is met
    other = fv["other"] if fv["other"] is not None else st["other"]
    for j in range(len(other)):
        ni = fv["net_income"][j]
        assert ni > 0 and fv["eps"][j] > 0 and 0 <= other[j] < 0.5 * ni, (fy, hdr[j], other[j], ni)
    grp, us, intl, tot = product_table(p7, fy)
    assert tot[0] == st["product"][0]
    cf = cashflow(p8, fy)
    why = [f"'{quote(p1, s)}' (FY{fy} 10-K)" for s in WHY[fy]]
    assert not THEME_RE.search(text(p1)), (fy, "a theme word in the 10-K: read it first")
    div = DIV_10K[fy]
    quote(p1, div[1])
    rep_text = f"repurchases of common stock ${-cf['repurchase']:,.0f}M in {fy}"
    groups = sorted(([n, round(v / 1000, 3), pct(v, pv)] for n, v, pv in grp), key=lambda g: -g[1])
    doc = f"the 8-K of 2016-10-31 recasting the FY{fy} 10-K" if recast else f"FY{fy} 10-K"
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values()}, key=lambda s: int(s[2:])),
        "company": "Amgen Inc.", "exchange": "Nasdaq", "fy_label": f"FY{fy % 100:02d}",
        "business_line": prev_v["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": eps, "eps_normalized": dict(eps), "eps_sources": eps_src,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "total revenues",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": prev_v["shares_note"],
        "pe_window_start": "2003-01-01",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["revenues"][0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${st['pretax'][0]:,.0f}M / total revenues "
                                      f"${st['revenues'][0]:,.0f}M ({doc})",
        "prev_fy_gross_margin": round((st["product"][0] - st["cos"][0]) / st["product"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["revenues"][0], st["revenues"][1]),
        "prev_fy_us_pct": pct(us[0], us[1]), "prev_fy_intl_pct": pct(intl[0], intl[1]),
        "tax_rate": round(st["tax"][0] / st["pretax"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / pre-tax ${st['pretax'][0]:,.0f}M "
                    f"({doc})",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less purchases of property, plant and "
                    f"equipment ${-cf['capex']:,.0f}M" + (" (as recast for ASU 2016-09)" if recast else ""),
        "cash_b": round((cf["cash"] + cf["mkt"]) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M and marketable securities ${cf['mkt']:,.0f}M at December 31",
        "dividend_annual": round(div[0] * 4, 2),
        "dividend_note": f"${div[0]:.2f} quarterly ('{div[1]}', FY{fy} 10-K)",
        "cash_return_text": f"dividend ${div[0]:.2f} a quarter; {rep_text} ({doc}, statement of stockholders' equity)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} product sales by product ({doc}, MD&A product sales table)",
        "why": "; ".join(why),
    }
    assert min(int(k) for k in eps) == fy - 9 and "eps_first_excluded" not in prev_v
    label = ("'adjusted' (called 'non-GAAP' from the Q2 2016 release)" if SOURCES[sid]["published"] >= "2016-07-28"
             else "'adjusted'")   # the Q2 2016 release (2016-07-28) is the first to say 'non-GAAP'
    norm_txt = ("diluted EPS, GAAP, each year from the latest filing that reports it (the five-year summaries; the ten fiscal years "
                f"to the latest one); the company's {label} EPS excludes the amortization of acquired intangible assets and stock "
                "option expense, which recur, besides acquisition, restructuring, legal and other items, so it is shown only (the "
                "NKE FY2007, PFE, BMY and LLY rule); no year in the history has listed one-off items larger than half its net "
                "income")
    if recast:
        # the recast changes no figure the history reads but operating cash flow (ASU 2016-09); asserted against the FY2015 10-K
        v0 = VINTAGES[-1]
        for k in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "prev_fy_pretax_margin", "prev_fy_gross_margin",
                  "prev_fy_sales_growth", "prev_fy_us_pct", "prev_fy_intl_pct", "tax_rate", "groups", "cash_b", "dividend_annual"):
            assert v[k] == v0[k], (k, v[k], v0[k])
        assert v["fcf_b"] != v0["fcf_b"]
        norm_txt += (f"; the 8-K of 2016-10-31 recasts the FY2015 10-K's Items 6, 7, 7A, 8 and 9A for ASU 2015-03 and ASU "
                     f"2016-09, a vintage of its own (the MSFT recast rule): every figure the history reads is unchanged but "
                     f"FY15 operating cash flow (${cf['ocf']:,.0f}M, first {v0['fcf_note'].split(' less')[0].split('activities ')[1]})")
        v["fcf_note"] += f"; the FY2015 10-K's free cash flow was ${v0['fcf_b']:.2f}B"
        v["recast_note"] = f"'{RECAST_QUOTE}'"
    v["normalization"] = norm_txt
    VINTAGES.append(v)
    prev_v = v

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FX = re.compile(r"Excluding the impact of foreign exchange, total product sales (increased|decreased) (\d+) percent"
                r"|Excluding the impact of foreign exchange, total product sales were relatively unchanged")
REP = re.compile(r"(?:During the \w+ quarter, the Company repurchased [\d.]+ million shares of common stock at a total cost of "
                 r"\$[\d.,]+ (?:b|m)illion\.|The Company did not repurchase shares in the \w+ quarter)")
# the fiscal-year total revenue guide of each release: {fiscal year: (quote, low, high)} in $ billions
REV = {
    "Q4 2013": {2014: ("Total revenues to be in the range of $19.2 billion to $19.6 billion", 19.2, 19.6)},
    "Q1 2014": {2014: ("Total revenues to be in the range of $19.2 billion to $19.6 billion", 19.2, 19.6)},
    "Q2 2014": {2014: ("Total Revenues to be in the range of $19.5 billion to $19.7 billion", 19.5, 19.7)},
    "Q3 2014": {2014: ("Total revenues to be in the range of $19.8 billion to $20.0 billion", 19.8, 20.0)},
    "Q4 2014": {2015: ("Total revenues to be in the range of $20.8 billion to $21.3 billion", 20.8, 21.3)},
    "Q1 2015": {2015: ("Total revenues in the range of $20.9 billion to $21.3 billion", 20.9, 21.3)},
    "Q2 2015": {2015: ("Total revenues in the range of $21.1 billion to $21.4 billion", 21.1, 21.4)},
    "Q3 2015": {2015: ("Total revenues in the range of $21.4 billion to $21.6 billion", 21.4, 21.6),
                2016: ("Total revenues in the range of $21.7 billion to $22.3 billion", 21.7, 22.3)},
    "Q4 2015": {2016: ("Total revenues in the range of $22.0 billion to $22.5 billion", 22.0, 22.5)},
    "Q1 2016": {2016: ("Total revenues in the range of $22.2 billion to $22.6 billion", 22.2, 22.6)},
    "Q2 2016": {2016: ("Total revenues in the range of $22.5 billion to $22.8 billion", 22.5, 22.8)},
    "Q3 2016": {2016: ("Total revenues in the range of $22.6 billion to $22.8 billion", 22.6, 22.8)},
    "Q4 2016": {2017: ("Total revenues in the range of $22.3 billion to $23.1 billion", 22.3, 23.1)},
    "Q1 2017": {2017: ("Total revenues in the range of $22.3 billion to $23.1 billion, unchanged from previous guidance", 22.3, 23.1)},
    "Q2 2017": {2017: ("Total revenues in the range of $22.5 billion to $23.0 billion", 22.5, 23.0)},
    "Q3 2017": {2017: ("Total revenues in the range of $22.7 billion to $23.0 billion", 22.7, 23.0)},
}
DIV_REL = {   # the first filing that states each new quarterly rate as declared (the Q4 release, before its 10-K)
    "Q4 2013": (0.61, "The Company’s first quarter 2014 dividend of $0.61 per share declared on Dec. 13, 2013, will be paid on Mar. 7, "
                      "2014, to all stockholders of record as of the close of business on Feb. 13, 2014."),
    "Q4 2014": (0.79, "The Company’s first quarter 2015 dividend of $0.79 per share declared on Dec. 17, 2014, will be paid on March 6, "
                      "2015, to all stockholders of record as of Feb. 12, 2015."),
    "Q4 2015": (1.00, "The Company’s first quarter 2016 dividend of $1.00 per share declared on Dec. 15, 2015, will be paid on March 8, "
                      "2016, to all stockholders of record as of Feb. 16, 2016."),
    "Q4 2016": (1.15, "The Company’s first quarter 2017 dividend of $1.15 per share declared on Dec. 20, 2016, will be paid on March 8, "
                      "2017, to all stockholders of record as of Feb. 15, 2017."),
}
# the Q3 2015 release's 'Dividend planned to be increased 27 percent to $1.00 per share in the first quarter of 2016.' is an intention,
# no declared rate (the AMGN 2010-2013 reading of the 2011 meeting 8-K)
DIV_PLANNED = ("Q3 2015", "Dividend planned to be increased 27 percent to $1.00 per share in the first quarter of 2016.")
STMT = {fy: statement(P10K[fy], fy) for fy in TENK}
# the FY2012 U.S. and ROW product sales from the Q4 2012 release's full-year table (published 2013-01-24), the base for FY2013's growth
_P12 = path("eightk", "0001193125-13-020738", "EX-99.1__*.rows.txt")
_l12 = lines_of(_P12)
_h12 = [j for j, l in enumerate(_l12) if re.search(r"\bUS \| ROW \| TOTAL", l)][1]
_v12 = nums(quote(_P12, next(l for l in _l12[_h12:] if l.startswith("Total product sales |"))))
PRINTS, GUIDES, DIVS = [], [], []
prior_q = {}   # (q, fy) -> print, the base's included
for p0 in BASE["prints"]:
    prior_q[(p0["q"], p0["fy"])] = p0
fy_raw = {2012: {"us": _v12[0], "intl": _v12[1]}}    # fiscal year -> the Q4 release's full-year U.S. and ROW product sales
assert _v12[2] == 16639
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed, when = dated(acc)
    t = norm(text(p))
    qn, fy = int(q[1]), int(q[-4:])
    ls = lines_of(p)
    # the three-month statement of operations; format A: GAAP | adjustments | adjusted for each period (to 2011); format B: GAAP
    # columns only (three months now, a year ago, then the year to date)
    i_ps, l_ps = first(p, "Product sales |")
    i_cos, l_cos = first(p, "Cost of sales", i_ps)
    fmt = "A" if len(nums(l_cos)) == 6 else "B"
    ps, rv = nums(l_ps), nums(first(p, "Total revenues |", i_ps)[1])
    cos = nums(l_cos)
    i_pre, l_pre = first(p, "Income before income taxes |", i_ps)
    pre = nums(l_pre)
    i_ep, l_ep = first(p, "Diluted", i_pre)
    eps = nums(l_ep)
    i_sh, l_sh = first(p, "Diluted", i_ep + 1)
    sh = nums(l_sh)
    if fmt == "A":
        assert len(ps) == 4 and len(rv) == 4 and len(cos) == 6 and len(pre) == 6 and len(eps) == 4, (q, ps, rv, cos, pre, eps)
        assert abs(pre[0] + pre[1] - pre[2]) < 1.5 and abs(pre[3] + pre[4] - pre[5]) < 1.5, (q, pre)
        cur = dict(ps=ps[0], ps0=ps[2], rv=rv[0], rv0=rv[2], cos=cos[0], cos0=cos[3], pre=pre[0], pre0=pre[3], eps=eps[0],
                   eps0=eps[2], adj=eps[1], adj0=eps[3], sh=sh[0])
    else:
        assert all(len(x) in (2, 4) for x in (ps, rv, cos, pre, eps, sh)), (q, ps, rv, cos, pre, eps, sh)
        _, l_adj = first(p, "Diluted EPS |")
        adj = nums(l_adj)
        cur = dict(ps=ps[0], ps0=ps[1], rv=rv[0], rv0=rv[1], cos=cos[0], cos0=cos[1], pre=pre[0], pre0=pre[1], eps=eps[0],
                   eps0=eps[1], adj=adj[1], adj0=adj[3], sh=sh[0])
        assert (adj[0], adj[2]) == (eps[0], eps[1]), (q, "the reconciliation's GAAP EPS equals the statement's")
    raw = {"rev_m": cur["rv"], "rev_prior_m": cur["rv0"], "ps_m": cur["ps"], "ps_prior_m": cur["ps0"], "cos_m": cur["cos"],
           "cos_prior_m": cur["cos0"], "pretax_m": cur["pre"], "pretax_prior_m": cur["pre0"], "diluted_shares_m": cur["sh"]}
    # the product sales table: U.S. and international three months (format A tables: this quarter and the year-ago quarter;
    # the 'US | ROW | TOTAL' tables from the Q2 2012 release: this quarter by region and the year-ago total only)
    i_hdr = next((j for j, l in enumerate(ls) if re.search(r"\bUS \| (Q\d ‘\d\d)?ROW \| TOTAL", l)), None)
    yago = prior_q[(qn, fy - 1)]
    if i_hdr is None:
        i_tp = next(j for j, l in enumerate(ls) if j > i_sh and l.startswith("Total product sales |")
                    and re.match(r"U\.?S\.? \|", ls[j + 1]))
        us = nums(quote(p, ls[i_tp + 1]))
        it = nums(quote(p, ls[i_tp + 2]))
        assert ls[i_tp + 2].startswith("International |"), q
        us_m, us0, it_m, it0 = us[0], us[1], it[0], it[1]
        geo_src = "the release's product sales table"
    else:
        quote(p, ls[i_hdr])
        i_tp = next(j for j in range(i_hdr, len(ls)) if ls[j].startswith("Total product sales |"))
        v = nums(quote(p, ls[i_tp]))
        us_m, it_m = v[0], v[1]
        assert abs(us_m + it_m - v[2]) < 1.5 and v[2] == cur["ps"] and v[3] == cur["ps0"], (q, v)
        # the year-ago quarter's split from the year-ago release's own table (published a year before; its total asserted equal)
        assert yago["raw"]["ps_m"] == v[3], (q, "the year-ago total equals the year-ago release's own")
        us0, it0 = yago["raw"]["us_m"], yago["raw"]["intl_m"]
        geo_src = (f"this quarter from the release's 'US | ROW | TOTAL' table (ROW: the rest of the world), the year-ago quarter's "
                   f"split from the {yago['quarter']} release ({yago['source']}), whose total product sales the table repeats")
    assert abs(us_m + it_m - cur["ps"]) < 1.5 and abs(us0 + it0 - cur["ps0"]) < 1.5, (q, "U.S. + international")
    raw.update(us_m=us_m, us_prior_m=us0, intl_m=it_m, intl_prior_m=it0)
    m = FX.search(t)
    if m:
        lc = 0.0 if "relatively unchanged" in m.group(0) else (1 if m.group(1) == "increased" else -1) * float(m.group(2))
        lc_note = f"'{quote(p, m.group(0))}'"
    else:
        lc, lc_note = None, "the release states no total product sales growth excluding foreign exchange"
    gm, gm0 = (cur["ps"] - cur["cos"]) / cur["ps"] * 100, (cur["ps0"] - cur["cos0"]) / cur["ps0"] * 100
    tm, tm0 = cur["pre"] / cur["rv"] * 100, cur["pre0"] / cur["rv0"] * 100
    rep = REP.search(t)
    cash_ret = f"'{quote(p, rep.group(0))}'" if rep else "the release has no share repurchase sentence"
    rt = (f"8-K accepted {filed}, so it is public before the open of the next trading day {pub}" if when == "after" else
          f"8-K accepted {filed}: public before the open of {pub}, whose close it meets")
    assert when in ("after", "before"), (q, filed)
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(ALLROWS[acc][1][:10]).strftime("%b %d").replace(" 0", " "),
          "release_time": rt, "period_end": f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
          "raw": raw,
          "sales_b": round(cur["rv"] / 1000, 3), "sales_pct": pct(cur["rv"], cur["rv0"]),
          "ps_pct": pct(cur["ps"], cur["ps0"]),
          "us_pct": pct(us_m, us0), "intl_pct": pct(it_m, it0),
          "geo_note": (f"U.S. product sales ${us_m:,.0f}M against ${us0:,.0f}M, international ${it_m:,.0f}M against ${it0:,.0f}M "
                       f"({geo_src})"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": cur["eps"], "eps_q_prior": cur["eps0"], "diluted_shares_m": cur["sh"],
          "lc_pct": lc, "lc_note": lc_note, "cash_return_text": cash_ret, "next_print": nxt,
          "eps_note": f"GAAP diluted EPS ${cur['eps']:.2f} against ${cur['eps0']:.2f}; the company's adjusted ${cur['adj']:.2f} "
                      f"against ${cur['adj0']:.2f} (shown only)"}
    # a year-ago column must equal the year-ago release's own, or the print says how it was restated
    notes = []
    assert (yago["raw"]["rev_m"], yago["raw"]["ps_m"]) == (cur["rv0"], cur["ps0"]), (q, "year-ago revenues as first published")
    if yago["raw"]["cos_m"] != cur["cos0"]:
        m2 = re.search(r"(For the three (?:and six )?months ended \w+ \d+, 2012,|The 2012) expenses related to amortization of "
                       r"certain acquired intangible assets within operating expenses have been reclassified to conform to the "
                       r"current year presentation\.", t)
        assert m2 and fy == 2013, (q, "an unexplained cost of sales restatement")
        notes.append(f"from 2013 cost of sales includes the amortization of certain acquired intangible assets, and the year-ago "
                     f"quarter is restated to match ('{quote(p, m2.group(0))}'): cost of sales ${cur['cos0']:,.0f}M against "
                     f"${yago['raw']['cos_m']:,.0f}M first published; both columns on the new basis, as published")
    if abs(yago["raw"]["pretax_m"] - cur["pre0"]) > 0.5 or abs(yago["eps_q"] - cur["eps0"]) > 0.001:
        assert fy == 2009 and qn == 4, (q, "an unexplained pre-tax or EPS restatement")
        notes.append(f"the year-ago quarter's pre-tax income and EPS are restated in this release for FSP APB 14-1 (convertible "
                     f"debt, adopted 2009-01-01, applied retrospectively): ${cur['pre0']:,.0f}M and ${cur['eps0']:.2f}, first "
                     f"published as ${yago['raw']['pretax_m']:,.0f}M and ${yago['eps_q']:.2f}; each print reads its own "
                     f"release's columns, as published")
    if notes:
        pr["note"] = "; ".join(notes)
    # ── the Q4 release's full year, until the 10-K ──
    if qn == 4:
        if fmt == "A":
            g1 = lambda lab: nums(first(p, lab, i_sh + 1)[1])
            fps, frv, fcos, fpre, ftax = (g1("Product sales |"), g1("Total revenues |"), g1("Cost of sales"),
                                          g1("Income before income taxes |"), g1("Provision for income taxes"))
            i_fe, l_fe = first(p, "Diluted", first(p, "Income before income taxes |", i_sh + 1)[0])
            fe = nums(l_fe)
            fsh = nums(first(p, "Diluted", i_fe + 1)[1])
            F = dict(ps=fps[0], ps0=fps[2], rv=frv[0], rv0=frv[2], cos=fcos[0], pre=fpre[0], tax=ftax[0], eps=fe[0], eps0=fe[2],
                     adj=fe[1], sh=fsh[0])
            i_tp = next(j for j, l in enumerate(ls) if j > i_sh and l.startswith("Total product sales |")
                        and re.match(r"U\.?S\.? \|", ls[j + 1]))
            fus, fit = nums(ls[i_tp + 1]), nums(ls[i_tp + 2])
            fus_m, fus0, fit_m, fit0 = fus[2], fus[3], fit[2], fit[3]
            fgeo = "the release's product sales table"
        else:
            ftax = nums(first(p, "Provision for income taxes", i_pre)[1])
            _, l_fa = first(p, "Diluted EPS |", nth=1)
            fa = nums(l_fa)
            F = dict(ps=ps[2], ps0=ps[3], rv=rv[2], rv0=rv[3], cos=cos[2], pre=pre[2], tax=ftax[2], eps=eps[2], eps0=eps[3],
                     adj=fa[1], sh=sh[2])
            assert (fa[0], fa[2]) == (eps[2], eps[3]), q
            hdrs = [j for j, l in enumerate(ls) if re.search(r"\bUS \| ROW \| TOTAL", l)]
            i_tp = next(j for j in range(hdrs[1], len(ls)) if ls[j].startswith("Total product sales |"))
            v = nums(quote(p, ls[i_tp]))
            assert v[2] == F["ps"] and v[3] == F["ps0"], (q, v)
            fus_m, fit_m = v[0], v[1]
            fus0, fit0 = fy_raw[fy - 1]["us"], fy_raw[fy - 1]["intl"]
            fgeo = f"the release's full-year 'US | ROW | TOTAL' table; {fy - 1} from the Q4 {fy - 1} release"
        fy_raw[fy] = {"us": fus_m, "intl": fit_m}
        y = fy
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": F["eps"], "revenue_usd_b": round(F["rv"] / 1000, 3),
            "revenue_label": "total revenues", "diluted_shares_m": F["sh"],
            "normalization_note": f"FY{y % 100:02d} ${F['eps']:.2f} GAAP diluted EPS from the {q} release (the company's adjusted "
                                  f"${F['adj']:.2f} also removes recurring amortization and stock option expense" +
                                  (" and convertible notes interest" if "Non-cash interest expense associated with our convertible "
                                   "notes" in t else "") + ": shown only)",
            "pretax_margin": round(F["pre"] / F["rv"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before income taxes ${F['pre']:,.0f}M / total revenues ${F['rv']:,.0f}M "
                                  f"({q} release)",
            "gross_margin": round((F["ps"] - F["cos"]) / F["ps"] * 100, 2), "sales_growth": pct(F["rv"], F["rv0"]),
            "us_pct": pct(fus_m, fus0), "intl_pct": pct(fit_m, fit0),
            "tax_rate": round(F["tax"] / F["pre"], 4),
            "tax_note": f"FY{y % 100:02d} provision ${F['tax']:,.0f}M / pre-tax ${F['pre']:,.0f}M"}
        # the prior year as this release prints it, against the latest 10-K public before it: a restated EPS extends with it
        # (the LMT, SPGI and CB 'restates' rule), until the 10-K that follows
        last_v = [v for v in BASE["history_vintages"] + VINTAGES if v["published"] < pub][-1]
        if abs(last_v["eps_gaap"][str(y - 1)] - F["eps0"]) > 0.001:
            pr["fy_actual"]["restates_eps"] = {str(y - 1): F["eps0"]}
            pr["fy_actual"]["restates_eps_note"] = (
                f"FY{(y - 1) % 100:02d} EPS ${F['eps0']:.2f} as the {q} release restates it for FSP APB 14-1 (first "
                f"${last_v['eps_gaap'][str(y - 1)]:.2f} in the {last_v['fy_label']} 10-K), until the 10-K")
            assert y == 2009, q
        assert abs(last_v["revenue_usd_b"][str(y - 1)] - round(F["rv0"] / 1000, 3)) < 1e-9, (q, "prior-year revenue restated")
        # the 10-K that follows must report the same year
        if y in STMT:
            st = STMT[y]
            assert (st["revenues"][0], st["pretax"][0], st["shares"][0], st["eps"][0], st["product"][0], st["cos"][0]) == \
                (F["rv"], F["pre"], F["sh"], F["eps"], F["ps"], F["cos"]), (y, "Q4 release vs 10-K")
    prior_q[(qn, fy)] = pr
    PRINTS.append(pr)
    # ── guides in this release (fiscal-year GAAP and adjusted EPS ranges, the total revenue range) ──
    ge = [l for l in ls if re.match(r"GAAP diluted EPS guidance \|", l)]
    ga = [l for l in ls if re.match(r"(“Adjusted”|Adjusted|Non-GAAP) diluted EPS guidance \|", l)]
    assert len(ge) == 1 and len(ga) == 1, (q, ge, ga)
    quote(p, ge[0])
    quote(p, ga[0])
    gv, av = re.findall(r"\d+\.\d\d", ge[0]), re.findall(r"\d+\.\d\d", ga[0])
    gfy = fy + (1 if qn == 4 else 0)
    gfys = sorted(REV[q])
    assert gfys[0] == gfy and len(gv) == len(av) == 2 * len(gfys), (q, gv, av, gfys)
    hdr_re = (rf"EPS Guidance for the Year Ending December 31, {gfy}" if len(gfys) == 1 else
              rf"EPS Guidance for the Years Ending December 31, {gfys[0]} and {gfys[1]}")
    quote(p, re.search(hdr_re, t).group(0))
    adj_label = "non-GAAP" if ga[0].startswith("Non-GAAP") else "adjusted"
    for k, y in enumerate(gfys):
        g = {"fy": y, "published": pub, "source": sid, "doc": f"{q} release",
             "eps_guide": [float(gv[2 * k]), float(gv[2 * k + 1])], "eps_adj": [float(av[2 * k]), float(av[2 * k + 1])],
             "eps_adj_label": adj_label}
        rq = REV[q][y]
        quote(p, rq[0])
        g["rev_guide_usd_b"] = [rq[1], rq[2]]
        g["rev_label"] = "total revenue"
        g["rev_quote"] = rq[0]
        assert f"${rq[1]:.1f} billion to ${rq[2]:.1f} billion" in rq[0], q
        if y > gfy:
            g["note"] = (f"the {q} release's preliminary FY{y} guidance, published with the FY{gfy} guide (the FY{y} range is "
                         f"read only once FY{y} is the current year)")
        GUIDES.append(g)
    if q == DIV_PLANNED[0]:
        quote(p, DIV_PLANNED[1])
    if q in DIV_REL:
        rate, s = DIV_REL[q]
        quote(p, s)
        DIVS.append({"published": pub, "source": sid, "quarterly": rate,
                     "note": f"${rate:.2f} quarterly ('{s}', {q} release)"})

# the Item 7.01 8-K of 2017-12-22: words on the 2017 GAAP EPS guidance and a tax expense in dollars, no EPS range (the Q3 2017 range
# stands: the numbers-only rule)
GUIDES.append({"fy": 2017, "published": dated(TAX_ACC)[0], "source": TAX_SID, "doc": "8-K of 2017-12-22",
               "note": (f"the 8-K of 2017-12-22 on U.S. tax reform gives no EPS range: '{TAX_QUOTES[0]}' '{TAX_QUOTES[1]}' "
                        f"'{TAX_QUOTES[2]}' (words on the GAAP guide, so the last numeric GAAP range stands)")})

# each print's and guide's supports line
for pr in PRINTS:
    r = pr["raw"]
    s = SOURCES[pr["source"]]
    s["supports"] = (
        f"{pr['quarter']}: statement of operations (total revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M, product "
        f"sales ${r['ps_m']:,.0f}M, cost of sales ${r['cos_m']:,.0f}M, income before income taxes ${r['pretax_m']:,.0f}M, GAAP "
        f"diluted EPS ${pr['eps_q']:.2f}), product sales by U.S. and international" +
        (", product sales growth excluding foreign exchange as stated" if pr["lc_pct"] is not None else "") +
        (f", the full year {pr['fy']} (EPS ${pr['fy_actual']['eps_normalized']:.2f})" if pr.get("fy_actual") else ""))
for g in GUIDES:
    s = SOURCES[g["source"]]
    if "eps_guide" not in g:
        continue
    s["supports"] += (f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, {g['eps_adj_label']} EPS "
                      f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, total revenue ${g['rev_guide_usd_b'][0]:.1f}-"
                      f"{g['rev_guide_usd_b'][1]:.1f}B")
for d in DIVS:
    SOURCES[d["source"]]["supports"] += f"; the quarterly dividend ${d['quarterly']:.2f}"
for fy, (acc, sid) in TENK.items():
    SOURCES[sid]["supports"] += f"; the quarterly dividend ${DIV_10K[fy][0]:.2f} declared in December {fy}"

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2014_2017"] = (
    "2014-2017 appended by retro/generators/amgn/gen_amgn_1417.py from the filings accepted 2014-01-01 to 2017-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-01); every earlier fact unchanged (asserted). "
    "Vintages: the FY2013-FY2016 10-Ks and the 8-K of 2016-10-31 recasting the FY2015 10-K for ASU 2015-03 and ASU 2016-09 (a "
    "vintage of its own; only operating cash flow moves), each year from the latest filing that reports it, the ten fiscal years to "
    "the latest one; no restatement of any EPS, revenue or share figure. Prints: the Q4 2013 to Q3 2017 releases, every one after "
    "the close; the year-ago regional split is the year-ago release's own. Guides: each release's GAAP EPS range (the "
    "reconciliation table; the company's adjusted, from Q2 2016 'non-GAAP', range shown only) and total revenue range in dollars; "
    "the Q3 2015 release also guides 2016 (preliminary); the 8-K of 2017-12-22 (U.S. tax reform) gives words and a tax expense, "
    "no EPS range. Dividends: the first filing that states each quarterly rate as declared (each Q4 release).")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVS
for k in ("rule_t", "events", "company_names", "splits", "distributions", "price_basis", "ticker", "_doc_2008_2009", "_doc_2010_2013"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2014-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
# the key order of the base sheet, the 2014-2017 note after the 2010-2013 one
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amgn_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMGN.json reproduced byte for byte" if same else "AMGN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> "
      f"{os.path.join(D, 'checklist_amgn_1417.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ps_pct"], pr["lc_pct"], pr["us_pct"], pr["intl_pct"],
          pr["gross_margin_bp"], pr["pretax_margin_bp"], pr["eps_q"], pr.get("fy_actual", {}).get("eps_normalized"),
          pr.get("fy_actual", {}).get("restates_eps"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_gaap"], v["dividend_annual"])
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g.get("eps_guide"), g.get("rev_guide_usd_b"))
