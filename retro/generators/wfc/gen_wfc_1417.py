#!/usr/bin/env python3
"""Extend retro/facts/WFC.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wfc.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2017-12-31 are read.
Run (the downloads, CIK 72971):

    edgar.py index 72971 <dir>
    edgar.py fetch 72971 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q
    edgar.py fetch 72971 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K --acc <every 8-K with an item besides 9.01>

    python3 -I retro/generators/wfc/gen_wfc_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/WFC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wfc_1417.json

--facts-in is the 2008-2013 sheet gen_wfc_1013.py writes (default: retro/facts/WFC.json, which must then hold 2008-2013 only).
A year no 2014-2017 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest
filing that reports it, as gen_wfc.py does with the earlier filings).
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/WFC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/WFC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_wfc_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 72971
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WFC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "WFC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2013 only"
f = copy.deepcopy(old)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc_like(acc, prefix, suffix=".rows.txt"):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()%"))
    return -v if neg else v


def cells(r):
    out = []
    for t in r.split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


def rrow(path, label, start=0, stop=None, k=None, ncells=None, regex=False, allow_none=False, pick=None):
    """The unique rows-format line in [start, stop) that starts with `label` (a regex if `regex`), with exactly `ncells` cells if
    given (and, with `pick`, the one whose cells satisfy it); returns (row, the first k values)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    m = (lambda x: re.match(label, x, re.I)) if regex else (lambda x: x.startswith(label))
    idx = [i for i in range(start, stop) if m(L[i]) and (ncells is None or len(L[i].split("|")) - 1 == ncells)
           and (pick is None or pick(cells(L[i])))]
    assert len(idx) == 1, (path, label, len(idx), [L[i][:120] for i in idx[:3]])
    r = L[idx[0]]
    v = cells(r)
    v = v[:k] if k else v
    assert allow_none or None not in v, (path, label, r)
    CHECK.setdefault(path, []).append(r)
    return r, v


def first(path, pattern, start=0, last=False):
    rx = re.compile(pattern, re.I)
    hits = [i for i, x in enumerate(lines(path)) if i >= start and rx.search(x)]
    assert hits, (path, pattern)
    return hits[-1] if last else hits[0]


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert START <= d <= CUT, acc
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}"
HTM = lambda path: os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100

# ── filings ─────────────────────────────────────────────────────────────────────────────────────────────
K = {"K13": "0000072971-14-000337", "K14": "0000072971-15-000449", "K15": "0000072971-16-001045", "K16": "0000072971-17-000278"}
FY = {"K13": 2013, "K14": 2014, "K15": 2015, "K16": 2016}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}                 # the annual reports (exhibit 13)
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}               # the 10-K documents (Items 1, 1A, 5)
REL = {"Q4 2013": "0001193125-14-010169", "Q1 2014": "0001193125-14-139539", "Q2 2014": "0001193125-14-265949",
       "Q3 2014": "0001193125-14-370303", "Q4 2014": "0000072971-15-000024", "Q1 2015": "0000072971-15-000488",
       "Q2 2015": "0000072971-15-000596", "Q3 2015": "0000072971-15-000648", "Q4 2015": "0000072971-16-000779",
       "Q1 2016": "0000072971-16-001077", "Q2 2016": "0000072971-16-001196", "Q3 2016": "0000072971-16-001300",
       "Q4 2016": "0000072971-17-000066", "Q1 2017": "0000072971-17-000308", "Q2 2017": "0000072971-17-000377",
       "Q3 2017": "0000072971-17-000443"}
TENQ = {"Q1 2014": "0000072971-14-000424", "Q2 2014": "0000072971-14-000518", "Q3 2014": "0000072971-14-000597",
        "Q1 2015": "0000072971-15-000497", "Q2 2015": "0000072971-15-000607", "Q3 2015": "0000072971-15-000674",
        "Q1 2016": "0000072971-16-001085", "Q2 2016": "0000072971-16-001218", "Q3 2016": "0000072971-16-001340",
        "Q1 2017": "0000072971-17-000339", "Q2 2017": "0000072971-17-000397", "Q3 2017": "0000072971-17-000466"}
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}           # the quarterly supplements (searched, not read by row)
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FHA = "0000072971-16-000967"                                          # the 8-K of 2016-02-03 (Item 2.02) revising FY2015
FFHA = doc_like(FHA, "8-K__")

# ── sources, numbered in publication order from WFC30 ─────────────────────────────────────────────────────────
SRC = {}
S = {}
items = []
for q, a in REL.items():
    items.append((q, a, f"Wells Fargo {q} earnings release (8-K exhibit 99.1)", HTM(FREL[q]),
                  f"{q} five-quarter statement of income, period-end loans, nonperforming assets, a capital ratio and diluted EPS"
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Wells Fargo & Company FY{y} 10-K (annual report, exhibit 13, and Items 1, 1A and 5)", HTM(F[k]),
                  f"the six-year summary ({y - 5}-{y}), the {y - 2}-{y} consolidated statement of income and the quarterly financial "
                  f"data: the FY{y % 100:02d} history vintage; Items 1, 1A and 5 and the annual report's risk factors"))
items.append(("FHA", FHA, "Wells Fargo & Company 8-K (Item 2.02) of 2016-02-03: FY2015 net income revised for an additional legal accrual",
              HTM(FFHA), "FY2015 diluted EPS revised to $4.12 from $4.15 (an additional $200 million legal accrual in fourth quarter "
              "2015 noninterest expense)"))
for q in ("Q1 2014", "Q1 2015", "Q2 2017"):
    items.append((q + "Q", TENQ[q], f"Wells Fargo & Company {q} 10-Q", HTM(FTENQ[q]),
                  {"Q1 2014": "the second quarter 2014 common stock dividend rate of $0.35 a share, approved by the Board on April 29, 2014",
                   "Q1 2015": "the second quarter 2015 common stock dividend rate of $0.375 a share, approved by the Board on April 28, 2015",
                   "Q2 2017": "the quarterly common stock dividend increased to $0.39 a share on July 25, 2017, as approved by the Board"}[q]))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[3:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"WFC{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]

# ── the annual reports: the six-year summary and the consolidated statement of income ──────────────────────────────
def summary(k):
    """A 10-K's six-year summary of selected financial data: measure -> (row, {year: value})."""
    fp, y = F[k], FY[k]
    ys = list(range(y, y - 6, -1))
    i0 = first(fp, r"^Table 1: Six-Year Summary of Selected Financial Data")
    spec = {"nii": "Net interest income |", "nonint": "Noninterest income |", "provision": "Provision for credit losses |",
            "expense": "Noninterest expense |", "eps": "Diluted earnings per common share |", "loans": "Loans |"}
    out = {}
    for m, lab in spec.items():
        r, v = rrow(fp, lab, i0, i0 + 40, 6)
        out[m] = (r, dict(zip(ys, v)))
    return out


def statement(k):
    """A 10-K's consolidated statement of income (three years): measure -> (row, {year: value})."""
    fp, y = F[k], FY[k]
    ys = [y, y - 1, y - 2]
    i = first(fp, r"^Consolidated Statement of Income$", last=True)
    spec = {"nii": "Net interest income |", "nonint": "Total noninterest income |", "provision": "Provision for credit losses |",
            "expense": "Total noninterest expense |", "pretax": "Income before income tax expense |", "tax": "Income tax expense |",
            "eps": "Diluted earnings per common share |", "shares": "Diluted average common shares outstanding |"}
    out = {}
    for m, lab in spec.items():
        r, v = rrow(fp, lab, i, i + 60, 3, ncells=3)
        out[m] = (r, dict(zip(ys, v)))
    return out


ANN = {k: dict(summary=summary(k), statement=statement(k)) for k in K}
for k in K:     # the statement and the summary agree on the years both print (checked)
    sm, st = ANN[k]["summary"], ANN[k]["statement"]
    for z in st["nii"][1]:
        for m in ("nii", "nonint", "provision", "expense", "eps"):
            assert sm[m][1][z] == st[m][1][z], (k, m, z)

# ── the risk words and the durability reading, each 10-K's own ───────────────────────────────────────────────────
DIVERS = "We are a diversified financial services company."
COMP = "The financial services industry is highly competitive."
ECON = {k: "our financial results have been, and will continue to be, materially affected by general economic conditions" for k in K}
LIST = {k: "As a company with securities listed on the New York Stock Exchange (NYSE), the Parent is subject to the rules of the NYSE "
           "for listed companies" for k in K}
SEGS = {"K13": "Community Banking; Wholesale Banking; and Wealth, Brokerage and Retirement",
        "K14": "Community Banking; Wholesale Banking; and Wealth, Brokerage and Retirement",
        "K15": "Community Banking; Wholesale Banking; and Wealth and Investment Management",
        "K16": "Community Banking; Wholesale Banking; and Wealth and Investment Management"}
SEG = {k: f"We have three operating segments for management reporting purposes: {v}." for k, v in SEGS.items()}
# each 10-K's own uses of 'cyclical' (and 'cyclically', 'cyclicality', 'countercyclical'): none calls the business cyclical (asserted)
CYC_ALLOWED = {k: ("business and economic cyclicality", "countercyclical buffer", "Cyclical retailers") for k in K}
CYC_USE = {k: "the words are used in the forward-looking factors ('business and economic cyclicality'), of a capital rule "
              "('countercyclical buffer') and of a loan category ('Cyclical retailers')" for k in K}
for k in K:
    quote(F10K[k], DIVERS)
    quote(F10K[k], COMP)
    quote(F[k], ECON[k])
    quote(F10K[k], LIST[k])
    quote(F10K[k] if norm(SEG[k]) in norm(" ".join(lines(F10K[k]))) else F[k], SEG[k])
    txt = norm(" ".join(lines(F10K[k]) + lines(F[k])))
    uses = [txt[max(0, m.start() - 70):m.end() + 50] for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    assert uses and all(any(a.lower() in u.lower() for a in CYC_ALLOWED[k]) for u in uses), (k, [u for u in uses if not any(
        a.lower() in u.lower() for a in CYC_ALLOWED[k])])
    for a in CYC_ALLOWED[k]:
        assert a.lower() in txt.lower(), (k, a)
    # no 10-K of the period names cloud computing, streaming or online video (asserted)
    assert not re.search(r"\bcloud|streaming|online video", txt, re.I), k
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and names competition, a cycle and a competitive field, and does not call "
       "its own business cyclical: {cyc} (the JPM, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
# the live themes read on each 10-K's own words (text only; each sentence asserted in its own 10-K): e-commerce as a competitor's
# channel, oil and gas as a loan portfolio (a lender, no reserves or refining of its own), no streaming or online video words
ECOM = {k: "Continued technological advances and the growth of e-commerce have made it possible for non-depository institutions to "
           "offer products and services that traditionally were banking products" for k in K}
OILG = {"K13": None,
        "K14": "Slightly more than half of our oil and gas loans were to businesses in the exploration and production (E&P) sector. "
               "Nearly all of these E&P loans are secured by oil and/or gas reserves",
        "K15": "Slightly more than half of our oil and gas loans were to businesses in the exploration and production (E&P) sector. "
               "Most of these E&P loans are secured by oil and/or gas reserves",
        "K16": "Almost half of our oil and gas loans were to businesses in the exploration and production (E&P) sector. Most of these "
               "E&P loans are secured by oil and/or gas reserves"}
THEME_TEXT = {}
for k in K:
    quote(F[k] if norm(ECOM[k]) in norm(" ".join(lines(F[k]))) else F10K[k], ECOM[k])
    if OILG[k]:
        quote(F[k], OILG[k])
    THEME_TEXT[k] = dict(
        ECOMMERCE=f"its words on e-commerce are of competition for banking products ('{ECOM[k]}', FY{FY[k]} 10-K), not of physical "
                  "retail, so it is out of scope",
        STREAMING=f"no FY{FY[k]} 10-K words name streaming or online video, so it is out of scope",
        ENERGY_TRANSITION=(f"Wells Fargo lends to oil and gas companies, its E&P loans secured by reserves ('{OILG[k]}', FY{FY[k]} "
                           "annual report), and holds no reserves or refining of its own: a lender's exposure, which reaches the "
                           "provision and nonaccrual signals as credit costs, so it is out of scope (the TRGP and OKE reading)")
        if OILG[k] else None)
TARP = None


def vintage(k, prev):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no 2014-2017
    10-K reports keeps the previous vintage's figure, source and date)."""
    y, by = FY[k], PUB(k)
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, st = ANN[k]["summary"], ANN[k]["statement"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub = {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z] = round((sm["nii"][1][int(z)] + sm["nonint"][1][int(z)]) / 1000, 3)
        else:
            eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            rev[z] = prev["revenue_usd_b"][z]
            assert prev["revenue_sources"][z] == prev["eps_sources"][z]
        if int(z) in st["shares"][1]:
            sh[z], sh_src[z], sh_pub[z] = st["shares"][1][int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[3:]))
    rows = [sm[m][0] for m in ("nii", "nonint", "provision", "expense", "eps", "loans")] + \
           [st[m][0] for m in ("nii", "nonint", "pretax", "tax", "shares")]
    revy = st["nii"][1][y] + st["nonint"][1][y]
    assert abs(revy / 1000 - rev[str(y)]) < 0.0006
    pre, tax, prov = st["pretax"][1][y], st["tax"][1][y], st["provision"][1][y]
    margin = r2(pre / revy * 100)
    nii, nonint = sm["nii"][1], sm["nonint"][1]
    groups = [["Net interest income", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Noninterest income", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    lab = f"FY{y % 100:02d}"
    why = (f"'{DIVERS}' '{COMP}' (FY{y} 10-K, Item 1) '{ECON[k]}' (FY{y} annual report, risk factors); "
           f"{DUR.format(cyc=CYC_USE[k])}")
    normalization = ("diluted EPS, each year from the latest filing that reports it, GAAP: no filing publishes a figure excluding "
                     "one-offs, and no year meets the AAPL FY2002 test (FY2009's $0.76 a share of TARP preferred dividends, the deemed "
                     "dividend on redemption included, is a per-share effect against $1.75); the provision for credit losses, reserve "
                     "builds and releases included, is a bank's recurring credit cost, not a one-off item")
    return dict(
        published=by, sources=[S[k]] + used, fy_label=lab, kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded={}, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=dict(eps_src), diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=f"{lab} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_credit_cost=r2(prov / revy * 100), prev_fy_sales_growth=r1(pct(nii[y - 1] + nonint[y - 1], revy)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} income tax expense ${tax:,.0f}M on pre-tax ${pre:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line=f"bank holding company: {SEGS[k]}", theme_text={t: x for t, x in THEME_TEXT[k].items() if x},
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company="Wells Fargo & Company", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=normalization)


newV = []
prev = old["history_vintages"][-1]
for k in K:
    v = vintage(k, prev)
    newV.append(v)
    prev = v
f["history_vintages"] = old["history_vintages"] + newV
# every year a later 10-K republishes must equal the earlier vintage's (EPS, revenue, diluted shares): no restatement in the period
for v0, v1 in zip([old["history_vintages"][-1]] + newV, newV):
    for fld in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        d_ = {z: (v0[fld][z], v1[fld][z]) for z in v1[fld] if z in v0[fld] and abs(v0[fld][z] - v1[fld][z]) > 1e-9}
        assert not d_, (v1["fy_label"], fld, d_)

# ── prints: each release's five-quarter tables ──────────────────────────────────────────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"NET INTEREST INCOME \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense \|", "pretax": r"INCOME (\(LOSS\) )?BEFORE INCOME TAX EXPENSE( \(BENEFIT\))? \|",
        "tax": r"Income tax expense( \(benefit\))? \|",
        "eps": r"DILUTED EARNINGS (\(LOSS\) )?PER COMMON SHARE \|", "shares": r"Diluted average common shares outstanding \|"}


def five_q(fp):
    """The release's five-quarter statement of income: measure -> (row, five values, latest first)."""
    L = lines(fp)
    i = [j for j, x in enumerate(L) if x.upper().startswith("NET INTEREST INCOME |") and len(x.split("|")) == 6][0]
    return {m: rrow(fp, lab, i - 2, i + 45, None, ncells=5, regex=True) for m, lab in STMT.items()}


def year_stmt(fp, nii_q):
    """The Q4 release's statement of income for the quarter and the year (4 cells: quarter, year-ago quarter, year, prior year;
    or 6 cells with the % changes): measure -> (row, the year, the prior year)."""
    L = lines(fp)
    i = [j for j, x in enumerate(L) if x.upper().startswith("NET INTEREST INCOME |") and len(x.split("|")) in (5, 7)
         and cells(x)[0] == nii_q][0]
    nc = len(L[i].split("|")) - 1
    out = {}
    for m, lab in STMT.items():
        r, v = rrow(fp, lab, i - 2, i + 45, None, ncells=nc, regex=True)
        out[m] = (r, v[2], v[3]) if nc == 4 else (r, v[3], v[4])
    return out


def balance(fp):
    """Period-end loans (the five-quarter balance sheet's total, the row just above the five-quarter nonperforming-assets table) and
    the nonperforming-assets total of that table."""
    L = lines(fp)
    h = first(fp, r"^FIVE QUARTER (NONACCRUAL LOANS AND OTHER )?NONPERFORMING ASSETS")
    il = [j for j in range(h - 20, h) if re.match(r"Total loans( \(net of unearned income\))?( ?\(\d\))* \|", L[j]) and len(L[j].split("|")) == 6]
    assert len(il) == 1, (fp, [L[j] for j in il])
    rl, vl = rrow(fp, L[il[0]].split("|")[0], il[0], il[0] + 1, ncells=5)
    rn, vn = rrow(fp, r"Total (nonaccrual loans and other nonperforming|nonperforming) assets \|", h, h + 40, ncells=5, regex=True)
    return (rl, vl), (rn, vn)


def tenq_check(fq, v, vl, vn):
    """Every signal row of the 10-Q (the quarter and the year-ago quarter) and its period-end loans and nonperforming assets must
    match the release; returns the differences (none: checked)."""
    L = lines(fq)
    h = first(fq, r"^Consolidated Statement of Income \(Unaudited\)")
    i = [j for j, x in enumerate(L) if j > h and x.upper().startswith("NET INTEREST INCOME |") and len(x.split("|")) in (3, 5)][0]
    diffs = {}
    for m in ("nii", "provision", "nonint", "expense", "pretax", "eps"):
        lab = STMT[m]
        rows_ = [x for x in L[i - 2:i + 50] if re.match(lab, x, re.I)]
        assert rows_, (fq, m)
        c = cells(rows_[0])[:2]
        if c != [v[m][0], v[m][4]]:
            diffs[m] = (c, [v[m][0], v[m][4]])
    npa = [c for x in L if re.match(r"Total (nonaccrual loans and other nonperforming|nonperforming) assets \|", x, re.I) for c in cells(x)]
    loans = [c for x in L if re.match(r"Total loans( ?\(\d\))* \|", x) for c in cells(x)]
    if vn[0] not in npa:
        diffs["npa"] = vn[0]
    if vl[0] not in loans:
        diffs["loans"] = vl[0]
    return diffs


def k_quarter(k):
    """The 10-K's quarterly financial data (eight quarters, latest first): measure -> (row, values)."""
    fp = F[k]
    iq = first(fp, r"^Condensed Consolidated Statement of Income — Quarterly|^Quarterly Financial Data$", last=True)
    out = {}
    for m, lab in STMT.items():
        if m == "tax":
            continue
        out[m] = rrow(fp, lab, iq, iq + 50, None, ncells=8, regex=True)
    return out


KQ = {k: k_quarter(k) for k in K}
NOTES = {
    "Q1 2014": ("the release revises prior periods' loans for factoring arrangements that did not qualify as loans; the year-ago column "
                "is the release's own, as published",
                ["Prior period financial information has been revised to reflect our determination that certain factoring arrangements "
                 "did not qualify as loans."]),
    "Q2 2015": ("the GE Capital loan purchase and financing transaction reaches loans as published",
                ["Included $11.5 billion from GE Capital loan purchase and financing transaction"]),
    "Q1 2016": ("the GE Capital acquisitions reach loans, revenue and expenses as published (nothing pro forma)",
                ["Added $30.8 billion of loans and leases from GE Capital acquisitions"]),
    "Q3 2016": ("the sales practices settlements of September 8, 2016 reach noninterest expense as published", []),
    "Q4 2016": ("the release gives the hedge ineffectiveness accounting impact per share, never an EPS without it, so EPS stays GAAP",
                ["Diluted EPS of $0.96 included net hedge ineffectiveness accounting impact of $(0.07)"]),
    "Q3 2017": ("the release gives the litigation accrual's per-share effect, never an EPS without it, so EPS stays GAAP; it is in "
                "noninterest expense as published",
                ["Diluted EPS of $0.84 included the impact of a discrete litigation accrual of $(0.20) per share for previously "
                 "disclosed mortgage-related regulatory investigations"]),
}
prints = []
prev_by_q = {}
for q, fp in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = five_q(fp)
    (rl, vl), (rn, vn) = balance(fp)
    v = {m: st[m][1] for m in st}
    L = lines(fp)
    i5 = [j for j, x in enumerate(L) if re.match(r"Diluted earnings( \(loss\))? per common share \|", x, re.I) and len(x.split("|")) == 6
          and cells(x) == v["eps"]][0]
    i6 = [j for j, x in enumerate(L) if j > i5 and x.startswith("Tier 1 capital |") and len(x.split("|")) == 6]
    if i6:      # the Tier 1 capital ratio (Basel I, then Basel III transition) while the summary prints it, to Q1 2015
        rt, vt = rrow(fp, "Tier 1 capital |", i6[0], i6[0] + 1, ncells=5)
        cap_label = "Tier 1 capital ratio"
    else:       # then the release's Common Equity Tier 1 (fully phased-in) ratio, a preliminary estimate (display only)
        rt, vt = rrow(fp, r"Common Equity Tier 1 to total RWAs anticipated under Basel III \(Fully Phased-In\)( \(\d\))? \|", i5,
                      regex=True, allow_none=True)
        vt = vt[1:]
        cap_label = "Common Equity Tier 1 ratio (fully phased-in, estimated)"
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][4], expense_m=v["expense"][0], expense_prior_m=v["expense"][4],
               pretax_m=v["pretax"][0], pretax_prior_m=v["pretax"][4], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0],
               loans_prior_m=vl[4])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(rev[4], rev[0])), seq_pct=r1(pct(rev[1], rev[0])), credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100),
             pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100), expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(rev[4], rev[0])),
             npa_pct=r1(pct(vn[4], vn[0])), loans_pct=r1(pct(vl[4], vl[0])), npa_gap_pp=r1(pct(vn[4], vn[0]) - pct(vl[4], vl[0])))
    if q in FTENQ:
        diffs = tenq_check(FTENQ[q], v, vl, vn)
        assert not diffs, (q, diffs)           # every signal row of every 10-Q matches its release (checked)
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    e = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][0], eps_q_prior=v["eps"][4],
             diluted_shares_m=v["shares"][0], tier1=vt[0], capital_label=cap_label, npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict(nii=st["nii"][0], nonint=st["nonint"][0], provision=st["provision"][0], expense=st["expense"][0],
                       pretax=st["pretax"][0], eps=st["eps"][0], shares=st["shares"][0], loans=rl, npa=rn, tier1=rt),
             release=rel, release_time=f"before the open on {rel}: 8-K {filed}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in filed, (q, filed)
    p["sales_note"] = (f"revenue (net interest income plus noninterest income) ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M "
                       f"a year earlier, ${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provision for credit losses ${raw['provision_m']:,.0f}M vs ${raw['provision_prior_m']:,.0f}M; nonaccrual loans "
                        f"and other assets ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M a year earlier; loans "
                        f"${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    p["eps_note"] = f"diluted EPS {e(p['eps_q'])} vs {e(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; {cap_label} {p['tier1']:.2f}%; noninterest expense "
                        f"${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(fp, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        a = year_stmt(fp, v["nii"][0])
        revy, revy0 = a["nii"][1] + a["nonint"][1], a["nii"][2] + a["nonint"][2]
        lab = f"FY{fy % 100:02d}"
        m_ = r2(a["pretax"][1] / revy * 100)
        fa = dict(fy=fy, fy_label=lab, eps_normalized=a["eps"][1], revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=a["shares"][1],
                  normalization_note=f"{lab} ${a['eps'][1]:.2f}, diluted EPS, GAAP ({q} release)",
                  op_margin=m_, op_margin_note=f"{lab} income before income tax expense ${a['pretax'][1]:,.0f}M / revenue ${revy:,.0f}M ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab} income before income tax expense ${a['pretax'][1]:,.0f}M / revenue ${revy:,.0f}M ({q} release)",
                  credit_cost=r2(a["provision"][1] / revy * 100), sales_growth=r1(pct(revy0, revy)),
                  tax_rate=round(a["tax"][1] / a["pretax"][1], 4),
                  tax_note=f"{lab} income tax expense ${a['tax'][1]:,.0f}M on pre-tax ${a['pretax'][1]:,.0f}M",
                  rows=[a[m][0] for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares")])
        # the year before as this release prints it must equal the vintage in force (no Q4 release of the period restates it: checked)
        vin = [x for x in f["history_vintages"] if x["published"] <= pub][-1]
        assert vin["eps_normalized"][str(fy - 1)] == a["eps"][2], (q, vin["eps_normalized"][str(fy - 1)], a["eps"][2])
        assert abs(vin["revenue_usd_b"][str(fy - 1)] - revy0 / 1000) < 0.0006, (q, vin["revenue_usd_b"][str(fy - 1)], revy0)
        # the year as the next 10-K prints it must equal the release (checked: no 10-K restates a Q4 release's year)
        kk = f"K{fy % 100:02d}"
        if kk in K:
            stK = ANN[kk]["statement"]
            dif = {m: (stK[m][1][fy], a[m][1]) for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares")
                   if stK[m][1][fy] != a[m][1]}
            # the year as the next 10-K prints it equals the release, but FY2015 (the 8-K of 2016-02-03: pre-tax income $200M
            # lower, income tax $66M lower, EPS $4.12; encoded below as the print's restatement)
            assert dif == ({} if q != "Q4 2015" else {"pretax": (33641.0, 33841.0), "tax": (10365.0, 10431.0), "eps": (4.12, 4.15)}), (q, dif)
            # and the 10-K's quarterly table prints the fourth quarter as released (checked)
            kq = KQ[kk]
            dq = {m: (kq[m][1][:5], v[m]) for m in ("nii", "provision", "nonint", "expense", "pretax", "eps", "shares")
                  if not (kq[m][1][0] == v[m][0] and kq[m][1][4] == v[m][4])}
            # and the 10-K's quarterly table prints the fourth quarter as released, but Q4 2015 (the same $200M accrual; checked)
            assert set(dq) == (set() if q != "Q4 2015" else {"expense", "pretax", "eps"}), (q, dq)
        p["fy_actual"] = fa
    prints.append(p)

# ── Q4 2015 restated: the 8-K of 2016-02-03 (an additional $200 million legal accrual in noninterest expense; FY2015 EPS $4.12) and
# the FY2015 10-K's quarterly table (the quarter's EPS $1.00); nonaccrual assets and loans as released (neither filing prints them)
FHA_T = quote(FFHA, "has provided for an additional legal accrual which increased operating losses within noninterest expense by $200 "
                    "million. As a result, the Company reduced its net income for the year ended December 31, 2015, by $134 million, or "
                    "$0.03 per common share, to $22.9 billion, or $4.12 per common share.")
q15 = [p for p in prints if p["quarter"] == "Q4 2015"][0]
kq = KQ["K15"]
assert kq["expense"][1][0] == q15["raw"]["expense_m"] + 200 and kq["pretax"][1][0] == q15["raw"]["pretax_m"] - 200
raw15 = {**q15["raw"], "expense_m": q15["raw"]["expense_m"] + 200, "pretax_m": q15["raw"]["pretax_m"] - 200}


def derived_(raw):
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    return dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
                credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
                expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
                npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
                npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))


fa15 = q15["fy_actual"]
pre15, tax15 = ANN["K15"]["statement"]["pretax"][1][2015], ANN["K15"]["statement"]["tax"][1][2015]
rev15 = round(fa15["revenue_usd_b"] * 1000)
assert (pre15, tax15) == (33641.0, 10365.0)          # the release's $33,841M and $10,431M less the 8-K's $200M and $66M
fa15r = {**fa15, "eps_normalized": 4.12,
         "normalization_note": "FY15 $4.12, diluted EPS, GAAP (the 8-K of 2016-02-03 revising the Q4 2015 release's $4.15 for an "
                               "additional $200 million legal accrual)",
         "op_margin": r2(pre15 / rev15 * 100), "pretax_margin": r2(pre15 / rev15 * 100),
         "op_margin_note": f"FY15 income before income tax expense ${pre15:,.0f}M / revenue ${rev15:,.0f}M (the Q4 2015 release less the 8-K's "
                           "$200 million accrual)",
         "pretax_margin_note": f"FY15 income before income tax expense ${pre15:,.0f}M / revenue ${rev15:,.0f}M (the Q4 2015 release less the "
                               "8-K's $200 million accrual)",
         "tax_rate": round(tax15 / pre15, 4),
         "tax_note": f"FY15 income tax expense ${tax15:,.0f}M on pre-tax ${pre15:,.0f}M (the release's less the 8-K's $66 million: $200 "
                     "million pre-tax, $134 million after tax)"}
assert fa15["op_margin_note"].startswith("FY15 income before income tax expense $33,841M")
q15["restated"] = [
    dict(published=PUB("FHA"), source=S["FHA"], raw=raw15, **derived_(raw15), fy_actual=fa15r, rows=[FHA_T],
         credit_note=q15["credit_note"],
         shares_note=q15["shares_note"].replace(f"${q15['raw']['expense_m']:,.0f}M vs", f"${raw15['expense_m']:,.0f}M vs"),
         eps_note=f"diluted EPS $1.03 vs $1.02, GAAP, as released (the 8-K of 2016-02-03 revises the year to $4.12, the quarter's "
                  "expenses by $200 million)"),
    dict(published=PUB("K15"), source=S["K15"], raw=raw15, **derived_(raw15), eps_q=kq["eps"][1][0], rows=[kq[m][0] for m in
         ("nii", "provision", "nonint", "expense", "pretax", "eps")],
         eps_note=f"diluted EPS ${kq['eps'][1][0]:.2f} vs $1.02, GAAP (the FY2015 10-K's quarterly data, with the 8-K's accrual)"),
]
assert kq["eps"][1][0] == 1.00 and kq["eps"][1][4] == q15["eps_q_prior"]

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D14 = quote(FTENQ["Q1 2014"], "The capital plan included an increase in our second quarter 2014 common stock dividend rate to $0.35 per "
                               "share, which was approved by the Board on April 29, 2014.")
D15 = quote(FTENQ["Q1 2015"], "The capital plan included an increase in our second quarter 2015 common stock dividend rate to $0.375 per "
                               "share, which was approved by the Board on April 28, 2015.")
D16 = quote(FREL["Q2 2016"], "Increased quarterly common stock dividend to $0.38 per share under the Company's 2015 Comprehensive Capital "
                             "Analysis and Review (CCAR) submission")
D17 = quote(FTENQ["Q2 2017"], "On July 25, 2017, the Company increased its quarterly common stock dividend to $0.39 per share, as approved "
                               "by the Board")
# the Q1 2014, Q1 2015 and Q2 2017 releases state the rate only as proposed or expected, 'subject to Board approval': not yet declared
# (the JPM and WFC 2013 reading)
D14i = quote(FREL["Q1 2014"], "which included a proposed dividend rate of $0.35 per share for second quarter 2014, subject to Board approval")
D15i = quote(FREL["Q1 2015"], "which included a proposed dividend rate of $0.375 per share for second quarter 2015, subject to Board approval")
D17i = quote(FREL["Q2 2017"], "the Company expects to increase its third quarter 2017 common stock dividend to $0.39 per share from $0.38 per "
                              "share, subject to approval by the Company's Board of Directors")
f["dividends"] = old["dividends"] + [
    dict(published=PUB("Q1 2014Q"), quarterly=0.35, source=S["Q1 2014Q"],
         note=f"$0.35 a quarter: '{D14}' (Q1 2014 10-Q; the Q1 2014 release gave it as a proposed rate 'subject to Board approval')"),
    dict(published=PUB("Q1 2015Q"), quarterly=0.375, source=S["Q1 2015Q"],
         note=f"$0.375 a quarter: '{D15}' (Q1 2015 10-Q; the Q1 2015 release gave it as a proposed rate 'subject to Board approval')"),
    dict(published=PUB("Q2 2016"), quarterly=0.38, source=S["Q2 2016"],
         note=f"$0.38 a quarter: '{D16}' (Q2 2016 release; no earlier filing states the rate)"),
    dict(published=PUB("Q2 2017Q"), quarterly=0.39, source=S["Q2 2017Q"],
         note=f"$0.39 a quarter: '{D17}' (Q2 2017 10-Q; the Q2 2017 release gave it as an expected rate 'subject to approval')"),
]

f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints
# the outlooks the supplements and 8-Ks give are cost components, a tax rate, words and one transaction's effect: quoted, not encoded
NG = [("Q4 2013", FSUP, "Expect to operate within targeted efficiency ratio range of 55%-59% in 1Q14",
       "an efficiency ratio range (noninterest expense over revenue, before the provision): a cost component, not a pre-tax margin, "
       "revenue or EPS guide (the 2012 reading); the supplements repeat it each quarter"),
      ("Q4 2014", FSUP, "Expect to operate within targeted efficiency ratio range of 55%-59% for full year 2015",
       "an efficiency ratio range: a cost component, not encoded"),
      ("Q3 2015", None, "The Company anticipates that the transaction will be neutral to modestly accretive in 2016 due to "
       "transition-related costs", "words and one transaction's effect (the GE Capital businesses; the 2008 "
       "Wachovia reading), not a guide"),
      ("Q4 2015", FSUP, "Expect to operate at the higher end of the targeted efficiency ratio range of 55%-59% for full year 2016",
       "an efficiency ratio range: a cost component, not encoded"),
      ("Q3 2016", FSUP, "Efficiency ratio expected to remain at an elevated level", "words on a cost ratio, not encoded"),
      ("Q4 2016", FSUP, "We expect our efficiency initiatives will reduce expenses by ~$2 billion annually by year-end 2018",
       "an expense saving: a cost component, not encoded"),
      ("Q1 2017", FSUP, "Full year 2017 effective income tax rate currently expected to be ~30%",
       "a tax rate: method r2 has no input for it (the EPS check reads the last full year's rate), not encoded"),
      ("Q3 2017", FSUP, "We expect an additional $2 billion in annual expense reductions by the end of 2019",
       "an expense saving: a cost component, not encoded")]
f["no_guide"] = old["no_guide"] + [
    dict(published=PUB(q), source=S[q],
         note=f"'{quote(src[q] if src else doc_like(REL[q], '8-K__'), t)}' ({'the quarterly supplement, exhibit 99.2' if src else 'the release 8-K, Item 8.01'}): {why}")
    for q, src, t, why in NG]
for key in ("_doc", "ticker", "guides", "events", "company_names", "splits", "listings", "distributions", "rule_t", "no_print",
            "fiscal_calendar", "price_basis"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "WFC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_wfc_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"))
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
