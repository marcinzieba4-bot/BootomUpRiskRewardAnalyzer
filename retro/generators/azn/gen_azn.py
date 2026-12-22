#!/usr/bin/env python3
"""
Generate retro/facts/AZN.json (AstraZeneca PLC, NYSE: AZN, CIK 901832) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/azn/gen_azn.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 901832 DIR
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2007-01-01 --to 2010-03-31 --forms 20-F 20-F/A 6-K 6-K/A
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2003-01-01 --to 2006-12-31 --forms 20-F 20-F/A

Every figure is read from its own row by label, every rate is computed here, every quotation is asserted in its own filing and written
to FILINGS_DIR/checklist.json for retro/tools/verbatim.py. --check regenerates the sheet and compares it with the committed one.
A results release is dated by its own release day (07:00 New York time, the evening-before notice in the same 6-K), as the monthly 6-K
that carries it was filed up to two weeks later. Method notes: retro/README.md, "AZN". To extend: add rows to ANNUAL, VINTAGE_FYS, REL
and GUIDE (or a sibling generator that appends, the JNJ gen_jnj_1013.py form).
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
OUT = os.path.join(ROOT, "retro", "facts", "AZN.json")
ET = ZoneInfo("America/New_York")
CIK = "901832"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AZN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    t = dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day, stamp = t.date().isoformat(), t.strftime("%Y-%m-%d %H:%M")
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
    """One cell as a number (None for a dash); '$', '%', '+' and thousands commas dropped, parentheses negative."""
    c = re.sub(r"[$%,+\s*]", "", c)
    if c in ("-", "—", "–", ""):
        return None
    return -float(c.strip("()")) if c.startswith("(") else float(c)


def cells(line):
    return [tok(c) for c in line.split("|")[1:]
            if re.fullmatch(r"\$?\s*[(+-]?\s*\$?[\d,]+(\.\d+)?\s*\)?\s*%?\**", c.strip()) or c.strip() in ("-", "—", "–")]


def label(line):
    return line.split("|")[0].strip()


def url_for(acc, doc):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


SOURCES = {}
pct = lambda a, b: round((a / b - 1) * 100, 1)

# ═══ 1. The annual reports (20-F, the annual report as Exhibit 10.1, 14.1 or 15.1) ═══════════════════════════════════════════════
ANNUAL = {2002: ("AZ1", "0000950103-03-000761", "EX-10.1__*.rows.txt"), 2003: ("AZ2", "0000950103-04-000383", "EX-14.1__*.rows.txt"),
          2004: ("AZ3", "0000950103-05-000478", "EX-14.1__*.rows.txt"), 2005: ("AZ4", "0000950103-06-000565", "EX-15.1__*.rows.txt"),
          2006: ("AZ5", "0000950103-07-000768", "EX-15.1__*.rows.txt"), 2007: ("AZ9", "0000950103-08-000636", "EX-15.1__*.rows.txt"),
          2008: ("AZ14", "0000950103-09-000555", "EX-15.1__*.rows.txt")}
VINTAGE_FYS = (2006, 2007, 2008)
SUPPORTS = {2002: "diluted average shares 2000", 2003: "Group Financial Record 1999-2003 (UK GAAP): 1999; geographic sales 2001-2002",
            2004: "Group Financial Record 2000-2004 (UK GAAP): 2000-2002; geographic sales 2002-2004",
            2005: "diluted average shares 2003"}
PA, AID = {}, {}
for fy, (sid, acc, pat) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, pat), sid
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"AstraZeneca FY{fy} 20-F (annual report as an exhibit)",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": SUPPORTS.get(fy, "Group Financial Record, income and cash flow statements, balance sheet, sales by "
                                                 "therapy area and by geography, earnings per share note, risk factors, dividends")}
COVER_Q = "American Depositary Shares, each representing one Ordinary Share of 25¢ each"
for fy in VINTAGE_FYS:                      # the ratio of ADSs to ordinary shares: one to one on each cover
    quote(path(ANNUAL[fy][1], "20-F__*.rows.txt"), COVER_Q)


def record(fy, first, last, need):
    """The Group Financial Record of an annual report: {label: {year: value}} of the block headed by the years first..last."""
    lines, want = text(PA[fy]).split("\n"), [str(y) for y in range(first, last + 1)]
    years = lambda l: re.findall(r"\b(\d{4})\b", l)
    out = {}
    starts = [j for j, l in enumerate(lines) if years(l) == want and re.search(r"(?i)group financial record", "\n".join(lines[j - 45:j + 1]))]
    for lab in need:
        for j in starts:
            r = next((l for l in lines[j:j + 45] if label(l) == lab and len(cells(l)) == len(want)), None)
            if r:
                quote(PA[fy], r)
                out[lab] = dict(zip(range(first, last + 1), cells(r)))
                break
        else:
            sys.exit(f"FY{fy}: no row {lab!r}")
    return out


def per_share(fy, lab, first, last):
    """An earnings-per-share row of the shareholder information or financial record (UK GAAP reports)."""
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == lab and len(cells(l)) == last - first + 1)
    quote(PA[fy], r)
    return dict(zip(range(first, last + 1), cells(r)))


UK = ("Group turnover", "Cost of sales", "Profit on ordinary activities before taxation", "Taxation", "Profit on ordinary activities after taxation",
      "Net profit for the financial year")
IFRS = lambda fy: (("Revenue" if fy >= 2008 else "Sales"), "Cost of sales", "Profit before tax", "Taxation", "Profit for the period",
                   "Earnings per $0.25 Ordinary Share (basic)", "Earnings per $0.25 Ordinary Share (diluted)")
R03, R04 = record(2003, 1999, 2003, UK), record(2004, 2000, 2004, UK)
RI = {2006: record(2006, 2003, 2006, IFRS(2006)), 2007: record(2007, 2003, 2007, IFRS(2007)), 2008: record(2008, 2004, 2008, IFRS(2008))}
for fy in RI:
    RI[fy]["Sales"] = RI[fy].get("Sales") or RI[fy]["Revenue"]
for rec, a, b, c in ((R03, *UK[2:5]), (R04, *UK[2:5]), *((RI[f], "Profit before tax", "Taxation", "Profit for the period") for f in RI)):
    for y in rec[a]:
        assert abs(rec[a][y] + rec[b][y] - rec[c][y]) < 1.5, (y, "profit before tax less tax")
for a, b in ((R03, R04), (RI[2006], RI[2007]), (RI[2007], RI[2008])):      # a year two reports print on one basis agrees
    for lab in set(a) & set(b):
        for y in set(a[lab]) & set(b[lab]):
            assert a[lab][y] == b[lab][y], (lab, y, a[lab][y], b[lab][y])
PRE = "Earnings per $0.25 Ordinary Share before exceptional items"
E03, E04, E06 = per_share(2003, PRE, 1999, 2003), per_share(2004, PRE, 2000, 2004), per_share(2006, PRE, 2003, 2006)
DIL = "Earnings per $0.25 Ordinary Share (diluted)"
S03, S04 = per_share(2003, DIL, 1999, 2003), per_share(2004, DIL, 2000, 2004)
EXC_Q = quote(path(ANNUAL[2006][1], "20-F__*.rows.txt"), "Items are regarded as exceptional when they are unusual and/or of a non-recurring nature.")


def diluted(fy):
    """The earnings per share note's diluted average shares: three years, newest first."""
    r = next(l for l in text(PA[fy]).split("\n") if re.match(r"Diluted (weighted )?average number of Ordinary Shares in issue \(millions\) \|", l)
             and len(cells(l)) == 3)
    quote(PA[fy], r)
    return {fy - j: v for j, v in enumerate(cells(r))}


SH = {fy: diluted(fy) for fy in ANNUAL}

# ═══ 2. Geography and rule T: fiscal 2002-2006, each change from the latest 20-F public on 2008-01-04 that reports both years ════════


def us_market(fy):
    """US sales by market: {fy, fy-1, fy-2} from the geographic review's row (sales, growth, exchange, sales, growth, exchange, sales)."""
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "US" and len(cells(l)) == 11)
    quote(PA[fy], r)
    c = cells(r)
    assert abs(c[3] + c[1] + (c[2] or 0) - c[0]) < 2.5 and abs(c[6] + c[4] + (c[5] or 0) - c[3]) < 2.5, (fy, c)
    return {fy: c[0], fy - 1: c[3], fy - 2: c[6]}


US = {fy: us_market(fy) for fy in (2003, 2004, 2006, 2007, 2008)}
RT = {}
for y in range(2002, 2007):
    rec, rid, s, p = (R04, "AZ3", UK[0], UK[2]) if y < 2004 else (RI[2006], "AZ5", "Sales", "Profit before tax")
    ufy = {2002: 2004, 2003: 2004, 2004: 2006, 2005: 2006, 2006: 2006}[y]
    ufy = ufy if y - 1 in US[ufy] else ufy - 1 if ufy - 1 in US else 2004      # 2002: the FY2003 row; 2004: the FY2004 row
    assert y in US[ufy] and y - 1 in US[ufy], (y, ufy)
    RT[str(y)] = {"source": rid, "us_source": AID[ufy], "us_m": [US[ufy][y - 1], US[ufy][y]], "total_m": [rec[s][y - 1], rec[s][y]],
                  "revenues_m": [rec[s][y - 1], rec[s][y]], "product_sales_m": [rec[s][y - 1], rec[s][y]],
                  "cost_of_sales_m": [-rec["Cost of sales"][y - 1], -rec["Cost of sales"][y]], "pretax_m": [rec[p][y - 1], rec[p][y]]}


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


RULE_T = {"_doc": ("Rule T thresholds over fiscal 2002-2006, five annual changes, each from the latest 20-F public on 2008-01-04 that "
                   "reports both years on one basis: 2002 and 2003 from the FY2004 20-F's Group Financial Record (UK GAAP), 2004-2006 from the "
                   "FY2006 20-F's (IFRS); US sales by market from the geographic reviews of the FY2003, FY2004 and FY2006 20-Fs, the rest of "
                   "the world as the difference. Fiscal 2001 is left out: its base year 2000 holds the agrochemicals business demerged "
                   "on 2000-11-13, so its total and margin changes measure the demerger. As published, charges included. The gross margin is "
                   "sales less cost of sales over sales; the pre-tax margin profit before tax over sales. Thresholds: XBULL the best value, "
                   "BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; rounded half up to whole percent and to "
                   "10 bp.")}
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

# ═══ 3. History vintages ═════════════════════════════════════════════════════════════════════════════════════════════════════════
EPS_WHY = ("earnings per $0.25 ordinary share (one ADS is one ordinary share), each year from the latest filing that reports it: diluted, "
           "IFRS from 2003 and UK GAAP before; before exceptional items in 1999-2002 and 2004, the company's published figure without items it "
           "calls 'unusual and/or of a non-recurring nature' (the ACN rule; as reported, diluted, 1999 $0.73, 2000 $1.30, 2001 $1.65, 2002 "
           "$1.64, 2004 $2.18)")
CORE_WHY = (". From 2007 the company's Core EPS also removes the amortization of acquired intangibles, which recurs, and the "
           "costs of a restructuring programme it calls 'ongoing restructuring costs', so it is not a figure excluding only one-offs and is "
           "shown only (the NKE FY2007, PFE, BMY, LLY and AMGN rule)")
SEG = ("Cardiovascular", "Gastrointestinal", "Infection", "Infection and other", "Infection and other1", "Neuroscience", "Oncology",
       "Respiratory and Inflammation", "Other pharma", "Others", "Other businesses")
WHY = {2006: [r"following patent expiry, our products also compete with generic pharmaceuticals – mainly on price",
              r"The risk of generic competition following loss of patent exclusivity or patent expiry, with the potential adverse effects on "
              r"sales volumes and prices, for example, the launch of generic competition to Toprol-XL 25mg in November 2006\."],
       2007: [r"following patent expiry, our products also compete with generic pharmaceuticals – principally on price",
              r"The risk of generic competition following loss of patent exclusivity or patent expiry, with the potential adverse effects on "
              r"sales volumes and prices, for example, the launch of generic competition to Toprol-XL 25mg in November 2006 and other "
              r"strengths in 2007\."],
       2008: [r"Following patent expiry, our products also compete with generic pharmaceuticals\.",
              r"The risk of generic competition following loss of patent exclusivity or patent expiry or an ‘at risk’ launch by a competitor, "
              r"with the potential adverse effects on sales volumes and prices, for example, the launch of generic competition to both Ethyol "
              r"and Pulmicort Respules in 2008 and Toprol-XL in 2006\."]}
RETURN = {2006: r"SHAREHOLDER RETURNS TOTALLED \$5,382 MILLION \(DIVIDENDS \$2,220 MILLION; NET SHARE RE-PURCHASES \$3,162 MILLION\)",
          2007: r"Cash distributions to shareholders totalled \$6,811 million \(dividends \$2,641 million; share re-purchases \$4,170 million\)",
          2008: r"Cash distributions to shareholders totalled \$3,349 million \(dividends \$2,739 million; share re-purchases \$610 million\)"}
DIV_YEAR = {2006: r"The Company.s dividends for 2006 of \$(1\.72)", 2007: r"Total \| (1\.87) \|", 2008: r"Total \| (2\.05) \|"}


def first_row(fy, pat, n=3):
    r = next(l for l in text(PA[fy]).split("\n") if re.match(pat, l) and len(cells(l)) >= n)
    quote(PA[fy], r)
    return cells(r)


def therapy(fy):
    lines = text(PA[fy]).split("\n")
    i = next(j for j, l in enumerate(lines) if l.startswith(f"SALES BY THERAPY AREA ({fy} AND {fy - 1})"))
    out = []
    for l in lines[i:i + 18]:
        if label(l) in SEG:
            c = cells(quote(PA[fy], l))
            out.append((re.sub(r"\d$", "", label(l)), c[0], c[3]))
        if label(l) == "Total":
            tot = cells(quote(PA[fy], l))
            break
    assert abs(sum(v for _, v, _ in out) - tot[0]) < 1.5 and abs(sum(v for _, _, v in out) - tot[3]) < 1.5, (fy, out, tot)
    assert tot[0] == RI[fy]["Sales"][fy]
    return out


def vintage(fy):
    eps, stat, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9 if fy - 9 >= 1999 else 1999, fy + 1):
        if y == 1999:
            e, s, r, f = E03[y], S03[y], R03[UK[0]][y], 2003
        elif y < 2003:
            e, s, r, f = E04[y], S04[y], R04[UK[0]][y], 2004
        else:
            f = fy if y in RI[fy]["Sales"] else 2007
            s, r = RI[f][DIL][y], RI[f]["Sales"][y]
            e = s
            if y == 2004:
                e, f = E06[y], 2006                      # the last filing that prints 2004 before exceptional items
            elif y in E06:
                assert abs(E06[y] - RI[2006]["Earnings per $0.25 Ordinary Share (basic)"][y]) < 1e-9, (y, "no exceptional item")
        eps[str(y)], stat[str(y)], rev[str(y)], src[str(y)] = e, s, round(r / 1000, 3), AID[f]
        g = max((g for g in SH if g <= fy and y in SH[g]), default=None)
        if g:
            sh[str(y)], shsrc[str(y)] = SH[g][y], AID[g]
    rec = RI[fy]
    sales, cos, pre, tax = rec["Sales"][fy], -rec["Cost of sales"][fy], rec["Profit before tax"][fy], -rec["Taxation"][fy]
    us, us0 = US[fy][fy], US[fy][fy - 1]
    row_ = first_row(fy, r"Net cash inflow from operating activities \|")
    ocf, capex = row_[0], first_row(fy, r"Purchase of property, plant and equipment \|")[0]
    cash = first_row(fy, r"Cash and cash equivalents \|")[-3]
    dm, rm = find(PA[fy], DIV_YEAR[fy]), find(PA[fy], RETURN[fy])
    f2 = f"FY{fy % 100:02d}"
    return {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s: int(s[2:])),
        "company": "AstraZeneca PLC", "exchange": "NYSE", "fy_label": f2,
        "business_line": "prescription medicines (American Depositary Shares, each representing one ordinary share)",
        "eps_statutory": stat, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev, "revenue_label": "sales",
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted average number of ordinary shares, millions (the earnings per share notes; 1999's is in no filing read)",
        "pe_window_start": "1999-04-06", "normalization": EPS_WHY + (CORE_WHY if fy >= 2007 else ""),    # Core EPS is a term of the Q2 2007 release
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} profit before tax ${pre:,.0f}M / sales ${sales:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2), "prev_fy_sales_growth": pct(sales, rec["Sales"][fy - 1]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(sales - us, rec["Sales"][fy - 1] - us0),
        "tax_rate": round(tax / pre, 4), "tax_note": f"{f2} taxation ${tax:,.0f}M / profit before tax ${pre:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash inflow from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": float(dm.group(1)), "dividend_note": f"the two dividends for {fy}, ${dm.group(1)} in all (FY{fy} 20-F)",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": sorted(([n, round(a / 1000, 3), pct(a, b)] for n, a, b in therapy(fy)), key=lambda g: -g[1]),
        "groups_basis": f"{f2} sales by therapy area (FY{fy} 20-F, financial review)",
        "why": "; ".join(f"'{find(PA[fy], w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
    }


VINTAGES = [vintage(fy) for fy in VINTAGE_FYS]

# ═══ 4. The results releases (each in the monthly 6-K that carries it) ═══════════════════════════════════════════════════════════
REL = [("Q2 2007", "AZ6", "0000950103-07-001945", "2007-07-26", "Q3 2007 print (early November)"),
       ("Q3 2007", "AZ7", "0000950103-07-002669", "2007-11-01", "Q4 2007 print (late January)"),
       ("Q4 2007", "AZ8", "0000950103-08-000317", "2008-01-31", "Q1 2008 print (late April)"),
       ("Q1 2008", "AZ10", "0000950103-08-001248", "2008-04-24", "Q2 2008 print (late July)"),
       ("Q2 2008", "AZ11", "0000950103-08-002035", "2008-07-31", "Q3 2008 print (late October)"),
       ("Q3 2008", "AZ12", "0000950103-08-002731", "2008-10-30", "Q4 2008 print (late January)"),
       ("Q4 2008", "AZ13", "0000950103-09-000234", "2009-01-29", "Q1 2009 print (late April)"),
       ("Q1 2009", "AZ15", "0000950103-09-001036", "2009-04-30", "Q2 2009 print (late July)"),
       ("Q2 2009", "AZ16", "0000950103-09-001974", "2009-07-30", "Q3 2009 print (late October)"),
       ("Q3 2009", "AZ17", "0000950103-09-002925", "2009-10-29", "Q4 2009 print (late January)")]
QEND = {"1": "31 March", "2": "30 June", "3": "30 September", "4": "31 December"}
RETQ = {"Q2 2007": r"Cash distributions to shareholders were \$3,910 million, including net share repurchases of \$2,032 million",
        "Q3 2007": r"Cash distributions to shareholders were \$5,773 million, including net share repurchases of \$3,132 million",
        "Q4 2007": r"Cash distributions to shareholders were \$6,811 million \(through share repurchases of \$4,170 million",
        "Q1 2008": r"Cash distributions to shareholders were \$2,007 million, through the payment of the second interim dividend from 2007",
        "Q2 2008": r"During the second quarter, 5\.0 million shares were repurchased for cancellation at a total cost of \$208 million",
        "Q3 2008": r"dividend payments of \$2,739 million and net share repurchases of \$485 million",
        "Q4 2008": r"the Group.s share repurchase programme has been suspended", "Q1 2009": r"during the first quarter, no shares were re-purchased",
        "Q2 2009": r"during the first six months, no shares were re-purchased",
        "Q3 2009": r"during the first nine months, no shares were re-purchased"}


def block(p, head):
    """The first statement headed head whose first figures row is sales or revenue in two columns: {label: [this year, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if l.startswith(head) and label(lines[j + 1]) in ("Sales", "Revenue") and len(cells(lines[j + 1])) == 2:
            out = {}
            for x in lines[j + 1:j + 36]:
                if x.startswith("For the "):
                    break
                if "|" in x and len(cells(x)) == 2:
                    out.setdefault(label(x), (cells(x), x))
            return {("Sales" if k == "Revenue" else k): v for k, (v, x) in out.items() if quote(p, x)}
    sys.exit(f"{p}: no block {head}")


def geo(p, sales):
    """The regional table whose total is the period's sales: (US row, total row), each [this year, year ago, actual %, CER %]."""
    lines = text(p).split("\n")
    j = next(j for j, l in enumerate(lines) if label(l) in ("Total Sales", "Total Revenue") and len(cells(l)) == 4 and cells(l)[0] == sales)
    i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == 4)
    return [[v or 0.0 for v in cells(quote(p, lines[k]))] for k in (i, j)]


PRINTS, PREV, CARRIERS = [], {}, {}
PP = {}
for q, sid, acc, day, nxt in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    long = f"{d.day} {d.strftime('%B %Y')}"
    assert d.strftime("%A") == "Thursday" and day in DAYS
    find(p, rf"dated 0?{long}\.")                     # the 6-K's own list of its press releases dates this one
    tm = find(p, rf"(?:Tomorrow, |On )Thursday, {d.day} {d.strftime('%B')},?(?: {fy + (qn == '4')},?)? ?AstraZeneca will .{{0,140}}?at 11:00 ?\(?(?:GMT|BST|bst)\)?")
    furnished, filed = dated(acc)
    assert day <= furnished
    SOURCES[sid] = {"published": day, "filed": (f"released {day} at 11:00 London time, before the New York open ('{tm.group(0)}'); the text is read "
                                                "in the company's monthly 6-K"),
                    "title": f"AstraZeneca {q} results release ({long})",
                    "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": f"{q} sales, US sales, cost of sales, profit before tax, earnings per share, growth at constant exchange rates, prospects"}
    CARRIERS[q] = {"release": sid, "released": day, "accession": acc, "accepted": filed}
    b = block(p, f"For the quarter ended {QEND[qn]}")
    g = lambda pat, b=b: next(v for k, v in b.items() if re.match(pat, k))
    (s, s0), (c, c0), (t, t0) = g("Sales"), [-x for x in g("Cost of sales")], g("Profit before tax")
    e, sh = g("Diluted earnings per"), g("Diluted average number")
    us, tot = geo(p, s)
    assert tot[1] == s0 and round((s / s0 - 1) * 100) == tot[2], (q, tot, s, s0)
    if f"{q[:2]} {fy - 1}" in PREV:                         # the year-ago column equals the year-ago release's own
        assert PREV[f"{q[:2]} {fy - 1}"] == (s0, c0, t0, us[1], e[1]), (q, PREV[f"{q[:2]} {fy - 1}"], (s0, c0, t0, us[1], e[1]))
    PREV[q] = (s, c, t, us[0], e[0])
    core = next(l for l in text(p).split("\n") if label(l).startswith("Core EPS" if fy == 2007 else "Earnings per Share")
                and len(cells(l)) >= (4 if fy == 2007 else 8) and (fy == 2007 or "$" not in l)) if q != "Q2 2007" else None
    cv = None
    if core:
        quote(p, core)
        cc = cells(core)
        cv = (cc[0], cc[1]) if fy == 2007 else (cc[-4], cc[-3])
    word = {"1": "first", "2": "second", "3": "third", "4": "fourth"}[qn]
    cer = tot[3]
    cm = re.search(rf"(?:[Ss]ales|[Rr]evenue) (?:in|for) the {word} quarter (?:increased|were)[^.]{{0,40}}? (?:by )?{int(cer)} percent at CER", norm(text(p)))
    if cm:
        quote(p, cm.group(0))
    gm, gm0, pm, pm0 = (s - c) / s * 100, (s0 - c0) / s0 * 100, t / s * 100, t0 / s0 * 100
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"released before the open: 11:00 London time on {day} ({sid})",
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], "us_m": us[0], "us_prior_m": us[1], "intl_m": s - us[0], "intl_prior_m": s0 - us[1]},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": pct(us[0], us[1]), "intl_pct": pct(s - us[0], s0 - us[1]),
          "geo_note": (f"US sales ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${s - us[0]:,.0f}M against ${s0 - us[1]:,.0f}M (as "
                       "reported in dollars; the release's sales by region)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": cer,
          "lc_note": (f"'{cm.group(0)}'; " if cm else "") + f"the regional table's total: {cer:+.0f}% at constant exchange rates, {tot[2]:+.0f}% actual",
          "cash_return_text": f"'{find(p, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": f"diluted EPS ${e[0]:.2f} against ${e[1]:.2f}" + (f"; the company's Core EPS ${cv[0]:.2f} against ${cv[1]:.2f} (shown only)" if cv else "")}
    if qn == "4":
        a = block(p, "For the year ended 31 December")
        ga = lambda pat: g(pat, a)
        (s, s0), (c, c0), (t, t0), (x, x0) = ga("Sales"), [-v for v in ga("Cost of sales")], ga("Profit before tax"), [-v for v in ga("Taxation")]
        e, sh = ga("Diluted earnings per"), ga("Diluted average number")
        us, tot = geo(p, s)
        v = VINTAGES[VINTAGE_FYS.index(fy)]
        assert (e[0], round(s / 1000, 3), sh[0]) == (v["eps_normalized"][str(fy)], v["revenue_usd_b"][str(fy)], v["diluted_shares_m"][str(fy)]), (q, e, s, sh)
        f2 = f"FY{fy % 100:02d}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} diluted ${e[0]:.2f} from the {q} release", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} profit before tax ${t:,.0f}M / sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": pct(us[0], us[1]),
                           "intl_pct": pct(s - us[0], s0 - us[1]), "tax_rate": round(x / t, 4),
                           "tax_note": f"{f2} taxation ${x:,.0f}M / profit before tax ${t:,.0f}M"}
    PRINTS.append(pr)

# ═══ 5. Guides: every EPS target excludes restructuring (2007) or is Core EPS (2008-2009), shown only; sales in numbers twice ════════
R_ = r"\$(\d\.\d\d) (?:to|and) \$(\d\.\d\d)"
ONGOING_Q = quote(PP["Q2 2007"], "Together with ongoing restructuring costs, this has led the Company to conclude that an alternative measure of "
                                 "performance is required")
SCALE_Q = quote(PP["Q2 2007"], "Restructuring initiatives have been significantly scaled up to deliver annual benefits in excess of $900 million by "
                               "2010, at an estimated cost of $1.6 billion.")
GUIDE = [  # quarter, fiscal year, EPS sentence, extra fields {name: (pattern, value)}
    ("Q2 2007", 2007, rf"revised guidance for 2007 earnings per share, including MedImmune related financing costs, is now in the range of {R_} "
                      r"per share \(excluding Toprol-XL™ in the US and restructuring costs\)", {}),
    ("Q3 2007", 2007, rf"Inclusion of this estimate results in target earnings per share in the range of {R_}, excluding restructuring costs\.",
     {"rev": (r"Sales growth for the full year is now anticipated to be around 7 to 8 percent at CER", [7.0, 8.0])}),
    ("Q4 2007", 2008, rf"The Company anticipates Core earnings per share for 2008 in the range of {R_}",
     {"words": r"the Company aims to achieve constant currency sales growth in the low to mid-single digits"}),
    ("Q1 2008", 2008, rf"The target range for Core earnings per share has been increased to {R_}", {}),
    ("Q2 2008", 2008, rf"Revised target range for Core EPS is {R_}", {}),
    ("Q3 2008", 2008, rf"increased its target range for Core earnings per share for the full year to between {R_}", {}),
    ("Q4 2008", 2009, rf"The target for Core EPS is in the range of {R_}",
     {"rev": (r"For 2009 the Company expects revenues to be in line with 2008 levels in constant currency terms", [0.0, 0.0])}),
    ("Q2 2009", 2009, rf"Core EPS is now anticipated to be in the range of {R_}",
     {"gone": r"the Company now estimates sales growth will be around mid-single digits at CER, with roughly half the benefit from one-off items"}),
    ("Q3 2009", 2009, rf"Core EPS is now anticipated in the range of {R_}",
     {"gone": r"The Company now anticipates sales growth in the range of mid to high single-digits at CER for the full year"})]
GUIDES = []
for q, fy, pat, extra in GUIDE:
    m = find(PP[q], pat)
    pr = next(p for p in PRINTS if p["quarter"] == q)
    g = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "eps_adj": [float(m.group(1)), float(m.group(2))],
         "adj_quote": m.group(0), "adj_measure": "excluding restructuring costs" if fy == 2007 else "Core EPS"}
    if "rev" in extra:
        g["rev_lc_pct"], g["rev_quote"], g["rev_label"] = extra["rev"][1], find(PP[q], extra["rev"][0]).group(0), "sales growth at constant exchange rates"
    if "gone" in extra:
        g["rev_withdrawn"] = find(PP[q], extra["gone"]).group(0)
    if "words" in extra:
        g["note"] = f"sales in words: '{find(PP[q], extra['words']).group(0)}'"
    GUIDES.append(g)
find(PP["Q1 2009"], r"the Company confirms that its guidance for Core EPS remains in the range of \$5\.15 to \$5\.45")    # adds nothing
DIVIDENDS = []
for q, pat, y in (("Q4 2007", r"This brings the full year dividend to \$(1\.87)", 2007), ("Q4 2008", r"This brings the full year dividend to \$(2\.05)", 2008)):
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], pat)
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "annual": float(m.group(1)),
                      "note": f"the two dividends for {y}: '{m.group(0)}' ({q} release)"})
INTERIM = [{"published": next(p for p in PRINTS if p["quarter"] == q)["published"], "first_interim": float(find(PP[q], pat).group(1))}
           for q, pat in (("Q2 2008", r"a first interim dividend of \$(0\.55)"), ("Q2 2009", r"a first interim dividend of \$(0\.59)"))]

FACTS = {
    "_doc": ("Dated facts for the AZN retrospectives, generated by retro/generators/azn/gen_azn.py from AstraZeneca's 20-Fs and 6-Ks; do not edit "
             "by hand. Every value carries a source with its published date. Method: retro/README.md, 'AZN'."),
    "ticker": "AZN", "company": "AstraZeneca PLC", "cik": CIK, "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES,
    "dividends": DIVIDENDS, "first_interim_dividends": INTERIM, "events": [], "company_names": [], "distributions": [],
    "restructuring": {"published": "2007-07-26", "source": "AZ6", "ongoing": ONGOING_Q, "scale": SCALE_Q},
    "release_carriers": {"_doc": "audit only, never read by the builder: the monthly 6-K whose text of each release was read, filed after the "
                                 "release itself; its date is later than some as-of dates, so no model prints it", **CARRIERS},
    "splits": [], "rule_t": RULE_T,
    "price_basis": ("Yahoo's AZN series is the New York line in dollars. It books factors on 1998-04-08 (3:1), 2015-07-27 (2:1) and 2026-02-02 (1:2). "
                    "The first precedes the P/E window (from 1999-04-06) and every per-share fact here; the other two follow every date of this "
                    "sheet and multiply to one, so the close is the price as traded throughout 1999-2009. One American Depositary Share "
                    "represents one ordinary share ('" + COVER_Q + "', each 20-F's cover), so per-share facts need no conversion."),
}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AZN.json reproduced byte for byte" if same else "AZN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings")
