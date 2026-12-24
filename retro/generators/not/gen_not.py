#!/usr/bin/env python3
"""
Generate retro/facts/NOT.json (Novartis AG, NYSE: NVS, CIK 1114448; NOT is the series key) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/not/gen_not.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1114448 DIR
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2001-01-01 --to 2009-12-31 --forms 20-F 20-F/A
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2007-01-01 --to 2009-12-31 --forms 6-K 6-K/A

Every figure is read from its own row by label, every rate is computed here, every quotation is asserted in its own filing and written
to FILINGS_DIR/checklist.json for retro/tools/verbatim.py. --check regenerates the sheet and compares it with the committed one.
A results release is dated by its own dateline ("Basel, January 17, 2008"), as the Form 6-K that carries it was filed up to six days
later. Method notes: retro/README.md, "NOT". To extend: add rows to ANNUAL, VINTAGE_FYS, REL and WORDS (or a sibling generator that
appends, the AZN gen_azn_2010.py form).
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
OUT = os.path.join(ROOT, "retro", "facts", "NOT.json")
ET = ZoneInfo("America/New_York")
CIK = "1114448"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("NVS")
CLOSE = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c
         for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
DAYS = sorted(CLOSE)
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule (EDGAR gives the date alone, 00:00 ET, for the oldest filings)."""
    t = dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day, stamp = t.date().isoformat(), t.strftime("%Y-%m-%d %H:%M")
    if t.strftime("%H:%M") == "00:00":
        return day, f"{day} (EDGAR gives the date alone)"
    if t.strftime("%H:%M") >= "16:00":
        return next(d for d in DAYS if d > day), f"{stamp} ET, after the close"
    return day, f"{stamp} ET, " + ("before the open" if t.strftime("%H:%M") < "09:30" else "during the session")


def path(acc, pat):
    ps = sorted(glob.glob(os.path.join(D, "other", acc, pat)))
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
    assert norm(s) in norm(text(p)), (p, s[:140])
    if s not in CHECKLIST.setdefault(p, []):
        CHECKLIST[p].append(s)
    return s


def find(p, pat):
    m = re.search(pat, norm(text(p)))
    assert m, (p, pat)
    quote(p, m.group(0))
    return m


def tok(c):
    """One cell as a number (None for a dash); '$', '%', spaces and thousands commas dropped; '-', '–' or parentheses are negative."""
    c = re.sub(r"[$%,+\s*]", "", c).replace("–", "-").replace("—", "-")
    if c in ("-", ""):
        return None
    return -float(c.strip("()")) if c.startswith("(") else float(c)


def cells(line):
    return [tok(c) for c in line.split("|")[1:]
            if re.fullmatch(r"\$?\s*[(+–-]?\s*\$?\d[\d,\s]*(\.\d+)?\s*\)?\s*%?", c.strip()) or c.strip() in ("-", "—", "–")]


def label(line):
    return line.split("|")[0].strip()


def row(p, pat, n, k=0, start=0):
    """The k-th row (from line start) whose label matches pat in full and which has exactly n figures; recorded for verbatim.py."""
    rs = [l for l in text(p).split("\n")[start:] if re.fullmatch(pat, label(l)) and len(cells(l)) == n]
    assert len(rs) > k, (p, pat, n, k)
    quote(p, rs[k])
    return cells(rs[k])


def url_for(acc, doc):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


SOURCES = {}
pct = lambda a, b: round((a / b - 1) * 100, 1)

# ═══ 1. The annual reports on Form 20-F ══════════════════════════════════════════════════════════════════════════════════════════
ANNUAL = {2001: ("NT1", "0000912057-02-010233"), 2003: ("NT2", "0001047469-04-002525"), 2004: ("NT3", "0001047469-05-001778"),
          2005: ("NT4", "0001047469-06-001059"), 2006: ("NT5", "0001047469-07-000510"), 2007: ("NT9", "0001047469-08-000606"),
          2008: ("NT14", "0001047469-09-000435")}
VINTAGE_FYS = (2006, 2007, 2008)
SUPPORTS = {2001: "diluted average shares 1999-2000; the ADS split of 2000-05-11 and the ratio of one ADS to one share from 2001-05-07",
            2003: "selected financial data in dollars: 1999; net sales by country 2001-2003; diluted average shares 2001",
            2004: "selected financial data: 2000; diluted average shares 2002", 2005: "selected financial data: 2001; net sales by country 2003-2005; diluted average shares 2003"}
PA, AID = {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"Novartis FY{fy} Form 20-F",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": SUPPORTS.get(fy, "selected financial data, income and cash flow statements, balance sheet, net sales by division "
                                                 "and by country, earnings per share note, risk factors, dividends")}
COVER_Q = "American Depositary Shares each representing 1 share, nominal value CHF 0.50 per share"
for fy in VINTAGE_FYS:                      # the ratio of ADSs to shares: one to one on each cover
    quote(PA[fy], COVER_Q)
quote(PA[2001], "American Depositary Shares each representing 1 ordinary share")
SPLIT_Q = quote(PA[2001], "A 2-for-1 share split for the ADSs was affected on May 11, 2000. A 40-for-1 share split of the shares was affected on "
                          "May 7, 2001 simultaneously with an ADS-to-share ratio change from 40-for-1 to 1-for-1.")

# Selected financial data: net sales, income before taxes and diluted EPS in dollars, each year from the table that prints it
S = {}      # {year: {vintage of the report: (sales, income before taxes, taxes, diluted EPS of continuing operations, total diluted EPS)}}


def put_year(y, f, sales, pre, tax, eps, total):
    S.setdefault(y, {})[f] = dict(sales=sales, pretax=pre, tax=-tax, eps=eps, total=total)


OPS_Q = quote(PA[2003], "(1)Financial data presented on a continuing basis, excluding the results of the Agribusiness Division, which was spun-off in 2000.")
quote(PA[2004], OPS_Q)
a, b, c, e = (row(PA[2003], p, 7) for p in ("Net sales", "Income before taxes and minority interests", "Taxes", r"Diluted earnings per share in \$\(2\)"))
quote(PA[2003], "2003 | 2002 | 2001 | 2000 | 2000(1) | 1999 | 1999(1)")
put_year(1999, 2003, a[6], b[6], c[6], e[6], e[5])       # the continuing column (1); the total beside it
a, b, c, e = (row(PA[2004], p, 6) for p in ("Net sales", "Income before taxes and minority interests", "Taxes", r"Diluted earnings per share in \$\(2\)"))
quote(PA[2004], "2004 | 2003 | 2002 | 2001 | 2000 | 2000(1)")
put_year(2000, 2004, a[5], b[5], c[5], e[5], e[4])
a, b, c, e = (row(PA[2005], p, 7) for p in ("Net sales", "Income before taxes", "Taxes", r"Diluted earnings per share in \$"))
quote(PA[2005], "2005 | 2004(1) Restated | 2004(2) Pro Forma | 2003(1) Restated | 2003(2) Pro Forma | 2002(1)(3) Restated | 2001(1)(3) Restated")
put_year(2001, 2005, a[6], b[6], c[6], e[6], e[6])       # restated for the standards adopted in 2005; no discontinued operation
R05 = {"sales": (a[3], a[1]), "pretax": (b[3], b[1])}     # 2003 and 2004, restated on one basis (rule T)
cont = "from continuing operations"
a, b, c, e, t = (row(PA[2006], p, 6) for p in (f"Net sales {cont}", f"Income before taxes {cont}", "Taxes",
                                               r"Continuing operations diluted earnings per share in \$", r"Total diluted earnings per share in \$"))
quote(PA[2006], "2006 | 2005 | 2004(1) Pro Forma | 2004(2) | 2003(2) | 2002(2)")
for y, i in ((2006, 0), (2005, 1), (2004, 3), (2003, 4), (2002, 5)):
    put_year(y, 2006, a[i], b[i], c[i], e[i], t[i])
PF04 = dict(sales=a[2], pretax=b[2], eps=e[2])            # 2004 pro forma, the basis comparable with 2005 (rule T)
a, b, c, e, t = (row(PA[2007], p, 5) for p in (f"Net sales {cont}", f"Income before taxes {cont}", "Taxes",
                                               r"Continuing operations diluted earnings per share in \$", r"Total diluted earnings per share in \$"))
quote(PA[2007], "2007 | 2006 | 2005 | 2004(1) | 2003(1)")
for i, y in enumerate(range(2007, 2002, -1)):
    put_year(y, 2007, a[i], b[i], c[i], e[i], t[i])
a, b, c = (row(PA[2008], p, 5) for p in (f"Net sales {cont}", f"Income before taxes {cont}", "Taxes"))
e, t = row(PA[2008], "—Continuing operations", 5, 1), row(PA[2008], "—Total", 5, 1)      # the second block: diluted
assert e[0] < row(PA[2008], "—Continuing operations", 5, 0)[0]
quote(PA[2008], "2008 | 2007 | 2006 | 2005 | 2004(1)")
for i, y in enumerate(range(2008, 2003, -1)):
    put_year(y, 2008, a[i], b[i], c[i], e[i], t[i])
for y in S:                                               # a year two reports print on one basis agrees
    if {2007, 2008} <= set(S[y]):
        assert S[y][2007] == S[y][2008], y
NOTCOMP_Q = quote(PA[2006], "Data for 2004, 2003 and 2002 is therefore not comparable with 2006, 2005 and 2004 pro forma.")


def diluted(fy, us_gaap=False):
    """Diluted weighted average shares, three years, newest first, in millions."""
    r = row(PA[fy], "Weighted average number of shares for diluted earnings per share" + (" under US GAAP" if us_gaap else ""), 3)
    return {fy - j: round(v / 1e6, 1) for j, v in enumerate(r)}


# From 2005 (and restated for 2004 and 2003) the employee share foundation is consolidated and its shares leave the count. The earlier
# reports print the same count beside the older one, in their US GAAP reconciliation: 2003's is the same number to the last share.
SH, SH_IFRS_OLD = {}, {}
FOUND_Q = quote(PA[2004], "Weighted average number of treasury shares due to consolidation of the employee share participation foundation under US GAAP")
assert row(PA[2004], "Weighted average number of shares for diluted earnings per share under US GAAP", 3)[1] == \
       row(PA[2005], "Weighted average number of shares for diluted earnings per share", 3)[2] == 2411884788
for f, ys in ((2001, (1999, 2000)), (2003, (2001,)), (2004, (2002,))):
    new, old = diluted(f, True), diluted(f)
    for y in ys:
        SH[y], SH_IFRS_OLD[y] = {f: new[y]}, {f: old[y]}
for f in (2005, 2006, 2007, 2008):
    for y, v in diluted(f).items():
        SH.setdefault(y, {})[f] = v
for y, v in SH.items():
    assert len(set(v.values())) == 1, (y, v)              # no report changes a year's count

# ═══ 2. Rule T: fiscal 2002-2006, each change from the latest 20-F public on 2008-01-04 that prints both years on one basis ══════════


def usa(fy):
    """Net sales to customers in the USA, the whole Group: the geographic note's row, three years (dollars and share of the total)."""
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "USA" and len(cells(l)) >= 12)
    quote(PA[fy], r)
    c_ = cells(r)
    return {fy - j: c_[2 * j] for j in range(3)}


def group_total(fy):
    """The Group's net sales to third parties, discontinued operations included (the segment note's last three figures)."""
    if fy == 2003:
        return dict(zip((2003, 2002, 2001), row(PA[2003], "Net sales", 7)[:3]))
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "Net sales to third parties" and len(cells(l)) >= 12 and "|" in l)
    quote(PA[fy], r)
    return dict(zip((fy, fy - 1, fy - 2), cells(r)[-3:]))


US = {fy: usa(fy) for fy in (2003, 2005, 2006)}
GT = {fy: group_total(fy) for fy in (2003, 2005, 2006)}
for fy, d in US.items():
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "USA" and len(cells(l)) >= 12)
    for j in range(3):                                     # the printed share of the total confirms the denominator
        assert abs(d[fy - j] / GT[fy][fy - j] * 100 - cells(r)[2 * j + 1]) < 0.51, (fy, fy - j)
IS03 = [row(PA[2003], "Cost of Goods Sold", 3, 0, 2600), row(PA[2003], "Income before taxes and minority interests", 3, 0, 2600)]
IS04 = [row(PA[2004], "Net sales", 3), row(PA[2004], "Cost of Goods Sold", 3), row(PA[2004], "Income before taxes and minority interests", 3, 0, 2800)]
IS05 = row(PA[2005], "Cost of Goods Sold", 3)
IS06 = [row(PA[2006], f"Net sales {cont}", 3), row(PA[2006], "Cost of Goods Sold", 3)]
assert IS04[2][1:] == [6068, 5698] and IS03[1][:2] == IS04[2][1:]      # both years, as the FY2003 20-F has them
assert IS06[0] == [S[2006][2006]["sales"], S[2005][2006]["sales"], PF04["sales"]]
g03 = row(PA[2003], "Net sales", 7)
RT = {"2002": dict(source="NT2", us=2003, s=(g03[2], g03[1]), c=(IS03[0][2], IS03[0][1]), p=(IS03[1][2], IS03[1][1])),
      "2003": dict(source="NT3", us=2003, s=(IS04[0][1], IS04[0][0]), c=(IS04[1][1], IS04[1][0]), p=(IS04[2][1], IS04[2][0])),
      "2004": dict(source="NT4", us=2005, s=R05["sales"], c=(IS05[2], IS05[1]), p=R05["pretax"]),
      "2005": dict(source="NT5", us=2006, s=(PF04["sales"], S[2005][2006]["sales"]), c=(IS06[1][2], IS06[1][1]), p=(PF04["pretax"], S[2005][2006]["pretax"])),
      "2006": dict(source="NT5", us=2006, s=(S[2005][2006]["sales"], S[2006][2006]["sales"]), c=(IS06[1][1], IS06[1][0]),
                   p=(S[2005][2006]["pretax"], S[2006][2006]["pretax"]))}
# 2003 over 2002 comes from the FY2004 20-F's three-year statement (2004, 2003, 2002)
RT["2003"].update(s=(IS04[0][2], IS04[0][1]), c=(IS04[1][2], IS04[1][1]), p=(IS04[2][2], IS04[2][1]))
RT = {y: {"source": r["source"], "us_source": AID[r["us"]], "us_m": [US[r["us"]][int(y) - 1], US[r["us"]][int(y)]],
          "total_m": [GT[r["us"]][int(y) - 1], GT[r["us"]][int(y)]], "revenues_m": list(r["s"]), "product_sales_m": list(r["s"]),
          "cost_of_sales_m": [-x for x in r["c"]], "pretax_m": list(r["p"])} for y, r in RT.items()}


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["revenues_m"][1] / r["revenues_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["revenues_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {"_doc": ("Rule T thresholds over fiscal 2002-2006, five annual changes, each from the latest 20-F public on 2008-01-04 that prints "
                   "both years on one basis: 2002 from the FY2003 20-F, 2003 from the FY2004 20-F, 2004 from the FY2005 20-F (both years restated for "
                   "the standards adopted in 2005), 2005 (against the 2004 pro forma the company calls comparable) and 2006 from the FY2006 20-F, "
                   "continuing operations. Sales to customers in the USA from the geographic notes of the FY2003, FY2005 and FY2006 20-Fs, the "
                   "rest of the world as the difference, the whole Group with its discontinued operations (the notes give no other total). As "
                   "published, charges included. The gross margin is net sales less cost of goods sold over net sales (other revenues left out); the "
                   "pre-tax margin income before taxes over net sales. Thresholds: XBULL the best value, BULL the median, BASE the worst, BEAR one "
                   "median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp.")}
for k, unit in (("us", 1), ("intl", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RT.items()}
    v = sorted(vals.values())
    med = v[len(v) // 2]
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    keys = {"us": ("us_m", "total_m"), "intl": ("us_m", "total_m"), "sales": ("revenues_m",), "gross_margin": ("product_sales_m", "cost_of_sales_m"),
            "pretax_margin": ("revenues_m", "pretax_m")}[k]
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals,
                 "raw": {y: {"source": r["source"], "us_source": r["us_source"], **{kk: r[kk] for kk in keys}} for y, r in RT.items()},
                 "thresholds": {"BEAR": rnd(v[0] + (v[0] - med)), "BASE": rnd(v[0]), "BULL": rnd(med), "XBULL": rnd(v[-1])}}

# ═══ 3. The results releases (each in the Form 6-K that carries it) ══════════════════════════════════════════════════════════════
REL = [("Q2 2007", "NT6", "0001104659-07-054764", "2007-07-17", "Q3 2007 print (mid-October)"),
       ("Q3 2007", "NT7", "0001104659-07-075945", "2007-10-18", "Q4 2007 print (mid-January)"),
       ("Q4 2007", "NT8", "0001104659-08-003981", "2008-01-17", "Q1 2008 print (late April)"),
       ("Q1 2008", "NT10", "0001104659-08-025717", "2008-04-21", "Q2 2008 print (mid-July)"),
       ("Q2 2008", "NT11", "0001104659-08-046283", "2008-07-17", "Q3 2008 print (late October)"),
       ("Q3 2008", "NT12", "0001104659-08-064720", "2008-10-20", "Q4 2008 print (late January)"),
       ("Q4 2008", "NT13", "0001104659-09-004874", "2009-01-28", "Q1 2009 print (late April)"),
       ("Q1 2009", "NT15", "0001104659-09-026234", "2009-04-23", "Q2 2009 print (mid-July)"),
       ("Q2 2009", "NT16", "0001104659-09-043532", "2009-07-16", "Q3 2009 print (late October)"),
       ("Q3 2009", "NT17", "0001104659-09-060429", "2009-10-22", "Q4 2009 print (late January)")]
RETQ = {"Q2 2007": r"Shares worth USD 0\.8 billion were already repurchased during the 2007 first half",
        "Q3 2007": r"Shares worth USD 3\.0 billion were repurchased in the first nine months of 2007, including USD 2\.2 billion during the third quarter",
        "Q4 2007": r"completed its fourth and fifth share repurchase programs during 2007, with a total of 85\.3 million shares worth CHF 4\.7 billion",
        "Q1 2008": r"Four million shares were repurchased for USD 194 million since the start of the sixth share repurchase program in March 2008",
        "Q2 2008": r"This program was suspended in April 2008 after Novartis announced the Alcon agreement",
        "Q3 2008": r"Novartis suspended its share repurchase program in April 2008 after announcing the Alcon agreement",
        "Q4 2008": r"A total of USD 0\.4 billion in treasury shares were repurchased in 2008",
        "Q1 2009": r"no transactions have taken place on the second trading line since this program was suspended in April 2008",
        "Q2 2009": r"the dividend payment in the 2009 first quarter amounting to USD 3\.9 billion, an 18% increase in US dollars",
        "Q3 2009": r"the dividend payment in the 2009 first quarter amounting to USD 3\.9 billion"}
ORD = {"1": "First quarter", "2": "Second quarter", "3": "Third quarter", "4": "Fourth quarter"}


def block(p, period):
    """The consolidated income statement whose own heading line is period: {name: [this period, year ago]}, continuing operations."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if re.match(r"Consolidated income statements\b", l) and any(x.startswith(period) for x in lines[j + 1:j + 3]):
            out, dil = {}, False
            for x in lines[j + 1:j + 46]:
                n = label(x)
                dil = dil or n.startswith("Average number of shares outstanding") and "Diluted" in n
                key = {f"Net sales {cont}": "sales", "Cost of Goods Sold": "cogs", f"Income before taxes {cont}": "pretax", "Taxes": "tax"}.get(n) or \
                    ("shares" if n.startswith("Average number of shares outstanding") and "Diluted" in n else
                     "eps" if dil and re.fullmatch(r"[–-] Continuing operations", n) else "eps_total" if dil and re.fullmatch(r"[–-] Total", n) else None)
                if n.startswith("Diluted earnings per share") and len(cells(x)) >= 2:
                    key = "eps_total"
                if key and key not in out and len(cells(x)) >= 2:
                    out[key] = cells(quote(p, x))[:2]
                if "eps" in out and "eps_total" in out:
                    break
            if len(out) == 7:
                return out
    sys.exit(f"{p}: no block {period}")


def geo(p):
    """The last of the release's tables of net sales by region, the quarter's for the whole Group: (US row, total row)."""
    lines = text(p).split("\n")
    j = max(j for j, l in enumerate(lines) if label(l) == "Total" and len(cells(l)) == 6)
    i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == 6)
    return [cells(quote(p, lines[k])) for k in (i, j)]


def lc_of(p, s, s0):
    """Net sales growth in local currencies as the release prints it beside the growth in dollars."""
    g, out = math.floor((s / s0 - 1) * 100 + 0.5), {}
    for l in text(p).split("\n"):
        if re.search(r"Net sales|Total", label(l)) and cells(l)[:2] == [s, s0] and len(cells(l)) >= 4 and cells(l)[2] == g and "local" not in l:
            if cells(l)[3] is not None and abs(cells(l)[3]) < 30 and l.count("|") >= 4:
                out.setdefault(cells(l)[3], l)
    return g, out


def adjusted(p, q, n):
    """The company's adjusted (from Q3 2009, core) basic EPS for the period, n-th of its rows, this year and the year before."""
    rs = [l for l in text(p).split("\n") if re.match(r"(Adjusted|Core) basic earnings per share(\s?from continuing operations)? \|", l)]
    r = rs[n]
    quote(p, r)
    return [float(x) for x in re.findall(r"\d\.\d\d", r)][:2]


PRINTS, PREV, CARRIERS, PP, FULL = [], {}, {}, {}, {}
for q, sid, acc, day, nxt in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    dateline = find(p, rf"Basel, {d.strftime('%B')} {d.day}, {d.year}").group(0)       # the release's own dateline
    assert day in DAYS and d.weekday() < 4                  # Monday to Thursday: the week's model is dated a later day
    furnished, filed = dated(acc)
    assert day <= furnished
    SOURCES[sid] = {"published": day, "filed": (f"released {day} (dateline '{dateline}'); the text is read in the company's Form 6-K"),
                    "title": f"Novartis {q} results release ({d.strftime('%B')} {d.day}, {d.year})",
                    "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": f"{q} net sales, sales by region, cost of goods sold, income before taxes, earnings per share, growth in local currencies, outlook"}
    CARRIERS[q] = {"release": sid, "released": day, "accession": acc, "accepted": filed}
    b = block(p, ORD[qn])
    (s, s0), (c, c0), (t, t0), e, sh = b["sales"], [-x for x in b["cogs"]], b["pretax"], b["eps"], b["shares"]
    us, tot = geo(p)
    g, lcs = lc_of(p, s, s0)
    assert len(lcs) == 1, (q, g, lcs)
    lc, lc_row = next(iter(lcs.items()))
    quote(p, lc_row)
    whole = tot[:2] != [s, s0]                             # the 2007 releases' regional table is the whole Group's, disposals included
    assert not whole or q in ("Q2 2007", "Q3 2007"), (q, tot, s, s0)
    yago = f"{q[:2]} {fy - 1}"
    if yago in PREV:                                       # the year-ago column equals the year-ago release's own (continuing operations)
        assert PREV[yago][:3] == (s0, c0, t0) and abs(PREV[yago][3] - e[1]) < 0.011, (q, PREV[yago], (s0, c0, t0, e[1]))
    PREV[q] = (s, c, t, e[0])
    adj = adjusted(p, q, 0 if qn == "1" else 1)
    word = "core" if q == "Q3 2009" else "adjusted"
    gm, gm0, pm, pm0 = (s - c) / s * 100, (s0 - c0) / s0 * 100, t / s * 100, t0 / s0 * 100
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"dated '{dateline}'; the week's model is dated a later trading day, so the hour plays no part",
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], "geo_total_m": tot[0], "geo_total_prior_m": tot[1], "us_m": us[0], "us_prior_m": us[1],
                  "intl_m": tot[0] - us[0], "intl_prior_m": tot[1] - us[1]},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": pct(us[0], us[1]), "intl_pct": pct(tot[0] - us[0], tot[1] - us[1]),
          "geo_note": (f"US ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${tot[0] - us[0]:,.0f}M against "
                       f"${tot[1] - us[1]:,.0f}M (as reported in dollars; the release's net sales by region" +
                       (", the whole Group's, Medical Nutrition and Gerber to their sale included)" if whole else ")")),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": lc,
          "lc_note": f"net sales from continuing operations {lc:+.0f}% in local currencies, {g:+.0f}% in dollars, as the {q} release prints them",
          "cash_return_text": f"'{find(p, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": (f"diluted EPS of continuing operations ${e[0]:.2f} against ${e[1]:.2f}; the company's {word} basic EPS ${adj[0]:.2f} against "
                       f"${adj[1]:.2f} (shown only)")}
    if qn == "4":
        a = block(p, "Full year")
        (s, s0), (c, c0), (t, t0), (x, x0), e, sh = a["sales"], [-v for v in a["cogs"]], a["pretax"], [-v for v in a["tax"]], a["eps"], a["shares"]
        lines = text(p).split("\n")
        j = next(j for j, l in enumerate(lines) if label(l) == "Total" and len(cells(l)) == 6 and cells(l)[:2] == [s, s0])
        i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == 6)
        us, tot = (cells(quote(p, lines[k])) for k in (i, j))
        assert (e[0], s, round(sh[0], 1), t, x) == (S[fy][fy]["eps"], S[fy][fy]["sales"], SH[fy][fy], S[fy][fy]["pretax"], S[fy][fy]["tax"]), (q, e, s, sh)
        FULL[fy] = dict(us=pct(us[0], us[1]), intl=pct(tot[0] - us[0], tot[1] - us[1]), source=sid,
                        adj=adjusted(p, q, 0), total=a["eps_total"])
        f2 = f"FY{fy % 100:02d}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} ${e[0]:.2f} from the {q} release (the Group's total ${a['eps_total'][0]:.2f})",
                           "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} income before taxes ${t:,.0f}M / net sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": pct(us[0], us[1]),
                           "intl_pct": pct(tot[0] - us[0], tot[1] - us[1]), "tax_rate": round(x / t, 4),
                           "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${t:,.0f}M"}
        if (e[1], s0) != (S[fy - 1][fy - 1]["eps"], S[fy - 1][fy - 1]["sales"]):   # the year before, restated on the release's own basis
            y0 = str(fy - 1)
            pr["restates"] = {y0: {"eps_normalized": e[1], "revenue_usd_b": round(s0 / 1000, 3)}}
            pr["restates_note"] = (f"FY{y0[2:]} ${e[1]:.2f} and sales ${s0 / 1000:.2f}B restated by the {q} release without the businesses sold in {fy} "
                                   f"(${S[fy - 1][fy - 1]['eps']:.2f} and ${S[fy - 1][fy - 1]['sales'] / 1000:.2f}B before)")
            assert (e[1], s0) == (S[fy - 1][fy]["eps"], S[fy - 1][fy]["sales"])
    PRINTS.append(pr)
assert "restates" in PRINTS[2] and "restates" not in PRINTS[6]

# ═══ 4. History vintages ═════════════════════════════════════════════════════════════════════════════════════════════════════════
DIV = {}
for fy, n in ((2006, "2006(1)(2)"), (2007, "2007(1)"), (2008, "2008(1)")):      # the year's dividend: CHF per share, dollars per ADS
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == n and "March 2007" in l or label(l) == n and "February 200" in l)
    quote(PA[fy], r)
    DIV[fy] = [float(x) for x in re.findall(r"\d\.\d\d", r)][:2]
WHY = {2006: [r"Our Pharmaceuticals Division faces increasing competition from lower-cost generic products\.",
              r"Loss of market exclusivity and the introduction of a generic version of the same or a similar medicine typically results in a significant "
              r"and sharp reduction in net sales for the relevant product"],
       2007: [r"Our Pharmaceuticals Division is confronted by a record level of industry patent expirations and increasingly aggressive generic competition\.",
              r"As a result of generic competition, combined net sales for these products declined 38% to \$1\.6 billion in 2007, and are expected to decline "
              r"significantly further in 2008\."],
       2008: [r"Our Pharmaceuticals Division faces and will continue to face important patent expirations and aggressive generic competition\.",
              r"As a result of generic competition, combined net sales for these products declined from \$2\.6 billion in 2006 to \$1\.6 billion in 2007 and "
              r"\$536 million in 2008\."]}
RETURN = {2006: r"In August 2004, we announced the completion of the third share-repurchase program and the start of a fourth program to repurchase shares via a "
                r"second trading line on the SWX Swiss Exchange",
          2007: r"In July 2007, we announced the completion of the fourth share-repurchase program and the launch of the fifth program to repurchase shares via "
                r"a second trading line on the SWX Swiss Exchange\.",
          2008: r"We suspended this share repurchase program in April 2008 after announcing an agreement providing rights to acquire majority ownership in Alcon"}
for fy in VINTAGE_FYS:
    assert "cyclical" not in text(PA[fy]).lower(), fy       # no 20-F read uses the word
PARTS = ("Pharmaceuticals", "Vaccines and Diagnostics", "Sandoz", "Consumer Health")


def divisions(fy):
    """Net sales by division, continuing operations: [name, $B, growth or None]; the first table whose four rows add to the year's sales."""
    lines = text(PA[fy]).split("\n")
    for j, l in enumerate(lines):
        rs = lines[j:j + 4]
        if [re.sub(r" continuing operations$", "", label(x)) for x in rs] == list(PARTS) and all(cells(x) for x in rs) \
                and abs(sum(cells(x)[0] for x in rs) - S[fy][fy]["sales"]) < 1.5:
            out = []
            for n, x in zip(PARTS, rs):
                c_ = cells(quote(PA[fy], x))
                out.append([n, round(c_[0] / 1000, 3), pct(c_[0], c_[1]) if len(c_) > 1 else None])
            return sorted(out, key=lambda g_: -g_[1])
    sys.exit(f"FY{fy}: no divisions")


def eps_why(fy):
    y0 = "1999 $1.66, 2000 $1.46, 2001 $1.54" + "".join(f", {y} ${S[y][max(f for f in S[y] if f <= fy)]['total']:.2f}" for y in range(2002, fy + 1))
    s_ = ("diluted earnings per share of continuing operations in dollars (one ADS is one share), IFRS as reported, each year from the latest filing "
          "that reports it: 1999 and 2000 without the Agribusiness Division spun off in 2000 (FY2003 and FY2004 20-Fs), 2001 as restated in the FY2005 "
          f"20-F, the later years from the {'FY2006 20-F, without the Medical Nutrition business held for sale' if fy == 2006 else 'FY2006 %s FY%d 20-Fs' % ('and' if fy == 2007 else 'to', fy)}. "
          f"The Group's total diluted EPS: {y0}. The accounts before 1999 are in Swiss francs and no filing read states them in dollars, so the history "
          "starts with 1999")
    if fy >= 2007:
        s_ += (". The total of 2007 holds the gains on the sale of the Medical Nutrition and Gerber businesses. The company's adjusted EPS also removes "
               "recurring amortization of intangible assets, so it is not a figure excluding only one-offs and is shown only")
    return s_


AMORT_Q = quote(PP["Q4 2007"], next(l for l in text(PP["Q4 2007"]).split("\n") if l.startswith("Recurring amortization |")))


def vintage(fy):
    eps, tot, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(max(fy - 9, 1999), fy + 1):
        f = max(k for k in S[y] if k <= fy)
        r = S[y][f]
        eps[str(y)], tot[str(y)], rev[str(y)], src[str(y)] = r["eps"], r["total"], round(r["sales"] / 1000, 3), AID[f]
        g_ = max(k for k in SH[y] if k <= fy)
        sh[str(y)], shsrc[str(y)] = SH[y][g_], AID[g_]
    r, f2 = S[fy][fy], f"FY{fy % 100:02d}"
    cogs = -row(PA[fy], "Cost of [Gg]oods [Ss]old", 3)[0] if fy < 2008 else -row(PA[fy], "Cost of goods sold", 3, 0, 3500)[0]
    ocf = row(PA[fy], "Cash flow from operating activities of continuing operations", 3)[0]
    capex = -row(PA[fy], "Purchase of property, plant & equipment", 3)[0]
    cash = row(PA[fy], "Cash and cash equivalents", 2)[0]
    prev = S[fy - 1][fy]
    if fy == 2006:
        us_g, in_g = pct(US[2006][2006], US[2006][2005]), pct(GT[2006][2006] - US[2006][2006], GT[2006][2005] - US[2006][2005])
        extra = set()
    else:
        us_g, in_g, extra = FULL[fy]["us"], FULL[fy]["intl"], {FULL[fy]["source"]}
    chf, usd = DIV[fy]
    rm = find(PA[fy], RETURN[fy])
    return {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy], *extra}, key=lambda s_: int(s_[2:])),
        "company": "Novartis AG", "exchange": "NYSE", "listed_symbol": "NVS", "fy_label": f2,
        "business_line": "prescription medicines, vaccines and diagnostics, generics and consumer health (American Depositary Shares, each representing one share)",
        "eps_statutory": tot, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev, "revenue_label": "net sales from continuing operations",
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": ("diluted weighted average shares, millions, without the shares of the employee foundation in every year (consolidated from 2005 and "
                        "restated for 2003-2004; for 1999-2002 the same count from the 20-Fs' US GAAP reconciliation)"),
        "pe_window_start": "1999-01-01", "normalization": eps_why(fy),
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(r["pretax"] / r["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} income before taxes ${r['pretax']:,.0f}M / net sales ${r['sales']:,.0f}M, continuing operations (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((r["sales"] - cogs) / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], prev["sales"]),
        "prev_fy_us_pct": us_g, "prev_fy_intl_pct": in_g,
        "tax_rate": round(r["tax"] / r["pretax"], 4), "tax_note": f"{f2} taxes ${r['tax']:,.0f}M / income before taxes ${r['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf - capex) / 1000, 2),
        "fcf_note": f"cash flow from operating activities of continuing operations ${ocf:,.0f}M less purchase of property, plant and equipment ${capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": usd, "dividend_note": f"the dividend for {fy}, CHF {chf:.2f} a share, ${usd:.2f} per ADS as the FY{fy} 20-F translates it",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": divisions(fy), "groups_basis": f"{f2} net sales by division, continuing operations (FY{fy} 20-F)",
        "why": "; ".join(f"'{find(PA[fy], w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
    }


VINTAGES = [vintage(fy) for fy in VINTAGE_FYS]

# ═══ 5. The outlook: words on every date (no EPS figure, no sales growth in numbers), shown only ═════════════════════════════════
WORDS = [("Q2 2007", 2007, r"Novartis has revised its full year outlook to mid-single-digit growth in net sales for Group continuing operations and to "
                           r"low-single-digit growth in the Pharmaceuticals Division, both in local currencies"),
         ("Q3 2007", 2007, r"Novartis expects mid-single-digit growth in 2007 net sales for Group continuing operations and low-single-digit growth in the "
                           r"Pharmaceuticals Division, both in local currencies"),
         ("Q4 2007", 2008, r"Novartis continuing operations expect another year of record net sales and earnings in 2008\. Net sales from continuing operations "
                           r"for the Group are expected to rise at a mid-single-digit rate"),
         ("Q1 2008", 2008, r"Novartis is on track for another year of record net sales and earnings in 2008 from continuing operations now entirely focused on "
                           r"healthcare\. Net sales from continuing operations for the Group are expected to rise at a mid-single-digit rate"),
         ("Q2 2008", 2008, r"Novartis reaffirms expectations for another year of record net sales and earnings in 2008 from continuing operations entirely "
                           r"focused on healthcare\. Net sales from continuing operations for the Group are expected to rise at a mid-single-digit rate"),
         ("Q3 2008", 2008, r"Novartis reaffirms expectations for another year of record net sales and earnings in 2008 from the Group.s continuing operations now "
                           r"focused solely on healthcare\. Net sales from continuing operations for the Group are expected to rise at a mid-single-digit rate"),
         ("Q4 2008", 2009, r"Novartis expects another year of record net sales and earnings in 2009, targeting superior growth in a challenging environment\. The "
                           r"Group.s net sales are expected to grow at a mid-single-digit rate in 2009"),
         ("Q1 2009", 2009, r"Novartis expects continued strong underlying momentum, with Group net sales growing in 2009 at a mid-single-digit rate"),
         ("Q2 2009", 2009, r"Novartis reaffirms expectations for strong underlying momentum in 2009, with Group net sales growing at a mid-single-digit rate in local "
                           r"currencies"),
         ("Q3 2009", 2009, r"Group net sales are now set to grow at a high-single-digit rate in local currencies, even excluding anticipated H1N1 pandemic flu "
                           r"vaccines sales in the fourth quarter of 2009")]
GUIDES = []
for q, fy, pat in WORDS:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    GUIDES.append({"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "words": find(PP[q], pat).group(0)})

# ═══ 6. The dividend proposed with the Q4 2007 release, before the 20-F translates it ════════════════════════════════════════════
m = find(PP["Q4 2007"], r"The Board of Directors has proposed a dividend payment of CHF (1\.60) per share for 2007")
rate = cells(quote(PP["Q4 2007"], next(l for l in text(PP["Q4 2007"]).split("\n") if l.startswith("1 CHF |"))))[2]
usd = round(float(m.group(1)) * rate, 2)
assert usd == DIV[2007][1], (usd, DIV[2007])
pr = PRINTS[2]
DIVIDENDS = [{"published": pr["published"], "source": pr["source"], "annual": usd,
              "note": f"the dividend for 2007: '{m.group(0)}', in dollars at the release's year-end rate of ${rate:.3f} to the franc"}]
SPLITS = [{"effective": "2000-05-11", "published": SOURCES["NT1"]["published"], "ratio": 2.0, "source": "NT1",
           "note": f"'{SPLIT_Q}' (FY2001 20-F). Every per-share fact here was published after it, so nothing is restated"}]

# ═══ 7. The closes against the 20-Fs' own tables of ADS prices ═══════════════════════════════════════════════════════════════════
fx = retro_tool.split_factor(_c, "2009-12-31")
ADS = {}
for fy in (2006, 2008):
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("High | Low | High | Low"))
    for l in lines[i:i + 10]:
        if re.fullmatch(r"20\d\d", label(l)) and len(cells(l)) == 4:
            quote(PA[fy], l)
            assert ADS.setdefault(int(label(l)), cells(l)[2:]) == cells(l)[2:], l
assert sorted(ADS) == list(range(2002, 2009))
for y, (hi, lo) in ADS.items():
    v = [CLOSE[d] * fx for d in DAYS if d.startswith(str(y))]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011, (y, max(v), min(v), hi, lo)

FACTS = {
    "_doc": ("Dated facts for the NOT retrospectives (Novartis AG; NOT is its Xetra symbol and the series key, the priced line is the New York ADS, "
             "NVS), generated by retro/generators/not/gen_not.py from Novartis's 20-Fs and 6-Ks; do not edit by hand. Every value carries a source "
             "with its published date. Method: retro/README.md, 'NOT'."),
    "ticker": "NOT", "listed_symbol": "NVS", "company": "Novartis AG", "cik": CIK, "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS,
    "guides": GUIDES, "dividends": DIVIDENDS, "events": [], "company_names": [], "distributions": [],
    "sensitivity": {"_doc": "read by the sensitivity script only, never by the builder",
                    "diluted_shares_ifrs_as_first_published_m": {str(y): next(iter(v.values())) for y, v in SH_IFRS_OLD.items()},
                    "eps_2004_pro_forma": PF04["eps"], "adjusted_basic_eps": {str(y): FULL[y]["adj"][0] for y in FULL},
                    "adjusted_basic_eps_2006": FULL[2007]["adj"][1]},
    "release_carriers": {"_doc": "audit only, never read by the builder: the Form 6-K whose text of each release was read, filed after the "
                                 "release itself; its date can be later than an as-of date, so no model prints it", **CARRIERS},
    "splits": SPLITS, "rule_t": RULE_T,
    "price_basis": ("Yahoo's NVS series is the New York ADS in dollars. It books a 2:1 factor on 2000-05-11 (the ADS split, encoded in 'splits') and one factor "
                    "after this sheet's dates, which the builder undoes, so every price is the ADS as traded on the AS_OF basis. The closes give the yearly "
                    "highs and lows of the FY2006 and FY2008 20-Fs' ADS tables to the cent for each of 2002-2008. One ADS represents one share ('" + COVER_Q +
                    "', each 20-F's cover), so per-share facts need no conversion."),
}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("NOT.json reproduced byte for byte" if same else "NOT.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings")
