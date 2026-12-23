#!/usr/bin/env python3
"""
Extend retro/facts/NOT.json (Novartis AG, NYSE: NVS, CIK 1114448; NOT is the series key) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from the company's own 20-Fs and 6-Ks.

    python3 -I retro/generators/not/gen_not.py FILINGS_DIR            # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/not/gen_not_2010.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_not_2010.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1114448 DIR
    python3 retro/tools/edgar.py fetch 1114448 DIR --from 2010-01-01 --to 2013-12-31 --forms 20-F 20-F/A 6-K 6-K/A
The base is retro/facts/NOT.json as gen_not.py writes it: every earlier source (NT1-NT17), vintage, print, guide, dividend and the rule-T
block are asserted unchanged, and this script only appends (NT18-NT37, numbered in order of publication). Every raw figure is read from its
own labelled row, every rate is computed, every quoted sentence is asserted word for word in its own filing. A results release counts from its
own dateline, a 20-F from EDGAR's acceptance time (each came out on the day of the Q4 release). --check compares the output with the
committed sheet, cut back to the 2008-2009 base first.

Later ranges extend this file the same way (a gen_not_2014.py appending to it).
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
CUT = "2013-12-31"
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
if CHECK:      # the committed sheet holds the later facts: cut it back to the 2008-2009 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 17},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in LISTS},
            "sensitivity": {k: v for k, v in BASE["sensitivity"].items() if not k.endswith("_2010_2013")},
            "release_carriers": {k: v for k, v in BASE["release_carriers"].items() if k == "_doc" or v["released"] < "2010-01-01"}}
    BASE.pop("_doc_2010_2013", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in LISTS for x in BASE[k])
assert sorted(BASE["sources"], key=lambda k: int(k[2:])) == [f"NT{i}" for i in range(1, 18)], "the 2008-2009 base holds NT1-NT17"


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
pct = lambda a, b: round((a / b - 1) * 100, 1)

# ═══ 1. The annual reports on Form 20-F, FY2009-FY2012 ═══════════════════════════════════════════════════════════════════════════
ANNUAL = {2009: ("NT19", "0001047469-10-000310"), 2010: ("NT24", "0001047469-11-000325"),
          2011: ("NT29", "0001047469-12-000354"), 2012: ("NT34", "0001047469-13-000377")}
COVER_Q = "American Depositary Shares each representing 1 share, nominal value CHF 0.50 per share"
PA, AID = {}, {}
for fy, (sid, acc) in ANNUAL.items():
    PA[fy], AID[fy] = path(acc, "20-F__*.rows.txt"), sid
    pub, filed = dated(acc)
    assert pub <= CUT
    SOURCES[sid] = {"published": pub, "filed": filed, "title": f"Novartis FY{fy} Form 20-F", "url": url_for(acc, PA[fy]),
                    "supports": "selected financial data, income and cash flow statements, balance sheet, net sales by division and by country, "
                                "earnings per share note, risk factors, dividends"}
    quote(PA[fy], COVER_Q)                                  # the ratio of ADSs to shares: one to one on each cover
    assert "cyclical" not in text(PA[fy]).lower(), fy       # no 20-F read uses the word

# Selected financial data, five years each: a year two reports print agrees, so no 20-F of the range restates a year
S = {}
cont = " from continuing operations"
for fy in ANNUAL:
    quote(PA[fy], " | ".join(str(y) for y in range(fy, fy - 5, -1)))
    a, b = row(PA[fy], "Net sales" + cont, 5), row(PA[fy], "Income before taxes" + cont, 5)
    e, t = row(PA[fy], "—Continuing operations", 5, 1), row(PA[fy], "—Total", 5, 1)          # the second block: diluted
    assert e[0] < row(PA[fy], "—Continuing operations", 5, 0)[0]
    for i, y in enumerate(range(fy, fy - 5, -1)):
        S.setdefault(y, {})[fy] = dict(sales=a[i], pretax=b[i], eps=e[i], total=t[i])
for y, d in S.items():
    assert all(v == next(iter(d.values())) for v in d.values()), (y, d)
V08 = BASE["history_vintages"][-1]
for y in range(2005, 2009):                                 # and the FY2008 vintage's years stand
    r = next(iter(S[y].values()))
    assert (r["eps"], round(r["sales"] / 1000, 3), r["total"]) == (V08["eps_normalized"][str(y)], V08["revenue_usd_b"][str(y)], V08["eps_statutory"][str(y)])


def tax(fy):
    """Taxes of the year from the three-year income statement (the FY2009 selected data print 2009's without its parentheses)."""
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "Taxes" and len(cells(l)) == 4 and cells(l)[0] == 6)      # note 6
    return -cells(quote(PA[fy], r))[1]


SH = {}
for fy in ANNUAL:
    lines = text(PA[fy]).split("\n")
    r = next(l for l in lines if re.match(r"Weighted average number of shares for diluted earnings per share", l) and len(cells(l)) == 3)
    quote(PA[fy], r)
    SH[fy] = {fy - j: (round(v / 1e6, 1) if v > 1e6 else v) for j, v in enumerate(cells(r))}
for f, d in SH.items():                                     # later reports round the same counts to the million
    for y, v in d.items():
        for g in SH:
            assert y not in SH[g] or abs(SH[g][y] - v) <= 0.5, (f, g, y)
        if str(y) in V08["diluted_shares_m"]:
            assert abs(V08["diluted_shares_m"][str(y)] - v) <= 0.5, (f, y)

# one-off test (frozen): neither the listed items that depress a year nor its benefits reach the size of the year's income without them
RECON = {}
for fy in ANNUAL:
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == "Income before taxes" and len(cells(l)) >= 5
             and cells(l)[0] == S[fy][fy]["pretax"] and cells(l)[-1] > 12000)
    c = cells(quote(PA[fy], r))
    assert abs(sum(c[:-1]) - c[-1]) < 1.5, (fy, c)
    RECON[fy] = c                                           # IFRS, amortization, impairments, acquisition items, exceptional items, core
    assert sum(x for x in c[2:-1] if x > 0) < 0.25 * c[0] and -sum(x for x in c[2:-1] if x < 0) < 0.25 * c[0], (fy, c)


def usa(fy):
    """The segment note's sales by country: (US this year, US last year, total this year, total last year), the total its own column's."""
    lines = text(PA[fy]).split("\n")
    i = next(i for i, l in enumerate(lines) if label(l) == "United States" and len(cells(l)) >= 9)
    tot = "Total divisions excl. Alcon, Inc." if fy == 2010 else "Group"
    j = next(j for j in range(i, i + 12) if label(lines[j]) == tot)
    u, t = cells(quote(PA[fy], lines[i])), cells(quote(PA[fy], lines[j]))
    assert abs(u[0] / t[0] * 100 - u[1]) < (0.51 if fy != 2010 else 2.0), (fy, u, t)    # the printed share (2010's is of the whole Group)
    return u[0], u[2], t[0], t[2]


def divisions(fy):
    """Net sales by division: [name, $B, growth or None]; the first table whose rows add to the year's sales."""
    lines = text(PA[fy]).split("\n")
    names = ("Pharmaceuticals", "Alcon", "Alcon, Inc.", "Sandoz", "Vaccines and Diagnostics", "Consumer Health")
    for j, l in enumerate(lines):
        rs = [x for x in lines[j:j + 7] if label(x) in names and cells(x)]
        end = next((x for x in lines[j:j + 8] if label(x) == "Net sales" and len(cells(x)) >= 2), None)
        if label(l) == "Pharmaceuticals" and len(rs) >= 4 and end and cells(end)[0] == S[fy][fy]["sales"] \
                and abs(sum(cells(x)[0] for x in rs) - cells(end)[0]) < 1.5:
            out = []
            for x in rs:
                c_ = cells(quote(PA[fy], x))
                out.append([label(x), round(c_[0] / 1000, 3), pct(c_[0], c_[1]) if len(c_) > 1 else None])
            assert len(out) == (4 if fy == 2009 else 5), (fy, out)
            return sorted(out, key=lambda g_: -g_[1])
    sys.exit(f"FY{fy}: no divisions")


DIV = {}
for fy in ANNUAL:                                           # the year's dividend: CHF per share, dollars per ADS as that 20-F translates it
    r = next(l for l in text(PA[fy]).split("\n") if label(l) == f"{fy}(1)" and re.search(r"\| (February|March) 20", l))
    quote(PA[fy], r)
    DIV[fy] = [float(x) for x in re.findall(r"\d\.\d\d", r)][:2]
WHY = {2009: [r"Our Pharmaceuticals Division faces and will continue to face important patent expirations and aggressive generic competition\.",
              r"Clearly, with respect to products for which the patent terms are expiring, the loss of exclusivity of these products will have a material "
              r"adverse effect on our business, financial condition and results of operations\."],
       2010: [r"Our Pharmaceuticals Division faces and will continue to face important patent expirations and aggressive generic competition\.",
              r"Loss of market exclusivity for one or more important products—including the loss of exclusivity on Diovan, our best-selling product, which we "
              r"face in the EU this year, and in the US in 2012 and in Japan in 2013—will have a material adverse effect on our results of operations\."],
       2011: [r"Our patented pharmaceuticals businesses, and other key products, face, and will continue to face, important patent expirations and aggressive "
              r"generic competition\.",
              r"Loss of market exclusivity for one or more important products—including the loss of exclusivity on Diovan, our best-selling product, which began "
              r"in the EU in 2011, and will continue in the US in 2012 and in Japan in 2013—will have a material adverse effect on our results of operations\."],
       2012: [r"Our patented pharmaceuticals businesses, and other key products, face, and will continue to face, important patent expirations and aggressive "
              r"generic competition\.",
              r"In 2013, the impact of generic competition on our net sales is expected to be as much as \$3\.5 billion"]}
RETURN = {2009: r"The share repurchase program is currently suspended in favor of debt repayment\.",
          2010: r"On December 15, 2010 we announced the reactivation of the sixth share repurchase program, along with the agreement for the merger with Alcon, Inc\.",
          2011: r"In 2011, Novartis has carried out the share repurchases committed to at the time of the Alcon merger announcement\.",
          2012: r"During 2012, Novartis repurchased 4\.6 million of its shares for \$240 million on the first trading line on the SIX\."}
LINE = {2009: "prescription medicines, vaccines and diagnostics, generics and consumer health",
        2010: "prescription medicines, vaccines and diagnostics, generics, consumer health and, through its majority of Alcon, Inc., eye care",
        2011: "prescription medicines, eye care, generics, vaccines and diagnostics, and consumer health"}
LINE[2012] = LINE[2011]
SELF_Q = r"Novartis provides healthcare solutions that address the evolving needs of patients and societies worldwide\."
CLOUD_OUT = ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center outsourcing) names no pharmaceutical business, and the "
             "FY{fy} 20-F, where the company says '{q}', does not contain the word 'cloud'")


def eps_why(fy):
    first = fy - 9
    tot = ", ".join(f"{y} ${v:.2f}" for y, v in ((y, vintage_eps(y, fy)[1]) for y in range(first, fy + 1)) if v != vintage_eps(y, fy)[0])
    s_ = ("diluted earnings per share of continuing operations in dollars (one ADS is one share), IFRS as reported, each year from the latest filing that "
          "reports it" + (": 2000 without the Agribusiness Division spun off in that year (FY2004 20-F)" if first <= 2000 else "") +
          (", 2001 as restated in the FY2005 20-F" if first <= 2001 else ""))
    s_ += f". The Group's total diluted EPS where it differs: {tot}"
    s_ += (". The total of 2007 holds the gains on the sale of the Medical Nutrition and Gerber businesses. The company's core EPS (adjusted EPS before the "
           "Q3 2009 release) also removes recurring amortization of intangible assets, so it is not a figure excluding only one-offs and is shown only")
    if fy >= 2010:
        s_ += (". Alcon, Inc. is consolidated from August 25, 2010" + (", and wholly owned from the merger of April 8, 2011" if fy >= 2011 else ""))
    return s_


def vintage_eps(y, fy):
    """(continuing operations, total) of year y as the FY{fy} vintage has it."""
    f = [f for f in S.get(y, {}) if f <= fy]
    return (S[y][max(f)]["eps"], S[y][max(f)]["total"]) if f else (V08["eps_normalized"][str(y)], V08["eps_statutory"][str(y)])


def vintage(fy):
    p = PA[fy]
    eps, tot, rev, sh, src, shsrc = {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k, f = str(y), [f for f in S.get(y, {}) if f <= fy]
        eps[k], tot[k] = vintage_eps(y, fy)
        if f:
            rev[k], src[k] = round(S[y][max(f)]["sales"] / 1000, 3), AID[max(f)]
        else:                                               # older than every table of this range: the FY2008 vintage's figure and source
            rev[k], src[k] = V08["revenue_usd_b"][k], V08["eps_sources"][k]
        g = [g for g in SH if g <= fy and y in SH[g]]
        # a count first printed to the share or the tenth of a million keeps that precision when a later report rounds it
        if k in V08["diluted_shares_m"]:
            sh[k], shsrc[k] = V08["diluted_shares_m"][k], V08["shares_sources"][k]
        else:
            sh[k], shsrc[k] = SH[min(g)][y], AID[min(g)]
    r, f2 = S[fy][fy], f"FY{fy % 100:02d}"
    x = tax(fy)
    cogs = -next(cells(quote(p, l)) for l in text(p).split("\n") if re.fullmatch("Cost of [Gg]oods [Ss]old", label(l)) and len(cells(l)) == 3
                 and "3." not in l and cells(l)[0] < -10000)[0]
    ocf = row(p, "Cash flows? from operating activities( of continuing operations)?", 3)[0]
    capex = -row(p, "Purchase of property, plant (&|and) equipment", 3)[0]
    cash = [cells(quote(p, l)) for l in text(p).split("\n") if label(l) == "Cash and cash equivalents" and len(cells(l)) in (2, 3)][0][-2]
    us, us0, gt, gt0 = usa(fy)
    chf, usd = DIV[fy]
    rm = find(p, RETURN[fy])
    out = {
        "published": SOURCES[AID[fy]]["published"],
        "sources": sorted({*src.values(), *shsrc.values(), AID[fy]}, key=lambda s_: int(s_[2:])),
        "company": "Novartis AG", "exchange": "NYSE", "listed_symbol": "NVS", "fy_label": f2,
        "business_line": LINE[fy] + " (American Depositary Shares, each representing one share)",
        "eps_statutory": tot, "eps_normalized": eps, "eps_sources": src, "revenue_usd_b": rev, "revenue_label": "net sales from continuing operations",
        "diluted_shares_m": sh, "shares_sources": shsrc,
        "shares_note": ("diluted weighted average shares, millions, without the shares of the employee foundation in every year"
                        + (" (consolidated from 2005 and restated for 2003-2004; before 2003 the same count from the 20-Fs' US GAAP reconciliation)" if fy <= 2011 else
                           " (consolidated from 2005 and restated for 2003-2004)")),
        "pe_window_start": "1999-01-01", "normalization": eps_why(fy),
        "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(r["pretax"] / r["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{f2} income before taxes ${r['pretax']:,.0f}M / net sales ${r['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round((r["sales"] - cogs) / r["sales"] * 100, 2), "prev_fy_sales_growth": pct(r["sales"], S[fy - 1][fy]["sales"]),
        "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(gt - us, gt0 - us0),
        "tax_rate": round(x / r["pretax"], 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${r['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f2, "fcf_b": round((ocf - capex) / 1000, 2),
        "fcf_note": f"cash flows from operating activities ${ocf:,.0f}M less purchase of property, plant and equipment ${capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at year end",
        "dividend_annual": usd, "dividend_note": f"the dividend for {fy}, CHF {chf:.2f} a share, ${usd:.2f} per ADS as the FY{fy} 20-F translates it",
        "cash_return_text": f"'{rm.group(0)}' (FY{fy} 20-F)",
        "groups": divisions(fy),
        "groups_basis": f"{f2} net sales by division (FY{fy} 20-F" + ("; Alcon, Inc. from August 25, 2010)" if fy == 2010 else ")"),
        "why": "; ".join(f"'{find(p, w).group(0)}' (FY{fy} 20-F)" for w in WHY[fy]),
    }
    if fy == 2010:                                          # the note's countries leave Alcon, Inc. out
        out["geo_suffix"] = ", both without Alcon, Inc."
    if fy >= 2011:                                          # the vintages in force once CLOUD is live: read on that 20-F's own words
        docs = glob.glob(os.path.join(D, "other", ANNUAL[fy][1], "*.rows.txt"))
        assert docs and not any("cloud" in text(q_).lower() for q_ in docs), fy
        out["theme_reads"] = {"CLOUD": {"in_scope": False, "acknowledged": False, "reading": CLOUD_OUT.format(fy=fy, q=find(p, SELF_Q).group(0))}}
    return out


VINTAGES = [vintage(fy) for fy in ANNUAL]

# ═══ 2. The results releases ═════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [("Q4 2009", "NT18", "0001104659-10-002886", "2010-01-26", "Q1 2010 print (late April)"),
       ("Q1 2010", "NT20", "0001104659-10-020578", "2010-04-20", "Q2 2010 print (mid-July)"),
       ("Q2 2010", "NT21", "0001370368-10-000027", "2010-07-15", "Q3 2010 print (late October)"),
       ("Q3 2010", "NT22", "0001370368-10-000041", "2010-10-21", "Q4 2010 print (late January)"),
       ("Q4 2010", "NT23", "0001370368-11-000003", "2011-01-27", "Q1 2011 print (late April)"),
       ("Q1 2011", "NT25", "0001370368-11-000013", "2011-04-19", "Q2 2011 print (mid-July)"),
       ("Q2 2011", "NT26", "0001370368-11-000021", "2011-07-19", "Q3 2011 print (late October)"),
       ("Q3 2011", "NT27", "0001370368-11-000051", "2011-10-25", "Q4 2011 print (late January)"),
       ("Q4 2011", "NT28", "0001370368-12-000003", "2012-01-25", "Q1 2012 print (late April)"),
       ("Q1 2012", "NT30", "0001370368-12-000024", "2012-04-24", "Q2 2012 print (mid-July)"),
       ("Q2 2012", "NT31", "0001370368-12-000045", "2012-07-19", "Q3 2012 print (late October)"),
       ("Q3 2012", "NT32", "0001370368-12-000077", "2012-10-25", "Q4 2012 print (late January)"),
       ("Q4 2012", "NT33", "0001370368-13-000002", "2013-01-23", "Q1 2013 print (late April)"),
       ("Q1 2013", "NT35", "0001370368-13-000033", "2013-04-24", "Q2 2013 print (mid-July)"),
       ("Q2 2013", "NT36", "0001370368-13-000043", "2013-07-17", "Q3 2013 print (late October)"),
       ("Q3 2013", "NT37", "0001370368-13-000059", "2013-10-22", "Q4 2013 print (late January)")]
BOARD = r"The Board proposes a dividend payment of CHF %s per share for %s, up \d%% from CHF %s per share (?:in|for) %s"
RETQ = {"Q4 2009": BOARD % (r"2\.10", 2009, r"2\.00", 2008),
        "Q1 2010": r"the dividend payment for 2009 of USD 4\.5 billion \(a 13% increase from the dividend payment for 2008 of USD 3\.9 billion\)",
        "Q2 2010": r"the dividend payment for 2009 of USD 4\.5 billion \(a 14% increase from the dividend payment for 2008 of USD 3\.9 billion\)",
        "Q3 2010": r"the dividend payment for 2009 of USD 4\.5 billion",
        "Q4 2010": BOARD % (r"2\.20", 2010, r"2\.10", 2009),
        "Q1 2011": r"the dividend payment \(USD 5\.4 billion\), cash outflow for share repurchases \(USD 2\.8 billion\)",
        "Q2 2011": r"Novartis completed the share repurchase program committed to at the time of the Alcon merger announcement\. This program aggregated USD 5\.0 billion",
        "Q3 2011": r"Novartis has carried out the share repurchases committed to at the time of the Alcon merger announcement",
        "Q4 2011": r"For the full year 2011, Novartis repurchased 59\.8 million shares totaling USD 3\.5 billion",
        "Q1 2012": r"the dividend payment of USD 6\.0 billion at the end of the first quarter of 2012",
        "Q2 2012": r"Net debt increased as the dividend payment of USD 6\.0 billion exceeded year-to-date free cash flow",
        "Q3 2012": r"the dividend payment \(USD 6\.0 billion\) as well as treasury share purchases and other financing transactions \(USD 0\.1 billion\)",
        "Q4 2012": BOARD % (r"2\.30", 2012, r"2\.25", 2011),
        "Q1 2013": r"has already re-purchased 4\.1 million shares \(USD 281 million\) on the first trading line",
        "Q2 2013": r"has already re-purchased 13\.4 million shares \(USD 1\.0 billion\)",
        "Q3 2013": r"has already re-purchased 26 million shares \(USD 1\.9 billion\)"}
ORD = {"1": "First quarter", "2": "Second quarter", "3": "Third quarter", "4": "Fourth quarter"}
KEYS = {"sales": r"Net sales", "cogs": r"Cost of [Gg]oods [Ss]old", "pretax": r"Income before taxes", "tax": r"Taxes",
        "shares": r"Average number of shares outstanding [–-] Diluted \(million\)", "eps": r"Diluted earnings per share \(USD\)(\d|\(1\))?"}


def block(p, period):
    """The consolidated income statement whose own heading line is period: {name: [this period, year ago]}."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if re.fullmatch(r"Consolidated income statements( \(unaudited\))?", l.strip()) and any(x.lower().startswith(period.lower()) for x in lines[j + 1:j + 3]):
            out = {}
            for x in lines[j + 1:j + 46]:
                for k, pat in KEYS.items():
                    if k not in out and re.fullmatch(pat, label(x)) and len(cells(x)) >= 2:
                        out[k] = cells(quote(p, x))[:2]
                if "shares" in out and "eps" not in out and re.fullmatch("– Continuing operations", label(x)) and len(cells(x)) >= 2:
                    # the Q4 2009 statements still split EPS (2008 held a small discontinued operation)
                    out["eps"] = cells(quote(p, x))[:2]
                if len(out) == len(KEYS):
                    return out
    sys.exit(f"{p}: no block {period}")


def geo(p, s, s0):
    """The regional table of the period with sales s against s0: (US row, total row, Alcon left out of it), or None if the release has none."""
    lines = text(p).split("\n")
    for j, l in enumerate(lines):
        if label(l) == "Total" and len(cells(l)) == 6:
            direct = cells(l)[:2] == [s, s0]
            beyond = next((x for x in lines[j + 1:j + 3] if label(x) == "Group Total" and cells(x)[:2] == [s, s0]), None)
            if direct or beyond:
                i = max(i for i in range(j) if label(lines[i]) == "US" and len(cells(lines[i])) == 6)
                assert j - i <= 4
                if beyond:
                    quote(p, beyond)
                return cells(quote(p, lines[i])), cells(quote(p, l)), not direct
    assert not re.search(r"(?i)net sales by region\s?\d?( \(unaudited\))?\n", text(p)), p
    return None


def lc_of(ps, s, s0):
    """Net sales growth in local or constant currencies as the release prints it beside the growth in dollars."""
    g, out = math.floor((s / s0 - 1) * 100 + 0.5), {}
    for p in ps:
        for l in text(p).split("\n"):
            c = cells(l)
            if label(l) in ("Net sales", "Group Total", "Total") and c[:2] == [s, s0] and len(c) >= 4 and c[2] == g and abs(c[3] or 0) < 30 and l.count("|") >= 4:
                out.setdefault(c[3] or 0.0, (p, l))
    return g, out


def core(ps):
    """The company's core basic EPS rows, as pairs (this period, year before): the quarter's has the smallest figure, the year's the largest."""
    rs = sorted({tuple(cells(l)[:2]): (p, l) for p in ps for l in text(p).split("\n")
                 if re.fullmatch(r"Core (basic )?EPS \(USD\)", label(l)) and len(cells(l)) >= 2}.items())
    for i in (0, -1):
        quote(*rs[i][1])
    return rs[0][0], rs[-1][0]


# the year-ago columns that differ from the year-ago release's own: (as first published, as restated). 2013: IAS 19 (revised)
RESTATED = {"Q1 2013": {"pretax": (2738.0, 2659.0), "eps": (0.95, 0.92)}, "Q2 2013": {"pretax": (3215.0, 3135.0), "eps": (1.11, 1.09)},
            "Q3 2013": {"pretax": (2860.0, 2781.0), "eps": (1.00, 0.98)}}
IAS_Q = r"The Group introduced the revised IFRS accounting standard IAS 19 \(R\) “Employee Benefits”, on January 1, 2013\."
PREV = {p["quarter"]: {"sales": p["raw"]["rev_m"], "cogs": p["raw"]["cos_m"], "pretax": p["raw"]["pretax_m"], "eps": p["eps_q"]} for p in BASE["prints"]}
PREV_US = {p["quarter"]: (p["raw"]["us_m"], False) for p in BASE["prints"]}
ALCON = {"Q3 2010": (r"Sales of USD 617 million have been included in the third quarter", "Alcon is in the quarter's sales from August 25, 2010, and not in the year-ago quarter's"),
         "Q4 2010": (r"Alcon sales were USD 1\.8 billion for the quarter", "Alcon is in the quarter's sales and not in the year-ago quarter's"),
         "Q1 2011": None, "Q2 2011": None, "Q3 2011": None}
PRINTS, CARRIERS, PP, CORE_FY, EXALC = [], {}, {}, {}, {}
for q, sid, acc, day, nxt in REL:
    if len(glob.glob(os.path.join(D, "other", acc, "EX-99__*.rows.txt"))):      # from April 2012: the release and its financial report, two exhibits
        ps = [path(acc, "EX-99__*99_1.rows.txt"), path(acc, "EX-99__*99_2.rows.txt")]
    else:
        ps = [path(acc, "6-K__*.rows.txt")]
    PP[q], p = ps, ps[-1]
    qn, fy = q[1], int(q[-4:])
    d = dt.date.fromisoformat(day)
    dateline = find(ps[0], rf"Basel, {d.strftime('%B')} {d.day}, {d.year}").group(0)        # the release's own dateline
    assert day in DAYS and d.weekday() < 4                  # Monday to Thursday: the week's model is dated a later day
    furnished, filed = dated(acc)
    assert day == furnished
    term = "local currencies" if q == "Q4 2009" else "constant currencies"
    SOURCES[sid] = {"published": day, "filed": f"released {day} (dateline '{dateline}'); the text is read in the company's Form 6-K",
                    "title": f"Novartis {q} results release ({d.strftime('%B')} {d.day}, {d.year})", "url": url_for(acc, ps[0]),
                    "supports": f"{q} net sales, sales by region, cost of goods sold, income before taxes, earnings per share, growth in {term}, outlook"}
    if len(ps) == 2:
        SOURCES[sid]["supports"] += f"; the statements in its financial report, {url_for(acc, p)}"
    CARRIERS[q] = {"release": sid, "released": day, "accession": acc, "accepted": filed}
    b = block(p, ORD[qn])
    (s, s0), (c, c0), (t, t0), e, sh = b["sales"], [-x for x in b["cogs"]], b["pretax"], b["eps"], b["shares"]
    g, lcs = lc_of(ps, s, s0)
    assert len(lcs) == 1, (q, g, lcs)
    lc, lc_row = next(iter(lcs.items()))
    quote(*lc_row)
    yago = f"{q[:2]} {fy - 1}"
    was, now = PREV[yago], {"sales": s0, "cogs": c0, "pretax": t0, "eps": e[1]}
    diff = {k: (was[k], now[k]) for k in was if abs(was[k] - now[k]) > 1e-9}
    assert diff == RESTATED.get(q, {}), (q, diff)
    PREV[q] = {"sales": s, "cogs": c, "pretax": t, "eps": e[0]}
    r = geo(p, s, s0)
    assert (r is None) == (q in ("Q2 2011", "Q3 2011", "Q4 2011")), q
    raw_geo = dict.fromkeys(("geo_total_m", "geo_total_prior_m", "us_m", "us_prior_m", "intl_m", "intl_prior_m"))
    us_g = in_g = None
    if r:
        us, tot, ex = r
        assert ex == (q in ("Q3 2010", "Q4 2010", "Q1 2011")), q
        if PREV_US.get(yago) and not PREV_US[yago][1]:
            assert PREV_US[yago][0] == us[1], (q, PREV_US[yago], us)
        PREV_US[q] = (us[0], ex)
        raw_geo = {"geo_total_m": tot[0], "geo_total_prior_m": tot[1], "us_m": us[0], "us_prior_m": us[1], "intl_m": tot[0] - us[0], "intl_prior_m": tot[1] - us[1]}
        us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
        geo_note = (f"US ${us[0]:,.0f}M against ${us[1]:,.0f}M, the rest of the world (the total less the US) ${tot[0] - us[0]:,.0f}M against "
                    f"${tot[1] - us[1]:,.0f}M (as reported in dollars; the release's net sales by region" +
                    (f", which leaves out Alcon, Inc.'s ${s - tot[0]:,.0f}M)" if ex else ")"))
        if ex:
            EXALC[q] = tot[3]
    else:
        geo_note = f"the {q} release prints no net sales by region for the Group"
    (cq, cy) = core(ps)
    gm, gm0, pm, pm0 = (s - c) / s * 100, (s0 - c0) / s0 * 100, t / s * 100, t0 / s0 * 100
    pr = {"quarter": q, "fy": fy, "q": int(qn), "published": day, "source": sid, "release": d.strftime("%b ") + str(d.day),
          "release_time": f"dated '{dateline}'; the week's model is dated a later trading day, so the hour plays no part",
          "raw": {"rev_m": s, "rev_prior_m": s0, "ps_m": s, "ps_prior_m": s0, "cos_m": c, "cos_prior_m": c0, "pretax_m": t, "pretax_prior_m": t0,
                  "diluted_shares_m": sh[0], **raw_geo},
          "sales_b": round(s / 1000, 3), "sales_pct": pct(s, s0), "us_pct": us_g, "intl_pct": in_g, "geo_note": geo_note,
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
          "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "lc_pct": lc, "lc_term": term,
          "lc_note": f"net sales {lc:+.0f}% in {term}, {g:+.0f}% in dollars, as the {q} release prints them",
          "cash_return_text": f"'{find(ps, RETQ[q]).group(0)}' ({q} release)", "next_print": nxt,
          "eps_note": (f"diluted EPS ${e[0]:.2f} against ${e[1]:.2f}; the company's core basic EPS ${cq[0]:.2f} against ${cq[1]:.2f} (shown only)")}
    if q in ALCON:
        if ALCON[q]:
            pr["note"] = f"{ALCON[q][1]} ('{find(ps, ALCON[q][0]).group(0)}')"
        else:
            pr["note"] = ("Alcon is in the quarter's sales and in the year-ago quarter's only from August 25, 2010" if q == "Q3 2011" else
                          "Alcon is in the quarter's sales and not in the year-ago quarter's")
    if "pretax" in diff:
        find(ps, IAS_Q if q == "Q1 2013" else r"IAS 19")
        pr["note"] = (f"the {fy - 1} column is restated for the revised IAS 19, Employee Benefits (as first published: income before taxes ${was['pretax']:,.0f}M, "
                      f"diluted EPS ${was['eps']:.2f}); each change is measured within this release")
    if qn == "4":
        a = block(p, "Full year")
        (s, s0), (c, c0), (t, t0), (x, x0), e, sh = a["sales"], [-v for v in a["cogs"]], a["pretax"], [-v for v in a["tax"]], a["eps"], a["shares"]
        assert (e[0], s, t, x) == (S[fy][fy]["eps"], S[fy][fy]["sales"], S[fy][fy]["pretax"], tax(fy)) and abs(sh[0] - SH[fy][fy]) <= 0.5, (q, e, s, sh, x)
        r = geo(p, s, s0)
        us_g = in_g = None
        if r:
            us, tot, _ = r
            us_g, in_g = pct(us[0], us[1]), pct(tot[0] - us[0], tot[1] - us[1])
            v = next(v for v in VINTAGES if v["fy_label"] == f"FY{fy % 100:02d}")
            assert (us_g, in_g) == (v["prev_fy_us_pct"], v["prev_fy_intl_pct"]), (q, us_g, in_g)         # the 20-F repeats the release
        CORE_FY[fy], f2 = cy[0], f"FY{fy % 100:02d}"
        pr["fy_actual"] = {"fy": fy, "fy_label": f2, "eps_normalized": e[0], "revenue_usd_b": round(s / 1000, 3), "diluted_shares_m": sh[0],
                           "normalization_note": f"{f2} ${e[0]:.2f} from the {q} release", "pretax_margin": round(t / s * 100, 2),
                           "pretax_margin_note": f"{f2} income before taxes ${t:,.0f}M / net sales ${s:,.0f}M ({q} release)",
                           "gross_margin": round((s - c) / s * 100, 2), "sales_growth": pct(s, s0), "us_pct": us_g, "intl_pct": in_g,
                           "tax_rate": round(x / t, 4), "tax_note": f"{f2} taxes ${x:,.0f}M / income before taxes ${t:,.0f}M"}
        assert (e[1], s0) == (S[fy - 1][max(f for f in S[fy - 1] if f <= fy)]["eps"], S[fy - 1][fy]["sales"]), (q, "restates the year before")
        assert SOURCES[sid]["published"] == SOURCES[AID[fy]]["published"]       # the 20-F of the same day carries the year
    PRINTS.append(pr)

# ═══ 3. The outlook: words, or 'in line with' the year before (0% in constant currencies, the AZN and RCL reading) ═════════════════
FLAT = "sales growth in constant currencies"
OUTLOOK = [("Q4 2009", 2010, r"Novartis expects to maintain momentum in 2010 and increase Group net sales at a mid-single-digit percentage rate in local currencies", 0),
           ("Q1 2010", 2010, r"reaffirms expectations for Group net sales to grow at a mid-single-digit percentage rate in constant currencies \(excluding Alcon\)", 0),
           ("Q2 2010", 2010, r"Novartis expects to deliver constant currency Group sales growth at mid- to high-single-digits \(excluding Alcon\)", 0),
           ("Q3 2010", 2010, r"For the full year, Group sales will include four months of Alcon and this is expected to take constant currency sales growth into the "
                             r"low- to mid-teens\. Excluding Alcon, we maintain our previous guidance", 0),
           ("Q4 2010", 2011, r"Group constant currency sales growth is expected to be around the double-digit mark", 0),
           ("Q1 2011", 2011, r"Novartis reaffirms expectations for Group net sales to grow around the double-digit mark in 2011", 0),
           ("Q2 2011", 2011, r"Group constant currency sales growth is expected to be around the double-digit mark, based on consolidation of Alcon for four months in 2010", 0),
           ("Q3 2011", 2011, r"Group constant currency sales growth is expected to be in the low double-digits, based on the consolidation of Alcon for four months in 2010", 0),
           ("Q4 2011", 2012, r"Group constant currency net sales are expected to be in line with 2011", 1),
           ("Q1 2012", 2012, r"Group constant currency net sales are expected to be in line with 2011", 1),
           ("Q2 2012", 2012, r"Group constant currency net sales are expected to be in line with 2011", 1),
           ("Q3 2012", 2012, r"Group constant currency net sales are expected to be in line with 2011", 1),
           ("Q4 2012", 2013, r"Group constant currency net sales in 2013 are expected to be in line with 2012", 1),
           ("Q1 2013", 2013, r"Group net sales in 2013 are expected to be in line with 2012 in constant currencies", 1),
           ("Q2 2013", 2013, r"Group net sales in 2013 are now expected to grow at a low-single digit rate in constant currencies", 2),
           ("Q3 2013", 2013, r"Group net sales in 2013 are expected to grow at a low- to mid-single digit rate in constant currencies", 2)]
GUIDES = []
for q, fy, pat, kind in OUTLOOK:
    pr = next(p for p in PRINTS if p["quarter"] == q)
    w = find(PP[q], pat).group(0)
    gd = {"fy": fy, "published": pr["published"], "source": pr["source"], "doc": f"{q} release", "words": w}
    if kind == 1:
        gd.update(rev_lc_pct=[0.0, 0.0], rev_label=FLAT, rev_quote=w)
    if kind == 2:                                           # words again: the number is gone (the withdrawn-range rule)
        gd["rev_withdrawn"] = w
    GUIDES.append(gd)
find(PP["Q4 2012"], r"The estimated impact for 2012 is an additional expense of approximately USD 310 million")      # IAS 19: an estimate, no EPS

# ═══ 4. The closes against the 20-Fs' own tables of ADS prices ═══════════════════════════════════════════════════════════════════
fx = retro_tool.split_factor(_c, CUT)
ADS = {}
for fy in ANNUAL:
    for l in text(PA[fy]).split("\n"):
        if re.fullmatch(r"20\d\d", label(l)) and len(cells(l)) == 4 and 30 < (cells(l)[0] or 0) < 200:
            quote(PA[fy], l)
            assert ADS.setdefault(int(label(l)), cells(l)[2:]) == cells(l)[2:], l
assert sorted(ADS) == list(range(2005, 2013))
for y, (hi, lo) in ADS.items():
    v = [CLOSE[d] * fx for d in DAYS if d.startswith(str(y))]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011, (y, max(v), min(v), hi, lo)

# ═══ 5. The extended sheet: the base, unchanged, and the 2010-2013 facts appended ═════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"]) and all(v["published"] <= CUT for v in SOURCES.values())
F["sources"] = {**F["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
pubs = [(int(k[2:]), v["published"]) for k, v in F["sources"].items() if int(k[2:]) >= 18]
assert [n for n, _ in pubs] == list(range(18, 38)) and [p for _, p in pubs] == sorted(p for _, p in pubs), "NT18-NT37 in order of publication"
for k, new in zip(LISTS, (VINTAGES, PRINTS, GUIDES, [])):
    F[k] += new
F["release_carriers"] = {**F["release_carriers"], **CARRIERS}
F["sensitivity"] = {**F["sensitivity"], "core_basic_eps_2010_2013": {str(y): v for y, v in CORE_FY.items()},
                    "constant_currency_growth_without_alcon_2010_2013": EXALC,
                    "income_before_taxes_ifrs_to_core_m_2010_2013": {str(y): v for y, v in RECON.items()}}
DOC = ("2010-2013 (gen_not_2010.py, appended to the 2008-2009 sheet, every earlier fact unchanged): the FY2009-FY2012 20-Fs and the sixteen results releases of "
       "Q4 2009 to Q3 2013. EPS stays IFRS diluted as reported; core EPS is shown only. 'In line with' the year before is read as 0% growth in constant "
       "currencies (2012, and 2013 to the Q2 2013 release); every other outlook is in words.")
F = {"_doc": F["_doc"], "_doc_2010_2013": DOC, **{k: v for k, v in F.items() if k != "_doc"}}
for k in BASE0:
    if k in ("sources", "release_carriers", "sensitivity"):
        assert all(F[k][i] == v for i, v in BASE0[k].items()), k
    elif k in LISTS:
        assert F[k][:len(BASE0[k])] == BASE0[k], k
    else:
        assert F[k] == BASE0[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_not_2010.json"), "w", encoding="utf-8") as fh:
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
