#!/usr/bin/env python3
"""
Extend retro/facts/NOT.json (Novartis AG, NYSE: NVS, CIK 1114448; NOT is the series key) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/not/gen_not.py FILINGS_DIR            # the 2008-2009 sheet
    python3 -I retro/generators/not/gen_not_2010.py FILINGS_DIR       # 2010-2013 appended: the base of this script
    python3 -I retro/generators/not/gen_not_2014.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_not_2014.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1114448 DIR
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2014-01-01 --to 2017-12-31 --forms 20-F 20-F/A 6-K 6-K/A
Every earlier source (NT1-NT37), vintage, print, guide, dividend and the rule-T block are asserted unchanged, and this script only appends
(NT38-NT58, numbered in order of publication). Every raw figure is read from its own labelled row, every rate is computed, every quoted
sentence is asserted word for word in its own filing. A results release counts from its own dateline, a 20-F from EDGAR's acceptance time
(each came out on the day of the Q4 release). The FY2016 20-F takes its financial statements from the annual report furnished in a 6-K of the
same day, so that text is a source of its own (NT55). --check compares the output with the committed sheet, cut back to the 2008-2013 base first.

Later ranges extend this file the same way (a gen_not_2018.py appending to it).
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
CUT = "2017-12-31"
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
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds this range's facts (and later ones): cut it back to the 2008-2013 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 37},
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"] for k in LISTS},
            "sensitivity": {k: v for k, v in BASE["sensitivity"].items() if not k.endswith("_2014_2017")},
            "release_carriers": {k: v for k, v in BASE["release_carriers"].items() if k == "_doc" or v["released"] < "2014-01-01"}}
    BASE.pop("_doc_2014_2017", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"NT{i}" for i in range(1, 38)], "the 2008-2013 base holds NT1-NT37"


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
# ═══ 1. The annual reports on Form 20-F, FY2013-FY2016 ═══════════════════════════════════════════════════════════════════════════
ANNUAL = {2013: ("NT39", "0001047469-14-000415"), 2014: ("NT44", "0001047469-15-000433"),
          2015: ("NT49", "0001047469-16-009872"), 2016: ("NT54", "0001047469-17-000338")}
AR16 = ("NT55", "0001370368-17-000006")                     # the annual report 2016, whose statements the FY2016 20-F incorporates
COVER_Q = "American Depositary Shares each representing 1 share Ordinary shares, nominal value CHF 0.50 per share"
CONT = r"( from continuing operations)?"
PA, AID = {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"Novartis FY{fy} Form 20-F", "url": url_for(acc, PA[fy]),
                    "supports": "selected financial data, " + ("" if fy == 2016 else "income and cash flow statements, balance sheet, ") +
                                "net sales by division" + ("" if fy == 2016 else " and by country, earnings per share note") + ", risk factors, dividends"}
    quote(PA[fy], COVER_Q)                                  # the ratio of ADSs to shares: one to one on each cover
    assert "cyclical" not in text(PA[fy]).lower(), fy       # no 20-F read uses the word
P16 = path(AR16[1], "EX-99__*.rows.txt")
pub, filed = dated(AR16[1])
assert pub == SOURCES[AID[2016]]["published"]
SOURCES[AR16[0]] = {"published": pub, "filed": filed, "title": "Novartis Annual Report 2016 (excerpts, Form 6-K)", "url": url_for(AR16[1], P16),
                    "supports": "the financial statements the FY2016 20-F incorporates: income and cash flow statements, balance sheet, net sales by country, "
                                "earnings per share note"}
quote(PA[2016], '"Excerpts from Novartis Annual Report 2016" furnished to the SEC on Form 6-K on January 25, 2017')
FS = {**PA, 2016: P16}                                      # where each year's financial statements stand
FSID = {**AID, 2016: AR16[0]}
FSDOC = {fy: f"FY{fy} 20-F" for fy in ANNUAL} | {2016: "Annual Report 2016"}

# Selected financial data, five years each. FY2013 restates 2012 and 2011 (the revised IAS 19); FY2014 restates 2010-2013 without the businesses
# to be sold. The line of net sales is the one each table prints: from FY2015 sales to third parties, in FY2014 with the sales to those businesses
S, TABLE = {}, {}
for fy in ANNUAL:
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if l.strip() == "INCOME STATEMENT DATA")
    TABLE[fy] = block_ = lines[i - 2:i + 50]
    years = [int(y) for y in re.findall(r"20\d\d", quote(PA[fy], block_[0]))]
    assert years == list(range(fy, fy - 5, -1)), (fy, block_[0])

    def pick(pat, k=0, n=5):
        r = [l for l in block_ if re.fullmatch(pat, label(l)) and len(cells(l)) == n]
        return cells(quote(PA[fy], r[k]))
    a = pick("Net sales" if fy == 2013 else "Net sales from continuing operations" if fy == 2014 else "Net sales to third parties from continuing operations")
    b, x = pick("Income before taxes" + CONT), pick("Taxes")
    if fy == 2013:
        t = e = pick(r"Diluted earnings per share \(\$\)")
    else:
        j = next(j for j, l in enumerate(block_) if label(l) == "Diluted earnings per share ($)")
        e, t = (cells(quote(PA[fy], next(l for l in block_[j:] if label(l) == n_))) for n_ in ("Continuing operations", "Total"))
    for i, y in enumerate(years):
        S.setdefault(y, {})[fy] = dict(sales=a[i], pretax=b[i], tax=-x[i], eps=e[i], total=t[i])
V12 = BASE["history_vintages"][-1]
assert V12["fy_label"] == "FY12"
for y in (2009, 2010):                                      # the FY2013 20-F leaves 2009 and 2010 as the FY2012 vintage has them
    r = S[y][2013]
    assert (r["eps"], round(r["sales"] / 1000, 3), r["total"]) == (V12["eps_normalized"][str(y)], V12["revenue_usd_b"][str(y)], V12["eps_statutory"][str(y)])
quote(PA[2013], "2012 and 2011 restated to reflect the adoption of revised IAS19 on Employee Benefits")
assert [(y, S[y][2013]["eps"]) for y in (2011, 2012)] == [(2011, 3.70), (2012, 3.79)]
for y, d in S.items():                                      # from FY2014 on no 20-F restates an EPS figure again
    assert len({(v["eps"], v["total"], v["pretax"]) for f, v in d.items() if f >= 2014}) <= 1, (y, d)
for y in range(2010, 2014):                                 # the whole Group's EPS did not change with the split
    assert S[y][2013]["total"] == S[y][2014]["total"], y
GAIN15 = cells(quote(PA[2015], next(l for l in TABLE[2015] if label(l) == "Net income/(loss) from discontinued operations")))[0]
assert GAIN15 == 10766, GAIN15

SH = {}
for fy in ANNUAL:
    r = next(l for l in text(FS[fy]).split("\n") if re.match(r"Weighted average number of shares (for|in) diluted earnings per share", l) and len(cells(l)) == 3)
    SH[fy] = {fy - j: v for j, v in enumerate(cells(quote(FS[fy], r)))}
for f, d in SH.items():                                     # no 20-F restates a count
    for y, v in d.items():
        assert all(y not in SH[g] or SH[g][y] == v for g in SH), (f, y)
        assert str(y) not in V12["diluted_shares_m"] or abs(V12["diluted_shares_m"][str(y)] - v) <= 0.5, (f, y)

# one-off test (frozen): neither the listed items that depress a year nor its benefits reach the size of the year's income without them
RECON = {}
for fy in ANNUAL:
    want = 11921.0 if fy == 2014 else S[fy][fy]["pretax"]   # the FY2014 20-F prints the table for the whole Group, the businesses to be sold included
    r = next(l for l in text(PA[fy]).split("\n") if re.fullmatch("Income before taxes" + CONT, label(l)) and len(cells(l)) == 6
             and cells(l)[0] == want and cells(l)[-1] > 12000)
    c = cells(quote(PA[fy], r))
    assert abs(sum(c[:-1]) - c[-1]) < 1.5, (fy, c)
    RECON[fy] = c                                           # IFRS, amortization, impairments, acquisition or divestment items, other items, core
    assert sum(x for x in c[2:-1] if x > 0) < 0.25 * c[0] and -sum(x for x in c[2:-1] if x < 0) < 0.25 * c[0], (fy, c)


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
    names = ("Pharmaceuticals", "Innovative Medicines", "Alcon", "Sandoz", "Vaccines and Diagnostics", "Consumer Health")
    ends = ("Net sales", "Continuing operations", "Net sales to third parties from continuing operations")
    name = lambda l: re.sub(r"[(),\d]+$", "", label(l))       # the FY2016 table carries footnote marks
    for j, l in enumerate(lines):
        if name(l) not in names[:2] or len(cells(l)) < 2:
            continue
        rs = [x for x in lines[j:j + 7] if name(x) in names and len(cells(x)) >= 2]
        end = next((x for x in lines[j:j + 8] if label(x) in ends and len(cells(x)) >= 2), None)
        if end and cells(end)[0] > 45000 and abs(sum(cells(x)[0] for x in rs) - cells(end)[0]) < 1.5:
            quote(PA[fy], end)
            out = [[name(x), round(cells(x)[0] / 1000, 3), pct(*cells(quote(PA[fy], x))[:2])] for x in rs]
            assert len(out) == (5 if fy == 2013 else 3) and cells(end)[0] == usa(fy)[2], (fy, out)
            return sorted(out, key=lambda g_: -g_[1])
    sys.exit(f"FY{fy}: no divisions")


DIV = {}
for fy in ANNUAL:                                           # the year's dividend: CHF per share, dollars per ADS as that 20-F translates it
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == f"{fy}(1)" and re.search(r"\| (February|March) 20", l))
    quote(PA[fy], r)
    DIV[fy] = [float(x) for x in re.findall(r"\d\.\d\d", r)][:2]
LOSS = r"Loss of market exclusivity for one or more important products (?:has|have) had, and can be expected to continue to have a material adverse effect on our results of operations\."
WHY = {2013: [r"Our products face important patent expirations and significant competition\.",
              r"In 2014, the impact of generic competition on our net sales is expected to be as much as \$3\.0 billion"],
       2014: [r"Our products face important patent expirations and significant competition\.",
              r"In 2015, the impact of generic competition on our net sales is expected to be approximately \$2\.5 billion"],
       2015: [r"Our products face important patent expirations and significant competition\.", LOSS],
       2016: [r"Our products face important patent expirations and losses of intellectual property protection\.", LOSS]}
RETURN = {2013: r"On November 22, 2013, Novartis announced to buy back shares on the second trading line up to an amount of \$5\.0 billion spread over two years\.",
          2014: r"In addition, Novartis repurchased 27\.0 million shares on the second trading line in 2014 under the announced share buy-back of \$5\.0 billion spread over two years",
          2015: r"In addition, Novartis repurchased 49\.9 million shares on the SIX Swiss Exchange second trading line under the \$5 billion share buyback announced in 2013",
          2016: r"Novartis announces that it is initiating a share buyback of up to \$5\.0 billion in 2017 under existing shareholder authority\."}
LINE = {2013: "prescription medicines, eye care, generics, vaccines and diagnostics, and consumer health",
        2014: "prescription medicines, eye care and generics"}
LINE[2015] = LINE[2016] = LINE[2014]
SELF_Q = r"Novartis provides healthcare solutions that address the evolving needs of patients and societies worldwide\."
SCOPES = {"CLOUD": ("on-premise hardware, storage, legacy databases and data-center outsourcing", "cloud"),
          "ECOMMERCE": ("physical retail, malls, grocery and distribution", "e-commerce"),
          "STREAMING": ("linear TV networks and pay-TV bundles", "streaming"),
          "ENERGY_TRANSITION": ("oil, gas and coal reserves and refining", None)}
CLIMATE_Q = r"impacts? of climate change on the environment"
LIVE = {2013: ("CLOUD", "ECOMMERCE"), 2014: tuple(SCOPES), 2015: tuple(SCOPES), 2016: tuple(SCOPES)}


def theme_reads(fy):
    """Each theme live while the vintage is in force, read on that 20-F's own words (exhibits, and for FY2016 the annual report, included)."""
    docs = glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt")) + ([P16] if fy == 2016 else [])
    me, out = find(PA[fy], SELF_Q).group(0), {}
    for k in LIVE[fy]:
        scope, word = SCOPES[k]
        s_ = f"out of scope: its scope ({scope}) names no pharmaceutical business, and the FY{fy} 20-F, where the company says '{me}', "
        if word:
            assert docs and not any(re.search(rf"\b{word}\b", text(q_), re.I) for q_ in docs), (fy, word)
            s_ += f"does not contain the word '{word}'"
        else:
            assert not re.search(r"(?i)fossil fuel|decarboni", text(PA[fy])), fy
            s_ += f"speaks of the '{find(PA[fy], CLIMATE_Q).group(0)}' only as a cause of business interruption"
        out[k] = {"in_scope": False, "acknowledged": False, "reading": s_}
    return out


def vintage_eps(y, fy):
    """(continuing operations, total) of year y as the FY{fy} vintage has it."""
    f = [f for f in S.get(y, {}) if f <= fy]
    return (S[y][max(f)]["eps"], S[y][max(f)]["total"]) if f else (V12["eps_normalized"][str(y)], V12["eps_statutory"][str(y)])


def eps_why(fy):
    pairs = [(y, *vintage_eps(y, fy)) for y in range(fy - 9, fy + 1)]
    s_ = ("diluted earnings per share of continuing operations in dollars (one ADS is one share), IFRS as reported, each year from the latest filing that "
          "reports it: ")
    if fy == 2013:
        s_ += "2011 and 2012 restated for the revised IAS 19, Employee Benefits (FY2013 20-F; $3.78 and $3.89 before), earlier years not restated"
    else:
        s_ += ("from 2010 without the Vaccines, OTC and Animal Health businesses, which the FY2014 20-F reports as discontinuing, and with them to 2009; "
               "the revised IAS 19 from 2011")
    s_ += ". The Group's total diluted EPS where it differs: " + ", ".join(f"{y} ${t:.2f}" for y, e, t in pairs if e != t)
    s_ += ". The total of 2007 holds the gains on the sale of the Medical Nutrition and Gerber businesses" if fy <= 2016 else ""
    if fy >= 2015:
        s_ += f"; that of 2015 the ${GAIN15:,.0f}M net income of discontinued operations"
    return s_ + (". The company's core EPS (adjusted EPS before the Q3 2009 release) also removes recurring amortization of intangible assets, so it is not a figure "
                 "excluding only one-offs and is shown only. Alcon, Inc. is consolidated from August 25, 2010, and wholly owned from the merger of April 8, 2011")


def vintage(fy):
    p, fs = PA[fy], FS[fy]
    eps, tot, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k, f = str(y), [f for f in S.get(y, {}) if f <= fy]
        eps[k], tot[k] = vintage_eps(y, fy)
        if f:
            rev[k], src[k] = round(S[y][max(f)]["sales"] / 1000, 3), AID[max(f)]
        else:                                               # older than every table of this range: the FY2012 vintage's figure and source
            rev[k], src[k] = V12["revenue_usd_b"][k], V12["eps_sources"][k]
        if k in V12["diluted_shares_m"]:
            sh[k], shsrc[k] = V12["diluted_shares_m"][k], V12["shares_sources"][k]
        else:
            g = min(g for g in SH if g <= fy and y in SH[g])
            sh[k], shsrc[k] = SH[g][y], FSID[g]
    r, f2 = S[fy][fy], f"FY{fy % 100:02d}"
    x = r["tax"]
    assert x == -next(cells(quote(fs, l)) for l in text(fs).split("\n") if label(l) == "Taxes" and len(cells(l)) == 4 and cells(l)[0] == 6)[1], fy
    cogs = -next(cells(quote(fs, l)) for l in text(fs).split("\n") if label(l) == "Cost of goods sold" and len(cells(l)) == 3 and cells(l)[0] < -10000)[0]
    ocf = row(fs, "Cash flows from operating activities" + CONT, 3)[0]
    capex = -row(fs, "Purchase of property, plant & equipment", 3)[0]
    cash = row(fs, "Cash and cash equivalents at December 31", 3)[0]
    us, us0, gt, gt0 = usa(fy)
    chf, usd = DIV[fy]
    sales_name = {2013: "net sales", 2014: "net sales from continuing operations"}.get(fy, "net sales to third parties from continuing operations")
    out = {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy], FSID[fy]}, key=lambda s_: int(s_[2:])),
        "company": "Novartis AG", "exchange": "NYSE", "listed_symbol": "NVS", "fy_label": f2,
        "business_line": LINE[fy] + " (American Depositary Shares, each representing one share)",
        "eps_statutory": tot, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev,
        "revenue_label": "net sales from continuing operations" + {2013: "", 2014: " (from 2010 with the sales to the businesses reported as discontinuing)"}.get(
            fy, " (from 2011 to third parties, 2010 with the sales to the businesses since sold)"),
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": "diluted weighted average shares, millions, without the shares of the employee foundation in every year"
                       + (" (consolidated from 2005 and restated for 2004)" if fy == 2013 else ""),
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
        "groups": divisions(fy), "groups_basis": f"{f2} net sales by division (FY{fy} 20-F" + (")" if fy == 2013 else ", continuing operations)"),
        "why": "; ".join(f"'{find(p, w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
        "theme_reads": theme_reads(fy),
    }
    return out


VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 2. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [("Q4 2013", "NT38", "0001370368-14-000004", "2014-01-29", "Q1 2014 print (late April)"),
       ("Q1 2014", "NT40", "0001370368-14-000040", "2014-04-24", "Q2 2014 print (mid-July)"),
       ("Q2 2014", "NT41", "0001370368-14-000054", "2014-07-17", "Q3 2014 print (late October)"),
       ("Q3 2014", "NT42", "0001370368-14-000078", "2014-10-28", "Q4 2014 print (late January)"),
       ("Q4 2014", "NT43", "0001370368-15-000002", "2015-01-27", "Q1 2015 print (late April)"),
       ("Q1 2015", "NT45", "0001370368-15-000043", "2015-04-23", "Q2 2015 print (mid-July)"),
       ("Q2 2015", "NT46", "0001370368-15-000055", "2015-07-21", "Q3 2015 print (late October)"),
       ("Q3 2015", "NT47", "0001370368-15-000084", "2015-10-27", "Q4 2015 print (late January)"),
       ("Q4 2015", "NT48", "0001370368-16-000098", "2016-01-27", "Q1 2016 print (late April)"),
       ("Q1 2016", "NT50", "0001370368-16-000122", "2016-04-21", "Q2 2016 print (mid-July)"),
       ("Q2 2016", "NT51", "0001370368-16-000134", "2016-07-19", "Q3 2016 print (late October)"),
       ("Q3 2016", "NT52", "0001370368-16-000150", "2016-10-25", "Q4 2016 print (late January)"),
       ("Q4 2016", "NT53", "0001370368-17-000004", "2017-01-25", "Q1 2017 print (late April)"),
       ("Q1 2017", "NT56", "0001370368-17-000038", "2017-04-25", "Q2 2017 print (mid-July)"),
       ("Q2 2017", "NT57", "0001370368-17-000062", "2017-07-18", "Q3 2017 print (late October)"),
       ("Q3 2017", "NT58", "0001370368-17-000070", "2017-10-24", "Q4 2017 print (late January)")]
BOARD = r"(?:The Board|The Novartis Board of Directors) proposes a dividend payment of CHF %s per share for %s, up \d%% from CHF %s per share in %s"
BUY = r"In addition, Novartis repurchased %s on the second trading line in the "
RETQ = {"Q4 2013": BOARD % (r"2\.45", 2013, r"2\.30", 2012),
        "Q1 2014": BUY % r"5\.2 million shares \(USD 0\.4 billion\)" + "same period",
        "Q2 2014": BUY % r"12\.4 million shares \(USD 1\.1 billion\)" + "same period",
        "Q3 2014": BUY % r"20\.0 million shares \(USD 1\.7 billion\)" + "same period",
        "Q4 2014": BOARD % (r"2\.60", 2014, r"2\.45", 2013),
        "Q1 2015": BUY % r"6\.6 million shares" + "first quarter of 2015",
        "Q2 2015": BUY % r"12\.8 million shares" + "first six months of 2015",
        "Q3 2015": BUY % r"32\.5 million shares" + "first nine months of 2015",
        "Q4 2015": BOARD % (r"2\.70", 2015, r"2\.60", 2014),
        "Q1 2016": r"the dividend payment of USD 6\.5 billion",
        "Q2 2016": r"the dividend payment of USD 6\.5 billion",
        "Q3 2016": r"the dividend payment and USD 0\.7 billion for treasury share transactions, net",
        "Q4 2016": BOARD % (r"2\.75", 2016, r"2\.70", 2015),
        "Q1 2017": r"In Q1 of 2017, Novartis repurchased 16\.2 million shares under this buyback",
        "Q2 2017": r"During the first six months of 2017, Novartis repurchased 35\.1 million shares under this buyback",
        "Q3 2017": r"During the first nine months of 2017, Novartis repurchased 47\.0 million shares \(USD 3\.7 billion\) under this buyback"}
ORD = {"1": "First quarter", "2": "Second quarter", "3": "Third quarter", "4": "Fourth quarter"}
KEYS = {"sales": r"Net sales( to third parties)?" + CONT, "cogs": r"Cost of goods sold", "pretax": r"Income before taxes" + CONT, "tax": r"Taxes",
        "shares": r"(Average|Weighted average) number of shares outstanding [–-] Diluted \(million\)",
        "eps": r"(?:Total d|D)iluted earnings per share" + CONT + r" \(USD\)\s?(\d|\(1\))?"}


def block(p, period, sales=None):
    """The consolidated income statement whose own heading line is period: {name: [this period, year ago]}; the first line of net sales is that
    to third parties, or the one named."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if re.fullmatch(r"Consolidated income statements( \(unaudited\))?", l.strip()) and any(x.lower().startswith(period.lower()) for x in lines[j + 1:j + 3]):
            out = {}
            for x in lines[j + 1:j + 46]:
                for k, pat in KEYS.items():
                    if k not in out and re.fullmatch(sales if k == "sales" and sales else pat, label(x)) and len(cells(x)) >= 2:
                        out[k] = cells(quote(p, x))[:2]
                if len(out) == len(KEYS):
                    return out
    sys.exit(f"{p}: no block {period}")


# the regional tables of Q1 to Q3 2014 leave the divested blood transfusion diagnostics unit out of 2013, and those of Q2 and Q3 2014 are the whole
# Group's, the discontinuing businesses included: used as printed (the rule for the Q2 and Q3 2007 releases)
GEO_AS_PRINTED = {"Q1 2014": (14022.0, 13879.0), "Q2 2014": (14637.0, 14354.0), "Q3 2014": (14704.0, 14196.0)}


def geo(p, s, s0):
    """The regional table of the period whose total row is s against s0: (US row, total row)."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if re.fullmatch(r"Total( continuing operations| \(excluding divested blood transfusion diagnostics unit sales\))?", label(l)) \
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
    rs = sorted({tuple(cells(l)[:2]): (p, l) for p in ps for l in text(p).split("\n")
                 if re.fullmatch(r"Core (basic )?EPS" + CONT + r" \(USD\)\s?\d?", label(l)) and len(cells(l)) >= 2}.items())
    if any("continuing" in label(l) for _, (_, l) in rs):    # 2015 and 2016 also print the total with the businesses sold
        rs = [x for x in rs if "continuing" in label(x[1][1])]
    for i in (0, -1):
        quote(*rs[i][1])
    return rs[0][0], rs[-1][0]


def raw_of(p):
    return {"sales": p["raw"]["rev_m"], "cogs": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "eps": p["eps_q"]}


PREV = {p["quarter"]: raw_of(p) for p in BASE["prints"]}
PREV_US = {p["quarter"]: p["raw"]["us_m"] for p in BASE["prints"]}
# the year-ago columns that differ from the year-ago release's own, and why
IAS = "for the revised IAS 19, Employee Benefits"
DISC = "without the businesses reported as discontinuing (Vaccines, OTC and Animal Health)"
RESTATE_WHY = {"Q4 2013": IAS, "Q2 2014": DISC, "Q3 2014": DISC, "Q4 2014": DISC, "Q1 2015": DISC}
PRE_GAIN = {"Q1 2014": (r"the USD 879 million pre-tax gain from the divestment of the blood transfusion diagnostics unit", "the quarter's income before taxes includes"),
            "Q3 2014": (r"which included a pre-tax gain of USD 0\.8 billion from the sale of the shares of Idenix Pharmaceuticals Inc\.",
                        "of the quarter's income from associated companies the release says")}
PRINTS, CARRIERS, PP, CORE_FY, CONT_GEO, DIFFS = [], {}, {}, {}, {}, {}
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
    g, lcs = lc_of(ps, *GEO_AS_PRINTED["Q1 2014"]) if q == "Q1 2014" else lc_of(ps, s, s0)
    assert len(lcs) == 1, (q, g, lcs)
    lc, lc_row = next(iter(lcs.items()))
    quote(*lc_row)
    lc_note = f"net sales {lc:+.0f}% in {term}, {g:+.0f}% in dollars, as the {q} release prints them"
    if q == "Q1 2014":                                      # the release prints the growth without the divested unit's 2013 sales alone
        quote(p, next(l for l in text(p).split("\n") if label(l) == "Net sales" and cells(l)[:3] == [14016.0, -137.0, 13879.0]))
        lc_note += ", both against 2013 without the USD 137 million of the divested blood transfusion diagnostics unit"
    yago = f"{q[:2]} {fy - 1}"
    was, now = PREV[yago], {"sales": s0, "cogs": c0, "pretax": t0, "eps": e[1]}
    diff = {k: (was[k], now[k]) for k in was if abs(was[k] - now[k]) > 1e-9}
    DIFFS[q] = diff
    assert bool(diff) == (q in RESTATE_WHY), (q, diff)
    PREV[q] = {"sales": s, "cogs": c, "pretax": t, "eps": e[0]}
    us, tot = geo(p, *GEO_AS_PRINTED.get(q, (s, s0)))
    if q in ("Q4 2013", "Q4 2015") or fy >= 2016:           # one basis in both releases
        assert PREV_US[yago] == us[1], (q, PREV_US[yago], us)
    PREV_US[q] = us[0]
    raw_geo = {"geo_total_m": tot[0], "geo_total_prior_m": tot[1], "us_m": us[0], "us_prior_m": us[1], "intl_m": tot[0] - us[0], "intl_prior_m": tot[1] - us[1]}
    us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
    basis = {"Q1 2014": ", without the divested blood transfusion diagnostics unit in 2013"}.get(
        q, ", the whole Group's with the discontinuing businesses, without the divested blood transfusion diagnostics unit" if q in GEO_AS_PRINTED else "")
    geo_note = (f"US ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${tot[0] - us[0]:,.0f}M against "
                f"${tot[1] - us[1]:,.0f}M (as reported in dollars; the release's net sales by region{basis})")
    if q in ("Q2 2014", "Q3 2014"):                         # shown for the sensitivity only: the three continuing divisions' own rows, added
        lines = text(p).split("\n")
        j = next(j for j, l in enumerate(lines) if re.match(r"Net sales by region1 – " + ORD[qn], l))
        rows = [[cells(l) for l in lines[j:j + 40] if label(l) == n_ and len(cells(l)) == 6][:3] for n_ in ("US", "Total")]
        u_, t_ = ([sum(r[k] for r in rr) for k in (0, 1)] for rr in rows)
        assert t_ == [s, s0], (q, t_)
        CONT_GEO[q] = {"us_pct": pct(*u_), "intl_pct": pct(t_[0] - u_[0], t_[1] - u_[1])}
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
    if q in ("Q2 2014", "Q3 2014", "Q4 2014"):
        notes.append("the figures are the continuing operations' (Pharmaceuticals, Alcon, Sandoz and Corporate)")
    if q in RESTATE_WHY:
        first = (f"income before taxes ${was['pretax']:,.0f}M, diluted EPS ${was['eps']:.2f}" if q == "Q4 2013" else
                 f"the whole Group's net sales ${was['sales']:,.0f}M, income before taxes ${was['pretax']:,.0f}M, diluted EPS ${was['eps']:.2f}")
        notes.append(f"the {fy - 1} column is restated {RESTATE_WHY[q]} (as first published: {first}); each change is measured within this release")
    if q in PRE_GAIN:
        notes.append(f"{PRE_GAIN[q][1]} '{find(ps, PRE_GAIN[q][0]).group(0)}'")
    if notes:
        pr["note"] = "; ".join(notes)
    if qn == "4":
        a = block(p, "Full year", "Net sales from continuing operations" if fy == 2014 else None)       # the line of that year's selected data
        (s, s0), (c, c0), (t, t0), (x, x0), e, sh = a["sales"], [-v for v in a["cogs"]], a["pretax"], [-v for v in a["tax"]], a["eps"], a["shares"]
        assert (e[0], s, t, x, sh[0]) == (S[fy][fy]["eps"], S[fy][fy]["sales"], S[fy][fy]["pretax"], S[fy][fy]["tax"], SH[fy][fy]), (q, e, s, sh, x)
        assert (e[1], s0) == (S[fy - 1][fy]["eps"], S[fy - 1][fy]["sales"]), (q, "the year before differs from the 20-F")
        us, tot = geo(p, *((52180.0, 51869.0) if fy == 2014 else (s, s0)))
        us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
        v = next(v for v in VINTAGES if v["fy_label"] == f"FY{fy % 100:02d}")
        assert (us_g, in_g) == (v["prev_fy_us_pct"], v["prev_fy_intl_pct"]), (q, us_g, in_g)             # the 20-F repeats the release
        CORE_FY[fy], f2 = cy[0], f"FY{fy % 100:02d}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} ${e[0]:.2f} from the {q} release", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} income before taxes ${t:,.0f}M / net sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": us_g, "intl_pct": in_g,
                           "tax_rate": round(x / t, 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${t:,.0f}M"}
        assert SOURCES[sid]["published"] == SOURCES[AID[fy]]["published"]       # the 20-F of the same day carries the year
    PRINTS.append(pr)
assert CORE_FY == {2013: 5.09, 2014: 5.19, 2015: 5.01, 2016: 4.75}, CORE_FY
find(PP["Q4 2013"], r"IAS 19")
quote(PP["Q2 2014"][1], "Discontinuing operations")

# ═══ 3. The outlook: words, or '(broadly) in line with' the year before (0% in constant currencies, the AZN, RCL and LOW reading) ═══
OUTLOOK = [("Q4 2013", 2014, r"Group net sales in 2014 are expected to grow at a low to mid-single digit rate \(cc\)", 0),
           ("Q1 2014", 2014, r"Group net sales in 2014 are expected to grow at a low to mid-single digit rate \(cc\)", 0),
           ("Q2 2014", 2014, r"Group net sales in 2014 are expected to grow at a low to mid-single digit rate \(cc\)", 0),
           ("Q3 2014", 2014, r"Group net sales in 2014 are expected to grow at a low to mid-single digit rate \(cc\)", 0),
           ("Q4 2014", 2015, r"Group net sales in 2015 are expected to grow mid-single digit \(cc\)", 0),
           ("Q1 2015", 2015, r"Group net sales in 2015 are expected to grow mid-single digit \(cc\)", 0),
           ("Q2 2015", 2015, r"Group net sales in 2015 are expected to grow mid-single digit \(cc\)", 0),
           ("Q3 2015", 2015, r"Group net sales in 2015 are expected to grow mid-single digit \(cc\)", 0),
           ("Q4 2015", 2016, r"Group net sales and core operating income in 2016 are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q1 2016", 2016, r"Group net sales and core operating income are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q2 2016", 2016, r"Group net sales are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q3 2016", 2016, r"Group net sales are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q4 2016", 2017, r"Group net sales in 2017 are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q1 2017", 2017, r"Group net sales in 2017 are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q2 2017", 2017, r"Group net sales in 2017 are expected to be broadly in line with the prior year \(cc\)", 1),
           ("Q3 2017", 2017, r"Group net sales in 2017 are expected to be broadly in line with the prior year \(cc\)", 1)]
GUIDES = []
for q, fy, pat, kind in OUTLOOK:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    w = find(PP[q], pat).group(0)
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "words": w}
    if kind == 1:
        gd.update(rev_lc_pct=[0.0, 0.0], rev_quote=w)
    GUIDES.append(gd)

# ═══ 4. The closes against the 20-Fs' own tables of ADS prices ═══════════════════════════════════════════════════════════════════
fx = retro_tool.split_factor(_c, CUT)
ADS = {}
for fy in ANNUAL:
    for l in text(PA[fy]).split("\n"):
        if re.fullmatch(r"20\d\d", label(l)) and len(cells(l)) == 4 and 30 < (cells(l)[0] or 0) < 200:
            quote(PA[fy], l)
            assert ADS.setdefault(int(label(l)), cells(l)[2:]) == cells(l)[2:], l
assert sorted(ADS) == list(range(2009, 2017))
for y, (hi, lo) in ADS.items():
    v = [CLOSE[d] * fx for d in DAYS if d.startswith(str(y))]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011, (y, max(v), min(v), hi, lo)

# ═══ 5. The extended sheet: the base, unchanged, and the 2014-2017 facts appended ═════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"]) and all(v["published"] <= CUT for v in SOURCES.values())
F["sources"] = {**F["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
pubs = [(int(k[2:]), v["published"]) for k, v in F["sources"].items() if int(k[2:]) >= 38]
assert [n for n, _ in pubs] == list(range(38, 59)) and [p for _, p in pubs] == sorted(p for _, p in pubs), "NT38-NT58 in order of publication"
for k, new in zip(LISTS, (VINTAGES, PRINTS, GUIDES, [])):
    F[k] += new
F["release_carriers"] = {**F["release_carriers"], **CARRIERS}
F["sensitivity"] = {**F["sensitivity"], "core_basic_eps_2014_2017": {str(y): v for y, v in CORE_FY.items()},
                    "continuing_operations_sales_by_region_2014_2017": CONT_GEO,
                    "income_before_taxes_ifrs_to_core_m_2014_2017": {str(y): v for y, v in RECON.items()}}
DOC = ("2014-2017 (gen_not_2014.py, appended to the 2008-2013 sheet, every earlier fact unchanged): the FY2013-FY2016 20-Fs, the annual report 2016 whose "
       "statements the last of them incorporates, and the sixteen results releases of Q4 2013 to Q3 2017. EPS stays IFRS diluted, continuing operations, as "
       "reported; core EPS is shown only. 'Broadly in line with' the prior year is read as 0% growth in constant currencies (2016 and 2017); every other "
       "outlook is in words.")
keys = [k for k in F if k not in ("_doc", "_doc_2010_2013")]
F = {"_doc": F["_doc"], "_doc_2010_2013": F["_doc_2010_2013"], "_doc_2014_2017": DOC, **{k: F[k] for k in keys}}
for k in BASE0:
    if k in ("sources", "release_carriers", "sensitivity"):
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_not_2014.json"), "w", encoding="utf-8") as fh:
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
