#!/usr/bin/env python3
"""
Extend retro/facts/ABT.json (Abbott Laboratories, NYSE: ABT, CIK 1800) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from Abbott's own filings.

    python3 -I retro/generators/abt/gen_abt.py FILINGS_DIR             # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/abt/gen_abt_1013.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_abt_1013.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1800 DIR
    python3 retro/tools/edgar.py fetch 1800 DIR --from 2010-03-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    (plus the two fetches gen_abt.py names, for the base; they cover 2006-10-01 to 2010-02-28)
The base is retro/facts/ABT.json as gen_abt.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide,
dividend, distribution and the rule-T block are asserted unchanged, and this script only appends. As in gen_abt.py every raw
figure is read from its own labelled row (a release's sales summary and consolidated statement of earnings, a 10-K's selected
financial data, statement of earnings, cash flow statement and segment and geographic notes), every rate is computed, every quoted
sentence is asserted word for word in its own filing, and DIR/checklist_abt_1013.json is written for retro/tools/verbatim.py. Each
source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next trading day; before 09:30
ET, that day, public before the open; during the session, that day. Only filings accepted on or before 2013-12-31 are read.
--check compares the output with the committed fact sheet (which must then hold the 2010-2013 facts: the base is cut back first).
Later ranges append to this sheet (gen_abt_1417.py and on), so keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "ABT.json")
ET = ZoneInfo("America/New_York")
CIK = "1800"
CUT = "2013-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("ABT")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 23},
            "distributions": [x for x in BASE["distributions"] if x["effective"] < "2010-01-01"],
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2010_2013", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 23


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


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
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


def cells(r):
    """The numeric cells of a converted row after its label: footnote markers ('(a)', '1)', '*') dropped, a split
    '(1.7 | )(a)' cell rejoined, dashes read as 0."""
    r = re.sub(r"\(([\d.,]+) \| \)\([a-z]\)", r"(\1)", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\(?[a-z]\)|\d\)|\*|n/m|n/a|", c):
            continue
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?|—", c):
            out.append(num(c))
    return out


def row(p, regex, nth=0, after=0):
    """The nth row of p (from line `after`) whose label matches regex (fullmatch, '*' and footnotes ignored); asserted."""
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines) if i >= after and "|" in l
            and re.fullmatch(regex, l.split("|")[0].strip().rstrip("*").strip())]
    assert len(hits) > nth, (p, regex, nth)
    i, l = hits[nth]
    quote(p, l)
    return cells(l), i


def has_row(p, regex, after=0):
    lines = text(p).split("\n")
    return any(i >= after and "|" in l and re.fullmatch(regex, l.split("|")[0].strip().rstrip("*").strip())
               for i, l in enumerate(lines))


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The FY2009-FY2012 10-Ks: four history vintages (each year from the latest filing that reports it)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2009: "0001047469-10-001018", 2010: "0001047469-11-001056", 2011: "0001047469-12-001216", 2012: "0001047469-13-001180"}
TENK_ID = {2009: "AB24", 2010: "AB25", 2011: "AB26", 2012: "AB27"}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Abbott Laboratories FY{fy} 10-K",
                   "history vintage: selected financial data (Item 6), statement of earnings, statement of cash flows, segment and "
                   "geographic notes, Items 1 and 1A") for fy, acc in TENK.items()}
# the 10-K/A of 2013-03-27 re-files the FY2012 10-K for the auditor's report alone ('this Form 10-K/A amends and restates only the
# Report of Independent Registered Public Accounting Firm in Item 8'), so it changes no figure the models read: no vintage
P10KA = path("tenk", "0001047469-13-003504", "10-K_A__*.rows.txt")
quote(P10KA, "However, this Form 10-K/A amends and restates only the Report of Independent Registered Public Accounting Firm in "
             "Item 8 of the 2012 Form 10-K to give effect to the change discussed above.")


def selected(fy):
    """Item 6 (five years, newest first): net sales and diluted EPS from continuing operations; the FY2009 and FY2010 10-Ks put a
    footnote marker '1' after the 2006 column, which is dropped (asserted: it follows 2006's $1.12)."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = next(j for j, l in enumerate(lines) if re.match(r"ITEM 6\. SELECTED FINANCIAL DATA", l))
    hdr = [int(x) for x in re.findall(r"\b((?:19|20)\d\d)\b", next(l for l in lines[k:k + 6] if re.match(r"(19|20)\d\d \|", l)))]
    sales, _ = row(p, r"Net sales", after=k)
    eps, _ = row(p, r"Diluted earnings per common share from continuing operations", after=k)
    if len(eps) == 6:
        i06 = hdr.index(2006)
        assert eps[i06] == 1.12 and eps[i06 + 1] == 1.0, (fy, eps)
        eps = eps[:i06 + 1] + eps[i06 + 2:]
    assert hdr == list(range(fy, fy - 5, -1)) and len(sales) == 5 and len(eps) == 5, (fy, hdr, sales, eps)
    return hdr, sales, eps


SEL = {fy: selected(fy) for fy in TENK}
STMT, GEO, CASH = {}, {}, {}
for fy, p in P10K.items():
    s, i = row(p, r"Net Sales")
    cos, _ = row(p, r"Cost of products sold", after=i)
    pre, _ = row(p, r"Earnings (from Continuing Operations )?Before Taxes", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options( and Awards)?", after=i)
    STMT[fy] = {"sales": s[:3], "cos": cos[:3], "pretax": pre[:3], "shares": sh[:3]}
    assert abs(s[0] / 1000 - SEL[fy][1][0]) < 0.1, (fy, "statement vs Item 6")
    lines = text(p).split("\n")
    g = [k for k, l in enumerate(lines) if l.startswith("Net Sales to External Customers")][-1]
    us, _ = row(p, r"United States", after=g)
    co, _ = row(p, r"Consolidated", after=g)
    GEO[fy] = (us[:3], co[:3])
    assert all(abs(c - x / 1000) < 1.0 for c, x in zip(co[:3], s[:3])), (fy, "geography adds to net sales")
    ocf, j = row(p, r"Net Cash From Operating Activities( of Continuing Operations)?")
    capex, _ = row(p, r"Acquisitions of property and equipment", after=j)
    rep, _ = row(p, r"Purchases of common shares", after=j)
    cash, _ = row(p, r"Cash and Cash Equivalents, End of Year", after=j)
    tax, _ = row(p, r"Taxes on Earnings( from Continuing Operations)?")
    CASH[fy] = {"ocf": ocf[0] / 1000, "capex": capex[0] / 1000, "rep": rep[0] / 1000, "cash": cash[0] / 1000, "tax": tax[0] / 1000}
    assert "cyclical" not in text(p).lower(), (fy, "a 10-K calls the business cyclical: decide the kind first")
    assert "cloud" not in text(p).lower(), (fy, "a 10-K names the cloud: read it for CLOUD first")

SEG_NAMES = {"Pharmaceuticals": "Pharmaceutical Products", "Proprietary Pharmaceuticals": "Proprietary Pharmaceutical Products",
             "Established Pharmaceuticals": "Established Pharmaceutical Products", "Nutritionals": "Nutritional Products",
             "Diagnostics": "Diagnostic Products", "Vascular": "Vascular Products"}


def segments(fy):
    """The segment note's net sales to external customers: every reportable segment row, Other, the total asserted."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = next(j for j, l in enumerate(lines) if l.startswith("Total Reportable Segments |"))
    h = max(j for j in range(k) if lines[j].startswith("Net Sales to External Customers"))
    out = []
    for j in range(h + 2, k):
        lab = re.sub(r"\s*\([a-z]\)$", "", lines[j].split("|")[0].strip())
        v, _ = row(p, re.escape(lines[j].split("|")[0].strip()), after=j)
        out.append([SEG_NAMES[lab], v[0], v[1]])
    tot, _ = row(p, r"Total Reportable Segments", after=k)
    other, _ = row(p, r"Other", after=k)
    ns, _ = row(p, r"Net Sales", after=k)
    assert abs(sum(o[1] for o in out) - tot[0]) <= 2 and abs(tot[0] + other[0] - ns[0]) <= 1, (fy, out, tot, other, ns)
    out.append(["Other", other[0], other[1]])
    return out


WHY = {
    "business": r"Abbott Laboratories is an Illinois corporation, incorporated in 1900\. Abbott['’]s\*? principal business is the "
                r"discovery, development, manufacture, and sale of a broad and diversified line of health care products\.",
    "patent": r"The expiration or loss of patent protection and licenses may affect Abbott['’]s future revenues and operating income\.",
}
GENERIC = {fy: r"Abbott faces increasing competition from lower-cost generic products\." for fy in (2009, 2010, 2011)}
DIVQ = {2009: (r"Quarterly dividends of \$\.40 and \$\.36 per share were declared on common shares in 2009 and 2008, respectively\.", 0.40),
        2010: (r"Quarterly dividends of \$\.44 and \$\.40 per share were declared on common shares in 2010 and 2009, respectively\.", 0.44),
        2011: (r"Quarterly dividends of \$\.48 and \$\.44 per share were declared on common shares in 2011 and 2010, respectively\.", 0.48),
        2012: (r"The \$1\.67 dividend for 2012 reflects a quarterly dividend of \$\.14 per share in the fourth quarter of 2012, which "
               r"contemplated the impact of the separation of AbbVie\.", 0.14)}

# the earlier years each vintage carries (Item 6 gives five years; the history starts with 2007): the base's FY2008 vintage
V08 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY08")


def vintage(fy):
    p = P10K[fy]
    eps, rev, shares = dict(V08["eps_normalized"]), dict(V08["revenue_usd_b"]), dict(V08["diluted_shares_m"])
    eps_src, rev_src, sh_src = dict(V08["eps_sources"]), dict(V08["revenue_sources"]), dict(V08["shares_sources"])
    gaap = dict(V08["eps_gaap"])
    for f in sorted(SEL):                     # each year from the latest filing that reports it (Item 6)
        if f > fy:
            continue
        h, s, e = SEL[f]
        for j, y in enumerate(h):
            gaap[str(y)] = e[j]
            if y >= 2007:
                eps[str(y)], rev[str(y)] = e[j], round(s[j] / 1000, 3)
                eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
    for f in range(2009, fy + 1):             # diluted shares from the statements of earnings (three years each)
        for j in range(3):
            if f - j >= 2007:
                shares[str(f - j)] = round(STMT[f]["shares"][j] / 1000, 3)
                sh_src[str(f - j)] = TENK_ID[f]
    srt = lambda d: {y: d[y] for y in sorted(d, key=int)}
    st, (us_all, co_all), cf = STMT[fy], GEO[fy], CASH[fy]
    why = [f"'{sentence(p, WHY['business'])}' (FY{fy} 10-K)", f"'{sentence(p, WHY['patent'])}' (FY{fy} 10-K)"]
    if fy in GENERIC:
        why.append(f"'{sentence(p, GENERIC[fy])}' (FY{fy} 10-K)")
    divq = sentence(p, DIVQ[fy][0])
    q_rate = DIVQ[fy][1]
    groups = [[n, round(v / 1000, 3), pct(v, v0)] for n, v, v0 in segments(fy)]
    groups.sort(key=lambda g: -g[1])
    return {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values()}, key=lambda s: int(s[2:])),
        "company": "Abbott Laboratories", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "diversified health care: pharmaceuticals, nutritionals, diagnostics and vascular devices",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in srt(gaap)},
        "eps_gaap": srt(gaap),
        "eps_normalized": srt(eps), "eps_sources": srt(eps_src),
        "revenue_usd_b": srt(rev), "revenue_sources": srt(rev_src), "revenue_label": "net sales",
        "diluted_shares_m": srt(shares), "shares_sources": srt(sh_src),
        "shares_note": "average shares plus dilutive stock options and awards, millions (each 10-K's statement of earnings)",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["sales"][0] * 100, 2),
        "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} earnings before taxes ${st['pretax'][0] / 1000:,.0f}M / net sales "
                                       f"${st['sales'][0] / 1000:,.0f}M (FY{fy} 10-K)"),
        "prev_fy_gross_margin": round((st["sales"][0] - st["cos"][0]) / st["sales"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["sales"][0], st["sales"][1]),
        "prev_fy_us_pct": pct(us_all[0], us_all[1]),
        "prev_fy_intl_pct": pct(co_all[0] - us_all[0], co_all[1] - us_all[1]),
        "tax_rate": round(cf["tax"] / (st["pretax"][0] / 1000), 4),
        "tax_note": f"FY{fy % 100:02d} taxes on earnings ${cf['tax']:,.0f}M / pre-tax ${st['pretax'][0] / 1000:,.0f}M (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": (f"net cash from operating activities ${cf['ocf']:,.3f}M less acquisitions of property and equipment "
                     f"${-cf['capex']:,.3f}M"),
        "cash_b": round(cf["cash"] / 1000, 2), "cash_note": f"cash and cash equivalents ${cf['cash']:,.1f}M at December 31",
        "dividend_annual": round(q_rate * 4, 2),
        "dividend_note": f"${q_rate:.3f} quarterly, the latest rate the vintage states ('{divq}')",
        "cash_return_text": f"dividends ${q_rate:.3f} a quarter; purchases of common shares ${-cf['rep']:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} net sales to external customers by reportable segment, the rest as Other (FY{fy} 10-K, Note on segments)",
        "why": "; ".join(why),
    }


VINTAGES = {fy: vintage(fy) for fy in TENK}
for fy, v in VINTAGES.items():                # the history from 2007 (2006 still takes the years before it)
    assert list(v["eps_normalized"]) == [str(y) for y in range(2007, fy + 1)], (fy, v["eps_normalized"])
    assert list(v["diluted_shares_m"]) == list(v["eps_normalized"]) == list(v["revenue_usd_b"])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases: the Q4 2009 to Q3 2013 prints and their guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0001104659-10-003143", "AB28", "Q1 2010 print (mid-April)"),
    ("Q1 2010", "0001104659-10-020882", "AB29", "Q2 2010 print (mid-July)"),
    ("Q2 2010", "0001104659-10-038791", "AB30", "Q3 2010 print (mid-October)"),
    ("Q3 2010", "0001104659-10-052879", "AB31", "Q4 2010 print (late January)"),
    ("Q4 2010", "0001104659-11-003003", "AB32", "Q1 2011 print (mid-April)"),
    ("Q1 2011", "0001104659-11-021036", "AB33", "Q2 2011 print (mid-July)"),
    ("Q2 2011", "0001104659-11-039791", "AB34", "Q3 2011 print (mid-October)"),
    ("Q3 2011", "0001104659-11-056653", "AB35", "Q4 2011 print (late January)"),
    ("Q4 2011", "0001104659-12-003748", "AB36", "Q1 2012 print (mid-April)"),
    ("Q1 2012", "0001104659-12-026066", "AB37", "Q2 2012 print (mid-July)"),
    ("Q2 2012", "0001104659-12-049476", "AB38", "Q3 2012 print (mid-October)"),
    ("Q3 2012", "0001104659-12-069508", "AB39", "Q4 2012 print (late January)"),
    ("Q4 2012", "0001104659-13-004015", "AB40", "Q1 2013 print (mid-April)"),
    ("Q1 2013", "0001104659-13-030003", "AB41", "Q2 2013 print (mid-July)"),
    ("Q2 2013", "0001104659-13-054806", "AB42", "Q3 2013 print (mid-October)"),
    ("Q3 2013", "0001104659-13-075813", "AB43", "Q4 2013 print (late January)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Abbott {q} earnings release (8-K Item 2.02, Exhibit 99.1)", "")
        for q, acc, sid, _ in REL}

PRINTS, GUIDES = [], []
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def statement_block(p, nth):
    """The nth consolidated statement of earnings in a release: net sales, cost of products sold (from 2013 the line excluding
    amortization plus the amortization of intangible assets, which the earlier statements carried inside it: 'Intangible asset
    amortization is included in Cost of products sold in the consolidated statement of earnings.', FY2012 10-K), earnings before
    taxes, diluted EPS (from continuing operations where so labelled), the company's EPS excluding specified items, diluted shares."""
    s, i = row(p, r"Net Sales", nth)
    amort = None
    if has_row(p, r"Cost of products sold", after=i) and row(p, r"Cost of products sold", after=i)[1] < i + 4:
        cos, _ = row(p, r"Cost of products sold", after=i)
    else:
        cx, j = row(p, r"Cost of products sold, excluding amortization expense", after=i)
        am, k = row(p, r"Amortization of intangible assets", after=i)
        assert j == i + 1 and k == i + 2, (p, "the cost lines follow net sales")
        cos, amort = [a + b for a, b in zip(cx[:2], am[:2])], (cx[:2], am[:2])
    pre, j = row(p, r"Earnings (\([Ll]oss\) )?(from [Cc]ontinuing [Oo]perations )?[Bb]efore [Tt]axes", after=i)
    assert j < i + 16, (p, "earnings before taxes inside the statement")
    eps, j = row(p, r"Diluted Earnings (\([Ll]oss\) )?[Pp]er Common Share( from Continuing Operations)?", after=i)
    assert j < i + 22, (p, "EPS inside the statement")
    adj, _ = row(p, r"Diluted Earnings [Pp]er Common Share( from Continuing Operations)?,? Excluding Specified Items, as described below", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options and Awards", after=i)
    tax, _ = row(p, r"Taxes on [Ee]arnings( from [Cc]ontinuing [Oo]perations)?", after=i)
    return {"sales": s[:2], "cos": cos[:2], "pretax": pre[:2], "eps": eps[:2], "adj": adj[:2], "shares": sh[:2], "tax": tax[:2],
            "amort": amort}


def summary(p, nth=0):
    """The sales summary's company-wide figures: (total $M, U.S. $M, international $M, total reported %, total operational %,
    U.S. %, international reported %, layout). To the Q4 2010 release three rows (Total Sales, Total U.S. Sales, Total
    International Sales: sales | operational | foreign exchange | reported); from the Q1 2011 release one 'Total Sales' row
    (U.S. | Int'l | Total sales, then U.S. % | Int'l operational | Int'l reported | Total operational | Total reported)."""
    t, i = row(p, r"Total Sales", nth)
    hdr = text(p).split("\n")[i - 1]
    if len(t) == 4:   # the column order is read from the header (the Q4 2009 release: operational | exchange | reported; 2010:
                      # reported | exchange | operational)
        cols = [c.strip() for c in hdr.split("|")[2:]]
        assert sorted(cols) == ["Foreign Exchange", "Operational", "Reported"], (p, hdr)
        quote(p, hdr)
        rep, op = 1 + cols.index("Reported"), 1 + cols.index("Operational")
        us, _ = row(p, r"Total U\.S\. Sales", nth)
        it, _ = row(p, r"Total International Sales", nth)
        assert len(us) == 4 and len(it) == 4, (p, us, it)
        assert abs(t[rep] - t[1 + cols.index("Foreign Exchange")] - t[op]) <= 0.15, (p, "reported less exchange is operational")
        return t[0], us[0], it[0], t[rep], t[op], us[rep], it[rep], "A"
    assert len(t) == 8 and hdr.replace("'", "’") == "U.S. | Int’l | Total | U.S. | Operational | Reported | Operational | Reported", (p, t, hdr)
    quote(p, hdr)
    return t[2], t[0], t[1], t[7], t[6], t[3], t[5], "B"


BASE_PRINTS = {(pr["fy"], pr["q"]): pr for pr in BASE["prints"]}
DIV_RE = (r"((?:On|on) [A-Z][a-z]+\.? \d+, 20\d\d, the board of directors of Abbott (?:declared the company’s quarterly common dividend of|"
          r"increased the company’s quarterly common dividend to) (\d+(?:\.\d)? cents|\$0\.\d\d) per share)")
DIV_ANNOUNCE = r"(Today Abbott is announcing an increase in the company’s quarterly common dividend to (\$0\.\d\d) per share from \$0\.\d\d per share)"
divs_seen = []
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    fy, qn = int(q[-4:]), int(q[1])
    st = statement_block(p, 0)
    tot_m, us_m, it_m, tot_pct, lc, us_pct, it_pct, lay = summary(p, 0)
    if lay == "A":
        fxp = round(tot_pct - lc, 1)
        lc_note = f"the release's sales summary: total sales {tot_pct:+.1f}% reported, {lc:+.1f}% operational, foreign exchange {fxp:+.1f} points"
    else:
        fxp = None
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}% reported, {lc:+.1f}% operational (the "
                   f"exchange effect is the difference)")
    cont = fy >= 2013
    if cont:
        lc_note += "; both quarters from continuing operations (AbbVie discontinued from 2013-01-01, the year-ago quarter as the release restates it)"
    sales, cos, pre = st["sales"], st["cos"], st["pretax"]
    assert abs(tot_m - sales[0]) <= 1.0 and abs(us_m + it_m - tot_m) <= 1.0, (q, tot_m, us_m, it_m, sales)
    assert abs(pct(sales[0], sales[1]) - tot_pct) <= 0.15, (q, "the stated growth matches the statement")
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    raw = {"rev_m": round(sales[0], 3), "rev_prior_m": round(sales[1], 3), "cos_m": round(cos[0], 3), "cos_prior_m": round(cos[1], 3),
           "pretax_m": round(pre[0], 3), "pretax_prior_m": round(pre[1], 3), "diluted_shares_m": round(st["shares"][0], 3),
           "us_m": us_m, "us_stated_pct": us_pct, "intl_m": it_m, "intl_stated_pct": it_pct,
           "total_stated_pct": tot_pct, "fx_points": fxp, "lc_stated_pct": lc}
    if st["amort"]:
        (cx, am) = st["amort"]
        raw.update(cos_excl_amort_m=cx[0], cos_excl_amort_prior_m=cx[1], amort_m=am[0], amort_prior_m=am[1])
    nt = norm(text(p))
    dv = re.search(DIV_RE, nt)
    ann = re.search(DIV_ANNOUNCE, nt)
    assert dv, q
    quote(p, dv.group(1))
    rate = float(dv.group(2).split()[0]) / 100 if "cents" in dv.group(2) else float(dv.group(2)[1:])
    div_text = dv.group(1)
    if ann:                         # the Q3 2013 release: an increase announced with its record and payment dates
        quote(p, ann.group(1))
        pay = sentence(p, r"The change takes effect with the dividend that will be paid on Feb\. 15, 2014, to shareholders of record at "
                          r"the close of business on Jan\. 15, 2014\.")
        rate, div_text = float(ann.group(2)[1:]), f"{ann.group(1)}. {pay}"
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; public before the open of {pub}",
          "period_end": f"{fy}-{QEND[qn]}",
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": round((sales[0] / sales[1] - 1) * 100, 1),
          "us_pct": us_pct, "intl_pct": it_pct,
          "geo_note": (f"total U.S. sales ${us_m:,.0f}M {us_pct:+.1f}%, international ${it_m:,.0f}M {it_pct:+.1f}% "
                       f"(the release's sales summary, as stated{'; continuing operations' if cont else ''})"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "diluted_shares_m": round(st["shares"][0], 3),
          "lc_pct": lc, "lc_note": lc_note,
          "cash_return_text": f"'{div_text}'",
          "next_print": nxt,
          "eps_note": (f"GAAP diluted EPS{' from continuing operations' if cont else ''} ${st['eps'][0]:.2f} against "
                       f"${st['eps'][1]:.2f}; the company's EPS excluding specified items ${st['adj'][0]:.2f} against "
                       f"${st['adj'][1]:.2f} (shown only: it also removes recurring "
                       + ("intangible amortization, cost reduction and other costs" if cont else
                          "acquired in-process R&D, cost reduction and integration costs") + ")")}
    if st["amort"]:
        pr["cos_note"] = (f"cost of products sold is the line excluding amortization (${cx[0]:,.0f}M, year-ago ${cx[1]:,.0f}M) plus "
                          f"the amortization of intangible assets (${am[0]:,.0f}M, year-ago ${am[1]:,.0f}M), the definition of every "
                          f"earlier statement")
    # the year-ago column equals the year-ago release's own (to 2012; the 2013 releases restate it for discontinued operations)
    y0 = BASE_PRINTS.get((fy - 1, qn)) or next((x for x in PRINTS if (x["fy"], x["q"]) == (fy - 1, qn)), None)
    if y0 and not cont:
        assert abs(y0["raw"]["rev_m"] - raw["rev_prior_m"]) < 0.6 and abs(y0["raw"]["cos_m"] - raw["cos_prior_m"]) < 0.6 \
            and abs(y0["raw"]["pretax_m"] - raw["pretax_prior_m"]) <= 1.0, (q, "year-ago columns as first published", y0["raw"], raw)
        # (Q3 2011's earnings before taxes print $501M in its own release and $502M as the Q3 2012 release's year-ago column: rounding)
    if qn == 4:                              # the full year: the release's twelve-month statement and sales summary
        fs = statement_block(p, 1)
        ftot, fus, fit, ftp, flc, fusp, fitp, _ = summary(p, 1)
        assert abs(ftot - fs["sales"][0]) <= 1.0, q
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": fs["eps"][0],
            "revenue_usd_b": round(fs["sales"][0] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": round(fs["shares"][0], 3),
            "normalization_note": (f"FY{fy % 100:02d} ${fs['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's "
                                   f"${fs['adj'][0]:.2f} excluding specified items also removes recurring items: shown only)"),
            "pretax_margin": round(fs["pretax"][0] / fs["sales"][0] * 100, 2),
            "pretax_margin_note": (f"FY{fy % 100:02d} earnings before taxes ${fs['pretax'][0]:,.0f}M / net sales "
                                   f"${fs['sales'][0]:,.0f}M ({q} release)"),
            "gross_margin": round((fs["sales"][0] - fs["cos"][0]) / fs["sales"][0] * 100, 2),
            "sales_growth": pct(fs["sales"][0], fs["sales"][1]),
            "us_pct": fusp, "intl_pct": fitp,
            "tax_rate": round(fs["tax"][0] / fs["pretax"][0], 4),
            "tax_note": f"FY{fy % 100:02d} taxes on earnings ${fs['tax'][0]:,.0f}M / pre-tax ${fs['pretax'][0]:,.0f}M"}
        s10 = STMT[fy]                       # the 10-K that follows must report the same year
        assert abs(s10["sales"][0] / 1000 - fs["sales"][0]) < 0.6 and abs(s10["pretax"][0] / 1000 - fs["pretax"][0]) < 0.6 \
            and SEL[fy][2][0] == fs["eps"][0] and abs(s10["shares"][0] / 1000 - fs["shares"][0]) < 0.6, (q, "Q4 release vs 10-K")
        pr["_adj_fy"] = fs["adj"][0]
    divs_seen.append((pr, rate, div_text))
    PRINTS.append(pr)

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: sales summary (total U.S. sales {r['us_stated_pct']:+.1f}%, international {r['intl_stated_pct']:+.1f}%, "
        f"operational growth {r['lc_stated_pct']:+.1f}%), consolidated statement of earnings (net sales ${r['rev_m']:,.1f}M vs "
        f"${r['rev_prior_m']:,.1f}M, cost of products sold, earnings before taxes ${r['pretax_m']:,.1f}M, GAAP diluted EPS "
        f"${pr['eps_q']:.2f}), the declared dividend")

# ── the one-off tests of 2009-2012 (per share, after tax, on the specified items each Q4 release lists for the year): every year
#    passes the AAPL FY2002 test (reported EPS at least half the EPS without the listed items) and its mirror (listed benefits under
#    the income without them) ──
OFF = {  # year: (release, footnote regex, indices of the listed benefits among the per-share amounts)
    2009: ("Q4 2009", r"2009 Net Earnings Excluding Specified Items excludes an after-tax gain of \$505 million, or \$0\.32 per share, "
                      r"relating to the derecognition of a contingent liability .*? primarily for cost reduction initiatives and costs "
                      r"associated with a delayed product launch\.", (0, 1)),
    2010: ("Q4 2010", r"2010 Net Earnings Excluding Specified Items excludes after-tax charges of \$1\.035 billion, or \$0\.67 per share, "
                      r".*? for impairment of the intangible asset related to sibutramine\.", ()),
    2011: ("Q4 2011", r"2011 Net Earnings Excluding Specified Items excludes after-tax charges of \$1\.454 billion, or \$0\.92 per share, "
                      r".*? resolution of prior years’ international and U\.S\. tax positions for \$580 million, or \$0\.37 per share\.", (8,)),
    2012: ("Q4 2012", r"2012 Net Earnings Excluding Specified Items excludes after-tax charges of \$858 million, or \$0\.54 per share, "
                      r"for loss on extinguishment of debt, \$573 million, .*? resolution of a prior year’s tax positions for \$408 "
                      r"million, or \$0\.26 per share\.", (7,)),
}
ONE_OFF = {}
for y, (q, rx, ben) in OFF.items():
    s_ = sentence(PREL[q], rx)
    v = [float(x) for x in re.findall(r"or \$(\d\.\d\d) per share", s_)]
    b = round(sum(v[i] for i in ben), 2)
    c = round(sum(v) - b, 2)
    pr = next(x for x in PRINTS if x["quarter"] == q)
    gaap, adj = pr["fy_actual"]["eps_normalized"], pr.pop("_adj_fy")
    assert round(gaap + c - b, 2) == adj, (y, gaap, c, b, adj)
    assert gaap >= adj / 2 and b < gaap - b + c, (y, "a distorted year: decide first")
    ONE_OFF[y] = (gaap, adj, c, b)
for pr in PRINTS:
    pr.pop("_adj_fy", None)


def oneoff_text(y):
    g, a, c, b = ONE_OFF[y]
    return (f"{y} ${g:.2f} against the company's ${a:.2f}: listed charges ${c:.2f}" + (f" and benefits ${b:.2f}" if b else "")
            + " a share")


for fy, v in VINTAGES.items():
    v.update(pe_window_start="2007-01-01", eps_first_excluded=copy.deepcopy(V08["eps_first_excluded"]))
    v["normalization"] = (
        "diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (Item 6); the company's "
        "EPS 'excluding specified items' also removes acquired in-process R&D, cost reduction initiatives and acquisition "
        "integration costs, which recur in Abbott's statements year after year, so it is shown only (the PFE, BMY and LLY rule); "
        "2006 fails the one-off test (no figure excluding only one-offs), so the history starts with 2007; 2007-2008 pass it "
        "($2.31 and $3.03 against the company's $2.84 and $3.32), and so do "
        + "; ".join(oneoff_text(y) for y in range(2009, fy + 1))
        + " (each reported EPS over half the year's EPS without the listed items, each year's listed benefits under its income "
          "without them)")
SOURCES["AB28"]["supports"] += "; the 2009 specified items, after tax and per share: the one-off test"
for y, q in ((2010, "AB32"), (2011, "AB36"), (2012, "AB40")):
    SOURCES[q]["supports"] += f"; the {y} specified items, after tax and per share: the one-off test"

# ── guides: the fiscal-year GAAP EPS range ('projected earnings per share under GAAP'), the ongoing range excluding specified
#    items (shown only) ──
GP = r"projected earnings per share (?:from continuing operations )?under Generally Accepted Accounting Principles \(GAAP\) would be "
G = [  # (doc, fy, GAAP regex, ongoing regex, the ongoing range's group in it)
    ("Q4 2009", 2010, r"Including these specified items, " + GP + r"\$3\.92 to \$3\.97 for the full-year 2010\.",
     r"Abbott is issuing ongoing earnings-per-share guidance for the full-year 2010 of \$(4\.20) to \$(4\.25), excluding specified items\."),
    ("Q1 2010", 2010, r"Including these specified items, " + GP + r"\$3\.79 to \$3\.84 for the full-year 2010\.",
     r"Abbott is updating ongoing earnings-per-share guidance for the full-year 2010 to \$(4\.13) to \$(4\.18), excluding specified items\."),
    ("Q2 2010", 2010, r"Including these specified items, " + GP + r"\$3\.58 to \$3\.63 for the full-year 2010\.",
     r"Abbott is confirming previously issued earnings-per-share guidance for the full-year 2010 of \$(4\.13) to \$(4\.18), excluding specified items\."),
    ("Q3 2010", 2010, r"Including these specified items, " + GP + r"\$2\.92 to \$2\.94 for the full-year 2010\.",
     r"As a result, Abbott’s ongoing earnings-per-share guidance for full-year 2010 is now \$(4\.16) to \$(4\.18), excluding specified items\."),
    ("Q4 2010", 2011, r"Including these specified items, " + GP + r"\$3\.76 to \$3\.86 for the full-year 2011\.",
     r"Abbott is issuing ongoing earnings-per-share guidance for the full-year 2011 of \$(4\.54) to \$(4\.64)\."),
    ("Q1 2011", 2011, r"Including these specified items, " + GP + r"\$3\.70 to \$3\.80 for the full-year 2011\.",
     r"Abbott is confirming ongoing earnings-per-share guidance for the full-year 2011 of \$(4\.54) to \$(4\.64)\."),
    ("Q2 2011", 2011, r"Including these specified items, " + GP + r"\$3\.98 to \$4\.08 for the full-year 2011\.",
     r"As a result, the new guidance range for full-year 2011 ongoing earnings per share is \$(4\.58) to \$(4\.68), confirming "
     r"Abbott’s outlook for double-digit growth at the midpoint of the range\."),
    ("Q3 2011", 2011, r"Including these specified items, " + GP + r"\$3\.10 to \$3\.12 for the full-year 2011\.",
     r"Abbott’s ongoing earnings-per-share guidance for full-year 2011 is \$(4\.64) to \$(4\.66), excluding specified items, "
     r"reflecting 11\.5 percent growth at the midpoint\."),
    ("Q4 2011", 2012, r"Including these specified items, " + GP + r"\$4\.60 to \$4\.70 for the full-year 2012\.",
     r"Abbott is issuing ongoing earnings-per-share guidance for the full-year 2012 of \$(4\.95) to \$(5\.05), reflecting another year of strong performance\."),
    ("Q1 2012", 2012, r"Including these specified items, " + GP + r"\$4\.48 to \$4\.58 for the full-year 2012\.",
     r"Abbott is raising its ongoing earnings-per-share guidance for the full-year 2012 to \$(5\.00) to \$(5\.10) from \$4\.95 to \$5\.05, "
     r"reflecting another year of expected strong performance\."),
    ("Q2 2012", 2012, r"Including these specified items, " + GP + r"\$4\.29 to \$4\.39 for the full-year 2012\.",
     r"Abbott is confirming its ongoing earnings-per-share guidance for the full-year 2012 of \$(5\.00) to \$(5\.10), reflecting another year of expected strong performance\."),
    ("Q3 2012", 2012, r"Including these net specified items, " + GP + r"\$3\.83 to \$3\.85 for the full-year 2012\.",
     r"Abbott is narrowing its ongoing earnings-per-share guidance for the full-year 2012 to \$(5\.06) to \$(5\.08) from \$5\.00 to \$5\.10, "
     r"reflecting another year of strong performance\."),
    ("Q4 2012", 2013, r"Including these net specified items, " + GP + r"\$1\.39 to \$1\.45 for the full-year 2013\.",
     r"Abbott is issuing ongoing earnings-per-share guidance for the full-year 2013 of \$(1\.98) to \$(2\.04)\."),
    ("Q1 2013", 2013, r"Including these net specified items, " + GP + r"\$1\.39 to \$1\.45 for the full-year 2013\.",
     r"Abbott is confirming ongoing earnings-per-share guidance for the full-year 2013 of \$(1\.98) to \$(2\.04)\."),
    ("Q2 2013", 2013, r"Including these net specified items, " + GP + r"\$1\.39 to \$1\.45 for the full year 2013\.",
     r"Abbott is confirming ongoing earnings-per-share guidance for the full year 2013 of \$(1\.98) to \$(2\.04)\."),
    ("Q3 2013", 2013, r"Including these net specified items, " + GP + r"\$1\.46 to \$1\.52 for the full year 2013\.",
     r"Abbott is confirming its full-year 2013 ongoing earnings-per-share guidance range of \$(1\.98) to \$(2\.04), reflecting double-digit growth\."),
]
# a GAAP range stated as leaving out costs not yet quantified (used as published, the charges in as they are; the note keeps it)
LEAVES_OUT = {"Q4 2009": r"This forecast excludes integration costs associated with the Solvay Pharmaceuticals acquisition, which will be quantified at a later date\.",
              "Q1 2010": r"This forecast excludes additional integration costs associated with the Solvay Pharmaceuticals acquisition that may occur, to be specified at a later date\.",
              "Q2 2010": r"As previously indicated, this forecast excludes additional integration costs associated with the Solvay Pharmaceuticals acquisition that are expected to be quantified in the third quarter\.",
              "Q4 2011": r"This forecast of specified items excludes one-time costs related to the planned separation of Abbott into two companies, which will be quantified at a later date\.",
              "Q1 2012": r"This forecast of specified items excludes additional future one-time separation and bond refinancing costs related to the planned separation of Abbott into two companies, which will be quantified at a later date\.",
              "Q2 2012": r"The forecast of specified items does not include bond refinancing costs related to the planned separation, which will be quantified at a later date\."}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
for doc, gfy, rg, ra in G:
    p = PREL[doc]
    pub, _ = dated(ACC[doc])
    g = {"fy": gfy, "published": pub, "source": SID[doc], "doc": f"{doc} release"}
    s_ = sentence(p, rg)
    v = [float(x) for x in re.findall(r"\$(\d\.\d\d)", s_)]
    g["eps_guide"], g["eps_quote"] = [v[0], v[1]], s_
    m = re.search(ra, norm(text(p)))
    assert m, (doc, ra)
    g["eps_adj"], g["eps_adj_quote"] = [float(m.group(1)), float(m.group(2))], quote(p, m.group(0))
    if gfy >= 2013:
        g["adj_why"] = "from 2013 it also removes intangible amortization, besides cost reduction and other costs, which recur"
    if doc in LEAVES_OUT:
        g["gaap_basis_note"] = (f"'{sentence(p, LEAVES_OUT[doc])}' (the GAAP range used as published, the charges it names in "
                                f"or out as it states them)")
    GUIDES.append(g)
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] += (f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, excluding specified items "
                      f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}")

# ── dividends: the quarterly rate each release states as declared, a rate first stated in a release counting from it; the Q3
#    2013 release announces an increase with its record and payment dates, read as the declared rate (decided here) ──
DIVS = []
last = BASE["dividends"][-1]["quarterly"]
for pr, rate, txt in divs_seen:
    if rate != last:
        DIVS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate,
                     "note": f"${rate:.3f} quarterly ('{txt}', {pr['quarter']} release)"})
        last = rate

# ── the AbbVie distribution (Yahoo books it as a 10000:4798 split on 2013-01-02, AbbVie's first trading day) ──
DIST_ACC = "0001104659-12-080568"
PD = source("AB44", DIST_ACC, "eightk", "EX-99.1__*.rows.txt",
            "Abbott 8-K of 2012-11-28 (Item 8.01, Exhibit 99.1: the board approves the separation of AbbVie and declares the special "
            "dividend distribution)", "the AbbVie distribution: one AbbVie share for every Abbott share, record date 2012-12-12, "
            "paid 2013-01-01; Abbott's businesses after it")
D1 = sentence(PD, r"For every 1 share of Abbott common shares held, Abbott shareholders will receive 1 share of AbbVie common stock\.")
D2 = sentence(PD, r"The special dividend distribution is expected to be paid on Jan\. 1, 2013, to Abbott shareholders of record as of "
                  r"the close of business on Dec\. 12, 2012\.")
D3 = sentence(PD, r"AbbVie common stock is expected to begin trading on Jan\. 2, 2013, on the New York Stock Exchange \(NYSE\) under "
                  r"the ticker symbol ABBV\.")
AFTER = sentence(PD, r"Abbott will be one of the largest science-based healthcare companies with diversified market-leading offerings "
                     r"in diagnostics, medical devices, nutritionals and branded generic pharmaceuticals — all aligned with favorable "
                     r"healthcare trends\.")
fac = [v["numerator"] / v["denominator"] for k, v in _c["events"]["splits"].items()
       if dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() == "2013-01-02"]
assert len(fac) == 1 and round(fac[0], 4) == 2.0842, fac
DISTRIBUTIONS = [{"effective": "2013-01-02", "yahoo_factor": 2.0842, "source": "AB44", "kind": "spin-off",
                  "business_line_after": "diversified health care: nutritionals, diagnostics, medical devices and branded generic pharmaceuticals",
                  "business_after_quote": AFTER,
                  "note": (f"the separation of AbbVie Inc. (the research-based pharmaceuticals business): '{D1}' '{D2}' '{D3}' "
                           f"(8-K of 2012-11-28); Yahoo books it as a 10000:4798 split on 2013-01-02, the first trading day without "
                           f"AbbVie; it is not a split, so its factor is undone for the days before it and prices stay as traded (the "
                           f"window's days before it with AbbVie, the Hospira, SO Mirant, OKE ONE Gas, WMB WPX and EXC Constellation "
                           f"reading); per-share facts are not restated, and the history keeps AbbVie until a filing restates it")}]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Assemble: every earlier fact unchanged, appended in publication order
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
F["_doc_2010_2013"] = (
    "2010-2013 appended by retro/generators/abt/gen_abt_1013.py from the filings accepted 2010-01-01 to 2013-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-21); every earlier fact unchanged "
    "(asserted). Vintages: the FY2009-FY2012 10-Ks, each year from the latest filing that reports it, the history from 2007 (2006 "
    "still takes the years before it; 2009-2012 pass the one-off test). Prints: the Q4 2009 to Q3 2013 releases, every one accepted "
    "before the open; from the Q1 2011 release the sales summary is one 'Total Sales' row (U.S., international operational and "
    "reported, total operational and reported), so 'fx_points' is None and the operational growth is as stated; from the Q1 2013 "
    "release both quarters are from continuing operations (AbbVie discontinued, the year-ago quarter as the release restates it), "
    "and cost of products sold is the line excluding amortization plus the amortization of intangible assets ('cos_excl_amort_m', "
    "'amort_m'). Guides: GAAP EPS ranges (the current-FY EPS) and the ongoing ranges (shown only). Dividends: the first filing that "
    "states each quarterly rate. Distributions: the AbbVie separation (2013-01-02), prices as traded.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += [VINTAGES[fy] for fy in sorted(VINTAGES)]
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVS
F["distributions"] += DISTRIBUTIONS
for k in ("rule_t", "events", "company_names", "splits", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends", "distributions"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert all(x["published"] >= "2010-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
order = ["_doc_2008_2009", "_doc_2010_2013"] + [k for k in BASE0 if k != "_doc_2008_2009"]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_abt_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("ABT.json reproduced byte for byte" if same else "ABT.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVS)} dividends, +{len(DISTRIBUTIONS)} distribution; {sum(len(v) for v in CHECKLIST.values())} quoted strings")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["lc_pct"], pr["us_pct"], pr["intl_pct"], pr["gross_margin_bp"],
          pr["pretax_margin_bp"], pr["eps_q"], pr["eps_q_prior"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in F["history_vintages"][len(BASE0["history_vintages"]):]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for d in DIVS:
    print(d["published"], d["quarterly"])
