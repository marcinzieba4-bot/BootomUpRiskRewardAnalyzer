#!/usr/bin/env python3
"""
Extend retro/facts/ABT.json (Abbott Laboratories, NYSE: ABT, CIK 1800) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from Abbott's own filings.

    python3 -I retro/generators/abt/gen_abt.py FILINGS_DIR             # the 2008-2009 sheet (the base of the base)
    python3 -I retro/generators/abt/gen_abt_1013.py FILINGS_DIR        # appends 2010-2013
    python3 -I retro/generators/abt/gen_abt_1417.py FILINGS_DIR        # appends 2014-2017
    python3 -I retro/generators/abt/gen_abt_1821.py FILINGS_DIR        # appends 2018-2021
    python3 -I retro/generators/abt/gen_abt_2226.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_abt_2226.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1800 DIR
    python3 retro/tools/edgar.py fetch 1800 DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/ABT.json as gen_abt_1821.py writes it (the 2008-2021 sheet): every earlier source, vintage, print, guide,
dividend, distribution and the rule-T block are asserted unchanged, and this script only appends. As before, every raw figure is
read from its own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_abt_2226.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the session, that
day. Only filings accepted on or before 2026-12-18 are read. --check compares the output with the committed fact sheet (which must
then hold the 2022-2026 facts: the base is cut back first).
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
CUT = "2026-12-18"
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
if CHECK:      # the committed sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 85},
            **{k: [x for x in BASE[k] if x["published"] < "2022-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2022_2026", None)
    BASE.pop("deals", None)
    BASE.pop("theme_quotes", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2022-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 85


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
    return re.sub(r"\s*\((\d|[a-z])\)$", "", l.split("|")[0].replace("\u200b", "").strip().rstrip("*").strip())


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
# 1. The FY2021-FY2025 10-Ks: five history vintages, each the statement of earnings' three years (Item 6 reserved or absent),
#    the earlier years carried from the latest earlier vintage
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2021: "0001104659-22-025141", 2022: "0001628280-23-004026", 2023: "0001628280-24-005348", 2024: "0001628280-25-007110",
        2025: "0001628280-26-010185"}
TENK_ID = {2021: "AB86", 2022: "AB87", 2023: "AB88", 2024: "AB89", 2025: "AB90"}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Abbott Laboratories FY{fy} 10-K",
                   "history vintage: statement of earnings (no selected financial data: the statement's three years), statement of "
                   "cash flows, segment and geographic notes, Items 1, 1A and 7") for fy, acc in TENK.items()}
ZW = "\u200b"


def years_row(lines, k):
    """the first line from k holding nothing but years (zero-width cells dropped)"""
    for l in lines[k:k + 8]:
        ys = re.findall(r"\b(20\d\d)\b", l)
        if len(ys) >= 3 and re.fullmatch(r"[\s|20-9" + ZW + r"]*", l.replace("(in millions)", "")):
            return [int(y) for y in ys]
    raise AssertionError(k)


def statement(fy):
    """The consolidated statement of earnings (three years, newest first): net sales, cost of products sold (the line excluding
    amortization plus the amortization), earnings before taxes, taxes, earnings (from continuing operations to the FY2022 10-K; net
    earnings from FY2023, no discontinued operation), diluted EPS (from continuing operations where the statement splits it), shares."""
    p = P10K[fy]
    lines = text(p).split("\n")
    s, i = row(p, r"Net Sales")
    assert years_row(lines, i - 3) == [fy, fy - 1, fy - 2], (fy, "statement header")
    cx, _ = row(p, r"Cost of products sold, excluding amortization of intangible assets", after=i, before=i + 4)
    am, _ = row(p, r"Amortization of intangible assets", after=i, before=i + 5)
    pre, _ = row(p, r"Earnings (from Continuing Operations )?[Bb]efore Taxes", after=i)
    tax, _ = row(p, r"Taxes on Earnings( from Continuing Operations)?", after=i)
    if fy <= 2022:
        cont, _ = row(p, r"Earnings from Continuing Operations", after=i)
        dh = next(j for j, l in enumerate(lines) if j > i and label(l).startswith("Diluted Earnings Per Common Share"))
        eps, _ = row(p, r"Continuing Operations", after=dh, before=dh + 3)
    else:
        assert "Discontinued Operations" not in "\n".join(lines[i:i + 30]), (fy, "a discontinued operation: read it")
        cont, _ = row(p, r"Net Earnings", after=i)
        eps, _ = row(p, r"Diluted Earnings Per Common Share", after=i)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options", after=i)
    return {"sales": s[:3], "cos": [a + b for a, b in zip(cx[:3], am[:3])], "am": am[:3], "pretax": pre[:3], "tax": tax[:3],
            "cont": cont[:3], "eps": eps[:3], "shares": sh[:3]}


STMT = {fy: statement(fy) for fy in TENK}
for fy, p in P10K.items():          # no selected financial data: Item 6 is reserved (FY2022 on) or absent (FY2021)
    t = text(p)
    assert "SELECTED FINANCIAL DATA" not in t.upper(), fy
    assert (fy == 2021 and "ITEM 6" not in t.replace("Item 601", "")) or "ITEM 6. [RESERVED]" in t, fy
# no year is restated: each filing's figure for a year equals the other filings' and the base's FY2020 vintage
V20 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY20")
for fy, st in STMT.items():
    for j in range(3):
        y = fy - j
        for f2, st2 in STMT.items():
            if f2 - 2 <= y <= f2:
                k = f2 - y
                assert st2["eps"][k] == st["eps"][j] and abs(st2["sales"][k] - st["sales"][j]) < 0.6 \
                    and abs(st2["shares"][k] - st["shares"][j]) < 0.6 and abs(st2["pretax"][k] - st["pretax"][j]) < 0.6, (fy, f2, y)
        if str(y) in V20["eps_gaap"]:
            assert V20["eps_gaap"][str(y)] == st["eps"][j] and abs(V20["revenue_usd_b"][str(y)] * 1000 - st["sales"][j]) < 0.6 \
                and abs(V20["diluted_shares_m"][str(y)] - st["shares"][j]) < 0.6, (fy, y)

GEO, CASH, THEME = {}, {}, {}
THEME_WORDS = ("cloud", "e-commerce", "ecommerce", "streaming", "greenhouse", "oil and gas", "refiner", "petroleum",
               "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc", "generative", "glp-1", "glp1", "obesity",
               "weight loss", "weight-loss", "semaglutide", "tirzepatide")
AI_RX = (r"Further, the development of new technologies, including disruptive technologies such as artificial intelligence, healthcare "
         r"products and medicines, and the development of new treatments for disease could significantly change the competitive "
         r"landscape of the healthcare industry and negatively impact the demand for certain Abbott products\.")
for fy, p in P10K.items():
    lines = text(p).split("\n")
    g = [k for k, l in enumerate(lines) if "Net Sales to External" in l and "Operating Earnings" not in l][-1]
    us, _ = row(p, r"United States", after=g)
    co, _ = row(p, r"Consolidated", after=g)
    GEO[fy] = (us[:3], co[:3])
    assert all(abs(c - x) < 1.0 for c, x in zip(co[:3], STMT[fy]["sales"])), (fy, "geography adds to net sales")
    ocf, j = row(p, r"Net Cash From Operating Activities( of Continuing Operations)?")
    capex, _ = row(p, r"Acquisitions of property and equipment", after=j)
    rep, _ = row(p, r"Purchases of common shares", after=j)
    cash, _ = row(p, r"Cash and Cash Equivalents, End of Year", after=j)
    CASH[fy] = {"ocf": ocf[0], "capex": capex[0], "rep": rep[0], "cash": cash[0]}
    low = text(p).lower()
    assert "cyclical" not in low, (fy, "a 10-K calls the business cyclical: decide the kind first")
    for w in THEME_WORDS:
        assert w not in low, (fy, w, "a 10-K names a live theme's subject: read it first")
    ai = low.count("artificial intelligence")
    assert ai == (1 if fy == 2025 else 0), (fy, ai, "AI words: read them")
    THEME[fy] = sentence(p, AI_RX) if ai else None

SEG_NAMES = {"Established Pharmaceuticals": "Established Pharmaceutical Products", "Nutritionals": "Nutritional Products",
             "Diagnostics": "Diagnostic Products", "Medical Devices": "Medical Devices",
             "Established Pharmaceutical Products": "Established Pharmaceutical Products", "Nutritional Products": "Nutritional Products",
             "Diagnostic Products": "Diagnostic Products"}


def segments(fy):
    """The segment note's net sales to external customers: every reportable segment row, Other, the total asserted (to the FY2023
    10-K a table of net sales and operating earnings closed by 'Total Reportable Segments'; from the FY2024 10-K one with cost and
    expense columns closed by 'Total', then 'Other' and 'Net sales')."""
    p = P10K[fy]
    lines = text(p).split("\n")
    h = next(j for j, l in enumerate(lines) if "Net Sales to External Customers" in l and "Operating Earnings" in l)
    k = next(j for j in range(h, len(lines)) if label(lines[j]) in ("Total Reportable Segments", "Total"))
    out = []
    for j in range(h + 1, k):
        lab = label(lines[j])
        if "|" not in lines[j] or lab not in SEG_NAMES:
            continue
        v = cells(lines[j])
        quote(p, lines[j])
        out.append([SEG_NAMES[lab], v[0], v[1]])
    tot = cells(lines[k])
    quote(p, lines[k])
    other, ko = row(p, r"Other", after=k, before=k + 3)
    ns, _ = row(p, r"(Total|Net sales)", after=ko, before=ko + 3)
    assert len(out) == 4 and abs(sum(o[1] for o in out) - tot[0]) <= 2 and abs(tot[0] + other[0] - ns[0]) <= 1 \
        and abs(ns[0] - STMT[fy]["sales"][0]) <= 1, (fy, out, tot, other, ns)
    out.append(["Other", other[0], other[1]])
    return out


WHY = {
    "business": r"Abbott Laboratories is an Illinois corporation, incorporated in 1900\. Abbott['’]s\*? principal business is the "
                r"discovery, development, manufacture, and sale of a broad and diversified line of health ?care products\.",
    "patent": r"The expiration of licenses and patent protection can affect the future revenues and operating income of Abbott\.",
}
CLIMATE = r"global climate change, extreme weather and natural disasters"
DIVY = {fy: r"Abbott declared dividends of \$(\d\.\d+) per share in " + str(fy) + r" (?:compared to|and) \$(\d\.\d+) per share in "
        + str(fy - 1) + r", an increase of (?:approximately )?[\d.]+ percent\." for fy in TENK}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases: the Q4 2021 to Q3 2026 prints and their guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2021", "0001104659-22-007648", "AB91", "Q1 2022 print (mid-April)"),
    ("Q1 2022", "0001104659-22-047560", "AB92", "Q2 2022 print (mid-July)"),
    ("Q2 2022", "0001104659-22-081006", "AB93", "Q3 2022 print (mid-October)"),
    ("Q3 2022", "0001628280-22-026588", "AB94", "Q4 2022 print (late January)"),
    ("Q4 2022", "0001628280-23-001516", "AB95", "Q1 2023 print (mid-April)"),
    ("Q1 2023", "0001628280-23-012020", "AB96", "Q2 2023 print (mid-July)"),
    ("Q2 2023", "0001628280-23-025156", "AB97", "Q3 2023 print (mid-October)"),
    ("Q3 2023", "0001628280-23-034544", "AB98", "Q4 2023 print (late January)"),
    ("Q4 2023", "0001628280-24-002009", "AB99", "Q1 2024 print (mid-April)"),
    ("Q1 2024", "0001628280-24-016497", "AB100", "Q2 2024 print (mid-July)"),
    ("Q2 2024", "0001628280-24-032182", "AB101", "Q3 2024 print (mid-October)"),
    ("Q3 2024", "0001628280-24-042893", "AB102", "Q4 2024 print (late January)"),
    ("Q4 2024", "0001628280-25-002092", "AB103", "Q1 2025 print (mid-April)"),
    ("Q1 2025", "0001628280-25-017924", "AB104", "Q2 2025 print (mid-July)"),
    ("Q2 2025", "0001628280-25-035135", "AB105", "Q3 2025 print (mid-October)"),
    ("Q3 2025", "0001628280-25-045049", "AB106", "Q4 2025 print (late January)"),
    ("Q4 2025", "0001628280-26-002982", "AB107", "Q1 2026 print (mid-April)"),
    ("Q1 2026", "0001628280-26-025365", "AB108", "Q2 2026 print (mid-July)"),
    ("Q2 2026", "0001628280-26-048377", "AB109", "Q3 2026 print (mid-October)"),
    ("Q3 2026", "0001628280-26-066601", "AB110", "Q4 2026 print (late January)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Abbott {q} earnings release (8-K Item 2.02, Exhibit 99.1)", "")
        for q, acc, sid, _ in REL}
# the 8-K of 2022-02-18 (Item 7.01, the voluntary infant formula recall): an adjusted 'at least' figure confirmed (text only)
RECALL = "0001104659-22-025072"
PRECALL = source("AB111", RECALL, "eightk", "8-K__*.rows.txt", "Abbott 8-K (Item 7.01): the voluntary recall of Similac-brand powder "
                 "infant formulas made in Sturgis, Michigan", "the FY2022 adjusted EPS guide 'at least $4.70' confirmed (a bound, text only)")
# the Exact Sciences acquisition (agreed 2025-11-20, completed 2026-03-23) and the intended Nutrition separation (2026-10-21): text
DEAL_DOCS = [("AB112", "0001104659-25-114422", "EX-99.1__*.rows.txt", "Abbott 8-K (Items 1.01, 7.01, 8.01): the agreement to acquire Exact "
              "Sciences, Exhibit 99.1", "agreed", r"Under the terms of the agreement, Abbott will acquire all outstanding shares of Exact "
              r"Sciences for \$105 per common share in cash, at a total equity value of approximately \$21 billion and an estimated "
              r"enterprise value of \$23 billion\."),
             ("AB113", "0001104659-26-033079", "EX-99.1__*.rows.txt", "Abbott 8-K (Item 8.01): 'Abbott completes acquisition of Exact "
              "Sciences', Exhibit 99.1", "completed", r"ABBOTT PARK, Ill\., March 23, 2026— Abbott \(NYSE: ABT\) today announced it has "
              r"completed the acquisition of Exact Sciences, establishing Abbott as a leader in fast-growing cancer screening and "
              r"diagnostics segments and enabling the company to serve millions of additional people\."),
             ("AB114", "0001104659-26-117587", "EX-99.1__*.rows.txt", "Abbott 8-K (Item 8.01): the intended separation of the Nutrition "
              "business, Exhibit 99.1", "intention", r"Abbott expects to complete the transaction by the end of 2027, subject to customary "
              r"conditions, including regulatory approvals, the effectiveness of a registration statement on Form 10 and final approval "
              r"by the Abbott Board of Directors\.")]
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def lines_of(p):
    return text(p).split("\n")


def statement_block(p, nth):
    """The nth consolidated statement of earnings in a release (the quarter, then the year to date or full year): net sales, cost of
    products sold (the line excluding amortization plus the amortization of intangible assets), earnings before taxes, taxes, diluted
    EPS (from continuing operations in the Q4 2021 release, the only one with discontinued operations), the company's EPS excluding
    specified items, diluted shares. A label wrapped onto two lines is read with the line after it."""
    s, i = row(p, r"Net Sales", nth)
    cx, j = row(p, r"Cost of products sold, excluding amortization expense", after=i)
    am, k = row(p, r"Amortization of intangible assets", after=i)
    assert j == i + 1 and k == i + 2, (p, "the cost lines follow net sales")
    L = lines_of(p)
    end = next(n for n in range(i, len(L)) if L[n].startswith("Average Number")) + 2
    blk = []                                  # (index, label, line) with wrapped labels joined
    n = i
    while n < end:
        l = L[n]
        if "|" not in l and n + 1 < end and "|" in L[n + 1] and not l.rstrip().endswith(":"):
            blk.append((n + 1, (l.strip() + " " + label(L[n + 1])).replace("  ", " "), L[n + 1], l))
            n += 2
            continue
        blk.append((n, label(l) if "|" in l else l.strip(), l, None))
        n += 1
    key = lambda x: re.sub(r"[\s,]", "", x).lower()

    def pick(test):
        hit = [b for b in blk if "|" in b[2] and test(key(b[1]), b)]
        assert hit, (p, "statement row")
        b = hit[0]
        quote(p, b[2])
        if b[3]:
            quote(p, b[3])
        return cells(b[2])
    pre = pick(lambda t, b: re.fullmatch(r"earnings(\(loss\))?(fromcontinuingoperations)?beforetaxes", t))
    tax = pick(lambda t, b: re.fullmatch(r"(taxeson|taxexpenseon)earnings(fromcontinuingoperations)?", t))
    cont_eps = [b for b in blk if key(b[1]) == "continuingoperations" and "|" in b[2]]
    if cont_eps:                              # Q4 2021: 'Diluted Earnings per Common Share from:' / 'Continuing Operations'
        hdr = next(b for b in blk if key(b[1]).startswith("dilutedearningspercommonsharefrom:"))
        eps_b = next(b for b in cont_eps if b[0] > hdr[0])
        quote(p, eps_b[2])
        eps = cells(eps_b[2])
    else:
        eps = pick(lambda t, b: t == "dilutedearningspercommonshare")
    adj = pick(lambda t, b: t.startswith("dilutedearningspercommonshare") and "excludingspecifieditems" in t)
    sh = pick(lambda t, b: t.startswith("averagenumberofcommonsharesoutstandingplusdilutivecommonstockoptions"))
    return {"sales": s[:2], "cos": [a + b for a, b in zip(cx[:2], am[:2])], "cx": cx[:2], "am": am[:2], "pretax": pre[:2],
            "eps": eps[:2], "adj": adj[:2], "shares": sh[:2], "tax": tax[:2]}


def summary(p, nth=0):
    """The release's sales summary for the company. Returns a dict: total, U.S. and international sales ($M), the stated reported
    growth (total, U.S., international), the stated growth excluding exchange that BASE reads ('lc'), its kind, and the layout.
    E (Q4 2021 to Q4 2022): 'Sales 4Q21 | Reported | Organic' over 'U.S. | Int'l | Total' three times, the 'Total' row;
    F (Q1 2023 to Q4 2025): a column per segment, 'Total Company' first: the sales rows, then '% Change vs.' rows for U.S.,
    International and Total reported, the 'Organic' row (the company's organic growth: excluding exchange and the business exits and
    acquisitions each release names; COVID-19 testing sales in) and 'Organic (excluding COVID-19 tests)' (shown only);
    G (from Q1 2026): '% Change vs.' rows, then 'Total reported excl. foreign exchange impact' (the company's growth excluding
    exchange, Exact Sciences in as published: read) and 'Comparable sales growth' (with Exact Sciences' prior-year sales: pro forma,
    shown only)."""
    L = lines_of(p)
    hdr_e = [i for i, l in enumerate(L) if re.fullmatch(r"Sales (\dQ\d\d|12M\d\d|\d\dM\d\d|[69]M\d\d|1H\d\d) \| Reported \| Organic", l.strip())]
    hdr_f = [i for i, l in enumerate(L) if re.match(r"Sales (\dQ\d\d|12M\d\d|9M\d\d|6M\d\d|1H\d\d) \(\$ in millions\) \| Total Company \| "
                                                    r"Nutrition \| Diagnostics \| Established Pharmaceuticals \| Medical Devices", l)]
    if hdr_e and not hdr_f:
        # the company rows: the 'Total' row (a footnote digit after it) followed by the segments, not a segment's own table
        i = [h + 2 for h in hdr_e if re.fullmatch(r"Total( Sales)?( \d)?", label(L[h + 2])) and label(L[h + 3]) == "Nutrition"][nth]
        t, _ = row(p, r"Total( Sales)?( \d)?", after=i, before=i + 1)
        quote(p, L[i - 1])
        quote(p, L[i - 2])
        assert L[i - 1].replace("'", "’") == "U.S. | Int’l | Total | U.S. | Int’l | Total | U.S. | Int’l | Total" and len(t) == 9, (p, t)
        assert L[i - 2].startswith("Sales ") and L[i - 2].endswith("| Reported | Organic"), L[i - 2]
        return dict(tot=t[2], us=t[0], it=t[1], tot_pct=t[5], us_pct=t[3], it_pct=t[4], lc=t[8], org_us=t[6], org_it=t[7],
                    lay="E", fx=None, org_xcovid=None, comparable=None)
    h = hdr_f[nth]
    quote(p, L[h])
    nxt = next((j for j in range(h + 1, len(L)) if re.match(r"Sales \S+ \(\$ in millions\) \|", L[j]) or L[j].startswith("Page ")), len(L))
    blk = [(j, label(L[j]), L[j]) for j in range(h + 1, nxt) if "|" in L[j]]
    chg = next(j for j in range(h + 1, nxt) if L[j].startswith("% Change vs."))
    quote(p, L[chg])

    def first(lab, after=h, before=nxt):
        b = next(x for x in blk if after < x[0] < before and x[1] == lab)
        quote(p, b[2])
        return cells(b[2])[0]
    tot, us, it = first("Total reported", before=chg), first("U.S.", before=chg), first("International", before=chg)
    us_pct, it_pct, tot_pct = first("U.S.", after=chg), first("International", after=chg), first("Total reported", after=chg)
    labs = [x[1] for x in blk if x[0] > chg]
    if "Total reported excl. foreign exchange impact" in labs:
        lc, comp = first("Total reported excl. foreign exchange impact", after=chg), first("Comparable sales growth", after=chg)
        return dict(tot=tot, us=us, it=it, tot_pct=tot_pct, us_pct=us_pct, it_pct=it_pct, lc=lc, org_us=None, org_it=None,
                    lay="G", fx=None, org_xcovid=None, comparable=comp)
    lc = first("Organic", after=chg)
    fx = first("Impact of foreign exchange", after=chg)
    xc = next((cells(x[2])[0] for x in blk if x[0] > chg and x[1].startswith("Organic") and "excluding COVID" in x[1]), None)
    return dict(tot=tot, us=us, it=it, tot_pct=tot_pct, us_pct=us_pct, it_pct=it_pct, lc=lc, org_us=None, org_it=None,
                lay="F", fx=fx, org_xcovid=xc, comparable=None)


ORG_RX = (r"Management believes that measuring sales growth rates on an organic basis, which excludes .{10,300}?,? is an appropriate way "
          r"for investors to best understand the core underlying performance of the business\.",
          r"Organic sales growth excludes the impact of foreign exchange\.",
          r"Management believes that measuring sales growth rates on an organic basis is an appropriate way for investors to best "
          r"understand the underlying performance of the business\.",
          r"Comparable sales growth includes the prior and current year sales of Exact Sciences, [^.]*?\. Comparable sales growth excludes "
          r"the impact of foreign exchange and revenue in both the prior and current year related to compensation payments that "
          r"Abbott['’]s Structural Heart business received as part of a multi-year agreement with a competitor\.")
DIV_RE = (r"((?:On|on) [A-Z][a-z]+\.? \d+, 20\d\d, the board of directors of Abbott (?:declared the company['’]s quarterly (?:common )?"
          r"dividend of|increased the company['’]s quarterly (?:common )?dividend to) \$(0\.\d+) per share)")
PRINTS, GUIDES, divs_seen, FULL = [], [], [], {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    fy, qn = int(q[-4:]), int(q[1])
    st = statement_block(p, 0)
    S = summary(p, 0)
    nt = norm(text(p))
    odef = next((quote(p, m.group(0)) for r in ORG_RX for m in [re.search(r, nt)] if m), None)
    assert odef, (q, "the release's definition of its growth measure")
    if S["lay"] == "E":
        lc_note = (f"the release's sales summary: total sales {S['tot_pct']:+.1f}% reported, {S['lc']:+.1f}% organic (U.S. "
                   f"{S['org_us']:+.1f}%, international {S['org_it']:+.1f}%), the company's growth excluding exchange as stated ('{odef}')")
    elif S["lay"] == "F":
        lc_note = (f"the release's sales summary: total sales {S['tot_pct']:+.1f}% reported, exchange {S['fx']:+.1f} points, "
                   f"{S['lc']:+.1f}% organic, the company's growth excluding exchange as stated ('{odef}')"
                   + (f"; organic excluding COVID-19 tests {S['org_xcovid']:+.1f}% (it leaves out a product line's continuing sales: "
                      f"shown only)" if S["org_xcovid"] is not None else ""))
    else:
        lc_note = (f"the release's sales summary: total sales {S['tot_pct']:+.1f}% reported, {S['lc']:+.1f}% 'Total reported excl. "
                   f"foreign exchange impact' (Exact Sciences, acquired 2026-03-23, in as published: the company's growth excluding "
                   f"exchange as stated); its comparable sales growth {S['comparable']:+.1f}% adds Exact Sciences' prior-year sales "
                   f"('{odef}'): a pro forma basis, shown only")
    sales, cos, pre = st["sales"], st["cos"], st["pretax"]
    assert abs(S["tot"] - sales[0]) <= 1.0 and abs(S["us"] + S["it"] - S["tot"]) <= 1.0, (q, S, sales)
    assert abs(pct(sales[0], sales[1]) - S["tot_pct"]) <= 0.15, (q, "the stated growth matches the statement")
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    raw = {"rev_m": round(sales[0], 3), "rev_prior_m": round(sales[1], 3), "cos_m": round(cos[0], 3), "cos_prior_m": round(cos[1], 3),
           "pretax_m": round(pre[0], 3), "pretax_prior_m": round(pre[1], 3), "diluted_shares_m": round(st["shares"][0], 3),
           "us_m": S["us"], "us_stated_pct": S["us_pct"], "intl_m": S["it"], "intl_stated_pct": S["it_pct"],
           "total_stated_pct": S["tot_pct"], "fx_points": None, "lc_stated_pct": S["lc"],
           "cos_excl_amort_m": st["cx"][0], "cos_excl_amort_prior_m": st["cx"][1], "amort_m": st["am"][0], "amort_prior_m": st["am"][1],
           "summary_layout": S["lay"]}
    if S["lay"] == "E":
        raw["organic_us_pct"], raw["organic_intl_pct"] = S["org_us"], S["org_it"]
    elif S["lay"] == "F":
        raw["fx_stated_points"], raw["organic_ex_covid_pct"] = S["fx"], S["org_xcovid"]
    else:
        raw["comparable_pct"] = S["comparable"]
    dv = re.search(DIV_RE, nt)
    assert dv, q
    quote(p, dv.group(1))
    rate = float(dv.group(2))
    pr = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid,
          "release": dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; public before the open of {pub}",
          "period_end": f"{fy}-{QEND[qn]}",
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": round((sales[0] / sales[1] - 1) * 100, 1),
          "us_pct": S["us_pct"], "intl_pct": S["it_pct"],
          "geo_note": (f"total U.S. sales ${S['us']:,.0f}M {S['us_pct']:+.1f}%, international ${S['it']:,.0f}M {S['it_pct']:+.1f}% (the "
                       f"release's sales summary, reported, as stated)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "diluted_shares_m": round(st["shares"][0], 3),
          "lc_pct": S["lc"], "lc_note": lc_note,
          "cash_return_text": f"'{dv.group(1)}'",
          "next_print": nxt,
          "eps_note": (f"GAAP diluted EPS ${st['eps'][0]:.2f} against ${st['eps'][1]:.2f}; the company's EPS excluding specified items "
                       f"${st['adj'][0]:.2f} against ${st['adj'][1]:.2f} (shown only: it also removes recurring intangible amortization, "
                       f"cost reduction and other costs)"),
          "cos_note": (f"cost of products sold is the line excluding amortization (${st['cx'][0]:,.0f}M, year-ago ${st['cx'][1]:,.0f}M) plus "
                       f"the amortization of intangible assets (${st['am'][0]:,.0f}M, year-ago ${st['am'][1]:,.0f}M), the definition of "
                       f"every earlier statement; the year-ago quarter as this release prints it")}
    if qn == 4:                              # the full year: the release's twelve-month statement and sales summary
        fs = statement_block(p, 1)
        F2 = summary(p, 1)
        assert abs(F2["tot"] - fs["sales"][0]) <= 1.0, q
        FULL[fy] = fs
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": fs["eps"][0],
            "revenue_usd_b": round(fs["sales"][0] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": round(fs["shares"][0], 3),
            "normalization_note": (f"FY{fy % 100:02d} ${fs['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's "
                                   f"${fs['adj'][0]:.2f} excluding specified items also removes recurring items: shown only)"),
            "pretax_margin": round(fs["pretax"][0] / fs["sales"][0] * 100, 2),
            "pretax_margin_note": (f"FY{fy % 100:02d} earnings before taxes ${fs['pretax'][0]:,.0f}M / net sales ${fs['sales'][0]:,.0f}M "
                                   f"({q} release)"),
            "gross_margin": round((fs["sales"][0] - fs["cos"][0]) / fs["sales"][0] * 100, 2),
            "sales_growth": pct(fs["sales"][0], fs["sales"][1]),
            "us_pct": F2["us_pct"], "intl_pct": F2["it_pct"],
            "tax_rate": round(fs["tax"][0] / fs["pretax"][0], 4),
            "tax_note": f"FY{fy % 100:02d} taxes on earnings ${fs['tax'][0]:,.0f}M / pre-tax ${fs['pretax'][0]:,.0f}M"}
        if fy in STMT:                       # the 10-K that follows must report the same year
            assert abs(STMT[fy]["sales"][0] - fs["sales"][0]) < 0.6 and STMT[fy]["eps"][0] == fs["eps"][0] \
                and abs(STMT[fy]["shares"][0] - fs["shares"][0]) <= 1.0, (q, "Q4 release vs 10-K", STMT[fy], fs)
            # (the Q4 2025 release prints 1,749 million diluted shares for 2025, the FY2025 10-K 1,748: each as published, the 10-K's
            # from its own date)
        prior = STMT[fy - 1]["eps"][0] if fy - 1 in STMT else V20["eps_gaap"][str(fy - 1)]
        assert fs["eps"][1] == prior, (q, "the release's prior year equals the 10-K's: no restatement")
    divs_seen.append((pr, rate, dv.group(1)))
    PRINTS.append(pr)

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: sales summary (total U.S. sales {r['us_stated_pct']:+.1f}%, international {r['intl_stated_pct']:+.1f}%, "
        f"total {r['total_stated_pct']:+.1f}% reported, {r['lc_stated_pct']:+.1f}% "
        + {"E": "organic", "F": "organic", "G": "excluding exchange"}[r["summary_layout"]] +
        f"), consolidated statement of earnings (net sales ${r['rev_m']:,.1f}M vs ${r['rev_prior_m']:,.1f}M, cost of products sold, "
        f"earnings before taxes ${r['pretax_m']:,.1f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), the declared dividend")

# ── the one-off tests of 2021-2025 (per share and after tax, on the specified items each Q4 release lists for the year, the 2016
#    reading, intangible amortization left out as recurring): the 'Details of Specified Items' table gives each column's pre-tax
#    amount and the items' net tax line, so the amortization's after-tax amount lies between its whole pre-tax amount less the whole
#    tax line and its whole pre-tax amount; both ends are tested. 2024's 'non-cash valuation allowance adjustments' ($7.497 billion,
#    a tax benefit the release lists) meet the mirror test at both ends; 2021-2023 and 2025 pass ──
def details(q, fy):
    p = PREL[q]
    L = lines_of(p)
    h = next(i for i, l in enumerate(L) if l.strip() == "Details of Specified Items"
             and re.fullmatch(rf"(Twelve Months|Year) Ended December 31, {fy}", L[i + 1].strip()))
    quote(p, L[h + 1])
    hdr = L[h + 4]
    quote(p, hdr)
    assert hdr.split("|")[2].replace(" ", "").strip() == "IntangibleAmortization" and hdr.split("|")[4].strip().startswith("Total"), (q, hdr)
    pre, i = row(p, r"Earnings (from Continuing Operations )?before taxes", after=h, before=h + 12)
    tax, _ = row(p, r"(Taxes on Earnings|Tax expense on Earnings from Continuing Operations)", after=i, before=i + 2)
    assert "(d)" in lines_of(p)[i + 1], (q, "the tax line is the specified items' (d)")
    net, _ = row(p, r"(Net Earnings|Earnings from Continuing Operations)", after=i, before=i + 3)
    eps, _ = row(p, r"Diluted Earnings per Share( from Continuing Operations)?", after=i, before=i + 4)
    assert abs(pre[4] - tax[0] - net[0]) <= 1 and abs(sum(pre[:4]) - pre[4]) <= 1, (q, pre, tax, net)
    return dict(pre_total=pre[4], amort=pre[2], other_pre=pre[4] - pre[2], tax=tax[0], items=net[0], per=eps[0])


OFF = {2021: "Q4 2021", 2022: "Q4 2022", 2023: "Q4 2023", 2024: "Q4 2024", 2025: "Q4 2025"}
ONE_OFF = {}
for y, q in OFF.items():
    d = details(q, y)
    fs = FULL[y]
    cont = STMT[y]["cont"][0]
    assert round(fs["eps"][0] + d["per"], 2) == fs["adj"][0], (y, fs["eps"][0], d, fs["adj"])
    # the listed one-offs net of tax, the amortization out (a charge positive, a benefit negative)
    # the amortization's after-tax amount lies between its pre-tax amount less the tax line's effect on the pre-tax items (the
    # listed valuation allowance taken out of 2024's) and its whole pre-tax amount
    tax_items = d["tax"] - (7497 if y == 2024 else 0)
    rng = sorted([d["items"] - d["amort"], d["items"] - max(0.0, d["amort"] - max(tax_items, 0.0))])
    aapl = [r > cont for r in rng]                 # charges larger than the year's income: reported under half of EPS without them
    mirror = [-r > cont + r for r in rng]          # benefits larger than the year's income without them
    assert len(set(aapl)) == 1 and len(set(mirror)) == 1, (y, "the test's outcome depends on the bound: decide again", rng, cont)
    ONE_OFF[y] = dict(q=q, gaap=fs["eps"][0], adj=fs["adj"][0], cont=cont, rest=rng, aapl=aapl[0], mirror=mirror[0], **d)
    assert ONE_OFF[y]["aapl"] is False and ONE_OFF[y]["mirror"] == (y == 2024), (y, ONE_OFF[y], "the test's outcome changed")
VA_RX = (r"2024 Taxes on Earnings includes \$7\.497 billion in non-cash valuation allowance adjustments resulting from the restructuring "
         r"of certain foreign affiliates and the confirmation of certain tax filing positions\.")
VA24 = sentence(PREL["Q4 2024"], VA_RX)
ITEMS24 = sentence(PREL["Q4 2024"], r"2024 Net Earnings and Diluted Earnings per Common Share, excluding Specified Items, excludes net "
                   r"after-tax benefits of \$5\.202 billion, or \$2\.97 per share, .*? and other net expenses\.")
o = ONE_OFF[2024]
assert 7497 > o["cont"] - 7497
EXCL_2024 = (f"a distorted year: GAAP diluted EPS ${o['gaap']:.2f}, net earnings ${o['cont']:,.0f}M (Q4 2024 release), while the release "
             f"lists ('{ITEMS24}') net after-tax benefits of ${-o['items']:,.0f}M, among them the tax line's one-off ('{VA24}'); with "
             f"intangible amortization (recurring, ${o['amort']:,.0f}M pre-tax) left out, the rest are net benefits of "
             f"${-o['rest'][1]:,.0f}M to ${-o['rest'][0]:,.0f}M (the amortization's tax effect not stated), larger than the year's "
             f"income without them (${o['cont'] + o['rest'][1]:,.0f}M to ${o['cont'] + o['rest'][0]:,.0f}M), and the valuation "
             f"allowance alone ($7,497M) exceeds the ${o['cont'] - 7497:,.0f}M without it: reported EPS is more than double the year's "
             f"EPS without them (the mirror of the AAPL FY2002 test, the AVGO FY2018 rule); the company's ${o['adj']:.2f} also removes "
             f"the recurring amortization, so no figure excluding only one-offs is published; as the latest year it is excluded and its "
             f"own days leave the P/E window (the NKE FY2018 rule)")
pr24 = next(x for x in PRINTS if x["quarter"] == "Q4 2024")
pr24["fy_actual"]["excluded"] = EXCL_2024


def oneoff_text(y):
    o = ONE_OFF[y]
    return (f"{y} ${o['gaap']:.2f} against the company's ${o['adj']:.2f}: listed items ${o['items']:,.0f}M after tax, intangible "
            f"amortization (${o['amort']:,.0f}M pre-tax) among them, so the rest ({', '.join(f'${r:,.0f}M' for r in o['rest'])}) are "
            f"far under the year's ${o['cont']:,.0f}M of income ({o['q']} release)")


for y in OFF:
    SOURCES[next(sid for q, _, sid, _ in REL if q == ONE_OFF[y]["q"])]["supports"] += \
        f"; the {y} specified items (Details of Specified Items), after tax and per share: the one-off test"

# ── guides: the fiscal-year GAAP EPS range (the current-FY EPS); 'at least' GAAP figures are one-sided bounds ('eps_bound', text
#    only); from 2025 every EPS guide is adjusted only ('eps_adj_only', no GAAP figure, no field); the organic sales growth range on
#    the company's organic definition is BASE ('rev_guide'); a range that excludes COVID-19 testing sales leaves out a continuing
#    product line's sales and gives no field ('rev_text'); the 2026 'comparable' ranges add Exact Sciences' prior-year sales (pro
#    forma: no field) and end the year's organic field ('rev_basis_end') ──
EPSG = r"Abbott (?:projects|is raising its projected) full-year (20\d\d) diluted earnings per share (?:from continuing operations )?under GAAP (?:of|to) (at least )?\$(\d\.\d\d)(?: to \$(\d\.\d\d))?\."
ADJ = (r"Excluding specified items, (?:Abbott is raising its )?projected adjusted diluted earnings per share (?:from continuing "
       r"operations )?(?:would be |to |of )(at least )?\$(\d\.\d\d)(?: to \$(\d\.\d\d))?(?: remains unchanged)? for (?:the )?full[- ]year 20\d\d\.")
ADJONLY = (r"Abbott projects full-year (20\d\d) adjusted diluted earnings per share of \$(\d\.\d\d) to \$(\d\.\d\d)",
           r"Abbott also reaffirms the midpoint of the previously provided full-year (2025) adjusted diluted EPS guidance range and "
           r"narrows the range to \$(\d\.\d\d) to \$(\d\.\d\d)")
NOGAAP = (r"Abbott has not provided the related GAAP financial measures on a forward-looking basis for these forward-looking non-GAAP "
          r"financial measures because the company is unable to predict with reasonable certainty and without unreasonable effort the "
          r"timing and impact of certain items such as restructuring and cost reduction initiatives, charges for intangible asset "
          r"impairments, acquisition-related expenses, and foreign exchange, which could significantly impact Abbott['’]s results in "
          r"accordance with GAAP\.")
REV = {  # doc: (kind, regex)
    "Q4 2022": ("words", r"Abbott projects full-year 2023 organic sales growth, excluding COVID-19 testing-related sales, of high-single digits"),
    "Q1 2023": ("words", r"Abbott now projects full-year 2023 organic sales growth, excluding COVID-19 testing-related sales1?, of at least high single-digits"),
    "Q2 2023": ("words", r"Abbott now projects full-year 2023 organic sales growth, excluding COVID-19 testing-related sales1?, to be in the low double-digits"),
    "Q3 2023": ("words", r"Abbott continues to project full-year 2023 organic sales growth, excluding COVID-19 testing-related sales1?, to be in the low double-digits"),
    "Q4 2023": ("xcovid", r"Abbott projects full-year 2024 organic sales growth, excluding COVID-19 testing-related sales, to be in the range of (8\.0)% to (10\.0)%"),
    "Q1 2024": ("xcovid", r"Abbott narrowed its full-year 2024 organic sales growth guidance range, excluding COVID-19 testing-related sales, to (8\.5)% to (10\.0)%"),
    "Q2 2024": ("xcovid", r"Abbott narrowed its full-year 2024 organic sales growth guidance range, excluding COVID-19 testing-related sales, to (9\.5)% to (10\.0)%"),
    "Q3 2024": ("xcovid", r"Abbott maintains its full-year 2024 organic sales growth guidance range of (9\.5)% to (10\.0)%, excluding COVID-19 testing-related sales"),
    "Q4 2024": ("organic", r"Abbott projects full-year 2025 organic sales growth to be in the range of (7\.5)% to (8\.5)%\."),
    "Q1 2025": ("organic", r"Abbott projects full-year 2025 organic sales growth to be in the range of (7\.5)% to (8\.5)%\."),
    "Q2 2025": ("organic_both", r"Abbott projects full-year 2025 organic sales growth, excluding COVID-19 testing related sales, to be 7\.5% to "
                                r"8\.0%, or (6\.0)% to (7\.0)% when including COVID-19 testing-related sales\."),
    "Q3 2025": ("words", r"Abbott reaffirms previously provided full-year 2025 organic sales growth guidance of 7\.5% to 8\.0%, excluding "
                         r"COVID-19 testing-related sales, or 6\.0% to 7\.0%, when including COVID-19 testing-related sales\."),
    "Q4 2025": ("organic", r"Abbott projects full-year 2026 organic sales growth to be in the range of (6\.5)% to (7\.5)%\."),
    "Q1 2026": ("comparable", r"Abbott projects full-year 2026 comparable sales growth of (6\.5)% to (7\.5)%\."),
    "Q2 2026": ("comparable", r"Abbott projects full-year 2026 comparable sales growth of (6\.5)% to (7\.5)%1?\."),
    "Q3 2026": ("comparable", r"Abbott projects full-year 2026 comparable sales growth to be approximately (6\.0)%1?\."),
}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
SID["8-K of 2022-02-18"], ACC["8-K of 2022-02-18"], PREL["8-K of 2022-02-18"] = "AB111", RECALL, PRECALL
DOCS = [("Q4 2021", 2022), ("8-K of 2022-02-18", 2022)] + [(q, int(q[-4:]) + (1 if q.startswith("Q4") else 0)) for q, *_ in REL[1:]]
for doc, gfy in DOCS:
    p = PREL[doc]
    pub, _ = dated(ACC[doc])
    nt = norm(text(p))
    g = {"fy": gfy, "published": pub, "source": SID[doc], "doc": doc if doc.startswith("8-K") else f"{doc} release"}
    m = re.search(EPSG, nt)
    if m:
        assert int(m.group(1)) == gfy, doc
        quote(p, m.group(0))
        if m.group(2):
            g["eps_bound"] = f"'{m.group(0)}': a one-sided bound, no field (the UNH, AXP, SYK and MMM reading)"
        else:
            g["eps_guide"], g["eps_quote"] = [float(m.group(3)), float(m.group(4))], m.group(0)
        a = re.search(ADJ, nt)
        assert a, (doc, "adjusted range")
        quote(p, a.group(0))
        if a.group(1):
            g["eps_adj_bound"] = f"'{a.group(0)}' (a bound, shown only)"
        else:
            g["eps_adj"], g["eps_adj_quote"] = [float(a.group(2)), float(a.group(3))], a.group(0)
            g["adj_why"] = "it also removes intangible amortization, besides cost reduction and other costs, which recur"
    elif doc.startswith("8-K"):
        s_ = sentence(p, r"Abbott is confirming its previously issued full-year 2022 guidance for adjusted diluted earnings per share from "
                         r"continuing operations of at least \$4\.70\.")
        g["eps_adj_bound"] = f"'{s_}' (an adjusted bound, shown only)"
        g["note"] = ("the 8-K of 2022-02-18 confirms the adjusted bound after the voluntary infant formula recall; the recall's expenses "
                     "'have not yet been quantified' (text only)")
        quote(p, "These expenses have not yet been quantified.")
    else:
        a = next((re.search(r, nt) for r in ADJONLY if re.search(r, nt)), None)
        assert a and int(a.group(1)) == gfy, (doc, "an adjusted-only EPS guide")
        quote(p, a.group(0))
        ng = sentence(p, NOGAAP)
        g["eps_adj"], g["eps_adj_quote"] = [float(a.group(2)), float(a.group(3))], a.group(0)
        g["adj_why"] = "it also removes intangible amortization, besides cost reduction and other costs, which recur"
        g["eps_adj_only"] = (f"the {gfy} EPS guide is adjusted only ('{a.group(0)}'; '{ng}'): no GAAP figure, so no field (the LLY FY2026, "
                             f"UNH 2016 and MMM 2022 reading)")
    if doc in REV:
        kind, rx = REV[doc]
        s_ = sentence(p, rx)
        m = re.search(rx, nt)
        if kind == "organic":
            g["rev_guide"], g["rev_quote"] = [float(m.group(1)), float(m.group(2))], s_
            g["rev_basis"] = "organic sales growth (excluding the impact of foreign exchange and the business exits the release names), the fiscal year"
        elif kind == "organic_both":
            g["rev_guide"], g["rev_quote"] = [float(m.group(1)), float(m.group(2))], s_
            g["rev_basis"] = ("organic sales growth including COVID-19 testing-related sales, the company's organic definition; the range "
                              "excluding them (7.5% to 8.0%) is shown only")
        elif kind == "xcovid":
            g["rev_text"] = (f"'{s_}': a range that leaves out COVID-19 testing-related sales, a continuing product line's sales, so not "
                             f"on the company's organic definition: no field (the latest quarter's organic growth stands)")
        elif kind == "words":
            g["rev_text"] = f"'{s_}': words, no field"
        else:
            if "approximately" in s_:
                g["rev_text"] = f"'{s_}': comparable sales growth (Exact Sciences' prior-year sales in: pro forma), no field"
            else:
                g["rev_text"] = f"'{s_}': comparable sales growth (Exact Sciences' prior-year sales in: pro forma), no field"
            g["rev_basis_end"] = ("from the Q1 2026 release the company guides 2026 sales growth on a comparable basis that adds Exact "
                                  "Sciences' prior-year sales (pro forma), so the earlier organic range no longer stands (the D and SRE "
                                  "basis-statement reading) and BASE takes the latest quarter's growth excluding exchange as stated")
    if doc == "Q4 2024":
        g["margin_text"] = (f"'{sentence(p, r'Abbott projects full-year 2025 adjusted operating margin to be 23.5% to 24.0% of sales, which reflects an increase of 150 basis points at the midpoint compared to 2024.')}': "
                            "an adjusted margin (it removes amortization and the specified items), display only, no guided step (the "
                            "2008 reading of Abbott's specified-items margin outlooks)")
    GUIDES.append(g)
for g in GUIDES:
    s = SOURCES[g["source"]]
    if "eps_guide" in g:
        s["supports"] += f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}" + \
            (f", excluding specified items ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" if "eps_adj" in g else "")
    elif "eps_bound" in g:
        s["supports"] += f"; FY{g['fy']} GAAP EPS guide 'at least' a figure (a bound)"
    elif "eps_adj_only" in g:
        s["supports"] += f"; FY{g['fy']} guide: adjusted EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f} only (no GAAP figure)"
    if "rev_guide" in g:
        s["supports"] += f", organic sales growth {g['rev_guide'][0]:.1f}-{g['rev_guide'][1]:.1f}%"

# ── dividends: the quarterly rate each release states as declared, a rate first stated in a release counting from it ──
DIVS = []
last = BASE["dividends"][-1]["quarterly"]
for pr, rate, txt in divs_seen:
    if rate != last:
        DIVS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate,
                     "note": f"${rate:.3f} quarterly ('{txt}', {pr['quarter']} release)"})
        last = rate

# ── deals (text only while pending; the acquired business in the figures as published from the completion) and the GLP-1 words of
#    the releases (text only) ──
DEALS = []
for sid, acc, pat, title, kind, rx in DEAL_DOCS:
    p = source(sid, acc, "eightk", pat, title, "")
    s_ = sentence(p, rx)
    pub = SOURCES[sid]["published"]
    SOURCES[sid]["supports"] = f"the Exact Sciences acquisition: {kind}" if "Exact" in title else "the intended Nutrition separation (text only)"
    DEALS.append({"published": pub, "source": sid, "kind": kind, "deal": "Exact Sciences" if "Exact" in title else "Nutrition separation",
                  "quote": s_})
GLP1_Q = {"published": SOURCES["AB98"]["published"], "source": "AB98", "theme": "GLP1",
          "quote": sentence(PREL["Q3 2023"], r"In September, Abbott published an analysis showing a complementary relationship between the "
                                             r"company['’]s FreeStyle Libre® continuous glucose monitoring system and GLP-1 medications\."),
          "reading": "Abbott names GLP-1 medications only as complementary to its own FreeStyle Libre, not as a risk to its demand: no "
                     "acknowledgement, so the theme stays off the watch list (the PEP, SYK and ISRG GLP1 reading)"}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. The vintages: each 10-K's three statement years, the earlier years carried from the latest earlier vintage (the history
#    starts with 2018 to the FY2024 vintage, 2024 excluded as its latest year there; from the FY2025 vintage 2024 takes the years
#    before it, so the history and the window start with 2025)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FIRST_2024 = (EXCL_2024.split("; as the latest year")[0].replace("(Q4 2024 release)", "(Q4 2024 release; FY2024 10-K)")
              + "; not the latest year once 2025 is in the history, it takes the years before it, so the history and the P/E window "
              "start with 2025 (the ACN FY02 and PFE 2003 rule, as for 2006, 2012 and 2017)")
THEME_NOTE = ("no Abbott 10-K to this date contains the words cloud, e-commerce, streaming, electric vehicle, crypto or blockchain, and "
              "Abbott holds no oil, gas or coal reserves and no refining")


def all_divs(day):
    return [d for d in BASE["dividends"] + DIVS if d["published"] <= day]


def vintage(fy, prev):
    p = P10K[fy]
    pub = SOURCES[TENK_ID[fy]]["published"]
    first = 2025 if fy == 2025 else 2018
    st = STMT[fy]
    gaap = {**prev["eps_gaap"]}
    eps, rev, shares = dict(prev["eps_normalized"]), dict(prev["revenue_usd_b"]), dict(prev["diluted_shares_m"])
    eps_src, rev_src, sh_src = dict(prev["eps_sources"]), dict(prev["revenue_sources"]), dict(prev["shares_sources"])
    carried = {y: prev.get("carried_from", {}).get(y, prev["fy_label"]) for y in prev["eps_gaap"]}
    for j in range(3):                        # the statement's three years, from this 10-K
        y = str(fy - j)
        gaap[y] = st["eps"][j]
        eps[y], rev[y], shares[y] = st["eps"][j], round(st["sales"][j] / 1000, 3), round(st["shares"][j], 3)
        eps_src[y] = rev_src[y] = sh_src[y] = TENK_ID[fy]
        carried.pop(y, None)
    cut = lambda d: {y: v for y, v in d.items() if int(y) >= first}
    eps, rev, shares, eps_src, rev_src, sh_src = map(cut, (eps, rev, shares, eps_src, rev_src, sh_src))
    gaap = {y: v for y, v in gaap.items() if int(y) >= fy - 9}
    srt = lambda d: {y: d[y] for y in sorted(d, key=int)}
    (us_all, co_all), cf = GEO[fy], CASH[fy]
    why = [f"'{sentence(p, WHY['business'])}' (FY{fy} 10-K)", f"'{sentence(p, WHY['patent'])}' (FY{fy} 10-K)"]
    dy = sentence(p, DIVY[fy])
    tot, prev_tot = [float(x) for x in re.search(DIVY[fy], norm(text(p))).groups()]
    ds = all_divs(pub)
    q_rate, q_prev = ds[-1]["quarterly"], ds[-2]["quarterly"]
    assert round(3 * q_prev + q_rate, 3) == tot and ds[-1]["published"][:4] == str(fy + 1), (fy, tot, q_prev, q_rate)
    dnote = (f"${q_rate:.3f} quarterly, the rate the Q4 {fy} release first states; the 10-K states only the year's total "
             f"('{dy}': three quarters at ${q_prev:.3f} and the fourth at ${q_rate:.3f})")
    groups = [[n, round(v / 1000, 3), pct(v, v0)] for n, v, v0 in segments(fy)]
    groups.sort(key=lambda g: -g[1])
    quote(p, CLIMATE)
    v = {
        "published": pub,
        "sources": sorted({*eps_src.values(), *sh_src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Abbott Laboratories", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": (f"health care products by the FY{fy} 10-K's segments: established pharmaceuticals, nutritionals, diagnostics "
                          f"and medical devices"),
        "fiscal_year_ends": {y: f"{y}-12-31" for y in srt(gaap)},
        "eps_gaap": srt(gaap),
        "eps_normalized": srt(eps), "eps_sources": srt(eps_src),
        "revenue_usd_b": srt(rev), "revenue_sources": srt(rev_src), "revenue_label": "net sales",
        "diluted_shares_m": srt(shares), "shares_sources": srt(sh_src),
        "carried_from": srt({y: c for y, c in carried.items() if int(y) >= first}),
        "shares_note": "average shares plus dilutive stock options, millions (each 10-K's statement of earnings)",
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st["pretax"][0] / st["sales"][0] * 100, 2),
        "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} earnings before taxes ${st['pretax'][0]:,.0f}M / net sales "
                                       f"${st['sales'][0]:,.0f}M (FY{fy} 10-K)"),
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
        "dividend_note": dnote,
        "cash_return_text": f"dividends ${q_rate:.3f} a quarter; purchases of common shares ${-cf['rep']:,.0f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} net sales to external customers by reportable segment, the rest as Other (FY{fy} 10-K, Note on segments)",
        "why": "; ".join(why),
        "pe_window_start": f"{first}-01-01",
        "eps_first_excluded": {"2024": FIRST_2024} if fy == 2025 else dict(prev["eps_first_excluded"]),
        "theme_note": THEME_NOTE + f" (the FY{fy} 10-K's only climate words are its risk factors' '{CLIMATE}')",
        "genai_reading": (f"GENAI's scope names no health care business, and the FY{fy} 10-K's only AI words are a competitive risk "
                          f"('{THEME[fy]}'), a technology any health care rival may use, not a substitute for Abbott's products: out of "
                          f"scope" if THEME[fy] else
                          f"GENAI's scope names no health care business, and the FY{fy} 10-K contains no words generative or artificial "
                          f"intelligence: out of scope"),
        "glp1_reading": (f"GLP1's scope names diabetes and cardio devices, which Abbott sells (FreeStyle Libre, its cardiovascular devices), "
                         f"so it is in scope; the FY{fy} 10-K names no GLP-1 drug, obesity or weight loss, so no acknowledgement: off the "
                         f"watch list (the PEP, MNST and SYK GLP1 rule)"),
    }
    if fy == 2024:
        v["eps_excluded"] = {"2024": EXCL_2024.replace("(Q4 2024 release)", "(Q4 2024 release; FY2024 10-K)")}
        del v["eps_normalized"]["2024"], v["eps_sources"]["2024"]
    v["normalization"] = (
        "diluted EPS, GAAP (from continuing operations where the statement splits it), each year from the latest filing that reports "
        "it (each 10-K's statement of earnings, three years; Item 6 reserved; no year restated); the company's EPS 'excluding specified "
        "items' also removes intangible amortization, cost reduction and other costs, which recur, so it is shown only (the PFE, BMY "
        "and LLY rule); "
        + ("2017 fails the one-off test and, not the latest year, takes the years before it, so the history starts with 2018; "
           if fy < 2025 else
           "2024 fails the mirror of the one-off test and, not the latest year, takes the years before it, so the history starts with 2025; ")
        + "; ".join(oneoff_text(y) for y in range(2021, fy + 1) if y != 2024)
        + ("; 2024: listed net benefits over the year's income without them (excluded, below)" if fy >= 2024 else ""))
    return v


VINTAGES, prev = {}, V20
for fy in sorted(TENK):
    VINTAGES[fy] = prev = vintage(fy, prev)
for fy in TENK:
    assert VINTAGES[fy]["eps_gaap"][str(fy)] == STMT[fy]["eps"][0]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Assemble: every earlier fact unchanged, appended in publication order
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
F["_doc_2022_2026"] = (
    "2022-2026 appended by retro/generators/abt/gen_abt_2226.py from the filings accepted 2022-01-01 to 2026-12-18 (a full-data "
    "batch: www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-22); every earlier fact unchanged "
    "(asserted). Vintages: the FY2021-FY2025 10-Ks, each its statement of earnings' three years (no Item 6 table), the earlier years "
    "carried ('carried_from'; no year restated); 2024 fails the mirror of the one-off test as the latest year ('eps_excluded'), and "
    "from 2025 it takes the years before it ('eps_first_excluded'). Prints: the Q4 2021 to Q3 2026 releases, every one accepted "
    "before the open; the Q4 2024 print's year is excluded ('fy_actual.excluded'); 'lc_pct' the organic growth as stated (layouts E "
    "and F), from Q1 2026 the 'Total reported excl. foreign exchange impact' (layout G; the comparable growth with Exact Sciences' "
    "prior-year sales is pro forma, shown only). Guides: GAAP EPS ranges (the current-FY EPS), 'at least' bounds ('eps_bound', text "
    "only), adjusted-only EPS guides from 2025 ('eps_adj_only', no field), organic sales growth ranges on the company's definition "
    "('rev_guide', BASE), ranges excluding COVID-19 testing sales and words ('rev_text', no field), the 2026 comparable ranges "
    "('rev_basis_end'). Dividends: the first filing that states each quarterly rate. 'deals': the Exact Sciences acquisition and the "
    "intended Nutrition separation (text). 'theme_quotes': the Q3 2023 release's GLP-1 words (text).")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][2:])))
F["history_vintages"] += [VINTAGES[fy] for fy in sorted(VINTAGES)]
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVS
F["deals"] = DEALS
F["theme_quotes"] = [GLP1_Q]
for k in ("rule_t", "events", "company_names", "splits", "price_basis", "ticker", "distributions"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2022-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "_doc_2022_2026"] + \
        [k for k in BASE0 if not k.startswith("_doc")] + ["deals", "theme_quotes"]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_abt_2226.json"), "w", encoding="utf-8") as fh:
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
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v.get("eps_excluded", {})), v["revenue_usd_b"], v["diluted_shares_m"],
          v["dividend_annual"], v["carried_from"])
for g in GUIDES:
    print(g["doc"], g["fy"], g["published"], g.get("eps_guide"), g.get("rev_guide"), g.get("eps_adj"), "B" if g.get("eps_bound") else "",
          "A" if g.get("eps_adj_only") else "", "E" if g.get("rev_basis_end") else "")
for d in DIVS:
    print(d["published"], d["quarterly"])
for y, o in ONE_OFF.items():
    print(y, o["gaap"], o["adj"], o["cont"], o["rest"], o["aapl"], o["mirror"])
