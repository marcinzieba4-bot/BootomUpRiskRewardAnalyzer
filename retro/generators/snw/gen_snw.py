#!/usr/bin/env python3
"""
Generate retro/facts/SNW.json (sanofi-aventis, Euronext Paris: SAN; SEC CIK 1121404) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/snw/gen_snw.py DIR [--check]

DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1121404 DIR
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2006-02-20 --to 2010-01-15 --forms 6-K 6-K/A 20-F 20-F/A
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2003-01-01 --to 2006-12-31 --forms 20-F 20-F/A
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own
filing, and DIR/checklist_snw.json is written for retro/tools/verbatim.py. A 6-K can carry a release several days after it was
made, so a print's date is the release's own dateline (never the later 6-K), with the evidence that it was public by that day's
Paris close; a 20-F counts from EDGAR's acceptance time converted to Paris time (after the 17:30 close, the next trading day).
--check compares the output with the committed fact sheet. Later ranges append to this sheet, so keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "SNW.json")
PARIS = ZoneInfo("Europe/Paris")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAN.PA")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def accepted(acc):
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(PARIS)


def dated(acc):
    """(published, filed text) by the acceptance time in Paris."""
    t = accepted(acc)
    day, hm, txt = t.date().isoformat(), t.strftime("%H:%M"), t.strftime("%Y-%m-%d %H:%M")
    if hm >= "17:30":
        return next(d for d in DAYS if d > day), f"accepted {txt} Paris time, after the close"
    return day, f"accepted {txt} Paris time, {'before the open' if hm < '09:00' else 'during the session'}"


norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:140])
    if s not in CHECKLIST.setdefault(p, []):
        CHECKLIST[p].append(s)
    return s


def num(tok):
    t = tok.strip().replace("€", "").replace(",", "").replace(" ", "").rstrip("%")
    if t in ("—", "-", "–"):
        return 0.0
    neg = t.startswith(("(", "-"))
    v = float(t.strip("()-+"))
    return -v if neg else v


def cells(r):
    """The numeric cells of a converted row after its label ('(3.4 | %)' and '(27.0 | )%' rejoined; note references dropped)."""
    r = re.sub(r"\(([\d.,]+) \| (%\)|\)%)", r"(\1%)", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip().rstrip("*")
        if re.fullmatch(r"€?\s*[(+\-]?\s*[\d,]+(\.\d+)?\s*%?\)?%?|—|-", c):
            out.append(num(c.replace("%", "")))
    return out


def row(p, regex, nth=0, lo=0, hi=None):
    """(cells, line index) of the nth row whose label matches regex (fullmatch) between lines lo and hi"""
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (p, regex, nth, len(hits))
    i, l = hits[nth]
    quote(p, l)
    return cells(l), i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    quote(p, m.group(0))
    return m


def path(acc, pat):
    ps = sorted(glob.glob(os.path.join(D, "other", acc, pat + "__*.rows.txt")))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


def source(sid, acc, pat, title, supports, published=None, filed=None):
    p = path(acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, fl = dated(acc)
    SOURCES[sid] = {"published": published or pub, "filed": filed or fl, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1121404/{acc.replace('-', '')}/{doc}", "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs: FY2003-FY2004 (French GAAP) for rule T, FY2005-FY2008 (IFRS); FY2006-FY2008 are the history vintages
# ══════════════════════════════════════════════════════════════════
F20 = {2003: "0001193125-04-056369", 2004: "0001193125-05-073750", 2005: "0001193125-06-069546", 2006: "0001193125-07-072848",
       2007: "0001193125-08-049502", 2008: "0001193125-09-044756"}
F_ID = {fy: f"SW{i + 1}" for i, fy in enumerate(sorted(F20))}           # SW1 (FY2003) .. SW6 (FY2008)
NAME = lambda fy: "Sanofi-Synthélabo" if fy == 2003 else "sanofi-aventis"
P20 = {fy: source(F_ID[fy], acc, "20-F", f"{NAME(fy)} FY{fy} 20-F",
                  "selected financial data, income statement, net sales by geographic region"
                  + (" (French GAAP)" if fy < 2005 else " (IFRS)") + (", business description and risk factors" if fy > 2005 else ""))
       for fy, acc in F20.items()}


def statement(fy):
    """The IFRS consolidated income statement of the FY20-F: {year: {field: value}} (EUR millions, shares millions)."""
    p = P20[fy]
    lo = line_index(p, r"^Net sales \| D\.3[45]")
    years = [fy, fy - 1] + ([fy - 2] if fy > 2005 else [])
    assert re.findall(r"20\d\d", text(p).split("\n")[lo - 1]) == [str(y) for y in years], (fy, "statement columns")
    get = lambda rx: row(p, rx, 0, lo, lo + 40)[0]
    out = {"sales": get(r"Net sales"), "gp": get(r"Gross profit"), "pretax": get(r"Income before tax and associates"),
           "tax": get(r"Income tax expense"), "restructuring": get(r"Restructuring costs"),
           "impairment": get(r"Impairment of property, plant (&|and) equipment and intangibles"),
           "gains": get(r"Gains and losses on disposals, and litigation|Other operating income and expenses"),
           "ni": get(r"Net income attributable to equity holders of the [Cc]ompany|• Equity holders of the company"),
           "basic_shares": get(r"Average number of shares outstanding \(million\)"),
           "shares": get(r"Average number of shares (outstanding )?after dilution \(million\)"),
           "basic": get(r"- Basic earnings per share( \(in euros\))?"), "eps": get(r"- Diluted earnings per share( \(in euros\))?")}
    for k, v in out.items():
        assert len(v) == len(years), (fy, k, v)
    res = {y: {k: out[k][i] for k in out} for i, y in enumerate(years)}
    for y, r in res.items():                    # the statement's own arithmetic
        assert abs(r["ni"] / r["shares"] - r["eps"]) < 0.0051 and abs(r["ni"] / r["basic_shares"] - r["basic"]) < 0.0051, (fy, y)
    return res


ST = {fy: statement(fy) for fy in range(2005, 2009)}
for fy in range(2006, 2009):                    # no restatement of a year both 20-Fs report
    for y in set(ST[fy]) & set(ST[fy - 1]):
        assert all(ST[fy][y][k] == ST[fy - 1][y][k] for k in ("sales", "gp", "pretax", "ni", "eps", "shares")), (fy, y)
latest_st = lambda y, last: ST[max(fy for fy in ST if fy <= last and y in ST[fy])][y]
latest_id = lambda y, last: F_ID[max(fy for fy in ST if fy <= last and y in ST[fy])]


def french(fy):
    """French GAAP selected data of the FY2003 and FY2004 20-Fs: {year: (net sales, gross profit)}"""
    p = P20[fy]
    lo = line_index(p, r"^French GAAP$")
    s, g = row(p, "Net sales", 0, lo, lo + 4)[0], row(p, "Gross profit", 0, lo, lo + 5)[0]
    ys = list(range(2000, 2005))
    assert fy == 2004 and len(s) == 7, (fy, s)          # 2000-2004, then the pro forma 2003 and 2004
    return {y: (s[i], g[i]) for i, y in enumerate(ys)}


FR = french(2004)

# annual growth of U.S. and European net sales on a comparable basis, as each 20-F states it (the latest that states the change)
GEO = {}
for y, fy, rx_eu, nth in ((2002, 2003, r"Total Europe", 1), (2003, 2003, r"Total Europe\(2\)", 0)):
    p = P20[fy]
    e, i = row(p, rx_eu, nth)
    u, _ = row(p, "United States", 0, i, i + 2)
    assert round((e[2] / e[0] - 1) * 100, 1) == e[3] and round((u[2] / u[0] - 1) * 100, 1) == u[3], (y, e, u)
    GEO[y] = {"us": u[4], "eu": e[4], "source": F_ID[fy]}
eu04 = sentence(P20[2004], r"In Europe, our pro forma net sales amounted to €11,122 million, representing an increase of 4\.4% on a reported "
                           r"basis and ([\d.]+)% on a comparable basis")
us04 = sentence(P20[2004], r"In the United States, our pro forma net sales reached €8,772 million, representing an increase of 5\.2% on a "
                           r"reported basis and ([\d.]+)% on a comparable basis")
GEO[2004] = {"us": float(us04.group(1)), "eu": float(eu04.group(1)), "source": F_ID[2004]}


def geo20(fy, total, col):
    """the region table whose Total row starts with the year's net sales and prints a comparable-basis change"""
    p = P20[fy]
    ls = text(p).split("\n")
    for i, l in enumerate(ls):
        c = cells(l) if l.startswith("Total |") and ls[i - 3].startswith("Europe |") else []
        if c and total in c[:2] and len(c) == col:
            e, _ = row(p, "Europe", 0, i - 3, i)
            u, _ = row(p, "United States", 0, i - 3, i)
            o, _ = row(p, "Other countries|Other Countries", 0, i - 3, i)
            quote(p, l)
            k = c.index(total)
            assert abs(e[k] + u[k] + o[k] - total) < 1.5, (fy, "regions")
            return e, u, c
    raise AssertionError((fy, "no region table"))


for fy, col in ((2005, 3), (2006, 3), (2007, 5), (2008, 5)):
    if fy == 2005:                                # the comparable-basis table (2004 comparable 24,984), after the reported one
        p = P20[fy]
        i = line_index(p, r"^Total \| 24,984 \| 27,311")
        e, u = row(p, "Europe", 0, i - 3, i)[0], row(p, "United States", 0, i - 3, i)[0]
    elif fy == 2006:
        p = P20[fy]
        i = line_index(p, r"^Total \| 28,373 \| 27,276")
        e, u = row(p, "Europe", 0, i - 3, i)[0], row(p, "United States", 0, i - 3, i)[0]
    else:
        e, u, _ = geo20(fy, ST[fy][fy]["sales"], col)
    GEO[fy] = {"us": u[-1], "eu": e[-1], "source": F_ID[fy]}


# ── rule T: the annual changes reported by the 20-Fs public on 2008-01-04 (FY2003-FY2006) ──
def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


S = {y: {"sales": ST[2006][y]["sales"], "gp": ST[2006][y]["gp"], "pretax": ST[2006][y]["pretax"]} for y in (2004, 2005, 2006)}
raw_sales, raw_gm, src = {}, {}, {}
for y in range(2001, 2005):
    raw_sales[str(y)] = {"sales_m": [FR[y - 1][0], FR[y][0]]}
    raw_gm[str(y)] = {"sales_m": [FR[y - 1][0], FR[y][0]], "gross_profit_m": [FR[y - 1][1], FR[y][1]]}
    src[str(y)] = F_ID[2004]
for y in (2005, 2006):
    raw_sales[str(y)] = {"sales_m": [S[y - 1]["sales"], S[y]["sales"]]}
    raw_gm[str(y)] = {"sales_m": [S[y - 1]["sales"], S[y]["sales"]], "gross_profit_m": [S[y - 1]["gp"], S[y]["gp"]]}
    src[str(y)] = F_ID[2006]
raw_pt = {str(y): {"sales_m": [S[y - 1]["sales"], S[y]["sales"]], "pretax_m": [S[y - 1]["pretax"], S[y]["pretax"]]} for y in (2005, 2006)}
v_sales = {y: round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2) for y, r in raw_sales.items()}
step = lambda r, k: round((r[k][1] / r["sales_m"][1] - r[k][0] / r["sales_m"][0]) * 10000, 1)
v_gm = {y: step(r, "gross_profit_m") for y, r in raw_gm.items()}
v_pt = {y: step(r, "pretax_m") for y, r in raw_pt.items()}
RULE_T = {}
for k in ("us", "eu"):
    vals = {str(y): GEO[y][k] for y in range(2002, 2007)}
    RULE_T[k] = {"unit": 1, "lower_is_better": False, "values": vals, "raw": {y: {"stated_pct": v} for y, v in vals.items()},
                 "sources": {str(y): GEO[y]["source"] for y in range(2002, 2007)}, "thresholds": thresholds(vals, 1)}
for k, vals, raw, unit in (("sales", v_sales, raw_sales, 1), ("gross_margin", v_gm, raw_gm, 10), ("pretax_margin", v_pt, raw_pt, 10)):
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw,
                 "sources": {y: src[y] for y in vals}, "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2006-FY2008 20-Fs)
# ══════════════════════════════════════════════════════════════════
OPEN = "We are a global pharmaceutical group engaged in the research, development, manufacture and marketing of healthcare products."
GENERIC = "We also face competition from generic drugs that enter the market when our patent protection or regulatory exclusivity expires"
PATENT = {2006: "Our patent rights are material to our business", 2007: "Our patent rights are material to our business",
          2008: "Generic versions of some of our products may be approved for sale in one or more of their major markets."}
INV = {}                                         # workdown of the inventories written up for Aventis, after tax
p6 = P20[2006]
w = row(p6, r"- elimination of expense arising on the workdown of acquired inventories remeasured at fair value, net of tax")[0]
INV = {2006: w[0], 2005: w[1], 2004: w[2]}
adj6 = row(p6, "Adjusted net income")[0]


def one_off(y, last):
    r = latest_st(y, last)
    tot = -r["restructuring"] - r["impairment"] - r["gains"] + INV.get(y, 0.0)
    assert tot < r["ni"] and r["ni"] < 2 * (r["ni"] + max(tot, 0)), (y, tot, r["ni"], "fails the one-off test")
    return (f"{y}: restructuring €{-r['restructuring']:,.0f}M, impairment €{abs(r['impairment']):,.0f}M, less gains on disposals and litigation "
            f"€{r['gains']:,.0f}M (each before tax)" + (f", inventory workdown €{INV[y]:,.0f}M after tax" if y in INV else "")
            + f": €{tot:,.0f}M against net income of €{r['ni']:,.0f}M")


VINTAGES = []
for fy in (2006, 2007, 2008):
    p, sid = P20[fy], F_ID[fy]
    for s in (OPEN, GENERIC, PATENT[fy]):
        quote(p, s)
    assert not re.search(r"\bcyclical\b", text(p), re.I) and "offshor" not in text(p).lower(), (fy, "read the wording first")
    ys = list(range(2004, fy + 1))
    cur, prev = ST[fy][fy], ST[fy][fy - 1]
    lo = max(i for i, l in enumerate(text(p).split("\n")) if l.startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    cfo = row(p, r"Net cash provided by operating activities.*", 0, lo, lo + 45)[0][0]
    capex = row(p, r"Acquisitions of property, plant and equipment and intangible(s| assets)", 0, lo, lo + 45)[0][0]
    cash = row(p, r"Cash and cash equivalents, end of period", 0, lo, lo + 60)[0][0]
    buy = row(p, r"Acquisition of treasury shares", 0, lo, lo + 60)[0][0] if fy > 2006 else None
    dv = row(p, r"Cash dividend paid per share \(€\) \([cg]\)")[0]
    grp = {n: row(p, n)[0] for n in ("Pharmaceuticals", "Vaccines")}
    if fy == 2006:                               # reported change only in the first table; the comparable one is stated in the text
        ph = sentence(p, r"totaled €25,840 million, up 2\.3% on a reported basis")
        groups = [["Pharmaceuticals", grp["Pharmaceuticals"][0] / 1000, grp["Pharmaceuticals"][-1]],
                  ["Vaccines", grp["Vaccines"][0] / 1000, grp["Vaccines"][-1]]]
        gb = "reported growth"
    else:
        groups = [[n, grp[n][0] / 1000, grp[n][-1]] for n in grp]
        gb = "growth on a comparable basis"
    assert abs(sum(g[1] for g in groups) * 1000 - cur["sales"]) < 1.5, (fy, "divisions")
    notes = "; ".join(one_off(y, fy) for y in ys)
    VINTAGES.append({
        "published": SOURCES[sid]["published"], "sources": sorted({latest_id(y, fy) for y in ys}), "company": "sanofi-aventis",
        "exchange": "Euronext Paris", "listed_symbol": "SAN", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription pharmaceuticals and human vaccines",
        "eps_normalized": {str(y): latest_st(y, fy)["eps"] for y in ys}, "eps_sources": {str(y): latest_id(y, fy) for y in ys},
        "eps_basic": {str(y): latest_st(y, fy)["basic"] for y in ys},
        "revenue_eur_b": {str(y): latest_st(y, fy)["sales"] / 1000 for y in ys}, "revenue_label": "net sales",
        "diluted_shares_m": {str(y): latest_st(y, fy)["shares"] for y in ys}, "shares_sources": {str(y): latest_id(y, fy) for y in ys},
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before tax and associates €{cur['pretax']:,.0f}M / net sales €{cur['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round(cur["gp"] / cur["sales"] * 100, 2), "prev_fy_sales_growth": pct(cur["sales"], prev["sales"]),
        "prev_fy_us_pct": GEO[fy]["us"], "prev_fy_eu_pct": GEO[fy]["eu"],
        "tax_rate": round(-cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-cur['tax']:,.0f}M / €{cur['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo + capex) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities €{cfo:,.0f}M less acquisitions of property, plant and equipment and intangibles €{-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "dividend_annual": dv[0],
        "dividend_note": f"the FY{fy} dividend put to the annual general meeting (FY{fy} 20-F, selected financial data)",
        "cash_return_text": (f"€{-buy:,.0f}M of treasury shares acquired in {fy}" if buy else f"no share purchase line in {fy}'s cash flow statement"),
        "groups": groups, "groups_basis": f"FY{fy % 100:02d} net sales by division, {gb} (FY{fy} 20-F)",
        "why": (f"'{OPEN}' (FY{fy} 20-F, Item 4); its words on generics: '{PATENT[fy].rstrip('.')}' and '{GENERIC}'; "
                f"the FY{fy} 20-F nowhere calls the business cyclical"),
        "pe_window_start": "2004-01-01",
        "normalization": ("IFRS diluted EPS as the 20-F's income statement prints it, from 2004, the first year reported under IFRS; the "
                          "company's own 'adjusted' EPS also removes the amortization of the intangible assets acquired with Aventis, "
                          "which recurs every year, so it does not exclude only one-offs and is shown only; one-off tests, listed items "
                          f"against net income: {notes}: no year fails, all kept")})

# ══════════════════════════════════════════════════════════════════
# 3. The prints. Each 6-K's exhibit is the company's own results release; 'released' is its dateline
# ══════════════════════════════════════════════════════════════════
REL = {  # quarter: (accession, exhibit, dateline, evidence of the time)
    "Q2 2006": ("0000903423-06-000918", "EX-99.1", None, None), "Q3 2006": ("0000903423-06-001188", "EX-99.2", None, None),
    "Q4 2006": ("0001193125-07-029537", "EX-99.2", None, None), "Q1 2007": ("0000903423-07-000450", "EX-99.1", None, None),
    "Q2 2007": ("0001193125-07-168954", "EX-99.1", "August 1, 2007", "the release announces an 8.00 am CET webcast the same day"),
    "Q3 2007": ("0001193125-07-230940", "EX-99.1", "October 31, 2007", "the release announces an 8.00 am CET webcast"),
    "Q4 2007": ("0001193125-08-027071", "EX-99.1", "February 12, 2008", None),
    "Q1 2008": ("0001193125-08-103359", "EX-99.2", "April 30, 2008", None),
    "Q2 2008": ("0001193125-08-162524", "EX-99.4", "July 31, 2008", None),
    "Q3 2008": ("0001193125-08-221072", "EX-99.2", "October 31, 2008", "its 6-K was accepted before that day's Paris close"),
    "Q4 2008": ("0001193125-09-025204", "EX-99.1", "February 11, 2009", None),
    "Q1 2009": ("0001193125-09-091665", "EX-99.4", "April 29, 2009", None),
    "Q2 2009": ("0001193125-09-158110", "EX-99.1", "July 29, 2009", None),
    "Q3 2009": ("0001193125-09-220134", "EX-99.3", "October 30, 2009",
                "a newswire copy of the release is stamped 8:14 am EDT, 13:14 in Paris, before that day's close"),
}
QS = list(REL)
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
P, IFRS, SIXK = {}, {}, {}
sid_n = 7
for q, (acc, ex, line, ev) in REL.items():
    if line is None:
        d6, f6 = dated(acc)
        P[q] = source(f"SW{sid_n}", acc, ex, f"sanofi-aventis {q} results release (6-K)",
                      "the quarter's consolidated (IFRS) figures, the year-ago quarter of the next year's print", d6, f"6-K {f6}")
    else:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        P[q] = source(f"SW{sid_n}", acc, ex, f"sanofi-aventis {q} results release (6-K)",
                      "net sales by region, consolidated (IFRS) income statement, outlook", day,
                      (f"release dated {day}, " + (f"public by that day's Paris close ({ev})" if ev else
                       "no hour given, so used from the next trading day")))
        quote(P[q], f"Paris, {line}")
        assert day in DAYS and accepted(acc).date().isoformat() >= day, (q, day)
    REL[q] = REL[q] + (f"SW{sid_n}",)
    SIXK[f"SW{sid_n}"] = dated(acc)[1]           # when the 6-K carrying it was filed: a record only, never copied into a model
    sid_n += 1
assert accepted(REL["Q3 2008"][0]).strftime("%Y-%m-%d %H:%M") < "2008-10-31 17:30"

NEW = ("Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009")          # these releases print the year-ago consolidated quarter too, in the last column
EPS_RX = r"(Q1 )?20\d\d earnings per share \((in euros|€|in €)\)(\*\*)?"


def ifrs(q):
    """the quarter's consolidated (IFRS) figures from the release's reconciliation: {sales, gp, pretax, eps}, and the year-ago ones"""
    p, first = P[q], q.startswith("Q1")
    if q in NEW:
        n, m = (1, 2) if first else (2, 4)
        head = 0 if q == "Q4 2008" else 1           # the 2009 releases open with a headline 'Net sales' row
        def get(k):
            r = [row(p, "Net sales", k + head)[0], row(p, "Gross profit", k)[0], row(p, "Income before tax and associates", k)[0]]
            return {"sales": r[0][-1], "gp": r[1][-1], "pretax": r[2][-1]}
        cur, old = get(n), get(m)
        cur["eps"], old["eps"] = row(p, EPS_RX, 0)[0][-1], row(p, EPS_RX, 1)[0][-1]
        return cur, old
    n = 1 if first else 2
    r = [row(p, "Gross profit", n)[0][0], row(p, "Income before tax and associates", n)[0][0]]
    i = row(p, "Gross profit", n)[1]
    s = [k for k in range(i - 5, i) if text(p).split("\n")[k].startswith("Net sales |")]
    assert len(s) == 1, (q, s)
    sales = row(p, "Net sales", 0, s[0], s[0] + 1)[0][0]
    if q in ("Q2 2007", "Q3 2007"):
        eps = row(p, r"Earnings per share \(in euros\)", 2)[0][0]
    else:
        eps = row(p, r"Basic EPS|Basic earnings per share", 0)[0][0]
    return {"sales": sales, "gp": r[0], "pretax": r[1], "eps": eps}, None


for q in QS:
    IFRS[q] = ifrs(q)
ago = lambda q: f"{q[:3]}{int(q[3:]) - 1}"
for q in NEW:                                    # the year-ago quarter is the one its own release printed
    assert IFRS[q][1] == IFRS[ago(q)][0], (q, IFRS[q][1], IFRS[ago(q)][0])
for y in (2007, 2008):                           # the four quarters add up to the 20-F's year
    for k in ("sales", "gp", "pretax"):
        assert abs(sum(IFRS[f"Q{i} {y}"][0][k] for i in range(1, 5)) - ST[y][y][k]) <= 1.5, (y, k)

FX = {"Q2 2007": -4.1, "Q3 2007": -2.4, "Q4 2007": -4.2, "Q1 2008": -4.5, "Q2 2008": -6.5, "Q3 2008": -5.7, "Q4 2008": 1.1}
NEXT = {"Q1": "Q2 {y} print (end of July)", "Q2": "Q3 {y} print (end of October)", "Q3": "Q4 {y} print (mid-February)",
        "Q4": "Q1 {n} print (end of April)"}
PRINTS = []
for q in QS[4:]:
    acc, ex, line, ev, sid = REL[q]
    p, qn, y = P[q], int(q[1]), int(q[3:])
    cur, old = IFRS[q][0], IFRS[q][1] or IFRS[ago(q)][0]
    # the region table: its TOTAL row starts with the quarter's net sales
    ls = text(p).split("\n")
    ti = [i for i, l in enumerate(ls) if l.startswith("TOTAL |") and cells(l) and cells(l)[0] == cur["sales"]]
    assert len(ti) == 1, (q, ti)
    top = max(i for i in range(ti[0] - 12, ti[0]) if ls[i].startswith("Europe |"))
    eu, us = row(p, "Europe", 0, top, ti[0])[0], row(p, "United States", 0, top, ti[0])[0]
    oth, tot = row(p, "Other [Cc]ountries", 0, top, ti[0])[0], row(p, "TOTAL", 0, ti[0], ti[0] + 1)[0]
    assert abs(eu[0] + us[0] + oth[0] - tot[0]) <= 1.5, (q, "regions")
    basis = "at constant exchange rates" if y == 2009 else "on a comparable basis (exchange rates and structure)"
    rep = pct(cur["sales"], old["sales"])
    if q in FX:
        way = "an unfavorable" if FX[q] < 0 else "a favorable"
        sentence(p, rf"[Ee]xchange rate movements had {way} (?:effect|impact) of {abs(FX[q])} points")
        lc = round(rep - FX[q], 1)
        lc_note = (f"net sales {rep:+.1f}% reported, exchange rates {FX[q]:+.1f} points, so {lc:+.1f}% excluding exchange "
                   f"(as stated on a comparable basis {tot[1]:+.1f}%)")
    else:
        lc, lc_note = tot[1], f"net sales {tot[1]:+.1f}% at constant exchange rates, as stated ({rep:+.1f}% reported)"
    if q in NEW:
        sh = row(p, r"Average number of shares outstanding \(millions?\)", 0)[0][0]
    else:
        sh = float(sentence(p, r"average number of shares outstanding of ([\d,]+\.\d) million (?:in|for) the \w+[ -]quarter").group(1).replace(",", ""))
    gm, gm0 = cur["gp"] / cur["sales"] * 100, old["gp"] / old["sales"] * 100
    pt, pt0 = cur["pretax"] / cur["sales"] * 100, old["pretax"] / old["sales"] * 100
    day = SOURCES[sid]["published"]
    pr = {"quarter": q, "fy": y, "q": qn, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}",
          "release_time": SOURCES[sid]["filed"],
          "raw": {"rev_m": cur["sales"], "rev_prior_m": old["sales"], "gp_m": cur["gp"], "gp_prior_m": old["gp"], "pretax_m": cur["pretax"],
                  "pretax_prior_m": old["pretax"], "shares_m": sh, "us_m": us[0], "eu_m": eu[0], "other_m": oth[0],
                  "us_stated_pct": us[1], "eu_stated_pct": eu[1], "total_stated_pct": tot[1], "fx_points": FX.get(q)},
          "sales_b": round(cur["sales"] / 1000, 3), "sales_pct": rep, "us_pct": us[1], "eu_pct": eu[1],
          "geo_note": (f"U.S. €{us[0]:,.0f}M {us[1]:+.1f}%, Europe €{eu[0]:,.0f}M {eu[1]:+.1f}%, other countries €{oth[0]:,.0f}M "
                       f"{oth[1]:+.1f}%, {basis}, as stated"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pt, 2),
          "pretax_margin_bp": round((pt - pt0) * 100, 1), "eps_q": cur["eps"], "eps_q_prior": old["eps"], "shares_m": sh,
          "lc_pct": lc, "lc_note": lc_note, "next_print": NEXT[q[:2]].format(y=y, n=y + 1),
          "prior_source": sid if q in NEW else REL[ago(q)][4]}
    PRINTS.append(pr)

# a Q4 release's full-year consolidated figures extend the history until the 20-F (basic EPS and the average shares outstanding: the
# release prints no diluted figure)
for q, col, fy in (("Q4 2007", 0, 2007), ("Q4 2008", -1, 2008)):
    p = P[q]
    pt, gp, tx = (row(p, rx, 3)[0][col] for rx in ("Income before tax and associates", "Gross profit", "Income tax expenses?"))
    if fy == 2007:
        eps = row(p, "Basic EPS", 0)[0][2]
        sh = float(sentence(p, r"average number of shares outstanding of ([\d,]+\.\d) million in 2007").group(1).replace(",", ""))
    else:
        eps = row(p, EPS_RX, 2)[0][-1]
        sh = row(p, r"Average number of shares outstanding \(millions?\)", 1)[0][0]
    y = ST[fy][fy]
    assert (pt, gp, tx, eps, sh) == (y["pretax"], y["gp"], y["tax"], y["basic"], y["basic_shares"]), (q, pt, gp, tx, eps, sh)
    pr = next(x for x in PRINTS if x["quarter"] == q)
    ls = text(p).split("\n")
    ti = next(i for i, l in enumerate(ls) if l.startswith("TOTAL |") and cells(l)[:1] == [pr["raw"]["rev_m"]])
    eu, us, tot = (row(p, rx, 0, ti - 3 if rx != "TOTAL" else ti, ti + 1)[0] for rx in ("Europe", "United States", "TOTAL"))
    assert tot[2] == y["sales"], (q, tot)
    pr["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps, "revenue_eur_b": tot[2] / 1000, "diluted_shares_m": sh,
        "pretax_margin": round(pt / tot[2] * 100, 2), "gross_margin": round(gp / tot[2] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income before tax and associates €{pt:,.0f}M / net sales €{tot[2]:,.0f}M ({q} release)",
        "sales_growth": pct(tot[2], ST[fy][fy - 1]["sales"]), "us_pct": us[3], "eu_pct": eu[3], "tax_rate": round(-tx / pt, 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-tx:,.0f}M / €{pt:,.0f}M",
        "normalization_note": (f"FY{fy % 100:02d} from the {q} release: consolidated basic EPS €{eps:.2f} on {sh:,.1f}M average shares "
                               "outstanding (the release prints no diluted figure)")}

# ══════════════════════════════════════════════════════════════════
# 4. Guides: growth of the company's adjusted EPS excluding selected items only (shown, no field: it is on the adjusted basis)
# ══════════════════════════════════════════════════════════════════
G = [("Q2 2007", 2007, r"2007 full-year growth in adjusted EPS excluding selected items2/6 to be in the range of 9%", "+9% (at €1 = $1.25)"),
     ("Q3 2007", 2007, r"2007 full-year growth in adjusted EPS excluding selected items2/6 to be around 10%", "+10% (at €1 = $1.25)"),
     ("Q4 2007", 2008, r"2008 full-year adjusted EPS excluding selected items1 to grow around 7%", "+7% (at the 2007 exchange rate)"),
     ("Q1 2008", 2008, r"2008 full-year adjusted EPS excluding selected items 1 to grow around 7%", "+7% (at the 2007 exchange rate)"),
     ("Q2 2008", 2008, r"2008 full-year adjusted EPS excluding selected items1 to grow around 8%", "+8% (at the 2007 exchange rate)"),
     ("Q3 2008", 2008, r"growth in adjusted EPS excluding selected items1 for 2008 to be around 9%", "+9% (at the 2007 exchange rate)"),
     ("Q4 2008", 2009, r"growth in adjusted EPS excluding selected items1 of at least 7% at constant exchange rates", "at least +7% (constant exchange rates)"),
     ("Q1 2009", 2009, r"growth in adjusted EPS excluding selected items1 of at least 7% at constant exchange rates", "at least +7% (constant exchange rates)"),
     ("Q2 2009", 2009, r"growth in adjusted EPS excluding selected items1 for the year to be around 10%", "+10% (constant exchange rates)"),
     ("Q3 2009", 2009, r"2009 full-year growth in adjusted EPS excluding selected items1 of around 11%", "+11% (constant exchange rates)")]
GUIDES = []
for q, fy, rx, short in G:
    m = sentence(P[q], rx)
    GUIDES.append({"fy": fy, "published": SOURCES[REL[q][4]]["published"], "source": REL[q][4], "doc": f"{q} release",
                   "adj_growth": short, "adj_quote": m.group(0)})

DIVS = []
for q, fy, rx, amt in (("Q4 2007", 2007, r"A dividend increase of 18\.3% to €2\.07 per share proposed to the Shareholders’ Annual General Meeting", 2.07),
                       ("Q4 2008", 2008, r"Proposed dividend of €2\.20 per share", 2.20)):
    m = sentence(P[q], rx)
    DIVS.append({"published": SOURCES[REL[q][4]]["published"], "source": REL[q][4], "annual": amt,
                 "note": f"the FY{fy} dividend the Board proposes ({q} release: '{m.group(0)}')"})
    assert amt == VINTAGES[fy - 2006]["dividend_annual"], (q, "the 20-F's dividend")

# ── Yahoo's SAN.PA series against the 20-F's price table (Bloomberg): the unlisted factor ──
FACTOR = 1.005463
Q0 = _c["indicators"]["quote"][0]
HL = {}
for i, t in enumerate(_c["timestamp"]):
    if Q0["close"][i] is not None:
        yr = dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).year
        h, l = HL.get(yr, (0, 1e9))
        HL[yr] = (max(h, Q0["high"][i]), min(l, Q0["low"][i]))
p, table = P20[2008], {}
lo = line_index(p, r"^Calendar period \| High \| Low")
for y in (2008, 2007, 2006):
    i = line_index(p, rf"^{y}$", 0, lo)
    table[y] = row(p, "Full Year", 0, i, i + 7)[0][:2]
for y in (2005, 2004, 2003):
    i = line_index(P20[2007], rf"^{y}$", 0, line_index(P20[2007], r"^Calendar period \| High \| Low"))
    table[y] = row(P20[2007], "Full Year", 0, i, i + 7)[0][:2]
k = next(f for f in (1.0, FACTOR) if all(abs(HL[y][j] * f - table[y][j]) < 0.011 for y in table for j in (0, 1)))
assert k == FACTOR or abs(HL[2008][0] - 66.90) < 0.011, "Yahoo's basis"
PRICE = {"yahoo_symbol": "SAN.PA", "factor": FACTOR, "sources": [F_ID[2007], F_ID[2008]],
         "yearly_high_low": {str(y): table[y] for y in sorted(table)},
         "note": ("Yahoo's SAN.PA prices in this period sit 0.54% under the prices as traded: times 1.005463 every close is a whole "
                  "cent (half cents from September 2008) and each year's high and low is the 20-F's Bloomberg figure to the cent; Yahoo "
                  "lists no split or distribution for it")}

FACTS = {"_doc_2008_2009": ("sanofi-aventis (Euronext Paris: SAN) 2008-2009, generated by retro/generators/snw/gen_snw.py from the 20-F and "
                            "6-K filings of CIK 1121404 (retro/README.md, 'SNW'). Method r2. Do not edit by hand."),
         "ticker": "SNW", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVS,
         "events": [], "company_names": [], "splits": [], "distributions": [], "theme_readings": {}, "rule_t": RULE_T, "price_basis": PRICE, "sixk_accepted": SIXK}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(D, "checklist_snw.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for k_, r in RULE_T.items():
        print(k_, r["values"], tuple(r["thresholds"].values()))
