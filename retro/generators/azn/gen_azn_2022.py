#!/usr/bin/env python3
"""
Extend retro/facts/AZN.json (AstraZeneca PLC, AZN: Nasdaq to 2026-01-30, the NYSE from 2026-02-02; CIK 901832) with 2022-2026: the facts
public from 2022-01-01 to 2026-12-18, from the company's own 20-Fs and 6-Ks. The last range of the ticker.

    python3 -I retro/generators/azn/gen_azn.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/azn/gen_azn_2010.py FILINGS_DIR       # + 2010-2013
    python3 -I retro/generators/azn/gen_azn_2014.py FILINGS_DIR       # + 2014-2017
    python3 -I retro/generators/azn/gen_azn_2018.py FILINGS_DIR       # + 2018-2021, the base here
    python3 -I retro/generators/azn/gen_azn_2022.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_azn_2022.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 901832 DIR
    python3 retro/tools/edgar.py fetch 901832 DIR --from 2022-01-01 --to 2026-12-19 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (AZ1-AZ80), vintage, print, guide, dividend, split and listing record and the rule-T block are asserted unchanged; this
script only appends (AZ81-AZ107, numbered in order of publication). Every raw figure is read from its own labelled row, every rate is
computed, every quoted sentence is asserted word for word in its own filing. Results releases count from their own day (07:00 London time,
or public before the investor call the release itself dates), the 20-Fs from EDGAR's acceptance time.

Share basis: AstraZeneca publishes per ordinary share. To 2026-02-01 the New York line is an ADS of half an ordinary share, so every per-share
fact published before 2026-02-02 is stored per ADS (halved, share counts doubled). From that day the ordinary share itself trades in New York
(a splits record of ratio 0.5), and the facts are stored as published.
--check compares the output with the committed sheet, cut back to the 2008-2021 base first.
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
FROM, CUT, LAST = "2022-01-01", "2026-12-18", 80
SPLIT, SPLIT2, RATIO = "2015-07-27", "2026-02-02", 2      # two ADSs to one ordinary share between these days
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AZN")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

LISTS = ("history_vintages", "prints", "guides", "dividends", "first_interim_dividends", "splits", "listings")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the later facts: cut it back to the 2008-2021 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST},
            **{k: [x for x in BASE[k] if x["published"] < FROM] for k in LISTS}}
    BASE.pop("_doc_2022_2026", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < FROM for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"AZ{i}" for i in range(1, LAST + 1)], "the 2008-2021 base holds AZ1-AZ80"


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

per_ads = lambda pub: RATIO if SPLIT <= pub < SPLIT2 else 1           # what a per-ordinary-share figure published on that day is divided by
ps = lambda v, pub: round(v / per_ads(pub), 4)
money = lambda v: f"-${-v:.2f}" if v < 0 else f"${v:.2f}"

num = lambda s: tok(s)
N = r"(\(?[\d,]+\)?|–)"                                     # one figure of a page line

# ═══ 1. The end of the ADS programme: the ordinary share trades on the NYSE from 2026-02-02 ══════════════════════════════════════
def notice(key, acc, day, title, supports):
    pub, filed = dated(acc)
    p = path(acc, "6-K__*.rows.txt")
    assert pub == day and "before the open" in filed
    SOURCES[key] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")), "supports": supports}
    return p


LP = notice("LIST", "0001654954-26-000464", "2026-01-20", "AstraZeneca to complete direct listing on NYSE (20 January 2026)",
            "the ordinary shares trade on the NYSE from 2 February 2026 in place of the ADSs on Nasdaq; two ADSs represented one ordinary share")
SP = notice("SPLIT", "0001654954-26-000792", SPLIT2, "AstraZeneca begins trading on NYSE (2 February 2026)",
            "the ordinary shares trade on the NYSE from 2 February 2026; the listing of the American Depositary Shares on Nasdaq ceased on 30 January 2026")
RQ = find(LP, r"representing AstraZeneca's ordinary shares of \$0\.25 each \(the \"Ordinary Shares\"\) on a two-for-one basis").group(0)
LQ = find(LP, r"the Ordinary Shares and Debt Securities are expected to commence trading on the NYSE from Monday, 2 February 2026\.").group(0)
SQ = find(SP, r"AstraZeneca today begins trading its ordinary shares on the New York Stock Exchange \(NYSE\) for the first time").group(0)
SC = find(SP, r"The prior listing of American Depositary Shares and the various US dollar bonds issued by the Company and AstraZeneca Finance LLC \(AstraZeneca US Bonds\) on Nasdaq in the US ceased on 30 January 2026\.").group(0)
_y = {dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
      for v in _c["events"]["splits"].values()}
assert _y[SPLIT2] == 0.5 and SPLIT2 in DAYS and "2026-01-30" in DAYS and not [d for d in DAYS if "2026-01-30" < d < SPLIT2]
SPLITS = [{"effective": SPLIT2, "ratio": 0.5, "published": SPLIT2, "source": "SPLIT", "quote": SQ,
           "note": f"the New York line is the ordinary share itself from this day, in place of an ADS of half a share (the notice of 20 January 2026: the ADSs, '{RQ}'; "
                   f"this notice: '{SC}'); every per-ADS figure is doubled and the company's per-ordinary-share figures apply as published"}]
LISTINGS = [{"exchange": "NYSE", "effective": SPLIT2, "published": SOURCES["LIST"]["published"], "source": "LIST", "quote": LQ, "note": "display only"}]

# ═══ 2. The annual reports: FY2021-FY2025 20-Fs (the annual report as Exhibit 15.1) ═══════════════════════════════════════════════
ANNUAL = {2021: ("A21", "0001104659-22-025720"), 2022: ("A22", "0001104659-23-023818"), 2023: ("A23", "0001104659-24-025553"),
          2024: ("A24", "0001104659-25-014750"), 2025: ("A25", "0001104659-26-019130")}
PA, PC, AID = {}, {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], PC[fy], AID[fy] = path(acc, "EX-15.1__*.rows.txt"), path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert "after the close" in filed and FROM < pub <= CUT and (pub >= SPLIT2) == (fy == 2025)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"AstraZeneca FY{fy} 20-F (annual report as an exhibit)",
                    "url": url_for(acc, os.path.basename(PA[fy]).split("__", 1)[1].replace(".rows.txt", ".htm")),
                    "supports": "income and cash flow statements, balance sheet, the years' record, sales by therapy area and in the US, earnings per share "
                                "note, risk factors, dividends"}
    find(PC[fy], r"Ordinary Shares of 25¢ each \| The New York Stock Exchange" if fy == 2025 else
         r"American Depositary Shares, each representing one half of an Ordinary Share of 25¢ each \| AZN \| The Nasdaq Stock Market LLC")
    assert "cyclical" not in (text(PA[fy]) + text(PC[fy])).lower()


def nums(fy, pat, n):
    """The n figures after the first match of the label pat in the annual report."""
    m = find(PA[fy], pat + " " + " ".join([N] * n))
    return [num(x) for x in m.groups()[-n:]]


PB = r"(?:Profit|\(Loss\)/profit|Profit/\(loss\)) before tax"


def record(fy):
    """{line: {year: value}}: the five years of the Group Financial Record, or for FY2025, whose report has none, the three of the income
    statement. Total revenue is product sales, alliance revenue (its own line from FY2023) and collaboration revenue."""
    n = 5 if fy < 2025 else 3
    ys = range(fy - 4, fy + 1) if n == 5 else range(fy, fy - 3, -1)
    R5 = " ".join([N] * n)
    note = r"(?: \d)?" if n == 3 else ""
    want = {"sales": rf"Product Sales{note} {R5} ", "ext": rf"Collaboration Revenue{note} {R5} ", "cos": rf"Cost of sales {R5} ",
            "pre": rf"{PB} {R5} ", "tax": rf"Taxation{note} {R5} ", "net": rf"Profit for the period {R5} "}
    if fy >= 2023:
        want["all"] = rf"Alliance Revenue{note} {R5} "
    t = norm(text(PA[fy]))
    # every row from the statement whose product sales row this is: the first place where all of them follow
    at = next(ms for ms in ({k: re.search(pat, t[c.start():c.start() + 2500]) for k, pat in want.items()} for c in re.finditer(want["sales"], t)) if all(ms.values()))
    out = {k: dict(zip(ys, (num(x) for x in m.groups()))) for k, m in at.items() if quote(PA[fy], m.group(0))}
    v = [float(x) for x in find(PA[fy], rf"Diluted earnings per \$0\.25 Ordinary Share{note} " + " ".join([r"\$(\d+\.\d+)"] * n)).groups()]
    out["dil"] = dict(zip(ys, v))
    out["rev"] = {y: out["sales"][y] + out["ext"][y] + out.get("all", {}).get(y, 0) for y in ys}
    for y in ys:
        assert abs(out["pre"][y] + out["tax"][y] - out["net"][y]) < 1.5, (fy, y)
    return out


REC = {fy: record(fy) for fy in ANNUAL}
V20 = BASE["history_vintages"][-1]
assert V20["fy_label"] == "FY20" and SPLIT <= V20["published"] < SPLIT2
# no record of the range restates an earlier year (the collaboration revenue of 2023 is split in two lines, the total unchanged)
for y in range(2017, 2021):
    assert (REC[2021]["dil"][y] / 2, round(REC[2021]["rev"][y] / 1000, 3)) == (V20["eps_statutory"][str(y)], V20["revenue_usd_b"][str(y)]), y
for a in (2021, 2022, 2023, 2024):
    for k in ("sales", "rev", "cos", "pre", "tax", "net", "dil"):
        for y in set(REC[a][k]) & set(REC[a + 1][k]):
            assert REC[a][k][y] == REC[a + 1][k][y], (k, y)
assert {y: REC[max(f for f in REC if y in REC[f]["dil"])]["dil"][y] for y in range(2021, 2026)} == {2021: 0.08, 2022: 2.11, 2023: 3.81, 2024: 4.50, 2025: 6.54}
SH = {}
for fy in ANNUAL:
    m = find(PA[fy], r"Diluted weighted average number of Ordinary Shares in issue \(millions\) " + " ".join([r"(\d,\d{3})"] * 3) + r" The earnings figures")
    SH[fy] = dict(zip((fy, fy - 1, fy - 2), (num(x) for x in m.groups())))
for y in (2019, 2020):
    assert SH[2021][y] * 2 == V20["diluted_shares_m"][str(y)]
for a in (2022, 2023, 2024, 2025):
    assert all(SH[a][y] == SH[a - 1][y] for y in set(SH[a]) & set(SH[a - 1]))

# The one-off test, as frozen for 2013-2020 (gen_azn_2014.py, gen_azn_2018.py): listed one-off items larger than the year's income, so EPS as
# reported is under half the EPS without them. Restructuring and amortization recur. The listed one-offs are the intangible impairments, the
# 'Other' column (legal provisions and other) and, for 2021-2023, the report's own 'Acquisition of Alexion' column (the inventory's fair-value
# uplift as it unwinds and the deal's costs), after tax, per basic share; the split of a column follows its pre-tax amounts. The diabetes
# alliance's other costs have no column or total of their own from 2021 and sit in 'Other'.
E = r"(\(?\d+\.\d+\)?)"
IMP = {2021: r"Intangible impairment charges of \$([\d,]+) million", 2022: r"During 2022, \$(241)m \(2021: \$2,067m\) of net impairment charges were recorded",
       2023: r"During 2023, \$(434)m \(2022: \$241m\) of net impairment charges were recorded", 2024: r"Intangible impairment charges were \$([\d,]+) million",
       2025: r"Intangible impairment charges were \$([\d,]+) million"}
BRIDGE, ONEOFF, IMPAIR = {}, {}, {}
for fy in ANNUAL:
    n = 6 if fy <= 2023 else 5                              # reported, restructuring, amortization and impairments, (Alexion,) other, Core
    m = find(PA[fy], r"Basic earnings per share \(\$\) " + " ".join([E] * n) + r" (?=\d+ \d+ )")
    c = BRIDGE[fy] = [num(x) for x in m.groups()]
    assert abs(sum(c[:-1]) - c[-1]) < 0.025 and 0 <= c[0] - REC[fy]["dil"][fy] < 0.065, (fy, c)
    o = [num(x) or 0.0 for x in find(PA[fy], r"Operating profit " + " ".join([N] * n) + r" (?=\d+ \d+ )").groups()]
    assert abs(sum(o[:-1]) - o[-1]) < 1.5, (fy, o)
    IMPAIR[fy] = num(find(PA[fy], IMP[fy]).group(1))
    ONEOFF[fy] = round(c[2] * IMPAIR[fy] / o[2] + sum(c[3:-1]), 2)
assert {fy: v > BRIDGE[fy][0] for fy, v in ONEOFF.items()} == {2021: True, 2022: False, 2023: False, 2024: False, 2025: False}, ONEOFF
assert (ONEOFF[2021], ONEOFF[2022]) == (2.74, 2.04), ONEOFF
EXC21 = (f"a distorted year (the AAPL FY2002 test): the one-offs the {{doc}} lists (intangible impairments of ${{imp:,.0f}} million, the unwind of the fair-value uplift of Alexion's "
         f"inventories with the deal's costs, $1.34 a share, and other items, $0.23) come to about ${{tot:.2f}} an ordinary share after tax against the $0.08 reported, and no published "
         "EPS excludes them alone")
EXC19 = V20["eps_excluded"]["2019"]
CLOSE22 = (f"2022 is not a distorted year, a close call: the one-offs the {{doc}} lists (intangible impairments of ${{imp:,.0f}} million, the unwind of the fair-value uplift of Alexion's "
           "inventories with the deal's costs, $1.77 a share, and other items net of a one-off deferred tax gain, $0.14) come to about ${tot:.2f} an ordinary share after tax against the $2.12 "
           "reported (basic)")


def us_market(fy):
    if fy == 2021:
        m = find(PA[fy], r"US (12,000) 39 39 (8,638) 12 12 7,747 13 13")
    else:
        m = find(PA[fy], r"Product Sales by [Gg]eographical [Aa]rea US ([\d,]+) ([\d,]+) ")
    return tuple(num(x) for x in m.groups())


assert round((us_market(2021)[1] / 7747 - 1) * 100, 1) == V20["prev_fy_us_pct"]
assert all(us_market(y + 1)[1] == us_market(y)[0] for y in range(2021, 2025))
CV = "Cardiovascular, Renal & Metabolism"
P2 = r" ([\d,]{3,6}) ([\d,]{3,6}) \(?\d+"
AREAS = {fy: [("Oncology", "Oncology" + P2), (CV, "CVRM" + P2), ("Respiratory & Immunology", "(?:Respiratory & Immunology|R&I)" + P2),
              ("Vaccines & Immune Therapies", "(?:Vaccines & Immune Therapies|V&I)" + P2), ("Rare Disease", "Rare Disease" + P2), ("Other medicines", "Other Medicines" + P2)] for fy in range(2022, 2026)}


def therapy(fy):
    if fy == 2021:                                          # the 2021 report's own five groups; Rare Disease begins with Alexion
        out = [("Oncology", *(num(x) for x in find(PA[fy], r"Oncology (13,048) (10,850) 20 18").groups())), (CV, *(num(x) for x in find(PA[fy], r"CVRM1 (8,020) (7,096) 13 10").groups())),
               ("Respiratory & Immunology", *(num(x) for x in find(PA[fy], r"Respiratory & Immunology (6,034) (5,357) 13 9").groups())),
               ("Rare Disease", num(find(PA[fy], r"Rare Disease (3,070) – – –").group(1)), None),
               ("Other medicines and COVID-19", *(num(x) for x in find(PA[fy], r"Product Sales \$(6,369)m up 146% \(142% at CER\) 2020: \$(2,587)m").groups()))]
    else:
        t = norm(text(PA[fy]))
        i = t.index("Product Sales by Therapy Area Oncology")
        t = t[i:i + 6000]
        out = []
        for name, pat in AREAS[fy]:
            m = re.search(pat, t)
            assert m, (fy, name)
            quote(PA[fy], m.group(0))
            out.append((name, num(m.group(1)), num(m.group(2))))
    assert abs(sum(v for _, v, _ in out) - REC[fy]["sales"][fy]) < 1.5 and abs(sum(v or 0 for _, _, v in out) - REC[fy]["sales"][fy - 1]) < 2.5, (fy, out)
    return out


WHY = r"A number of our products are subject to generic competition in one or more markets\."
RISK = r"Generic products may be launched ‘at risk’ and our patents may be revoked, circumvented or found not to be infringed\."
SELF = r"a global, science-led, patient-focused pharmaceutical (?:company|business)"
DPS = {2021: r"Full-year dividend of \$(2\.87) per share", 2022: r"Full-year dividend of \$(2\.90) per share", 2023: r"Full-year dividend of \$(2\.90) per share",
       2024: r"Full-year dividend of \$(3\.10) per share", 2025: r"Full-year dividend of \$(3\.20) per share"}
# each live theme's scope and what the 20-F says that touches it: words no document of the filing contains, or the company's own use, quoted
SCOPE = {"CLOUD": "on-premise hardware, storage, legacy databases and data-center outsourcing", "ECOMMERCE": "physical retail, malls, grocery and distribution",
         "STREAMING": "linear TV networks and pay-TV bundles", "ENERGY_TRANSITION": "oil, gas and coal reserves and refining",
         "EV": "ICE powertrains, auto parts suppliers and fuel retail", "CRYPTO": "payments networks, banks, exchanges and remittance",
         "GENAI": "software seats, IT services and BPO hours, professional information, search, education content and mobility",
         "GLP1": "snacks, beverages, and sleep-apnea, diabetes and cardio devices"}
ABSENT = {"ECOMMERCE": ("e-commerce", "ecommerce", "amazon"), "STREAMING": ("streaming", "cord-cutting"), "CRYPTO": ("crypto", "bitcoin", "blockchain", "digital currency"),
          "CLOUD": ("cloud",), "ENERGY_TRANSITION": ("fossil",), "GENAI": ("generative ai", "generative artificial", "large language model", "chatgpt")}
AR, FM = "annual report", "20-F"
USE = {("CLOUD", 2021): (FM, "speaks of the cloud only as a tool it uses itself", r"The size and complexity of our IT systems, cloud utilisation"),
       ("CLOUD", 2025): (AR, "speaks of the cloud only as a tool it uses itself", r"Enhanced Cloud asset monitoring"),
       ("ENERGY_TRANSITION", 2021): (AR, "speaks of fossil fuels only as its own energy use", r"migrate away from fossil fuels \(where possible\)"),
       ("ENERGY_TRANSITION", 2024): (AR, "speaks of fossil fuels only as its own energy use", r"displace fossil energy sources close to where we consume that energy"),
       ("ENERGY_TRANSITION", 2025): (AR, "speaks of fossil fuels only as its own energy use", r"purchases biomethane certificates for some fossil gas usage in the UK, US and Europe"),
       ("EV", 2021): (AR, "speaks of electric vehicles only as its own fleet", r"switching to 100% fully electric vehicle fleet \(EV100\) by end of 2025"),
       ("EV", 2022): (AR, "speaks of electric vehicles only as its own fleet", r"maximising our transition to electric vehicles in our road fleet \(EV100\) by the end of 2025"),
       ("EV", 2023): (AR, "speaks of electric vehicles only as its own fleet", r"maximising transition to electric vehicles in our road fleet \(EV100\) by end of 2025"),
       ("EV", 2024): (AR, "speaks of electric vehicles only as its own fleet", r"continuing the transition to electric vehicles in our road fleet \(EV100\) by the end of 2025"),
       ("EV", 2025): (AR, "speaks of electric vehicles only as its own fleet", r"we had transitioned over 80% of our total owned and leased road vehicle fleet to battery electric vehicles"),
       ("GENAI", 2023): (AR, "speaks of generative AI only as a tool it uses itself", r"We have created a robust, in-house programme for generative AI"),
       ("GENAI", 2024): (AR, "speaks of generative AI only as a gain for its own industry", r"Generative AI is estimated to produce \$60 billion to \$110 billion in economic value annually for the pharmaceutical industry\."),
       ("GENAI", 2025): (AR, "speaks of generative AI only as a gain for its own industry", r"Generative AI is estimated to unlock \$4-7 billion in value annually for pharmaceutical companies\."),
       ("GLP1", 2022): (FM, "speaks of GLP-1 only as a mechanism of its own medicines", r"GLP-1/glucagon dual agonist"),
       ("GLP1", 2023): (AR, "speaks of GLP-1 only as a medicine of its own in development", r"AZD5004, an investigational oral once-daily glucagon-like peptide 1 receptor agonist \(GLP-1RA\)"),
       ("GLP1", 2024): (AR, "speaks of GLP-1 only as a medicine of its own in development", r"AZD5004, an investigational oral once-daily GLP-1RA for the treatment of obesity"),
       ("GLP1", 2025): (AR, "speaks of GLP-1 only as a medicine of its own in development", r"AZD5004, an investigational oral once-daily GLP-1RA for the treatment of obesity")}


def theme_reads(fy):
    """The scope reading of every theme that is live while this vintage is in force, on that 20-F's own words (GENAI, live 2022-11-30, from the
    FY2021 one; GLP1, live 2023-08-08, from the FY2022 one)."""
    docs = [text(p).lower() for p in glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))]
    absent = lambda ws: all(not re.search(rf"(?<![a-z]){re.escape(w)}", d) for w in ws for d in docs)
    q, out = find(PA[fy], SELF).group(0), {}
    for k, scope in SCOPE.items():
        if k == "GLP1" and fy < 2022:                       # not live while this vintage is in force
            continue
        if (k, fy) in USE:
            doc, says, pat = USE[k, fy]
            says = f"{says} ('{find(PA[fy] if doc == AR else PC[fy], pat).group(0).rstrip('.')}')"
        else:
            assert absent(ABSENT[k]), (fy, k)
            says = f"does not contain the word{'s' if ' ' in ABSENT[k][0] else ''} '{ABSENT[k][0].replace(' ai', ' AI')}'"
        out[k] = {"in_scope": False, "acknowledged": False,
                  "reading": f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company calls itself '{q}', {says}"}
    return out


CUTAT = V20["normalization"].index(". From 2007 the company's Core EPS")
NORM0, CORE_WHY = V20["normalization"][:CUTAT], V20["normalization"][CUTAT:]
credit = lambda t: f"a credit of ${-t:,.0f}M," if t < 0 else f"${t:,.0f}M"


def tax_of(fy, tax, pre, doc):
    """(rate, note); after a loss before tax the rate means nothing, and the year before's stands (the ACN FY09 rule; the EPS check alone uses it)."""
    f2 = f"FY{fy % 100:02d}"
    if pre < 0:
        assert fy == 2021
        return V20["tax_rate"], f"FY20's rate, {V20['tax_note']}: {f2} had a loss before tax of ${-pre:,.0f}M and a tax credit of ${-tax:,.0f}M ({doc}), so it has no rate of its own"
    return round(tax / pre, 4), f"{f2} taxation {credit(tax)} / profit before tax ${pre:,.0f}M" + (f" ({doc})" if "20-F" in doc else "")


pbt = lambda v: f"profit before tax ${v:,.0f}M" if v >= 0 else f"loss before tax ${-v:,.0f}M"


def vintage(fy):
    first, pub = fy - 9, SOURCES[AID[fy]]["published"]
    k0 = RATIO / per_ads(pub)                               # the FY2020 vintage is stored per ADS; the FY2025 one is per ordinary share
    eps, stat, rev, src, sh, shsrc, exc = {}, {}, {}, {}, {}, {}, {}
    for y in range(first, fy + 1):
        k = str(y)
        fs = [f for f in REC if f <= fy and y in REC[f]["rev"]]
        if fs:
            f = max(fs)
            stat[k], rev[k], src[k] = ps(REC[f]["dil"][y], pub), round(REC[f]["rev"][y] / 1000, 3), AID[f]
        else:                                               # older than every record of this range: the FY2020 vintage's figure and source
            stat[k], rev[k], src[k] = round(V20["eps_statutory"][k] * k0, 4), V20["revenue_usd_b"][k], V20["eps_sources"][k]
        gs = [g for g in SH if g <= fy and y in SH[g]]
        sh[k], shsrc[k] = (SH[max(gs)][y] * per_ads(pub), AID[max(gs)]) if gs else (V20["diluted_shares_m"][k] / k0, V20["shares_sources"][k])
        if y in (2019, 2021):
            exc[k] = EXC19 if y == 2019 else EXC21.format(doc="FY2021 20-F", imp=IMPAIR[2021], tot=ONEOFF[2021])
        else:
            eps[k] = stat[k]
    rec, f2 = REC[fy], f"FY{fy % 100:02d}"
    revn, sales, cos, pre, tax = rec["rev"][fy], rec["sales"][fy], -rec["cos"][fy], rec["pre"][fy], -rec["tax"][fy]
    us, us0 = us_market(fy)
    ocf, capex = nums(fy, r"Net cash inflow from operating activities", 3)[0], nums(fy, r"Purchase of property, plant and equipment", 3)[0]
    cash = nums(fy, r"Cash and cash equivalents 1[78]", 2)[0]
    rm = find(PA[fy], r"Net cash distributions to shareholders were \$[\d,]+ million \(\d{4}: \$[\d,]+ million\), including [^.]*? million\)\.")
    dps = float(find(PA[fy], DPS[fy]).group(1))
    rate, tnote = tax_of(fy, tax, pre, f"FY{fy} 20-F")
    lines = "product sales, alliance revenue and collaboration revenue" if fy >= 2023 else "product sales and collaboration revenue"
    return {
        "published": pub, "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s: (s in SOURCES, s if s in SOURCES else int(s[2:]))),
        "company": "AstraZeneca PLC", "exchange": "NYSE" if fy == 2025 else "Nasdaq", "fy_label": f2, "business_line": V20["business_line"],
        "eps_statutory": stat, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": f"total revenue ({lines}" + (", called externalisation revenue to 2018)" if fy < 2023 else ")"),
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": V20["shares_note"] if pub < SPLIT2 else "diluted average number of ordinary shares, millions (the earnings per share notes)", "pe_window_start": "1999-04-06",
        "normalization": NORM0 + f"; 2021 is excluded: {EXC21.format(doc='FY2021 20-F', imp=IMPAIR[2021], tot=ONEOFF[2021])}"
                         + (f"; {CLOSE22.format(doc='FY2022 20-F', imp=IMPAIR[2022], tot=ONEOFF[2022])}" if fy >= 2022 else "") + CORE_WHY,
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / revn * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} {pbt(pre)} / total revenue ${revn:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2), "prev_fy_sales_growth": pct(revn, rec["rev"][fy - 1]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(sales - us, rec["sales"][fy - 1] - us0),
        "tax_rate": rate, "tax_note": tnote,
        "fcf_label": f2, "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash inflow from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": ps(dps, pub), "dividend_note": f"the two dividends for {fy}, ${dps:.2f} in all per ordinary share (FY{fy} 20-F)",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": sorted(([n, round(a / 1000, 3), pct(a, b) if b else None] for n, a, b in therapy(fy)), key=lambda g: -g[1]),
        "groups_basis": f"{f2} product sales by therapy area (FY{fy} 20-F)",
        "why": "; ".join(f"'{find(PC[fy], w).group(0)}' (FY{fy} 20-F)" for w in (WHY, RISK)),
        "theme_reads": theme_reads(fy), "eps_excluded": exc,
    }


# ═══ 3. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
B_, C_ = "0001654954-", "0001104659-"
REL = [("Q4 2021", B_ + "22-001372", "2022-02-10"), ("Q1 2022", B_ + "22-005571", "2022-04-29"), ("Q2 2022", C_ + "22-083922", "2022-07-29"),
       ("Q3 2022", B_ + "22-014930", "2022-11-10"), ("Q4 2022", B_ + "23-001503", "2023-02-09"), ("Q1 2023", B_ + "23-005296", "2023-04-27"),
       ("Q2 2023", C_ + "23-085104", "2023-07-28"), ("Q3 2023", B_ + "23-013969", "2023-11-09"), ("Q4 2023", B_ + "24-001467", "2024-02-08"),
       ("Q1 2024", B_ + "24-004975", "2024-04-25"), ("Q2 2024", C_ + "24-082531", "2024-07-25"), ("Q3 2024", B_ + "24-014089", "2024-11-12"),
       ("Q4 2024", B_ + "25-001189", "2025-02-06"), ("Q1 2025", B_ + "25-004737", "2025-04-29"), ("Q2 2025", C_ + "25-071432", "2025-07-29"),
       ("Q3 2025", B_ + "25-012630", "2025-11-06"), ("Q4 2025", B_ + "26-001073", "2026-02-10"), ("Q1 2026", B_ + "26-004047", "2026-04-29"),
       ("Q2 2026", C_ + "26-086846", "2026-07-27"), ("Q3 2026", B_ + "26-009256", "2026-10-30")]
QEND = {"1": "31 March", "2": "30 June", "3": "30 September", "4": "31 December"}
PBT = PB
DEPS = r"Diluted (?:earnings|\(loss\)/earnings) per .*"
SHR = r"Diluted weighted average number of Ordinary Shares in issue \((?:millions|m)\)(?:\[\d+\]|\d+)?"
bare = lambda l: re.sub(r"(?<=[A-Za-z)])(?:\s*\[\d+\]|\d+)$", "", re.sub(r"^[-–—]\s*", "", label(l.replace("\u200b", ""))).strip())     # no leading dash, no footnote mark


def block(p, heads):
    """The first income statement headed by one of heads: a header line, then within a few lines product sales or total revenue in two columns, and
    a cost of sales row: {label: [this year, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if not l.startswith(heads):
            continue
        nxt = next((x for x in lines[j + 1:j + 6] if bare(x).lower() in ("product sales", "total revenue")), "")
        if len(cells(nxt)) == 2 and None not in cells(nxt):
            out = {}
            for x in lines[j + 1:j + 75]:
                if x.startswith(("For the ", "Table ")):
                    break
                if "|" in x and len(cells(x)) == 2:
                    out.setdefault(bare(x), (cells(x), x))
            if any(k.lower() == "cost of sales" for k in out):
                return {k: v for k, (v, x) in out.items() if quote(p, x)}, l
    sys.exit(f"{p}: no block {heads}")




def g(pat, b):
    v = [v for k, v in b.items() if re.fullmatch(pat, k, re.I)]
    assert v, (pat, list(b))
    return v[0]


g0 = lambda pat, b: next(([x or 0.0 for x in v] for k, v in b.items() if re.fullmatch(pat, k, re.I)), [0.0, 0.0])
near = lambda a, b: abs(a - b) <= 0.51                       # a published whole percentage against the computed one


def geo(p, s, s0):
    """US product sales of the period whose product sales are s: (US, its growth), (total growth, total growth at constant rates), from the
    notes' product sales table: World, US and three other regions, the US growth given once; the US stands third to FY2022, second from 2023."""
    lines = text(p).split("\n")
    z = lambda v: v or 0.0
    for j, l in enumerate(lines):
        c = cells(l)
        if bare(l) in ("Total Product Sales", "Total Medicines") and len(c) == 14 and c[0] == s and near(z(c[1]), (s / s0 - 1) * 100):
            quote(p, l)
            hd = next(x.replace("\u200b", "") for x in reversed(lines[:j]) if "World" in x and "Established RoW" in x)
            us, em = hd.index("| US"), hd.index("| Emerging Markets")
            u = 3 if us < em else 6
            regions = (3, 5, 8, 11) if u == 3 else (3, 6, 8, 11)
            assert abs(sum(c[i] for i in regions) - s) < 2.5, (p, l)
            return (c[u], z(c[u + 1])), (z(c[1]), z(c[2]))
    sys.exit(f"{p}: no regional product sales for {s}")


def total_rev(p, s, s0):
    """The financial summary's Total Revenue row: (actual %, CER %) of the period whose total revenue is s."""
    for l in text(p).split("\n"):
        c = cells(l)
        if bare(l) == "Total Revenue" and len(c) in (3, 6) and s in c[::3]:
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
        if re.fullmatch(r"Core ?(?:\[?\d+\]?)? ?EPS ?(?:\[?\d+\]?)?(?: \(\$\))?", bare(l)) and len(c) in (3, 6):
            quote(p, l)
            return c[0] if len(c) == 3 else c[3]
    sys.exit(f"{p}: no Core EPS row")


def when_out(p, long, d, acc):
    """How the release shows it was public before the New York open: its own heading's hour, else EDGAR's acceptance of its 6-K before the open,
    else the hour of the investor call it announces for the same day."""
    m = re.search(re.escape(long) + r",? 0?7:00", norm(text(p)))
    if m:
        return f"released {d} at 07:00 London time, before the New York open (the release's own heading, '{quote(p, m.group(0))}')", f"07:00 London time on {d}"
    if "before the open" in dated(acc)[1]:
        return f"released {d}, public before the New York open", f"its 6-K accepted {dated(acc)[1]}"
    m = find(p, r"A conference call and webcast for investors and analysts will begin today, " + long + r", at (\d\d):(\d\d) (?:UK time|BST|GMT)")
    ny = dt.datetime(*(int(x) for x in d.split("-")), int(m.group(1)), int(m.group(2)), tzinfo=ZoneInfo("Europe/London")).astimezone(ET)
    assert ny.strftime("%H:%M") < "09:30", (d, ny)
    return (f"released {d} before the New York open (the release announces its investor call of the same day, '{m.group(0)}', {ny:%H:%M} in New York)",
            f"ahead of the investor call at {m.group(1)}:{m.group(2)} London time on {d}")


PREV = {p["quarter"]: {"rev": p["raw"]["rev_m"], "sales": p["raw"]["ps_m"], "cos": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "us": p["raw"]["us_m"], "eps": round(p["eps_q"] * 2, 2)}
        for p in BASE["prints"] if p["published"] >= "2020-04-01"}
USFY = {2020: us_market(2021)[1]}
PRINTS, PP, RESTATED = [], {}, {}
part = lambda d: "early" if d <= 10 else "mid" if d <= 20 else "late"
SHOWN = ("2022-04-29", "2022-07-29", "2023-07-28", "2026-10-30")                         # Fridays: the week's last trading day
for q, acc, day in REL:
    p = PP[q] = path(acc, "6-K__*.rows.txt")
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    long = f"{d.day} {d.strftime('%B %Y')}"
    assert day in DAYS and (d.strftime("%A") == "Friday") == (day in SHOWN)
    t = dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.date().isoformat() == day
    filed, hour = when_out(p, long, day, acc)
    SOURCES[q] = {"published": day, "filed": f"{filed}; its 6-K accepted {t:%Y-%m-%d %H:%M} ET",
                  "title": f"AstraZeneca {q} results release ({long})", "url": url_for(acc, os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")),
                  "supports": f"{q} sales, US sales, cost of sales, profit before tax, earnings per share, growth at constant exchange rates, guidance"}
    # the next release's own date, as this release announces it (Q3 2022 misprints the year, 2022 for 2023)
    nd = find(p, r"intends to publish its [A-Za-z0-9 -]{5,60}? on (?:(?:Thursday|Friday),? )?(\d+) (\w+) (\d{4})")
    nq = f"Q{int(qn) % 4 + 1} {fy + (qn == '4')}"
    nxt = f"{nq} print ({part(int(nd.group(1)))} {nd.group(2)})"
    i = [r[0] for r in REL].index(q)
    if i + 1 < len(REL):
        nxt_day = dt.date.fromisoformat(REL[i + 1][2])
        assert (nd.group(1), nd.group(2)) == (str(nxt_day.day), nxt_day.strftime("%B")) and (nd.group(3) == str(nxt_day.year) or q == "Q3 2022"), q

    def period(heads, us_prior):
        b, hd = block(p, heads)
        s, s0 = g("Product sales", b)
        (c, c0), (t, t0) = [-x for x in g("Cost of sales", b)], g(PBT, b)
        r, r0 = g("Total revenue", b)
        co, al = g0("Collaboration revenue", b), g0("Alliance revenue", b)
        assert (s + co[0] + al[0], s0 + co[1] + al[1]) == (r, r0), (q, s, co, al, r)
        (u, ug), (ga_, gc) = geo(p, s, s0)
        # one row is a tenth of a point past rounding: Q3 2024's US +23% on $5,580M, where the Q3 2023 release's $4,515M gives 23.6%
        assert near(ug, (u / us_prior - 1) * 100) or (q, u, us_prior, ug) == ("Q3 2024", 5580.0, 4515.0, 23.0), (q, u, us_prior, ug)
        ra, rc = total_rev(p, r, r0)
        return dict(s=s, s0=s0, c=c, c0=c0, t=t, t0=t0, r=r, r0=r0, u=u, u0=us_prior, a=ra, cer=rc, sc=gc, e=g(DEPS, b), sh=g(SHR, b)[0], x=[-v for v in g("Taxation", b)],
                    co=co[0], al=al[0])

    was = PREV[f"{q[:2]} {fy - 1}"]
    z = period((f"For the quarter ended {QEND[qn]}", f"For the three months ended {QEND[qn]}", f"{q} $m | {q[:2]} {fy - 1} $m"), was["us"])
    now = {"rev": z["r0"], "sales": z["s0"], "cos": z["c0"], "pretax": z["t0"], "eps": z["e"][1]}
    diff = {k: (was[k], v) for k, v in now.items() if abs(was[k] - v) > 1e-9}
    assert not diff, (q, diff)                              # every year-ago column equals the year-ago release's own
    PREV[q] = {"rev": z["r"], "sales": z["s"], "cos": z["c"], "pretax": z["t"], "us": z["u"], "eps": z["e"][0]}
    core = core_eps(p)
    gm, gm0, pm, pm0 = (z["s"] - z["c"]) / z["s"] * 100, (z["s0"] - z["c0"]) / z["s0"] * 100, z["t"] / z["r"] * 100, z["t0"] / z["r0"] * 100
    dl = next(l for l in text(p).split("\n") if bare(l) == "Dividends paid" and len(cells(l)) == 2)
    dv = cells(quote(p, dl))
    k = per_ads(day)
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": q, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"released before the open: {hour} ({{sid}})",
          "raw": {"rev_m": z["r"], "rev_prior_m": z["r0"], "ps_m": z["s"], "ps_prior_m": z["s0"], "cos_m": z["c"], "cos_prior_m": z["c0"], "pretax_m": z["t"],
                  "pretax_prior_m": z["t0"], "diluted_shares_m": z["sh"] * k, "us_m": z["u"], "us_prior_m": z["u0"], "intl_m": z["s"] - z["u"],
                  "intl_prior_m": z["s0"] - z["u0"]},
          "sales_b": round(z["r"] / 1000, 3), "sales_pct": pct(z["r"], z["r0"]), "us_pct": pct(z["u"], z["u0"]), "intl_pct": pct(z["s"] - z["u"], z["s0"] - z["u0"]),
          "geo_note": (f"US product sales ${z['u']:,.0f}M against ${z['u0']:,.0f}M, the rest of the world (the total less the US) ${z['s'] - z['u']:,.0f}M against "
                       f"${z['s0'] - z['u0']:,.0f}M (as reported in dollars; the release's product sales by region)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": ps(z["e"][0], day), "eps_q_prior": ps(z["e"][1], day), "diluted_shares_m": z["sh"] * k, "lc_pct": z["cer"],
          "lc_note": f"total revenue: {z['cer']:+.0f}% at constant exchange rates, {z['a']:+.0f}% actual; product sales alone {z['sc']:+.0f}%",
          "cash_return_text": f"dividends paid ${-dv[0]:,.0f}M in the {'year' if qn == '4' else 'year to date' if qn != '1' else 'quarter'}, against ${-dv[1]:,.0f}M ({q} release, cash flow statement)",
          "next_print": nxt,
          "eps_note": f"diluted EPS {money(z['e'][0])} against {money(z['e'][1])} per ordinary share; the company's Core EPS {money(core)} per ordinary share (shown only)"}
    parts = f"product sales ${z['s']:,.0f}M" + (f", alliance revenue ${z['al']:,.0f}M" if z["al"] else "") + f" and collaboration revenue ${z['co']:,.0f}M"
    note = f"total revenue is {parts}, the income statement's headline from Q1 2015; the gross margin is on product sales"
    if q in ("Q4 2021", "Q1 2022", "Q2 2022"):
        aq = find(p, r"the contribution from Alexion from 21 July 2021|\$[\d,]+m from medicines acquired with Alexion").group(0)
        note += f"; the figures hold Alexion, bought on 21 July 2021 ('{aq}'), and the year-ago column does not"
    elif q == "Q3 2022":
        note += "; the year-ago column holds Alexion only from 21 July 2021"
    pr["note"] = note
    if qn == "4":
        y = period(("For the year ended 31 December", "For the twelve months ended 31 December"), USFY[fy - 1])
        USFY[fy] = y["u"]
        assert (y["e"][0], y["r"], y["s"], y["c"], y["t"], y["x"][0], y["sh"], y["u"]) == (                # the 20-F repeats the release
            REC[fy]["dil"][fy], REC[fy]["rev"][fy], REC[fy]["sales"][fy], -REC[fy]["cos"][fy], REC[fy]["pre"][fy], -REC[fy]["tax"][fy], SH[fy][fy], us_market(fy)[0]), q
        f2 = f"FY{fy % 100:02d}"
        # the test again, on the release's own figures
        rows = text(p).split("\n")
        n = 6 if fy <= 2023 else 5
        er = cells(quote(p, next(l for l in rows if bare(l) == "EPS" and len(cells(l)) == n + 2 and cells(l)[:n] == BRIDGE[fy])))
        op = [v or 0.0 for v in cells(quote(p, next(l for l in rows if bare(l) == "Operating profit".title() and len(cells(l)) == n + 2 or bare(l) == "Operating profit" and len(cells(l)) == n + 2)))]
        if fy <= 2023:
            im = num(find(p, {2021: r"total net impairment charges of \$([\d,]+)m have been recorded", 2022: r"total net impairment charges of \$([\d,]+)m have been recorded",
                              2023: r"total impairment charges of \$([\d,]+)m have been recorded"}[fy]).group(1))
        else:                                               # not one total in the release: every amortization and impairment charge counted, more than the test asks
            im = op[2]
        one = round(er[2] * im / op[2] + sum(er[3:n - 1]), 2)
        out_ = one > er[0]
        assert out_ == (fy == 2021), (q, one, er)
        rate, tnote = tax_of(fy, y["x"][0], y["t"], f"{q} release")
        extra = f"; {CLOSE22.format(doc=q + ' release', imp=im, tot=one)}" if fy == 2022 else ""
        ex = EXC21.format(doc=q + " release", imp=im, tot=one) if out_ else None
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": None if out_ else ps(y["e"][0], day), "revenue_usd_b": round(y["r"] / 1000, 3), "diluted_shares_m": y["sh"] * k,
                           "normalization_note": (f"{fy} is excluded: {ex} ({q} release: diluted ${y['e'][0]:.2f})" if out_ else f"{f2} diluted ${y['e'][0]:.2f} per ordinary share from the {q} release{extra}"),
                           "pretax_margin": round(y["t"] / y["r"] * 100, 2),
                           "pretax_margin_note": f"{f2} {pbt(y['t'])} / total revenue ${y['r']:,.0f}M ({q} release)",
                           "gross_margin": round((y["s"] - y["c"]) / y["s"] * 100, 2), "sales_growth": pct(y["r"], y["r0"]), "us_pct": pct(y["u"], y["u0"]),
                           "intl_pct": pct(y["s"] - y["u"], y["s0"] - y["u0"]), "tax_rate": rate, "tax_note": tnote}
        if out_:
            pr["fy_actual"]["excluded_note"] = ex
        if fy == 2023:
            pr["fy_actual"]["revenue_label"] = "total revenue (product sales, alliance revenue and collaboration revenue)"
    PRINTS.append(pr)
VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 4. Guides: sales and Core EPS in words in every release of the range ══════════════════════════════════════════════════════════
GUIDES = []
TR = r"Total Revenue is expected to increase by an? [a-z -]+? percentage"
CE = r"Core EPS is expected to increase by an? [a-z -]+? percentage"
for pr in PRINTS:
    q, p = pr["quarter"], PP[pr["quarter"]]
    fy = pr["fy"] + (q[1] == "4")
    find(p, rf"[Gg]uidance for FY {fy}[^.]{{0,40}} at CER|FY {fy} guidance at CER|FY {fy} (?:Total Revenue )?(?:and Core EPS )?guidance at CER|Core EPS guidance for FY {fy} at CER|FY {fy}[^.|]{{0,160}}at CER")
    w, c = find(p, TR).group(0), find(p, CE).group(0)
    # no range of Core EPS in dollars and no 'in line with' the year before
    assert not re.search(r"Core EPS[^.|]{0,60} \$\d+\.\d+ (?:to|and|-) \$\d", norm(text(p))) and not re.search(rf"FY {fy}[^.|]*?in line with (?:FY )?{fy - 1}", norm(text(p)))
    GUIDES.append({"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release",
                   "note": f"sales and Core EPS at constant exchange rates in words: '{w}', '{c}' ({q} release)"})
DIVIDENDS = []
DV = {2021: r"This results in a total dividend declared for FY 2021 of \$(2\.87)", 2022: r"making a total dividend declared for FY 2022 of \$(2\.90) for the year",
      2023: r"making a total dividend declared for FY 2023 of \$(2\.90) per share", 2024: r"making a total annual dividend declared for FY 2024 of \$(3\.10) per share",
      2025: r"Total dividend declared for FY 2025 increased by 3% to \$(3\.20) per share"}
for y, pat in DV.items():
    q = f"Q4 {y}"
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], pat)
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "annual": ps(float(m.group(1)), pr["published"]),
                      "note": f"the two dividends for {y} per ordinary share: '{m.group(0)}' ({q} release)"})
INTERIM = []
for y in range(2022, 2027):
    q = f"Q2 {y}"
    pr = next(p for p in PRINTS if p["quarter"] == q)
    m = find(PP[q], r"Interim dividend (?:declared of|maintained at|increased 7c to|increased 3% to|increased 3 cents to) \$(\d\.\d\d)")
    INTERIM.append({"published": pr["published"], "first_interim": ps(float(m.group(1)), pr["published"])})

# ═══ 5. Source ids in order of publication, and the extended sheet: the base unchanged, the 2022-2026 facts appended ═════════════════
order = sorted(SOURCES, key=lambda k: (SOURCES[k]["published"], k))
IDS = {k: f"AZ{LAST + 1 + i}" for i, k in enumerate(order)}
assert len(IDS) == 27 and all(v["published"] <= CUT for v in SOURCES.values())
SOURCES = {IDS[k]: SOURCES[k] for k in order}
rid = lambda s: IDS.get(s, s)
for x in PRINTS + GUIDES + DIVIDENDS + LISTINGS + SPLITS:
    x["source"] = rid(x["source"])
for p in PRINTS:
    p["release_time"] = p["release_time"].replace("{sid}", p["source"])
for v in VINTAGES:
    v["sources"] = sorted((rid(s) for s in v["sources"]), key=lambda s: int(s[2:]))
    for k in ("eps_sources", "shares_sources"):
        v[k] = {y: rid(s) for y, s in v[k].items()}
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SOURCES}
for k, new_ in zip(LISTS, (VINTAGES, PRINTS, GUIDES, DIVIDENDS, INTERIM, SPLITS, LISTINGS)):
    F[k] = F[k] + new_
DOC = ("2022-2026 (gen_azn_2022.py, appended to the 2008-2021 sheet, every earlier fact unchanged): the FY2021-FY2025 20-Fs, the twenty results releases of Q4 2021 "
       "to Q3 2026 and the two notices of the direct listing on the NYSE. EPS stays IFRS diluted as reported; Core EPS is shown only. Per-share facts are stored per ADS "
       "to 2026-02-01 and per ordinary share from 2026-02-02, when the ordinary share itself trades in New York. FY2021 is excluded from the EPS history from its release on "
       "(the distorted-year test on the release's and the 20-F's figures); FY2022 is just short of the test.")
DOCS = ("_doc", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021")
F = {**{k: F[k] for k in DOCS}, "_doc_2022_2026": DOC, **{k: v for k, v in F.items() if k not in DOCS}}
for k in BASE0:
    if k == "sources":
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_azn_2022.json"), "w", encoding="utf-8") as fh:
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
