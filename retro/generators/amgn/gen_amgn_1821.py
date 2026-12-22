#!/usr/bin/env python3
"""
Extend retro/facts/AMGN.json (Amgen Inc., Nasdaq: AMGN, CIK 318154) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from Amgen's own filings.

    python3 -I retro/generators/amgn/gen_amgn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/amgn/gen_amgn_1013.py FILINGS_DIR       # + 2010-2013
    python3 -I retro/generators/amgn/gen_amgn_1417.py FILINGS_DIR       # + 2014-2017, the base (byte for byte)
    python3 -I retro/generators/amgn/gen_amgn_1821.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amgn_1821.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 318154 DIR
    python3 retro/tools/edgar.py fetch 318154 DIR --from 2017-01-01 --to 2021-12-31 --forms 8-K 10-K 10-K/A 8-K/A
    (plus the fetches the earlier generators name, for the base; the Q4 2016 release of 2017-02-02 gives FY2016's U.S. and ROW
    product sales, the base of FY2017's regional growth)
The base is retro/facts/AMGN.json as gen_amgn_1417.py writes it (the 2008-2017 sheet): every earlier source, vintage, print, guide,
dividend and the rule-T block are asserted unchanged, and this script only appends. As in the earlier generators, every raw figure is
read from its own labelled row (a release's statement of income, product sales table and EPS guidance reconciliation, a 10-K's
five-year summary, statement of income, product sales table, cash flow statement and balance sheet), every rate is computed, every
quoted sentence is asserted word for word in its own filing, and DIR/checklist_amgn_1821.json is written for retro/tools/verbatim.py.
Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day;
before 09:30 ET, that day, public before the open; during the session, that day. Only filings accepted on or before 2021-12-31 are
read. --check compares the output with the committed fact sheet (which must then hold the 2018-2021 facts already: the base is cut
back to 2017 first).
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
CUT = "2021-12-31"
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
if CHECK:      # the committed sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base (everything published before 2018)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 76},
            **{k: [x for x in BASE[k] if x["published"] < "2018-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2018_2021", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 76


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
usd = lambda v: f"$({-v:.2f})" if v < 0 else f"${v:.2f}"      # a per-share figure; a loss in parentheses

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The filings of 2018-2021, in publication order (source ids continue the base's AM1-AM76)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2017", "0001193125-18-029315", "AM77", "Q1 2018 print (late April)"),
    ("Q1 2018", "0001193125-18-128816", "AM79", "Q2 2018 print (late July)"),
    ("Q2 2018", "0001193125-18-227779", "AM80", "Q3 2018 print (late October)"),
    ("Q3 2018", "0000318154-18-000020", "AM81", "Q4 2018 print (late January or early February)"),
    ("Q4 2018", "0000318154-19-000004", "AM82", "Q1 2019 print (late April)"),
    ("Q1 2019", "0000318154-19-000015", "AM84", "Q2 2019 print (late July)"),
    ("Q2 2019", "0000318154-19-000035", "AM85", "Q3 2019 print (late October)"),
    ("Q3 2019", "0000318154-19-000044", "AM86", "Q4 2019 print (late January or early February)"),
    ("Q4 2019", "0000318154-20-000012", "AM88", "Q1 2020 print (late April)"),
    ("Q1 2020", "0000318154-20-000027", "AM90", "Q2 2020 print (late July)"),
    ("Q2 2020", "0000318154-20-000046", "AM91", "Q3 2020 print (late October)"),
    ("Q3 2020", "0000318154-20-000058", "AM92", "Q4 2020 print (late January or early February)"),
    ("Q4 2020", "0000318154-21-000005", "AM93", "Q1 2021 print (late April)"),
    ("Q1 2021", "0000318154-21-000017", "AM95", "Q2 2021 print (late July or early August)"),
    ("Q2 2021", "0000318154-21-000031", "AM96", "Q3 2021 print (late October or early November)"),
    ("Q3 2021", "0000318154-21-000042", "AM97", "Q4 2021 print (late January or early February)"),
]
TENK = {2017: ("0000318154-18-000004", "AM78"), 2018: ("0000318154-19-000008", "AM83"),
        2019: ("0000318154-20-000017", "AM89"), 2020: ("0000318154-21-000010", "AM94")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Amgen FY{fy} 10-K",
                   "history vintage: five-year summary, statements of income and cash flows, balance sheet, product sales table, "
                   "Items 1 and 1A")
        for fy, (acc, sid) in TENK.items()}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Amgen {q} earnings release (8-K, Exhibit 99.1)")
        for q, acc, sid, _ in REL}
# the 8-K of 2019-11-21 (Items 2.01 and 7.01) closing the Otezla acquisition: an updated 2019 guide with its own GAAP EPS
# reconciliation (accepted before the open)
OTZ_ACC, OTZ_SID = "0001193125-19-297010", "AM87"
P8K_OTZ = source(OTZ_SID, OTZ_ACC, "eightk", "EX-99.1__*.rows.txt",
                 "Amgen 8-K (Items 2.01 and 7.01) on the completed Otezla acquisition, with updated 2019 guidance (Exhibit 99.1)")
# the 10-K/A of 2020-02-13 only inserts the auditor's conformed signature: no vintage (asserted)
TENKA = path("tenk", "0000318154-20-000019", "10-K_A__*.rows.txt")
quote(TENKA, "is being filed for the sole purpose of inserting the conformed signature of Ernst & Young LLP, the Company’s "
             "independent auditor, which was inadvertently omitted from the Original Form 10-K.")
# the FY2016 U.S. and ROW product sales from the Q4 2016 release's full-year table (published 2017-02-03), the base of FY2017's
# regional growth
_P16 = path("eightk", "0001193125-17-029270", "EX-99.1__*.rows.txt")
_l16 = lines_of(_P16)
_h16 = [j for j, l in enumerate(_l16) if re.search(r"\bUS \| ROW \| TOTAL", l)][1]
_v16 = nums(quote(_P16, next(l for l in _l16[_h16:] if l.startswith("Total product sales |"))))
assert _v16[2] == 21892

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2017-FY2020 10-Ks, each year from the latest filing that reports it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(p, fy):
    """Item 6, five-year summary: product sales, total revenues, net income, diluted EPS (newest first); from the FY2016 10-K the
    summary prints no 'Other' operating expense line (the statement of income's is read instead)."""
    ls = lines_of(p)
    i = next(j for j, l in enumerate(ls) if re.match(r"Consolidated Statements? of (Operations|Income) Data:", l))
    hdr = [int(x) for x in re.findall(r"\b(20\d\d)\b", ls[i])]
    quote(p, ls[i])
    assert hdr == list(range(fy, fy - 5, -1)), (fy, hdr)
    blk = ls[i:i + 16]
    g = lambda lab: nums(quote(p, next(l for l in blk if l.startswith(lab))))
    v = {"product": g("Product sales"), "revenues": g("Total revenues"), "net_income": g("Net income"),
         "eps": g("Diluted earnings")}
    assert not [l for l in blk if re.match(r"Other(\(\d+\))? \|", l)], fy
    assert not [l for l in blk if l.startswith("Write-off of acquired in-process")], fy
    assert all(len(x) == 5 for x in v.values()), (fy, v)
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
            "KYPROLIS", "Otezla", "Repatha", "Other products")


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


OPENING = ("Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is committed to "
           "unlocking the potential of biology for patients suffering from serious illnesses by discovering, developing, "
           "manufacturing and delivering innovative human therapeutics.")
WHY = {   # each 10-K's Item 1 opening, its segment sentence, its reimbursement risk factor and its biosimilar sentence
    fy: [OPENING, "We operate in one business segment: human therapeutics.",
         {2017: "Our sales depend on coverage and reimbursement from third-party payers, and pricing and reimbursement pressures "
                "may affect our profitability.",
          2018: "Our sales depend on coverage and reimbursement from third-party payers, and pricing and reimbursement pressures "
                "may affect our profitability.",
          2019: "Our sales depend on coverage and reimbursement from third-party payers, and pricing and reimbursement pressures "
                "may affect our profitability.",
          2020: "Our sales depend on coverage and reimbursement from government and commercial third-party payers, and pricing "
                "and reimbursement pressures have affected, and are likely to continue to affect, our profitability."}[fy],
         "Certain of the existing patents on our principal products have expired, and we face new and increasing competition, "
         "including from biosimilars and generics."]
    for fy in (2017, 2018, 2019, 2020)}
DIV_10K = {   # the quarterly dividend each 10-K states as declared in December
    2017: (1.32, "Additionally, on December 12, 2017, the Board of Directors declared a quarterly cash dividend of $1.32 per share of "
                 "common stock, which will be paid on March 8, 2018, to all stockholders of record as of the close of business on "
                 "February 15, 2018."),
    2018: (1.45, "Additionally, on December 7, 2018, the Board of Directors declared a quarterly cash dividend of $1.45 per share of "
                 "common stock, which will be paid on March 8, 2019, to all stockholders of record as of the close of business on "
                 "February 15, 2019."),
    2019: (1.60, "Additionally, on December 11, 2019, the Board of Directors declared a quarterly cash dividend of $1.60 per share of "
                 "common stock, which will be paid on March 6, 2020, to all stockholders of record as of the close of business on "
                 "February 14, 2020."),
    2020: (1.76, "Additionally, on December 16, 2020, the Board of Directors declared a quarterly cash dividend of $1.76 per share of "
                 "common stock, which will be paid on March 8, 2021, to all stockholders of record as of the close of business on "
                 "February 15, 2021."),
}
# the theme words: the FY2017-FY2020 10-Ks name no e-commerce, streaming, climate change, greenhouse gases, electric vehicles,
# cryptocurrencies or blockchains, and no 10-K calls the business cyclical; the FY2019 and FY2020 10-Ks name cloud services once, in
# the information technology risk factor (Amgen's own systems), quoted (asserted below on each 10-K's full text)
THEME_RE = re.compile(r"cloud|e-commerce|ecommerce|streaming|climate|greenhouse|electric vehicle|crypto|blockchain|bitcoin|"
                      r"digital currenc|digital asset|cyclical", re.I)
CLOUD_Q = {
    2019: "To achieve our business objectives, we rely to a large extent upon sophisticated information technology systems, "
          "including cloud services and network-connected control systems, some of which are managed, hosted, provided or "
          "serviced by third parties.",
    2020: "To achieve our business objectives, we rely on sophisticated information technology systems, including software, "
          "mobile applications, cloud services and network-connected control systems, some of which are managed, hosted, "
          "provided or serviced by third parties.",
}
# the 2017 Tax Act charge: each 10-K's five-year summary footnote lists it against 2017
TAX17_Q = "In 2017, we recorded a net charge of $6.1 billion as a result of the 2017 Tax Act."
TAX17_M = 6100
VINTAGES = []
prev_v = BASE["history_vintages"][-1]
assert prev_v["fy_label"] == "FY16"
NOTE17 = None
for fy in (2017, 2018, 2019, 2020):
    sid = TENK[fy][1]
    p = P10K[fy]
    hdr, fv = five_year(p, fy)
    st = statement(p, fy)
    # the five-year summary and the statement agree on the years both report
    for j in range(3):
        assert (fv["eps"][j], fv["revenues"][j], fv["product"][j], fv["net_income"][j]) == \
            (st["eps"][j], st["revenues"][j], st["product"][j], st["net_income"][j]), (fy, j)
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
    # one-off tests (the AAPL FY2002 test and its mirror). The summary's footnote lists the 2017 Tax Act's $6.1 billion net charge
    # against 2017, larger than 2017's net income: a distorted year with no published figure excluding only it, excluded (as the
    # latest year, then a gap: the NKE FY2018 rule). Every other year: the statement of income's listed 'Other' operating expense line
    # (restructuring, legal, acquisition and impairment items) under half the year's net income, and no listed gain.
    quote(p, TAX17_Q)
    j17 = hdr.index(2017)
    assert TAX17_M > fv["net_income"][j17] > 0, (fy, "the 2017 Tax Act charge against 2017's net income")
    for j in range(3):
        if fy - j == 2017:
            continue
        assert st["net_income"][j] > 0 and 0 <= st["other"][j] < 0.5 * st["net_income"][j], (fy, hdr[j], st["other"][j])
    if NOTE17 is None:
        NOTE17 = (f"reported $2.69 a diluted share: the FY2017 10-K's five-year summary lists the 2017 Tax Act ('{TAX17_Q}'), more "
                  f"than the year's ${fv['net_income'][j17]:,.0f} million net income (the AAPL FY2002 test), and no figure excluding "
                  f"only it is published (the non-GAAP $12.58 also removes the amortization of acquired intangible assets, which "
                  f"recurs)")
    grp, us, intl, tot = product_table(p, fy)
    assert tot[0] == st["product"][0]
    cf = cashflow(p, fy)
    why = [f"'{quote(p, s)}' (FY{fy} 10-K)" for s in WHY[fy]]
    hits = sorted({m.group(0).lower() for m in THEME_RE.finditer(text(p))})
    if fy in CLOUD_Q:
        quote(p, CLOUD_Q[fy])
        assert hits == ["cloud"] and len(THEME_RE.findall(text(p))) == 1, (fy, hits)
    else:
        assert not hits, (fy, hits, "a theme word in the 10-K: read it first")
    div = DIV_10K[fy]
    quote(p, div[1])
    rep_text = f"repurchases of common stock ${-cf['repurchase']:,.0f}M in {fy}"
    assert all(pv > 0 for _, _, pv in grp), (fy, grp)
    groups = sorted(([n, round(v / 1000, 3), pct(v, pv)] for n, v, pv in grp), key=lambda g: -g[1])
    doc = f"FY{fy} 10-K"
    excl = {k: NOTE17 for k in eps if k == "2017"}
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values()}, key=lambda s: int(s[2:])),
        "company": "Amgen Inc.", "exchange": "Nasdaq", "fy_label": f"FY{fy % 100:02d}",
        "business_line": prev_v["business_line"],
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": eps, "eps_normalized": {k: x for k, x in eps.items() if k not in excl}, "eps_sources": eps_src,
        "eps_excluded": excl,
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
                    f"equipment ${-cf['capex']:,.0f}M",
        "cash_b": round((cf["cash"] + cf["mkt"]) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M and marketable securities ${cf['mkt']:,.0f}M at December 31",
        "dividend_annual": round(div[0] * 4, 2),
        "dividend_note": f"${div[0]:.2f} quarterly ('{div[1]}', FY{fy} 10-K)",
        "cash_return_text": f"dividend ${div[0]:.2f} a quarter; {rep_text} ({doc}, statement of stockholders' equity)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} product sales by product ({doc}, MD&A product sales table)",
        "why": "; ".join(why),
    }
    if not excl:
        v.pop("eps_excluded")
    if fy in CLOUD_Q:
        v["cloud_quote"] = CLOUD_Q[fy]
        v["cloud_doc"] = doc
    assert min(int(k) for k in eps) == fy - 9 and "eps_first_excluded" not in prev_v
    v["normalization"] = (
        "diluted EPS, GAAP, each year from the latest filing that reports it (the five-year summaries; the ten fiscal years to the "
        "latest one); the company's non-GAAP EPS excludes the amortization of acquired intangible assets, which recurs, besides "
        "acquisition, restructuring and other items and, for 2017, the 2017 Tax Act, so it is shown only (the NKE FY2007, PFE, BMY "
        "and LLY rule); FY2017 is excluded as distorted by the 2017 Tax Act charge, with no figure excluding only it (the AAPL "
        "FY2002 test); no other year in the history has listed one-off items larger than half its net income")
    VINTAGES.append(v)
    prev_v = v

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FX = re.compile(r"Excluding the impact of foreign exchange, total product sales (increased|decreased) (\d+) percent"
                r"|Excluding the impact of foreign exchange, total product sales were relatively unchanged")
REP = re.compile(r"(?:During the \w+ quarter(?: of \d{4})?, the Company repurchased [\d.]+ million shares of common stock at a total cost of "
                 r"\$[\d.,]+ (?:b|m)illion\.|The Company did not repurchase shares in the \w+ quarter)")
REV_RE = re.compile(r"[Tt]otal revenues in the range of \$(\d+\.\d) billion to \$(\d+\.\d) billion(, unchanged from previous "
                    r"guidance)?")
# the fiscal-year total revenue ranges, typed from the releases and asserted against each release's own sentence ($ billions)
REV = {"Q4 2017": (21.8, 22.8), "Q1 2018": (21.9, 22.8), "Q2 2018": (22.5, 23.2), "Q3 2018": (23.2, 23.5),
       "Q4 2018": (21.8, 22.9), "Q1 2019": (22.0, 22.9), "Q2 2019": (22.4, 22.9), "Q3 2019": (22.8, 23.0),
       "Q4 2019": (25.0, 25.6), "Q1 2020": (25.0, 25.6), "Q2 2020": (25.0, 25.6), "Q3 2020": (25.1, 25.5),
       "Q4 2020": (25.8, 26.6), "Q1 2021": (25.8, 26.6), "Q2 2021": (25.8, 26.6), "Q3 2021": (25.8, 26.2)}
DIV_REL = {   # the first filing that states each new quarterly rate as declared (the Q4 release, before its 10-K)
    "Q4 2017": (1.32, "The Company’s first quarter 2018 dividend of $1.32 per share declared on Dec. 12, 2017, will be paid on March 8, "
                      "2018, to all stockholders of record as of Feb. 15, 2018."),
    "Q4 2018": (1.45, "The Company's first quarter 2019 dividend of $1.45 per share declared on Dec. 7, 2018, will be paid on March 8, "
                      "2019, to all stockholders of record as of Feb. 15, 2019, representing a 10 percent increase from that paid in "
                      "each of the previous four quarters."),
    "Q4 2019": (1.60, "The Company's first quarter 2020 dividend of $1.60 per share declared on Dec. 11, 2019, will be paid on March 6, "
                      "2020, to all stockholders of record as of Feb. 14, 2020, representing a 10% increase from that paid in each of "
                      "the previous four quarters of 2019."),
}
# the Q4 2020 release's guidance list says 'Quarterly dividend increased to $1.76 per share.' without the declaration (date, record
# and payment); the $1.76 rate is first stated as declared by the FY2020 10-K (2021-02-09), so it rides on that vintage
DIV_WORDS = ("Q4 2020", "Quarterly dividend increased to $1.76 per share.")
# the Q3 2019 release's 2019 guidance leaves out the pending Otezla acquisition (closed 2019-11-21): a note on the guide
PENDING = ("Q3 2019", "2019 Guidance does not include the Otezla acquisition which is expected to close by the end of the fourth "
                      "quarter.")
ADJ_WHY = "it also removes the amortization of acquired intangible assets, which recurs"
STMT = {fy: statement(P10K[fy], fy) for fy in TENK}
PRINTS, GUIDES, DIVS = [], [], []
prior_q = {}   # (q, fy) -> print, the base's included
for p0 in BASE["prints"]:
    prior_q[(p0["q"], p0["fy"])] = p0
fy_raw = {2016: {"us": _v16[0], "intl": _v16[1]}}    # fiscal year -> the Q4 release's full-year U.S. and ROW product sales
RECON = re.compile(r"Diluted (EPS|earnings per share|\(loss\) earnings per share)( \([a-z]\))? \|")


def guide_rows(p, ls):
    """The EPS guidance reconciliation: the GAAP and non-GAAP diluted EPS guidance rows (the tax-rate table's rows, with '%',
    are left out)."""
    ge = [l for l in ls if re.match(r"GAAP diluted EPS guidance \|", l) and "%" not in l]
    ga = [l for l in ls if re.match(r"(“Adjusted”|Adjusted|Non-GAAP) diluted EPS guidance \|", l) and "%" not in l]
    assert len(ge) == 1 and len(ga) == 1, (p, ge, ga)
    quote(p, ge[0])
    quote(p, ga[0])
    gv, av = re.findall(r"\d+\.\d\d", ge[0]), re.findall(r"\d+\.\d\d", ga[0])
    assert len(gv) == len(av) == 2, (p, gv, av)
    return [float(x) for x in gv], [float(x) for x in av], "non-GAAP" if ga[0].startswith("Non-GAAP") else "adjusted"


for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed, when = dated(acc)
    t = norm(text(p))
    qn, fy = int(q[1]), int(q[-4:])
    ls = lines_of(p)
    # the statement of income: GAAP columns only (three months now, a year ago, then the year to date)
    i_st = next(j for j, l in enumerate(ls) if re.match(r"Consolidated Statements of Income - GAAP", l))
    i_ps, l_ps = first(p, "Product sales |", i_st)
    i_cos, l_cos = first(p, "Cost of sales", i_ps)
    ps, rv = nums(l_ps), nums(first(p, "Total revenues |", i_ps)[1])
    cos = nums(l_cos)
    i_pre, l_pre = first(p, "Income before income taxes |", i_ps)
    pre = nums(l_pre)
    i_ep, l_ep = first(p, "Diluted |", i_pre)
    eps = nums(l_ep)
    i_sh, l_sh = first(p, "Diluted |", i_ep + 1)
    sh = nums(l_sh)
    assert all(len(x) == (2 if qn == 1 else 4) for x in (ps, rv, cos, pre, eps, sh)), (q, ps, rv, cos, pre, eps, sh)
    # the GAAP to non-GAAP EPS computation: GAAP | non-GAAP | GAAP a year ago | non-GAAP a year ago (the quarter first, then the
    # year to date or the year)
    rc = [(j, l) for j, l in enumerate(ls) if j > i_sh and RECON.match(l)]
    assert len(rc) == (1 if qn == 1 else 2), (q, rc)
    adj = nums(quote(p, rc[0][1]))
    assert (adj[0], adj[2]) == (eps[0], eps[1]), (q, "the reconciliation's GAAP EPS equals the statement's")
    cur = dict(ps=ps[0], ps0=ps[1], rv=rv[0], rv0=rv[1], cos=cos[0], cos0=cos[1], pre=pre[0], pre0=pre[1], eps=eps[0],
               eps0=eps[1], adj=adj[1], adj0=adj[3], sh=sh[0])
    raw = {"rev_m": cur["rv"], "rev_prior_m": cur["rv0"], "ps_m": cur["ps"], "ps_prior_m": cur["ps0"], "cos_m": cur["cos"],
           "cos_prior_m": cur["cos0"], "pretax_m": cur["pre"], "pretax_prior_m": cur["pre0"], "diluted_shares_m": cur["sh"]}
    # the product sales table: this quarter by region and the year-ago total; the year-ago split is the year-ago release's own
    hdrs = [j for j, l in enumerate(ls) if re.search(r"\bUS \| ROW \| TOTAL", l)]
    assert len(hdrs) == (2 if qn == 4 else 1), (q, hdrs)
    i_hdr = hdrs[0]
    quote(p, ls[i_hdr])
    yago = prior_q[(qn, fy - 1)]
    i_tp = next(j for j in range(i_hdr, len(ls)) if ls[j].startswith("Total product sales |"))
    v = nums(quote(p, ls[i_tp]))
    us_m, it_m = v[0], v[1]
    assert abs(us_m + it_m - v[2]) < 1.5 and v[2] == cur["ps"] and v[3] == cur["ps0"], (q, v)
    assert yago["raw"]["ps_m"] == v[3], (q, "the year-ago total equals the year-ago release's own")
    us0, it0 = yago["raw"]["us_m"], yago["raw"]["intl_m"]
    geo_src = (f"this quarter from the release's 'US | ROW | TOTAL' table (ROW: the rest of the world), the year-ago quarter's "
               f"split from the {yago['quarter']} release ({yago['source']}), whose total product sales the table repeats")
    assert abs(us0 + it0 - cur["ps0"]) < 1.5, (q, "U.S. + international")
    raw.update(us_m=us_m, us_prior_m=us0, intl_m=it_m, intl_prior_m=it0)
    assert not FX.search(t), q                     # no release of the range states total growth excluding foreign exchange
    lc, lc_note = None, "the release states no total product sales growth excluding foreign exchange"
    gm, gm0 = (cur["ps"] - cur["cos"]) / cur["ps"] * 100, (cur["ps0"] - cur["cos0"]) / cur["ps0"] * 100
    tm, tm0 = cur["pre"] / cur["rv"] * 100, cur["pre0"] / cur["rv0"] * 100
    rep = REP.search(t)
    cash_ret = f"'{quote(p, rep.group(0))}'" if rep else "the release has no share repurchase sentence"
    assert when == "after", (q, filed)
    rt = f"8-K accepted {filed}, so it is public before the open of the next trading day {pub}"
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
          "eps_note": f"GAAP diluted EPS {usd(cur['eps'])} against {usd(cur['eps0'])}; the company's non-GAAP {usd(cur['adj'])} "
                      f"against {usd(cur['adj0'])} (shown only)"}
    # a year-ago column must equal the year-ago release's own
    notes = []
    assert (yago["raw"]["rev_m"], yago["raw"]["ps_m"], yago["raw"]["cos_m"]) == (cur["rv0"], cur["ps0"], cur["cos0"]), \
        (q, "year-ago revenues and cost of sales as first published")
    assert abs(yago["raw"]["pretax_m"] - cur["pre0"]) < 0.5 and abs(yago["eps_q"] - cur["eps0"]) < 0.001, (q, "year-ago restated")
    if cur["eps"] < 0:
        notes.append(f"the quarter is a GAAP loss ({usd(cur['eps'])} a share, '{quote(p, 'GAAP loss per share of $5.89 for the fourth quarter and GAAP earnings per share (EPS) of $2.69 for the full year include a $6.1 billion charge related to impacts of U.S. corporate tax reform.')}'); "
                     f"its pre-tax income ${cur['pre']:,.0f}M is before the tax charge, so the margins read as published")
    if notes:
        pr["note"] = "; ".join(notes)
    # ── the Q4 release's full year, until the 10-K ──
    if qn == 4:
        ftax = nums(first(p, "Provision for income taxes", i_pre)[1])
        fa = nums(quote(p, rc[1][1]))
        F = dict(ps=ps[2], ps0=ps[3], rv=rv[2], rv0=rv[3], cos=cos[2], pre=pre[2], tax=ftax[2], eps=eps[2], eps0=eps[3],
                 adj=fa[1], sh=sh[2])
        assert (fa[0], fa[2]) == (eps[2], eps[3]), q
        i_tp = next(j for j in range(hdrs[1], len(ls)) if ls[j].startswith("Total product sales |"))
        quote(p, ls[hdrs[1]])
        v = nums(quote(p, ls[i_tp]))
        assert v[2] == F["ps"] and v[3] == F["ps0"], (q, v)
        fus_m, fit_m = v[0], v[1]
        fus0, fit0 = fy_raw[fy - 1]["us"], fy_raw[fy - 1]["intl"]
        fy_raw[fy] = {"us": fus_m, "intl": fit_m}
        y = fy
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": F["eps"], "revenue_usd_b": round(F["rv"] / 1000, 3),
            "revenue_label": "total revenues", "diluted_shares_m": F["sh"],
            "normalization_note": f"FY{y % 100:02d} {usd(F['eps'])} GAAP diluted EPS from the {q} release (the company's non-GAAP "
                                  f"{usd(F['adj'])} also removes the recurring amortization of acquired intangible assets: shown "
                                  f"only)",
            "pretax_margin": round(F["pre"] / F["rv"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before income taxes ${F['pre']:,.0f}M / total revenues ${F['rv']:,.0f}M "
                                  f"({q} release)",
            "gross_margin": round((F["ps"] - F["cos"]) / F["ps"] * 100, 2), "sales_growth": pct(F["rv"], F["rv0"]),
            "us_pct": pct(fus_m, fus0), "intl_pct": pct(fit_m, fit0),
            "tax_rate": round(F["tax"] / F["pre"], 4),
            "tax_note": f"FY{y % 100:02d} provision ${F['tax']:,.0f}M / pre-tax ${F['pre']:,.0f}M"}
        if y == 2017:
            # FY2017: distorted by the Tax Act charge, which the release states and the 10-K lists ($6.1 billion against $1,979
            # million of net income): reported, but out of the EPS history from the print (the NKE FY2018 and LLY FY2017 encoding)
            s17 = quote(p, "GAAP loss per share of $5.89 for the fourth quarter and GAAP earnings per share (EPS) of $2.69 for the "
                           "full year include a $6.1 billion charge related to impacts of U.S. corporate tax reform.")
            ni = nums(first(p, "Net (loss) income |", i_pre)[1])
            assert ni[2] == 1979 and F["eps"] == 2.69
            pr["fy_actual"]["eps_normalized"] = None
            pr["fy_actual"]["excluded_note"] = (
                f"reported $2.69 a diluted share: '{s17}' The charge exceeds the year's ${ni[2]:,.0f} million net income (the AAPL "
                f"FY2002 test), and no figure excluding only it is published (the non-GAAP {usd(F['adj'])} also removes the "
                f"amortization of acquired intangible assets, which recurs)")
            pr["fy_actual"]["normalization_note"] = ("FY17 is excluded from the EPS history (a year distorted by the $6.1 billion "
                                                      "charge related to impacts of U.S. corporate tax reform; Q4 2017 release)")
        # the prior year as this release prints it, against the latest 10-K public before it (no restatement in the range)
        last_v = [v for v in BASE["history_vintages"] + VINTAGES if v["published"] < pub][-1]
        assert abs(last_v["eps_gaap"][str(y - 1)] - F["eps0"]) < 0.001, (q, "prior-year EPS restated")
        assert abs(last_v["revenue_usd_b"][str(y - 1)] - round(F["rv0"] / 1000, 3)) < 1e-9, (q, "prior-year revenue restated")
        # the 10-K that follows must report the same year
        if y in STMT:
            st = STMT[y]
            assert (st["revenues"][0], st["pretax"][0], st["shares"][0], st["eps"][0], st["product"][0], st["cos"][0]) == \
                (F["rv"], F["pre"], F["sh"], F["eps"], F["ps"], F["cos"]), (y, "Q4 release vs 10-K")
    prior_q[(qn, fy)] = pr
    PRINTS.append(pr)
    # ── the guide in this release (the fiscal-year GAAP and non-GAAP EPS ranges, the total revenue range) ──
    gv, av, adj_label = guide_rows(p, ls)
    gfy = fy + (1 if qn == 4 else 0)
    quote(p, re.search(rf"EPS Guidance for the Year Ending December 31, {gfy}", t).group(0))
    i_g = next(j for j, l in enumerate(ls) if l.strip() == f"{gfy} Guidance")
    quote(p, ls[i_g])
    m = REV_RE.search(norm(" ".join(ls[i_g:i_g + 4])))
    rq = quote(p, m.group(0))
    lo, hi = float(m.group(1)), float(m.group(2))
    assert (lo, hi) == REV[q], (q, lo, hi)
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release", "eps_guide": gv, "eps_adj": av,
         "eps_adj_label": adj_label, "adj_why": ADJ_WHY, "rev_guide_usd_b": [lo, hi], "rev_label": "total revenue",
         "rev_quote": rq}
    if q == PENDING[0]:
        g["note"] = (f"the {q} release's 2019 guidance leaves out the pending Otezla acquisition ('{quote(p, PENDING[1])}'), as "
                     f"published")
    GUIDES.append(g)
    if q == DIV_WORDS[0]:
        quote(p, DIV_WORDS[1])
    if q in DIV_REL:
        rate, s = DIV_REL[q]
        quote(p, s)
        DIVS.append({"published": pub, "source": sid, "quarterly": rate,
                     "note": f"${rate:.2f} quarterly ('{s}', {q} release)"})
    # the Otezla closing 8-K of 2019-11-21 (before the open) updates the 2019 guide, published after the Q3 2019 print
    if q == "Q3 2019":
        po = P8K_OTZ
        lo_ = lines_of(po)
        ogv, oav, olab = guide_rows(po, lo_)
        quote(po, "EPS Guidance for the Year Ending December 31, 2019")
        os_ = quote(po, "With the closing of the Otezla acquisition, the Company is updating its overall 2019 guidance.")
        om = REV_RE.search(norm(text(po)))
        orq = quote(po, om.group(0))
        assert (float(om.group(1)), float(om.group(2))) == (23.1, 23.3) and (ogv, oav) == ([12.50, 12.75], [14.50, 14.70])
        opub, ofiled, owhen = dated(OTZ_ACC)
        assert owhen == "before" and opub == "2019-11-21"
        GUIDES.append({"fy": 2019, "published": opub, "source": OTZ_SID, "doc": "8-K of 2019-11-21", "eps_guide": ogv,
                       "eps_adj": oav, "eps_adj_label": olab, "adj_why": ADJ_WHY,
                       "rev_guide_usd_b": [float(om.group(1)), float(om.group(2))], "rev_label": "total revenue",
                       "rev_quote": orq,
                       "note": (f"the 8-K of 2019-11-21 (accepted {ofiled}) closing the Otezla acquisition: '{os_}' (Otezla in the "
                                f"guide from the closing, as published)")})

# each print's and guide's supports line
for pr in PRINTS:
    r = pr["raw"]
    s = SOURCES[pr["source"]]
    s["supports"] = (
        f"{pr['quarter']}: statement of income (total revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M, product "
        f"sales ${r['ps_m']:,.0f}M, cost of sales ${r['cos_m']:,.0f}M, income before income taxes ${r['pretax_m']:,.0f}M, GAAP "
        f"diluted EPS {usd(pr['eps_q'])}), product sales by U.S. and rest of world" +
        (f", the full year {pr['fy']} (EPS ${pr['fy_actual']['eps_normalized']:.2f})"
         if pr.get("fy_actual") and pr["fy_actual"]["eps_normalized"] is not None else
         (f", the full year {pr['fy']} (EPS $2.69, excluded as distorted)" if pr.get("fy_actual") else "")))
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] = (s["supports"] + "; " if s["supports"] else "") + (
        f"FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, {g['eps_adj_label']} EPS "
        f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, total revenue ${g['rev_guide_usd_b'][0]:.1f}-"
        f"{g['rev_guide_usd_b'][1]:.1f}B")
for d in DIVS:
    SOURCES[d["source"]]["supports"] += f"; the quarterly dividend ${d['quarterly']:.2f}"
for fy, (acc, sid) in TENK.items():
    SOURCES[sid]["supports"] += f"; the quarterly dividend ${DIV_10K[fy][0]:.2f} declared in December {fy}"

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2018_2021"] = (
    "2018-2021 appended by retro/generators/amgn/gen_amgn_1821.py from the filings accepted 2018-01-01 to 2021-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-01); every earlier fact unchanged (asserted). "
    "Vintages: the FY2017-FY2020 10-Ks (the 10-K/A of 2020-02-13 only adds the auditor's conformed signature: no vintage), each "
    "year from the latest filing that reports it, the ten fiscal years to the latest one; no restatement of any EPS, revenue or "
    "share figure; FY2017 excluded as distorted by the 2017 Tax Act charge ($6.1 billion against $1,979 million of net income). "
    "Prints: the Q4 2017 to Q3 2021 releases, every one after the close; the year-ago regional split is the year-ago release's own. "
    "Guides: each release's GAAP EPS range (the reconciliation table; the non-GAAP range shown only) and total revenue range in "
    "dollars, and the 8-K of 2019-11-21 closing the Otezla acquisition. Dividends: the first filing that states each quarterly rate "
    "as declared (the Q4 2017, Q4 2018 and Q4 2019 releases; $1.76 from the FY2020 10-K).")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += sorted(GUIDES, key=lambda g: g["published"])
F["dividends"] += DIVS
for k in ("rule_t", "events", "company_names", "splits", "distributions", "price_basis", "ticker", "_doc_2008_2009",
          "_doc_2010_2013", "_doc_2014_2017"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2018-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert sorted(SOURCES) == [f"AM{i}" for i in range(77, 98)], sorted(SOURCES)
# the key order of the base sheet, the 2018-2021 note after the 2014-2017 one
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amgn_1821.json"), "w", encoding="utf-8") as fh:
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
      f"{os.path.join(D, 'checklist_amgn_1821.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ps_pct"], pr["us_pct"], pr["intl_pct"],
          pr["gross_margin_bp"], pr["pretax_margin_bp"], pr["eps_q"], pr.get("fy_actual", {}).get("eps_normalized"),
          pr["cash_return_text"][:60])
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["dividend_annual"], v["groups"])
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g.get("eps_guide"), g.get("rev_guide_usd_b"))
