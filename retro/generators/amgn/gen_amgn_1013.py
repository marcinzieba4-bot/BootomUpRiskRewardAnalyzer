#!/usr/bin/env python3
"""
Extend retro/facts/AMGN.json (Amgen Inc., Nasdaq: AMGN, CIK 318154) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from Amgen's own filings.

    python3 -I retro/generators/amgn/gen_amgn.py FILINGS_DIR            # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/amgn/gen_amgn_1013.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amgn_1013.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 318154 DIR
    python3 retro/tools/edgar.py fetch 318154 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 10-K 10-K/A
    (plus the two fetches gen_amgn.py names, for the base)
The base is retro/facts/AMGN.json as gen_amgn.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide and
the rule-T block are asserted unchanged, and this script only appends. As in gen_amgn.py, every raw figure is read from its own
labelled row (a release's statement of operations and product sales table, a 10-K's five-year summary, statement of income,
product sales table, cash flow statement and balance sheet), every rate is computed, every quoted sentence is asserted word for
word in its own filing, and DIR/checklist_amgn_1013.json is written for retro/tools/verbatim.py. Each source's date comes from
EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day,
public before the open; during the session, that day. Only filings accepted on or before 2013-12-31 are read. --check compares the
output with the committed fact sheet (which must then hold the 2010-2013 facts already: the base is cut back to 2009 first).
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
CUT = "2013-12-31"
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
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base (everything published before 2010)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 34},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE["_doc"] = BASE.pop("_doc_2008_2009")
    BASE.pop("_doc_2010_2013", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])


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
# 1. The filings of 2010-2013, in publication order (source ids continue the base's AM1-AM34)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0001193125-10-012083", "AM35", "Q1 2010 print (late April)"),
    ("Q1 2010", "0001193125-10-088916", "AM37", "Q2 2010 print (late July)"),
    ("Q2 2010", "0001193125-10-170682", "AM38", "Q3 2010 print (late October)"),
    ("Q3 2010", "0001193125-10-235576", "AM39", "Q4 2010 print (late January)"),
    ("Q4 2010", "0001193125-11-012892", "AM40", "Q1 2011 print (late April)"),
    ("Q1 2011", "0001193125-11-103682", "AM42", "Q2 2011 print (late July)"),
    ("Q2 2011", "0001193125-11-201806", "AM43", "Q3 2011 print (late October)"),
    ("Q3 2011", "0001193125-11-278629", "AM44", "Q4 2011 print (late January)"),
    ("Q4 2011", "0001193125-12-025263", "AM45", "Q1 2012 print (late April)"),
    ("Q1 2012", "0001193125-12-178878", "AM47", "Q2 2012 print (late July)"),
    ("Q2 2012", "0001193125-12-316849", "AM48", "Q3 2012 print (late October)"),
    ("Q3 2012", "0001193125-12-431533", "AM49", "Q4 2012 print (late January)"),
    ("Q4 2012", "0001193125-13-020738", "AM50", "Q1 2013 print (late April)"),
    ("Q1 2013", "0001193125-13-167431", "AM52", "Q2 2013 print (late July)"),
    ("Q2 2013", "0001193125-13-310213", "AM53", "Q3 2013 print (late October)"),
    ("Q3 2013", "0001193125-13-406643", "AM54", "Q4 2013 print (late January)"),
]
TENK = {2009: ("0001193125-10-044311", "AM36"), 2010: ("0000950123-11-018800", "AM41"),
        2011: ("0001193125-12-086670", "AM46"), 2012: ("0001445305-13-000364", "AM51")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Amgen FY{fy} 10-K",
                   "history vintage: five-year summary, statements of income and cash flows, balance sheet, product sales table, "
                   "Items 1 and 1A")
        for fy, (acc, sid) in TENK.items()}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Amgen {q} earnings release (8-K, Exhibit 99.1)")
        for q, acc, sid, _ in REL}
# the 10-K/A of 2013-07-31 amends only Exhibit 10.54 of the FY2012 10-K: no vintage (its purpose sentence, asserted)
P10KA = path("tenk", "0001193125-13-312834", "10-K_A__*.rows.txt")
TENKA_QUOTE = quote(P10KA, "This Amendment No. 1 is being filed solely to amend Exhibit 10.54 (the “Exhibit”) originally filed with "
                           "the Form 10-K.")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2009-FY2012 10-Ks, each year from the latest filing that reports it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Item 6, five-year summary: product sales, total revenues, net income, diluted EPS (newest first)."""
    p = P10K[fy]
    ls = lines_of(p)
    i = next(j for j, l in enumerate(ls) if re.match(r"Consolidated Statement of (Operations|Income) Data:", l))
    hdr = [int(x) for x in re.findall(r"\b(20\d\d)\b", ls[i] if re.search(r"20\d\d", ls[i]) else ls[i + 1])]
    quote(p, ls[i] if re.search(r"20\d\d", ls[i]) else ls[i + 1])
    assert hdr == list(range(fy, fy - 5, -1)), (fy, hdr)
    blk = ls[i:i + 20]
    g = lambda lab: nums(quote(p, next(l for l in blk if l.startswith(lab))))
    v = {"product": g("Product sales"), "revenues": g("Total revenues"), "net_income": g("Net income"),
         "eps": g("Diluted earnings")}
    # the listed one-off lines: 'Other charges' / 'Other' and the in-process R&D write-off ('—' is none)
    oth = next(l for l in blk if re.match(r"Other( charges)?(\(\d+\))* \|", l))
    ipr = [l for l in blk if l.startswith("Write-off of acquired in-process research and development")]
    cells = lambda l: [0.0 if c.strip() in ("—", "-") else num(c) for c in l.split("|")[1:]]
    v["other"] = cells(quote(p, oth))
    v["ipr"] = cells(quote(p, ipr[0])) if ipr else [0.0] * 5
    assert all(len(x) == 5 for x in v.values()), (fy, v)
    return hdr, v


def statement(fy):
    """The statement of income (three years, newest first)."""
    p = P10K[fy]
    ls = lines_of(p)
    k = [j for j, l in enumerate(ls) if l.startswith("Income before income taxes |")][0]
    blk = ls[k - 25:k]
    pick = lambda lab: nums(quote(p, [l for l in blk if l.startswith(lab)][-1]))
    after = ls[k:k + 12]
    s = {"product": pick("Product sales"), "revenues": pick("Total revenues"), "cos": pick("Cost of sales"),
         "pretax": nums(quote(p, ls[k])),
         "tax": nums(quote(p, next(l for l in after if l.startswith("Provision for income taxes")))),
         "eps": nums(quote(p, [l for l in after if l.startswith("Diluted |")][0])),
         "shares": nums(quote(p, [l for l in after if l.startswith("Diluted |")][1]))}
    assert all(len(v) == 3 for v in s.values()), (fy, s)
    return s


PRODUCTS = ("Aranesp", "EPOGEN", "Neulasta/NEUPOGEN", "ENBREL", "Sensipar", "Sensipar/Mimpara", "Vectibix", "Nplate", "Prolia",
            "XGEVA", "Other", "Other products")


def product_table(fy):
    """The MD&A product sales table: (product, $M this year, $M last year), and the U.S. and international totals."""
    p = P10K[fy]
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
        if cells[1] not in ("—", "-"):
            v = dollars(ls[j])
            grp.insert(0, (name, v[0], v[1] if len(v) > 1 else None))   # a launch has no prior-year figure
        j -= 1
    tot = dollars(quote(p, ls[i]))
    us = dollars(quote(p, ls[i + 1]))
    intl_l = ls[i + 2]
    assert intl_l.startswith("Total International |") or intl_l.startswith("Total ROW |"), (fy, intl_l)
    intl = dollars(quote(p, intl_l))
    assert abs(sum(g[1] for g in grp) - tot[0]) < 1.5, (fy, "products add to total product sales", grp, tot)
    assert abs(us[0] + intl[0] - tot[0]) < 1.5 and abs(us[1] + intl[1] - tot[1]) < 1.5, (fy, "U.S. + international")
    return grp, us, intl, tot


def cashflow(fy):
    p = P10K[fy]
    _, ocf = first(p, "Net cash provided by operating activities")
    _, capex = first(p, "Purchases of property, plant and equipment")
    rep = [l for l in lines_of(p) if l.startswith("Repurchases of common stock |") and "—" in l]
    quote(p, rep[-1])
    _, cash = first(p, "Cash and cash equivalents |")
    _, mkt = first(p, "Marketable securities |")
    return {"ocf": nums(ocf)[0], "capex": nums(capex)[0], "repurchase": nums(rep[-1])[-1], "cash": nums(cash)[0],
            "mkt": nums(mkt)[0]}


WHY = {   # each 10-K's Item 1 opening, its segment sentence, its reimbursement risk factor and its biosimilar sentence
    2009: ["Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” and “us”) is the world’s "
           "largest independent biotechnology medicines company.",
           "We operate in one business segment — human therapeutics.",
           "Our sales depend on coverage and reimbursement from third-party payers.",
           "For example, we are facing increasing competition from biosimilars in the European Union (“EU”), which has an "
           "established regulatory pathway for biosimilars."],
    2010: ["Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is the world’s "
           "largest independent biotechnology medicines company.",
           "We operate in one business segment — human therapeutics.",
           "Our sales depend on coverage and reimbursement from third-party payers.",
           "Over the next several years, the existing patents on our principal products will begin to expire, and we expect to face "
           "increasing competition thereafter, including from biosimilar products."],
    2011: ["Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is the world’s "
           "largest independent biotechnology medicines company.",
           "We operate in one business segment — human therapeutics.",
           "Our sales depend on coverage and reimbursement from third-party payers.",
           "Over the next several years, many of the existing patents on our principal products will expire, and we expect to face "
           "increasing competition thereafter, including from biosimilar products."],
    2012: ["Amgen Inc. (including its subsidiaries, referred to as “Amgen,” “the Company,” “we,” “our” or “us”) is a global "
           "biotechnology pioneer that discovers, develops, manufactures and delivers innovative human therapeutics.",
           "We operate in one business segment: human therapeutics.",
           "Our sales depend on coverage and reimbursement from third-party payers.",
           "Over the next several years, certain of the existing patents on our principal products will expire, and we expect to "
           "face increasing competition thereafter, including from biosimilars."],
}
DIV_10K = {   # the quarterly dividend each 10-K states as declared (none before the FY2011 10-K)
    2009: None, 2010: None,
    2011: (0.36, "Additionally, on December 15, 2011, the Board of Directors declared a quarterly cash dividend of $0.36 per share of "
                 "common stock, which will be paid on March 7, 2012, to all stockholders of record as of the close of business on "
                 "February 15, 2012."),
    2012: (0.47, "Additionally, on December 13, 2012, the Board of Directors declared a quarterly cash dividend of $0.47 per share of "
                 "common stock, which will be paid on March 7, 2013."),
}
FIVE = {fy: five_year(fy) for fy in TENK}
STMT = {fy: statement(fy) for fy in TENK}
VINTAGES = []
prev_v = BASE["history_vintages"][-1]
for fy in sorted(TENK):
    p = P10K[fy]
    sid = TENK[fy][1]
    hdr, fv = FIVE[fy]
    st = STMT[fy]
    # the five-year summary and the statement agree on the years both report
    for j in range(3):
        assert (fv["eps"][j], fv["revenues"][j], fv["product"][j]) == (st["eps"][j], st["revenues"][j], st["product"][j]), (fy, j)
    eps, rev, shares = dict(prev_v["eps_gaap"]), dict(prev_v["revenue_usd_b"]), dict(prev_v["diluted_shares_m"])
    eps_src, rev_src, sh_src = dict(prev_v["eps_sources"]), dict(prev_v["revenue_sources"]), dict(prev_v["shares_sources"])
    changed = []
    for j, y in enumerate(hdr):
        if str(y) in eps and eps[str(y)] != fv["eps"][j]:
            changed.append((y, eps[str(y)], fv["eps"][j], eps_src[str(y)]))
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
    # one-off tests (the AAPL FY2002 test and its mirror) on the items the summary lists against each year's net income
    for j, y in enumerate(hdr):   # each year's listed charges under half its net income, no listed gain: neither test is met
        assert fv["net_income"][j] > 0 and fv["eps"][j] > 0, (fy, y)
        assert 0 <= fv["other"][j] + fv["ipr"][j] < 0.5 * fv["net_income"][j], (fy, y, fv["other"][j], fv["ipr"][j])
    grp, us, intl, tot = product_table(fy)
    assert tot[0] == st["product"][0]
    cf = cashflow(fy)
    why = [f"'{quote(p, s)}' (FY{fy} 10-K)" for s in WHY[fy]]
    div = DIV_10K[fy]
    if div:
        quote(p, div[1])
    rep_text = f"repurchases of common stock ${-cf['repurchase']:,.0f}M in {fy}"
    groups = sorted(([n, round(v / 1000, 3), pct(v, pv) if pv else None] for n, v, pv in grp), key=lambda g: -g[1])
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), *rev_src.values()}, key=lambda s: int(s[2:])),
        "company": "Amgen Inc.", "exchange": "Nasdaq", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "biotechnology: human therapeutics in supportive cancer care, nephrology, inflammation and bone health",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": eps, "eps_normalized": dict(eps), "eps_sources": eps_src,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "total revenues",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": "weighted-average shares for diluted EPS, millions (each 10-K's statement of income; earlier years from the "
                       "latest earlier 10-K that reports them)",
        "pe_window_start": "2003-01-01",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["revenues"][0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${st['pretax'][0]:,.0f}M / total revenues "
                                      f"${st['revenues'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((st["product"][0] - st["cos"][0]) / st["product"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["revenues"][0], st["revenues"][1]),
        "prev_fy_us_pct": pct(us[0], us[1]), "prev_fy_intl_pct": pct(intl[0], intl[1]),
        "tax_rate": round(st["tax"][0] / st["pretax"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / pre-tax ${st['pretax'][0]:,.0f}M "
                    f"(FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less purchases of property, plant and "
                    f"equipment ${-cf['capex']:,.0f}M",
        "cash_b": round((cf["cash"] + cf["mkt"]) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M and marketable securities ${cf['mkt']:,.0f}M at December 31",
        "dividend_annual": round(div[0] * 4, 2) if div else 0.0,
        "dividend_note": (f"${div[0]:.2f} quarterly ('{div[1]}', FY{fy} 10-K)" if div else
                          "no dividend ('Cash dividends declared per share' is '—' in every year of the five-year summary)"),
        "cash_return_text": (f"{'dividend $' + format(div[0], '.2f') + ' a quarter' if div else 'no dividend'}; {rep_text} (FY{fy} "
                             f"10-K, statement of stockholders' equity)"),
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} product sales by product (FY{fy} 10-K, MD&A product sales table)",
        "why": "; ".join(why),
    }
    if not div:
        quote(p, "Cash dividends declared per share | — | — | — | — | —")
    reach_2002 = fy - 9 <= 2002   # the ten fiscal years to the latest one still reach 2002, the excluded loss (to the FY2011 10-K)
    assert min(int(k) for k in eps) == 2003
    if reach_2002:
        v["eps_first_excluded"] = BASE["history_vintages"][0]["eps_first_excluded"]
    norm_txt = ("diluted EPS, GAAP, each year from the latest filing that reports it (the five-year summaries; the ten fiscal years "
                "to the latest one); the company's 'adjusted' EPS excludes stock option expense, the amortization of acquired "
                "intangible assets (primarily ENBREL, from the Immunex acquisition) and the non-cash interest expense of the "
                "convertible notes, which recur, besides acquisition, restructuring, legal settlement and other items, so it is "
                "shown only (the NKE FY2007, PFE, BMY and LLY rule); no year from 2003 has listed one-off items larger than half "
                "its net income")
    norm_txt += ("; 2002 is a loss with no figure excluding only one-offs, so the history and the P/E window start with 2003" if reach_2002
                 else "; the ten fiscal years to 2012 start with 2003, so 2002, the excluded loss, has left them (the P/E window "
                      "start stays 2003-01-01, which no ten-year window from 2013 reaches)")
    if changed:
        norm_txt += ("; this 10-K restates " + ", ".join(f"{y} (${b:.2f}, first ${a:.2f} in {s})" for y, a, b, s in changed) +
                     " for FSP APB 14-1 (the convertible notes' accounting, adopted 2009-01-01 and applied retrospectively), as "
                     "published, while 2003-2004 keep the FY2008 10-K's figures (a seam)")
        quote(p, "See accompanying notes, including Note 1 for discussion of required retrospective adoption of a new accounting "
                 "standard effective January 1, 2009, applicable to our convertible debt.")
    v["normalization"] = norm_txt
    VINTAGES.append(v)
    prev_v = v

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FX = re.compile(r"Excluding the impact of foreign exchange, total product sales (increased|decreased) (\d+) percent"
                r"|Excluding the impact of foreign exchange, total product sales were relatively unchanged")
REP = re.compile(r"(?:During the (?:\w+ )?quarter(?: of 20\d\d)?, (?:Amgen|the Company) repurchased approximately [\d.]+ million shares "
                 r"of common stock at a total cost of \$[\d.,]+ (?:b|m)illion(?: and)?(?: at an average price of \$[\d.]+)?\."
                 r"|The Company repurchased \d+ million shares of its stock during the \w+ quarter of 20\d\d at a total cost of "
                 r"\$[\d.,]+ (?:b|m)illion\.)")
# the fiscal-year total revenue guide of each release: (quote, low, high) in $ billions, or (quote, None) for words
REV = {
    "Q4 2009": ("The Company expects total revenue for 2010 to be in the range of $15.1 billion to $15.5 billion.", 15.1, 15.5),
    "Q1 2010": ("The Company now expects revenues and adjusted EPS for 2010 to be towards the lower end of the current guidance ranges "
                "of $15.1 billion to $15.5 billion and $5.05 to $5.25, respectively", None),
    "Q2 2010": ("the Company now expects revenues to be slightly below $15.1 billion versus previous guidance towards the lower end "
                "of the range of $15.1 billion to $15.5 billion.", None),
    "Q3 2010": ("The Company reaffirmed both revenue and adjusted EPS guidance at slightly below $15.1 billion and towards lower end "
                "of $5.05 to $5.25, respectively.", None),
    "Q4 2010": ("The Company expects total revenue for 2011 to be in the range of $15.1 billion to $15.5 billion.", 15.1, 15.5),
    "Q1 2011": ("The Company reaffirmed its total revenue guidance for 2011 to be in the range of $15.1 billion to $15.5 billion.",
                15.1, 15.5),
    "Q2 2011": ("The Company updated its total revenue guidance for 2011 to be at the upper end of the current guidance range of "
                "$15.1 billion to $15.5 billion.", None),
    "Q3 2011": ("The Company increased its guidance ranges for total revenue and adjusted EPS to $15.4 billion to $15.6 billion and "
                "$5.15 to $5.30, respectively.", 15.4, 15.6),
    "Q4 2011": ("The Company expects total revenue for 2012 to be in the range of $16.1 billion to $16.5 billion.", 16.1, 16.5),
    "Q1 2012": ("The Company continues to expect 2012 total revenue to be in the range of $16.1 billion to $16.5 billion", 16.1, 16.5),
    "Q2 2012": ("Total revenues to be in the range of $16.9 billion to $17.2 billion", 16.9, 17.2),
    "Q3 2012": ("Total revenues to be in the range of $17.2 billion to $17.3 billion", 17.2, 17.3),
    "Q4 2012": ("Total revenues to be in the range of $17.8 billion to $18.2 billion", 17.8, 18.2),
    "Q1 2013": ("Total revenue guidance range unchanged at $17.8 billion to $18.2 billion.", 17.8, 18.2),
    "Q2 2013": ("Total revenues to be at the upper end of $17.8 billion to $18.2 billion", None),
    "Q3 2013": ("Total revenues to be in the range of $18.3 billion to $18.5 billion.", 18.3, 18.5),
}
DIV_REL = {   # the first filing that states each new quarterly rate as declared
    "Q2 2011": (0.28, "Amgen today announced that on July 28, 2011, its Board of Directors declared a quarterly dividend of $0.28 per "
                      "share of common stock"),
    "Q4 2012": (0.47, "The Company previously announced that its Board of Directors declared a $0.47 per share dividend for the first "
                      "quarter of 2013."),
}
PRINTS, GUIDES, DIVS = [], [], []
prior_q = {}   # (q, fy) -> print, the base's included
for p0 in BASE["prints"]:
    prior_q[(p0["q"], p0["fy"])] = p0
fy_raw = {}    # fiscal year -> the Q4 release's full-year raw figures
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
    cash_ret = f"'{quote(p, rep.group(0))}'" if rep else "the release reports no share repurchases"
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
            _, l_fa = first(p, "Diluted earnings per share |")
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
                                  f"${F['adj']:.2f} also removes recurring amortization, stock option expense and convertible "
                                  f"notes interest: shown only)",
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
    ge = [l for l in ls if re.match(r"GAAP (earnings per share \(diluted\)|EPS \(diluted\)|diluted EPS) guidance \|", l)]
    ga = [l for l in ls if re.match(r"“Adjusted” (earnings per share \(diluted\)|EPS \(diluted\)|diluted EPS) guidance \|", l)]
    assert len(ge) == 1 and len(ga) == 1, (q, ge, ga)
    quote(p, ge[0])
    quote(p, ga[0])
    gv, av = re.findall(r"\d+\.\d\d", ge[0]), re.findall(r"\d+\.\d\d", ga[0])
    gfy = fy + (1 if qn == 4 else 0)
    assert re.search(rf"(EPS|Earnings Per Share) Guidance for the Year Ending December 31, {gfy}", t), (q, gfy)
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
         "eps_guide": [float(gv[0]), float(gv[-1])], "eps_adj": [float(av[0]), float(av[-1])]}
    rq = REV[q]
    quote(p, rq[0])
    if rq[1] is not None:
        g["rev_guide_usd_b"] = [rq[1], rq[2]]
        g["rev_label"] = "total revenue"
        g["rev_quote"] = rq[0]
        assert f"${rq[1]} billion to ${rq[2]} billion" in rq[0], q
    else:
        g["note"] = f"revenue in words: '{rq[0]}' (the last numeric range stands)"
    GUIDES.append(g)
    if q in DIV_REL:
        rate, s = DIV_REL[q]
        quote(p, s)
        DIVS.append({"published": pub, "source": sid, "quarterly": rate,
                     "note": f"${rate:.2f} quarterly ('{s}', {q} release)"})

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
    s["supports"] += (f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, adjusted EPS "
                      f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" +
                      (f", total revenue ${g['rev_guide_usd_b'][0]}-{g['rev_guide_usd_b'][1]}B" if "rev_guide_usd_b" in g
                       else ", revenue in words"))
for d in DIVS:
    SOURCES[d["source"]]["supports"] += f"; the quarterly dividend ${d['quarterly']:.2f}"
for fy, (acc, sid) in TENK.items():
    if DIV_10K[fy]:
        SOURCES[sid]["supports"] += f"; the quarterly dividend ${DIV_10K[fy][0]:.2f} declared in December {fy}"
# (the 10-K/A of 2013-07-31 is named in the README only: a source dated 2013-02-28 must not name a later filing, which retro_tool run
# caught in a first draft of this line)

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2008_2009"] = F.pop("_doc")
F["_doc_2010_2013"] = (
    "2010-2013 appended by retro/generators/amgn/gen_amgn_1013.py from the filings accepted 2010-01-01 to 2013-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-01); every earlier fact unchanged (asserted). "
    "Vintages: the FY2009-FY2012 10-Ks, each year from the latest filing that reports it, the ten fiscal years to the latest one "
    "(the FY2009 10-K restates 2005-2008 for FSP APB 14-1, as published). Prints: the Q4 2009 to Q3 2013 releases (every one after "
    "the close but Q2 2011's, accepted before the open); from the Q2 2012 release the product sales table splits only the current "
    "quarter by region, so the year-ago split is the year-ago release's own; 'ps_pct' is total product sales growth as reported "
    "(the BASE input when no revenue range stands and the release states no growth excluding foreign exchange, 'lc_pct' None). "
    "A Q4 release that prints the prior year's EPS restated ('restates_eps', the Q4 2009 release's FY2008) restates it until the "
    "10-K. Dividends: the first filing that states each quarterly rate as declared.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVS
for k in ("rule_t", "events", "company_names", "splits", "distributions", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2010-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
# the key order of the base sheet, the 2010-2013 note after the 2008-2009 one
order = ["_doc_2008_2009", "_doc_2010_2013"] + [k for k in BASE0 if k != "_doc"]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amgn_1013.json"), "w", encoding="utf-8") as fh:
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
      f"{os.path.join(D, 'checklist_amgn_1013.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ps_pct"], pr["lc_pct"], pr["us_pct"], pr["intl_pct"],
          pr["gross_margin_bp"], pr["pretax_margin_bp"], pr["eps_q"], pr.get("fy_actual", {}).get("eps_normalized"),
          pr.get("fy_actual", {}).get("restates_eps"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_gaap"], v["dividend_annual"])
for g in GUIDES:
    print(g["published"], g["doc"], g["fy"], g["eps_guide"], g.get("rev_guide_usd_b"))
