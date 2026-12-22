#!/usr/bin/env python3
"""
Extend retro/facts/AZN.json (AstraZeneca PLC, AZN: NYSE to 2020-09-24, then Nasdaq; CIK 901832) with 2018-2021: the facts public from
2018-01-01 to 2021-12-31, from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/azn/gen_azn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/azn/gen_azn_2010.py FILINGS_DIR       # + 2010-2013
    python3 -I retro/generators/azn/gen_azn_2014.py FILINGS_DIR       # + 2014-2017, the base here
    python3 -I retro/generators/azn/gen_azn_2018.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_azn_2018.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 901832 DIR
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2018-01-01 --to 2021-12-31 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (AZ1-AZ59), vintage, print, guide, dividend, the split record and the rule-T block are asserted unchanged; this script
only appends (AZ60-AZ80, numbered in order of publication, and the 'listings' record of the move to Nasdaq). Every raw figure is read from
its own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing. Results releases count
from their own day (07:00 London time), the 20-Fs from EDGAR's acceptance time. The annual reports of these years convert to one line of
text per page, so their rows are read by label and figures from that line.

Share basis: two ADSs represent one ordinary share, and AstraZeneca publishes per ordinary share. Every per-share fact is stored per ADS,
half the published figure, with share counts in ADS equivalents (twice the ordinary shares).
--check compares the output with the committed sheet, cut back to the 2008-2017 base first.

Later ranges extend this file the same way (a gen_azn_2022.py appending to it).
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
FROM, CUT, LAST = "2018-01-01", "2021-12-31", 59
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
if CHECK:      # the committed sheet holds the later facts: cut it back to the 2008-2017 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST},
            **{k: [x for x in BASE[k] if x["published"] < FROM] for k in LISTS}}
    BASE.pop("_doc_2018_2021", None)
    BASE.pop("listings", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < FROM for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"AZ{i}" for i in range(1, LAST + 1)], "the 2008-2017 base holds AZ1-AZ59"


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
    """One cell as a number (None for a dash); '$', '%', '+', zero-width spaces and thousands commas dropped, parentheses negative."""
    c = re.sub(r"[$%,+\s*\u200b]", "", c)
    if c in ("-", "—", "–", ""):
        return None
    return -float(c.strip("()")) if c.startswith("(") else float(c)


def cells(line):
    return [tok(c) for c in line.replace("\u200b", "").split("|")[1:]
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

num = lambda s: tok(s)
N = r"(\(?[\d,]+\)?|–)"                                     # one figure of a page line

# ═══ 1. The move of the ADS listing to Nasdaq (display only; the ratio stays two to one) ═════════════════════════════════════════
LIST_ACC = "0001654954-20-009961"
pub, filed = dated(LIST_ACC)
pr_ = path(LIST_ACC, "6-K__*.rows.txt")
LQ = find(pr_, r"AstraZeneca ADRs and US-listed debt securities are expected to commence trading on Nasdaq from Friday 25 September 2020\.").group(0)
find(pr_, r"The ADR ratio is 2:1, meaning two ADRs represent one ordinary share\.")
assert pub == "2020-09-10" and "before the open" in filed and "2020-09-25" in DAYS
SOURCES["LIST"] = {"published": pub, "filed": filed, "title": "AstraZeneca to list US ADR equity and all US debt securities on Nasdaq (10 September 2020)",
                   "url": url_for(LIST_ACC, os.path.basename(pr_).split("__", 1)[1].replace(".rows.txt", ".htm")),
                   "supports": "the ADSs trade on Nasdaq from 25 September 2020 under the same symbol; two ADSs to one ordinary share"}
LISTINGS = [{"exchange": "Nasdaq", "effective": "2020-09-25", "published": pub, "source": "LIST", "quote": LQ, "note": "display only"}]

# ═══ 2. The annual reports: FY2017-FY2020 20-Fs (the annual report as Exhibit 15.1) ═══════════════════════════════════════════════
ANNUAL = {2017: ("A17", "0001104659-18-015257"), 2018: ("A18", "0001104659-19-012881"),
          2019: ("A19", "0001104659-20-028557"), 2020: ("A20", "0001104659-21-022456")}
PA, PC, AID = {}, {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], PC[fy], AID[fy] = path(acc, "EX-15.1__*.rows.txt"), path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert SPLIT < pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"AstraZeneca FY{fy} 20-F (annual report as an exhibit)",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": "Group Financial Record, income and cash flow statements, balance sheet, sales by therapy area and in the US, "
                                "earnings per share note, risk factors, dividends"}
    find(PC[fy], r"American Depositary Shares, each representing one half of an Ordinary Share of 25¢ each \| (?:AZN \| )?The "
                 + ("Nasdaq Stock Market LLC" if fy == 2020 else "New York Stock Exchange"))
    # 'cyclical' appears once in a while about the world economy (FY2017), never about the company's own business
    assert not re.search(r"cyclical(?! (?:economic )?upswing)", text(PA[fy]).lower())


def nums(fy, pat, n):
    """The n figures after the first match of the label pat in the annual report."""
    m = find(PA[fy], pat + " " + " ".join([N] * n))
    return [num(x) for x in m.groups()[-n:]]


def record(fy):
    """The Group Financial Record page: {label: {year: value}} of the five years to fy; total revenue is product sales plus externalisation
    (from FY2019 'Collaboration') revenue."""
    page = next(l for l in text(PA[fy]).split("\n") if l.startswith("Group Financial Record "))
    ys, out = range(fy - 4, fy + 1), {}
    want = {"sales": "Product Sales", "ext": "Externalisation Revenue" if fy < 2019 else "Collaboration Revenue", "cos": "Cost of sales",
            "pre": "Profit before tax", "tax": "Taxation", "net": "Profit for the period"}
    for k, lab in want.items():
        m = re.search(rf"{lab} " + " ".join([N] * 5), page)
        out[k] = dict(zip(ys, (num(x) for x in m.groups())))
        quote(PA[fy], m.group(0))
    m = re.search(r"Diluted earnings per \$0\.25 Ordinary Share " + " ".join([r"\$(\d+\.\d+)"] * 5) + r" Dividends " + " ".join([r"\$(\d+\.\d+)"] * 5), page)
    quote(PA[fy], m.group(0))
    v = [float(x) for x in m.groups()]
    out["dil"], out["dps"] = dict(zip(ys, v[:5])), dict(zip(ys, v[5:]))
    out["rev"] = {y: out["sales"][y] + out["ext"][y] for y in ys}
    for y in ys:
        assert abs(out["pre"][y] + out["tax"][y] - out["net"][y]) < 1.5, (fy, y)
    return out


REC = {fy: record(fy) for fy in ANNUAL}
V16 = BASE["history_vintages"][-1]
assert V16["fy_label"] == "FY16" and V16["published"] >= SPLIT
# no record of the range restates an earlier year: the new revenue and financial-instrument standards of 2018 and leases of 2019 enter through
# opening balances, and the interest moved out of the tax charge in Q4 2017 changes no comparative
for y in range(2013, 2017):
    assert (REC[2017]["dil"][y] / 2, round(REC[2017]["rev"][y] / 1000, 3)) == (V16["eps_normalized"][str(y)], V16["revenue_usd_b"][str(y)]), y
for a in (2017, 2018, 2019):
    for k in REC[a]:
        for y in set(REC[a][k]) & set(REC[a + 1][k]):
            assert REC[a][k][y] == REC[a + 1][k][y], (k, y)
assert {y: REC[2020]["dil"][y] for y in range(2017, 2021)} == {2017: 2.37, 2018: 1.70, 2019: 1.03, 2020: 2.44}
SH = {}
for fy in ANNUAL:
    m = find(PA[fy], r"Diluted weighted average number of Ordinary Shares in issue \(millions\) " + " ".join([r"(\d,\d{3})"] * 3) + r" The earnings figures")
    SH[fy] = dict(zip((fy, fy - 1, fy - 2), (num(x) for x in m.groups())))
for y in (2015, 2016):
    assert SH[2017][y] * 2 == V16["diluted_shares_m"][str(y)]
for a in (2018, 2019, 2020):
    assert all(SH[a][y] == SH[a - 1][y] for y in set(SH[a]) & set(SH[a - 1]))

# The one-off test, as frozen for 2013-2016 (gen_azn_2014.py): listed one-off items larger than the year's income, so EPS as reported is under
# half the EPS without them, and its mirror for benefits. Restructuring and amortization recur. The listed one-offs are the intangible
# impairments, the diabetes alliance's costs other than amortization, and the 'Other' column (legal provisions and other), after tax, per
# basic share, from the year's own reconciliation of reported to Core results; the split of a column follows its pre-tax amounts.
BRIDGE, ONEOFF, IMPAIR, DIAB = {}, {}, {}, {}
E = r"(\(?\d+\.\d+\)?)"
for fy in ANNUAL:
    m = find(PA[fy], rf"Basic earnings per share \(\$\) {E} {E} {E} {E} {E} {E}(?= )(?! \(?\d+\.\d)")
    c = BRIDGE[fy] = [num(x) for x in m.groups()]
    assert abs(sum(c[:-1]) - c[-1]) < 0.025 and abs(c[0] - REC[fy]["dil"][fy]) < 0.015, (fy, c)
    op = find(PA[fy], r"Operating profit " + " ".join([N] * 6) + r" (?=\(?\d+\)? )(?!\d+\.\d)")
    o = [num(x) for x in op.groups()]
    assert abs(sum(o[:5]) - o[5]) < 1.5, (fy, o)
    IMPAIR[fy] = float(find(PA[fy], r"Intangible impairment charges of \$([\d,]+) million").group(1).replace(",", ""))
    d = find(PA[fy], r"Costs associated with our acquisition of BMS’s share of our Global Diabetes Alliance in February 2014 amounting to \$([\d,]+) million[^>]*?"
                     r"(?:\$([\d,]+) million of amortisation|amortisation charges of \$([\d,]+) million)")
    DIAB[fy] = (num(d.group(1)), num(d.group(2) or d.group(3)))
    ONEOFF[fy] = round(c[2] * IMPAIR[fy] / o[2] + c[3] * (DIAB[fy][0] - DIAB[fy][1]) / DIAB[fy][0] + c[4], 2)
TAX17 = num(find(PA[2017], r"a one-off adjustment of \$(617) million reflecting adjustments to deferred tax in line with the recently reduced US federal income tax rate").group(1))
assert {fy: v > BRIDGE[fy][0] for fy, v in ONEOFF.items()} == {2017: False, 2018: False, 2019: True, 2020: False}, ONEOFF
assert TAX17 / SH[2017][2017] < 2.37 - TAX17 / SH[2017][2017]                      # the mirror test, on the largest benefit alone
OTH19 = num(find(PA[2019], r"Other charges which include net legal provisions amounted to \$(1,002) million \(2018: credit of \$489 million\)").group(1))
FVC19 = find(PA[2019], r"including a fair value credit of \$516 million, amortisation charges of \$390 million and discount unwind in Sweden and the US of \$287 million").group(0)
assert (IMPAIR[2019], DIAB[2019], ONEOFF[2019]) == (1031.0, (161.0, 390.0), 1.16)
assert IMPAIR[2019] + OTH19 + DIAB[2019][0] - DIAB[2019][1] > REC[2019]["pre"][2019]             # before tax as well: $1,804M against $1,548M
EXC19 = {fy: ("a distorted year (the AAPL FY2002 test): the one-offs the FY2019 20-F lists (intangible impairments of $1,031 million, 'Other' charges, legal provisions "
              "among them, of $1,002 million, and a net credit of $229 million on the diabetes alliance other than amortization) come to about $1.16 an ordinary share after tax "
              "against the $1.03 reported, and no published EPS excludes them alone") for fy in (2019, 2020)}


def us_market(fy):
    m = find(PA[fy], rf"In {fy}, Product Sales in the US (?:increased|decreased) by \d+% to \$([\d,]+) million \({fy - 1}: \$([\d,]+) million\)")
    return tuple(num(x) for x in m.groups())


assert us_market(2017)[1] == 7365.0 and all(us_market(y + 1)[1] == us_market(y)[0] for y in (2017, 2018, 2019))
G2 = r" (\d,\d{3}) \(?\d+\)? \(?\d+\)? (\d,\d{3}) "                          # this year, its two growth rates, last year
CV = "Cardiovascular, Renal & Metabolism"
AREAS = {2017: [("Oncology", "Oncology" + G2), ("Cardiovascular & Metabolic Diseases", "Cardiovascular & Metabolic Diseases" + G2), ("Respiratory", "Respiratory" + G2),
                ("Other Disease Areas", "Other Disease Areas" + G2)],
         2018: [("Oncology", "Oncology" + G2), (CV, CV + G2), ("Respiratory", "Respiratory" + G2), ("Other Disease Areas", "Other Disease Areas" + G2)],
         2020: [("Oncology", r"Oncology Product Sales \$([\d,]+)m \d+% of total 2019: \$([\d,]+)m"), (CV, r"\$(7,096)m \d+% of total 2019: \$([\d,]+)m"),
                ("Respiratory & Immunology", r"\$(5,357)m \d+% of total 2019: \$([\d,]+)m"),
                ("Other medicines and COVID-19", r"Other Medicines and COVID-19 Product Sales \$([\d,]+)m \d+% of total 2019: \$([\d,]+)m")]}
AREAS[2019] = AREAS[2018]
find(PA[2020], r"CVRM increased by 3% \(5% at CER\) to \$7,096 million\. R&I declined by 1% \(stable at CER\) to \$5,357 million")


def therapy(fy):
    out = []
    for name, pat in AREAS[fy]:
        m = find(PA[fy], pat)
        out.append((name, num(m.group(1)), num(m.group(2))))
    assert abs(sum(v for _, v, _ in out) - REC[fy]["sales"][fy]) < 1.5 and abs(sum(v for _, _, v in out) - REC[fy]["sales"][fy - 1]) < 1.5, (fy, out)
    return out


WHY = r"As well as facing generic competition upon expiry or loss of IP rights, we also face the risk that generic drug manufacturers seek to market generic versions of our products prior to expiries of our patents and/or the Regulatory Exclusivity periods\."
RISK = (r"The risk of competition from generics following loss of patent protection or patent expiry of one of our products, or an ‘at risk’ launch by a competitor, or the launch "
        r"of a competitive product in the same class as one of our products, with potential adverse effects on sales volumes and prices\.")
RETURN = {2017: r"Net cash distributions to shareholders were \$3,476 million \(2016: \$3,514 million\), including dividends of \$3,519 million \(2016: \$3,561 million\)\.",
          2018: r"Net cash distributions to shareholders were \$3,450 million \(2017: \$3,476 million\), including dividends of \$3,484 million \(2017: \$3,519 million\)\.",
          2019: r"Net cash distributions to shareholders were \$67 million \(2018: \$3,450 million\), including proceeds from the issue of Share capital of \$3,525 million",
          2020: r"Net cash distributions to shareholders were \$3,542 million \(2019: \$67 million\), including the proceeds from the exercise of share options of \$30 million \(2019: \$32 million\) less dividends paid of \$3,572 million \(2019: \$3,592 million\)\."}
SELF = {2017: r"a global, science-led biopharmaceutical business", 2018: r"a global, science-led pharmaceutical business",
        2019: r"a global, science-led, patient-focused pharmaceutical company", 2020: r"a global, science-led, patient-focused pharmaceutical company"}
# each live theme's scope and what the 20-F says that touches it: words no document of the filing contains, or the company's own use, quoted
SCOPE = {"CLOUD": "on-premise hardware, storage, legacy databases and data-center outsourcing", "ECOMMERCE": "physical retail, malls, grocery and distribution",
         "STREAMING": "linear TV networks and pay-TV bundles", "ENERGY_TRANSITION": "oil, gas and coal reserves and refining",
         "EV": "ICE powertrains, auto parts suppliers and fuel retail", "CRYPTO": "payments networks, banks, exchanges and remittance"}
ABSENT = {"ECOMMERCE": ("e-commerce", "ecommerce", "amazon"), "STREAMING": ("streaming", "cord-cutting"), "CRYPTO": ("crypto", "bitcoin", "blockchain", "digital currency")}
CLOUD_USE = {2017: r"software engineering and cloud technology", 2018: r"The size and complexity of our IT systems and cloud utilisation"}
CLOUD_USE[2019] = CLOUD_USE[2020] = CLOUD_USE[2018]
FUEL_USE = {2017: r"pursuing lower-carbon alternatives to fossil fuels", 2018: r"pursuing lower-carbon alternatives to fossil fuels",
            2020: r"duties on fossil fuels associated with our fleet will increase over the next decade"}
EV_USE = {2019: r"100% electric vehicle fleet five years ahead of schedule", 2020: r"switch to a 100% electric vehicle fleet five years ahead of schedule"}


def theme_reads(fy):
    """The scope reading of every theme that is live while this vintage is in force, on that 20-F's own words (EV, live 2020-01-01, from the FY2018
    one; CRYPTO, live 2020-10-21, from the FY2019 one)."""
    docs = [text(p).lower() for p in glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))]
    absent = lambda ws: all(not re.search(rf"(?<![a-z]){re.escape(w)}", d) for w in ws for d in docs)
    q, out = find(PA[fy], SELF[fy]).group(0), {}
    for k, scope in SCOPE.items():
        if (k == "EV" and fy < 2018) or (k == "CRYPTO" and fy < 2019):          # not live while this vintage is in force
            continue
        if k in ABSENT:
            assert absent(ABSENT[k]), (fy, k)
            says = f"does not contain the word '{ABSENT[k][0]}'"
        elif k == "CLOUD":
            says = f"speaks of the cloud only as a tool it uses itself ('{find(PA[fy], CLOUD_USE[fy]).group(0)}')"
        elif k == "ENERGY_TRANSITION":
            if fy == 2019:
                assert absent(("fossil",))
                says = "does not contain the word 'fossil'"
            else:
                says = f"speaks of fossil fuels only as its own energy use ('{find(PA[fy], FUEL_USE[fy]).group(0)}')"
        elif fy == 2018:
            assert absent(("electric vehicle", "electric car"))
            says = "does not contain the words 'electric vehicle'"
        else:
            says = f"speaks of electric vehicles only as its own fleet ('{find(PA[fy], EV_USE[fy]).group(0)}')"
        out[k] = {"in_scope": False, "acknowledged": False,
                  "reading": f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company calls itself '{q}', {says}"}
    return out


CUTAT = V16["normalization"].index(". From 2007 the company's Core EPS")
NORM0, CORE_WHY = V16["normalization"][:CUTAT], V16["normalization"][CUTAT:]
TAX_WHY = "; 2017 holds a one-off deferred tax benefit of $617 million from the lower US rate, small against the year's $2.37, so it is not a distorted year"
credit = lambda t: f"a credit of ${-t:,.0f}M," if t < 0 else f"${t:,.0f}M"


def vintage(fy):
    first, pub = fy - 9, SOURCES[AID[fy]]["published"]
    eps, stat, rev, src, sh, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        k = str(y)
        fs = [f for f in REC if f <= fy and y in REC[f]["rev"]]
        if fs:
            f = max(fs)
            stat[k], rev[k], src[k] = ps(REC[f]["dil"][y], pub), round(REC[f]["rev"][y] / 1000, 3), AID[f]
        else:                                               # older than every record of this range: the FY2016 vintage's figure and source
            stat[k], rev[k], src[k] = V16["eps_normalized"][k], V16["revenue_usd_b"][k], V16["eps_sources"][k]
        gs = [g for g in SH if g <= fy and y in SH[g]]
        sh[k], shsrc[k] = (SH[max(gs)][y] * 2, AID[max(gs)]) if gs else (V16["diluted_shares_m"][k], V16["shares_sources"][k])
        if not (y == 2019 and fy in EXC19):
            eps[k] = stat[k]
    rec, f2 = REC[fy], f"FY{fy % 100:02d}"
    revn, sales, cos, pre, tax = rec["rev"][fy], rec["sales"][fy], -rec["cos"][fy], rec["pre"][fy], -rec["tax"][fy]
    us, us0 = us_market(fy)
    ocf, capex = nums(fy, r"Net cash inflow from operating activities1?", 3)[0], nums(fy, r"Purchase of property, plant and equipment", 3)[0]
    cash = nums(fy, r"Cash and cash equivalents 1[67]", 3)[0]
    rm = find(PA[fy], RETURN[fy])
    assert rec["dps"][fy] == 2.80
    out = {
        "published": pub, "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s: (s in SOURCES, s if s in SOURCES else int(s[2:]))),
        "company": "AstraZeneca PLC", "exchange": "Nasdaq" if fy == 2020 else "NYSE", "fy_label": f2, "business_line": V16["business_line"],
        "eps_statutory": stat, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": V16["revenue_label"] if fy < 2019 else
                         ("sales; " if first < 2011 else "") + "total revenue (product sales and collaboration revenue, called externalisation revenue to 2018)" + (" from 2011" if first < 2011 else ""),
        "diluted_shares_m": sh, "shares_sources": shsrc, "shares_note": V16["shares_note"], "pe_window_start": "1999-04-06",
        "normalization": NORM0 + TAX_WHY + (f"; 2019 is excluded: {EXC19[fy]}" if fy in EXC19 else "") + CORE_WHY,
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / revn * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} profit before tax ${pre:,.0f}M / total revenue ${revn:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2), "prev_fy_sales_growth": pct(revn, rec["rev"][fy - 1]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(sales - us, rec["sales"][fy - 1] - us0),
        "tax_rate": round(tax / pre, 4), "tax_note": f"{f2} taxation {credit(tax)} / profit before tax ${pre:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash inflow from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": ps(2.80, pub), "dividend_note": f"the two dividends for {fy}, $2.80 in all per ordinary share (FY{fy} 20-F)",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": sorted(([n, round(a / 1000, 3), pct(a, b)] for n, a, b in therapy(fy)), key=lambda g: -g[1]),
        "groups_basis": f"{f2} product sales by therapy area (FY{fy} 20-F)",
        "why": "; ".join(f"'{find(PA[fy], w).group(0)}' (FY{fy} 20-F)" for w in (WHY, RISK)),
        "theme_reads": theme_reads(fy),
    }
    if fy in EXC19:
        out["eps_excluded"] = {"2019": EXC19[fy]}
    return out


# ═══ 3. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
B_, C_ = "0001654954-", "0001104659-"
REL = [("Q4 2017", B_ + "18-001029", "2018-02-02"), ("Q1 2018", B_ + "18-005620", "2018-05-18"), ("Q2 2018", C_ + "18-047274", "2018-07-26"),
       ("Q3 2018", B_ + "18-012172", "2018-11-08"), ("Q4 2018", B_ + "19-001546", "2019-02-14"), ("Q1 2019", B_ + "19-004837", "2019-04-26"),
       ("Q2 2019", C_ + "19-041809", "2019-07-25"), ("Q3 2019", B_ + "19-011972", "2019-10-24"), ("Q4 2019", B_ + "20-001577", "2020-02-14"),
       ("Q1 2020", B_ + "20-004573", "2020-04-29"), ("Q2 2020", B_ + "20-008163", "2020-07-30"), ("Q3 2020", B_ + "20-011868", "2020-11-05"),
       ("Q4 2020", B_ + "21-001465", "2021-02-11"), ("Q1 2021", B_ + "21-004839", "2021-04-30"), ("Q2 2021", C_ + "21-097781", "2021-07-29"),
       ("Q3 2021", B_ + "21-012039", "2021-11-12")]
QEND = {"1": "31 March", "2": "30 June", "3": "30 September", "4": "31 December"}
PBT = r"(?:\(?Loss\)?/)?Profit before tax"
DEPS = r"Diluted (?:earnings|\(loss\)/earnings) per .*"
SHR = r"Diluted weighted average number of Ordinary Shares in issue \(millions\)(?:\[\d+\])?"


def block(p, head):
    """The first statement headed head whose first row is total revenue or product sales in two columns: {label: [this year, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if not l.startswith(head):
            continue
        nxt = next((x for x in lines[j + 1:j + 4] if label(x).lower() in ("product sales", "total revenue")), "")
        if len(cells(nxt)) == 2:
            out = {}
            for x in lines[j + 1:j + 62]:
                if x.startswith(("For the ", "Table ")):
                    break
                if "|" in x and len(cells(x)) == 2:
                    out.setdefault(label(x), (cells(x), x))
            return {k: v for k, (v, x) in out.items() if quote(p, x)}, l
    sys.exit(f"{p}: no block {head}")


g = lambda pat, b: next(v for k, v in b.items() if re.fullmatch(pat, k, re.I))
near = lambda a, b: abs(a - b) <= 0.51                       # a published whole percentage against the computed one


def geo(p, s, s0):
    """US product sales of the period whose product sales are s: (US, its growth), (total growth, total growth at constant rates). To 2019 the
    regional table is of product sales; from Q1 2020 it is of total revenue, so the product sales table of the notes is read: World, Emerging
    Markets, US, Europe and Established RoW, with the US growth given once."""
    lines = text(p).split("\n")
    z = lambda v: v or 0.0
    for j, l in enumerate(lines):
        c = cells(l)
        if label(l) == "Total Product Sales" and len(c) in (13, 14) and c[0] == s and near(z(c[1]), (s / s0 - 1) * 100):
            quote(p, l)
            assert abs(c[3] + c[6] + c[8] + c[11] - s) < 2.5 and any("| US |" in x.replace(" \u200b |", "") for x in lines[max(0, j - 60):j]), (p, l)
            return (c[6], z(c[7])), (z(c[1]), z(c[2]))
    for j, l in enumerate(lines):
        c = cells(l)
        if label(l) in ("Total", "TOTAL", "Total Product Sales") and len(c) in (4, 7, 8) and s in c:
            o = max(k for k, v in enumerate(c) if v == s)
            size = {4: 4, 7: 4 if o == 0 else 3, 8: 4}[len(c)]
            i = max((i for i in range(max(0, j - 12), j) if label(lines[i]) == "US" and len(cells(lines[i])) == len(c)), default=None)
            if i is None or (o, len(c)) not in ((0, 4), (0, 7), (4, 7), (0, 8), (4, 8)):
                continue
            u, e = cells(lines[i]), o + size
            assert near(z(c[e - 2]), (s / s0 - 1) * 100), (p, l)
            quote(p, lines[i]), quote(p, l)
            return (u[o], z(u[e - 2])), (z(c[e - 2]), z(c[e - 1]))
    sys.exit(f"{p}: no regional product sales for {s}")


def total_rev(p, s, s0):
    """The financial summary's Total Revenue row: (actual %, CER %) of the period whose total revenue is s."""
    for l in text(p).split("\n"):
        c = cells(l)
        if label(l) == "Total Revenue" and len(c) == 4 and c[:2] == [s, 100.0]:             # Q1 2021 gives the row with its share, 100%
            c = [c[0], *c[2:]]
        if label(l) == "Total Revenue" and len(c) in (3, 6) and s in c[::3]:
            o = c.index(s)
            v = [x or 0.0 for x in c[o + 1:o + 3]]
            assert near(v[0], (s / s0 - 1) * 100), (p, l, s0)
            quote(p, l)
            return v
    sys.exit(f"{p}: no Total Revenue row for {s}")


def core_eps(p):
    """The summary's Core EPS of the quarter."""
    for l in text(p).split("\n"):
        c = cells(l)
        if re.fullmatch(r"Core\d* EPS", label(l)) and len(c) in (3, 6):
            quote(p, l)
            return c[0] if len(c) == 3 else c[3]
    sys.exit(f"{p}: no Core EPS row")


PREV = {p["quarter"]: {"rev": p["raw"]["rev_m"], "sales": p["raw"]["ps_m"], "cos": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "us": p["raw"]["us_m"], "eps": p["eps_q"] * 2}
        for p in BASE["prints"] if p["published"] >= "2017-01-01"}
PREV["Q4 2016"]["eps"] = round(PREV["Q4 2016"]["eps"], 2)
USFY = {2016: us_market(2017)[1]}
PRINTS, PP = [], {}
part = lambda d: "early" if d <= 10 else "mid" if d <= 20 else "late"
for q, acc, day in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    long = f"{d.day} {d.strftime('%B %Y')}"
    assert day in DAYS and d.strftime("%A") == ("Friday" if day in ("2018-02-02", "2018-05-18", "2019-04-26", "2020-02-14", "2021-04-30", "2021-11-12") else
                                                "Wednesday" if day == "2020-04-29" else "Thursday")
    t = dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.date().isoformat() == day
    SOURCES[q] = {"published": day, "filed": f"released {day} at 07:00 London time, before the New York open (the release's own heading, '{find(p, long + ' 0?7:00').group(0)}'); "
                                             f"its 6-K accepted {dated(acc)[1]}",
                  "title": f"AstraZeneca {q} results release ({long})", "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                  "supports": f"{q} sales, US sales, cost of sales, profit before tax, earnings per share, growth at constant exchange rates, guidance"}
    # the next release's own date, as this release announces it
    nd = find(p, r"intends to publish its [a-z -]+ results on (?:(?:Thursday|Friday),? )?(\d+) (\w+) (\d{4})")
    nq = f"Q{int(qn) % 4 + 1} {fy + (qn == '4')}"
    nxt = f"{nq} print ({part(int(nd.group(1)))} {nd.group(2)})"
    i = [r[0] for r in REL].index(q)
    if i + 1 < len(REL):
        assert f"{nd.group(1)} {nd.group(2)} {nd.group(3)}" == "{0.day} {0:%B} {0.year}".format(dt.date.fromisoformat(REL[i + 1][2])), q
    ext = "externalisation" if fy < 2019 else "collaboration"

    def period(head, us_prior):
        b, hd = block(p, head)
        s, s0 = g("Product sales", b)
        (c, c0), (t, t0) = [-x for x in g("Cost of sales", b)], g(PBT, b)
        r, r0 = g("Total revenue", b)
        e_, e0_ = g("(Externalisation|Collaboration) revenue", b)
        assert (s + e_, s0 + e0_) == (r, r0)
        (u, ug), (ga_, gc) = geo(p, s, s0)
        assert near(ug, (u / us_prior - 1) * 100), (q, u, us_prior, ug)
        ra, rc = total_rev(p, r, r0)
        return dict(s=s, s0=s0, c=c, c0=c0, t=t, t0=t0, r=r, r0=r0, u=u, u0=us_prior, a=ra, cer=rc, sc=gc, e=g(DEPS, b), sh=g(SHR, b)[0], x=[-v for v in g("Taxation", b)], hd=hd)

    was = PREV[f"{q[:2]} {fy - 1}"]
    z = period(f"For the quarter ended {QEND[qn]}", was["us"])
    now = {"rev": z["r0"], "sales": z["s0"], "cos": z["c0"], "pretax": z["t0"], "eps": z["e"][1]}
    diff = {k: (was[k], v) for k, v in now.items() if abs(was[k] - v) > 1e-9}
    assert not diff, (q, diff)                              # every year-ago column equals the year-ago release's own
    PREV[q] = {"rev": z["r"], "sales": z["s"], "cos": z["c"], "pretax": z["t"], "us": z["u"], "eps": z["e"][0]}
    core = core_eps(p)
    gm, gm0, pm, pm0 = (z["s"] - z["c"]) / z["s"] * 100, (z["s0"] - z["c0"]) / z["s0"] * 100, z["t"] / z["r"] * 100, z["t0"] / z["r0"] * 100
    dl = next(l for l in text(p).split("\n") if label(l) == "Dividends paid" and len(cells(l)) == 2)
    dv = cells(quote(p, dl))
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": q, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"released before the open: 07:00 London time on {day} ({{sid}})",
          "raw": {"rev_m": z["r"], "rev_prior_m": z["r0"], "ps_m": z["s"], "ps_prior_m": z["s0"], "cos_m": z["c"], "cos_prior_m": z["c0"], "pretax_m": z["t"],
                  "pretax_prior_m": z["t0"], "diluted_shares_m": z["sh"] * 2, "us_m": z["u"], "us_prior_m": z["u0"], "intl_m": z["s"] - z["u"],
                  "intl_prior_m": z["s0"] - z["u0"]},
          "sales_b": round(z["r"] / 1000, 3), "sales_pct": pct(z["r"], z["r0"]), "us_pct": pct(z["u"], z["u0"]), "intl_pct": pct(z["s"] - z["u"], z["s0"] - z["u0"]),
          "geo_note": (f"US product sales ${z['u']:,.0f}M against ${z['u0']:,.0f}M, the rest of the world (the total less the US) ${z['s'] - z['u']:,.0f}M against "
                       f"${z['s0'] - z['u0']:,.0f}M (as reported in dollars; the release's product sales by region)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": ps(z["e"][0], day), "eps_q_prior": ps(z["e"][1], day), "diluted_shares_m": z["sh"] * 2, "lc_pct": z["cer"],
          "lc_note": f"total revenue: {z['cer']:+.0f}% at constant exchange rates, {z['a']:+.0f}% actual; product sales alone {z['sc']:+.0f}%",
          "cash_return_text": f"dividends paid ${-dv[0]:,.0f}M in the {'year' if qn == '4' else 'year to date' if qn != '1' else 'quarter'}, against ${-dv[1]:,.0f}M ({q} release, cash flow statement)",
          "next_print": nxt,
          "eps_note": f"diluted EPS {money(z['e'][0])} against {money(z['e'][1])} per ordinary share; the company's Core EPS {money(core)} per ordinary share (shown only)"}
    note = (f"total revenue is product sales ${z['s']:,.0f}M and {ext} revenue ${z['r'] - z['s']:,.0f}M, the income statement's headline from Q1 2015; "
            "the gross margin is on product sales")
    if q == "Q3 2021":
        note += f"; the figures hold Alexion from its purchase ('{find(p, r'including Alexion from 21 July 2021').group(0)}') and the 2020 column does not"
    pr["note"] = note
    if qn == "4":
        y = period("For the year ended 31 December", USFY[fy - 1])
        USFY[fy] = y["u"]
        assert (y["e"][0], y["r"], y["s"], y["c"], y["t"], y["x"][0], y["sh"], y["u"]) == (                # the 20-F repeats the release
            REC[fy]["dil"][fy], REC[fy]["rev"][fy], REC[fy]["sales"][fy], -REC[fy]["cos"][fy], REC[fy]["pre"][fy], -REC[fy]["tax"][fy], SH[fy][fy], us_market(fy)[0]), q
        f2, extra = f"FY{fy % 100:02d}", ""
        if fy == 2019:                                      # the test on the release's own figures: it sizes one impairment, not the year's $1,031 million
            ep = num(find(p, r"full impairment of the Epanova intangible asset of \$(533)m, recorded in Reported R&D Expense in FY 2019").group(1))
            rows = text(p).split("\n")
            op = cells(quote(p, next(l for l in rows if label(l) == "Operating Profit" and len(cells(l)) == 8 and cells(l)[:2] == [2924, 347])))
            fn = cells(quote(p, next(l for l in rows if label(l) == "Net Finance Expense" and len(cells(l)) == 8 and cells(l)[:2] == [-1260, None])))
            rv = cells(quote(p, next(l for l in rows if label(l) == "Revaluations" and cells(l)[0] == -516)))[0]
            un = cells(quote(p, next(l for l in rows if label(l) == "Discount unwind" and cells(l)[0] == 287)))[0]
            tot = ep + op[4] + fn[4] + rv + un
            assert (op[4] + fn[4], tot) == (OTH19, 1306.0) and tot < y["t"] and "1,031" not in "".join(l for l in rows if "mpairment" in l)
            assert ep / op[2] * BRIDGE[2019][2] + BRIDGE[2019][4] < 1.03
            extra = (f"; not a distorted year on the release's own figures: the one-offs it sizes (the ${ep:,.0f}M Epanova impairment, ${op[4] + fn[4]:,.0f}M of other items, legal "
                     f"provisions among them, and a net credit of ${-(rv + un):,.0f}M on the diabetes alliance's contingent consideration) come to ${tot:,.0f}M, below the year's "
                     f"${y['t']:,.0f}M profit before tax; restructuring and amortization recur")
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": ps(y["e"][0], day), "revenue_usd_b": round(y["r"] / 1000, 3), "diluted_shares_m": y["sh"] * 2,
                           "normalization_note": f"{f2} diluted ${y['e'][0]:.2f} per ordinary share from the {q} release{extra}", "pretax_margin": round(y["t"] / y["r"] * 100, 2),
                           "pretax_margin_note": f"{f2} profit before tax ${y['t']:,.0f}M / total revenue ${y['r']:,.0f}M ({q} release)",
                           "gross_margin": round((y["s"] - y["c"]) / y["s"] * 100, 2), "sales_growth": pct(y["r"], y["r0"]), "us_pct": pct(y["u"], y["u0"]),
                           "intl_pct": pct(y["s"] - y["u"], y["s0"] - y["u0"]), "tax_rate": round(y["x"][0] / y["t"], 4),
                           "tax_note": f"{f2} taxation {credit(y['x'][0])} / profit before tax ${y['t']:,.0f}M"}
    PRINTS.append(pr)
VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 4. Guides: Core EPS in numbers for 2018, 2019 and 2021 (shown only), sales only in words ══════════════════════════════════════
LOW1, HI1 = r"Product Sales \| (A low single-digit percentage increase)", r"Product Sales \| (A high single-digit percentage increase)"
C18, C19 = r"Core EPS \| \$(3\.30) to \$(3\.50)", r"Core EPS \| \$(3\.50) to \$(3\.70)"
R19 = r"AstraZeneca reiterates its Core EPS guidance of \$(3\.50) to \$(3\.70) over the full year\."
W20 = r"Total Revenue is expected to increase by a high single-digit to a low double-digit percentage and Core EPS is expected to increase by a mid- to high-teens percentage\."
C21 = r"accompanied by faster growth in Core EPS to \$(4\.75) to \$(5\.00)\."
GUIDE = [  # release, fiscal year, the sales words, the Core EPS range (None: in words)
    ("Q4 2017", 2018, LOW1, C18), ("Q1 2018", 2018, LOW1, C18), ("Q2 2018", 2018, LOW1, C18), ("Q3 2018", 2018, LOW1, C18),
    ("Q4 2018", 2019, HI1, C19), ("Q1 2019", 2019, HI1, C19),
    ("Q2 2019", 2019, r"Product Sales in FY 2019 are now expected to increase by a low double-digit percentage", R19),
    ("Q3 2019", 2019, r"Product Sales are now expected to increase by a low to mid-teens percentage", R19),
    ("Q4 2019", 2020, W20, None), ("Q1 2020", 2020, W20, None), ("Q2 2020", 2020, W20, None), ("Q3 2020", 2020, W20, None),
    ("Q4 2020", 2021, r"Total Revenue is expected to increase by a low-teens percentage", C21), ("Q1 2021", 2021, r"Total Revenue is expected to increase by a low-teens percentage", C21),
    ("Q2 2021", 2021, r"Total revenue is expected to increase by a low-twenties percentage", r"accompanied by a faster growth in Core EPS to \$(5\.05) to \$(5\.40)\."),
    ("Q3 2021", 2021, r"Total revenue excluding the COVID-19 vaccine is expected to grow by a low-twenties percentage, in line with prior guidance\. Including vaccine revenues in Q4 2021, "
                      r"revenue is expected to grow by a mid-to-high twenties percentage\.", r"Growth in Core EPS13 to \$(5\.05) to \$(5\.40), in line with prior guidance\.")]
GUIDES = []
for q, fy, wpat, epat in GUIDE:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], wpat)
    find(PP[q], r"All measures in this section are at CER|provides guidance for FY 2020 at CER|(?:provides|reiterates) guidance for FY 2021 at CER|updating its FY 2021 guidance at CER|"
                r"further details on its FY 2021 guidance at CER")
    w = f"Product Sales: {m.group(1)[0].lower() + m.group(1)[1:]}" if m.groups() else m.group(0)
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release"}
    if epat:
        e = find(PP[q], epat)
        gd.update(eps_adj=[ps(float(x), pr["published"]) for x in e.groups()], adj_quote=e.group(0).replace(" | ", ": ").replace("EPS13", "EPS").rstrip("."), adj_measure="Core EPS")
    extra = ""
    if q == "Q2 2021":
        extra = f"; the guide now holds Alexion ('{find(PP[q], r'to include the contribution from Alexion and reflect the increase in weighted average number of shares outstanding to 1,418 million').group(0)}')"
    elif q in ("Q4 2020", "Q1 2021"):
        extra = f"; it leaves out the vaccine and Alexion ('{find(PP[q], r'the guidance excludes the proposed acquisition').group(0)}')"
    gd["note"] = f"sales at constant exchange rates in words: '{w}' ({q} release){extra}"
    GUIDES.append(gd)
DIVIDENDS = []
for q, y, pat in (("Q4 2017", 2017, r"bringing the dividend per share for the full year to \$(2\.80)"), ("Q4 2018", 2018, r"taking the unchanged full-year dividend per share to \$(2\.80)"),
                  ("Q4 2019", 2019, r"taking the unchanged full-year dividend per share to \$(2\.80)"), ("Q4 2020", 2020, r"keeping the unchanged full-year dividend per share at \$(2\.80)")):
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], pat)
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "annual": ps(float(m.group(1)), pr["published"]),
                      "note": f"the two dividends for {y} per ordinary share: '{m.group(0)}' ({q} release)"})
INTERIM = [{"published": next(p for p in PRINTS if p["quarter"] == q)["published"],
            "first_interim": ps(float(find(PP[q], r"unchanged first interim dividend of \$(0\.90)").group(1)), SPLIT)} for q in ("Q2 2018", "Q2 2019", "Q2 2020", "Q2 2021")]

# ═══ 5. Source ids in order of publication, and the extended sheet: the base unchanged, the 2018-2021 facts appended ═════════════════
order = sorted(SOURCES, key=lambda k: (SOURCES[k]["published"], k))
IDS = {k: f"AZ{LAST + 1 + i}" for i, k in enumerate(order)}
assert len(IDS) == 21 and all(v["published"] <= CUT for v in SOURCES.values())
SOURCES = {IDS[k]: SOURCES[k] for k in order}
rid = lambda s: IDS.get(s, s)
for x in PRINTS + GUIDES + DIVIDENDS + LISTINGS:
    x["source"] = rid(x["source"])
for p in PRINTS:
    p["release_time"] = p["release_time"].replace("{sid}", p["source"])
for v in VINTAGES:
    v["sources"] = sorted((rid(s) for s in v["sources"]), key=lambda s: int(s[2:]))
    for k in ("eps_sources", "shares_sources"):
        v[k] = {y: rid(s) for y, s in v[k].items()}
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SOURCES}
for k, new_ in zip(LISTS, (VINTAGES, PRINTS, GUIDES, DIVIDENDS, INTERIM, [])):
    F[k] = F[k] + new_
F["listings"] = LISTINGS
DOC = ("2018-2021 (gen_azn_2018.py, appended to the 2008-2017 sheet, every earlier fact unchanged): the FY2017-FY2020 20-Fs, the sixteen results releases of Q4 2017 "
       "to Q3 2021 and the move of the ADS listing to Nasdaq. EPS stays IFRS diluted as reported, stored per ADS; Core EPS is shown only. FY2019 is excluded from the EPS "
       "history from its 20-F on (the distorted-year test on the 20-F's figures); on the Q4 2019 release's own figures the test is not met.")
DOCS = ("_doc", "_doc_2010_2013", "_doc_2014_2017")
F = {**{k: F[k] for k in DOCS}, "_doc_2018_2021": DOC, **{k: v for k, v in F.items() if k not in DOCS}}
for k in BASE0:
    if k == "sources":
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_azn_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AZN.json reproduced byte for byte" if same else "AZN.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings; one-offs per basic share {ONEOFF}")
