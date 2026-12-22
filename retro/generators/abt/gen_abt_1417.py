#!/usr/bin/env python3
"""
Extend retro/facts/ABT.json (Abbott Laboratories, NYSE: ABT, CIK 1800) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from Abbott's own filings.

    python3 -I retro/generators/abt/gen_abt.py FILINGS_DIR             # the 2008-2009 sheet (the base of the base)
    python3 -I retro/generators/abt/gen_abt_1013.py FILINGS_DIR        # appends 2010-2013
    python3 -I retro/generators/abt/gen_abt_1417.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_abt_1417.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1800 DIR
    python3 retro/tools/edgar.py fetch 1800 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/ABT.json as gen_abt_1013.py writes it (the 2008-2013 sheet): every earlier source, vintage, print, guide,
dividend, distribution and the rule-T block are asserted unchanged, and this script only appends. As before, every raw figure is
read from its own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_abt_1417.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the session, that
day. Only filings accepted on or before 2017-12-31 are read. --check compares the output with the committed fact sheet (which must
then hold the 2014-2017 facts: the base is cut back first). Later ranges append to this sheet, so keep it byte-stable.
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
CUT = "2017-12-31"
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
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 44},
            "distributions": [x for x in BASE["distributions"] if x["effective"] < "2014-01-01"],
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2014_2017", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 44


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
    """The numeric cells of a converted row after its label: footnote markers dropped, a split '(1.7 | )' cell rejoined."""
    r = re.sub(r"\(([\d.,]+) \| \)\s*\(?\d?\)?", r"(\1)", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\(?[a-z]\)|\d\)|\(\d\)|\*|n/m|n/a|", c):
            continue
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?|—", c):
            out.append(num(c))
    return out


def label(l):
    return re.sub(r"\s*\(\d\)$", "", l.split("|")[0].strip().rstrip("*").strip())


def row(p, regex, nth=0, after=0, before=None):
    """The nth row of p (from line `after`, before line `before`) whose label matches regex; asserted and quoted."""
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines) if i >= after and (before is None or i < before) and "|" in l
            and re.fullmatch(regex, label(l))]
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
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The FY2013-FY2016 10-Ks: four history vintages (each year from the latest filing that reports it)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2013: "0001047469-14-001176", 2014: "0001047469-15-001377", 2015: "0001047469-16-010246", 2016: "0001047469-17-000744"}
TENK_ID = {2013: "AB45", 2014: "AB46", 2015: "AB47", 2016: "AB48"}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Abbott Laboratories FY{fy} 10-K",
                   "history vintage: selected financial data (Item 6), statement of earnings, statement of cash flows, segment and "
                   "geographic notes, Items 1 and 1A") for fy, acc in TENK.items()}


def selected(fy):
    """Item 6 (five years, newest first): net sales, earnings from continuing operations, diluted EPS from continuing operations
    (each restated by the 10-K for the businesses then discontinued: AbbVie from the FY2013 10-K, the developed markets branded
    generics and animal health businesses too from the FY2014 10-K)."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = max(j for j, l in enumerate(lines) if re.match(r"ITEM 6\. SELECTED FINANCIAL DATA", l))
    hdr = [int(x) for x in re.findall(r"\b(20\d\d)\b", next(l for l in lines[k:k + 6] if re.match(r"20\d\d \|", l)))]
    sales, _ = row(p, r"Net sales( \(1\))?", after=k)
    cont, _ = row(p, r"Earnings from continuing operations( ?\(1\))?", after=k)
    eps, _ = row(p, r"Diluted earnings per common share from continuing operations( ?\(1\))?", after=k)
    assert hdr == list(range(fy, fy - 5, -1)) and len(sales) == 5 and len(eps) == 5 and len(cont) == 5, (fy, hdr, sales, eps)
    return hdr, sales, cont, eps


SEL = {fy: selected(fy) for fy in TENK}
STMT, GEO, CASH = {}, {}, {}
for fy, p in P10K.items():
    s, i = row(p, r"Net Sales")
    cx, _ = row(p, r"Cost of products sold(, excluding amortization of intangible assets)?", after=i, before=i + 4)
    am, _ = row(p, r"Amortization of intangible assets", after=i, before=i + 5)
    pre, _ = row(p, r"Earnings (\(Loss\) )?from Continuing Operations Before Taxes", after=i)
    tax, _ = row(p, r"Taxes on Earnings (\(Loss\) )?from Continuing Operations", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options( and Awards)?", after=i)
    # cost of products sold as every earlier statement defined it: the line excluding amortization plus the amortization
    STMT[fy] = {"sales": s[:3], "cos": [a + b for a, b in zip(cx[:3], am[:3])], "pretax": pre[:3], "shares": sh[:3], "tax": tax[:3]}
    assert abs(s[0] - SEL[fy][1][0]) < 0.6, (fy, "statement vs Item 6")
    lines = text(p).split("\n")
    g = [k for k, l in enumerate(lines) if l.startswith("Net Sales to External Customers")][-1]
    us, _ = row(p, r"United States", after=g)
    co, _ = row(p, r"Consolidated", after=g)
    GEO[fy] = (us[:3], co[:3])
    assert all(abs(c - x) < 1.0 for c, x in zip(co[:3], s[:3])), (fy, "geography adds to net sales")
    ocf, j = row(p, r"Net Cash From Operating Activities( of Continuing Operations)?")
    capex, _ = row(p, r"Acquisitions of property and equipment", after=j)
    rep, _ = row(p, r"Purchases of common shares", after=j)
    cash, _ = row(p, r"Cash and Cash Equivalents, End of Year", after=j)
    CASH[fy] = {"ocf": ocf[0], "capex": capex[0], "rep": rep[0], "cash": cash[0]}
    low = text(p).lower()
    assert "cyclical" not in low, (fy, "a 10-K calls the business cyclical: decide the kind first")
    for w in ("cloud", "e-commerce", "ecommerce", "streaming", "greenhouse", "oil and gas", "refiner", "petroleum"):
        assert w not in low, (fy, w, "a 10-K names a live theme's subject: read it first")

SEG_NAMES = {"Established Pharmaceuticals": "Established Pharmaceutical Products", "Nutritionals": "Nutritional Products",
             "Diagnostics": "Diagnostic Products", "Vascular": "Vascular Products"}


def segments(fy):
    """The segment note's net sales to external customers: every reportable segment row, Other, the total asserted."""
    p = P10K[fy]
    lines = text(p).split("\n")
    k = next(j for j, l in enumerate(lines) if l.startswith("Total Reportable Segments |"))
    h = max(j for j in range(k) if lines[j].startswith("Net Sales to External Customers"))
    out = []
    for j in range(h + 2, k):
        if "|" not in lines[j] or not lines[j].split("|")[0].strip().strip("\u200b"):
            continue
        lab = lines[j].split("|")[0].strip()
        v, _ = row(p, re.escape(lab), after=j)
        out.append([SEG_NAMES[lab], v[0], v[1]])
    tot, _ = row(p, r"Total Reportable Segments", after=k)
    other, _ = row(p, r"Other", after=k)
    ns, _ = row(p, r"Total", after=k)
    assert abs(sum(o[1] for o in out) - tot[0]) <= 2 and abs(tot[0] + other[0] - ns[0]) <= 1, (fy, out, tot, other, ns)
    out.append(["Other", other[0], other[1]])
    return out


WHY = {
    "business": r"Abbott Laboratories is an Illinois corporation, incorporated in 1900\. Abbott['’]s\*? principal business is the "
                r"discovery, development, manufacture, and sale of a broad and diversified line of health care products\.",
    "patent": r"The expiration or loss of patent protection and licenses may affect Abbott['’]s future revenues and operating income\.",
}
# the climate words of the FY2015 and FY2016 10-Ks' risk factors (the only climate words in the four 10-Ks; quoted for
# ENERGY_TRANSITION's reading)
CLIMATE = r"global climate, extreme weather and natural disasters"
DIVQ = {fy: r"In the fourth quarter of " + str(fy) + r", Abbott declared a quarterly dividend of \$0?(\.\d+) per share on common shares\."
        for fy in TENK}

# the base's FY2012 vintage supplies nothing to these vintages but the 2006 note's source ids: from the FY2013 10-K every year to
# 2012 is restated without AbbVie, and 2012 fails the one-off test on that basis (below), so the history starts with 2013
V12 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY12")

# ── the one-off test of 2012 on the restated basis: the loss on extinguishment of debt that the Q4 2012 release lists ($858 million
#    after tax) exceeds 2012's earnings from continuing operations as each 10-K from FY2013 restates them ($579 million, then $237
#    million): the AAPL FY2002 test, on the latest filing that reports the year (the OKE FY2001 and ABT 2001 reading) ──
Q4_2012 = path("eightk", "0001104659-13-004015", "EX-99.1__*.rows.txt")   # AB40, in the base
DEBT_2012 = sentence(Q4_2012, r"2012 Net Earnings Excluding Specified Items excludes after-tax charges of \$858 million, or \$0\.54 per "
                              r"share, for loss on extinguishment of debt")
DEBT_M = 858.0


def note_2012(fy):
    h, s, cont, eps = SEL[fy]
    j = h.index(2012)
    assert cont[j] < DEBT_M and eps[j] < 0.54, (fy, "2012 fails the one-off test on the restated basis")
    return (f"a distorted year on the restated basis: diluted EPS from continuing operations ${eps[j]:.2f} and earnings from continuing "
            f"operations ${cont[j]:,.0f}M (FY{fy} 10-K, Item 6, AbbVie"
            + (", the developed markets branded generics and animal health businesses" if fy >= 2014 else "")
            + f" discontinued), against the loss on extinguishment of debt the Q4 2012 release lists ('{DEBT_2012}'), which stays in "
            "continuing operations: the listed one-off exceeds the year's income on the latest filing that reports it (the AAPL "
            "FY2002 test, the OKE FY2001 and ABT 2001 reading); no figure excluding only it is published on this basis; not the "
            "latest year, it takes the years before it, so the history and the P/E window start with 2013 (the ACN FY02 and PFE "
            "2003 rule)")


def vintage(fy):
    p = P10K[fy]
    eps, rev, shares, gaap = {}, {}, {}, {}
    eps_src, rev_src, sh_src = {}, {}, {}
    for f in sorted(SEL):                     # each year from the latest filing that reports it (Item 6)
        if f > fy:
            continue
        h, s, _, e = SEL[f]
        for j, y in enumerate(h):
            gaap[str(y)] = e[j]
            if y >= 2013:
                eps[str(y)], rev[str(y)] = e[j], round(s[j] / 1000, 3)
                eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
    for f in range(2013, fy + 1):             # diluted shares from the statements of earnings (three years each)
        for j in range(3):
            if f - j >= 2013:
                shares[str(f - j)] = round(STMT[f]["shares"][j], 3)
                sh_src[str(f - j)] = TENK_ID[f]
    srt = lambda d: {y: d[y] for y in sorted(d, key=int)}
    st, (us_all, co_all), cf = STMT[fy], GEO[fy], CASH[fy]
    why = [f"'{sentence(p, WHY['business'])}' (FY{fy} 10-K)", f"'{sentence(p, WHY['patent'])}' (FY{fy} 10-K)"]
    q_rate = float("0" + re.search(DIVQ[fy], norm(text(p))).group(1))
    divq = sentence(p, DIVQ[fy])
    groups = [[n, round(v / 1000, 3), pct(v, v0)] for n, v, v0 in segments(fy)]
    groups.sort(key=lambda g: -g[1])
    climate = norm(text(p)).count(CLIMATE)
    if climate:
        quote(p, CLIMATE)
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values()}, key=lambda s: int(s[2:])),
        "company": "Abbott Laboratories", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": f"health care products by the FY{fy} 10-K's segments: established pharmaceuticals, nutritionals, diagnostics and vascular",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in srt(gaap)},
        "eps_gaap": srt(gaap),
        "eps_normalized": srt(eps), "eps_sources": srt(eps_src),
        "revenue_usd_b": srt(rev), "revenue_sources": srt(rev_src), "revenue_label": "net sales",
        "diluted_shares_m": srt(shares), "shares_sources": srt(sh_src),
        "shares_note": "average shares plus dilutive stock options (and awards), millions (each 10-K's statement of earnings)",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["sales"][0] * 100, 2),
        "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} earnings from continuing operations before taxes ${st['pretax'][0]:,.0f}M / "
                                       f"net sales ${st['sales'][0]:,.0f}M (FY{fy} 10-K)"),
        "prev_fy_gross_margin": round((st["sales"][0] - st["cos"][0]) / st["sales"][0] * 100, 2),
        "prev_fy_sales_growth": pct(st["sales"][0], st["sales"][1]),
        "prev_fy_us_pct": pct(us_all[0], us_all[1]),
        "prev_fy_intl_pct": pct(co_all[0] - us_all[0], co_all[1] - us_all[1]),
        "tax_rate": round(st["tax"][0] / st["pretax"][0], 4),
        "tax_note": f"FY{fy % 100:02d} taxes on earnings ${st['tax'][0]:,.0f}M / pre-tax ${st['pretax'][0]:,.0f}M (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cf["ocf"] + cf["capex"]) / 1000, 2),
        "fcf_note": (f"net cash from operating activities ${cf['ocf']:,.0f}M less acquisitions of property and equipment "
                     f"${-cf['capex']:,.0f}M"),
        "cash_b": round(cf["cash"] / 1000, 2), "cash_note": f"cash and cash equivalents ${cf['cash']:,.0f}M at December 31",
        "dividend_annual": round(q_rate * 4, 3),
        "dividend_note": f"${q_rate:.3f} quarterly, the latest rate the vintage states ('{divq}')",
        "cash_return_text": f"dividends ${q_rate:.3f} a quarter; purchases of common shares ${-cf['rep']:,.0f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} net sales to external customers by reportable segment, the rest as Other (FY{fy} 10-K, Note on segments)",
        "why": "; ".join(why),
        "pe_window_start": "2013-01-01",
        "eps_first_excluded": {"2012": note_2012(fy)},
        "theme_note": ("no Abbott 10-K to this date contains the words cloud, e-commerce or streaming, and Abbott holds no oil, gas or "
                       "coal reserves and no refining" + (f" (the FY{fy} 10-K's only climate words are its risk factors' '{CLIMATE}')"
                                                         if climate else "")),
    }
    return v


VINTAGES = {fy: vintage(fy) for fy in TENK}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases: the Q4 2013 to Q3 2017 prints and their guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2013", "0001104659-14-003455", "AB49", "Q1 2014 print (mid-April)"),
    ("Q1 2014", "0001104659-14-027982", "AB50", "Q2 2014 print (mid-July)"),
    ("Q2 2014", "0001104659-14-051733", "AB51", "Q3 2014 print (mid-October)"),
    ("Q3 2014", "0001104659-14-072891", "AB52", "Q4 2014 print (late January)"),
    ("Q4 2014", "0001104659-15-005204", "AB53", "Q1 2015 print (mid-April)"),
    ("Q1 2015", "0001104659-15-029208", "AB54", "Q2 2015 print (mid-July)"),
    ("Q2 2015", "0001104659-15-052323", "AB55", "Q3 2015 print (mid-October)"),
    ("Q3 2015", "0001104659-15-071792", "AB56", "Q4 2015 print (late January)"),
    ("Q4 2015", "0001104659-16-091861", "AB57", "Q1 2016 print (mid-April)"),
    ("Q1 2016", "0001104659-16-112689", "AB58", "Q2 2016 print (mid-July)"),
    ("Q2 2016", "0001104659-16-133433", "AB59", "Q3 2016 print (mid-October)"),
    ("Q3 2016", "0001104659-16-150813", "AB60", "Q4 2016 print (late January)"),
    ("Q4 2016", "0001104659-17-003920", "AB61", "Q1 2017 print (mid-April)"),
    ("Q1 2017", "0001104659-17-024344", "AB62", "Q2 2017 print (mid-July)"),
    ("Q2 2017", "0001104659-17-045904", "AB63", "Q3 2017 print (mid-October)"),
    ("Q3 2017", "0001104659-17-062667", "AB64", "Q4 2017 print (late January)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Abbott {q} earnings release (8-K Item 2.02, Exhibit 99.1)", "")
        for q, acc, sid, _ in REL}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def joined(p):
    """The release's lines with a label-only line joined to the row that follows it (the 2015 statements wrap long labels)."""
    lines = text(p).split("\n")
    out = []
    for i, l in enumerate(lines):
        if out and "|" in l and out[-1][1] is not None and "|" not in out[-1][1] and out[-1][1].strip() \
                and not out[-1][1].rstrip().endswith(":") and re.match(r"(Diluted Earnings|Net Earnings from Continuing|Average Number)", out[-1][1]) and out[-1][0] == i - 1:
            out[-1] = (i, out[-1][1] + " " + l)
        else:
            out.append((i, l))
    return out


def jrow(p, regex, lo, hi, prev=None):
    """The first joined row in [lo, hi) whose label matches regex (and, if given, whose preceding line matches prev)."""
    js = joined(p)
    for k, (i, l) in enumerate(js):
        if lo <= i < hi and "|" in l and re.fullmatch(regex, label(l)) and (prev is None or re.fullmatch(prev, js[k - 1][1].strip())):
            quote(p, l)
            return cells(l), i
    raise AssertionError((p, regex, lo, hi))


def statement_block(p, nth):
    """The nth consolidated statement of earnings in a release: net sales, cost of products sold (the line excluding amortization
    plus the amortization of intangible assets, the definition of every earlier statement), earnings from continuing operations
    before taxes, diluted EPS from continuing operations, the company's EPS excluding specified items, diluted shares, taxes."""
    s, i = row(p, r"Net Sales", nth)
    cx, j = row(p, r"Cost of products sold, excluding amortization expense", after=i)
    am, k = row(p, r"Amortization of intangible assets", after=i)
    assert j == i + 1 and k == i + 2, (p, "the cost lines follow net sales")
    end = next(n for n, l in enumerate(text(p).split("\n")) if n > i and l.startswith("Average Number")) + 2
    pre, _ = row(p, r"Earnings (\([Ll]oss\) )?from Continuing Operations before taxes", after=i, before=end)
    tax, _ = row(p, r"(Taxes on|Tax (\(benefit\) )?expense on|Tax expense \(benefit\) on) Earnings (\([Ll]oss\) )?from Continuing Operations",
                 after=i, before=end)
    try:
        eps, _ = jrow(p, r"Continuing Operations", i, end, prev=r"Diluted Earnings (\(Loss\) )?per Common Share from:")
    except AssertionError:
        eps, _ = row(p, r"Diluted Earnings (\([Ll]oss\) )?per Common Share from Continuing Operations", after=i, before=end)
    try:
        adj, _ = jrow(p, r"Continuing Operations", i, end,
                      prev=r"Diluted Earnings per Common Share, excluding Specified Items, as described below, from:")
    except AssertionError:
        adj, _ = jrow(p, r"Diluted Earnings per Common Share from Continuing Operations, excluding Specified Items, as described below",
                      i, end)
    sh, _ = jrow(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options( and Awards)?", i, end)
    return {"sales": s[:2], "cos": [a + b for a, b in zip(cx[:2], am[:2])], "cx": cx[:2], "am": am[:2], "pretax": pre[:2],
            "eps": eps[:2], "adj": adj[:2], "shares": sh[:2], "tax": tax[:2]}


def summary(p, nth=0):
    """The sales summary's 'Total' row (the company): (total $M, U.S. $M, international $M, total reported %, total operational %,
    U.S. %, international reported %, comparable operational %, layout). The column order is read from the header:
    B 'U.S. | Int'l | Total | U.S. | Operational | Reported | Operational | Reported' (to Q1 2016), C the same with reported before
    operational (Q2-Q4 2016), D 'U.S. | Int'l | Total | U.S. | Int'l | Total | U.S. | Int'l | Total' under 'Reported | Comparable
    Operational' (2017: reported growth, then comparable operational growth, which adds St. Jude Medical's prior-year sales and
    leaves out AMO: a pro forma basis, kept for display)."""
    t, i = row(p, r"Total( Sales)?", nth)
    lines = text(p).split("\n")
    hdr = lines[i - 1].replace("'", "’")
    quote(p, lines[i - 1])
    if hdr == "U.S. | Int’l | Total | U.S. | Operational | Reported | Operational | Reported":
        assert len(t) == 8, (p, t)
        return t[2], t[0], t[1], t[7], t[6], t[3], t[5], None, "B"
    if hdr == "U.S. | Int’l | Total | U.S. | Reported | Operational | Reported | Operational":
        assert len(t) == 8, (p, t)
        return t[2], t[0], t[1], t[6], t[7], t[3], t[4], None, "C"
    assert hdr == "U.S. | Int’l | Total | U.S. | Int’l | Total | U.S. | Int’l | Total" and len(t) == 9, (p, hdr, t)
    quote(p, lines[i - 2])
    assert lines[i - 2].startswith("Sales ") and lines[i - 2].endswith("| Reported | Comparable Operational"), lines[i - 2]
    return t[2], t[0], t[1], t[5], None, t[3], t[4], t[8], "D"


BASE_PRINTS = {(pr["fy"], pr["q"]): pr for pr in BASE["prints"]}
DIV_RE = (r"((?:On|on) [A-Z][a-z]+\.? \d+, 20\d\d, the board of directors of Abbott (?:declared the company’s quarterly (?:common )?"
          r"dividend of|increased the company’s quarterly (?:common )?dividend to) \$(0\.\d+) per share)")
PRINTS, GUIDES, divs_seen, FULL = [], [], [], {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    fy, qn = int(q[-4:]), int(q[1])
    st = statement_block(p, 0)
    tot_m, us_m, it_m, tot_pct, lc, us_pct, it_pct, comp, lay = summary(p, 0)
    if lay in "BC":
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}% reported, {lc:+.1f}% operational (the exchange effect "
                   f"is the difference)")
    else:
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}% reported, St. Jude Medical (acquired 2017-01-04) in as "
                   f"published; the release states no growth excluding exchange on that basis, so the reported growth is used as "
                   f"stated; its 'comparable operational' {comp:+.1f}% adds St. Jude Medical's prior-year sales and leaves out AMO (a "
                   f"pro forma basis, shown only)")
    if (fy, qn) == (2014, 3):
        lc_note += ("; both quarters from continuing operations as the release states them (the developed markets branded generics "
                    "business discontinued from this release; the year-ago quarter as the release restates it)")
    elif (fy, qn) >= (2014, 4):
        lc_note += ("; both quarters from continuing operations as the release states them (the developed markets branded generics "
                    "and animal health businesses discontinued; the year-ago quarter as the release restates it)")
    sales, cos, pre = st["sales"], st["cos"], st["pretax"]
    assert abs(tot_m - sales[0]) <= 1.0 and abs(us_m + it_m - tot_m) <= 1.0, (q, tot_m, us_m, it_m, sales)
    assert abs(pct(sales[0], sales[1]) - tot_pct) <= 0.15, (q, "the stated growth matches the statement")
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    raw = {"rev_m": round(sales[0], 3), "rev_prior_m": round(sales[1], 3), "cos_m": round(cos[0], 3), "cos_prior_m": round(cos[1], 3),
           "pretax_m": round(pre[0], 3), "pretax_prior_m": round(pre[1], 3), "diluted_shares_m": round(st["shares"][0], 3),
           "us_m": us_m, "us_stated_pct": us_pct, "intl_m": it_m, "intl_stated_pct": it_pct,
           "total_stated_pct": tot_pct, "fx_points": None, "lc_stated_pct": lc,
           "cos_excl_amort_m": st["cx"][0], "cos_excl_amort_prior_m": st["cx"][1], "amort_m": st["am"][0], "amort_prior_m": st["am"][1]}
    if lay == "D":
        raw["comparable_op_pct"] = comp
    nt = norm(text(p))
    dv = re.search(DIV_RE, nt) or re.search(r"(Abbott’s cash dividend of \$(0\.\d+) per share is payable [A-Z][a-z]+\.? \d+, 20\d\d, "
                                            r"to shareholders of record at the close of business on [A-Z][a-z]+\.? \d+, 20\d\d)", nt) \
        or re.search(r"(The board of directors also declared the company’s quarterly dividend of \$(0\.\d+) per share)", nt)
    assert dv, q            # (the Q4 2013 release states the payable rate, not a declaration: the rate already in force)
    quote(p, dv.group(1))
    rate = float(dv.group(2))
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; public before the open of {pub}",
          "period_end": f"{fy}-{QEND[qn]}",
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": round((sales[0] / sales[1] - 1) * 100, 1),
          "us_pct": us_pct, "intl_pct": it_pct,
          "geo_note": (f"total U.S. sales ${us_m:,.0f}M {us_pct:+.1f}%, international ${it_m:,.0f}M {it_pct:+.1f}% (the release's sales "
                       f"summary, reported, as stated; continuing operations)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "diluted_shares_m": round(st["shares"][0], 3),
          "lc_pct": tot_pct if lay == "D" else lc, "lc_note": lc_note,
          "cash_return_text": f"'{dv.group(1)}'",
          "next_print": nxt,
          "eps_note": (f"GAAP diluted EPS from continuing operations ${st['eps'][0]:.2f} against ${st['eps'][1]:.2f}; the company's EPS "
                       f"excluding specified items ${st['adj'][0]:.2f} against ${st['adj'][1]:.2f} (shown only: it also removes recurring "
                       f"intangible amortization, cost reduction and other costs)"),
          "cos_note": (f"cost of products sold is the line excluding amortization (${st['cx'][0]:,.0f}M, year-ago ${st['cx'][1]:,.0f}M) plus "
                       f"the amortization of intangible assets (${st['am'][0]:,.0f}M, year-ago ${st['am'][1]:,.0f}M), the definition of "
                       f"every earlier statement")}
    if qn == 4:                              # the full year: the release's twelve-month statement and sales summary
        fs = statement_block(p, 1)
        ftot, fus, fit, ftp, flc, fusp, fitp, _, _ = summary(p, 1)
        assert abs(ftot - fs["sales"][0]) <= 1.0, q
        FULL[fy] = fs
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": fs["eps"][0],
            "revenue_usd_b": round(fs["sales"][0] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": round(fs["shares"][0], 3),
            "normalization_note": (f"FY{fy % 100:02d} ${fs['eps'][0]:.2f} GAAP diluted EPS from continuing operations from the {q} "
                                   f"release (the company's ${fs['adj'][0]:.2f} excluding specified items also removes recurring items: "
                                   f"shown only)"),
            "pretax_margin": round(fs["pretax"][0] / fs["sales"][0] * 100, 2),
            "pretax_margin_note": (f"FY{fy % 100:02d} earnings from continuing operations before taxes ${fs['pretax'][0]:,.0f}M / net "
                                   f"sales ${fs['sales'][0]:,.0f}M ({q} release)"),
            "gross_margin": round((fs["sales"][0] - fs["cos"][0]) / fs["sales"][0] * 100, 2),
            "sales_growth": pct(fs["sales"][0], fs["sales"][1]),
            "us_pct": fusp, "intl_pct": fitp,
            "tax_rate": round(fs["tax"][0] / fs["pretax"][0], 4),
            "tax_note": f"FY{fy % 100:02d} taxes on earnings ${fs['tax'][0]:,.0f}M / pre-tax ${fs['pretax'][0]:,.0f}M"}
        if fy in SEL:                        # the 10-K that follows must report the same year
            h, s, cont, e = SEL[fy]
            assert abs(s[0] - fs["sales"][0]) < 0.6 and e[0] == fs["eps"][0] \
                and abs(STMT[fy]["shares"][0] - fs["shares"][0]) < 0.6, (q, "Q4 release vs 10-K")
    divs_seen.append((pr, rate, dv.group(1)))
    PRINTS.append(pr)

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: sales summary (total U.S. sales {r['us_stated_pct']:+.1f}%, international {r['intl_stated_pct']:+.1f}%, "
        f"total {r['total_stated_pct']:+.1f}% reported"
        + (f", {r['lc_stated_pct']:+.1f}% operational" if r["lc_stated_pct"] is not None else
           f", {r['comparable_op_pct']:+.1f}% comparable operational") +
        f"), consolidated statement of earnings (net sales ${r['rev_m']:,.1f}M vs ${r['rev_prior_m']:,.1f}M, cost of products sold, "
        f"earnings before taxes ${r['pretax_m']:,.1f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), the declared dividend")

# ── the Q4 prints that restate the year before: each release's twelve-month statement prints the prior year from continuing
#    operations on its new basis, replacing the vintage's figure from its date until the next 10-K (the FISV, CB and AMGN
#    'restates' reading); the Q4 2013 release's 2012 ($0.36, AbbVie discontinued) fails the one-off test and is excluded, so it
#    takes the years before it; the Q4 2014 release's 2013 ($1.26, the developed markets branded generics and animal health
#    businesses discontinued) passes it ──
for q, y in (("Q4 2013", 2012), ("Q4 2014", 2013)):
    pr = next(x for x in PRINTS if x["quarter"] == q)
    fs = FULL[y + 1]
    entry = {"eps_normalized": fs["eps"][1], "revenue_usd_b": round(fs["sales"][1] / 1000, 3),
             "diluted_shares_m": round(fs["shares"][1], 3),
             "note": f"FY{y % 100:02d} ${fs['eps'][1]:.2f} GAAP diluted EPS from continuing operations as the {q} release restates it"}
    if y == 2012:
        cont = next(c for c in row(PREL[q], r"Earnings (\(Loss\) )?from Continuing Operations", 1)[0][1:2])
        assert cont == 579 and fs["eps"][1] == 0.36, cont
        entry["excluded"] = (f"a distorted year on the restated basis: diluted EPS from continuing operations ${fs['eps'][1]:.2f} and "
                             f"earnings from continuing operations ${cont:,.0f}M (the {q} release, AbbVie discontinued), against the loss on "
                             f"extinguishment of debt the Q4 2012 release lists ('{DEBT_2012}'), which stays in continuing operations: the "
                             f"listed one-off exceeds the year's income on the latest filing that reports it (the AAPL FY2002 test, the OKE "
                             f"FY2001 and ABT 2001 reading); no figure excluding only it is published on this basis")
    pr["fy_actual"]["restates"] = {str(y): entry}

# ── the one-off tests of 2013-2016 (per share and after tax, on the specified items each Q4 release lists for the year). The
#    releases give only the year's net total, intangible amortization (recurring) among the items: 2013-2015 pass even with the
#    amortization counted as a one-off; 2016 fails even with it left out at its whole pre-tax amount (an upper bound on its
#    after-tax amount), so the year is distorted (the AAPL FY2002 test) and, as the latest year, it leaves with its own days ──
OFF = {
    "2013a": ("Q4 2013", r"2013 Net Earnings from Continuing Operations, excluding Specified Items, excludes net after-tax charges of \$806 "
                         r"million, or \$0\.51 per share, .*? as discussed in note 5\."),
    2013: ("Q4 2014", r"2013 Net Earnings from Continuing Operations, excluding Specified Items, excludes after-tax charges of \$609 "
                      r"million, or \$0\.38 per share, for intangible amortization expense, expenses associated with cost reduction "
                      r"initiatives, a philanthropic contribution to the Abbott Fund, and other costs, including integration and "
                      r"separation-related costs, partially offset by favorable tax adjustments, as discussed in note 1\."),
    2014: ("Q4 2014", r"2014 Net Earnings from Continuing Operations, excluding Specified Items, excludes net after-tax charges of \$1\.317 "
                      r"billion, or \$0\.86 per share, .*? from prior years\."),
    2015: ("Q4 2015", r"2015 Net Earnings from Continuing Operations, excluding Specified Items, excludes net after-tax charges of \$652 "
                      r"million, or \$0\.43 per share, .*? related to a business acquisition\."),
    2016: ("Q4 2016", r"2016 Net Earnings from Continuing Operations, excluding Specified Items, excludes net after-tax charges of \$2\.218 "
                      r"billion, or \$1\.49 per share, .*? from prior years\."),
}
ONE_OFF = {}
for y, (q, rx) in OFF.items():
    p = PREL[q]
    s_ = sentence(p, rx)
    per = float(re.search(r"or \$(\d\.\d\d) per share", s_).group(1))
    fs = FULL[int(q[-4:])]
    k = 0 if str(y)[:4] == q[-4:] else 1
    gaap, adj = fs["eps"][k], fs["adj"][k]
    assert round(gaap + per, 2) == adj, (y, gaap, per, adj)
    ONE_OFF[y] = (q, gaap, adj, per, s_)
assert all(ONE_OFF[y][1] >= ONE_OFF[y][2] / 2 for y in ("2013a", 2013, 2014, 2015))
q16 = "Q4 2016"
amort16 = FULL[2016]["am"][0]
items16 = float(re.search(r"\$(\d\.\d+) billion", ONE_OFF[2016][4]).group(1)) * 1000
cont16, _ = row(PREL[q16], r"Earnings (\(Loss\) )?from Continuing Operations", 1)
cont16 = cont16[0]
assert items16 - amort16 > cont16, ("2016 passes: decide again", items16, amort16, cont16)
EXCL_2016 = (f"a distorted year: GAAP diluted EPS from continuing operations ${ONE_OFF[2016][1]:.2f}, earnings from continuing operations "
             f"${cont16:,.0f}M ({q16} release), while the release lists ('{ONE_OFF[2016][4]}') net after-tax charges of ${items16:,.0f}M; "
             f"less intangible amortization (recurring) at its whole pre-tax ${amort16:,.0f}M, the rest of the "
             f"listed items (the foreign exchange loss related to Venezuela, the Mylan equity investment adjustment, acquisition "
             f"expenses and the deferred taxes on the pending AMO sale among them) exceed the year's income, so reported EPS is under "
             f"half the year's EPS without them (the AAPL FY2002 test); the company's ${ONE_OFF[2016][2]:.2f} also removes the recurring "
             f"amortization, so no figure excluding only one-offs is published; as the latest year it is excluded and its own days leave "
             f"the P/E window (the NKE FY2018 rule)")
pr16 = next(x for x in PRINTS if x["quarter"] == q16)
pr16["fy_actual"]["excluded"] = EXCL_2016
VINTAGES[2016]["eps_excluded"] = {"2016": EXCL_2016.replace(f"({q16} release)", f"({q16} release; FY2016 10-K, Item 6)")}
del VINTAGES[2016]["eps_normalized"]["2016"], VINTAGES[2016]["eps_sources"]["2016"]


def oneoff_text(y):
    q, g, a, per, _ = ONE_OFF[y]
    return f"{str(y)[:4]} ${g:.2f} against the company's ${a:.2f}: listed items ${per:.2f} a share net, intangible amortization included ({q} release)"


for fy, v in VINTAGES.items():
    v["normalization"] = (
        "diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (Item 6, restated without "
        "AbbVie from the FY2013 10-K" + (" and without the developed markets branded generics and animal health businesses from the "
                                           "FY2014 10-K" if fy >= 2014 else "") +
        "); the company's EPS 'excluding specified items' also removes intangible amortization, cost reduction and other costs, which "
        "recur, so it is shown only (the PFE, BMY and LLY rule); 2012 fails the one-off test on the restated basis (the debt "
        "extinguishment loss exceeds its continuing income), so the history starts with 2013; "
        + "; ".join(oneoff_text(y) for y in (["2013a"] if fy == 2013 else list(range(2013, min(fy, 2015) + 1))))
        + " (each reported EPS over half the year's EPS without every listed item, amortization included)"
        + ("; 2016 fails it (below)" if fy == 2016 else ""))
for y in ("2013a", 2013, 2014, 2015, 2016):
    SOURCES[{"Q4 2013": "AB49", "Q4 2014": "AB53", "Q4 2015": "AB57", "Q4 2016": "AB61"}[ONE_OFF[y][0]]]["supports"] += \
        f"; the {str(y)[:4]} specified items, after tax and per share: the one-off test"
SOURCES["AB49"]["supports"] += "; 2012 restated from continuing operations without AbbVie ($0.36), the one-off test"
SOURCES["AB53"]["supports"] += "; 2013 restated without the discontinued businesses ($1.26)"

# ── guides: the fiscal-year GAAP EPS range (the current-FY EPS), the adjusted (ongoing) range shown only ──
G = [  # (doc, fy, GAAP regex, adjusted regex with its range in groups 1-2, basis note)
    ("Q4 2013", 2014, r"Including these net specified items, projected earnings per share from continuing operations under Generally "
                      r"Accepted Accounting Principles \(GAAP\) would be \$1\.13 to \$1\.23 for the full year 2014\.",
     r"Abbott is issuing ongoing earnings-per-share guidance for the full-year 2014 of \$(2\.16) to \$(2\.26), representing "
     r"double-digit growth at the mid-point of the guidance range\.", None),
    ("Q1 2014", 2014, r"Projected full-year 2014 EPS from continuing operations under GAAP is \$1\.13 to \$1\.23\.",
     r"Abbott is confirming its full-year 2014 ongoing earnings-per-share guidance of \$(2\.16) to \$(2\.26), representing double-digit "
     r"growth at the mid-point of the guidance range\.", None),
    ("Q2 2014", 2014, r"Including net specified items and prior to the reclassification of the developed markets branded generics "
                      r"pharmaceuticals business as discontinued operations starting in the third quarter of 2014, projected earnings "
                      r"per share from continuing operations under Generally Accepted Accounting Principles \(GAAP\) would be \$1\.16 "
                      r"to \$1\.26 for the full year 2014\.",
     r"Abbott is raising its full-year 2014 ongoing earnings-per-share guidance range to \$(2\.19) to \$(2\.29) from \$2\.16 to \$2\.26, "
     r"representing double-digit growth at the mid-point of the range\.", None),
    ("Q3 2014", 2014, r"Projected full-year 2014 EPS under GAAP is \$1\.22 to \$1\.24, including results from both continuing and "
                      r"discontinued operations\.",
     r"Abbott is raising the mid-point and narrowing its full-year 2014 earnings-per-share guidance, excluding specified items, to "
     r"\$(2\.25) to \$(2\.27) from \$2\.19 to \$2\.29, representing double-digit growth\.",
     "the range includes the developed markets branded generics business, discontinued from this release: the same businesses as "
     "the FY2013 vintage's continuing operations and the earlier 2014 ranges, so used as published (decided here)"),
    ("Q4 2014", 2015, r"Projected full-year 2015 EPS for continuing operations under GAAP is \$1\.33 to \$1\.43\.",
     r"Abbott issues full-year 2015 EPS guidance for continuing operations, excluding specified items, of \$(2\.10) to \$(2\.20)\.", None),
    ("Q1 2015", 2015, r"Projected full-year 2015 EPS for continuing operations under GAAP is \$1\.33 to \$1\.43\.",
     r"Abbott’s full-year 2015 adjusted EPS guidance range for continuing operations remains unchanged at \$(2\.10) to \$(2\.20)\.", None),
    ("Q2 2015", 2015, r"Projected full-year 2015 EPS for continuing operations under GAAP is \$1\.50 to \$1\.60\.",
     r"Abbott’s full-year 2015 adjusted EPS guidance range for continuing operations remains unchanged at \$(2\.10) to \$(2\.20)\.", None),
    ("Q3 2015", 2015, r"Projected full-year 2015 EPS for continuing operations under GAAP is \$1\.59 to \$1\.61\.",
     r"Abbott narrowed its full-year 2015 adjusted EPS guidance range for continuing operations to \$(2\.14) to \$(2\.16)\.", None),
    ("Q4 2015", 2016, r"Projected full-year 2016 EPS under GAAP is \$1\.55 to \$1\.65\.",
     r"Abbott issues full-year 2016 adjusted EPS guidance range of \$(2\.10) to \$(2\.20)\.", None),
    ("Q1 2016", 2016, r"Projected full-year 2016 EPS for continuing operations under GAAP is \$1\.36 to \$1\.46\.",
     r"Abbott is raising its full-year 2016 adjusted EPS guidance range for continuing operations to \$(2\.14) to \$(2\.24) from \$2\.10 "
     r"to \$2\.20\.", None),
    ("Q2 2016", 2016, r"Abbott’s full-year 2016 EPS for continuing operations under GAAP is projected to be \$1\.26 to \$1\.36\.",
     r"[^.]*?adjusted EPS[^.]*?\$(2\.\d\d) to \$(2\.\d\d)[^.]*\.", None),
    ("Q3 2016", 2016, r"Abbott is adjusting its projected earnings per share from continuing operations under Generally Accepted "
                      r"Accounting Principles \(GAAP\) to \$0\.59 to \$0\.61 for the full year 2016\.",
     r"Abbott adjusted its full-year 2016 EPS guidance for continuing operations under GAAP to \$0\.59 to \$0\.61, and narrowed and "
     r"raised at the mid-point its full-year 2016 adjusted EPS for continuing operations to \$(2\.19) to \$(2\.21), exceeding its "
     r"initial guidance for the year\.", None),
    ("Q4 2016", 2017, r"Abbott is issuing full-year 2017 guidance for diluted earnings per share from continuing operations under Generally "
                      r"Accepted Accounting Principles \(GAAP\) of \$0\.92 to \$1\.02, including amortization and integration expenses "
                      r"related to the acquisition of St\. Jude Medical\.",
     r"Excluding specified items, projected adjusted diluted earnings per share from continuing operations would be \$(2\.40) to "
     r"\$(2\.50) for the full year 2017\.", None),
    ("Q1 2017", 2017, r"Abbott continues to project earnings per share from continuing operations under Generally Accepted Accounting "
                      r"Principles \(GAAP\) of \$0\.92 to \$1\.02, including amortization and integration expenses related to the "
                      r"acquisition of St\. Jude Medical\.",
     r"[^.]*?adjusted[^.]*?\$(2\.\d\d) to \$(2\.\d\d)[^.]*?2017[^.]*\.", None),
    ("Q2 2017", 2017, r"Abbott now projects diluted earnings per share from continuing operations under Generally Accepted Accounting "
                      r"Principles \(GAAP\) to be \$1\.03 to \$1\.13\.",
     r"Projected diluted earnings per share from continuing operations on an adjusted basis is now \$(2\.43) to \$(2\.53) for the full "
     r"year 2017\.", None),
    ("Q3 2017", 2017, r"Abbott now projects its earning per share from continuing operations under Generally Accepted Accounting "
                      r"Principles \(GAAP\) to be \$0\.97 to \$0\.99 for the full year 2017\.",
     r"Projected diluted earnings per share from continuing operations on an adjusted basis is now \$(2\.48) to \$(2\.50) for the full "
     r"year 2017, which represents an increase at the mid-point of the guidance range\.", None),
]
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
for doc, gfy, rg, ra, bnote in G:
    p = PREL[doc]
    pub, _ = dated(ACC[doc])
    g = {"fy": gfy, "published": pub, "source": SID[doc], "doc": f"{doc} release"}
    s_ = sentence(p, rg)
    v = [float(x) for x in re.findall(r"\$(\d\.\d\d)", s_)]
    g["eps_guide"], g["eps_quote"] = [v[-2], v[-1]], s_
    m = re.search(ra, norm(text(p)))
    assert m, (doc, ra)
    g["eps_adj"], g["eps_adj_quote"] = [float(m.group(1)), float(m.group(2))], quote(p, m.group(0))
    g["adj_why"] = "it also removes intangible amortization, besides cost reduction and other costs, which recur"
    if bnote:
        g["gaap_basis_note"] = bnote
    GUIDES.append(g)
for g in GUIDES:
    s = SOURCES[g["source"]]
    s["supports"] += (f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}, excluding specified items "
                      f"${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}")

# ── dividends: the quarterly rate each release states as declared, a rate first stated in a release counting from it ──
DIVS = []
last = BASE["dividends"][-1]["quarterly"]
for pr, rate, txt in divs_seen:
    if rate != last:
        DIVS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate,
                     "note": f"${rate:.3f} quarterly ('{txt}', {pr['quarter']} release)"})
        last = rate

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Assemble: every earlier fact unchanged, appended in publication order
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
F["_doc_2014_2017"] = (
    "2014-2017 appended by retro/generators/abt/gen_abt_1417.py from the filings accepted 2014-01-01 to 2017-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-22); every earlier fact unchanged "
    "(asserted). Vintages: the FY2013-FY2016 10-Ks, each year from the latest filing that reports it (restated without AbbVie, then "
    "without the developed markets branded generics and animal health businesses); 2012 fails the one-off test on that basis, so "
    "the history and the P/E window start with 2013 ('eps_first_excluded'); 2016 fails it as the latest year ('eps_excluded'). "
    "Prints: the Q4 2013 to Q3 2017 releases, every one accepted before the open; the Q4 2013 and Q4 2014 prints restate the prior "
    "year ('fy_actual.restates', 2012 with 'excluded'), the Q4 2016 print's year is excluded ('fy_actual.excluded'); 2017 prints "
    "state only reported and comparable operational growth ('comparable_op_pct', pro forma, shown only), so 'lc_pct' is the reported "
    "growth. Guides: GAAP EPS ranges (the current-FY EPS) and the adjusted ranges (shown only). Dividends: the first filing that "
    "states each quarterly rate.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += [VINTAGES[fy] for fy in sorted(VINTAGES)]
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVS
for k in ("rule_t", "events", "company_names", "splits", "price_basis", "ticker", "distributions"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2014-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_abt_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("ABT.json reproduced byte for byte" if same else "ABT.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["lc_pct"], pr["us_pct"], pr["intl_pct"], pr["gross_margin_bp"],
          pr["pretax_margin_bp"], pr["eps_q"], pr["eps_q_prior"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in F["history_vintages"][len(BASE0["history_vintages"]):]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["revenue_usd_b"], v["diluted_shares_m"])
for g in GUIDES:
    print(g["doc"], g["fy"], g["published"], g["eps_guide"], g["eps_adj"])
for d in DIVS:
    print(d["published"], d["quarterly"])
