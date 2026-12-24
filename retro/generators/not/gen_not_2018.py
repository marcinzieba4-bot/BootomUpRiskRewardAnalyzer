#!/usr/bin/env python3
"""
Extend retro/facts/NOT.json (Novartis AG, NYSE: NVS, CIK 1114448; NOT is the series key) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/not/gen_not.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/not/gen_not_2010.py FILINGS_DIR       # 2010-2013 appended
    python3 -I retro/generators/not/gen_not_2014.py FILINGS_DIR       # 2014-2017 appended: the base of this script
    python3 -I retro/generators/not/gen_not_2018.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_not_2018.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1114448 DIR
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2018-01-01 --to 2021-12-31 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (NT1-NT58), vintage, print, guide, dividend and the rule-T block are asserted unchanged, and this script only appends
(NT59-NT80, numbered in order of publication). Every raw figure is read from its own labelled row, every rate is computed, every quoted
sentence is asserted word for word in its own filing. A results release counts from its own dateline, a 20-F from EDGAR's acceptance time
(each came out on the day of the Q4 release). The FY2017 20-F takes its financial statements from the annual report furnished in a 6-K of the
same day, so that text is a source of its own (NT61); from FY2018 the 20-F prints them itself. The Alcon spin-off of 2019-04-09 is a
'distributions' record from the release that set its date (NT67). --check compares the output with the committed sheet, cut back to the
2008-2017 base first.

Later ranges extend this file the same way (a gen_not_2022.py appending to it).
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
CUT = "2021-12-31"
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

LISTS = ("history_vintages", "prints", "guides", "dividends")
START = "2018-01-01"
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds this range's facts (and later ones): cut it back to the 2008-2017 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 58},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in LISTS},
            "sensitivity": {k: v for k, v in BASE["sensitivity"].items() if not k.endswith("_2018_2021")},
            "release_carriers": {k: v for k, v in BASE["release_carriers"].items() if k == "_doc" or v["released"] < START}}
    BASE.pop("_doc_2018_2021", None)
    BASE["distributions"] = [x for x in BASE["distributions"] if x["published"] < START]
assert BASE["distributions"] == []
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < START for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"NT{i}" for i in range(1, 59)], "the 2008-2017 base holds NT1-NT58"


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
# ═══ 1. The annual reports on Form 20-F, FY2017-FY2020 ═══════════════════════════════════════════════════════════════════════════
ANNUAL = {2017: ("NT60", "0001047469-18-000380"), 2018: ("NT66", "0001370368-19-000002"),
          2019: ("NT72", "0001370368-20-000003"), 2020: ("NT77", "0001370368-21-000006")}
AR17 = ("NT61", "0001370368-18-000005")                     # the annual report 2017, whose statements the FY2017 20-F incorporates
COVER_Q = "American Depositary Shares each representing 1 share"
CONT = r"( from continuing operations)?"
PA, AID = {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"Novartis FY{fy} Form 20-F", "url": url_for(acc, PA[fy]),
                    "supports": "selected financial data, " + ("" if fy == 2017 else "income and cash flow statements, balance sheet, ") +
                                "net sales by division" + ("" if fy == 2017 else " and by country, earnings per share note") + ", risk factors, dividends"}
    quote(PA[fy], COVER_Q)                                  # the ratio of ADSs to shares: one to one on each cover
    t_ = [x.start() for x in re.finditer(r"(?i)\bcyclical", norm(text(PA[fy])))]
    assert not t_ or (fy == 2018 and len(t_) == 1), fy       # no 20-F read calls the business cyclical; the FY2018 one uses the word once,
    if t_:                                                  # of its own risk process
        quote(PA[fy], "into a single, continuous, cyclical process")
P17 = path(AR17[1], "EX-99__*.rows.txt")
pub, filed = dated(AR17[1])
assert pub == SOURCES[AID[2017]]["published"]
SOURCES[AR17[0]] = {"published": pub, "filed": filed, "title": "Novartis Annual Report 2017 (excerpts, Form 6-K)", "url": url_for(AR17[1], P17),
                    "supports": "the financial statements the FY2017 20-F incorporates: income and cash flow statements, balance sheet, net sales by country, "
                                "earnings per share note"}
FS = {**PA, 2017: P17}                                      # where each year's financial statements stand
FSID = {**AID, 2017: AR17[0]}
find(PA[2017], r'"Excerpts from Novartis Annual Report 2017" furnished to the SEC on Form 6-K on January 24, 2018')

# Selected financial data, five years each. FY2017, FY2018: with Alcon. FY2019 restates 2015-2018 without Alcon, a discontinued operation from the
# spin-off of 2019-04-09; FY2020 repeats it. Net sales are to third parties throughout
S = {}
for fy in ANNUAL:
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if re.fullmatch("INCOME STATEMENT DATA1?", l.strip()))
    block_ = lines[i:i + 50]
    head_ = next(l for l in (lines[i - 1], lines[i - 2]) if len(re.findall(r"20\d\d", l)) == 5)
    years = [int(y) for y in re.findall(r"20\d\d", quote(PA[fy], head_))]
    assert years == list(range(fy, fy - 5, -1)), (fy, head_)

    def pick(pat, k=0, n=5):
        r = [l for l in block_ if re.fullmatch(pat, label(l)) and len(cells(l)) == n]
        return cells(quote(PA[fy], r[k]))
    a = pick("Net sales to third parties from continuing operations")
    b, x = pick("Income before taxes" + CONT), pick("Taxes")
    j = next(j for j, l in enumerate(block_) if re.fullmatch(r"Diluted earnings per share \((\$|USD)\)", label(l)))
    e, t = (cells(quote(PA[fy], next(l for l in block_[j:] if label(l) == n_))) for n_ in ("Continuing operations", "Total"))
    assert len(e) == len(t) == 5
    for i, y in enumerate(years):
        S.setdefault(y, {})[fy] = dict(sales=a[i], pretax=b[i], tax=-x[i], eps=e[i], total=t[i])
V16 = BASE["history_vintages"][-1]
assert V16["fy_label"] == "FY16"
for y in range(2013, 2017):                                 # the FY2017 and FY2018 20-Fs leave the years as the FY2016 vintage has them
    for f in (2017, 2018):
        if f in S[y]:
            r = S[y][f]
            assert (r["eps"], round(r["sales"] / 1000, 3), r["total"]) == (V16["eps_normalized"][str(y)], V16["revenue_usd_b"][str(y)], V16["eps_statutory"][str(y)]), y
assert S[2017][2017] == S[2017][2018], "the FY2018 20-F restates 2017"
for y, d in S.items():                                      # the total EPS never moves; the continuing EPS moves once, with the FY2019 20-F
    assert len({v["total"] for v in d.values()}) == 1 and len({tuple(v.values()) for f, v in d.items() if f >= 2019}) <= 1, (y, d)
assert [S[y][2019]["eps"] for y in range(2015, 2020)] == [2.72, 2.84, 3.17, 5.46, 3.08]
GAIN15, GAINALC = 10766, 4691
for l in text(PA[2019]).split("\n"):
    if label(l) in ("Net income related to portfolio transformation transactions", "Gain on distribution of Alcon Inc. to Novartis AG shareholders") and cells(l) in ([GAIN15], [GAINALC]):
        quote(PA[2019], l)

SH = {}
for fy in ANNUAL:
    r = next(l for l in text(FS[fy]).split("\n") if re.match(r"Weighted average number of shares (for|in) diluted earnings per share", l) and len(cells(l)) == 3)
    SH[fy] = {fy - j: v for j, v in enumerate(cells(quote(FS[fy], r)))}
for f, d in SH.items():                                     # no 20-F restates a count
    for y, v in d.items():
        assert all(y not in SH[g] or SH[g][y] == v for g in SH), (f, y)
        assert str(y) not in V16["diluted_shares_m"] or abs(V16["diluted_shares_m"][str(y)] - v) <= 0.5, (f, y)

# one-off tests (frozen; the r2 rule and its mirror, net of the year's own one-offs as every such test is read): reported income is neither under half
# nor more than double the income without the listed items other than recurring amortization
RECON, ONEOFF = {}, {}
for fy in ANNUAL:
    want = S[fy][fy]["pretax"]
    r = next(l for l in text(PA[fy]).split("\n") if re.fullmatch("Income before taxes" + CONT, label(l)) and len(cells(l)) == 6
             and cells(l)[0] == want and cells(l)[-1] > 12000)
    c = cells(quote(PA[fy], r))
    assert abs(sum(c[:-1]) - c[-1]) < 1.5, (fy, c)
    RECON[fy] = c                                           # IFRS, amortization, impairments, acquisition or divestment items, other items, core
    items, gains, costs = c[2:-1], -sum(x for x in c[2:-1] if x < 0), sum(x for x in c[2:-1] if x > 0)
    ONEOFF[fy] = {"net": round(c[0] / (c[0] + sum(items)), 3), "gains_only": round(c[0] / (c[0] - gains), 3), "charges_only": round(c[0] / (c[0] + costs), 3)}
    assert all(0.5 < v < 2 for v in ONEOFF[fy].values()), (fy, c, ONEOFF[fy])
GSK_Q = find(PA[2018], r"Net income was USD 12\.6 billion compared to USD 7\.7 billion in the prior year, mainly benefiting from a USD 5\.7 billion net gain from the "
                       r"divestment of our stake in the GSK consumer healthcare joint venture").group(0)
# 2018, the near case: the stake's gain alone, after tax, against the year's net income ($12,614M): 1.82 times the income without it
assert 1.8 < 12614 / (12614 - 5700) < 1.84


def usa(fy):
    """The segment note's sales by country: (US this year, US last year, total this year, total last year)."""
    lines = text(FS[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "United States" and len(cells(l)) >= 9)
    j = next(j for j in range(i, i + 12) if label(lines[j]) == "Group")
    u, t = cells(quote(FS[fy], lines[i])), cells(quote(FS[fy], lines[j]))
    assert abs(u[0] / t[0] * 100 - u[1]) < 0.51, (fy, u, t)
    return u[0], u[2], t[0], t[2]


def divisions(fy):
    """Net sales to third parties by division: [name, $B, growth]; the first table whose rows add to the total beneath them."""
    lines = text(PA[fy]).split("\n")
    names = ("Innovative Medicines", "Sandoz", "Alcon")
    ends = ("Net sales to third parties", "Net sales to third parties from continuing operations")
    name = lambda l: re.sub(r"[(),\d]+$", "", label(l))       # the FY2016 table carries footnote marks
    for j, l in enumerate(lines):
        if name(l) != names[0] or len(cells(l)) < 2:
            continue
        rs = [x for x in lines[j:j + 7] if name(x) in names and len(cells(x)) >= 2]
        end = next((x for x in lines[j:j + 8] if label(x) in ends and len(cells(x)) >= 2), None)
        if end and cells(end)[0] > 40000 and abs(sum(cells(x)[0] for x in rs) - cells(end)[0]) < 1.5:
            quote(PA[fy], end)
            out = [[name(x), round(cells(x)[0] / 1000, 3), pct(*cells(quote(PA[fy], x))[:2])] for x in rs]
            assert len(out) == (3 if fy <= 2018 else 2) and cells(end)[0] == usa(fy)[2], (fy, out)
            return sorted(out, key=lambda g_: -g_[1])
    sys.exit(f"FY{fy}: no divisions")


DIV = {}
for fy in ANNUAL:                                           # the year's dividend: CHF per share, dollars per ADS as that 20-F translates it
    r = next(l for l in text(PA[fy]).split("\n") if re.fullmatch(rf"{fy}(\(1\)| 1)", label(l)) and re.search(r"\| (February|March) 20", l))
    quote(PA[fy], r)
    DIV[fy] = [float(x) for x in re.findall(r"\d\.\d\d", r)][:2]
LOSS = r"oss of market exclusivity for one or more important products has had, and can be expected to continue to have,? a material adverse effect on our results of operations\."
FACE = r"Our products face losses of intellectual property protection\."
WHY = {2017: [r"Our products face important patent expirations and losses of intellectual property protection\.", "L" + LOSS],
       2018: [FACE, "L" + LOSS], 2019: [FACE, "The resulting l" + LOSS],
       2020: [r"Loss of intellectual property protection and the introduction of generic or biosimilar competition for a patented branded medicine typically result in a "
              r"significant and rapid reduction in net sales and operating income for the branded product, because generic or biosimilar manufacturers typically offer "
              r"their versions at sharply lower prices\."]}
RETURN = {2017: r"Novartis announces that it is initiating a share buyback of up to \$5\.0 billion in 2017 under existing shareholder authority\.",
          2018: r"In 2018, Novartis repurchased a total of 23\.3 million shares for USD 1\.9 billion on the SIX Swiss Exchange second trading line under the CHF 10 billion "
                r"share buyback authority approved at the 2016 Annual General Meeting\.",
          2019: r"In 2019, the up to USD 5 billion share buyback announced in June 2018 was completed with a total of 55\.8 million shares for USD 5\.0 billion repurchased "
                r"since the announcement\.",
          2020: r"In 2020, Novartis repurchased a total of 32\.6 million shares for USD 2\.9 billion on the SIX Swiss Exchange second trading line, including 8\.0 million "
                r"shares \(USD 0\.7 billion\) bought back under the up-to USD 2\.5 billion share buyback announced in November 2020"}
LINE = {2017: "prescription medicines, eye care and generics", 2018: "prescription medicines, eye care and generics",
        2019: "prescription medicines and generics", 2020: "prescription medicines and generics"}
FOCUS = r"Our strategy is to build a leading, focused medicines company powered by advanced therapy platforms and data science\."
SELF_Q = {2017: r"Novartis provides healthcare solutions that address the evolving needs of patients and societies worldwide\.",
          2018: r"we use innovative science and digital technologies to create transformative treatments in areas of great medical need\.",
          2019: FOCUS, 2020: FOCUS}
SCOPES = {"CLOUD": ("on-premise hardware, storage, legacy databases and data-center outsourcing", "cloud"),
          "ECOMMERCE": ("physical retail, malls, grocery and distribution", "e-commerce"),
          "STREAMING": ("linear TV networks and pay-TV bundles", "streaming"),
          "ENERGY_TRANSITION": ("oil, gas and coal reserves and refining", None),
          "EV": ("combustion-engine powertrains, auto parts suppliers and fuel retail", "electric vehicle"),
          "CRYPTO": ("payments networks, banks, exchanges and remittance", "cryptocurrency")}
CLIMATE_Q = r"impact of climate change on the environment"
OLD = ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")
LIVE = {2017: OLD, 2018: OLD + ("EV",), 2019: OLD + ("EV", "CRYPTO"), 2020: OLD + ("EV", "CRYPTO")}


def theme_reads(fy):
    """Each theme live while the vintage is in force, read on that 20-F's own words (exhibits, and for FY2017 the annual report, included)."""
    docs = glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt")) + ([P17] if fy == 2017 else [])
    me, out = find(PA[fy], SELF_Q[fy]).group(0), {}
    for k in LIVE[fy]:
        scope, word = SCOPES[k]
        s_ = f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company says '{me}', "
        if word:
            assert docs and not any(re.search(rf"\b{word[:-1] if word.endswith('y') else word}", norm(text(q_)), re.I) for q_ in docs), (fy, word)
            s_ += f"does not contain the {'term' if ' ' in word else 'word'} '{word}'"
        else:
            assert not re.search(r"(?i)fossil fuel", text(PA[fy])), fy
            s_ += f"speaks of the '{find(PA[fy], CLIMATE_Q).group(0)}' only as a cause of business interruption"
        out[k] = {"in_scope": False, "acknowledged": False, "reading": s_}
    return out


def vintage_eps(y, fy):
    """(continuing operations, total) of year y as the FY{fy} vintage has it."""
    f = [f for f in S.get(y, {}) if f <= fy]
    return (S[y][max(f)]["eps"], S[y][max(f)]["total"]) if f else (V16["eps_normalized"][str(y)], V16["eps_statutory"][str(y)])


def eps_why(fy):
    pairs = [(y, *vintage_eps(y, fy)) for y in range(fy - 9, fy + 1)]
    s_ = ("diluted earnings per share of continuing operations in dollars (one ADS is one share), IFRS as reported, each year from the latest filing that "
          "reports it: ")
    if fy <= 2018:
        s_ += ("from 2010 without the Vaccines, OTC and Animal Health businesses, which the FY2014 20-F reports as discontinuing, and with them to 2009; "
               "the revised IAS 19 from 2011")
    else:
        s_ += ("from 2015 without Alcon, which the FY2019 20-F reports as discontinued operations after its distribution to shareholders on 2019-04-09, and with it to "
               "2014; without the Vaccines, OTC and Animal Health businesses throughout; the revised IAS 19 from 2011")
    s_ += ". The Group's total diluted EPS where it differs: " + ", ".join(f"{y} ${t:.2f}" for y, e, t in pairs if e != t)
    s_ += f". The total of 2015 holds the ${GAIN15:,.0f}M net income of the portfolio transactions of that year"
    if fy >= 2019:
        s_ += f", that of 2019 the ${GAINALC:,.0f}M gain on the distribution of Alcon"
    if fy >= 2018:
        s_ += f". 2018 is kept as reported: '{GSK_Q}' (FY2018 20-F), and no filing prints an EPS figure without that gain alone"
    return s_ + (". The company's core EPS (adjusted EPS before the Q3 2009 release) also removes recurring amortization of intangible assets, so it is not a figure "
                 "excluding only one-offs and is shown only" + (". Alcon, Inc. is consolidated from August 25, 2010, and wholly owned from the merger of April 8, 2011"
                                                                if fy <= 2018 else ""))


def vintage(fy):
    p, fs = PA[fy], FS[fy]
    eps, tot, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k, f = str(y), [f for f in S.get(y, {}) if f <= fy]
        eps[k], tot[k] = vintage_eps(y, fy)
        if f:
            rev[k], src[k] = round(S[y][max(f)]["sales"] / 1000, 3), AID[max(f)]
        else:                                               # older than every table of this range: the FY2016 vintage's figure and source
            rev[k], src[k] = V16["revenue_usd_b"][k], V16["eps_sources"][k]
        if k in V16["diluted_shares_m"]:
            sh[k], shsrc[k] = V16["diluted_shares_m"][k], V16["shares_sources"][k]
        else:
            g = min(g for g in SH if g <= fy and y in SH[g])
            sh[k], shsrc[k] = SH[g][y], FSID[g]
    r, f2 = S[fy][fy], f"FY{fy % 100:02d}"
    x = r["tax"]
    assert x == -next(cells(quote(fs, l)) for l in text(fs).split("\n") if label(l) == "Taxes" and len(cells(l)) == 4 and cells(l)[0] == 6)[1], fy
    cogs = -next(cells(quote(fs, l)) for l in text(fs).split("\n") if label(l) == "Cost of goods sold" and len(cells(l)) == 3 and cells(l)[0] < -10000)[0]
    ocf = row(fs, r"(Net c|C)ash flows from operating activities" + CONT, 3)[0]
    capex = -row(fs, r"Purchases? of property, plant (&|and) equipment", 3)[0]
    cash = row(fs, "Cash and cash equivalents at December 31", 3)[0]
    us, us0, gt, gt0 = usa(fy)
    chf, usd = DIV[fy]
    sales_name = "net sales to third parties from continuing operations"
    out = {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy], FSID[fy]}, key=lambda s_: int(s_[2:])),
        "company": "Novartis AG", "exchange": "NYSE", "listed_symbol": "NVS", "fy_label": f2,
        "business_line": LINE[fy] + " (American Depositary Shares, each representing one share)",
        "eps_statutory": tot, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": "net sales from continuing operations" + (
            " (from 2011 to third parties, 2010 with the sales to the businesses since sold)" if fy <= 2018 else
            " (from 2015 without Alcon; from 2011 to third parties, 2010 with the sales to the businesses since sold)"),
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted weighted average shares, millions, without the shares of the employee foundation in every year",
        "pe_window_start": "1999-01-01", "normalization": eps_why(fy),
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(r["pretax"] / r["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} income before taxes ${r['pretax']:,.0f}M / {sales_name} ${r['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((r["sales"] - cogs) / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], S[fy - 1][fy]["sales"]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(gt - us, gt0 - us0),
        "tax_rate": round(x / r["pretax"], 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${r['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf - capex) / 1000, 2),
        "fcf_note": f"cash flows from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": usd, "dividend_note": f"the dividend for {fy}, CHF {chf:.2f} a share, ${usd:.2f} per ADS as the FY{fy} 20-F translates it",
        "cash_return_text": f"'{find(p, RETURN[fy]).group(0)}' (FY{fy} 20-F)",
        "groups": divisions(fy), "groups_basis": f"{f2} net sales by division (FY{fy} 20-F, continuing operations)",
        "why": "; ".join(f"'{find(p, w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
        "theme_reads": theme_reads(fy),
    }
    return out


VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 2. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [("Q4 2017", "NT59", "0001370368-18-000004", "2018-01-24", "Q1 2018 print (late April)"),
       ("Q1 2018", "NT62", "0001370368-18-000023", "2018-04-19", "Q2 2018 print (mid-July)"),
       ("Q2 2018", "NT63", "0001370368-18-000037", "2018-07-18", "Q3 2018 print (late October)"),
       ("Q3 2018", "NT64", "0001370368-18-000045", "2018-10-18", "Q4 2018 print (late January)"),
       ("Q4 2018", "NT65", "0001370368-19-000006", "2019-01-30", "Q1 2019 print (late April)"),
       ("Q1 2019", "NT68", "0001370368-19-000028", "2019-04-24", "Q2 2019 print (mid-July)"),
       ("Q2 2019", "NT69", "0001370368-19-000049", "2019-07-18", "Q3 2019 print (late October)"),
       ("Q3 2019", "NT70", "0001370368-19-000062", "2019-10-22", "Q4 2019 print (late January)"),
       ("Q4 2019", "NT71", "0001370368-20-000007", "2020-01-29", "Q1 2020 print (late April)"),
       ("Q1 2020", "NT73", "0001370368-20-000061", "2020-04-28", "Q2 2020 print (mid-July)"),
       ("Q2 2020", "NT74", "0001370368-20-000069", "2020-07-21", "Q3 2020 print (late October)"),
       ("Q3 2020", "NT75", "0001370368-20-000086", "2020-10-27", "Q4 2020 print (late January)"),
       ("Q4 2020", "NT76", "0001370368-21-000008", "2021-01-26", "Q1 2021 print (late April)"),
       ("Q1 2021", "NT78", "0001370368-21-000041", "2021-04-27", "Q2 2021 print (mid-July)"),
       ("Q2 2021", "NT79", "0001370368-21-000055", "2021-07-21", "Q3 2021 print (late October)"),
       ("Q3 2021", "NT80", "0001370368-21-000072", "2021-10-26", "Q4 2021 print (late January)")]
BOARD = r"The Novartis Board of Directors proposes a dividend payment of CHF %s per share for %s, up %s%% from CHF %s per share in (?:the )?prior year"
BUY = r"Novartis repurchased a total of %s on the SIX Swiss Exchange second trading line"
RETQ = {"Q4 2017": r"Dividend of CHF 2\.80 per share, an increase of 2%, proposed for 2017",
        "Q1 2018": r"the USD 7\.0 billion annual dividend payment",
        "Q2 2018": r"During the first half of 2018, Novartis repurchased 9\.2 million shares \(USD 0\.7 billion\) to mitigate dilution related to participation plans of associates\.",
        "Q3 2018": r"During the first nine months of 2018, Novartis repurchased 7\.2 million shares \(USD 0\.6 billion\) under this buyback",
        "Q4 2018": BOARD % (r"2\.85", 2018, "2", r"2\.80"),
        "Q2 2019": "During the first half of 2019, " + BUY % r"32\.8 million shares for USD 2\.8 billion",
        "Q3 2019": "During the first nine months of 2019, " + BUY % r"60\.3 million shares for USD 5\.4 billion",
        "Q4 2019": BOARD % (r"2\.95", 2019, "4", r"2\.85"),
        "Q1 2020": r"the USD 7\.0 billion annual dividend payment",
        "Q2 2020": r"the USD 7\.0 billion annual dividend payment",
        "Q3 2020": "During the first nine months of 2020, " + BUY % r"14\.7 million shares for USD 1\.3 billion",
        "Q4 2020": BOARD % (r"3\.00", 2020, r"1\.7", r"2\.95"),
        "Q1 2021": "In Q1 2021, " + BUY % r"19\.6 million shares for USD 1\.8 billion",
        "Q2 2021": "During the first half of 2021, " + BUY % r"28\.2 million shares for USD 2\.6 billion",
        "Q3 2021": "During the first nine months of 2021, " + BUY % r"28\.2 million shares for USD 2\.6 billion"}
RETQ["Q1 2019"] = (r"In Q1 2019, Novartis repurchased a total of 2\.2 million shares for USD 0\.2 billion, including 0\.8 million shares \(USD 0\.1 billion\) bought back under "
                   r"the up-to USD 5 billion share buyback announced in June 2018")
ORD = {"1": "First quarter", "2": "Second quarter", "3": "Third quarter", "4": "Fourth quarter"}
KEYS = {"sales": r"Net sales( to third parties)?" + CONT, "cogs": r"Cost of goods sold", "pretax": r"Income before taxes" + CONT, "tax": r"Taxes|Income taxes",
        "shares": r"Weighted average number of shares outstanding [–-] Diluted \(million\)",
        "eps": r"(?:Total d|D)iluted earnings per share" + CONT + r" \(USD\)\s?(\d|\(1\))?"}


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
            i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == 6)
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
    """The company's core basic EPS rows, as pairs (this period, year before): the quarter's has the smallest figure, the year's the largest."""
    all_ = [(tuple(cells(l)[:2]), (p, l)) for p in ps for l in text(p).split("\n")
            if re.fullmatch(r"Core (basic )?EPS" + CONT + r" \(USD\)\s?\d?", label(l)) and len(cells(l)) >= 2]
    own = [x for x in all_ if "continuing" in label(x[1][1])]       # the releases of 2019 and 2020 also print the total with the businesses sold
    rs = sorted(dict(own or all_).items())
    for i in (0, -1):
        quote(*rs[i][1])
    return rs[0][0], rs[-1][0]


def raw_of(p):
    return {"sales": p["raw"]["rev_m"], "cogs": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "eps": p["eps_q"]}


PREV = {p["quarter"]: raw_of(p) for p in BASE["prints"]}
PREV_US = {p["quarter"]: p["raw"]["us_m"] for p in BASE["prints"]}
# the year-ago columns that differ from the year-ago release's own, and why
DISC = "without Alcon, a discontinued operation after its distribution to shareholders on 2019-04-09"
RESTATE_WHY = {q_: DISC for q_ in ("Q1 2019", "Q2 2019", "Q3 2019", "Q4 2019")}
GAINQ = {"Q2 2018": (r"pre-tax gain of USD 5\.8 billion", "the quarter's income before taxes includes the sale of the 36.5% stake in the consumer healthcare joint venture with GSK, a")}
US_MOVED = {}
CORE_PRIOR = {}
PRINTS, CARRIERS, PP, CORE_FY, DIFFS = [], {}, {}, {}, {}
for q, sid, acc, day, nxt in REL:
    ps = [path(acc, "EX-99__*99_1.rows.txt"), path(acc, "EX-99__*99_2.rows.txt")]           # the release and its financial report
    PP[q], p = ps, ps[-1]
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    dateline = find(ps[0], rf"Basel, {d.strftime('%B')} {d.day}, {d.year}").group(0)        # the release's own dateline
    assert day in DAYS and d.weekday() < 4                  # Monday to Thursday: the week's model is dated a later day
    furnished, filed = dated(acc)
    assert day == furnished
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
          "release_time": f"dated '{dateline}'; the week's model is dated a later trading day, so the hour plays no part",
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], **raw_geo},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": us_g, "intl_pct": in_g, "geo_note": geo_note,
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": lc, "lc_term": term,
          "lc_note": lc_note,
          "cash_return_text": f"'{find(ps, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": (f"diluted EPS ${e[0]:.2f} against ${e[1]:.2f}; the company's core basic EPS ${cq[0]:.2f} against ${cq[1]:.2f} (shown only)")}
    notes = []
    if fy == 2019:
        notes.append("the figures are the continuing operations' (Innovative Medicines, Sandoz and Corporate)")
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
        assert (e[1], s0) == (S[fy - 1][fy]["eps"], S[fy - 1][fy]["sales"]), (q, "the year before differs from the 20-F")
        us, tot = geo(p, s, s0)
        us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
        v = next(v for v in VINTAGES if v["fy_label"] == f"FY{fy % 100:02d}")
        assert (us_g, in_g) == (v["prev_fy_us_pct"], v["prev_fy_intl_pct"]), (q, us_g, in_g)             # the 20-F repeats the release
        CORE_FY[fy], CORE_PRIOR[str(fy - 1)], f2 = cy[0], cy[1], f"FY{fy % 100:02d}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} ${e[0]:.2f} from the {q} release", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} income before taxes ${t:,.0f}M / net sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": us_g, "intl_pct": in_g,
                           "tax_rate": round(x / t, 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${t:,.0f}M"}
        assert SOURCES[sid]["published"] == SOURCES[AID[fy]]["published"]       # the 20-F of the same day carries the year
    PRINTS.append(pr)
assert sorted(CORE_FY) == [2017, 2018, 2019, 2020], CORE_FY

# ═══ 3. The outlook: words in every release of the range ═════════════════════════════════════════════════════════════════════════
ROW = r"Net [Ss]ales \| Expected to grow %s \(cc\)"
OUTLOOK = [("Q4 2017", 2018, r"Group net sales in 2018 are expected to grow low to mid single digit \(cc\)"),
           ("Q1 2018", 2018, r"Group net sales in 2018 are expected to grow low to mid single digit \(cc\)"),
           ("Q2 2018", 2018, r"Group net sales in 2018 are expected to grow low to mid-single digit \(cc\)"),
           ("Q3 2018", 2018, r"We have revised upwards our guidance for Group net sales in 2018, which we now expect to grow mid-single digit \(cc\)"),
           ("Q4 2018", 2019, r"Group net sales in 2019 are expected to grow low to mid single digit \(cc\)"),    # the Group structure of that day, with Alcon
           ("Q1 2019", 2019, r"Net sales in 2019 are expected to grow mid-single digit \(cc\)"),
           ("Q2 2019", 2019, r"Net sales revised upwards: expected to grow mid to high-single digit \(cc\)"),
           ("Q3 2019", 2019, r"Net sales revised upwards: expected to grow high-single digit \(cc\)"),
           ("Q4 2019", 2020, r"Net sales: expected to grow mid to high-single digit \(cc\)"),
           ("Q1 2020", 2020, r"Net sales: expected to grow mid to high-single digit \(cc\)"),
           ("Q2 2020", 2020, ROW % "mid single digit"), ("Q3 2020", 2020, ROW % "mid single digit"),
           ("Q4 2020", 2021, ROW % "low to mid single digit"), ("Q1 2021", 2021, ROW % "low to mid single digit"),
           ("Q2 2021", 2021, ROW % "low to mid single digit"), ("Q3 2021", 2021, r"Group \| Sales expected to grow low to mid single digit")]
GUIDES = []
for q, fy, pat in OUTLOOK:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    w = find(PP[q], pat).group(0).replace(" | ", ": ")      # a table's two cells, read as one line
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "words": w}
    GUIDES.append(gd)

# ═══ 4. The Alcon spin-off, and the closes against the last 20-F table of ADS prices ═════════════════════════════════════════════
SPIN = ("NT67", "0001171843-19-001911")
ps_ = path(SPIN[1], "6-K__*.rows.txt")
pub, filed = dated(SPIN[1])
SOURCES[SPIN[0]] = {"published": pub, "filed": filed, "title": "Novartis plans for Alcon spin-off on April 9, 2019 (Form 6-K)", "url": url_for(SPIN[1], ps_),
                    "supports": "the distribution of Alcon Inc. to shareholders and ADS holders: ratio, record and first trading dates"}
Q1_ = find(ps_, r"each Novartis shareholder will receive 1 Alcon share for every 5 Novartis shares/ADRs they hold on April 8, 2019, close of business\.").group(0)
Q2_ = find(ps_, r"first day of trading Novartis shares and ADRs excluding the right to receive Alcon shares").group(0)
Q3_ = find(PP["Q1 2019"], r"the Alcon business was spun-off as a separate public company on April 9, following the shareholder vote on February 28\.").group(0)
FACTORS = {dt.datetime.fromtimestamp(v["date"] + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): [int(v["numerator"]), int(v["denominator"])]
           for v in _c["events"]["splits"].values()}
assert FACTORS["2019-04-09"] == [1116, 1000]
DISTRIBUTIONS = [{
    "published": pub, "effective": "2019-04-09", "yahoo_factor": 1.116, "yahoo_ratio": FACTORS["2019-04-09"], "source": SPIN[0],
    "kind": "spin-off", "of": "Alcon Inc.", "business_line": "prescription medicines and generics",
    "note": f"the spin-off of Alcon Inc., the eye care division: '{Q1_}' 2019-04-09 is the '{Q2_}' ({SPIN[0]}). Yahoo books it as "
            "a 1116:1000 split on that day; it is not a split, so from that date its factor is undone for the days before it and prices stay as traded (the SO, HON, WMB "
            "and COP 'distributions' rule; the drop stays in the series); per-share facts are not restated, and the history keeps Alcon until a filing restates it",
    "eps_note": "Alcon was distributed to shareholders on 2019-04-09, and no full year without it is public yet",
    "groups_note": "Alcon distributed to shareholders on 2019-04-09",
    "later_notes": [{"published": "2019-04-24", "source": "NT68", "note": f"completed: '{Q3_}' (Q1 2019 release)"}]}]
fx = retro_tool.split_factor(_c, "2018-12-31")
ADS = {}
for fy in ANNUAL:
    for l in text(PA[fy]).split("\n"):
        if re.fullmatch(r"20\d\d", label(l)) and len(cells(l)) == 4 and 30 < (cells(l)[0] or 0) < 200:
            quote(PA[fy], l)
            assert ADS.setdefault(int(label(l)), cells(l)[2:]) == cells(l)[2:], l
assert sorted(ADS) == list(range(2013, 2018)), sorted(ADS)  # the 20-Fs from FY2018 print no price table
for y, (hi, lo) in ADS.items():
    v = [CLOSE[d] * fx for d in DAYS if d.startswith(str(y))]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011, (y, max(v), min(v), hi, lo)

# ═══ 5. The extended sheet: the base, unchanged, and the 2018-2021 facts appended ═════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"]) and all(v["published"] <= CUT for v in SOURCES.values())
F["sources"] = {**F["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
pubs = [(int(k[2:]), v["published"]) for k, v in F["sources"].items() if int(k[2:]) >= 59]
assert [n for n, _ in pubs] == list(range(59, 81)) and [p for _, p in pubs] == sorted(p for _, p in pubs), "NT59-NT80 in order of publication"
for k, new in zip(LISTS, (VINTAGES, PRINTS, GUIDES, [])):
    F[k] += new
F["distributions"] = BASE["distributions"] + DISTRIBUTIONS
F["release_carriers"] = {**F["release_carriers"], **CARRIERS}
F["sensitivity"] = {**F["sensitivity"], "core_basic_eps_2018_2021": {str(y): v for y, v in CORE_FY.items()},
                    "core_basic_eps_restated_2018_2021": CORE_PRIOR,
                    "income_before_taxes_ifrs_to_core_m_2018_2021": {str(y): v for y, v in RECON.items()}}
DOC = ("2018-2021 (gen_not_2018.py, appended to the 2008-2017 sheet, every earlier fact unchanged): the FY2017-FY2020 20-Fs, the annual report 2017 whose "
       "statements the first of them incorporates, the sixteen results releases of Q4 2017 to Q3 2021 and the release that dates the Alcon spin-off (a "
       "'distributions' record). EPS stays IFRS diluted, continuing operations, as reported; core EPS is shown only. Every outlook is in words.")
docs_ = ("_doc", "_doc_2010_2013", "_doc_2014_2017")
F = {**{k: F[k] for k in docs_}, "_doc_2018_2021": DOC, **{k: v for k, v in F.items() if k not in docs_}}
for k in BASE0:
    if k in ("sources", "release_carriers", "sensitivity"):
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS + ("distributions",):
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_not_2018.json"), "w", encoding="utf-8") as fh:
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
