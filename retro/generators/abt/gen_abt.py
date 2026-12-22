#!/usr/bin/env python3
"""
Generate retro/facts/ABT.json (Abbott Laboratories, NYSE: ABT, CIK 1800) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/abt/gen_abt.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1800 DIR
    python3 retro/tools/edgar.py fetch 1800 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1800 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
Every figure is read from its own row (a release's sales summary and consolidated statement of earnings, a 10-K's selected
financial data, statement of earnings, geographic and segment notes; the FY1998 and FY1999 annual reports are plain text),
every rate is computed, every quoted sentence is asserted present in its own filing, and DIR/checklist_abt.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after
16:00 ET, the next trading day (ABT's own price series); before 2003 EDGAR gives the filing date only. --check compares the
output with the committed fact sheet. The later ranges append to this sheet (gen_abt_1013.py and on), so keep it byte-stable.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "ABT.json")
ET = ZoneInfo("America/New_York")
CIK = "1800"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("ABT")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only (filings before 2003)
        return day, f"filed {day} (EDGAR gives the filing date only)"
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
    if not re.search(r"\.(htm|txt)$", doc):
        doc = f"{acc}.txt"           # a plain-text annual report: the full submission
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 0. The 10-Ks read: FY1998-FY2008 (rule T for 1997-2006, the history vintages FY2006-FY2008, the Hospira distribution)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (accession, file pattern); the FY1998 and FY1999 annual reports are plain-text Exhibit 13s
    1998: ("0001047469-99-008952", "EX-13__6"), 1999: ("0000912057-00-011377", "EX-13__4"),
    2000: ("0000912057-01-006039", "10-K__*.rows.txt"), 2001: ("0000912057-02-007043", "10-K405__*.rows.txt"),
    2002: ("0001047469-03-006107", "10-K__*.rows.txt"), 2003: ("0001047469-04-005498", "10-K__*.rows.txt"),
    2004: ("0001047469-05-005185", "10-K__*.rows.txt"), 2005: ("0001047469-06-002258", "10-K__*.rows.txt"),
    2006: ("0001104659-07-013496", "10-K__*.rows.txt"), 2007: ("0001047469-08-001480", "10-K__*.rows.txt"),
    2008: ("0001047469-09-001642", "10-K__*.rows.txt")}
TENK_ID = {fy: f"AB{i + 1}" for i, fy in enumerate(sorted(TENK))}       # AB1 (FY1998) .. AB11 (FY2008)
P10K = {}
for fy, (acc, pat) in TENK.items():
    form = "10-K405" if fy == 2001 else "10-K"
    sup = {2004: "the Hospira spin-off (Note 8, the special dividend distribution); rule T: geographic note, statement of earnings",
           2005: "the latest filing reporting 2001 from continuing operations (Item 6, Hospira discontinued); rule T: geographic "
                 "note, statement of earnings"}.get(fy, "rule T: geographic note (net sales by country), statement of earnings"
                                                     if fy <= 2005 else "")
    if fy >= 2006:
        sup = ("history vintage: selected financial data (Item 6), statement of earnings, statement of cash flows, segment and "
               "geographic notes, Items 1 and 1A" + ("; rule T: geographic note, statement of earnings" if fy == 2006 else ""))
    if fy == 2002:
        sup += "; the 2001 and 2002 nonrecurring charges (MD&A)"
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat,
                      f"Abbott Laboratories FY{fy} {form}" + (" (Exhibit 13, the annual report)" if fy <= 1999 else ""), sup)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. Rule T: fiscal 1997-2006, each change from the latest 10-K published by the first built date (2008-01-04) that reports
#    both years: the FY(Y+1) 10-K, the FY2006 10-K for 2006. Net sales, cost of products sold and earnings before taxes
#    (from continuing operations from the FY2004 10-K, Hospira discontinued); U.S. net sales from the geographic note ('Net
#    Sales to External Customers', by the country that sold the product), international the consolidated total less it.
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def plain(fy, label):
    """A plain-text annual report's statement line: the label, dot leaders, three figures (newest first)."""
    p = P10K[fy]
    m = re.search(r"\n( *" + label + r"[ .]+\$?\s*([\d,]+)\s+\$?\s*([\d,]+)\s+\$?\s*([\d,]+))", text(p))
    assert m, (fy, label)
    quote(p, m.group(1).strip())
    return [num(m.group(k)) for k in (2, 3, 4)]


def plain_geo(fy):
    p = P10K[fy]
    us = re.search(r"\n(United States[ .]+\$ ?([\d,]+)\s+\$ ?([\d,]+)\s+\$ ?([\d,]+))", text(p))
    co = re.search(r"\n(Consolidated[ .]+\$ ?([\d,]+)\s+\$ ?([\d,]+)\s+\$ ?([\d,]+))", text(p))
    assert us and co, fy
    quote(p, us.group(1))
    quote(p, co.group(1))
    return [num(us.group(k)) for k in (2, 3, 4)], [num(co.group(k)) for k in (2, 3, 4)]


STMT = {}   # fiscal year of the 10-K -> its statement of earnings (newest first, $ thousands)
GEO = {}    # fiscal year of the 10-K -> (U.S., consolidated) net sales to external customers ($ millions)
for fy in range(1998, 2009):
    p = P10K[fy]
    if fy <= 1999:
        STMT[fy] = {"sales": plain(fy, "Net Sales"), "cos": plain(fy, "Cost of products sold"),
                    "pretax": plain(fy, "Earnings Before Taxes")}
        GEO[fy] = plain_geo(fy)
        continue
    s, i = row(p, r"Net Sales")
    cos, _ = row(p, r"Cost of products sold", after=i)
    pre, _ = row(p, r"Earnings (from Continuing Operations )?Before Taxes", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options( and Awards)?", after=i)
    STMT[fy] = {"sales": s, "cos": cos, "pretax": pre, "shares": sh}
    lines = text(p).split("\n")
    g = [k for k, l in enumerate(lines) if l.startswith("Net Sales to External Customers")][-1]
    us, _ = row(p, r"United States", after=g)
    co, _ = row(p, r"Consolidated", after=g)
    GEO[fy] = (us[:3], co[:3])
    for v in STMT[fy].values():
        assert len(v) == 3, (fy, STMT[fy])
for fy in range(1998, 2009):
    assert all(abs(c - s / 1000) < 1.0 for c, s in zip(GEO[fy][1], STMT[fy]["sales"])), (fy, "geography adds to net sales")

RT = {}
for y in range(1997, 2007):
    fy = min(y + 1, 2006)
    i = 0 if fy == y else 1                # column of year y (newest first); y-1 is the next column
    s, (us, co) = STMT[fy], GEO[fy]
    two = lambda v: [v[i + 1], v[i]]
    RT[str(y)] = {"source": TENK_ID[fy], "us_m": two(us), "total_m": two(co),
                  "sales_m": [round(x / 1000, 3) for x in two(s["sales"])],
                  "cost_of_sales_m": [round(x / 1000, 3) for x in two(s["cos"])],
                  "pretax_m": [round(x / 1000, 3) for x in two(s["pretax"])]}


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {"_doc": ("Rule T over fiscal 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change "
                   "from the latest 10-K published by then that reports both years (the FY(Y+1) 10-K, the FY2006 10-K for 2006). "
                   "U.S. and international: the geographic note's net sales to external customers (by the country that sold the "
                   "product; international is the consolidated total less the United States); net sales, cost of products sold "
                   "and earnings before taxes from the statements of earnings ($ millions). The gross margin is net sales less "
                   "cost of products sold over net sales; the pre-tax margin is earnings before taxes over net sales. Seams stay "
                   "in, as published: the FY1999 annual report restates 1997-1998 for its poolings; from the FY2004 10-K the "
                   "statements are continuing operations (Hospira, spun off on 2004-04-30, discontinued), so the 2003 change is "
                   "without Hospira and the 2002 change with it; 2001's acquired in-process R&D ($1,330M) and 2006's ($2,014M) "
                   "are in the pre-tax margins. Thresholds: XBULL the best value, BULL the median, BASE the worst, BEAR one "
                   "median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp.")}
for k, unit in (("us", 1), ("intl", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RT.items()}
    v = sorted(vals.values())
    n = len(v)
    med = (v[n // 2 - 1] + v[n // 2]) / 2
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    th = {"BEAR": rnd(v[0] + (v[0] - med)), "BASE": rnd(v[0]), "BULL": rnd(med), "XBULL": rnd(v[-1])}
    keys = {"us": ("us_m", "total_m"), "intl": ("us_m", "total_m"), "sales": ("sales_m",),
            "gross_margin": ("sales_m", "cost_of_sales_m"), "pretax_margin": ("sales_m", "pretax_m")}[k]
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals,
                 "raw": {y: {"source": r["source"], **{kk: r[kk] for kk in keys}} for y, r in RT.items()},
                 "thresholds": th}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. History vintages: the FY2006, FY2007 and FY2008 10-Ks; each year from the latest filing that reports it.
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def selected(fy):
    """Item 6, selected financial data (five years, newest first): net sales and diluted EPS from continuing operations."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = next(j for j, l in enumerate(lines) if re.match(r"ITEM 6\. SELECTED FINANCIAL DATA", l))
    hdr = [int(x) for x in re.findall(r"\b((?:19|20)\d\d)\b", next(l for l in lines[k:k + 6] if re.match(r"(19|20)\d\d \|", l)))]
    sales, _ = row(p, r"Net sales( \(a\))?", after=k)
    eps, _ = row(p, r"Diluted earnings per common share( from continuing operations)?", after=k)
    if fy >= 2004:
        eps, _ = row(p, r"Diluted earnings per common share from continuing operations", after=k)
    return hdr, sales[:5], eps[:5]


SEL = {fy: selected(fy) for fy in (2004, 2005, 2006, 2007, 2008)}
for fy, (h, s, e) in SEL.items():
    assert h == list(range(fy, fy - 5, -1)) and len(s) == 5 and len(e) == 5, (fy, h, s, e)

CASH = {}
for fy in (2006, 2007, 2008):
    p = P10K[fy]
    ocf, i = row(p, r"Net Cash From Operating Activities( of Continuing Operations)?")
    capex, _ = row(p, r"Acquisitions of property and equipment", after=i)
    rep, _ = row(p, r"Purchases of common shares", after=i)
    cash, _ = row(p, r"Cash and Cash Equivalents, End of Year", after=i)
    tax, _ = row(p, r"Taxes on Earnings( from Continuing Operations)?")
    CASH[fy] = {"ocf": ocf[0] / 1000, "capex": capex[0] / 1000, "rep": rep[0] / 1000, "cash": cash[0] / 1000, "tax": tax[0] / 1000}


def segments(fy):
    p = P10K[fy]
    lines = text(p).split("\n")
    k = next(j for j, l in enumerate(lines) if l.startswith("Total Reportable Segments |"))
    out = []
    for lab, name in (("Pharmaceuticals", "Pharmaceutical Products"), ("Nutritionals", "Nutritional Products"),
                      ("Diagnostics", "Diagnostic Products"), ("Vascular", "Vascular Products")):
        v, _ = row(p, lab + r"(\s*\([a-z]\))*", after=k - 6)
        out.append([name, v[0], v[1]])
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
GENERIC = {2007: r"Abbott faces increasing competition from lower-cost generic products\.",
           2008: r"Abbott faces increasing competition from lower-cost generic products\."}

# the one-off tests (the AAPL FY2002 test and its mirror) on the years of the history, per share and after tax, on the items the
# filings list (the PFE reading): 2001 and 2006 fail it; 2002-2005, 2007 and 2008 pass
P_Q406 = None   # set below (the Q4 2006 release lists 2006's specified items)


def vintage(fy):
    p = P10K[fy]
    eps, rev, shares, eps_src, rev_src, sh_src = {}, {}, {}, {}, {}, {}
    for f in sorted(SEL):                     # each year from the latest filing that reports it (Item 6)
        if f > fy:
            continue
        h, s, e = SEL[f]
        for j, y in enumerate(h):
            eps[str(y)], rev[str(y)] = e[j], round(s[j] / 1000, 3)
            eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
    for f in range(2004, fy + 1):             # diluted shares from the statements of earnings (three years each)
        for j in range(3):
            shares[str(f - j)] = round(STMT[f]["shares"][j] / 1000, 3)
            sh_src[str(f - j)] = TENK_ID[f]
    st = STMT[fy]
    keep = [y for y in eps if int(y) >= (2002 if fy == 2006 else 2007)]
    gaap = {y: eps[y] for y in sorted(eps, key=int)}
    sel = lambda d: {y: d[y] for y in sorted(d, key=int) if y in keep}
    us_all, co_all = GEO[fy]
    cf = CASH[fy]
    why = [f"'{sentence(p, WHY['business'])}' (FY{fy} 10-K)", f"'{sentence(p, WHY['patent'])}' (FY{fy} 10-K)"]
    if fy in GENERIC:
        why.append(f"'{sentence(p, GENERIC[fy])}' (FY{fy} 10-K)")
    div = {2006: r"Quarterly dividends of \$\.295 and \$\.275 per share were declared on common shares in 2006 and 2005, respectively\.",
           2007: r"Quarterly dividends of \$\.325 and \$\.295 per share were declared on common shares in 2007 and 2006, respectively\.",
           2008: r"Quarterly dividends of \$\.36 and \$\.325 per share were declared on common shares in 2008 and 2007, respectively\."}[fy]
    divq = sentence(p, div)
    q_rate = {2006: 0.295, 2007: 0.325, 2008: 0.36}[fy]
    assert "cyclical" not in text(p).lower(), (fy, "a 10-K calls the business cyclical: decide the kind first")
    groups = [[n, round(v / 1000, 3), pct(v, v0)] for n, v, v0 in segments(fy)]
    groups.sort(key=lambda g: -g[1])
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values()}, key=lambda s: int(s[2:])),
        "company": "Abbott Laboratories", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "diversified health care: pharmaceuticals, nutritionals, diagnostics and vascular devices",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_gaap": gaap,
        "eps_normalized": {y: e for y, e in sel(eps).items() if y != "2006"},
        "eps_sources": {y: e for y, e in sel(eps_src).items() if y != "2006"},
        "revenue_usd_b": sel(rev), "revenue_sources": sel(rev_src), "revenue_label": "net sales",
        "diluted_shares_m": sel(shares), "shares_sources": sel(sh_src),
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
        "fcf_note": (f"net cash from operating activities ${cf['ocf']:,.1f}M less acquisitions of property and equipment "
                     f"${-cf['capex']:,.1f}M"),
        "cash_b": round(cf["cash"] / 1000, 2), "cash_note": f"cash and cash equivalents ${cf['cash']:,.1f}M at December 31",
        "dividend_annual": round(q_rate * 4, 2),
        "dividend_note": f"${q_rate:.3f} quarterly, the latest rate the vintage states ('{divq}')".replace("0.295", "0.295"),
        "cash_return_text": f"dividends ${q_rate:.3f} a quarter; purchases of common shares ${-cf['rep']:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} net sales to external customers by reportable segment, the rest as Other (FY{fy} 10-K, Note on segments)",
        "why": "; ".join(why),
    }
    return v


VINTAGES = {fy: vintage(fy) for fy in (2006, 2007, 2008)}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2006", "0001104659-07-004094", "AB12", None),
    ("Q2 2007", "0001104659-07-054553", "AB13", "Q3 2007 print (mid-October)"),
    ("Q3 2007", "0001104659-07-075238", "AB14", "Q4 2007 print (late January)"),
    ("Q4 2007", "0001104659-08-003972", "AB15", "Q1 2008 print (mid-April)"),
    ("Q1 2008", "0001104659-08-024661", "AB16", "Q2 2008 print (mid-July)"),
    ("Q2 2008", "0001104659-08-045809", "AB17", "Q3 2008 print (mid-October)"),
    ("Q3 2008", "0001104659-08-064172", "AB18", "Q4 2008 print (late January)"),
    ("8-K 2009-01-12", "0001104659-09-001699", "AB19", None),
    ("Q4 2008", "0001104659-09-003202", "AB20", "Q1 2009 print (mid-April)"),
    ("Q1 2009", "0001104659-09-024162", "AB21", "Q2 2009 print (mid-July)"),
    ("Q2 2009", "0001104659-09-043202", "AB22", "Q3 2009 print (mid-October)"),
    ("Q3 2009", "0001104659-09-058817", "AB23", "Q4 2009 print (late January)"),
]
PREL = {}
for q, acc, sid, _ in REL:
    title = (f"Abbott {q} earnings release (8-K Item 2.02, Exhibit 99.1)" if q.startswith("Q")
             else "Abbott 8-K of 2009-01-12 (Item 2.02, Exhibit 99.1: 2009 guidance, 2008 guidance confirmed)")
    PREL[q] = source(sid, acc, "eightk", "EX-99.1__*.rows.txt", title, "")
P_Q406 = PREL["Q4 2006"]
SOURCES["AB12"]["supports"] = "the 2006 specified items, after tax and per share (statement of earnings footnote): the one-off test"

# the one-off tests of the years kept and excluded (after tax, per share, as the filings list them)
T2006 = sentence(P_Q406, r"2006 Net Earnings Excluding Specified Items excludes after-tax charges of \$1\.7 billion, or \$1\.13 per "
                         r"share, for acquired in-process and collaborations research and development, .*? as a result of the "
                         r"resolution of prior years’ tax audits\.")
items06 = [float(x) for x in re.findall(r"or \(?\$(\d\.\d\d)\)? per share", T2006)]
assert items06 == [1.13, 0.09, 0.14, 0.05, 0.05, 0.04, 0.04, 0.04, 0.09], items06
net06 = round(sum(items06[:7]) - sum(items06[7:]), 2)
assert net06 == 1.41 and VINTAGES[2006]["eps_gaap"]["2006"] == 1.12
T2001 = [row(P10K[2002], r"Net income effect of nonrecurring charges")[0], row(P10K[2002], r"Diluted earnings per share effect of nonrecurring charges")[0]]
assert T2001 == [[449.0, 1393.0], [0.28, 0.89]], T2001
CONT01 = row(P10K[2005], r"Earnings from continuing operations")[0]
assert CONT01[4] == 1277.7 and SEL[2005][2][4] == 0.82
EXCL_2006 = (f"a distorted year: GAAP diluted EPS $1.12 (FY2006 10-K, Item 6), while the specified items the Q4 2006 release lists "
             f"for the year (after tax: acquired in-process and collaborations R&D $1.13, cost reduction initiatives $0.09, Guidant "
             f"integration $0.14, the Biaxin XL impairment $0.05, the ZoMaxx stent $0.05, an intellectual property settlement $0.04, "
             f"the Abbott Fund contribution $0.04, less a Boston Scientific gain-sharing gain of $0.04 and a tax audit resolution of "
             f"$0.09) net to ${net06:.2f} a share, so reported EPS is under half the ${1.12 + net06:.2f} without them (the AAPL FY2002 "
             f"test, per share after tax, the PFE reading); the company's $2.53 excluding specified items also removes acquired "
             f"in-process R&D, cost reduction and integration costs, which recur, so no figure excluding only one-offs is published")
EXCL_2001 = (f"a distorted year: 2001's earnings from continuing operations were $1,277.7M ($0.82 a diluted share, FY2005 10-K, Item 6, "
             f"the latest filing that reports it, Hospira discontinued) against $1,393M of nonrecurring charges after tax in the "
             f"FY2002 10-K's table ($0.89 a share: acquired in-process R&D of $1,330M pre-tax for the BASF pharmaceutical business "
             f"and Vysis, the TAP Pharmaceutical Products Inc. joint venture's Lupron marketing settlements, other acquisition charges, equity impairments): the items exceed the year's "
             f"income (the AAPL FY2002 test on the latest filing's continuing income, the OKE FY2001 reading); the company's $1.88 "
             f"excluding them also removes acquired in-process R&D, which recurs")

# the history notes, per vintage (each only what was public on its own date)
for fy, v in VINTAGES.items():
    if fy == 2006:
        v.update(pe_window_start="2002-01-01", eps_first_excluded={"2001": EXCL_2001 + "; the history and the P/E window start "
                                                                         "with 2002 (the ACN FY02 and PFE 2003 rule)"},
                 eps_excluded={"2006": EXCL_2006 + "; as the latest year it alone leaves the history and its own days leave the "
                                                   "P/E window (the NKE FY2018 rule)"})
    else:
        v.update(pe_window_start="2007-01-01",
                 eps_first_excluded={"2006": EXCL_2006 + "; not the latest year, it takes the years before it, so the history and "
                                                         "the P/E window start with 2007 (the ACN FY02 and PFE 2003 rule)"})
    v["normalization"] = (
        "diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (Item 6); the company's "
        "EPS 'excluding specified items' also removes acquired in-process R&D, cost reduction initiatives and acquisition "
        "integration costs, which recur in Abbott's statements year after year, so it is shown only (the PFE, BMY and LLY rule); "
        + ("2001 and 2006 fail the one-off test (no figure excluding only one-offs), so the history is 2002-2005 and 2006 leaves "
           "as the latest year; 2002-2005 pass it (2002's listed $0.28, 2003's $614M Ross settlement, 2004's $279M and 2005's "
           "$17M of in-process R&D, each far under the year)" if fy == 2006 else
           "2006 fails the one-off test (no figure excluding only one-offs), so the history starts with 2007; "
           + ("2007 passes it ($2.31 against the company's $2.84)" if fy == 2007 else
              "2007 and 2008 pass it ($2.31 and $3.03 from continuing operations against the company's $2.84 and $3.32)")))
VINTAGES[2006]["shares_note"] += "; 2002 from the FY2004 10-K and 2003 from the FY2005 10-K"

# ── prints: each release's sales summary (company-wide U.S. and international, growth and the exchange effect) and its
#    consolidated statement of earnings (the quarter, then the year to date or the full year) ──
SCALE = lambda v: v / 1e6 if abs(v) >= 1e5 else v     # 2007-2008 statements print dollars, 2009 millions
PRINTS, GUIDES = [], []
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def statement_block(p, nth):
    """The nth consolidated statement of earnings in a release: net sales, cost of products sold, earnings before taxes,
    diluted EPS (from continuing operations where so labelled), the company's EPS excluding specified items, diluted shares."""
    s, i = row(p, r"Net Sales", nth)
    cos, _ = row(p, r"Cost of products sold", after=i)
    pre, j = row(p, r"Earnings (\([Ll]oss\) )?(from [Cc]ontinuing [Oo]perations )?[Bb]efore [Tt]axes", after=i)
    assert j < i + 16, (p, "earnings before taxes inside the statement")
    eps, j = row(p, r"Diluted Earnings (\([Ll]oss\) )?[Pp]er Common Share( from Continuing Operations)?", after=i)
    assert j < i + 22, (p, "EPS inside the statement")
    adj, _ = row(p, r"Diluted Earnings [Pp]er Common Share( from Continuing Operations)?,? Excluding Specified Items, as described below", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options and Awards", after=i)
    tax = None
    try:
        tax, _ = row(p, r"Taxes on [Ee]arnings( from [Cc]ontinuing [Oo]perations)?", after=i)
    except AssertionError:
        pass
    return {"sales": [SCALE(x) for x in s[:2]], "cos": [SCALE(x) for x in cos[:2]], "pretax": [SCALE(x) for x in pre[:2]],
            "eps": eps[:2], "adj": adj[:2], "shares": [SCALE(x) for x in sh[:2]], "tax": [SCALE(x) for x in tax[:2]] if tax else None}


def summary(p, nth=0):
    """The sales summary's company-wide rows: ($M, the growth figures as stated)."""
    t, _ = row(p, r"Total Sales", nth)
    us, _ = row(p, r"Total U\.S\. Sales", nth)
    it, _ = row(p, r"Total International Sales", nth)
    return t, us, it


prev_cur = {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    if not q.startswith("Q") or q == "Q4 2006":
        continue
    fy, qn = int(q[-4:]), int(q[1])
    st = statement_block(p, 0)
    t, us, it = summary(p, 0)
    y09 = fy >= 2009        # 2009 releases: Operational | Foreign Exchange | Reported; earlier: % change | impact of exchange
    if y09:
        tot_pct, lc, fxp = t[3], t[1], t[2]
        us_pct, it_pct = us[3], it[3]
        lc_note = f"the release's sales summary: total sales {tot_pct:+.1f}% reported, {lc:+.1f}% operational, foreign exchange {fxp:+.1f} points"
    else:
        tot_pct, fxp = t[1], t[2]
        lc = round(tot_pct - fxp, 1)
        us_pct, it_pct = us[1], it[1]
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}%, including a {fxp:+.1f}-point impact of exchange, so "
                   f"{lc:+.1f}% excluding it")
    sales, cos, pre = st["sales"], st["cos"], st["pretax"]
    assert abs(t[0] - sales[0]) <= 1.0 and abs(us[0] + it[0] - t[0]) <= 1.0, (q, t, us, it, sales)
    assert abs(pct(sales[0], sales[1]) - tot_pct) <= 0.15, (q, "the stated growth matches the statement")
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    raw = {"rev_m": round(sales[0], 3), "rev_prior_m": round(sales[1], 3), "cos_m": round(cos[0], 3), "cos_prior_m": round(cos[1], 3),
           "pretax_m": round(pre[0], 3), "pretax_prior_m": round(pre[1], 3), "diluted_shares_m": round(st["shares"][0], 3),
           "us_m": us[0], "us_stated_pct": us_pct, "intl_m": it[0], "intl_stated_pct": it_pct,
           "total_stated_pct": tot_pct, "fx_points": fxp, "lc_stated_pct": lc if y09 else None}
    div = re.search(r"(On [A-Z][a-z]+\.? \d+, 20\d\d, the board of directors (?:of Abbott )?(?:declared the company’s quarterly common "
                    r"dividend of|increased the company’s quarterly common dividend to) (\d+(?:\.\d)?) cents per share)", norm(text(p)))
    assert div, q
    quote(p, div.group(1))
    rt = filed.split(", ", 1)[1]
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; " + ("public before the open of " if "before the open" in rt
                                                       else "public before the close of ") + f"{pub}",
          "period_end": f"{fy}-{QEND[qn]}",
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": round((sales[0] / sales[1] - 1) * 100, 1),
          "us_pct": us_pct, "intl_pct": it_pct,
          "geo_note": (f"total U.S. sales ${us[0]:,.0f}M {us_pct:+.1f}%, international ${it[0]:,.0f}M {it_pct:+.1f}% "
                       f"(the release's sales summary, as stated)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "diluted_shares_m": round(st["shares"][0], 3),
          "lc_pct": lc, "lc_note": lc_note,
          "dividend_quarterly": float(div.group(2)) / 100, "dividend_text": div.group(1),
          "cash_return_text": f"'{div.group(1)}'",
          "next_print": nxt,
          "eps_note": (f"GAAP diluted EPS{' from continuing operations' if q == 'Q4 2008' else ''} ${st['eps'][0]:.2f} against "
                       f"${st['eps'][1]:.2f}; the company's EPS excluding specified items ${st['adj'][0]:.2f} against "
                       f"${st['adj'][1]:.2f} (shown only: it also removes recurring acquired in-process R&D, cost reduction and "
                       f"integration costs)")}
    y0 = prev_cur.get(qn)                     # the year-ago column must equal the year-ago release's own
    if y0 and y0["fy"] == fy - 1:
        assert abs(y0["raw"]["rev_m"] - raw["rev_prior_m"]) < 0.6 and abs(y0["raw"]["cos_m"] - raw["cos_prior_m"]) < 0.6 \
            and abs(y0["raw"]["pretax_m"] - raw["pretax_prior_m"]) < 0.6, (q, "year-ago columns as first published", y0["raw"], raw)
    prev_cur[qn] = pr
    if qn == 4:                              # the full year: the release's twelve-month statement and sales summary
        fs = statement_block(p, 1)
        ft, fus, fit = summary(p, 1)
        tax = fs["tax"]
        assert tax, q
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": fs["eps"][0],
            "revenue_usd_b": round(fs["sales"][0] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": round(fs["shares"][0], 3),
            "normalization_note": (f"FY{fy % 100:02d} ${fs['eps'][0]:.2f} GAAP diluted EPS{' from continuing operations' if fy == 2008 else ''} "
                                   f"from the {q} release (the company's ${fs['adj'][0]:.2f} excluding specified items also removes "
                                   f"recurring items: shown only)"),
            "pretax_margin": round(fs["pretax"][0] / fs["sales"][0] * 100, 2),
            "pretax_margin_note": (f"FY{fy % 100:02d} earnings before taxes ${fs['pretax'][0]:,.0f}M / net sales "
                                   f"${fs['sales'][0]:,.0f}M ({q} release)"),
            "gross_margin": round((fs["sales"][0] - fs["cos"][0]) / fs["sales"][0] * 100, 2),
            "sales_growth": pct(fs["sales"][0], fs["sales"][1]),
            "us_pct": fus[1], "intl_pct": fit[1],
            "tax_rate": round(tax[0] / fs["pretax"][0], 4),
            "tax_note": f"FY{fy % 100:02d} taxes on earnings ${tax[0]:,.0f}M / pre-tax ${fs['pretax'][0]:,.0f}M"}
        # the 10-K that follows must report the same year
        s10 = STMT[fy]
        assert abs(s10["sales"][0] / 1000 - fs["sales"][0]) < 0.6 and abs(s10["pretax"][0] / 1000 - fs["pretax"][0]) < 0.6 \
            and SEL[fy][2][0] == fs["eps"][0] and abs(s10["shares"][0] / 1000 - fs["shares"][0]) < 0.6, (q, "Q4 release vs 10-K")
    PRINTS.append(pr)

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: sales summary (total U.S. sales {r['us_stated_pct']:+.1f}%, international {r['intl_stated_pct']:+.1f}%, "
        f"exchange as stated), consolidated statement of earnings (net sales ${r['rev_m']:,.1f}M vs ${r['rev_prior_m']:,.1f}M, "
        f"cost of products sold, earnings before taxes ${r['pretax_m']:,.1f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), the "
        f"declared dividend")

# ── guides: the fiscal-year GAAP EPS range ('projected earnings per share under GAAP'), the range excluding specified items
#    (shown only), and words that keep the last range ──
G = [  # (doc, fy, GAAP regex, adjusted regex, words regex)
    ("Q2 2007", 2007, r"Including these specified items, projected earnings per share under GAAP would be \$2\.44 to \$2\.48 for the full-year 2007\.",
     r"Abbott is narrowing its earnings-per-share guidance range, excluding specified items, for the full-year 2007 to \$2\.80 to \$2\.84[^.]*\.", None),
    ("Q3 2007", 2007, r"Including specified items, projected earnings per share under GAAP would be \$2\.38 to \$2\.40 for the full-year 2007\.",
     r"As a result, Abbott’s earnings-per-share guidance for 2007 is now \$2\.82 to \$2\.84[^.]*\.", None),
    ("Q4 2007", 2008, r"Including specified items, projected earnings per share under GAAP would be \$3\.12 to \$3\.17 for the full-year 2008\.",
     r"Abbott is announcing earnings-per-share guidance of \$3\.20 to \$3\.25 for the full-year 2008[^.]*\.", None),
    ("Q1 2008", 2008, r"Including specified items, projected earnings per share under GAAP would be \$3\.12 to \$3\.17\.",
     r"Abbott is confirming earnings-per-share guidance for the full-year 2008 of \$3\.20 to \$3\.25[^.]*\.", None),
    ("Q2 2008", 2008, r"Including these specified items, projected earnings per share under GAAP would be \$3\.16 - \$3\.20 for the full-year 2008\.",
     r"The company is raising its earnings-per-share guidance range for the full-year from \$3\.20 - \$3\.25 to \$3\.24 - \$3\.28, excluding specified items[^.]*\.",
     r"In addition, the company is raising its sales forecast to mid-teens growth for the full year\."),
    ("Q3 2008", 2008, r"Including these specified items, projected earnings per share under GAAP would be \$3\.23 - \$3\.25 for the full-year 2008\.",
     r"Abbott is raising its earnings-per-share forecast for the full-year 2008 to \$3\.31 - \$3\.33 from \$3\.24 - \$3\.28, excluding specified items\.", None),
    ("8-K 2009-01-12", 2008, r"Including net specified items, Abbott forecasts earnings per share for the full-year 2008 under GAAP of \$3\.04 to \$3\.06\.",
     r"confirming its previously issued 2008 earnings-per-share guidance of \$3\.31 to \$3\.33, excluding specified items\.", None),
    ("8-K 2009-01-12", 2009, r"For 2009, the company expects earnings per share of \$3\.65 to \$3\.70 under Generally Accepted Accounting Principles \(GAAP\) and on a non-GAAP basis\.",
     None, None),
    ("Q4 2008", 2009, r"Abbott is confirming previously issued earnings-per-share guidance for the full-year 2009 of \$3\.65 to \$3\.70 under both Generally Accepted Accounting Principles \(GAAP\) and on a non-GAAP, or adjusted basis\.",
     None, None),
    ("Q1 2009", 2009, r"Abbott is confirming previously issued earnings-per-share guidance for the full-year 2009 of \$3\.65 to \$3\.70 under both Generally Accepted Accounting Principles \(GAAP\) and on a non-GAAP, or adjusted basis\.",
     None, None),
    ("Q2 2009", 2009, r"Abbott is confirming previously issued earnings-per-share guidance for the full-year 2009 of \$3\.65 to \$3\.70 under both Generally Accepted Accounting Principles \(GAAP\) and on a non-GAAP, or adjusted basis\.",
     None, None),
    ("Q3 2009", 2009, None, r"The company is raising its ongoing earnings outlook for 2009 to \$3\.70 to \$3\.72, above its previous range of \$3\.65 to \$3\.70\.",
     r"Abbott is forecasting earnings per share under GAAP above the full-year ongoing earnings per share for 2009\."),
]
SID = {q: sid for q, _, sid, _ in REL}
for doc, gfy, rg, ra, rw in G:
    p = PREL[doc]
    pub, _ = dated(next(acc for q, acc, _, _ in REL if q == doc))
    g = {"fy": gfy, "published": pub, "source": SID[doc], "doc": f"{doc} release" if doc.startswith("Q") else f"the {doc}"}
    if rg:
        s_ = sentence(p, rg)
        v = [float(x) for x in re.findall(r"\$(\d\.\d\d)", s_)]
        g["eps_guide"], g["eps_quote"] = [v[0], v[1]], s_
    if ra:
        s_ = sentence(p, ra)
        v = [float(x) for x in re.findall(r"\$(\d\.\d\d)", s_)]
        g["eps_adj"] = [v[2], v[3]] if " from $" in s_ and " to $" in s_.split(" from $")[1] else [v[0], v[1]]
        g["eps_adj_quote"] = s_
    if rw:
        g["note"] = f"in words: '{sentence(p, rw)}' (no field; the last numeric range stands)"
    if gfy == 2009 and doc != "Q3 2009":
        g["eps_adj"] = list(g["eps_guide"])
        g["adj_why"] = "the same range on the company's non-GAAP basis"
    GUIDES.append(g)
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] = ((s["supports"] + "; ") if s["supports"] else "") + (
        f"FY{g['fy']} guide: " + (f"GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}" if "eps_guide" in g else "GAAP EPS in words")
        + (f", excluding specified items ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" if "eps_adj" in g else ""))

# ── dividends: the quarterly rate each release states as declared (a rate first stated in a release counts from it) ──
DIVS = []
last = None
for pr in PRINTS:
    if pr["dividend_quarterly"] != last:
        DIVS.append({"published": pr["published"], "source": pr["source"], "quarterly": pr["dividend_quarterly"],
                     "note": f"${pr['dividend_quarterly']:.3f} quarterly ('{pr['dividend_text']}', {pr['quarter']} release)"})
        last = pr["dividend_quarterly"]
for pr in PRINTS:
    pr.pop("dividend_quarterly")
    pr.pop("dividend_text")

# ── the Hospira distribution (Yahoo books it as a 10000:9356 split on 2004-05-03) ──
HOSP = sentence(P10K[2004], r"On April 12, 2004, Abbott's Board of Directors declared a special dividend distribution of all of the "
                            r"outstanding shares of common stock of Hospira, Inc\. For every 10 Abbott common shares held at the close of "
                            r"business on April 22, 2004, Abbott shareholders received one share of Hospira common stock on April 30, 2004\.")
DISTRIBUTIONS = [{"effective": "2004-05-03", "yahoo_factor": round(10000 / 9356, 4), "source": TENK_ID[2004], "kind": "spin-off",
                  "note": (f"the spin-off of Hospira, Inc.: '{HOSP}' (FY2004 10-K, Note 8); Yahoo books it as a 10000:9356 split on "
                           f"2004-05-03, the first trading day without Hospira; it is not a split, so its factor is undone for the days "
                           f"before it and prices stay as traded (the window's days before it with Hospira, the SO Mirant, OKE ONE Gas "
                           f"and WMB WPX reading); per-share facts are not restated, and the history is continuing operations, "
                           f"Hospira discontinued, from the FY2004 10-K (2002-2003 restated)")}]

VINTAGE_LIST = [VINTAGES[fy] for fy in (2006, 2007, 2008)]
FACTS = {
    "_doc_2008_2009": (
        "Point-in-time fact sheet for ABT retrospectives (retro/build_abt.py), generated by retro/generators/abt/gen_abt.py from "
        "the filings. Every value is tied to a source and becomes visible only on or after that source's 'published' date. A "
        "filing accepted after the 16:00 ET close is dated the next trading day ('filed' keeps the acceptance time, US Eastern; "
        "EDGAR gives only the filing date before 2003); every earnings 8-K of Q3 2007 to Q3 2009 was accepted before the open "
        "(the Q2 2007 one during the session). The builder uses the latest history vintage published by AS_OF, the prints "
        "published by AS_OF that report a fiscal year after that history (a Q4 print reports the year just ended and extends the "
        "history until the 10-K), the guides for the current fiscal year (each field from the latest guide that states it) and "
        "the latest declared quarterly dividend. Abbott's fiscal year is the calendar year. EPS is GAAP diluted EPS from "
        "continuing operations: the company's EPS 'excluding specified items' also removes acquired in-process R&D, cost "
        "reduction initiatives and acquisition integration costs, which recur, so it is shown and never used. 2001 and 2006 are "
        "distorted (the one-off test; no figure excluding only one-offs): in the FY2006 vintage 2001 takes the years before it "
        "and 2006 leaves as the latest year; from FY2007 on 2006 takes the years before it, so the history and the P/E window "
        "start with 2007. Guides: GAAP EPS ranges (the current-FY EPS), the ranges excluding specified items (shown only) and "
        "sales growth in words (no field), so BASE takes the latest quarter's sales growth excluding exchange as the release "
        "states it. A print's growth and margins are derived from the raw figures of its release ('raw', $ millions; the builder "
        "re-derives and checks them); U.S. and international growth is the release's sales summary as stated. Rule T's raw "
        "figures are in 'rule_t'. No later fact enters through this file: every source's published date bounds its use."),
    "ticker": "ABT",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGE_LIST,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": DIVS,
    "events": [],
    "company_names": [],
    "splits": [],
    "distributions": DISTRIBUTIONS,
    "rule_t": RULE_T,
    "price_basis": ("Yahoo's ABT series is adjusted for the 2-for-1 splits of 1990, 1992 and 1998-06-01, the 10000:9356 factor of "
                    "2004-05-03 (the Hospira spin-off) and the 10000:4798 factor of 2013-01-02 (the AbbVie separation, after every "
                    "built date); the builder multiplies Yahoo's close by the factors after AS_OF and undoes the Hospira factor for "
                    "the days before it (the 'distributions' record), so every close is as traded; the 1998 split precedes every "
                    "P/E window here (2002 on), and every per-share fact in this file comes from a filing after it."),
}

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_abt.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("ABT.json reproduced byte for byte" if same else "ABT.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGE_LIST)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, "
      f"{len(DIVS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_abt.json')}")
