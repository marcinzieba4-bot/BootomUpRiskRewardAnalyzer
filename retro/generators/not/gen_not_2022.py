#!/usr/bin/env python3
"""
Extend retro/facts/NOT.json (Novartis AG, NYSE: NVS, CIK 1114448; NOT is the series key) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/not/gen_not.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/not/gen_not_2010.py FILINGS_DIR       # 2010-2013 appended
    python3 -I retro/generators/not/gen_not_2014.py FILINGS_DIR       # 2014-2017 appended
    python3 -I retro/generators/not/gen_not_2018.py FILINGS_DIR       # 2018-2021 appended: the base of this script
    python3 -I retro/generators/not/gen_not_2022.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_not_2022.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1114448 DIR
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2022-01-01 --to 2026-12-22 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (NT1-NT80), vintage, print, guide, dividend, distribution and the rule-T block are asserted unchanged, and this script only
appends (NT81-NT106, numbered in order of publication). Every raw figure is read from its own labelled row, every rate is computed, every quoted
sentence is asserted word for word in its own filing. A results release counts from its own dateline, a 20-F from EDGAR's acceptance time (each
came out on the day of the Q4 release). The Sandoz spin-off of 2023-10-04 is a 'distributions' record without a price factor: Yahoo lists none.
2021 is excluded from the EPS history: the gain on the Roche shares more than doubles its income. --check compares the output with the committed
sheet, cut back to the 2008-2021 base first.
"""
import copy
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
CUT = "2026-12-18"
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

LISTS = ("history_vintages", "prints", "guides", "dividends", "distributions")
START = "2022-01-01"
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds this range's facts: cut it back to the 2008-2021 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 80},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in LISTS},
            "sensitivity": {k: v for k, v in BASE["sensitivity"].items() if not k.endswith("_2022_2026")},
            "release_carriers": {k: v for k, v in BASE["release_carriers"].items() if k == "_doc" or v["released"] < START}}
    BASE.pop("_doc_2022_2026", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < START for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"NT{i}" for i in range(1, 81)], "the 2008-2021 base holds NT1-NT80"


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


def find(ps, pat):
    """The first match of pat in one of the files ps (a release's text and its financial report)."""
    for p in ([ps] if isinstance(ps, str) else ps):
        m = re.search(pat, norm(text(p)))
        if m:
            quote(p, m.group(0))
            return m
    raise AssertionError((ps, pat))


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


def row(p, pat, n, k=0):
    """The k-th row whose label matches pat in full and which has exactly n figures; recorded for verbatim.py."""
    rs = [l for l in text(p).split("\n") if re.fullmatch(pat, label(l)) and len(cells(l)) == n]
    assert len(rs) > k, (p, pat, n, k)
    quote(p, rs[k])
    return cells(rs[k])


def url_for(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/" + os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")


SOURCES = {}
pct = lambda a, b: round((a / b - 1) * 100, 1) + 0.0        # never minus zero
# ═══ 1. The annual reports on Form 20-F, FY2021-FY2025 ═══════════════════════════════════════════════════════════════════════════
ANNUAL = {2021: ("NT82", "0001370368-22-000010"), 2022: ("NT87", "0001370368-23-000006"), 2023: ("NT93", "0001370368-24-000004"),
          2024: ("NT98", "0001370368-25-000004"), 2025: ("NT103", "0001114448-26-000004")}
COVER_Q = "American Depositary Shares each representing 1 share"
CONT = r"( from continuing operations)?"
PA, AID = {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"Novartis FY{fy} Form 20-F", "url": url_for(acc, PA[fy]),
                    "supports": "income and cash flow statements, balance sheet, net sales by " + ("division" if fy <= 2022 else "therapeutic area") +
                                " and by country, earnings per share, reconciliation to core results, risk factors, dividends"}
    quote(PA[fy], COVER_Q)                                  # the ratio of ADSs to shares: one to one on each cover
    assert not re.search(r"(?i)\bcyclical", text(PA[fy])), fy  # no 20-F read calls the business cyclical
# the two amended 20-Fs (2022-04-26, 2023-05-15) restate nothing, in their own words
for acc in ("0001104659-22-050394", "0001370368-23-000048"):
    find(path(acc, "20-F_A__*.rows.txt"), r"does not modify, amend or update the financial or other information contained in the Original Form 20-F")


def istat(fy):
    """The rows of the consolidated income statement of the FY{fy} 20-F (three years)."""
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "Consolidated income statements" and f"December 31, {fy}, {fy - 1} and {fy - 2}" in lines[i + 1])
    assert re.fullmatch(rf".*\| Note \| {fy} \| {fy - 1} \| {fy - 2}", lines[i + 2])
    return lines[i:i + 36]


def pick(rows, p, pat, n=3):
    """The first row of the statement whose label matches, its note number dropped."""
    c = cells(quote(p, next(l for l in rows if re.fullmatch(pat, label(l)) and len(cells(l)) >= n)))
    assert len(c) == n or (len(c) == n + 1 and 0 < c[0] < 40), (pat, c)
    return c[-n:]


S, COGS = {}, {}
for fy in ANNUAL:
    r_, p = istat(fy), PA[fy]
    a, b = pick(r_, p, "Net sales( to third parties)?" + CONT), pick(r_, p, "Income before taxes" + CONT)
    x = pick(r_, p, "Income taxes|Taxes")
    COGS[fy] = -pick(r_, p, "Cost of goods sold")[0]
    e = pick(r_, p, r"Diluted earnings per share \(USD\)" + CONT)
    t = e if fy == 2022 else pick(r_, p, r"Total diluted earnings per share \(USD\)")          # no discontinued operations in FY2020-FY2022
    for i, y in enumerate(range(fy, fy - 3, -1)):
        S.setdefault(y, {})[fy] = dict(sales=a[i], pretax=b[i], tax=-x[i], eps=e[i], total=t[i])
V20 = BASE["history_vintages"][-1]
assert V20["fy_label"] == "FY20"
for y in (2019, 2020):                                      # the FY2021 and FY2022 20-Fs leave the years as the FY2020 vintage has them
    for f, r in S[y].items():
        assert (r["eps"], round(r["sales"] / 1000, 3), r["total"]) == (V20["eps_normalized"][str(y)], V20["revenue_usd_b"][str(y)], V20["eps_statutory"][str(y)]), y
for y, d in S.items():                                      # the total EPS never moves; the continuing EPS moves once, with the FY2023 20-F (Sandoz)
    assert len({v["total"] for v in d.values()}) == 1, (y, d)
    for g in ([f for f in d if f <= 2022], [f for f in d if f >= 2023]):
        assert len({tuple(d[f].values()) for f in g}) <= 1, (y, d)
assert [S[y][max(S[y])]["eps"] for y in range(2021, 2026)] == [10.14, 2.76, 4.10, 5.87, 7.15] and S[2021][2021]["eps"] == 10.63 and S[2022][2022]["eps"] == 3.17
GAINSDZ = 5860
quote(PA[2023], next(l for l in text(PA[2023]).split("\n")
                     if label(l) == "Gain on distribution of Sandoz Group AG to Novartis AG shareholders" and cells(l)[-1:] == [GAINSDZ]))

SH = {}
for fy in ANNUAL:
    r = next(l for l in text(PA[fy]).split("\n") if re.match(r"Weighted average number of shares in diluted earnings per share", l) and len(cells(l)) == 3)
    SH[fy] = {fy - j: v for j, v in enumerate(cells(quote(PA[fy], r)))}
for f, d in SH.items():                                     # no 20-F restates a count
    for y, v in d.items():
        assert all(y not in SH[g] or SH[g][y] == v for g in SH), (f, y)
        assert str(y) not in V20["diluted_shares_m"] or V20["diluted_shares_m"][str(y)] == v, (f, y)

# one-off tests (frozen; the r2 rule and its mirror, net of the year's own one-offs as every such test is read): reported income is neither under half
# nor more than double the income without the listed items other than recurring amortization. Read for every year each 20-F reconciles
RECON, ONEOFF = {}, {}
for fy in ANNUAL:
    for y in [y for y in (fy, fy - 1, fy - 2) if y >= 2021]:
        rs = [l for l in text(PA[fy]).split("\n") if re.fullmatch("Income before taxes" + CONT, label(l)) and len(cells(l)) == 6
              and cells(l)[0] == S[y][fy]["pretax"] and cells(l)[-1] > 12000]
        if not rs:
            assert fy >= 2024 and y == fy - 2, (fy, y)      # from the FY2024 20-F two years are reconciled, not three
            continue
        c = cells(quote(PA[fy], rs[0]))
        assert abs(sum(c[:-1]) - c[-1]) < 1.5, (fy, c)
        RECON.setdefault(y, {})[fy] = c                     # IFRS, amortization, impairments, acquisition or divestment items, other items, core
        items, gains, costs = c[2:-1], -sum(x for x in c[2:-1] if x < 0), sum(x for x in c[2:-1] if x > 0)
        ONEOFF[y, fy] = {"net": round(c[0] / (c[0] + sum(items)), 3), "gains_only": round(c[0] / (c[0] - gains), 3), "charges_only": round(c[0] / (c[0] + costs), 3)}
        if y == 2021:                                       # the mirror is met on every reading with the gain, in both 20-Fs that reconcile the year on their own basis
            assert ONEOFF[y, fy]["net"] > 2 and ONEOFF[y, fy]["gains_only"] > 2, ONEOFF[y, fy]
        else:
            assert all(0.5 < v < 2 for v in ONEOFF[y, fy].values()), (y, fy, c, ONEOFF[y, fy])
ROCHE_GAIN = 14556
ROCHE_Q = find(PA[2021], r"Net income was USD 24\.0 billion, benefiting from the USD 14\.6 billion gain from the divestment of our investment in Roche\.").group(0)
find(PA[2021], r"Gain on divestment of the investment in Roche 1 \| 14 556")
NET21 = 24018
assert ROCHE_GAIN > NET21 - ROCHE_GAIN and 2.5 < NET21 / (NET21 - ROCHE_GAIN) < 2.6          # the listed benefit exceeds the year's income without it
# the one table that prints 2021 without Roche (FY2022 20-F) also removes the company's yearly share of Roche's income, and is basic
ROCHE_EPS = cells(quote(PA[2022], next(l for l in text(PA[2022]).split("\n") if label(l) == "Basic earnings per share (USD)" and cells(l) == [10.71, -0.35, -6.50, 3.86])))
find(PA[2022], r"Results excluding impacts from the divestment of our Roche investment")
quote(PA[2022], next(l for l in text(PA[2022]).split("\n") if "Our Roche investment impacts excluding the divestment gain | Gain on divestment of our investment in Roche" in l))


def usa(fy):
    """The segment note's sales by country: (US this year, US last year, total this year, total last year)."""
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "United States" and len(cells(l)) >= 9)
    j = next(j for j in range(i, i + 12) if label(lines[j]) in ("Group", "Total"))
    u, t = cells(quote(PA[fy], lines[i])), cells(quote(PA[fy], lines[j]))
    assert abs(u[0] / t[0] * 100 - u[1]) < 0.51, (fy, u, t)
    return u[0], u[2], t[0], t[2]


AREAS = ("Cardiovascular, renal and metabolic", "Immunology", "Neuroscience", "Oncology", "Established brands")


def divisions(fy):
    """Net sales by division (to FY2022) or, for the single segment since, by core therapeutic area and established brands: [name, $B, growth];
    the first table whose rows add to the total beneath them."""
    lines = text(PA[fy]).split("\n")
    names = ("Innovative Medicines", "Sandoz") if fy <= 2022 else AREAS
    ends = ("Net sales to third parties", "Net sales to third parties from continuing operations") if fy <= 2022 else ("Total net sales from continuing operations 3", "Total net sales from continuing operations")
    name = lambda l: re.sub(r" \d$", "", label(l))          # a footnote mark
    for j, l in enumerate(lines):
        if name(l) != names[0] or len(cells(l)) < 2:
            continue
        rs = [x for x in lines[j:j + 7] if name(x) in names and len(cells(x)) >= 2]
        end = next((x for x in lines[j:j + 9] if label(x) in ends and len(cells(x)) >= 2), None)
        if end and cells(end)[0] > 40000 and abs(sum(cells(x)[0] for x in rs) - cells(end)[0]) < 1.5:
            quote(PA[fy], end)
            out = [[name(x), round(cells(x)[0] / 1000, 3), pct(*cells(quote(PA[fy], x))[:2])] for x in rs]
            assert len(out) == len(names) and cells(end)[0] == usa(fy)[2], (fy, out)
            return sorted(out, key=lambda g_: -g_[1])
    sys.exit(f"FY{fy}: no divisions")


Q4REL = {2021: ("NT81", "0001370368-22-000009"), 2022: ("NT86", "0001370368-23-000008"), 2023: ("NT92", "0001370368-24-000007"),
         2024: ("NT97", "0001370368-25-000007"), 2025: ("NT102", "0001114448-26-000007")}
DIV, PAID_USD = {}, {}
for fy in ANNUAL:                                           # the year's dividend: CHF per share, dollars per ADS as that 20-F translates it
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "Dividend (CHF) 2")
    chf, usd = cells(quote(PA[fy], lines[i])), cells(quote(PA[fy], lines[i + 1]))
    assert label(lines[i + 1]) == "Dividend (USD) 3" and len(chf) == len(usd) == 3
    rate = find(PA[fy], rf"3 Translated into US dollars at the December 31, {fy}, rate of USD (\d\.\d+) to the Swiss franc\.").group(1)
    assert abs(chf[0] * float(rate) - usd[0]) < 0.0051, (fy, chf, rate, usd)
    DIV[fy] = (chf[0], usd[0], f"the dividend for {fy}, CHF {chf[0]:.2f} a share, ${usd[0]:.2f} per ADS as the FY{fy} 20-F translates it")
    for k in (1, 2):                                        # the two years before, at the rate of the payment date: for audit of the price data's dividends
        assert PAID_USD.setdefault(fy - k, usd[k]) == usd[k]
PATENT = (r"Loss of intellectual property protection and the introduction of generic or biosimilar competition for a patented branded medicine in a country "
          r"typically result in a significant %sreduction in net sales and operating income for the branded product\.")
WHY = {fy: [PATENT % ("and rapid " if fy <= 2022 else "")] for fy in ANNUAL}
LINE_2 = r" on the SIX Swiss Exchange second trading line"
RETURN = {2021: r"In 2021, Novartis repurchased a total of 30\.7 million shares for USD 2\.8 billion" + LINE_2,
          2022: r"In 2022, Novartis repurchased a total of 126\.2 million shares for USD 10\.8 billion" + LINE_2,
          2023: r"In 2023, Novartis repurchased a total of 87\.5 million shares for USD 8\.4 billion" + LINE_2 + r"\.",
          2024: r"In 2024, Novartis repurchased a total of 77\.5 million shares for USD 8\.3 billion" + LINE_2 + r"\.",
          2025: r"In 2025, Novartis repurchased a total of 77\.6 million shares for USD 8\.9 billion" + LINE_2 + r"\."}
LINE = {fy: "prescription medicines and generics" if fy <= 2022 else "prescription medicines" for fy in ANNUAL}
HIGH = r"high-value(?:, innovative)? medicines that alleviate society’s greatest disease burdens through technology leadership in "
SELF_Q = {2021: r"Our strategy is to build a focused medicines company powered by technology leadership in research and development, world-class commercialization, "
                r"global access and data science\.",
          2022: r"Our strategy is to deliver " + HIGH + r"research and development \(R&D\) and novel access approaches\.",
          **{fy: r"Our strategy is to (?:focus on|deliver) " + HIGH + r"R&D and novel access approaches\." for fy in (2023, 2024, 2025)}}
SCOPES = {"CLOUD": ("on-premise hardware, storage, legacy databases and data-center outsourcing", "cloud"),
          "ECOMMERCE": ("physical retail, malls, grocery and distribution", "e-commerce"),
          "STREAMING": ("linear TV networks and pay-TV bundles", "streaming"),
          "ENERGY_TRANSITION": ("oil, gas and coal reserves and refining", None),
          "EV": ("combustion-engine powertrains, auto parts suppliers and fuel retail", "electric vehicle"),
          "CRYPTO": ("payments networks, banks, exchanges and remittance", "cryptocurrency"),
          "GENAI": ("software seats, IT services and BPO hours, professional information, search, education content and mobility", "generative"),
          "GLP1": ("snacks, beverages, and sleep-apnea, diabetes and cardio devices", "GLP-1")}
CLIMATE_Q = {2021: r"Climate change and increased risk of major natural disasters", 2022: r"Impact of climate change and increased risk of major natural disasters",
             2023: r"Failure to manage physical and transition risks from climate change", 2024: r"Failure to manage physical and transition risks from climate change",
             2025: r"Failure to manage risks from climate change and natural disasters"}
# the company's words on artificial intelligence: a tool of its own research and operations, and a risk to that work, never a substitute for its medicines
AI_Q = {2021: r"applying artificial intelligence and other technologies to the challenge of discovering new medicines", 2022: r"Digital & Artificial Intelligence Compliance",
        2023: r"We invest in new businesses, products, services and technologies, including artificial intelligence \(AI\), to achieve our goals, operate our business and "
              r"reduce the time, effort and expense associated with identifying, developing and commercializing new products\.",
        2024: r"If we fail to keep pace with technological changes in our industry, including through the use of new and disruptive technologies such as artificial "
              r"intelligence \(AI\), we may experience lower revenues and lower margins\.",
        2025: r"developing artificial intelligence capabilities across our value chain"}
OLD = ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI")
LIVE = {fy: OLD + (("GLP1",) if fy >= 2022 else ()) for fy in ANNUAL}


def theme_reads(fy):
    """Each theme live while the vintage is in force, read on that 20-F's own words (exhibits included)."""
    docs = glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))
    me, out = find(PA[fy], SELF_Q[fy]).group(0), {}
    for k in LIVE[fy]:
        scope, word = SCOPES[k]
        s_ = f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company says '{me}', "
        if word:
            assert docs and not any(re.search(rf"\b{word[:-1] if word.endswith('y') else word}", norm(text(q_)), re.I) for q_ in docs), (fy, word)
            s_ += f"does not contain the {'term' if ' ' in word else 'word'} '{word}'"
            if k == "GENAI":
                s_ += f" and speaks of artificial intelligence only for its own work ('{find(PA[fy], AI_Q[fy]).group(0)}')"
            if k == "GLP1":
                assert not any(re.search(r"\b(obesity|weight.loss)\b", norm(text(q_)), re.I) for q_ in docs), fy
                s_ += " or 'obesity'"
        else:
            assert not re.search(r"(?i)fossil fuel", text(PA[fy])), fy
            s_ += f"names climate change as a physical risk to its own business and supply ('{find(PA[fy], CLIMATE_Q[fy]).group(0)}'), not to a product"
        out[k] = {"in_scope": False, "acknowledged": False, "reading": s_}
    return out


def vintage_eps(y, fy):
    """(continuing operations, total) of year y as the FY{fy} vintage has it."""
    f = [f for f in S.get(y, {}) if f <= fy]
    return (S[y][max(f)]["eps"], S[y][max(f)]["total"]) if f else (V20["eps_normalized"][str(y)], V20["eps_statutory"][str(y)])


def out_note(eps, src):
    """Why 2021 has no place in the EPS history: the mirror of the distorted-year test (retro/README.md, method r2)."""
    return (f"reported ${eps:.2f} ({src}) holds the ${ROCHE_GAIN:,.0f}M gain on the sale of the shares in Roche, more than the year's income without it, and no filing "
            "prints an EPS figure without that gain alone")


def eps_why(fy):
    pairs = [(y, *vintage_eps(y, fy)) for y in range(fy - 9, fy + 1)]
    s_ = ("diluted earnings per share of continuing operations in dollars (one ADS is one share), IFRS as reported, each year from the latest filing that "
          "reports it: ")
    if fy >= 2023:
        s_ += ("from 2021 without Sandoz, which the FY2023 20-F reports as discontinued operations after its distribution to shareholders on 2023-10-04, and with it to 2020; ")
    s_ += "from 2015 without Alcon, distributed to shareholders on 2019-04-09" + (", and with it to 2014" if fy <= 2023 else "")
    if fy <= 2023:
        s_ += "; without the Vaccines, OTC and Animal Health businesses throughout"
    if any(e != t for _, e, t in pairs):
        s_ += ". The Group's total diluted EPS where it differs: " + ", ".join(f"{y} ${t:.2f}" for y, e, t in pairs if e != t)
    if fy <= 2024:
        s_ += ". The total of 2015 holds the $10,766M net income of the portfolio transactions of that year, that of 2019 the $4,691M gain on the distribution of Alcon"
    else:
        s_ += ". The total of 2019 holds the $4,691M gain on the distribution of Alcon"
    if fy >= 2023:
        s_ += f", that of 2023 the ${GAINSDZ:,.0f}M gain on the distribution of Sandoz"
    s_ += (". 2018 is kept as reported with the USD 5.7 billion net gain on the stake in the GSK consumer healthcare joint venture: no filing prints an EPS figure "
           f"without that gain alone. 2021 is excluded: {out_note(vintage_eps(2021, fy)[0], f'FY{max(f for f in S[2021] if f <= fy)} 20-F')}")
    if fy >= 2022:
        s_ += (f" (the FY2022 20-F's basic ${ROCHE_EPS[-1]:.2f} 'excluding impacts from the divestment of our Roche investment' also leaves out the yearly share of "
               "Roche's income)")
    return s_ + (". The company's core EPS also removes recurring amortization of intangible assets, so it is not a figure excluding only one-offs and is shown only")


def vintage(fy):
    p = PA[fy]
    eps, tot, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k, f = str(y), [f for f in S.get(y, {}) if f <= fy]
        eps[k], tot[k] = vintage_eps(y, fy)
        if f:
            rev[k], src[k] = round(S[y][max(f)]["sales"] / 1000, 3), AID[max(f)]
        else:                                               # older than every table of this range: the FY2020 vintage's figure and source
            rev[k], src[k] = V20["revenue_usd_b"][k], V20["eps_sources"][k]
        if k in V20["diluted_shares_m"]:
            sh[k], shsrc[k] = V20["diluted_shares_m"][k], V20["shares_sources"][k]
        else:
            g = min(g for g in SH if g <= fy and y in SH[g])
            sh[k], shsrc[k] = SH[g][y], AID[g]
    gone = {"2021": out_note(eps.pop("2021"), f"FY{max(f for f in S[2021] if f <= fy)} 20-F")}
    r, f2 = S[fy][fy], f"FY{fy % 100:02d}"
    x, cogs = r["tax"], COGS[fy]
    ocf = row(p, r"Net cash flows from operating activities" + CONT, 3)[0]
    capex = -row(p, r"Purchases? of property, plant and equipment", 3)[0]
    cash = row(p, "Cash and cash equivalents at December 31", 3)[0]
    us, us0, gt, gt0 = usa(fy)
    assert (gt, gt0) == (r["sales"], S[fy - 1][fy]["sales"]), fy
    chf, usd, div_note = DIV[fy]
    sales_name = "net sales " + ("to third parties" if fy <= 2022 else "from continuing operations")
    out = {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s_: int(s_[2:])),
        "company": "Novartis AG", "exchange": "NYSE", "listed_symbol": "NVS", "fy_label": f2,
        "business_line": LINE[fy] + " (American Depositary Shares, each representing one share)",
        "eps_statutory": tot, "eps_normalized": eps, "eps_excluded": gone, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": "net sales " + ("to third parties from continuing operations (from 2015 without Alcon)" if fy <= 2022 else
                                         "from continuing operations (from 2021 without Sandoz; from 2015 without Alcon)"),
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted weighted average shares, millions, without the shares of the employee foundation in every year",
        "pe_window_start": "1999-01-01", "normalization": eps_why(fy),
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(r["pretax"] / r["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} income before taxes ${r['pretax']:,.0f}M / {sales_name} ${r['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((r["sales"] - cogs) / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], S[fy - 1][fy]["sales"]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(gt - us, gt0 - us0),
        "tax_rate": round(x / r["pretax"], 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${r['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf - capex) / 1000, 2),
        "fcf_note": f"net cash flows from operating activities ${ocf:,.0f}M less purchases of property, plant and equipment ${capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": usd, "dividend_note": div_note,
        "cash_return_text": f"'{find(p, RETURN[fy]).group(0)}' (FY{fy} 20-F)",
        "groups": divisions(fy),
        "groups_basis": (f"{f2} net sales by division (FY{fy} 20-F)" if fy <= 2022 else
                         f"{f2} net sales by core therapeutic area and established brands (FY{fy} 20-F, continuing operations, one reporting segment)"),
        "why": "; ".join(f"'{find(p, w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
        "theme_reads": theme_reads(fy),
    }
    return out


VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 2. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [("Q4 2021", "NT81", "0001370368-22-000009", "2022-02-02", "Q1 2022 print (late April)"),
       ("Q1 2022", "NT83", "0001370368-22-000038", "2022-04-26", "Q2 2022 print (mid-July)"),
       ("Q2 2022", "NT84", "0001370368-22-000059", "2022-07-19", "Q3 2022 print (late October)"),
       ("Q3 2022", "NT85", "0001370368-22-000077", "2022-10-25", "Q4 2022 print (late January)"),
       ("Q4 2022", "NT86", "0001370368-23-000008", "2023-02-01", "Q1 2023 print (late April)"),
       ("Q1 2023", "NT88", "0001370368-23-000046", "2023-04-25", "Q2 2023 print (mid-July)"),
       ("Q2 2023", "NT89", "0001370368-23-000059", "2023-07-18", "Q3 2023 print (late October)"),
       ("Q3 2023", "NT91", "0001370368-23-000068", "2023-10-24", "Q4 2023 print (late January)"),
       ("Q4 2023", "NT92", "0001370368-24-000007", "2024-01-31", "Q1 2024 print (late April)"),
       ("Q1 2024", "NT94", "0001370368-24-000017", "2024-04-23", "Q2 2024 print (mid-July)"),
       ("Q2 2024", "NT95", "0001370368-24-000019", "2024-07-18", "Q3 2024 print (late October)"),
       ("Q3 2024", "NT96", "0001370368-24-000022", "2024-10-29", "Q4 2024 print (late January)"),
       ("Q4 2024", "NT97", "0001370368-25-000007", "2025-01-31", "Q1 2025 print (late April)"),
       ("Q1 2025", "NT99", "0001370368-25-000010", "2025-04-29", "Q2 2025 print (mid-July)"),
       ("Q2 2025", "NT100", "0001370368-25-000012", "2025-07-17", "Q3 2025 print (late October)"),
       ("Q3 2025", "NT101", "0001114448-25-000003", "2025-10-28", "Q4 2025 print (late January)"),
       ("Q4 2025", "NT102", "0001114448-26-000007", "2026-02-04", "Q1 2026 print (late April)"),
       ("Q1 2026", "NT104", "0001114448-26-000010", "2026-04-28", "Q2 2026 print (mid-July)"),
       ("Q2 2026", "NT105", "0001114448-26-000012", "2026-07-21", "Q3 2026 print (late October)"),
       ("Q3 2026", "NT106", "0001114448-26-000014", "2026-10-27", "Q4 2026 print (late January)")]
assert {q[3:]: (sid, acc) for q, sid, acc, *_ in REL if q[1] == "4"} == {str(k): v for k, v in Q4REL.items()}
BOARD = r"The Novartis Board of Directors proposes a dividend payment of CHF %s per share for %s, up %s%% from CHF %s per share in the prior year"
BUY = r"Novartis repurchased (?:a total of )?%s on the SIX Swiss Exchange second trading line"
SPAN = {"1": "In Q1 %s, ", "2": "During the first half of %s, ", "3": "During the first nine months of %s, "}
BOUGHT = {"Q1 2022": ("31.2", "2.7"), "Q2 2022": ("61.7", "5.4"), "Q3 2022": ("94.2", "8.1"), "Q1 2023": ("31.5", "2.8"), "Q2 2023": ("61.3", "5.8"),
          "Q3 2023": ("74.9", "7.2"), "Q1 2024": ("10.3", "1.0"), "Q2 2024": ("26.7", "2.7"), "Q3 2024": ("52.7", "5.7"), "Q1 2025": ("24.8", "2.6"),
          "Q2 2025": ("48.8", "5.3"), "Q3 2025": ("66.4", "7.5"), "Q1 2026": ("10.4", "1.6"), "Q2 2026": ("18.2", "2.8"), "Q3 2026": ("30.9", "4.7")}
RETQ = {q: SPAN[q[1]] % q[-4:] + BUY % re.escape(f"{n} million shares for USD {b} billion") for q, (n, b) in BOUGHT.items()}
PAID = {2021: ("3.10", "3.3", "3.00"), 2022: ("3.20", "3.2", "3.10"), 2023: ("3.30", "3.1", "3.20"), 2024: ("3.50", "6.1", "3.30"), 2025: ("3.70", "5.7", "3.50")}
for y, (a, g_, b) in PAID.items():
    assert float(a) == DIV[y][0]
    RETQ[f"Q4 {y}"] = BOARD % (re.escape(a), y, re.escape(g_), re.escape(b))
ORD = {"1": "First quarter", "2": "Second quarter", "3": "Third quarter", "4": "Fourth quarter"}
KEYS = {"sales": r"Net sales( to third parties)?" + CONT, "cogs": r"Cost of goods sold", "pretax": r"Income before taxes" + CONT, "tax": r"Taxes|Income taxes",
        "shares": r"Weighted average number of shares outstanding [–-] Diluted \(million\)",
        "eps": r"Diluted earnings per share" + CONT + r" \(USD\)\s?(\d|\(1\))?"}


def figures(l, noted, head):
    """The figures of a statement row without its note number: the header names the columns, and only rows with a note fill the first."""
    c, n = cells(l), len(head.split("|")) - 1
    return c[1:] if noted and len(c) == n else c


def block(p, period, sales=None):
    """The consolidated income statement whose own heading line is period: {name: [this period, year ago]}; the first line of net sales is that
    to third parties, or the one named."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if re.fullmatch(r"Consolidated income statements( \(unaudited\))?", l.strip()) and any(x.lower().startswith(period.lower()) for x in lines[j + 1:j + 3]):
            out, noted = {}, "| Note |" in lines[j + 2]
            for x in lines[j + 1:j + 46]:
                for k, pat in KEYS.items():
                    if k not in out and re.fullmatch(sales if k == "sales" and sales else pat, label(x)) and len(cells(x)) >= 2:
                        out[k] = figures(quote(p, x), noted, lines[j + 2])[:2]
                if len(out) == len(KEYS):
                    return out
    sys.exit(f"{p}: no block {period}")


def geo(p, s, s0):
    """The regional table of the period whose total row is s against s0: (US row, total row)."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if label(l) == "Total" \
                and len(cells(l)) == 6 and cells(l)[:2] == [s, s0]:
            i = max(i for i in range(j) if label(lines[i]) in ("US", "United States") and len(cells(lines[i])) == 6)
            assert j - i <= 4
            return cells(quote(p, lines[i])), cells(quote(p, l))
    sys.exit(f"{p}: no sales by region for {s}")


LC_LABELS = r"Net sales( to third parties)?( from continuing operations)?|Group Total|Total|Total continuing operations|Continuing operations"


def lc_of(ps, s, s0):
    """Net sales growth in constant currencies as the release prints it beside the growth in dollars."""
    g, out = math.floor((s / s0 - 1) * 100 + 0.5), {}
    for p in ps:
        for l in text(p).split("\n"):
            c = cells(l)
            if re.fullmatch(LC_LABELS, label(l)) and c[:2] == [s, s0] and len(c) >= 4 and (c[2] or 0) == g and abs(c[3] or 0) < 30 and l.count("|") >= 4:
                out.setdefault(c[3] or 0.0, (p, l))
    return g, out


def core(ps):
    """The company's core basic EPS from the key figures at the head of the financial report: (this quarter, year ago), (the year to date, year ago)."""
    rs = [l for l in text(ps[-1]).split("\n") if re.fullmatch(r"Core (basic )?(EPS|earnings per share)" + CONT + r" \(USD\)\s?\d?" + CONT + r"\s?\d?", label(l)) and len(cells(l)) in (4, 7, 8)]
    rs = [l for l in rs if "continuing" in label(l)] or rs  # the releases of Q3 2023 to Q4 2024 also print the total with Sandoz
    if len(cells(rs[0])) == 7:                              # 2022: this period, the year before without Roche, two rates, the year before as reported, two rates
        rs = [r for r in rs if len(cells(r)) == 7]          # one table for the quarter, one for the year to date
        assert len(rs) == (1 if rs[0] == rs[-1] else 2), rs
        out = [(cells(quote(ps[-1], r))[0], cells(r)[4]) for r in (rs[0], rs[-1])]
    else:
        c = cells(quote(ps[-1], rs[0]))
        assert len(c) in (4, 8), rs[0]
        out = [tuple(c[:2]), tuple(c[-4:-2])]
    assert all(0.5 < x < 9.5 for pair in out for x in pair) and out[1][0] >= out[0][0], (rs[0], out)
    return out


def raw_of(p):
    return {"sales": p["raw"]["rev_m"], "cogs": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "eps": p["eps_q"]}


PREV = {p["quarter"]: raw_of(p) for p in BASE["prints"]}
PREV_US = {p["quarter"]: p["raw"]["us_m"] for p in BASE["prints"]}
# the year-ago columns that differ from the year-ago release's own, and why
DISC = "without Sandoz, a discontinued operation after its distribution to shareholders on 2023-10-04"
RESTATE_WHY = {q_: DISC for q_ in ("Q3 2023", "Q4 2023", "Q1 2024", "Q2 2024")}
ROCHE_N = r"Net income was USD 16\.3 billion, benefiting from the Roche divestment gain of USD 14\.6 billion\."
GAINQ = {"Q4 2021": (ROCHE_N, "the quarter's income before taxes includes the gain on the shares in Roche:"),
         "Q4 2022": (r"Net income was USD 1\.5 billion \(-91%, -90% cc\), impacted by Roche income in the prior year of USD 14\.6 billion\.",
                     "the year-ago quarter's income before taxes includes the gain on the shares in Roche:"),
         "Q3 2026": (r"including a USD 1\.9 billion partial impairment charge of the del-desiran IPR&D asset", "the quarter's research and development expense is higher,")}
US_MOVED = {}
CORE_PRIOR = {}
PRINTS, CARRIERS, PP, CORE_FY, DIFFS = [], {}, {}, {}, {}
for q, sid, acc, day, nxt in REL:
    ps = [path(acc, "EX-99__*99_1.rows.txt"), path(acc, "EX-99__*99_2.rows.txt")]           # the release and its financial report
    PP[q], p = ps, ps[-1]
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    dateline = find(ps[0], rf"Basel, {d.strftime('%B')} {d.day}, {d.year}").group(0)        # the release's own dateline
    furnished, filed = dated(acc)
    assert day == furnished and day in DAYS
    friday = d.weekday() == 4                               # Monday to Thursday: the week's model is dated a later day; the Q4 2024 release came
    assert (d.weekday() < 4 or friday and q == "Q4 2024") and (not friday or "before the open" in filed)     # out on a Friday, before New York opened
    term = "constant currencies"
    SOURCES[sid] = {"published": day, "filed": f"released {day} (dateline '{dateline}'); the text is read in the company's Form 6-K",
                    "title": f"Novartis {q} results release ({d.strftime('%B')} {d.day}, {d.year})", "url": url_for(acc, ps[0]),
                    "supports": f"{q} net sales, sales by region, cost of goods sold, income before taxes, earnings per share, growth in {term}, outlook; "
                                f"the statements in its financial report, {url_for(acc, p)}"}
    CARRIERS[q] = {"release": sid, "released": day, "accession": acc, "accepted": filed}
    b = block(p, ORD[qn])
    (s, s0), (c, c0), (t, t0), e, sh = b["sales"], [-x for x in b["cogs"]], b["pretax"], b["eps"], b["shares"]
    g, lcs = lc_of(ps, s, s0)
    assert len(lcs) == 1, (q, g, lcs)
    lc, lc_row = next(iter(lcs.items()))
    quote(*lc_row)
    lc_note = f"net sales {lc:+.0f}% in {term}, {g:+.0f}% in dollars, as the {q} release prints them"
    yago = f"{q[:2]} {fy - 1}"
    was, now = PREV[yago], {"sales": s0, "cogs": c0, "pretax": t0, "eps": e[1]}
    diff = {k: (was[k], now[k]) for k in was if abs(was[k] - now[k]) > 1e-9}
    DIFFS[q] = diff
    assert bool(diff) == (q in RESTATE_WHY), (q, diff)
    PREV[q] = {"sales": s, "cogs": c, "pretax": t, "eps": e[0]}
    us, tot = geo(p, s, s0)
    US_MOVED[q] = (PREV_US[yago], us[1])
    PREV_US[q] = us[0]
    raw_geo = {"geo_total_m": tot[0], "geo_total_prior_m": tot[1], "us_m": us[0], "us_prior_m": us[1], "intl_m": tot[0] - us[0], "intl_prior_m": tot[1] - us[1]}
    us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
    geo_note = (f"US ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${tot[0] - us[0]:,.0f}M against "
                f"${tot[1] - us[1]:,.0f}M (as reported in dollars; the release's net sales by region)")
    (cq, cy) = core(ps)
    gm, gm0, pm, pm0 = (s - c) / s * 100, (s0 - c0) / s0 * 100, t / s * 100, t0 / s0 * 100
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": (f"dated '{dateline}', a Friday; public before the open (Form 6-K accepted {filed})" if friday else
                           f"dated '{dateline}'; the week's model is dated a later trading day, so the hour plays no part"),
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], **raw_geo},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": us_g, "intl_pct": in_g, "geo_note": geo_note,
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": lc, "lc_term": term,
          "lc_note": lc_note,
          "cash_return_text": f"'{find(ps, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": (f"diluted EPS ${e[0]:.2f} against ${e[1]:.2f}; the company's core basic EPS ${cq[0]:.2f} against ${cq[1]:.2f} (shown only)")}
    notes = []
    if q in ("Q3 2023", "Q4 2023"):
        notes.append("the figures are the continuing operations', without Sandoz")
    if q in RESTATE_WHY:
        notes.append(f"the {fy - 1} column is restated {RESTATE_WHY[q]} (as first published: net sales ${was['sales']:,.0f}M, income before taxes "
                     f"${was['pretax']:,.0f}M, diluted EPS ${was['eps']:.2f}); each change is measured within this release")
    if q in GAINQ:
        notes.append(f"{GAINQ[q][1]} '{find(ps, GAINQ[q][0]).group(0)}'")
    if notes:
        pr["note"] = "; ".join(notes)
    if qn == "4":
        a = block(p, "Full year")
        (s, s0), (c, c0), (t, t0), (x, x0), e, sh = a["sales"], [-v for v in a["cogs"]], a["pretax"], [-v for v in a["tax"]], a["eps"], a["shares"]
        assert (e[0], s, t, x, sh[0]) == (S[fy][fy]["eps"], S[fy][fy]["sales"], S[fy][fy]["pretax"], S[fy][fy]["tax"], SH[fy][fy]), (q, e, s, sh, x)
        # the Q4 2023 release prints 2022 without Sandoz at $2.75, the 20-F of the same day at $2.76: the vintage takes the 20-F's
        assert (e[1], s0) == ({"Q4 2023": 2.75}.get(q, S[fy - 1][fy]["eps"]), S[fy - 1][fy]["sales"]), (q, "the year before differs from the 20-F")
        us, tot = geo(p, s, s0)
        us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
        v = next(v for v in VINTAGES if v["fy_label"] == f"FY{fy % 100:02d}")
        assert (us_g, in_g) == (v["prev_fy_us_pct"], v["prev_fy_intl_pct"]), (q, us_g, in_g)             # the 20-F repeats the release
        CORE_FY[fy], CORE_PRIOR[str(fy - 1)], f2 = cy[0], cy[1], f"FY{fy % 100:02d}"
        gone = fy == 2021
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": None if gone else e[0],
                           **({"excluded_note": out_note(e[0], f"{q} release")} if gone else {}),
                           "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} is excluded" if gone else f"{f2} ${e[0]:.2f} from the {q} release", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} income before taxes ${t:,.0f}M / net sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": us_g, "intl_pct": in_g,
                           "tax_rate": round(x / t, 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${t:,.0f}M"}
        assert SOURCES[sid]["published"] == SOURCES[AID[fy]]["published"]       # the 20-F of the same day carries the year
    PRINTS.append(pr)
assert sorted(CORE_FY) == [2021, 2022, 2023, 2024, 2025], CORE_FY

# ═══ 3. The outlook: words in every release of the range ═════════════════════════════════════════════════════════════════════════
GRP = r"Group \| Sales expected to grow mid single digit"
INCL = r"Novartis incl\. Sandoz \(IM \+ Sandoz \+ Corporate\)\* \| Sales expected to grow %s"          # the Group as it stood on the day, Sandoz included
ROW = r"Net sales \| Expected to grow %s"
OUTLOOK = [("Q4 2021", 2022, GRP), ("Q1 2022", 2022, GRP), ("Q2 2022", 2022, GRP), ("Q3 2022", 2022, GRP),
           ("Q4 2022", 2023, INCL % "low-to-mid single digit"), ("Q1 2023", 2023, INCL % "mid-single digit"), ("Q2 2023", 2023, INCL % "high single digit"),
           ("Q3 2023", 2023, ROW % "high single digit"),
           ("Q4 2023", 2024, ROW % "mid single digit"), ("Q1 2024", 2024, ROW % "high single to low double-digit"),
           ("Q2 2024", 2024, ROW % "high single to low double-digit"), ("Q3 2024", 2024, ROW % "low double-digit"),
           ("Q4 2024", 2025, ROW % "mid- to high-single digit"), ("Q1 2025", 2025, ROW % "high single-digit"), ("Q2 2025", 2025, ROW % "high single-digit"),
           ("Q3 2025", 2025, ROW % "high single-digit"),
           ("Q4 2025", 2026, ROW % "low single-digit"), ("Q1 2026", 2026, ROW % "low single-digit"), ("Q2 2026", 2026, ROW % "low single-digit"),
           ("Q3 2026", 2026, ROW % "low single-digit")]
GUIDES = []
for q, fy, pat in OUTLOOK:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    w = find(PP[q], pat).group(0).replace(" | ", ": ")      # a table's two cells, read as one line
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "words": w}
    GUIDES.append(gd)

# ═══ 4. The Sandoz spin-off, and the closes against the company's own ADR prices ═════════════════════════════════════════════════
SPIN = ("NT90", "0001171843-23-006034")
ps_ = path(SPIN[1], "6-K__*.rows.txt")
pub, filed = dated(SPIN[1])
assert pub == "2023-10-04" and "before the open" in filed
SOURCES[SPIN[0]] = {"published": pub, "filed": filed, "title": "Novartis executes Sandoz Spin-off (Form 6-K)", "url": url_for(SPIN[1], ps_),
                    "supports": "the distribution of Sandoz Group AG to shareholders and ADR holders: ratio, record date and first trading day"}
Q1_ = find(ps_, r"with each holder receiving one Sandoz share for every five Novartis shares or one Sandoz ADR for every five Novartis ADRs, held at the close of "
                r"business on October 3, 2023\.").group(0)
Q2_ = find(ps_, r"Shares of Sandoz will be listed and commence trading today").group(0)
FACTORS = {dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in _c["events"]["splits"].values()}
assert not [d for d in FACTORS if d > "2019-04-09"], FACTORS      # Yahoo lists no factor of the range
DISTRIBUTIONS = [{
    "published": pub, "effective": "2023-10-04", "yahoo_factor": None, "yahoo_ratio": None, "source": SPIN[0],
    "kind": "spin-off", "of": "Sandoz Group AG", "business_line": "prescription medicines",
    "note": f"the spin-off of Sandoz Group AG, the generics and biosimilars division: '{Q1_}' On 2023-10-04 '{Q2_}' ({SPIN[0]}). Yahoo lists no factor for "
            "it, and the closes before it are the prices as traded (they give the company's own ADR prices), so nothing is undone; the drop stays in the series; "
            "per-share facts are not restated, and the history keeps Sandoz until a filing restates it",
    "eps_note": "Sandoz was distributed to shareholders on 2023-10-04, and no full year without it is public yet",
    "groups_note": "Sandoz distributed to shareholders on 2023-10-04"}]
# the 20-Fs' yearly high, low and year-end closes of the ADR (2020-2025; 2019's leave Alcon out of the days before its spin-off) and each release's
# quarter-end price: Yahoo's closes give every one to the cent, before and after 2023-10-04
ADS, proved = {}, 0
last = lambda y, m: CLOSE[max(d for d in DAYS if d <= f"{y}-{m:02d}-31")]
for fy in ANNUAL:
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "Year-end ADR price (USD)")
    rs = [cells(quote(PA[fy], lines[i + k])) for k in range(3)]
    assert [label(lines[i + k])[:4] for k in range(3)] == ["Year", "High", "Low "]
    for j, y in enumerate(range(fy, fy - 3, -1)):
        if y >= 2020:
            assert ADS.setdefault(y, [r[j] for r in rs]) == [r[j] for r in rs], y
for y, (end, hi, lo) in ADS.items():
    v = [CLOSE[d] for d in DAYS if d.startswith(str(y))]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011 and abs(v[-1] - end) < 0.011, (y, max(v), min(v), v[-1], hi, lo, end)
assert sorted(ADS) == list(range(2020, 2026))
for q, ps in PP.items():
    now = cells(quote(ps[-1], next(l for l in text(ps[-1]).split("\n") if label(l) == "ADR price (USD)")))[0]
    assert abs(last(q[-4:], 3 * int(q[1])) - now) < 0.011, (q, now)
    proved += 1
assert proved == 20

# ═══ 5. The extended sheet: the base, unchanged, and the 2022-2026 facts appended ═════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"]) and all(v["published"] <= CUT for v in SOURCES.values())
F["sources"] = {**F["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
pubs = [(int(k[2:]), v["published"]) for k, v in F["sources"].items() if int(k[2:]) >= 81]
assert [n for n, _ in pubs] == list(range(81, 107)) and [p for _, p in pubs] == sorted(p for _, p in pubs), "NT81-NT106 in order of publication"
for k, new in zip(LISTS, (VINTAGES, PRINTS, GUIDES, [], DISTRIBUTIONS)):
    F[k] += new
F["release_carriers"] = {**F["release_carriers"], **CARRIERS}
F["sensitivity"] = {**F["sensitivity"], "core_basic_eps_2022_2026": {str(y): v for y, v in CORE_FY.items()},
                    "core_basic_eps_restated_2022_2026": CORE_PRIOR,
                    "basic_eps_2021_without_roche_2022_2026": ROCHE_EPS,
                    "dividend_usd_at_payment_2022_2026": {str(y): v for y, v in sorted(PAID_USD.items())},
                    "income_before_taxes_ifrs_to_core_m_2022_2026": {str(y): v[max(v)] for y, v in sorted(RECON.items())}}
DOC = ("2022-2026 (gen_not_2022.py, appended to the 2008-2021 sheet, every earlier fact unchanged): the FY2021-FY2025 20-Fs, the twenty results releases of "
       "Q4 2021 to Q3 2026 and the release of the Sandoz spin-off (a 'distributions' record without a price factor). EPS stays IFRS diluted, continuing "
       "operations, as reported; 2021 is excluded as distorted by the gain on the Roche shares; core EPS is shown only. Every outlook is in words.")
docs_ = ("_doc", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021")
F = {**{k: F[k] for k in docs_}, "_doc_2022_2026": DOC, **{k: v for k, v in F.items() if k not in docs_}}
for k in BASE0:
    if k in ("sources", "release_carriers", "sensitivity"):
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_not_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("NOT.json reproduced byte for byte" if same else "NOT.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings")
