#!/usr/bin/env python3
"""
Extend retro/facts/ABT.json (Abbott Laboratories, NYSE: ABT, CIK 1800) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from Abbott's own filings.

    python3 -I retro/generators/abt/gen_abt.py FILINGS_DIR             # the 2008-2009 sheet (the base of the base)
    python3 -I retro/generators/abt/gen_abt_1013.py FILINGS_DIR        # appends 2010-2013
    python3 -I retro/generators/abt/gen_abt_1417.py FILINGS_DIR        # appends 2014-2017
    python3 -I retro/generators/abt/gen_abt_1821.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_abt_1821.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1800 DIR
    python3 retro/tools/edgar.py fetch 1800 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/ABT.json as gen_abt_1417.py writes it (the 2008-2017 sheet): every earlier source, vintage, print, guide,
dividend, distribution and the rule-T block are asserted unchanged, and this script only appends. As before, every raw figure is
read from its own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_abt_1821.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the session, that
day. Only filings accepted on or before 2021-12-31 are read. --check compares the output with the committed fact sheet (which must
then hold the 2018-2021 facts: the base is cut back first). Later ranges append to this sheet, so keep it byte-stable.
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
CUT = "2021-12-31"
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
if CHECK:      # the committed sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 64},
            "distributions": [x for x in BASE["distributions"] if x["effective"] < "2018-01-01"],
            **{k: [x for x in BASE[k] if x["published"] < "2018-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2018_2021", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 64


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
    return re.sub(r"\s*\(\d\)$", "", l.split("|")[0].replace("\u200b", "").strip().rstrip("*").strip())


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
# 1. The FY2017-FY2020 10-Ks: four history vintages (each year from the latest filing that reports it)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2017: "0001047469-18-000856", 2018: "0001047469-19-000624", 2019: "0001104659-20-023904", 2020: "0001104659-21-025751"}
TENK_ID = {2017: "AB65", 2018: "AB66", 2019: "AB67", 2020: "AB68"}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Abbott Laboratories FY{fy} 10-K",
                   ("history vintage: selected financial data (Item 6), " if fy < 2020 else
                    "history vintage: statement of earnings (no Item 6 table: the statement's three years), ") +
                   "statement of earnings, statement of cash flows, segment and geographic notes, Items 1 and 1A") for fy, acc in TENK.items()}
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
    amortization plus the amortization), earnings before taxes, taxes, earnings from continuing operations, diluted EPS from
    continuing operations, diluted shares."""
    p = P10K[fy]
    lines = text(p).split("\n")
    s, i = row(p, r"Net Sales")
    assert years_row(lines, i - 3) == [fy, fy - 1, fy - 2], (fy, "statement header")
    cx, _ = row(p, r"Cost of products sold, excluding amortization of intangible assets", after=i, before=i + 4)
    am, _ = row(p, r"Amortization of intangible assets", after=i, before=i + 5)
    pre, _ = row(p, r"Earnings from Continuing Operations Before Taxes", after=i)
    tax, _ = row(p, r"Taxes on Earnings from Continuing Operations", after=i)
    cont, _ = row(p, r"Earnings from Continuing Operations", after=i)
    dh = next(j for j, l in enumerate(lines) if j > i and label(l).startswith("Diluted Earnings Per Common Share"))
    eps, _ = row(p, r"Continuing Operations", after=dh, before=dh + 3)
    sh, _ = row(p, r"Average Number of Common Shares Outstanding Plus Dilutive Common Stock Options", after=i)
    return {"sales": s[:3], "cos": [a + b for a, b in zip(cx[:3], am[:3])], "pretax": pre[:3], "tax": tax[:3], "cont": cont[:3],
            "eps": eps[:3], "shares": sh[:3]}


STMT = {fy: statement(fy) for fy in TENK}


def selected(fy):
    """Item 6 (five years, newest first) where the 10-K prints it (FY2017-FY2019): net sales, earnings from continuing operations,
    diluted EPS from continuing operations; the FY2020 10-K has no Item 6 table, so its statement of earnings' three years."""
    p = P10K[fy]
    if fy == 2020:
        st = STMT[fy]
        assert "SELECTED FINANCIAL DATA" not in text(p).upper(), "the FY2020 10-K prints Item 6: read it"
        return [fy, fy - 1, fy - 2], st["sales"], st["cont"], st["eps"]
    lines = text(p).split("\n")
    k = max(j for j, l in enumerate(lines) if re.match(r"ITEM 6\. SELECTED FINANCIAL DATA", l))
    hdr = years_row(lines, k)
    sales, _ = row(p, r"Net sales( \(1\))?", after=k)
    cont, _ = row(p, r"Earnings from continuing operations( ?\(1\))?", after=k)
    eps, _ = row(p, r"Diluted earnings per common share from continuing operations( ?\(1\))?", after=k)
    assert hdr == list(range(fy, fy - 5, -1)) and len(sales) == 5 and len(eps) == 5 and len(cont) == 5, (fy, hdr, sales, eps)
    st = STMT[fy]
    assert all(abs(a - b) < 0.6 for a, b in zip(sales[:3], st["sales"])) and eps[:3] == st["eps"] \
        and all(abs(a - b) < 0.6 for a, b in zip(cont[:3], st["cont"])), (fy, "Item 6 vs the statement")
    return hdr, sales, cont, eps


SEL = {fy: selected(fy) for fy in TENK}
# no year is restated: each filing's figure for a year equals the earlier filings' (the base's FY2016 vintage included)
V16 = next(v for v in BASE["history_vintages"] if v["fy_label"] == "FY16")
for fy, (h, s, cont, e) in SEL.items():
    for j, y in enumerate(h):
        for f2, (h2, s2, c2, e2) in SEL.items():
            if y in h2:
                assert e2[h2.index(y)] == e[j] and abs(s2[h2.index(y)] - s[j]) < 0.6, (fy, f2, y)
        if str(y) in V16["eps_gaap"]:
            assert V16["eps_gaap"][str(y)] == e[j] and abs(V16["revenue_usd_b"].get(str(y), s[j] / 1000) * 1000 - s[j]) < 0.6, (fy, y)

GEO, CASH = {}, {}
THEME_WORDS = ("cloud", "e-commerce", "ecommerce", "streaming", "greenhouse", "oil and gas", "refiner", "petroleum",
               "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc")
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

SEG_NAMES = {"Established Pharmaceuticals": "Established Pharmaceutical Products", "Nutritionals": "Nutritional Products",
             "Diagnostics": "Diagnostic Products", "Cardiovascular and Neuromodulation": "Cardiovascular and Neuromodulation Products",
             "Medical Devices": "Medical Devices", "Established Pharmaceutical Products": "Established Pharmaceutical Products",
             "Nutritional Products": "Nutritional Products", "Diagnostic Products": "Diagnostic Products"}


def segments(fy):
    """The segment note's net sales to external customers: every reportable segment row, Other, the total asserted."""
    p = P10K[fy]
    lines = text(p).split("\n")
    h = next(j for j, l in enumerate(lines) if "Net Sales to External Customers" in l and "Operating Earnings" in l)
    k = next(j for j in range(h, len(lines)) if label(lines[j]) == "Total Reportable Segments")
    out = []
    for j in range(h + 2, k):
        lab = label(lines[j])
        if "|" not in lines[j] or not lab:
            continue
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
CLIMATE = r"global climate, extreme weather and natural disasters"
DIVQ = r"In the fourth quarter of 2017, Abbott declared a quarterly dividend of \$0?(\.\d+) per share on common shares\."
DIVY = {fy: r"Abbott declared dividends of \$(\d\.\d+) per share in " + str(fy) + r" compared to \$(\d\.\d+) per share in "
        + str(fy - 1) + r", an increase of approximately \d+ percent\." for fy in (2018, 2019, 2020)}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. Earnings releases: the Q4 2017 to Q3 2021 prints and their guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2017", "0001104659-18-003691", "AB69", "Q1 2018 print (mid-April)"),
    ("Q1 2018", "0001104659-18-024701", "AB70", "Q2 2018 print (mid-July)"),
    ("Q2 2018", "0001104659-18-045642", "AB71", "Q3 2018 print (mid-October)"),
    ("Q3 2018", "0001104659-18-062380", "AB72", "Q4 2018 print (late January)"),
    ("Q4 2018", "0001104659-19-002848", "AB73", "Q1 2019 print (mid-April)"),
    ("Q1 2019", "0001104659-19-021809", "AB74", "Q2 2019 print (mid-July)"),
    ("Q2 2019", "0001104659-19-040664", "AB75", "Q3 2019 print (mid-October)"),
    ("Q3 2019", "0001104659-19-054283", "AB76", "Q4 2019 print (late January)"),
    ("Q4 2019", "0001104659-20-005717", "AB77", "Q1 2020 print (mid-April)"),
    ("Q1 2020", "0001104659-20-047187", "AB78", "Q2 2020 print (mid-July)"),
    ("Q2 2020", "0001104659-20-083929", "AB79", "Q3 2020 print (mid-October)"),
    ("Q3 2020", "0001104659-20-116611", "AB80", "Q4 2020 print (late January)"),
    ("Q4 2020", "0001104659-21-007942", "AB81", "Q1 2021 print (mid-April)"),
    ("Q1 2021", "0001104659-21-052205", "AB82", "Q2 2021 print (mid-July)"),
    ("Q2 2021", "0001104659-21-094680", "AB83", "Q3 2021 print (mid-October)"),
    ("Q3 2021", "0001104659-21-127874", "AB84", "Q4 2021 print (late January)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Abbott {q} earnings release (8-K Item 2.02, Exhibit 99.1)", "")
        for q, acc, sid, _ in REL}
# the 8-K of 2021-06-03 (Items 2.05 and 7.01): the updated 2021 outlook (a guide, not a print)
UPD = "0001104659-21-076394"
PUPD = source("AB85", UPD, "eightk", "EX-99.1__*.rows.txt", "Abbott 8-K (Items 2.05, 7.01): 'Abbott Issues Updated 2021 Outlook', "
              "Exhibit 99.1", "the FY2021 guide: GAAP EPS $2.75-2.95, excluding specified items $4.30-4.50")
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
    """The sales summary's 'Total' row (the company): (total $M, U.S. $M, international $M, total reported %, total ex-exchange %,
    U.S. %, international reported %, comparable operational %, layout, organic U.S. %, organic international %). D (Q4 2017): 'U.S. |
    Int’l | Total' three times under 'Reported | Comparable Operational' (comparable adds St. Jude Medical's prior-year sales: pro
    forma, shown only); E (from Q1 2018): the same columns under 'Reported | Organic' (organic excludes the impact of foreign
    exchange and, as each release defines it, the divested and acquired businesses it names)."""
    t, i = row(p, r"Total( Sales)?", nth)
    lines = text(p).split("\n")
    hdr = lines[i - 1].replace("'", "’")
    quote(p, lines[i - 1])
    quote(p, lines[i - 2])
    assert hdr == "U.S. | Int’l | Total | U.S. | Int’l | Total | U.S. | Int’l | Total" and len(t) == 9, (p, hdr, t)
    if lines[i - 2].endswith("| Reported | Comparable Operational"):
        return t[2], t[0], t[1], t[5], None, t[3], t[4], t[8], "D", None, None
    assert lines[i - 2].startswith("Sales ") and lines[i - 2].endswith("| Reported | Organic"), lines[i - 2]
    return t[2], t[0], t[1], t[5], t[8], t[3], t[4], None, "E", t[6], t[7]


BASE_PRINTS = {(pr["fy"], pr["q"]): pr for pr in BASE["prints"]}
DIV_RE = (r"((?:On|on) [A-Z][a-z]+\.? \d+, 20\d\d, the board of directors of Abbott (?:declared the company['’]s quarterly (?:common )?"
          r"dividend of|increased the company['’]s quarterly (?:common )?dividend to) \$(0\.\d+) per share)")
ORG_RE = (r"(?:For 2018, )?Organic sales growth: .*? Excludes the impact of foreign exchange\.",
          r"Organic sales growth excludes the impact of foreign exchange\.")
PRINTS, GUIDES, divs_seen, FULL = [], [], [], {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    fy, qn = int(q[-4:]), int(q[1])
    st = statement_block(p, 0)
    tot_m, us_m, it_m, tot_pct, lc, us_pct, it_pct, comp, lay, org_us, org_it = summary(p, 0)
    if lay == "D":
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}% reported, St. Jude Medical (acquired 2017-01-04) and Alere "
                   f"(acquired 2017-10-03) in as published; the release states no growth excluding exchange on that basis, so the "
                   f"reported growth is used as stated; its 'comparable operational' {comp:+.1f}% adds St. Jude Medical's prior-year "
                   f"sales and leaves out AMO and Alere (a pro forma basis, shown only)")
    else:
        nt = norm(text(p))
        m = next((re.search(r, nt) for r in ORG_RE if re.search(r, nt)), None)
        assert m, (q, "the release's definition of organic growth")
        odef = quote(p, m.group(0))
        lc_note = (f"the release's sales summary: total sales {tot_pct:+.1f}% reported, {lc:+.1f}% organic (U.S. {org_us:+.1f}%, "
                   f"international {org_it:+.1f}%), the company's growth excluding exchange as stated ('{odef}')")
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
    else:
        raw["organic_us_pct"], raw["organic_intl_pct"] = org_us, org_it
    nt = norm(text(p))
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
                       f"every earlier statement; the year-ago quarter as this release prints it")}
    if qn == 4:                              # the full year: the release's twelve-month statement and sales summary
        fs = statement_block(p, 1)
        ftot, fus, fit, ftp, flc, fusp, fitp, _, _, _, _ = summary(p, 1)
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
        h, s, cont, e = SEL[fy]                  # the 10-K that follows must report the same year
        assert abs(s[0] - fs["sales"][0]) < 0.6 and e[0] == fs["eps"][0] \
            and abs(STMT[fy]["shares"][0] - fs["shares"][0]) < 0.6, (q, "Q4 release vs 10-K", s[0], fs, STMT[fy]["shares"])
        assert fs["eps"][1] == SEL[fy][3][1], (q, "the release's prior year equals the 10-K's: no restatement")
    divs_seen.append((pr, rate, dv.group(1)))
    PRINTS.append(pr)

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: sales summary (total U.S. sales {r['us_stated_pct']:+.1f}%, international {r['intl_stated_pct']:+.1f}%, "
        f"total {r['total_stated_pct']:+.1f}% reported"
        + (f", {r['lc_stated_pct']:+.1f}% organic" if r["lc_stated_pct"] is not None else
           f", {r['comparable_op_pct']:+.1f}% comparable operational") +
        f"), consolidated statement of earnings (net sales ${r['rev_m']:,.1f}M vs ${r['rev_prior_m']:,.1f}M, cost of products sold, "
        f"earnings before taxes ${r['pretax_m']:,.1f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), the declared dividend")

# ── the one-off tests of 2017-2020 (per share and after tax, on the specified items each Q4 release lists for the year, the 2016
#    reading): the releases give the year's net total, intangible amortization (recurring) among the items. 2017 fails with the
#    amortization left out at its whole pre-tax amount (an upper bound on its after-tax amount): its tax reform charge alone exceeds
#    the year's continuing income; 2018-2020 pass with it left out (2018 would fail only if the recurring amortization were counted) ──
OFF = {
    2017: ("Q4 2017", r"2017 Earnings and Diluted Earnings per Common Share from Continuing Operations, excluding Specified Items, excludes "
                      r"net after-tax charges of \$4\.047 billion, or \$2\.30 per share, .*? partially offset by a gain on the sale of "
                      r"the AMO business\."),
    2018: ("Q4 2018", r"2018 Net Earnings and Diluted Earnings per Common Share from Continuing Operations, excluding Specified Items, "
                      r"excludes net after-tax charges of \$2\.797 billion, or \$1\.57 per share, .*? restructuring actions\."),
    2019: ("Q4 2019", r"2019 Net Earnings and Diluted Earnings per Common Share from Continuing Operations, excluding Specified Items, "
                      r"excludes net after-tax charges of \$2\.123 billion, or \$1\.18 per share, .*? restructuring actions\."),
    2020: ("Q4 2020", r"2020 Net Earnings and Diluted Earnings per Common Share from Continuing Operations, excluding Specified Items, "
                      r"excludes net after-tax charges of \$2\.081 billion, or \$1\.16 per share, .*? litigation settlement\."),
}
ONE_OFF = {}
for y, (q, rx) in OFF.items():
    p = PREL[q]
    s_ = sentence(p, rx)
    per = float(re.search(r"or \$(\d\.\d\d) per share", s_).group(1))
    items = float(re.search(r"\$(\d\.\d+) billion", s_).group(1)) * 1000
    fs = FULL[y]
    gaap, adj, amort = fs["eps"][0], fs["adj"][0], fs["am"][0]
    assert round(gaap + per, 2) == adj, (y, gaap, per, adj)
    cont, _ = row(p, r"Earnings (\(Loss\) )?from Continuing Operations", 1)
    cont = cont[0]
    assert abs(cont - SEL[y][2][0]) < 0.6, (y, cont)
    ONE_OFF[y] = dict(q=q, gaap=gaap, adj=adj, per=per, items=items, amort=amort, cont=cont, text=s_)
    assert (items - amort > cont) == (y == 2017), (y, "the test's outcome changed: decide again", items, amort, cont)
TAX17 = sentence(PREL["Q4 2017"], r"2017 Tax expense on Earnings from Continuing Operations includes the net expense of \$1\.46 billion "
                                  r"for the estimated impact of U\.S\. tax reform")
assert 1460 > ONE_OFF[2017]["cont"]
o = ONE_OFF[2017]
EXCL_2017 = (f"a distorted year: GAAP diluted EPS from continuing operations ${o['gaap']:.2f}, earnings from continuing operations "
             f"${o['cont']:,.0f}M (Q4 2017 release), while the release lists ('{o['text']}') net after-tax charges of ${o['items']:,.0f}M; "
             f"less intangible amortization (recurring) at its whole pre-tax ${o['amort']:,.0f}M, the rest of the listed items exceed "
             f"the year's income, the tax reform charge alone among them ('{TAX17}'), so reported EPS is under half the year's EPS "
             f"without them (the AAPL FY2002 test); the company's ${o['adj']:.2f} also removes the recurring amortization, so no figure "
             f"excluding only one-offs is published; as the latest year it is excluded and its own days leave the P/E window (the NKE "
             f"FY2018 rule)")
pr17 = next(x for x in PRINTS if x["quarter"] == "Q4 2017")
pr17["fy_actual"]["excluded"] = EXCL_2017


def oneoff_text(y):
    o = ONE_OFF[y]
    return (f"{y} ${o['gaap']:.2f} against the company's ${o['adj']:.2f}: listed items ${o['items']:,.0f}M after tax, intangible "
            f"amortization (${o['amort']:,.0f}M pre-tax) among them, so the rest are under the year's ${o['cont']:,.0f}M of continuing "
            f"income ({o['q']} release)")


for y in OFF:
    SOURCES[{"Q4 2017": "AB69", "Q4 2018": "AB73", "Q4 2019": "AB77", "Q4 2020": "AB81"}[ONE_OFF[y]["q"]]]["supports"] += \
        f"; the {y} specified items, after tax and per share: the one-off test"

# ── guides: the fiscal-year GAAP EPS range (the current-FY EPS), the organic sales growth range (BASE: the fiscal-year guide
#    excluding exchange, the r2 fallback with no next-quarter guide), the adjusted range shown only; a suspension voids every
#    earlier field of the year ('withdrawn'); an 'at least' GAAP figure is a one-sided bound, text only ('eps_bound') ──
GA = r"(GAAP|Generally Accepted Accounting Principles \(GAAP\))"
ADJ = (r"Excluding specified items, projected adjusted diluted earnings per share from continuing operations would be (?:at least )?"
       r"\$(\d\.\d\d)(?: to \$(\d\.\d\d))? for (?:the )?full[- ]year 20\d\d\.")
G = [  # (doc, fy, kind, regex)
    ("Q4 2017", 2018, "range", r"Abbott is issuing full-year 2018 guidance for diluted earnings per share from continuing operations under "
                               r"Generally Accepted Accounting Principles \(GAAP\) of \$1\.22 to \$1\.32\."),
    ("Q1 2018", 2018, "range", r"Abbott projects 2018 diluted earnings per share from continuing operations under " + GA + r" of \$1\.23 to \$1\.33\."),
    ("Q2 2018", 2018, "range", r"Abbott projects 2018 diluted earnings per share from continuing operations under " + GA + r" of \$1\.34 to \$1\.40\."),
    ("Q3 2018", 2018, "range", r"Abbott is narrowing its 2018 diluted earnings per share from continuing operations under " + GA
                               + r" to \$1\.33 to \$1\.35\."),
    ("Q4 2018", 2019, "range", r"Abbott is issuing full-year 2019 guidance for organic sales growth of 6\.5 to 7\.5 percent\d?, which excludes "
                               r"the impact of foreign exchange, and diluted earnings per share from continuing operations under " + GA
                               + r" of \$1\.80 to \$1\.90\."),
    ("Q1 2019", 2019, "range", r"Abbott projects 2019 diluted earnings per share from continuing operations under " + GA + r" of \$1\.95 to \$2\.05\."),
    ("Q2 2019", 2019, "range", r"Abbott projects 2019 organic sales growth of 7\.0 to 8\.0 percent\d?, and diluted earnings per share from "
                               r"continuing operations under " + GA + r" of \$2\.06 to \$2\.12\."),
    ("Q3 2019", 2019, "range", r"Abbott is narrowing its guidance for 2019 diluted earnings per share from continuing operations under " + GA
                               + r" to \$2\.06 to \$2\.08\."),
    ("Q4 2019", 2020, "range", r"Abbott is issuing full-year 2020 guidance for organic sales growth of 7\.0 to 8\.0 percent\d?, which excludes "
                               r"the impact of foreign exchange, and diluted earnings per share from continuing operations under " + GA
                               + r" of \$2\.35 to \$2\.45\."),
    ("Q1 2020", 2020, "withdrawn", r"Due to uncertainties regarding the duration and impact of the coronavirus \(COVID-19\) pandemic, Abbott "
                                   r"is suspending its previously announced annual guidance for 2020\."),
    ("Q2 2020", 2020, "bound", r"Abbott projects full-year 2020 diluted earnings per share from continuing operations under GAAP of at least \$2\.00\."),
    ("Q3 2020", 2020, "bound", r"Abbott projects full-year 2020 diluted earnings per share from continuing operations under GAAP of at least \$2\.35\."),
    ("Q4 2020", 2021, "bound", r"Abbott projects full-year 2021 diluted earnings per share from continuing operations under GAAP of at least \$3\.74\."),
    ("Q1 2021", 2021, "bound", r"Abbott projects 2021 diluted earnings per share from continuing operations under " + GA + r" of at least \$3\.74\."),
    ("8-K of 2021-06-03", 2021, "range", r"Abbott projects 2021 diluted earnings per share from continuing operations under GAAP of \$2\.75 to \$2\.95\."),
    ("Q2 2021", 2021, "range", r"Abbott projects 2021 diluted earnings per share from continuing operations under GAAP of \$2\.75 to \$2\.95\."),
    ("Q3 2021", 2021, "range", r"Abbott projects 2021 diluted earnings per share from continuing operations under GAAP of \$3\.55 to \$3\.65\."),
]
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
SID["8-K of 2021-06-03"], ACC["8-K of 2021-06-03"], PREL["8-K of 2021-06-03"] = "AB85", UPD, PUPD
for doc, gfy, kind, rg in G:
    p = PREL[doc]
    pub, _ = dated(ACC[doc])
    g = {"fy": gfy, "published": pub, "source": SID[doc], "doc": doc if doc.startswith("8-K") else f"{doc} release"}
    s_ = sentence(p, rg)
    if kind == "withdrawn":
        g["withdrawn"], g["withdrawn_quote"] = True, s_
        g["withdrawn_note"] = "the company suspends its 2020 guidance: every earlier field of the year is void (the SPGI, UNH and MMM rule)"
    elif kind == "bound":
        g["eps_bound"] = (f"'{s_}': a one-sided bound, no field (the UNH, AXP, SYK and MMM reading)")
    else:
        v = [float(x) for x in re.findall(r"\$(\d\.\d\d)", s_)]
        g["eps_guide"], g["eps_quote"] = [v[-2], v[-1]], s_
        m = re.search(r"organic sales growth of (\d\.\d) to (\d\.\d) percent", s_)
        if m:
            g["rev_guide"], g["rev_quote"] = [float(m.group(1)), float(m.group(2))], s_
            g["rev_basis"] = "organic sales growth (excluding the impact of foreign exchange), the fiscal year"
    if kind != "withdrawn":
        m = re.search(ADJ, norm(text(p)))
        assert m, (doc, "adjusted range")
        quote(p, m.group(0))
        if m.group(2):
            g["eps_adj"], g["eps_adj_quote"] = [float(m.group(1)), float(m.group(2))], m.group(0)
            g["adj_why"] = "it also removes intangible amortization, besides cost reduction and other costs, which recur"
        else:
            g["eps_adj_bound"] = f"'{m.group(0)}' (a bound, shown only)"
    GUIDES.append(g)
for g in GUIDES:
    s = SOURCES[g["source"]]
    if "eps_guide" in g and g["source"] != "AB85":
        s["supports"] += (f"; FY{g['fy']} guide: GAAP EPS ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}"
                          + (f", organic sales growth {g['rev_guide'][0]:.1f}-{g['rev_guide'][1]:.1f}%" if "rev_guide" in g else "")
                          + (f", excluding specified items ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" if "eps_adj" in g else ""))
    elif "withdrawn" in g:
        s["supports"] += f"; FY{g['fy']} guide suspended"
    elif "eps_bound" in g:
        s["supports"] += f"; FY{g['fy']} GAAP EPS guide 'at least' a figure (a bound)"

# ── dividends: the quarterly rate each release states as declared, a rate first stated in a release counting from it ──
DIVS = []
last = BASE["dividends"][-1]["quarterly"]
for pr, rate, txt in divs_seen:
    if rate != last:
        DIVS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate,
                     "note": f"${rate:.3f} quarterly ('{txt}', {pr['quarter']} release)"})
        last = rate

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. The vintages
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FIRST_2017 = (EXCL_2017.split("; as the latest year")[0].replace("(Q4 2017 release)", "(Q4 2017 release; FY2017 10-K, Item 6)")
              + "; not the latest year once 2018 is in the history, it takes the years before it (2016, distorted too, among them), so "
              "the history and the P/E window start with 2018 (the ACN FY02 and PFE 2003 rule, as for 2006 and 2012)")
THEME_NOTE = ("no Abbott 10-K to this date contains the words cloud, e-commerce, streaming, electric vehicle, crypto or blockchain, and "
              "Abbott holds no oil, gas or coal reserves and no refining")


def all_divs(day):
    return [d for d in BASE["dividends"] + DIVS if d["published"] <= day]


def vintage(fy):
    p = P10K[fy]
    pub = SOURCES[TENK_ID[fy]]["published"]
    first = 2013 if fy == 2017 else 2018
    eps, rev, shares, gaap = {}, {}, {}, {}
    eps_src, rev_src, sh_src = {}, {}, {}
    for f in sorted(SEL):                     # each year from the latest filing that reports it
        if f > fy:
            continue
        h, s, _, e = SEL[f]
        for j, y in enumerate(h):
            gaap[str(y)] = e[j]
            if y >= first:
                eps[str(y)], rev[str(y)] = e[j], round(s[j] / 1000, 3)
                eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
    for f in sorted(STMT):                    # diluted shares from the statements of earnings (three years each)
        if f > fy:
            continue
        for j in range(3):
            if f - j >= first:
                shares[str(f - j)] = round(STMT[f]["shares"][j], 3)
                sh_src[str(f - j)] = TENK_ID[f]
    if fy == 2017:                            # 2013-2014 shares: the FY2013-FY2016 statements, carried from the FY2016 vintage
        for y in ("2013", "2014"):
            shares[y], sh_src[y] = V16["diluted_shares_m"][y], V16["shares_sources"][y]
    srt = lambda d: {y: d[y] for y in sorted(d, key=int)}
    st, (us_all, co_all), cf = STMT[fy], GEO[fy], CASH[fy]
    why = [f"'{sentence(p, WHY['business'])}' (FY{fy} 10-K)", f"'{sentence(p, WHY['patent'])}' (FY{fy} 10-K)"]
    if fy == 2017:
        divq = sentence(p, DIVQ)
        q_rate = float("0" + re.search(DIVQ, norm(text(p))).group(1))
        dnote = f"${q_rate:.3f} quarterly, the latest rate the vintage states ('{divq}')"
    else:                                     # the 10-Ks from FY2018 state only the year's declared total
        dy = sentence(p, DIVY[fy])
        tot, prev_tot = [float(x) for x in re.search(DIVY[fy], norm(text(p))).groups()]
        ds = all_divs(pub)
        q_rate, q_prev = ds[-1]["quarterly"], ds[-2]["quarterly"]
        assert round(3 * q_prev + q_rate, 3) == tot and ds[-1]["published"][:4] == str(fy + 1), (fy, tot, q_prev, q_rate)
        dnote = (f"${q_rate:.3f} quarterly, the rate the Q4 {fy} release first states; the 10-K states only the year's total "
                 f"('{dy}': three quarters at ${q_prev:.3f} and the fourth at ${q_rate:.3f})")
    groups = [[n, round(v / 1000, 3), pct(v, v0)] for n, v, v0 in segments(fy)]
    groups.sort(key=lambda g: -g[1])
    climate = norm(text(p)).count(CLIMATE)
    if climate:
        quote(p, CLIMATE)
    v = {
        "published": pub,
        "sources": sorted({*eps_src.values(), *sh_src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Abbott Laboratories", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": (f"health care products by the FY{fy} 10-K's segments: established pharmaceuticals, nutritionals, diagnostics "
                          f"and " + ("cardiovascular and neuromodulation" if fy < 2019 else "medical devices")),
        "fiscal_year_ends": {y: f"{y}-12-31" for y in srt(gaap)},
        "eps_gaap": srt(gaap),
        "eps_normalized": srt(eps), "eps_sources": srt(eps_src),
        "revenue_usd_b": srt(rev), "revenue_sources": srt(rev_src), "revenue_label": "net sales",
        "diluted_shares_m": srt(shares), "shares_sources": srt(sh_src),
        "shares_note": "average shares plus dilutive stock options, millions (each 10-K's statement of earnings)",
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
        "dividend_note": dnote,
        "cash_return_text": f"dividends ${q_rate:.3f} a quarter; purchases of common shares ${-cf['rep']:,.0f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} net sales to external customers by reportable segment, the rest as Other (FY{fy} 10-K, Note on segments)",
        "why": "; ".join(why),
        "pe_window_start": f"{first}-01-01",
        "eps_first_excluded": dict(V16["eps_first_excluded"]) if fy == 2017 else {"2017": FIRST_2017},
        "theme_note": THEME_NOTE + (f" (the FY{fy} 10-K's only climate words are its risk factors' '{CLIMATE}')" if climate else ""),
    }
    if fy == 2017:
        assert SEL[2017][3][SEL[2017][0].index(2016)] == 0.71 and "2016" in V16["eps_excluded"]
        v["eps_excluded"] = {"2016": V16["eps_excluded"]["2016"],
                             "2017": EXCL_2017.replace("(Q4 2017 release)", "(Q4 2017 release; FY2017 10-K, Item 6)")}
        for y in ("2016", "2017"):
            del v["eps_normalized"][y], v["eps_sources"][y]
    v["normalization"] = (
        "diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (Item 6"
        + (", the FY2020 10-K's statement of earnings, which has no Item 6 table" if fy == 2020 else "") +
        "; no year restated); the company's EPS 'excluding specified items' also removes intangible amortization, cost reduction "
        "and other costs, which recur, so it is shown only (the PFE, BMY and LLY rule); "
        + ("2012 fails the one-off test on the restated basis, so the history starts with 2013; 2016 and 2017 fail it (below): 2016, no "
           "longer the latest year, would take the years before it, but the only later year is excluded too, which would leave neither, "
           "so it leaves only itself (the MU FY2006 reading); "
           if fy == 2017 else
           "2017 fails the one-off test and, not the latest year, takes the years before it, so the history starts with 2018; ")
        + "; ".join(oneoff_text(y) for y in range(2018, fy + 1))
        + (" (each the rest of its listed items under its continuing income)" if fy >= 2018 else ""))
    return v


VINTAGES = {fy: vintage(fy) for fy in TENK}
for fy in (2018, 2019, 2020):
    assert SEL[fy][3][0] >= ONE_OFF[fy]["gaap"] - 1e-9

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Assemble: every earlier fact unchanged, appended in publication order
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
F["_doc_2018_2021"] = (
    "2018-2021 appended by retro/generators/abt/gen_abt_1821.py from the filings accepted 2018-01-01 to 2021-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served edgar.py's generic client name on 2026-12-22); every earlier fact unchanged "
    "(asserted). Vintages: the FY2017-FY2020 10-Ks, each year from the latest filing that reports it (no year restated; the FY2020 "
    "10-K has no Item 6 table, so its statement of earnings' three years); 2017 fails the one-off test as the latest year "
    "('eps_excluded', with 2016 leaving only itself), and from 2018 it takes the years before it ('eps_first_excluded'). Prints: the "
    "Q4 2017 to Q3 2021 releases, every one accepted before the open; the Q4 2017 print's year is excluded ('fy_actual.excluded'); "
    "from Q1 2018 the sales summary states reported and organic growth, 'lc_pct' the organic growth. Guides: GAAP EPS ranges (the "
    "current-FY EPS), the organic sales growth ranges ('rev_guide', BASE), the 2020 suspension ('withdrawn'), 'at least' bounds "
    "('eps_bound', text only) and the adjusted ranges (shown only); the 8-K of 2021-06-03's updated outlook is a guide. Dividends: "
    "the first filing that states each quarterly rate.")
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
    assert all(x["published"] >= "2018-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_abt_1821.json"), "w", encoding="utf-8") as fh:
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
          v["dividend_annual"])
for g in GUIDES:
    print(g["doc"], g["fy"], g["published"], g.get("eps_guide"), g.get("rev_guide"), g.get("eps_adj"), "W" if g.get("withdrawn") else "",
          "B" if g.get("eps_bound") else "")
for d in DIVS:
    print(d["published"], d["quarterly"])
