#!/usr/bin/env python3
"""
Extend retro/facts/AZN.json (AstraZeneca PLC, NYSE: AZN, CIK 901832) with 2010-2013: the facts public from 2010-01-01 to 2013-12-31,
from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/azn/gen_azn.py FILINGS_DIR            # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/azn/gen_azn_2010.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_azn_2010.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 901832 DIR
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2010-01-01 --to 2013-12-31 --forms 20-F 20-F/A 6-K 6-K/A
The base is retro/facts/AZN.json as gen_azn.py writes it: every earlier source (AZ1-AZ17), vintage, print, guide, dividend and the rule-T
block are asserted unchanged, and this script only appends (AZ18-AZ38, numbered in order of publication). Every raw figure is read from its
own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing. A results release counts from
its own day (11:00 London time to April 2010, 07:00 from July 2010, the company's notice of the evening before), a 20-F from EDGAR's
acceptance time. --check compares the output with the committed sheet, cut back to the 2008-2009 base first.

Later ranges extend this file the same way (a gen_azn_2014.py appending to it).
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
OUT = os.path.join(ROOT, "retro", "facts", "AZN.json")
ET = ZoneInfo("America/New_York")
CIK = "901832"
CUT = "2013-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AZN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

LISTS = ("history_vintages", "prints", "guides", "dividends", "first_interim_dividends")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the later facts: cut it back to the 2008-2009 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 17},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in LISTS},
            "release_carriers": {k: v for k, v in BASE["release_carriers"].items() if k == "_doc" or v["released"] < "2010-01-01"}}
    BASE.pop("_doc_2010_2013", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"AZ{i}" for i in range(1, 18)], "the 2008-2009 base holds AZ1-AZ17"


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

# ═══ 1. The annual reports: FY2009-FY2012 20-Fs (the annual report as Exhibit 15.1) ═══════════════════════════════════════════════
ANNUAL = {2009: ("AZ19", "0000950103-10-000863"), 2010: ("AZ24", "0000950103-11-001574"),
          2011: ("AZ29", "0000950103-12-001564"), 2012: ("AZ35", "0000950103-13-001915")}
COVER_Q = "American Depositary Shares, each representing one Ordinary Share of 25¢ each"
PA, PC, AID = {}, {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], PC[fy], AID[fy] = path(acc, "EX-15.1__*.rows.txt"), path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"AstraZeneca FY{fy} 20-F (annual report as an exhibit)",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": "Group Financial Record, income and cash flow statements, balance sheet, sales by therapy area and by "
                                "geography, earnings per share note, risk factors, dividends"}
    quote(PC[fy], COVER_Q)                      # one ADS is one ordinary share
    assert "cyclical" not in text(PA[fy]).lower()


def row(fy, pat, n, which=0):
    """The which-th row whose label matches pat with exactly n figures."""
    r = [l for l in text(PA[fy]).split("\n") if re.fullmatch(pat, label(l)) and len(cells(l)) == n][which]
    quote(PA[fy], r)
    return cells(r)


def record(fy):
    """The Group Financial Record: {label: {year: value}} of the five years to fy (the block after the last heading of that name)."""
    lines = text(PA[fy]).split("\n")
    i = [j for j, l in enumerate(lines) if re.search(r"(?i)^(Financial Statements \| )?Group Financial Record$", l.strip())
         and any(re.match(r"Revenue \|", x) and len(cells(x)) == 5 for x in lines[j:j + 8])][-1]
    out = {}
    for lab in ("Revenue", "Cost of sales", "Profit before tax", "Taxation", "Profit for the period",
                "Earnings per $0.25 Ordinary Share (basic)", "Earnings per $0.25 Ordinary Share (diluted)"):
        r = next(l for l in lines[i:i + 45] if label(l) == lab and len(cells(l)) == 5)
        quote(PA[fy], r)
        out[lab] = dict(zip(range(fy - 4, fy + 1), cells(r)))
    if fy == 2011:       # the FY2011 record prints 2009's profit before tax with a full stop for the comma ('10.807')
        assert out["Profit before tax"][2009] == 10.807
        out["Profit before tax"][2009] = 10807.0
    for y in out["Revenue"]:
        assert abs(out["Profit before tax"][y] + out["Taxation"][y] - out["Profit for the period"][y]) < 1.5, (fy, y)
    return out


REC = {fy: record(fy) for fy in ANNUAL}
for a in (2009, 2010, 2011):                    # each later record reprints the earlier years unchanged: no restatement
    for lab in REC[a]:
        for y in set(REC[a][lab]) & set(REC[a + 1][lab]):
            assert REC[a][lab][y] == REC[a + 1][lab][y], (lab, y)
DIL = "Earnings per $0.25 Ordinary Share (diluted)"
V08 = BASE["history_vintages"][-1]
for y in ("2005", "2006", "2007", "2008"):
    assert REC[2009][DIL][int(y)] == V08["eps_normalized"][y] and round(REC[2009]["Revenue"][int(y)] / 1000, 3) == V08["revenue_usd_b"][y]
SHR = r"Diluted (weighted )?average number of Ordinary Shares in issue \(millions\)"
SH = {}
for fy in ANNUAL:
    c = row(fy, SHR, 3, 0)
    SH[fy] = {fy - j: v for j, v in enumerate(c)}
SH[2008] = {int(y): v for y, v in V08["diluted_shares_m"].items()}
for a in (2009, 2010, 2011, 2012):
    for y in set(SH[a]) & set(SH[a - 1]):
        assert SH[a][y] == SH[a - 1][y], (a, y)

# one-off test (frozen): neither the listed items that depress a year nor a benefit reaches the size of the year's income without them
RECON = {}
for fy in ANNUAL:
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "Profit for the period" and len(cells(l)) >= 6 and cells(l)[0] == REC[fy]["Profit for the period"][fy])
    quote(PA[fy], r)
    RECON[fy] = cells(r)
    rep, core = RECON[fy][0], RECON[fy][-1]
    assert abs(sum(v or 0 for v in RECON[fy][:-1]) - core) < 1.5
    ups, downs = sum(v for v in RECON[fy][1:-1] if v and v > 0), -sum(v for v in RECON[fy][1:-1] if v and v < 0)
    assert ups < rep and downs < rep - downs, (fy, "a distorted year", RECON[fy])


def us_market(fy):
    """The geographic review's US and total rows: sales this year and last."""
    n = 11 if fy == 2009 else 7
    lines = text(PA[fy]).split("\n")
    r = next(l for l in lines if label(l) == "US" and len(cells(l)) == n)
    quote(PA[fy], r)
    c = cells(r)
    return c[0], c[3]


def therapy(fy):
    lines = text(PA[fy]).split("\n")
    i = next(j for j, l in enumerate(lines) if re.fullmatch(r"Sales by Therapy Area( \(2009 and 2008\))?", l.strip()))
    out = []
    for l in lines[i:i + 18]:
        if "|" not in l or len(cells(l)) < 5 and label(l) != "Other businesses**":
            continue
        name = re.sub(r"\*+$", "", label(l))
        c = cells(quote(PA[fy], l))
        if name == "Other businesses" and fy == 2012:      # its growth cells read 'n/m'
            c = [c[0], None, None, c[1]]
        if name == "Total":
            tot = c
            break
        out.append((name, c[0], c[3]))
    assert abs(sum(v for _, v, _ in out) - tot[0]) < 1.5 and abs(sum(v for _, _, v in out) - tot[3]) < 1.5, (fy, out, tot)
    assert (tot[0], tot[3]) == (REC[fy]["Revenue"][fy], REC[fy]["Revenue"][fy - 1])
    return out


RISK = r"The risk of generic competition following loss of patent (?:protection|exclusivity) or patent expiry[^.|]*(?:Pulmicort Respules in 2008)?\."
WHY2 = {2009: r"generic drug manufacturers are seeking to market generic versions of many of our more important products prior to the expiry of our "
              r"patents and Regulatory Exclusivity periods\.",
        2010: r"Generic drug manufacturers are seeking to market generic versions of many of our more important products prior to expiries of our "
              r"patents and Regulatory Exclusivity periods\.",
        2011: r"It is expected that revenue in 2012 will continue to be affected by government interventions on pricing, and ongoing generic "
              r"competition, including the anticipated loss of market exclusivity for Seroquel IR and Atacand in global markets, as well as for "
              r"Crestor in Canada\.",
        2012: r"As well as facing generic competition upon expiry or loss of IP rights, we also face the risk that generic drug manufacturers seek to "
              r"market generic versions of our products prior to expiries of our patents and/or the Regulatory Exclusivity periods\."}
RETURN = {2009: r"Cash distributions to shareholders, through dividend payments, were \$2,977 million\.",
          2010: r"In 2010, cash distributions to shareholders through dividends totalled \$3,361 million and net share repurchases totalled \$2,110 million\.",
          2011: r"In 2011, cash distributions to shareholders through dividends totalled \$3,764 million and net share repurchases totalled \$5,606 million\.",
          2012: r"In 2012, cash distributions to shareholders through dividends totalled \$3,665 million and net share repurchases totalled \$2,206 million\."}
DIV_YEAR = {2009: r"Total \| (2\.30) \|", 2010: r"Total \| (2\.55) \|", 2011: r"Total \| (2\.80) \|", 2012: r"Total \| (2\.80) \|"}
EPS_WHY = ("earnings per $0.25 ordinary share (one ADS is one ordinary share), each year from the latest filing that reports it: diluted, IFRS from "
           "2003{uk}; as reported{exc}")
CORE_WHY = BASE["history_vintages"][-1]["normalization"]
CORE_WHY = CORE_WHY[CORE_WHY.index(". From 2007 the company's Core EPS"):]
GAIN_Q = "Gain on the sale of Astra Tech, which was excluded from Core EPS in the third quarter 2011, amounted to $1.08."
GAIN_WHY = ("; 2011 holds the gain on the sale of Astra Tech ($1,483 million, $1.08 a share by the Q4 2011 release's count): no published EPS "
            "excludes it alone, so it stays in, as reported")
CLOUD_OUT = ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center outsourcing) names no pharmaceutical business, "
             "and the FY{fy} 20-F, where the company calls itself '{q}', does not contain the word 'cloud'")
SELF = {2011: r"a focused, integrated, innovation-driven, global, prescription-based biopharmaceutical business", 2012: r"a global biopharmaceutical company"}


def vintage(fy):
    first = fy - 9
    eps, stat, rev, src, sh, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        k = str(y)
        if y < fy - 4 and y < 2005:                 # older than every record of this range: the FY2008 vintage's figure and source
            eps[k], stat[k], rev[k], src[k] = (V08[f][k] for f in ("eps_normalized", "eps_statutory", "revenue_usd_b", "eps_sources"))
        else:
            f = max(f for f in REC if f <= fy and y in REC[f]["Revenue"])
            eps[k] = stat[k] = REC[f][DIL][y]
            rev[k], src[k] = round(REC[f]["Revenue"][y] / 1000, 3), AID[f]
        g = max(g for g in SH if g <= fy and y in SH[g])
        sh[k], shsrc[k] = SH[g][y], V08["shares_sources"][k] if g == 2008 else AID[g]
    rec, f2 = REC[fy], f"FY{fy % 100:02d}"
    sales, cos, pre, tax = rec["Revenue"][fy], -rec["Cost of sales"][fy], rec["Profit before tax"][fy], -rec["Taxation"][fy]
    us, us0 = us_market(fy)
    ocf, capex = row(fy, r"Net cash inflow from operating activities", 3)[0], row(fy, r"Purchase of property, plant and equipment", 3)[0]
    cash = [cells(quote(PA[fy], l)) for l in text(PA[fy]).split("\n") if label(l) == "Cash and cash equivalents" and len(cells(l)) == 4 and cells(l)[0] == 13][0][-3]
    dm, rm = find(PA[fy], DIV_YEAR[fy]), find(PA[fy], RETURN[fy])
    exc = {y: (eps[y], stat[y]) for y in eps if eps[y] != stat[y]}
    note = EPS_WHY.format(uk=" and UK GAAP before" if first < 2003 else "", exc=(
        ", but before exceptional items in " + ", ".join(f"{y} (${e:.2f}; ${s:.2f} as reported)" for y, (e, s) in exc.items()) +
        ", the company's published figure without items it calls 'unusual and/or of a non-recurring nature' (the ACN rule)") if exc else "")
    out = {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s: int(s[2:])),
        "company": "AstraZeneca PLC", "exchange": "NYSE", "fy_label": f2,
        "business_line": "prescription medicines (American Depositary Shares, each representing one ordinary share)",
        "eps_statutory": stat, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev, "revenue_label": "sales",
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted average number of ordinary shares, millions (the earnings per share notes)",
        "pe_window_start": "1999-04-06", "normalization": note + (GAIN_WHY if fy >= 2011 else "") + CORE_WHY,
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} profit before tax ${pre:,.0f}M / sales ${sales:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2), "prev_fy_sales_growth": pct(sales, rec["Revenue"][fy - 1]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(sales - us, rec["Revenue"][fy - 1] - us0),
        "tax_rate": round(tax / pre, 4), "tax_note": f"{f2} taxation ${tax:,.0f}M / profit before tax ${pre:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash inflow from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": float(dm.group(1)), "dividend_note": f"the two dividends for {fy}, ${dm.group(1)} in all (FY{fy} 20-F)",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": sorted(([n, round(a / 1000, 3), pct(a, b)] for n, a, b in therapy(fy)), key=lambda g: -g[1]),
        "groups_basis": f"{f2} sales by therapy area (FY{fy} 20-F, financial review)",
        "why": "; ".join(f"'{find(PA[fy], w).group(0)}' (FY{fy} 20-F)" for w in (WHY2[fy], RISK)),
    }
    if fy >= 2011:                                   # the vintages in force once CLOUD is live: read on that 20-F's own words
        docs = [p for p in glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))]
        assert docs and not any("cloud" in text(p).lower() for p in docs), fy
        out["theme_reads"] = {"CLOUD": {"in_scope": False, "acknowledged": False,
                                        "reading": CLOUD_OUT.format(fy=fy, q=find(PA[fy], SELF[fy]).group(0))}}
    return out


# ═══ 2. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [("Q4 2009", "AZ18", "0000950103-10-000282", "2010-01-28", "Q1 2010 print (late April)", None),
       ("Q1 2010", "AZ20", "0000950103-10-001341", "2010-04-29", "Q2 2010 print (late July)", None),
       ("Q2 2010", "AZ21", "0000950103-10-002348", "2010-07-29", "Q3 2010 print (late October)", None),
       ("Q3 2010", "AZ22", "0000950103-10-003213", "2010-10-28", "Q4 2010 print (late January)", None),
       ("Q4 2010", "AZ23", "0000950103-11-000409", "2011-01-27", "Q1 2011 print (late April)", None),
       ("Q1 2011", "AZ25", "0000950103-11-001744", "2011-04-28", "Q2 2011 print (late July)", None),
       ("Q2 2011", "AZ26", "0000950103-11-003129", "2011-07-28", "Q3 2011 print (late October)", None),
       ("Q3 2011", "AZ27", "0000950103-11-004642", "2011-10-27", "Q4 2011 print (early February)", None),
       ("Q4 2011", "AZ28", "0000950103-12-000573", "2012-02-02", "Q1 2012 print (late April)", None),
       ("Q1 2012", "AZ30", "0000950103-12-002508", "2012-04-26", "Q2 2012 print (late July)", None),
       ("Q2 2012", "AZ31", "0000950103-12-003957", "2012-07-26", "Q3 2012 print (late October)", None),
       ("Q3 2012", "AZ33", "0000950103-12-005919", "2012-10-25", "Q4 2012 print (late January)", None),
       ("Q4 2012", "AZ34", "0001191638-13-000103", "2013-01-31", "Q1 2013 print (late April)", "0001191638-13-000098"),
       ("Q1 2013", "AZ36", "0001191638-13-000511", "2013-04-25", "Q2 2013 print (early August)", "0001191638-13-000498"),
       ("Q2 2013", "AZ37", "0001191638-13-000980", "2013-08-01", "Q3 2013 print (late October)", "0001191638-13-000969"),
       ("Q3 2013", "AZ38", "0001191638-13-001369", "2013-10-31", "Q4 2013 print (early February)", "0001191638-13-001363")]
QEND = {"1": "31 March", "2": "30 June", "3": "30 September", "4": "31 December"}
RETQ = {"Q4 2009": r"Cash distributions to shareholders were \$2,977 million through payment of the second interim dividend from 2008 and the first interim dividend for 2009",
        "Q1 2010": r"Net cash distributions to shareholders were \$2,457 million through payment of the second interim dividend for 2009 of \$2,367 million and the net share repurchase of \$90 million",
        "Q2 2010": r"To date, the Company has completed net share repurchases of \$516 million towards its initial target of \$1 billion",
        "Q3 2010": r"Net cash distributions to shareholders for the nine months increased to \$4,658 million through dividend payments of \$3,361 million and net share repurchases of \$1,297 million",
        "Q4 2010": r"The Company completed net share repurchases of \$2,110 million in 2010",
        "Q1 2011": r"Net cash distributions to shareholders in the first quarter increased by 57 percent to \$3,857 million through dividend payments of \$2,646 million and net share repurchases of \$1,211 million",
        "Q2 2011": r"In the first half, the Company completed net share repurchases of \$2,204 million towards its target of \$4 billion for 2011",
        "Q3 2011": r"Net cash distributions to shareholders for the nine months increased by 64 percent to \$7,642 million",
        "Q4 2011": r"Net cash distributions to shareholders increased by 71 percent to \$9,370 million",
        "Q1 2012": r"Net cash distributions to shareholders in the first quarter were \$3,417 million, through dividend payments of \$2,505 million and net share repurchases of \$912 million",
        "Q2 2012": r"Net share repurchases were \$1\.6 billion in the first half",
        "Q3 2012": r"Year to date net share repurchases totalled \$2\.3 billion",
        "Q4 2012": r"Net cash distributions to shareholders were \$5,871 million through net share repurchases of \$2,206 million and \$3,665 million from the payment of the second interim dividend from 2011 and the first interim dividend from 2012",
        "Q1 2013": r"Net cash distributions to shareholders were \$2,154 million, through the second interim dividend from 2012 of \$2,296 million partially offset by proceeds from the issue of shares of \$142 million",
        "Q2 2013": r"Net cash distributions to shareholders were \$2,053 million, through the payment of the second interim dividend from 2012 of \$2,296 million partially offset by proceeds from the issue of shares of \$243 million",
        "Q3 2013": r"Net cash distributions to shareholders were \$3,193 million through dividends of \$3,461 million partially offset by proceeds from the issue of shares of \$268 million"}


def block(p, head):
    """The first statement headed head whose first row is revenue in two columns: {label: [this year, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if l.startswith(head) and label(lines[j + 1]) == "Revenue" and len(cells(lines[j + 1])) == 2:
            out = {}
            for x in lines[j + 1:j + 46]:
                if x.startswith("For the "):
                    break
                if "|" in x and len(cells(x)) == 2:
                    out.setdefault(label(x), (cells(x), x))
            return {k: v for k, (v, x) in out.items() if quote(p, x)}, l
    sys.exit(f"{p}: no block {head}")


def geo(p, s, s0):
    """The regional table whose total is the period's sales: (US, total), each [this year, year ago, actual %, CER %]."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        c = cells(l)
        if label(l) in ("Total Sales", "Total Revenue", "Total") and len(c) in (4, 8):
            for o in range(0, len(c), 4):
                if c[o] == s and c[o + 1] == s0:
                    i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == len(c))
                    assert j - i < 25, (p, i, j)
                    return [[v or 0.0 for v in cells(quote(p, lines[k]))[o:o + 4]] for k in (i, j)]
    sys.exit(f"{p}: no regional table for {s}")


# the year-ago columns that differ from the year-ago release's own: (field, as first published, as restated)
RESTATED = {"Q4 2010": {"us": (3947.0, 3946.0)},
            "Q1 2013": {"pretax": (2053.0, 2035.0), "eps": (1.28, 1.27)}, "Q2 2013": {"pretax": (1763.0, 1745.0), "eps": (1.27, 1.26)},
            "Q3 2013": {"pretax": (2048.0, 2030.0), "eps": (1.21, 1.20)}}
IAS_Q = r"IAS 19 Employee Benefits, which is effective from 1 January 2013"
PREV = {p["quarter"]: {"sales": p["raw"]["rev_m"], "cos": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "us": p["raw"]["us_m"], "eps": p["eps_q"]}
        for p in BASE["prints"]}
PRINTS, CARRIERS, PP = [], {}, {}
g = lambda pat, b: next(v for k, v in b.items() if re.match(pat, k))
for q, sid, acc, day, nxt, notice in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    long = f"{d.day} {d.strftime('%B %Y')}"
    assert d.strftime("%A") == "Thursday" and day in DAYS
    furnished, filed = dated(acc)
    np_ = p if notice is None else path(notice, "6-K__*.rows.txt")
    tm = find(np_, rf"(?:Tomorrow, |On )Thursday, 0?{d.day}(?:st)? {d.strftime('%B')},?(?: {d.year},?)? ?AstraZeneca will .{{0,140}}?at (?:11|07):00 ?\(?(?:GMT|BST|bst|gmt)\)?")
    hh = re.search(r"at (11|07):00", tm.group(0)).group(1)
    assert hh == ("11" if day < "2010-05-01" else "07")
    if notice is None:                             # the monthly 6-K: its own list of press releases, or the release's heading, dates this one
        assert day <= furnished
        find(p, rf"dated 0?{long}\.|London, {long}")
        how = "the text is read in the company's monthly 6-K"
        CARRIERS[q] = {"release": sid, "released": day, "accession": acc, "accepted": filed}
    else:                                          # from January 2013 each release is furnished by itself on its day
        assert dated(notice)[0] <= day and furnished == day and "before the open" in filed
        find(p, rf"London, {long}")
        how = f"its 6-K accepted {filed}"
    SOURCES[sid] = {"published": day, "filed": f"released {day} at {hh}:00 London time, before the New York open ('{tm.group(0)}'); {how}",
                    "title": f"AstraZeneca {q} results release ({long})",
                    "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": f"{q} sales, US sales, cost of sales, profit before tax, earnings per share, growth at constant exchange rates, prospects"}
    b, hd = block(p, f"For the quarter ended {QEND[qn]}")
    (s, s0), (c, c0), (t, t0) = g("Revenue", b), [-x for x in g("Cost of sales", b)], g("Profit before tax", b)
    e, sh = g("Diluted earnings per", b), g(r"Diluted (weighted )?average number", b)
    us, tot = geo(p, s, s0)
    assert round((s / s0 - 1) * 100) == tot[2] and round((us[0] / us[1] - 1) * 100) == us[2], (q, tot, us)
    was, now = PREV[f"{q[:2]} {fy - 1}"], {"sales": s0, "cos": c0, "pretax": t0, "us": us[1], "eps": e[1]}
    diff = {k: (was[k], now[k]) for k in was if was[k] != now[k]}
    assert diff == RESTATED.get(q, {}), (q, diff)
    assert ("Restated" in hd) == (fy == 2013), hd
    PREV[q] = {"sales": s, "cos": c, "pretax": t, "us": us[0], "eps": e[0]}
    core = [l for l in text(p).split("\n") if re.match(r"(?i)earnings per share$", label(l)) and len(cells(l)) in (4, 8)][:2]
    assert len(core) == 2, (q, core)
    cv = [cells(quote(p, l))[:2] for l in core]
    assert abs(cv[0][0] - e[0]) < 0.035, (q, cv, e)             # the first row is reported (basic) EPS, the second Core EPS
    cer = tot[3]
    word = {"1": "first", "2": "second", "3": "third", "4": "fourth"}[qn]
    cm = re.search(rf"[^.|]*(?:[Ss]ales|[Rr]evenue)[^.|]{{0,30}} {word} quarter[^.|]*? {int(abs(cer))} percent[^.|]* (?:CER|constant exchange rates?)", norm(text(p)))
    if cm:
        quote(p, cm.group(0).strip())
    gm, gm0, pm, pm0 = (s - c) / s * 100, (s0 - c0) / s0 * 100, t / s * 100, t0 / s0 * 100
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"released before the open: {hh}:00 London time on {day} ({sid})",
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], "us_m": us[0], "us_prior_m": us[1], "intl_m": s - us[0], "intl_prior_m": s0 - us[1]},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": pct(us[0], us[1]), "intl_pct": pct(s - us[0], s0 - us[1]),
          "geo_note": (f"US sales ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${s - us[0]:,.0f}M against ${s0 - us[1]:,.0f}M (as "
                       "reported in dollars; the release's sales by region)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": cer,
          "lc_note": f"the regional table's total: {cer:+.0f}% at constant exchange rates, {tot[2]:+.0f}% actual",
          "cash_return_text": f"'{find(p, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": (f"diluted EPS ${e[0]:.2f} against ${e[1]:.2f}; the company's Core EPS ${cv[1][0]:.2f} against ${cv[1][1]:.2f} (shown only"
                       + (", on the definition that from 2013 also leaves out the amortization and impairment of most other intangibles" if fy == 2013 else "") + ")")}
    if "pretax" in diff:
        if q == "Q1 2013":
            find(p, IAS_Q)
        pr["note"] = (f"the {fy - 1} column is restated for IAS 19, Employee Benefits (as first published: profit before tax "
                      f"${was['pretax']:,.0f}M, diluted EPS ${was['eps']:.2f}); each change is measured within this release")
    if qn == "4":
        a, _ = block(p, "For the year ended 31 December")
        (s, s0), (c, c0), (t, t0), (x, x0) = g("Revenue", a), [-v for v in g("Cost of sales", a)], g("Profit before tax", a), [-v for v in g("Taxation", a)]
        e, sh = g("Diluted earnings per", a), g(r"Diluted (weighted )?average number", a)
        us, tot = geo(p, s, s0)
        assert (e[0], s, c, t, x, sh[0]) == (REC[fy][DIL][fy], REC[fy]["Revenue"][fy], -REC[fy]["Cost of sales"][fy], REC[fy]["Profit before tax"][fy],
                                             -REC[fy]["Taxation"][fy], SH[fy][fy]), (q, e, s, sh)         # the 20-F repeats the release
        f2 = f"FY{fy % 100:02d}"
        gain = ""
        if fy == 2011:
            find(p, re.escape(GAIN_Q))
            gain = GAIN_WHY
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} diluted ${e[0]:.2f} from the {q} release{gain}", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} profit before tax ${t:,.0f}M / sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": pct(us[0], us[1]),
                           "intl_pct": pct(s - us[0], s0 - us[1]), "tax_rate": round(x / t, 4),
                           "tax_note": f"{f2} taxation ${x:,.0f}M / profit before tax ${t:,.0f}M"}
    PRINTS.append(pr)
VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 3. Guides: every EPS target is Core EPS, shown only; every sales guide is in words ═══════════════════════════════════════════
R_ = r"\$(\d\.\d\d) (?:to|and) \$(\d\.\d\d)"
AUG = ("AZ32", "0000950103-12-004497", "2012-08-13")
pa = path(AUG[1], "6-K__*.rows.txt")
aq = find(pa, r"Press release entitled, “AstraZeneca and Pfizer enter agreement for over-the-counter Nexium; AstraZeneca raises 2012 guidance”, dated 13 August 2012\.")
fa, ffa = dated(AUG[1])
assert AUG[2] in DAYS and AUG[2] <= fa
SOURCES[AUG[0]] = {"published": AUG[2], "filed": f"released {AUG[2]} (the company's list of its press releases dates it); the text is read in the company's monthly 6-K",
                   "title": "AstraZeneca release on over-the-counter Nexium and its 2012 target (13 August 2012)",
                   "url": url_for(AUG[1], os.path.basename(pa).split("__", 1)[1].replace(".rows.txt", ".htm")), "supports": "the raised FY2012 Core EPS target"}
CARRIERS["August 2012"] = {"release": AUG[0], "released": AUG[2], "accession": AUG[1], "accepted": ffa}
PP["August 2012"] = pa
GUIDE = [  # release, fiscal year, EPS sentence, sales in words
    ("Q4 2009", 2010, rf"the target for Core earnings per share is in the range of {R_}",
     r"the Company expects up to a mid single-digit decline in revenue in 2010 on a constant currency basis"),
    ("Q1 2010", 2010, rf"the Company has increased its guidance for Core earnings per share for the full year to a range of {R_}",
     r"The Company.s expectations for revenue remain unchanged at up to a mid-single digit decline for the full year"),
    ("Q2 2010", 2010, rf"the new target for Core EPS is in the range of {R_}",
     r"The Company now expects a low single-digit decline in revenue in 2010 in constant currency terms"),
    ("Q3 2010", 2010, rf"the target for Core EPS for the full year is in the range of {R_}", None),
    ("Q4 2010", 2011, rf"the target for Core earnings per share is in the range of {R_}",
     r"The Company anticipates that revenue could range from flat to a low-single digit decline compared with 2010 revenue on a constant currency basis"),
    ("Q1 2011", 2011, rf"target for full year Core earnings per share is now in the range of {R_}",
     r"The Company continues to anticipate that revenue for the full year could range from flat to a low-single digit decline compared with 2010 on a constant currency basis"),
    ("Q2 2011", 2011, rf"target for full year Core earnings per share is now in the range of {R_}",
     r"The Company continues to anticipate that revenue for the full year could range from flat to a low single-digit decline compared with 2010 on a constant currency basis"),
    ("Q3 2011", 2011, rf"The new target range, which has also been narrowed, is between {R_} per share",
     r"the Company continues to anticipate that revenue for the full year could range from flat to a low single-digit decline compared with 2010 on a constant currency basis"),
    ("Q4 2011", 2012, rf"the target for Core earnings per share is in the range of {R_}",
     r"The Company anticipates a constant currency revenue decline for 2012 in the low double-digit range"),
    ("Q1 2012", 2012, rf"we have lowered our Core EPS target for the full year to the range of {R_}",
     r"we now expect the decline in revenue for the full year will be in the range of the low to mid-teens in constant currency terms"),
    ("Q2 2012", 2012, rf"our Core EPS target for the full year remains in the range of {R_}", None),
    ("August 2012", 2012, rf"the Core EPS target for 2012 is increased to the range {R_}", None),
    ("Q3 2012", 2012, rf"Core EPS target range for the full year maintained at {R_}",
     r"the Company continues to anticipate that revenue for the full year will decline in the range of the low to mid-teens in constant currency terms"),
    ("Q4 2012", 2013, None, r"For the full year 2013, the Company anticipates a mid-to-high single digit decline in revenue on a constant currency basis"),
    ("Q1 2013", 2013, None, r"for the full year the Company continues to anticipate a mid-to-high single digit decline in revenue on a constant currency basis"),
    ("Q2 2013", 2013, None, r"For the full year the Company continues to anticipate a mid-to-high single-digit decline in revenue on a constant currency basis"),
    ("Q3 2013", 2013, None,
     r"the Company continues to anticipate a mid-to-high single-digit decline in revenue on a constant currency basis for the full year")]
GUIDES = []
for q, fy, pat, words in GUIDE:
    pr = next((p for p in PRINTS if p["quarter"] == q), {"published": AUG[2], "source": AUG[0]})
    doc = f"{q} release"
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": doc}
    if pat:
        m = find(PP[q], pat)
        gd.update(eps_adj=[float(m.group(1)), float(m.group(2))], adj_quote=m.group(0), adj_measure="Core EPS")
    if words:
        gd["note"] = f"sales in words: '{find(PP[q], words).group(0)}' ({doc})"
    GUIDES.append(gd)
find(PP["Q4 2012"], r"Core EPS will decline significantly more than revenue in 2013")                 # 2013: no EPS target in numbers
DIVIDENDS = []
for q, y, v in (("Q4 2009", 2009, "2.30"), ("Q4 2010", 2010, "2.55"), ("Q4 2011", 2011, "2.80"), ("Q4 2012", 2012, "2.80")):
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], rf"This brings the full year dividend to \$({re.escape(v)})")
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "annual": float(m.group(1)),
                      "note": f"the two dividends for {y}: '{m.group(0)}' ({q} release)"})
INTERIM = [{"published": next(p for p in PRINTS if p["quarter"] == q)["published"], "first_interim": float(find(PP[q], rf"first interim dividend of \$({v})").group(1))}
           for q, v in (("Q2 2010", r"0\.70"), ("Q2 2011", r"0\.85"), ("Q2 2012", r"0\.90"), ("Q2 2013", r"0\.90"))]

# ═══ 4. The extended sheet: the base, unchanged, and the 2010-2013 facts appended ═════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"]) and all(v["published"] <= CUT for v in SOURCES.values())
F["sources"] = {**F["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
pubs = [(int(k[2:]), v["published"]) for k, v in F["sources"].items() if int(k[2:]) >= 18]
assert [n for n, _ in pubs] == list(range(18, 39)) and [p for _, p in pubs] == sorted(p for _, p in pubs), "AZ18-AZ38 in order of publication"
for k, new in zip(LISTS, (VINTAGES, PRINTS, GUIDES, DIVIDENDS, INTERIM)):
    F[k] += new
F["release_carriers"] = {**F["release_carriers"], **CARRIERS}
DOC = ("2010-2013 (gen_azn_2010.py, appended to the 2008-2009 sheet, every earlier fact unchanged): the FY2009-FY2012 20-Fs, the sixteen results "
       "releases of Q4 2009 to Q3 2013 and the release of 13 August 2012 that raised the 2012 target. EPS stays IFRS diluted as reported; Core EPS and "
       "every target on it are shown only. Every sales guide is in words.")
F = {"_doc": F["_doc"], "_doc_2010_2013": DOC, **{k: v for k, v in F.items() if k != "_doc"}}
for k in BASE0:
    if k == "sources" or k == "release_carriers":
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_azn_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AZN.json reproduced byte for byte" if same else "AZN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings")
