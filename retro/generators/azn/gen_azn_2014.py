#!/usr/bin/env python3
"""
Extend retro/facts/AZN.json (AstraZeneca PLC, NYSE: AZN, CIK 901832) with 2014-2017: the facts public from 2014-01-01 to 2017-12-31,
from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/azn/gen_azn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/azn/gen_azn_2010.py FILINGS_DIR       # + 2010-2013, the base here
    python3 -I retro/generators/azn/gen_azn_2014.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_azn_2014.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 901832 DIR
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2014-01-01 --to 2017-12-31 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (AZ1-AZ38), vintage, print, guide, dividend and the rule-T block are asserted unchanged; this script only appends
(AZ39-AZ59, numbered in order of publication, and the split record). Every raw figure is read from its own labelled row, every rate is
computed, every quoted sentence is asserted word for word in its own filing. Results releases count from their own day (07:00 London time),
the 20-Fs from EDGAR's acceptance time.

Share basis: from 2015-07-27 two ADSs represent one ordinary share. Every per-share fact published before that day is stored per ordinary
share (one ADS then), and build_unp.on_basis halves it for later dates; every per-share fact published from that day is stored per ADS here,
half the company's per-ordinary-share figure, with share counts in ADS equivalents (twice the ordinary shares).
--check compares the output with the committed sheet, cut back to the 2008-2013 base first.

Later ranges extend this file the same way (a gen_azn_2018.py appending to it).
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
FROM, CUT, LAST = "2014-01-01", "2017-12-31", 38
SPLIT, RATIO = "2015-07-27", 2
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AZN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

LISTS = ("history_vintages", "prints", "guides", "dividends", "first_interim_dividends", "splits")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the later facts: cut it back to the 2008-2013 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST},
            **{k: [x for x in BASE[k] if x["published"] < FROM] for k in LISTS}}
    BASE.pop("_doc_2014_2017", None)
    BASE.pop("price_basis_2015", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < FROM for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"AZ{i}" for i in range(1, LAST + 1)], "the 2008-2013 base holds AZ1-AZ38"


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

per_ads = lambda pub: RATIO if pub >= SPLIT else 1           # what a per-ordinary-share figure published on that day is divided by
ps = lambda v, pub: round(v / per_ads(pub), 4)
money = lambda v: f"-${-v:.2f}" if v < 0 else f"${v:.2f}"

# ═══ 1. The change of the ADS ratio ═════════════════════════════════════════════════════════════════════════════════════════════
RATIO_ACC = "0001191638-15-000944"
pub, filed = dated(RATIO_ACC)
pr_ = path(RATIO_ACC, "6-K__*.rows.txt")
RQ = find(pr_, r"With effect from 27 July 2015, the Company's American Depositary Share \(\"ADS\"\) ratio is two \(2\) ADSs per one \(1\) Ordinary Share\.").group(0)
find(pr_, r"There are no changes to the underlying Ordinary Shares\.")
assert pub == SPLIT and "before the open" in filed
SOURCES["ADS"] = {"published": pub, "filed": filed, "title": "AstraZeneca confirmation of the change in its ADS ratio (27 July 2015)",
                  "url": url_for(RATIO_ACC, os.path.basename(pr_).split("__", 1)[1].replace(".rows.txt", ".htm")),
                  "supports": "two American Depositary Shares to one ordinary share from 27 July 2015"}
SPLITS = [{"effective": SPLIT, "ratio": float(RATIO), "published": pub, "source": "ADS", "quote": RQ,
           "note": "each ADS became two (the ordinary shares did not change); every per-ordinary-share figure is halved from this day"}]

# ═══ 2. The annual reports: FY2013-FY2016 20-Fs (the annual report as Exhibit 15.1) ═══════════════════════════════════════════════
ANNUAL = {2013: ("A13", "0000950103-14-001994"), 2014: ("A14", "0000950103-15-001933"),
          2015: ("A15", "0000950103-16-011733"), 2016: ("A16", "0000950103-17-002275")}
# the FY2015 cover, filed after the change, still prints the old ratio; the FY2016 cover prints the new one
COVER_Q = {y: "American Depositary Shares, each representing one Ordinary Share of 25¢ each" for y in (2013, 2014, 2015)}
COVER_Q[2016] = "American Depositary Shares, each representing one half of an Ordinary Share of 25¢ each"
PA, PC, AID = {}, {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], PC[fy], AID[fy] = path(acc, "EX-15.1__*.rows.txt"), path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"AstraZeneca FY{fy} 20-F (annual report as an exhibit)",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": "Group Financial Record, income and cash flow statements, balance sheet, sales by therapy area and by "
                                "geography, earnings per share note, risk factors, dividends"}
    quote(PC[fy], COVER_Q[fy])
    assert "cyclical" not in text(PA[fy]).lower()


def row(fy, pat, ns, which=0):
    """The which-th row whose label matches pat with one of ns figures; a leading note number is dropped (more than three figures)."""
    r = [l for l in text(PA[fy]).split("\n") if re.fullmatch(pat, label(l)) and len(cells(l)) in ns][which]
    quote(PA[fy], r)
    return cells(r)[-3:]


def record(fy):
    """The Group Financial Record: {label: {year: value}} of the five years to fy. Revenue is the income statement's own headline line:
    'Revenue' to FY2014, product sales plus externalisation revenue ('Total Revenue') from FY2015."""
    lines = text(PA[fy]).split("\n")
    i = [j for j, l in enumerate(lines) if re.search(r"(?i)^(Financial Statements \| )?Group Financial Record$", l.strip())
         and any(re.match(r"(Revenue|Product Sales) \|", x) and len(cells(x)) == 5 for x in lines[j:j + 8])][-1]
    want = {"sales": r"Revenue|Product Sales", "ext": r"Externalisation Revenue", "cos": r"Cost of sales", "pre": r"Profit before tax", "tax": r"Taxation",
            "net": r"Profit for the period", "dil": r"Earnings per \$ ?0\.25 Ordinary Share \(diluted\)|Diluted earnings per \$0\.25 Ordinary Share"}
    out = {}
    for k, pat in want.items():
        r = next((l for l in lines[i:i + 45] if re.fullmatch(pat, label(l)) and len(cells(l)) == 5), None)
        if r is None and k == "ext" and fy < 2015:
            continue
        quote(PA[fy], r)
        out[k] = dict(zip(range(fy - 4, fy + 1), cells(r)))
    out["rev"] = {y: v + out.get("ext", {}).get(y, 0.0) for y, v in out["sales"].items()}
    for y in out["rev"]:
        assert abs(out["pre"][y] + out["tax"][y] - out["net"][y]) < 1.5, (fy, y)
    return out


REC = {fy: record(fy) for fy in ANNUAL}
V12 = BASE["history_vintages"][-1]
# the FY2013 record restates 2009-2012 for IAS 19 (2011); each later record reprints profit and EPS unchanged
find(PA[2013], r"Restated on the adoption of IAS 19 \(2011\)")
assert {y: REC[2013]["dil"][y] for y in range(2009, 2013)} == {2009: 5.16, 2010: 5.55, 2011: 7.25, 2012: 4.94}
assert [V12["eps_normalized"][str(y)] for y in range(2009, 2013)] == [5.19, 5.57, 7.3, 4.98]
for a in (2013, 2014, 2015):
    for k in ("sales", "cos", "pre", "tax", "net", "dil"):
        for y in set(REC[a][k]) & set(REC[a + 1][k]):
            assert REC[a][k][y] == REC[a + 1][k][y], (k, y)
for y in range(2009, 2013):
    assert round(REC[2013]["rev"][y] / 1000, 3) == V12["revenue_usd_b"][str(y)]
SHR = r"Diluted weighted average number of Ordinary Shares in issue \(millions\)"
SH = {}
for fy in ANNUAL:
    SH[fy] = {fy - j: v for j, v in enumerate(row(fy, SHR, (3, 4)))}
SH[2012] = {int(y): v for y, v in V12["diluted_shares_m"].items()}
for a in (2013, 2014, 2015, 2016):
    for y in set(SH[a]) & set(SH[a - 1]):
        assert SH[a][y] == SH[a - 1][y], (a, y)

# The one-off test (frozen): listed one-off items larger than the year's income, so EPS as reported is under half the EPS without them; its
# mirror for benefits. Amortization of acquired intangibles and the restructuring programmes recur (decided for 2006-2008), so the listed
# one-offs are the intangible impairments, the acquisition items other than amortization, and legal provisions and other, after tax, per
# basic share, from the year's own reconciliation of reported to Core results.
BRIDGE, ONEOFF = {}, {}
for fy in ANNUAL:
    n = {2013: 6, 2014: 7, 2015: 7, 2016: 7}[fy] - (fy in (2014, 2015, 2016))
    r = [l for l in text(PA[fy]).split("\n") if label(l) == "Basic earnings per share ($)" and len(cells(l)) == n][0]
    quote(PA[fy], r)
    c = BRIDGE[fy] = cells(r)
    assert abs(sum(c[:-1]) - c[-1]) < 0.025 and abs(c[0] - REC[fy]["dil"][fy]) < 0.015, (fy, c)
op14 = next(l for l in text(PA[2014]).split("\n") if label(l) == "Operating profit" and len(cells(l)) == 8 and cells(l)[2] == 1883)
quote(PA[2014], op14)
g14 = [float(find(PA[2014], p).group(1).replace(",", "")) for p in (
    r"Intangible impairment charges of \$(99) million", r"diabetes alliance amounting to \$(1,423) million", r"Included within this are \$(407) million of amortisation charges")]
ONEOFF[2013] = BRIDGE[2013][3] + BRIDGE[2013][4]
ONEOFF[2014] = round(BRIDGE[2014][2] * g14[0] / 1883 + BRIDGE[2014][3] * (g14[1] - g14[2]) / g14[1] + BRIDGE[2014][4], 2)
for fy in (2015, 2016):                                     # even every listed item but amortization's column stays below the year's EPS
    ONEOFF[fy] = round(sum(BRIDGE[fy][3:5]), 2)
    assert abs(sum(BRIDGE[fy][1:5])) < BRIDGE[fy][0]
for fy, v in ONEOFF.items():
    assert v < BRIDGE[fy][0], (fy, "a distorted year", v, BRIDGE[fy])
assert (round(ONEOFF[2013], 2), ONEOFF[2014]) == (1.05, 0.9)


def us_market(fy):
    """The geographic review's US row: sales this year and last (the FY2016 report prints no such row: its own sentence)."""
    if fy == 2016:
        m = find(PA[fy], r"In 2016, sales in the US decreased 22% to \$(7,365) million \(2015: \$(9,474) million; 2014: \$10,120 million\)")
        return tuple(float(x.replace(",", "")) for x in m.groups())
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "US" and len(cells(l)) == 7 and cells(l)[0] > 7000)
    c = cells(quote(PA[fy], r))
    return c[0], c[3]


def therapy(fy):
    """The product sales by therapy area: (name, this year, last year)."""
    lines = text(PA[fy]).split("\n")
    j = next(j for j, l in enumerate(lines) if label(l) == "Total" and len(cells(l)) in (7, 9) and cells(l)[0] == REC[fy]["sales"][fy]
             and any(label(x) == "Oncology" for x in lines[j - 5:j]))
    tot, out = cells(quote(PA[fy], lines[j])), []
    for l in lines[j - 5:j]:
        if "|" not in l or not re.match(r"(Cardio|Onco|Respir|Infec|Other)", l):
            continue
        name, c = re.sub(r"\*+$", "", label(l)), cells(quote(PA[fy], l))
        if name in ("Other businesses", "Other"):              # sold in 2012: nothing from 2013
            assert fy in (2013, 2014) and c[0] is None
            other = next((v for v in c if v), 0.0) if fy == 2013 else 0.0         # its growth cells read "n/m"; 2012 holds the last sales
            out.append((name, 0.0, other))
            continue
        out.append((name, c[0], c[3]))
    assert all(v is not None for _, v, _ in out), (fy, out)
    assert abs(sum(v for _, v, _ in out) - tot[0]) < 1.5 and abs(sum(v for _, _, v in out) - tot[3]) < 1.5, (fy, out, tot)
    assert tot[3] == REC[fy]["sales"][fy - 1]
    return [x for x in out if x[1]]


WHY2 = {2013: r"As well as facing generic competition upon expiry or loss of IP rights, we also face the risk that generic drug manufacturers seek to "
              r"market generic versions of our products prior to expiries of our patents and/or the Regulatory Exclusivity periods\.",
        2014: r"Expiry or loss of these rights typically leads to the immediate launch of generic copies of the product in the country where the rights "
              r"have expired or been lost"}
WHY2[2015] = WHY2[2016] = WHY2[2013]
RISK = (r"The risk of (?:generic competition|competition from generics) following loss of patent protection or patent expiry of one of our products or an "
        r"‘at risk’ launch by a competitor[^.|]*\.")
RETURN = {2013: r"Net cash distributions to shareholders were \$2,979 million, through dividends of \$3,461 million partially offset by proceeds from the issue of shares of \$482 million\.",
          2014: r"Net cash distributions to shareholders were \$3,242 million",
          2015: r"Net cash distributions to shareholders were \$3,443 million \(2014: \$3,242 million\) including dividends of \$3,486 million \(2014: \$3,521 million\)\.",
          2016: r"Net cash distributions to shareholders were \$3,514 million \(2015: \$3,443 million\) including dividends of \$3,561 million \(2015: \$3,486 million\)\."}
SELF = {2013: r"an innovation-driven, global, prescription-based biopharmaceutical business", 2014: r"a global, innovation-driven biopharmaceutical business",
        2015: r"a global, science-led biopharmaceutical business", 2016: r"A global biopharmaceutical business delivering medicines to patients"}
CARBON = r"pursuing lower-carbon alternatives to fossil fuels"
# theme: (what its scope names, the words no document of the 20-F may contain)
THEMES = {"CLOUD": ("on-premise hardware, storage, legacy databases and data-center outsourcing", ("cloud",)),
          "ECOMMERCE": ("physical retail, malls, grocery and distribution", ("e-commerce", "ecommerce", "amazon")),
          "STREAMING": ("linear TV networks and pay-TV bundles", ("streaming", "cord-cutting")),
          "ENERGY_TRANSITION": ("oil, gas and coal reserves and refining", ("stranded",))}


def theme_reads(fy):
    """Every live theme's scope reading on that 20-F's own words (CLOUD and ECOMMERCE for the FY2013 one, all four from FY2014's)."""
    docs = [text(p).lower() for p in glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))]
    q, out = find(PA[fy], SELF[fy]).group(0), {}
    for k, (scope, words) in THEMES.items():
        if fy == 2013 and k in ("STREAMING", "ENERGY_TRANSITION"):             # not live while this vintage is in force
            continue
        hits = [w for w in words if any(re.search(rf"(?<![a-z]){re.escape(w)}(?![a-z])", d) for d in docs)]
        assert not hits, (fy, k, hits)
        out[k] = {"in_scope": False, "acknowledged": False,
                  "reading": f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company calls itself '{q}', "
                             + (f"does not contain the word '{words[0]}'" if k != "ENERGY_TRANSITION" else
                                f"speaks of fossil fuels only as its own energy use ('{find(PA[fy], CARBON).group(0)}')")}
    return out


CORE_WHY = V12["normalization"][V12["normalization"].index(". From 2007 the company's Core EPS"):]
EXC04 = (", but before exceptional items in 2004 ($2.01; $2.18 as reported), the company's published figure without items it calls 'unusual "
         "and/or of a non-recurring nature' (the ACN rule)")
IAS_WHY = "; 2009-2012 as the FY2013 20-F restates them for IAS 19 (2011), Employee Benefits ($5.16, $5.55, $7.25, $4.94)"
GAIN_WHY = ("; 2011 holds the gain on the sale of Astra Tech ($1,483 million, $1.08 a share by the Q4 2011 release's count): no published EPS "
            "excludes it alone, so it stays in, as reported")
LOW_WHY = {2013: "; 2013 holds intangible impairments of $1.08 a share, most of them on Bydureon, below the year's $2.04, so it is not a distorted year (the AAPL FY2002 test)",
           2014: ("; 2014 is not a distorted year either: the one-offs the 20-F lists (impairments, the legal and other items, and the costs of buying BMS's "
                  "share of the diabetes alliance other than amortization) come to about $0.90 a share after tax against $0.98 reported; restructuring and "
                  "amortization recur")}
q13 = find(PA[2013], r"Net intangible impairment charges of \$1,712 million \(2012: \$186 million\), including \$1,758 million against Bydureon")


def vintage(fy):
    first, pub = fy - 9, SOURCES[AID[fy]]["published"]
    eps, stat, rev, src, sh, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        k = str(y)
        fs = [f for f in REC if f <= fy and y in REC[f]["rev"]]
        if fs:
            f = max(fs)
            eps[k] = stat[k] = ps(REC[f]["dil"][y], pub)
            rev[k], src[k] = round(REC[f]["rev"][y] / 1000, 3), AID[f]
        else:                                               # older than every record of this range: the FY2012 vintage's figure and source
            eps[k], stat[k] = ps(V12["eps_normalized"][k], pub), ps(V12["eps_statutory"][k], pub)
            rev[k], src[k] = V12["revenue_usd_b"][k], V12["eps_sources"][k]
        g_ = max(g for g in SH if g <= fy and y in SH[g])
        sh[k], shsrc[k] = SH[g_][y] * per_ads(pub), V12["shares_sources"][k] if g_ == 2012 else AID[g_]
    rec, f2 = REC[fy], f"FY{fy % 100:02d}"
    revn, sales, cos, pre, tax = rec["rev"][fy], rec["sales"][fy], -rec["cos"][fy], rec["pre"][fy], -rec["tax"][fy]
    us, us0 = us_market(fy)
    line = "total revenue" if fy >= 2015 else "sales"
    ocf, capex = row(fy, r"Net cash inflow from operating activities", (3,))[0], row(fy, r"Purchase of property, plant and equipment", (3,))[0]
    cash = row(fy, "Cash and cash equivalents", (4,))[0]
    dm, rm = find(PA[fy], r"Total \| (2\.80) \| \d"), find(PA[fy], RETURN[fy])
    assert any(e != s for e, s in zip(eps.values(), stat.values())) == (first <= 2004)
    out = {
        "published": pub, "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s: (s in SOURCES, s if s in SOURCES else int(s[2:]))),
        "company": "AstraZeneca PLC", "exchange": "NYSE", "fy_label": f2,
        "business_line": f"prescription medicines (American Depositary Shares, each representing {'half an' if pub >= SPLIT else 'one'} ordinary share)",
        "eps_statutory": stat, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": "sales" if fy < 2015 else "sales; total revenue (product sales and externalisation revenue) from 2011",
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted average number of ordinary shares, millions (the earnings per share notes)" + (", doubled to ADS equivalents" if pub >= SPLIT else ""),
        "pe_window_start": "1999-04-06",
        "normalization": ("earnings per $0.25 ordinary share, each year from the latest filing that reports it: diluted, IFRS; as reported" if pub >= SPLIT else
                          "earnings per $0.25 ordinary share (one ADS is one ordinary share), each year from the latest filing that reports it: diluted, IFRS; as reported")
                         + (EXC04 if first <= 2004 else "") + IAS_WHY + GAIN_WHY + LOW_WHY[2013] + (LOW_WHY[2014] if fy >= 2014 else "") + CORE_WHY,
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / revn * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} profit before tax ${pre:,.0f}M / {line} ${revn:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2), "prev_fy_sales_growth": pct(revn, rec["rev"][fy - 1]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(sales - us, rec["sales"][fy - 1] - us0),
        "tax_rate": round(tax / pre, 4), "tax_note": f"{f2} taxation ${tax:,.0f}M / profit before tax ${pre:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash inflow from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": ps(float(dm.group(1)), pub), "dividend_note": f"the two dividends for {fy}, ${dm.group(1)} in all" + (" per ordinary share" if pub >= SPLIT else "") + f" (FY{fy} 20-F)",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": sorted(([n, round(a / 1000, 3), pct(a, b)] for n, a, b in therapy(fy)), key=lambda g: -g[1]),
        "groups_basis": f"{f2} {'product ' if fy >= 2015 else ''}sales by therapy area (FY{fy} 20-F)",
        "why": "; ".join(f"'{find(PA[fy], w).group(0)}' (FY{fy} 20-F)" for w in (WHY2[fy], RISK)),
        "theme_reads": theme_reads(fy),
    }
    return out


# ═══ 3. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
A, B_ = "0001191638-", "0001654954-"
REL = [("Q4 2013", A + "14-000149", "2014-02-06", "Q1 2014 print (late April)", A + "14-000142"),
       ("Q1 2014", A + "14-000608", "2014-04-24", "Q2 2014 print (late July)", A + "14-000603"),
       ("Q2 2014", A + "14-001075", "2014-07-31", "Q3 2014 print (early November)", A + "14-001072"),
       ("Q3 2014", A + "14-001438", "2014-11-06", "Q4 2014 print (early February)", A + "14-001430"),
       ("Q4 2014", A + "15-000137", "2015-02-05", "Q1 2015 print (late April)", A + "15-000133"),
       ("Q1 2015", A + "15-000551", "2015-04-24", "Q2 2015 print (late July)", A + "15-000540"),
       ("Q2 2015", A + "15-000971", "2015-07-30", "Q3 2015 print (early November)", A + "15-000951"),
       ("Q3 2015", A + "15-001331", "2015-11-05", "Q4 2015 print (early February)", A + "15-001321"),
       ("Q4 2015", A + "16-001635", "2016-02-04", "Q1 2016 print (late April)", A + "16-001628"),
       ("Q1 2016", A + "16-002009", "2016-04-29", "Q2 2016 print (late July)", A + "16-002006"),
       ("Q2 2016", B_ + "16-000991", "2016-07-28", "Q3 2016 print (early November)", B_ + "16-000973"),
       ("Q3 2016", B_ + "16-003735", "2016-11-10", "Q4 2016 print (early February)", None),
       ("Q4 2016", B_ + "17-000700", "2017-02-02", "Q1 2017 print (late April)", None),
       ("Q1 2017", B_ + "17-003685", "2017-04-27", "Q2 2017 print (late July)", None),
       ("Q2 2017", B_ + "17-006697", "2017-07-27", "Q3 2017 print (early November)", None),
       ("Q3 2017", B_ + "17-010262", "2017-11-09", "Q4 2017 print (early February)", None)]
QEND = {"1": "31 March", "2": "30 June", "3": "30 September", "4": "31 December"}
RETQ = {"Q4 2013": r"Net cash distributions to shareholders were \$2,979 million, through dividends of \$3,461 million partially offset by proceeds from the issue of shares of \$482 million",
        "Q1 2014": r"Net cash distributions to shareholders were \$2,228 million, through dividends of \$2,425 million partially offset by proceeds from the issue of shares of \$197 million",
        "Q2 2014": r"Net cash distributions to shareholders were \$2,171 million through dividends of \$2,425 million partially offset by proceeds from the issue of shares of \$254 million",
        "Q3 2014": r"Net cash distributions to shareholders were \$3,258 million through dividends of \$3,521 million partially offset by proceeds from the issue of shares of \$263 million",
        "Q4 2014": r"Net cash distributions to shareholders were \$3,242m through dividends of \$3,521m offset by proceeds from the issue of shares of \$279m",
        "Q2 2015": r"Net cash distributions to shareholders were \$2,337m through dividends of \$2,357m, offset by proceeds from the issue of shares of \$20m",
        "Q3 2015": r"Net cash distributions to shareholders were \$3,456m through dividends of \$3,486m, offset by proceeds from the issue of shares of \$30m"}
PBT = r"\(?(?:Profit|Loss)\)?(?:/\s?\(?(?:Profit|Loss|profit|loss)\)?)? before tax"
DEPS = r"Diluted (?:earnings|loss|\(loss\)/earnings|earnings/\(loss\)|\(loss\)/profit) per .*"


def block(p, head):
    """The first statement headed head whose first row is revenue or product sales in two columns: {label: [this year, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        nxt = next((x for x in lines[j + 1:j + 3] if "|" in x), "")
        if l.startswith(head) and label(nxt).lower() in ("revenue", "product sales") and len(cells(nxt)) == 2:
            out = {}
            for x in lines[j + 1:j + 48]:
                if x.startswith("For the "):
                    break
                if "|" in x and len(cells(x)) == 2:
                    out.setdefault(label(x), (cells(x), x))
            return {k: v for k, (v, x) in out.items() if quote(p, x)}, l
    sys.exit(f"{p}: no block {head}")


g = lambda pat, b: next(v for k, v in b.items() if re.fullmatch(pat, k, re.I))
near = lambda a, b: abs(a - b) <= 0.51                       # a published whole percentage against the computed one


def growths(c, i, n):
    """The two growth cells of a block of the row c whose value is c[i] (the last two of the block of n cells)."""
    return [v or 0.0 for v in c[i + n - 2:i + n]]


def geo(p, s, s0, cer_first):
    """The regional table whose total is the period's product sales: {'us': (now, prior or None, actual %), 'tot': (actual %, CER %)}. Blocks of
    4 cells are [now, prior or share, growth, growth], of 3 [now, growth, growth], of 7 a mix with the share in the first block only."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        c = cells(l)
        if label(l) in ("Total", "Total Product Sales", "Total Revenue") and len(c) in (3, 4, 6, 7, 8) and s in c:
            i = max((i for i in range(max(0, j - 25), j) if label(lines[i]) == "US" and len(cells(lines[i])) == len(c)), default=None)
            if i is None:
                continue
            o = max(k for k, v in enumerate(c) if v == s)
            size = {3: 3, 4: 4, 6: 3, 7: 4 if o == 0 else 3, 8: 4}[len(c)]
            if (o, len(c)) not in ((0, 3), (0, 4), (0, 6), (3, 6), (0, 7), (4, 7), (0, 8), (4, 8)):
                continue
            u = cells(lines[i])
            gt, gu = growths(c, o, size), growths(u, o, size)
            ac, ce = (1, 0) if cer_first else (0, 1)
            if not near(gt[ac], (s / s0 - 1) * 100):
                continue
            prior = u[o + 1] if size == 4 and c[o + 1] == s0 else None
            quote(p, lines[i]), quote(p, l)
            return (u[o], prior, gu[ac]), (gt[ac], gt[ce])
    sys.exit(f"{p}: no regional table for {s}")


def total_rev(p, s, s0, cer_first):
    """The financial summary's Total Revenue row: (actual %, CER %) of the period whose total revenue is s."""
    for l in text(p).split("\n"):
        c = cells(l)
        if re.fullmatch(r"Total Revenue\d?", label(l)) and len(c) in (3, 6) and s in c[::3]:
            o = c.index(s)
            ac, ce = (1, 0) if cer_first else (0, 1)
            v = [x or 0.0 for x in c[o + 1:o + 3]]
            assert near(v[ac], (s / s0 - 1) * 100), (p, l, s0)
            quote(p, l)
            return v[ac], v[ce]
    sys.exit(f"{p}: no Total Revenue row for {s}")


def core_eps(p, q):
    """The summary's Core EPS of the quarter."""
    for l in text(p).split("\n"):
        c = cells(l)
        if re.fullmatch(r"Core EPS\d?|Earnings per Share", label(l)) and len(c) in (3, 6) and "$" in l:
            quote(p, l)
            return c[0] if len(c) == 3 or q < "2015" else c[3]
    sys.exit(f"{p}: no Core EPS row")


# the year-ago columns that differ from the year-ago release's own: (field, as first published, as restated)
RESTATED = {"Q4 2013": {"pretax": (1854.0, 1836.0), "eps": (1.22, 1.21)},              # IAS 19 (2011)
            # externalisation revenue moved from other operating income into total revenue
            "Q1 2015": {"rev": (6416.0, 6460.0)}, "Q2 2015": {"rev": (6454.0, 6762.0)}, "Q3 2015": {"rev": (6542.0, 6609.0)}, "Q4 2015": {"rev": (6683.0, 6716.0)}}
PREV = {p["quarter"]: {"rev": p["raw"]["rev_m"], "sales": p["raw"]["ps_m"], "cos": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "us": p["raw"]["us_m"], "eps": p["eps_q"]}
        for p in BASE["prints"]}
USFY = {2012: us_market(2013)[1]}
PRINTS, PP = [], {}
for q, acc, day, nxt, notice in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy, sid = q[1], int(q[-4:]), q
    d = dt.date.fromisoformat(day)
    long, wd, k2 = f"{d.day} {d.strftime('%B %Y')}", d.strftime("%A"), per_ads(day)
    assert wd == ("Friday" if day in ("2015-04-24", "2016-04-29") else "Thursday") and day in DAYS
    furnished, filed = dated(acc)
    assert furnished == day and "after the close" not in filed
    if notice:
        npth = path(notice, "6-K__*.rows.txt")
        tm = find(npth, rf"(?:Tomorrow, |On ){wd},? {d.day}(?:th)? {d.strftime('%B')}(?: {d.year})?, AstraZeneca (?:PLC )?will .{{0,90}}? at 07:00 ?(?:GMT|bst|gmt|UK time)").group(0)
        assert dated(notice)[0] <= day
        find(p, rf"0?{long}")
        how = f"'{tm}'"
    else:                                                   # from November 2016 the release prints its own time
        how = f"the release's own heading, '{find(p, long + ' 07:00').group(0)}'"
    SOURCES[sid] = {"published": day, "filed": f"released {day} at 07:00 London time, before the New York open ({how}); its 6-K accepted {filed}",
                    "title": f"AstraZeneca {q} results release ({long})",
                    "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": f"{q} sales, US sales, cost of sales, profit before tax, earnings per share, growth at constant exchange rates, prospects"}
    new = fy >= 2015                                        # Total Revenue = product sales + externalisation revenue, from Q1 2015
    cer_first = new and fy <= 2016

    def period(head, us_prior):
        b, hd = block(p, head)
        s, s0 = g("Revenue|Product sales", b)
        (c, c0), (t, t0) = [-x for x in g("Cost of sales", b)], g(PBT, b)
        r, r0 = g("Total revenue", b) if new else (s, s0)
        if new:
            e_, e0_ = g("Externalisation revenue", b)
            assert (s + e_, s0 + e0_) == (r, r0)
        (u, u0, ug), (ga_, gc) = geo(p, s, s0, cer_first)
        u0 = u0 if u0 is not None else us_prior
        assert near(ug, (u / u0 - 1) * 100), (q, u, u0, ug)
        ra, rc = total_rev(p, r, r0, cer_first) if new else (ga_, gc)
        return dict(s=s, s0=s0, c=c, c0=c0, t=t, t0=t0, r=r, r0=r0, u=u, u0=u0, a=ra, cer=rc, sc=gc, e=g(DEPS, b), sh=g(SHR, b)[0], x=[-v for v in g("Taxation", b)], hd=hd)

    was = PREV[f"{q[:2]} {fy - 1}"]
    z = period(f"For the quarter ended {QEND[qn]}", was["us"])
    now = {"rev": z["r0"], "sales": z["s0"], "cos": z["c0"], "pretax": z["t0"], "us": z["u0"], "eps": z["e"][1]}
    diff = {k: (was[k], now[k]) for k in was if was[k] != now[k]}
    assert diff == RESTATED.get(q, {}), (q, diff)
    PREV[q] = {"rev": z["r"], "sales": z["s"], "cos": z["c"], "pretax": z["t"], "us": z["u"], "eps": z["e"][0]}
    core = core_eps(p, q[-4:])
    gm, gm0, pm, pm0 = (z["s"] - z["c"]) / z["s"] * 100, (z["s0"] - z["c0"]) / z["s0"] * 100, z["t"] / z["r"] * 100, z["t0"] / z["r0"] * 100
    if q in RETQ:
        ret = f"'{find(p, RETQ[q]).group(0)}' ({q} release)"
    else:
        dl = next(l for l in text(p).split("\n") if label(l) == "Dividends paid" and len(cells(l)) == 2)
        dv = cells(quote(p, dl))
        ret = f"dividends paid ${-dv[0]:,.0f}M in the {'year' if qn == '4' else 'year to date' if qn != '1' else 'quarter'}, against ${-dv[1]:,.0f}M ({q} release, cash flow statement)"
    line = "product sales" if new else "sales"
    osh = " per ordinary share" if k2 > 1 else ""
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"released before the open: 07:00 London time on {day} ({{sid}})",
          "raw": {"rev_m": z["r"], "rev_prior_m": z["r0"], "ps_m": z["s"], "ps_prior_m": z["s0"], "cos_m": z["c"], "cos_prior_m": z["c0"], "pretax_m": z["t"],
                  "pretax_prior_m": z["t0"], "diluted_shares_m": z["sh"] * k2, "us_m": z["u"], "us_prior_m": z["u0"], "intl_m": z["s"] - z["u"],
                  "intl_prior_m": z["s0"] - z["u0"]},
          "sales_b": round(z["r"] / 1000, 3), "sales_pct": pct(z["r"], z["r0"]), "us_pct": pct(z["u"], z["u0"]), "intl_pct": pct(z["s"] - z["u"], z["s0"] - z["u0"]),
          "geo_note": (f"US {line} ${z['u']:,.0f}M against ${z['u0']:,.0f}M, the rest of the world (the total less the US) ${z['s'] - z['u']:,.0f}M against "
                       f"${z['s0'] - z['u0']:,.0f}M (as reported in dollars; the release's sales by region)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": ps(z["e"][0], day), "eps_q_prior": ps(z["e"][1], day), "diluted_shares_m": z["sh"] * k2, "lc_pct": z["cer"],
          "lc_note": (f"total revenue: {z['cer']:+.0f}% at constant exchange rates, {z['a']:+.0f}% actual; product sales alone {z['sc']:+.0f}%" if new else
                      f"the regional table's total: {z['cer']:+.0f}% at constant exchange rates, {z['a']:+.0f}% actual"),
          "cash_return_text": ret, "next_print": nxt,
          "eps_note": f"diluted EPS {money(z['e'][0])} against {money(z['e'][1])}{osh}; the company's Core EPS {money(core)}{osh} (shown only)"}
    notes = []
    if new:
        notes.append(f"total revenue is product sales ${z['s']:,.0f}M and externalisation revenue ${z['r'] - z['s']:,.0f}M, the income statement's headline from Q1 2015; "
                     "the gross margin is on product sales")
    if "rev" in diff and fy == 2015:
        notes.append(f"the 2014 column is restated to total revenue (as first published: revenue ${was['rev']:,.0f}M)")
    if {"pretax", "eps"} & set(diff) and fy == 2013:
        notes.append(f"the 2012 column is restated for IAS 19, Employee Benefits (as first published: profit before tax ${was['pretax']:,.0f}M, diluted EPS ${was['eps']:.2f}); "
                     "each change is measured within this release")
    if notes:
        pr["note"] = "; ".join(notes)
    if qn == "4":
        y = period("For the year ended 31 December", USFY[fy - 1])
        USFY[fy] = y["u"]
        if fy in REC:                                       # the 20-F repeats the release
            assert (y["e"][0], y["r"], y["s"], y["c"], y["t"], y["x"][0], y["sh"], y["u"]) == (
                REC[fy]["dil"][fy], REC[fy]["rev"][fy], REC[fy]["sales"][fy], -REC[fy]["cos"][fy], REC[fy]["pre"][fy], -REC[fy]["tax"][fy], SH[fy][fy], us_market(fy)[0]), q
        f2, ln = f"FY{fy % 100:02d}", "total revenue" if new else "sales"
        extra = ""
        if fy == 2013:
            r = next(l for l in text(p).split("\n") if label(l) == "Earnings per Share" and len(cells(l)) == 9 and cells(l)[0] == 2.04)
            assert cells(quote(p, r))[3] == 1.08
            extra = LOW_WHY[2013].replace(", most of them on Bydureon", "")
        if fy == 2014:                                      # on the release's own figures: revaluation and legal and other items against pre-tax profit
            r = next(l for l in text(p).split("\n") if label(l) == "Profit before Tax" and len(cells(l)) == 9 and cells(l)[0] == 1246)
            c = cells(quote(p, r))
            rv = float(find(p, r"the effect of discounting increased the contingent consideration liability by \$345m and revaluations increased fair value by \$(529)m").group(1))
            assert rv + 345 + c[4] < c[0]
            extra = (f"; not a distorted year: the one-offs the release sizes (a ${rv:,.0f}M revaluation of the diabetes alliance's contingent consideration and ${c[4]:,.0f}M of legal "
                     f"and other items) stay below the year's ${c[0]:,.0f}M profit before tax; restructuring and amortization recur")
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": ps(y["e"][0], day), "revenue_usd_b": round(y["r"] / 1000, 3), "diluted_shares_m": y["sh"] * k2,
                           "normalization_note": f"{f2} diluted ${y['e'][0]:.2f}{osh} from the {q} release{extra}", "pretax_margin": round(y["t"] / y["r"] * 100, 2),
                           "pretax_margin_note": f"{f2} profit before tax ${y['t']:,.0f}M / {ln} ${y['r']:,.0f}M ({q} release)",
                           "gross_margin": round((y["s"] - y["c"]) / y["s"] * 100, 2), "sales_growth": pct(y["r"], y["r0"]), "us_pct": pct(y["u"], y["u0"]),
                           "intl_pct": pct(y["s"] - y["u"], y["s0"] - y["u0"]), "tax_rate": round(y["x"][0] / y["t"], 4),
                           "tax_note": f"{f2} taxation ${y['x'][0]:,.0f}M / profit before tax ${y['t']:,.0f}M"}
    PRINTS.append(pr)
VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 4. Guides: Core EPS only in words; the sales guide a number twice, 'in line with' the year before (0%, the 2009 encoding) ════════
GUIDE = [  # release, fiscal year, (kind, quotation)
    ("Q4 2013", 2014, "words", r"The Company expects a low-to-mid single digit percentage decline in revenue at constant exchange rates \(CER\) for 2014"),
    ("Q1 2014", 2014, "words", r"It expects a low-to-mid single digit percentage decline in revenue at CER for 2014"),
    ("Q2 2014", 2014, "flat", r"Revenue is expected to be in line with 2013 at CER"),
    ("Q3 2014", 2014, "gone", r"Revenue is now expected to increase in low single digits at CER"),
    ("Q4 2014", 2015, "words", r"Sales revenue is expected to decline by mid single-digit percent at CER"),
    ("Q1 2015", 2015, "words", r"FY 2015 Total Revenue is expected to decline by mid single-digit percent at CER"),
    ("Q2 2015", 2015, "words", r"Total Revenue in the full year is now expected to decline by low single-digit percent"),
    ("Q3 2015", 2015, "flat", r"Total Revenue \| (In line with the prior year)"),
    ("Q4 2015", 2016, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q1 2016", 2016, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q2 2016", 2016, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q3 2016", 2016, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q4 2016", 2017, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q1 2017", 2017, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q2 2017", 2017, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)"),
    ("Q3 2017", 2017, "words", r"Total Revenue \| (A low to mid single-digit percentage decline)")]
GUIDES = []
for q, fy, kind, pat in GUIDE:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], pat)
    w = f"Total Revenue: {m.group(1)[0].lower() + m.group(1)[1:]}" if m.groups() else m.group(0)
    if m.groups():
        find(PP[q], r"(?i)guidance[^|]{0,160}(?:shown at CER|at constant exchange rates|is at CER)|All commentary in this section is at CER")
        w = m.group(1)
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release"}
    if kind == "flat":
        gd.update(rev_lc_pct=[0.0, 0.0], rev_quote=("Total Revenue: " if m.groups() else "") + w, rev_label="sales growth at constant exchange rates" if fy < 2015 else
                  "total revenue growth at constant exchange rates")
    elif kind == "gone":
        gd["rev_withdrawn"] = w
    else:
        gd["note"] = f"{'total revenue' if fy > 2015 or q == 'Q1 2015' or q == 'Q2 2015' else 'sales'} in words: '{w}' ({q} release)"
    GUIDES.append(gd)
DIVIDENDS = []
for q, y, pat in (("Q4 2013", 2013, r"This brings the full year dividend to \$(2\.80)"), ("Q4 2014", 2014, r"This brings the full year dividend to \$(2\.80)"),
                  ("Q4 2015", 2015, r"bringing the dividend per share for the full year to \$(2\.80)"), ("Q4 2016", 2016, r"bringing the dividend per share for the full year to \$(2\.80)")):
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], pat)
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "annual": ps(float(m.group(1)), pr["published"]),
                      "note": f"the two dividends for {y}{' per ordinary share' if pr['published'] >= SPLIT else ''}: '{m.group(0)}' ({q} release)"})
INTERIM = [{"published": next(p for p in PRINTS if p["quarter"] == q)["published"],
            "first_interim": ps(float(find(PP[q], r"first interim dividend (?:of|per share of) \$(0\.90)").group(1)), next(p for p in PRINTS if p["quarter"] == q)["published"])}
           for q in ("Q2 2014", "Q2 2015", "Q2 2016", "Q2 2017")]

# ═══ 5. Source ids in order of publication, and the extended sheet: the base unchanged, the 2014-2017 facts appended ═════════════════
order = sorted(SOURCES, key=lambda k: (SOURCES[k]["published"], k))
IDS = {k: f"AZ{LAST + 1 + i}" for i, k in enumerate(order)}
assert len(IDS) == 21 and all(v["published"] <= CUT for v in SOURCES.values())
SOURCES = {IDS[k]: SOURCES[k] for k in order}
rid = lambda s: IDS.get(s, s)
for x in PRINTS + GUIDES + DIVIDENDS + SPLITS:
    x["source"] = rid(x["source"])
for p in PRINTS:
    p["release_time"] = p["release_time"].replace("{sid}", p["source"])
for v in VINTAGES:
    v["sources"] = sorted((rid(s) for s in v["sources"]), key=lambda s: int(s[2:]))
    for k in ("eps_sources", "shares_sources"):
        v[k] = {y: rid(s) for y, s in v[k].items()}
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SOURCES}
for k, new_ in zip(LISTS, (VINTAGES, PRINTS, GUIDES, DIVIDENDS, INTERIM, SPLITS)):
    F[k] = F[k] + new_
F["price_basis_2015"] = ("From 2015-07-27 one ADS represents half an ordinary share (the 'splits' record). Facts published before that day are per ordinary share, one ADS "
                         "then; facts published from that day are stored per ADS: half the per-ordinary-share figure the filing prints, and share counts doubled. Prices are as traded.")
DOC = ("2014-2017 (gen_azn_2014.py, appended to the 2008-2013 sheet, every earlier fact unchanged): the FY2013-FY2016 20-Fs, the sixteen results releases of Q4 2013 "
       "to Q3 2017 and the confirmation of the ADS ratio change. EPS stays IFRS diluted as reported; Core EPS is shown only. Revenue is the income statement's headline line: "
       "sales to Q4 2014, total revenue (with externalisation revenue) from Q1 2015.")
F = {**{k: F[k] for k in ("_doc", "_doc_2010_2013")}, "_doc_2014_2017": DOC, **{k: v for k, v in F.items() if k not in ("_doc", "_doc_2010_2013")}}
for k in BASE0:
    if k == "sources":
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_azn_2014.json"), "w", encoding="utf-8") as fh:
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
