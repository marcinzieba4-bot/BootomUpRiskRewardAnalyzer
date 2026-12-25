#!/usr/bin/env python3
"""Extend retro/facts/BNY.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as the three earlier generators: each figure from its own row by label (the row is kept), every rate
computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before
2021-12-31 are read. Run (the downloads, CIK 1390777):

    edgar.py index 1390777 <dir>/bny
    edgar.py fetch 1390777 <dir>/bny --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/bny/gen_bny_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/BNY.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bny_2018.json

--facts-in is the 2008-2017 sheet gen_bny_2014.py writes (default: retro/facts/BNY.json, which must then hold 2008-2017 only). A year or
a figure no 2018-2021 filing reports keeps the last earlier vintage's figure and source.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/bny -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding bny/ as edgar.py wrote it; keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/BNY.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/BNY.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_bny_2018.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1390777
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "bny", "allrows.json")))}
chart = retro_tool.chart("BNY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK = {}          # verbatim checklist: file -> strings
TEXT = {}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "BNY.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2017 only"
f = copy.deepcopy(old)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY16"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, "bny", sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(".rows.txt")]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def numbers(rest):
    """The numbers of a row after its label; dashes are zero, footnote marks and percent signs are dropped."""
    out = []
    for t in rest.split("|"):
        t = t.strip().replace("$", "").replace("*", "").replace(" ", "").rstrip("%")
        if t in ("—", "-", "–", "--"):
            out.append(0.0)
        elif re.fullmatch(r"\(?(\d[\d,]*\.?\d*|\.\d+)\)?", t):
            v = float(t.strip("()").replace(",", ""))
            out.append(-v if t.startswith("(") else v)
    return out


def row(path, label, n, start=0, stop=None, exact=True):
    """The first line in [start, stop) that starts with `label` (a regex) followed by exactly `n` numbers (at least, if not exact)."""
    L = lines(path)
    rx = re.compile(r"(?:%s)(?: ?\([a-g]\))*(?=\s*\|)" % label, re.I)      # a footnote mark may follow the label
    for i in range(start, len(L) if stop is None else stop):
        m = rx.match(L[i])
        if m:
            v = numbers(L[i][m.end():])
            if (len(v) == n) if exact else (len(v) >= n):
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v[:n]
    raise AssertionError((path, label, n, start, stop))


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    d, hm = t.date().isoformat(), t.strftime("%H:%M")
    assert START <= d <= CUT, acc
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return min(x for x in TDAYS if x >= d), f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


SRC = {}


def source(i, acc, path, title, supports):
    p, filed = published(acc)
    assert f"BNY{i}" not in f["sources"] and f"BNY{i}" not in SRC
    fn = os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
    SRC[f"BNY{i}"] = dict(published=p, filed=filed, title=title, url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}",
                          supports=supports)
    return f"BNY{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
SN = lambda s: int(s[3:])
BNYM = "The Bank of New York Mellon Corporation"

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2017: "0001390777-18-000069", 2018: "0001390777-19-000050", 2019: "0001390777-20-000044", 2020: "0001390777-21-000037"}
F = {y: doc(a, "EX-13.1__") for y, a in K.items()}
F10K = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2017": "0001390777-18-000004", "Q1 2018": "0001390777-18-000076", "Q2 2018": "0001390777-18-000112", "Q3 2018": "0001390777-18-000128",
       "Q4 2018": "0001390777-19-000004", "Q1 2019": "0001390777-19-000062", "Q2 2019": "0001390777-19-000079", "Q3 2019": "0001390777-19-000103",
       "Q4 2019": "0001390777-20-000006", "Q1 2020": "0001390777-20-000050", "Q2 2020": "0001390777-20-000071", "Q3 2020": "0001390777-20-000089",
       "Q4 2020": "0001390777-21-000004", "Q1 2021": "0001390777-21-000045", "Q2 2021": "0001390777-21-000069", "Q3 2021": "0001390777-21-000094"}
TENQ = {"Q1 2018": "0001390777-18-000083", "Q2 2018": "0001390777-18-000113", "Q3 2018": "0001390777-18-000129", "Q1 2019": "0001390777-19-000063",
        "Q2 2019": "0001390777-19-000080", "Q3 2019": "0001390777-19-000104", "Q1 2020": "0001390777-20-000062", "Q2 2020": "0001390777-20-000072",
        "Q3 2020": "0001390777-20-000090", "Q1 2021": "0001390777-21-000046", "Q2 2021": "0001390777-21-000070", "Q3 2021": "0001390777-21-000095"}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
EV = {"day18": ("0001193125-18-074146", "EX-99.1__"), "plan18": ("0001193125-18-207736", "8-K__"), "plan18b": ("0001193125-18-346122", "8-K__"),
      "plan19": ("0001193125-19-184392", "8-K__"), "pin": ("0001193125-19-243451", "8-K__"), "ccar20": ("0001193125-20-182937", "EX-99.1__"),
      "slides20": ("0001390777-21-000004", "EX-99.3__"), "plan21": ("0001193125-21-202195", "8-K__"), "reseg": ("0001390777-21-000110", "8-K__")}
FEV = {k: doc(a, p) for k, (a, p) in EV.items()}
EVT = {"day18": ("investor day presentation of 2018-03-08 (8-K exhibit 99.1)", "FY2017 operating EPS and its reconciliation; the outlook for parts of 2018 and the "
                 "profile of 2019"),
       "plan18": ("8-K (Item 8.01): share repurchase of up to $2.4 billion", "the 2018 capital plan"),
       "plan18b": ("8-K (Item 8.01): share repurchase of up to an additional $830 million", "the addition to the 2018 capital plan"),
       "plan19": ("8-K (Item 8.01): share repurchase of up to $3.94 billion", "the 2019 capital plan"),
       "pin": ("8-K (Item 8.01): sale of the interest in Promontory Interfinancial Network agreed", "the agreement of 2019-09-11 and the expected gain"),
       "ccar20": ("news release on the 2020 capital review (8-K exhibit 99.1)", "no open market repurchases in the third quarter of 2020"),
       "slides20": ("Q4 2020 financial highlights (8-K exhibit 99.3)", "the outlook for parts of 2021"),
       "plan21": ("8-K (Item 8.01): share repurchase of up to $6.0 billion", "the repurchase plan to the end of 2022"),
       "reseg": ("8-K (Item 8.01): new business segments", "Investment Services divided into two segments from the fourth quarter of 2021")}
S, n = {}, max(int(i[3:]) for i in old["sources"]) + 1                # numbered in filing order after the 2008-2017 sources
assert n == 95
QS = "statement of income, assets under custody and administration, Tier 1 ratio and diluted EPS"
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", y, a) for y, a in K.items()]
               + [(FILINGS[a][1], "x" + k, k, a) for k, (a, _) in EV.items()])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, FREL[x], f"{BNYM} {x} earnings release (8-K exhibit 99.1)", f"{x} {QS}" + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else ""))
    elif kind == "10-K":
        S[x] = source(n, a, F[x], f"{BNYM} FY{x} 10-K (annual report, exhibit 13.1)",
                      f"the financial summary ({x - (4 if x < 2020 else 2)}-{x}) and the statement of income: the FY{x % 100:02d} history vintage; "
                      "with the 10-K's business description and risk factors")
    else:
        S[x] = source(n, a, FEV[x], f"{BNYM} {EVT[x][0]}", EVT[x][1])
    n += 1
PUB = {y: SRC[S[y]]["published"] for y in K}

# ── annual tables ─────────────────────────────────────────────────────────────────
FUND = r"(\(loss\) )?Income( \(loss\))? (of|from) consolidated (asset|investment) management funds"
SEL, STM = {}, {}
for y in K:
    m_ = 5 if y < 2020 else 3                  # the FY2020 summary has three years
    fl, ys = F[y], list(range(y, y - m_, -1))
    a = first(fl, r"^Fee and other revenue \|(.*\d){%d}" % (2 * m_))
    d = {m: row(fl, lab, m_, a, a + 9) for m, lab in {"fee_rev": "Fee and other revenue", "nii": "Net interest revenue", "fund": FUND, "rev": "Total revenue",
                                                    "provision": "Provision for credit losses", "expense": "Noninterest expense",
                                                    "pretax": "Income before income taxes"}.items()}
    j = first(fl, r"^Earnings per share applicable to common shareholders", a)
    d["eps"] = row(fl, "Diluted", m_, j, j + 4)
    d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: d[m][1][z] for m in d}
        assert abs(g["fee_rev"] + g["fund"] + g["nii"] - g["rev"]) <= 1, (y, z, g)
        assert abs(g["rev"] - g["provision"] - g["expense"] - g["pretax"]) <= 1, (y, z, g)
    SEL[y] = d
    ys3 = [y, y - 1, y - 2]                                      # the three-year statement of income
    a = lines(fl).index("Consolidated Income Statement", a + 900)
    d = {"as": row(fl, "Asset servicing( fees)?", 3, a, a + 20), "is": row(fl, "Issuer services( fees)?", 3, a, a + 20), "cs": row(fl, "Clearing services( fees)?", 3, a, a + 20),
         "am": row(fl, "Investment management and performance fees", 3, a, a + 20),
         "pretax": row(fl, r"Income before income taxes", 3, a, a + 70), "tax": row(fl, r"Provision for income taxes", 3, a, a + 70),
         "shares": row(fl, "Diluted", 3, a, a + 110)}
    d = {m: (r, dict(zip(ys3, v))) for m, (r, v) in d.items()}
    d["shares"] = (d["shares"][0], {z: v / 1000 for z, v in d["shares"][1].items()})             # thousands -> millions
    d["fees"] = ([d[m][0] for m in ("as", "is", "cs")], {z: sum(d[m][1][z] for m in ("as", "is", "cs")) for z in ys3})
    assert all(abs(d["pretax"][1][z] - SEL[y]["pretax"][1][z]) <= 1 for z in ys3), y
    assert 850 < d["shares"][1][y] < 1100, y
    STM[y] = d
GAAP = {2017: {2017: 3.72, 2016: 3.15, 2015: 2.71, 2014: 2.15, 2013: 1.73}, 2018: {2018: 4.04, 2017: 3.72, 2016: 3.15, 2015: 2.71, 2014: 2.15},
        2019: {2019: 4.51, 2018: 4.04, 2017: 3.72, 2016: 3.15, 2015: 2.71}, 2020: {2020: 3.83, 2019: 4.51, 2018: 4.04}}
assert {y: SEL[y]["eps"][1] for y in K} == GAAP

# the company's own diluted EPS for the year without the items it names: no annual report from FY2017 on prints one, so each is taken from the filing
# that does; the FY2017 one first in the investor day slides of March 2018, the later ones in the Q4 release's full-year table
quote(FEV["day18"], "Net income applicable to common shareholders–Non-GAAP $3,450 $3.17 $3,755 $3.57")
quote(FEV["day18"], "EPS $3.72 ($0.15) $3.57 13%")
CO = {"day18": {2017: 3.57}}
CO_ROW = {}
for q, n_, pick in (("Q4 2018", 6, {2018: 2, 2017: 5}), ("Q4 2019", 6, {2019: 2, 2018: 5}), ("Q4 2020", 2, {2020: 0, 2019: 1})):
    a = first(FREL[q], "^FULL-YEAR CONSOLIDATED FINANCIAL HIGHLIGHTS")
    r_, v_ = row(FREL[q], "Diluted earnings per common share" + (" – Non-GAAP" if q == "Q4 2020" else ""), n_, a, a + 34, exact=False)
    CO[q], CO_ROW[q] = {z: v_[i] for z, i in pick.items()}, r_
assert CO == {"day18": {2017: 3.57}, "Q4 2018": {2018: 4.21, 2017: 3.57}, "Q4 2019": {2019: 4.02, 2018: 4.21}, "Q4 2020": {2020: 4.01, 2019: 4.02}}, CO
for y in K:                                     # no annual report of the range prints any of the four
    t = " ".join(lines(F[y]) + lines(F10K[y]))
    assert not [e for e in ("$3.57", "$4.21", "$4.02", "$4.01") if e in t], y
XCL = {2017: "without the estimated net benefit of the U.S. tax legislation and the severance, litigation, asset impairment and securities losses it names",
       2018: "without the notable items it names (adjustments to the estimates for the U.S. tax legislation, severance, real estate consolidation and litigation expense)",
       2019: "without the notable items it names (a gain on the sale of an equity investment, severance, net securities losses, litigation expense, a lease-related impairment "
             "and a reduction of reserves for a tax-related exposure)",
       2020: "without the notable items it names (litigation expense, severance, losses on business sales and real estate charges)"}
quote(FREL["Q4 2018"], "Includes adjustments to provisional estimates for U.S. tax legislation and other changes, severance, expenses associated with consolidating real estate and "
                       "litigation expense, each recorded in 4Q18.")
quote(FREL["Q4 2019"], "Includes a gain on sale of an equity investment, severance, net securities losses and litigation expense recorded in 4Q19. Also includes a lease-related "
                       "impairment and a net reduction of reserves for tax-related exposure of certain investment management funds recorded in 3Q19.")
quote(FREL["Q4 2020"], "Notable items in 2020 include litigation expense, severance, losses on business sales and real estate charges recorded in 4Q20.")
TAX17 = quote(F[2017], "including an estimated net benefit related to U.S. tax legislation of $427 million, or $0.41 per common share, and severance, litigation and other charges")
quote(F[2017], "severance, litigation and other charges of $246")     # the sentence runs over the page

G17 = f"GAAP, '{TAX17}' ($246 million): no filing to date prints an EPS for the year without them"

GLOB = "BNY Mellon is a global company that manages and services assets for financial institutions, corporations and individual investors in 35 countries"
BUS = {2017: f"With a more than 225-year history, {GLOB} and more than 100 markets.", 2018: f"With a more than 230-year history, {GLOB}.",
       2019: f"With a 235-year history, {GLOB}.", 2020: f"With a history of more than 235 years, {GLOB}."}
FEE = ("We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely affected by slowing in market activity, weak "
       "financial markets, underperformance and/or negative trends in savings rates or in investment preferences.")
CMP = "Many businesses in which we operate are intensely competitive around the world."
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]      # the reading of the earlier vintages, word for word
WORDS = {"CLOUD": r"\bcloud", "ECOMMERCE": r"e-?commerce|electronic commerce", "STREAMING": r"streaming|television|cord-cutting", "EV": r"electric[- ](vehicle|car)",
         "CRYPTO": r"crypto|bitcoin|blockchain|digital asset|digital currenc|virtual currenc"}
for y in K:
    quote(F[y], FEE)
    quote(F[y], CMP)
    quote(F[y], BUS[y])
    quote(F[y], "(NYSE: BK)")
    t = " ".join(lines(F10K[y]) + lines(F[y]))
    assert not re.search(r"\bcyclical", t, re.I), y
    assert {k: len(re.findall(rx, t, re.I)) for k, rx in WORDS.items()} == {"CLOUD": 3 if y == 2020 else 0, "ECOMMERCE": 0, "STREAMING": 0, "EV": 0,
                                                                            "CRYPTO": {2019: 1, 2020: 4}.get(y, 0)}, (y, {k: len(re.findall(rx, t, re.I)) for k, rx in WORDS.items()})
CLOUD = {y: f"the FY{y} 10-K and its annual report do not contain the word cloud" for y in K}
CLOUD[2020] = ("the FY2020 annual report uses the word only of the company's own systems ('" +
               quote(F[2020], "we and third parties have begun to incorporate cloud technologies and as our reliance on this technology grows, it may become critical to the operation of our "
                              "systems and platforms.") + "')")
CLI = {2017: "says '" + quote(F[2017], "Due to the nature of our business and our robust business recovery systems and processes, we are not materially impacted by climate change, nor do we "
                                       "expect material impacts in the near term.") + "'"}
CAT = ("Catastrophic events, including those caused by climate change, could also negatively impact the purchase of our products and services if those events result in reduced capital "
       "markets activity, lower asset price levels, or disruptions in general economic activity, or in financial market settlement functions")
for y in (2018, 2019):
    CLI[y] = f"names climate change as a cause of events that could disturb operations and markets: '{quote(F[y], CAT)}'"
CLI[2020] = ("has a risk factor on clients and reputation: '" + quote(F[2020], "Climate change concerns could adversely affect our business, affect client activity levels and damage our "
                                                                              "reputation.") + "'")
CRY = ("In the future, financial technology firms may be able to provide traditional banking products and services by obtaining a bank-like charter, such as the OCC’s fintech charter, or "
       "offer cryptocurrencies.")
CRY_OWN = quote(F[2020], "We have recently announced a strategic initiative to develop a multi-asset digital custody and administration platform for traditional and digital assets, "
                         "including cryptocurrencies.")


def theme_notes(y):
    """What the 10-K in force says on each era theme whose scope names no bank (read before any model was built)."""
    out = {"ECOMMERCE": f"the FY{y} annual report does not contain the word", "STREAMING": f"the FY{y} annual report does not contain the word",
           "ENERGY_TRANSITION": f"the FY{y} annual report {CLI[y]}"}
    if y >= 2018:                              # EV is live from 2020-01-01, when the FY2018 10-K is in force
        out["EV"] = f"the FY{y} 10-K and its annual report do not name electric vehicles"
    return out


X09 = PREV["eps_excluded"]["2009"]


def norm_text(y, day=False):
    y0 = y - 9
    parts = ["diluted EPS from continuing operations, on the merged company's share"]
    if y0 <= 2008:
        parts[0] += (": the company's figure excluding merger and integration expense stands for 2008 as its FY2008 10-K first printed it (the later 10-Ks print the year at GAAP "
                     "only)")
    parts[0] += f"{';' if y0 <= 2008 else ':'} {max(2010, y0)}-2012 GAAP, no filing prints those years without one-off items"
    co = [f"{z} ${PREV['eps_normalized'][str(z)]:.2f} {PREV['eps_company'][str(z)].split(' ', 1)[1]}" for z in range(2013, 2017)]
    if y > 2017 or day:
        co += [f"{z} ${e:.2f} {XCL[z]} (GAAP ${GAAP[z][z]:.2f})" for z, e in ((2017, 3.57), (2018, 4.21), (2019, 4.02), (2020, 4.01)) if z <= y]
    parts.append(", ".join(co[:-1]) + " and " + co[-1] + " are the company's own figures"
                 + (", kept where its later 10-Ks print the years at GAAP only"))
    if y == 2017 and not day:
        parts.append(f"2017 $3.72 is {G17}")
    if y0 <= 2009:
        parts.append(f"2009 is excluded, {X09}")
    parts.append("no year in the history needs the AAPL FY2002 test or its mirror")
    return "; ".join(parts)


V = []


def latest_from(z, key, y):
    """Year z's figure and source from the vintages before y (the latest first), then the 2008-2017 sheet's last one."""
    v = V[-1] if V else PREV
    val, src = {"rev": ("revenue_usd_b", "revenue_sources"), "sh": ("diluted_shares_m", "shares_sources")}[key]
    return v[val][str(z)], v[src][str(z)]


def vintage(y, day=False):
    """A 10-K vintage: the ten fiscal years to the latest one, each figure from the latest filing that reports it. day: the FY2017 history again on
    2018-03-08, when the investor day slides first print the year's EPS without the one-off items (an 8-K is a vintage from its own day where it
    moves a yearly figure of the history)."""
    by = SRC[S["day18"]]["published"] if day else PUB[y]
    eps, rev, sh, esrc, rsrc, ssrc, comp_ = {}, {}, {}, {}, {}, {}, {}
    fil = [("day18", CO["day18"])] + [(q, CO[q]) for q in ("Q4 2018", "Q4 2019", "Q4 2020")]
    for z in range(y - 9, y + 1):
        zs = str(z)
        rev[zs], rsrc[zs] = (round(SEL[y]["rev"][1][z] / 1000, 4), S[y]) if z in SEL[y]["rev"][1] else latest_from(z, "rev", y)
        sh[zs], ssrc[zs] = (round(STM[y]["shares"][1][z], 3), S[y]) if z in STM[y]["shares"][1] else latest_from(z, "sh", y)
        if z <= 2016:
            if zs in PREV["eps_normalized"]:   # 2009 is excluded
                eps[zs], esrc[zs] = PREV["eps_normalized"][zs], PREV["eps_sources"][zs]
            if zs in PREV["eps_company"]:
                comp_[zs] = PREV["eps_company"][zs]
            continue
        got = [(k, c[z]) for k, c in fil if z in c and SRC[S[k]]["published"] <= by]
        if got:                               # the company's own figure, from the latest filing that prints one
            eps[zs], esrc[zs] = got[-1][1], S[got[-1][0]]
            comp_[zs] = f"${eps[zs]:.2f} {XCL[z]} (GAAP ${GAAP[z][z]:.2f})"
        else:
            eps[zs], esrc[zs] = SEL[y]["eps"][1][z], S[y]
    a, st = SEL[y], STM[y]
    revy, rev0, pt = a["rev"][1][y], a["rev"][1][y - 1], a["pretax"][1][y]
    margin, lab = r2(pt / revy * 100), f"FY{y % 100:02d}"
    comp = {"Securities servicing fees": st["fees"][1], "Investment management and performance fees": st["am"][1], "Net interest revenue": a["nii"][1]}
    comp["Other fee revenue, securities gains and losses, consolidated funds"] = {z: a["rev"][1][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    groups = [[g, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y]))] for g, c in comp.items()]
    groups.sort(key=lambda x: -x[1])
    assert all(c[z] > 0 for c in comp.values() for z in (y, y - 1)), groups
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${revy:,.0f}M"
    used = sorted(set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {S[y]}, key=SN)
    main = S["day18"] if day else S[y]
    out = dict(
        published=by, sources=[main] + [s for s in used if s != main], fy_label=lab, kind="DURABLE",
        why=f"'{BUS[y]}' '{FEE}' '{CMP}' (FY{y} 10-K, business description and risk factors): " + DUR,
        eps_normalized=eps, eps_sources=esrc, eps_excluded={"2009": X09} if y <= 2018 else {}, eps_first_excluded={}, eps_company=comp_, revenue_usd_b=rev,
        revenue_sources=rsrc, diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin,
        prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(st["tax"][1][y] / pt, 4), tax_note=f"{lab} income taxes ${st['tax'][1][y]:,.0f}M on pre-tax ${pt:,.0f}M",
        business_line=PREV["business_line"], groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=BNYM, exchange="NYSE", symbol="BK",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in a] + st["fees"][0] + [st[m][0] for m in ("am", "pretax", "tax", "shares")],
        normalization=norm_text(y, day), cloud_note=CLOUD[y], theme_notes=theme_notes(y))
    if day:
        out["tenk_published"] = PUB[y]         # notices still count from the 10-K
    if y >= 2019:
        out["crypto_quote"] = quote(F[y], CRY)
    if y == 2020:
        out["crypto_own_quote"] = CRY_OWN
    return out


for y_, d_ in ((2017, False), (2017, True), (2018, False), (2019, False), (2020, False)):
    V.append(vintage(y_, d_))
assert [v["published"] for v in V] == sorted(v["published"] for v in V)

# ── prints: each release's own condensed statement of income (the quarter, the quarter before, the year-ago quarter[, year to date, prior]) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: ("March", 31), 2: ("June", 30), 3: ("Sept", 30), 4: ("Dec", 31)}
STMT = {"as": "Asset servicing( fees)?", "is": "Issuer services( fees)?", "cs": "Clearing services( fees)?", "nonint": "Total fee and other revenue", "nii": "Net interest revenue",
        "fund": FUND, "provision": "Provision for credit losses", "expense": "Total noninterest expense", "pretax": "Income before income taxes",
        "tax": r"(Provision|\(Benefit\) provision|Provision \(benefit\)|Benefit) ?for income taxes"}


def statement(fl, n, fund=True):
    """fund: the release has a line of its own for the consolidated investment management funds (to Q4 2020; from Q1 2021 it is in other revenue)."""
    a = first(fl, r"^(Condensed )?Consolidated Income Statement( \(unaudited\))?$")
    d = {m: row(fl, lab, n, a, a + 62) for m, lab in STMT.items() if m != "fund" or fund}
    if not fund:
        assert not [x for x in lines(fl)[a:a + 45] if re.match(FUND + r" \|", x, re.I)]
        d["fund"] = ("", [0.0] * n)
    tot = row(fl, "Total revenue", n, a, a + 45)[1]
    assert all(abs(d["nonint"][1][j] + d["fund"][1][j] + d["nii"][1][j] - tot[j]) <= 1 for j in range(n))
    row(fl, "Total investment services fees", n, a, a + 20)      # treasury services in; the signal keeps asset, issuer and clearing services
    d["fees"] = ([d[m][0] for m in ("as", "is", "cs")], [sum(d[m][1][j] for m in ("as", "is", "cs")) for j in range(n)])
    for i in range(a, a + 125):                                  # the first "Diluted" row in dollars after the statement
        if re.match(r"Diluted(?: ?\([a-g]\))*\s*\|", lines(fl)[i]) and max(map(abs, numbers(lines(fl)[i].split("|", 1)[1])[:n])) < 10:
            d["eps"] = row(fl, "Diluted", n, i, i + 1)
            break
    return d


def by_quarter(fl, i, q):
    """The value of quarter q in row i, by the nearest header above that names five quarters (3Q13 | 4Q13 | ...)."""
    t = f"{q[1]}Q{q[-2:]}"
    for j in range(i, max(0, i - 125), -1):
        h = re.findall(r"\b\dQ\d\d\b", lines(fl)[j])
        if len(h) >= 5 and "|" in lines(fl)[j]:
            CHECK.setdefault(fl, []).append(lines(fl)[i])
            return numbers(lines(fl)[i].split("|", 1)[1])[h[:5].index(t)]
    raise AssertionError((fl, i, q))


def by_date(fl, i, q):
    """The value of quarter-end q in row i of the capital ratios table, by the table's own header of dates."""
    m, d = MON[int(q[1])]
    for j in range(i, i - 30, -1):
        if re.match(r"Capital (and liquidity )?ratios \|", lines(fl)[j], re.I):
            h = re.findall(r"(March|June|Sept|Dec)\.? ?(\d\d), ?(\d{4})", lines(fl)[j])
            CHECK.setdefault(fl, []).append(lines(fl)[i])
            return numbers(lines(fl)[i].split("|", 1)[1])[h.index((m, str(d), q[3:]))]
    raise AssertionError((fl, i, q))


def derived(r):
    """Growth rates, margins and gaps from the raw figures."""
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    m1, m0, rg = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_m_prior"] / r["revenue_m_prior"] * 100, g("revenue_m")
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(rg), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(g("expense_m") - rg),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=r1((m1 - m0) * 100))


SUM = "securities servicing fees are the sum of asset, issuer and clearing services"
NOTES = {
    "Q4 2017": ("the losses on renewable energy investments under the new tax law are in revenue, the charges in expense, as published",
                ["Includes $320 million negative impact related to U.S. tax legislation and other charges (a); which decreased total revenue growth by 8%",
                 "U.S. tax legislation estimated net benefit of $427 million, or $0.41 per common share", "Severance, litigation and other charges of $246 million, or $0.24 per common share (a)"]),
    "Q1 2018": ("", []),
    "Q2 2018": ("the year-ago quarter's revenue holds lease-related gains", ["Fee revenue decreased year-over-year primarily reflecting the lease-related gains recorded in 2Q17"]),
    "Q3 2018": ("the litigation expense and the lower tax rate are in, as published", ["Litigation increased expenses 2%; $(0.05) per common share",
                "Lower tax rate due to adjusted estimates for U.S. tax legislation and other changes; $0.05 per common share"]),
    "Q4 2018": ("the year-ago quarter's revenue holds the losses under the new tax law, so the growth is that of the published figures",
                ["Total revenue of $4.0 billion, increased 7%; decreased 1% excluding notable items (a)",
                 "4Q18 results include $(155) million, or $(0.16) per share, for severance, real estate and litigation, offset by adjustments to estimates for U.S. tax legislation and other "
                 "changes."]),
    "Q1 2019": ("the year-ago columns hold a reclassification", ["In 1Q19, we reclassified certain platform-related fees to clearing services fees from investment management and performance "
                                                                 "fees. Prior periods have been reclassified."]),
    "Q2 2019": ("", []),
    "Q3 2019": ("the lease-related impairment is in revenue, as published", ["Net interest revenue decreased 18%, driven by lease-related impairment of $70 million; $(0.06) per common share"]),
    "Q4 2019": ("the gain on the sale of an equity investment is in revenue and in its growth, as published; it is a single sale, not a pace of growth",
                ["Total revenue of $4.8 billion, increased 19%; decreased slightly excluding notable items (b)",
                 "4Q19 results include $460 million, or $0.50 per share, for the gain on sale of an equity investment, offset by severance, net securities losses and litigation."]),
    "Q1 2020": ("the provision for credit losses is up from $7 million a year earlier; repurchases are suspended",
                ["1Q20 share repurchases completed prior to the temporary suspension announced jointly with the Financial Services Forum on March 15."]),
    "Q2 2020": ("the provision and waived money market fees are in, as published",
                ["Provision for credit losses of $143 million primarily reflecting increased downgrades and the continuation of the challenging macroeconomic outlook.",
                 "Fee revenue increased 2% primarily reflecting higher fees in Pershing and Asset Servicing, partially offset by money market fee waivers"]),
    "Q3 2020": ("waived money market fees are in, as published", ["Fee revenue decreased 1% primarily reflecting higher money market fee waivers"]),
    "Q4 2020": ("the year-ago quarter's revenue holds the gain on the sale of an equity investment, so the decline is that of the published figures",
                ["Total revenue of $3.8 billion, decreased 20%; 2% excluding notable items (b)", "Money market fee waivers decreased fee revenue by 4%"]),
    "Q1 2021": ("waived money market fees are in, as published; the release moves the consolidated funds into other revenue",
                ["Fee revenue increased 6% excluding money market fee waivers (a)", "Income (loss) from consolidated investment management funds was reclassified to investment and other income."]),
    "Q2 2021": ("waived money market fees and the release of credit loss provisions are in, as published", ["Fee revenue increased 10% excluding money market fee waivers (a)",
                "Provision for credit losses was a benefit of $86 million"]),
    "Q3 2021": ("waived money market fees and litigation reserves are in, as published", ["Fee revenue increased 11% excluding money market fee waivers (a)",
                "3% of the increase driven by litigation reserves"]),
}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
negm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
AUC_LAB = r"AUC/A at period end \(in trillions\)( \(current period is preliminary\))?"
AUM_LAB = r"(Ending balance of AUM|AUM \(in billions\)( \(current period is preliminary\))?)"
AVG_LAB = r"Average common shares and equivalents outstanding - diluted( \(in thousands\))?"


def find(fl, rx, k=0):
    hits = [i for i, x in enumerate(lines(fl)) if re.match(rx + r"(?: ?\([a-g]\))*\s*\|", x)]
    assert hits, (fl, rx)
    return hits[k]


def read_release(q, fl):
    """One release: raw figures, EPS, Tier 1 ratio, average diluted shares (quarter[, year]) and the statement's rows."""
    qn = int(q[1])
    st = statement(fl, 3 if qn == 1 else 5, fund=q[3:] < "2021")
    v = {m: st[m][1] for m in st}
    rev = [v["nonint"][j] + v["fund"][j] + v["nii"][j] for j in range(len(v["nii"]))]
    for j in range(len(rev)):
        assert abs(rev[j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j, rev[j], v)
    yo = f"Q{qn} {int(q[3:]) - 1}"
    ia, im = find(fl, AUC_LAB), find(fl, AUM_LAB)
    a1, a0, am = by_quarter(fl, ia, q), by_quarter(fl, ia, yo), by_quarter(fl, im, q)
    assert 29 < a1 < 46 and 29 < a0 < 46 and 1600 < am < 2500, (q, a1, a0, am)
    it = [i for i, x in enumerate(lines(fl)) if re.match(r"Tier 1 capital ratio(?: ?\([a-g]\))*\s*\|", x)
          and any(re.match(r"Capital (and liquidity )?ratios \|", lines(fl)[j], re.I) for j in range(max(0, i - 22), i))]
    k = 1 if q == "Q4 2017" else 0             # Q4 2017 prints two approaches (the Advanced one, the second); the later releases one ratio, the lower of the two
    assert (len(it) >= 2) if k else (len(it) == 1), (q, it)
    t1 = by_date(fl, it[k], q)
    dil = [i for i, x in enumerate(lines(fl)) if re.match(r"Diluted(?: ?\([a-g]\))*\s*\|", x) and max(map(abs, numbers(x.split("|", 1)[1])[:3])) > 500000]
    if dil:                                    # average diluted shares, thousands
        rd, vd = row(fl, "Diluted", 3 if qn == 1 else 5, dil[-1], dil[-1] + 1)
        shares, rsh = [vd[0]] + ([vd[3]] if qn == 4 else []), [rd]
    else:                                      # from Q1 2019 in the highlights table; a Q4 release has a second one for the year
        ix = [i for i, x in enumerate(lines(fl)) if re.match(AVG_LAB + r"\s*\|", x)]
        assert len(ix) == (2 if qn == 4 else 1), (q, ix)
        rs_ = [row(fl, AVG_LAB, 2, i, i + 1, exact=False) for i in ix]
        shares, rsh = [x[1][0] for x in rs_], [x[0] for x in rs_]
    assert all(800000 < x < 1100000 for x in shares), (q, shares)
    raw = dict(revenue_m=rev[0], revenue_m_prior=rev[2], revenue_prev_q_m=rev[1], custody_t=a1, custody_t_prior=a0, aum_b=am)
    for m, k_ in (("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k_], raw[k_ + "_prior"] = v[m][0], v[m][2]
    rows = dict({m: st[m][0] for m in st if st[m][0]}, custody=lines(fl)[ia], aum=lines(fl)[im], tier1=lines(fl)[it[k]], shares=rsh)
    return st, v, rev, raw, t1, shares, rsh, rows


def texts(q, raw, eps, eps0, t1, dil):
    parts = ("fee and other revenue, income of consolidated investment management funds and net interest revenue" if q[3:] < "2021" else
             "fee and other revenue, the consolidated investment management funds in, and net interest revenue")
    return dict(
        sales_note=f"revenue ({parts}) {negm(raw['revenue_m'])} vs {negm(raw['revenue_m_prior'])} a year earlier, {negm(raw['revenue_prev_q_m'])} the quarter before",
        custody_note=(f"assets under custody and administration ${raw['custody_t']:.1f} trillion vs ${raw['custody_t_prior']:.1f} trillion a year earlier; "
                      f"assets under management ${raw['aum_b']:,.0f} billion; securities servicing fees ${raw['fees_m']:,.0f}M vs ${raw['fees_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS {usd(eps)} vs {usd(eps0)}, GAAP",
        shares_note=(f"provision for credit losses {negm(raw['provision_m'])} vs {negm(raw['provision_m_prior'])}; Tier 1 capital ratio {t1:.1f}%; diluted shares "
                     f"{dil:,.0f}M; noninterest expense ${raw['expense_m']:,.0f}M vs ${raw['expense_m_prior']:,.0f}M"))


def full_year(q, fl, st, v, rev, shares, rsh):
    """FY actuals of a Q4 release: EPS at the company's own figure without the items it names where the release prints one, the rest GAAP."""
    fy = int(q[3:])
    lab, g_ = f"FY{fy % 100:02d}", v["eps"][3]
    assert g_ == GAAP[fy][fy], q
    if fy == 2017:
        assert not re.search(r"3\.5\d", " ".join(x for x in lines(fl) if re.search("per (diluted )?(common )?share", x)))   # none printed
        e_ = g_
        nn = (f"{lab} ${e_:.2f} is GAAP ({q} release); its fourth quarter holds 'U.S. tax legislation estimated net benefit of $427 million, or $0.41 per common share' and 'Severance, "
              "litigation and other charges of $246 million, or $0.24 per common share (a)', and no filing to date prints an EPS for the year without them")
        rows = [st["eps"][0]] + rsh
    else:
        e_ = CO[q][fy]
        nn, rows = f"{lab} ${e_:.2f} is the company's own figure {XCL[fy]} (GAAP ${g_:.2f}, {q} release)", [st["eps"][0], CO_ROW[q]] + rsh
    m = r2(v["pretax"][3] / rev[3] * 100)
    mnote = f"{lab} income before income taxes {negm(v['pretax'][3])} / revenue ${rev[3]:,.0f}M ({q} release)"
    return dict(fy=fy, fy_label=lab, eps_normalized=e_, eps_gaap=g_, revenue_usd_b=round(rev[3] / 1000, 3), diluted_shares_m=round(shares[1] / 1000, 3), normalization_note=nn,
                op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev[4], rev[3])),
                tax_rate=round(v["tax"][3] / v["pretax"][3], 4), tax_note=f"{lab} income taxes {negm(v['tax'][3])} on pre-tax {negm(v['pretax'][3])}", rows=rows)


prints, moved, last = [], [], {p["quarter"]: {**p, **(p.get("restated") or [{}])[-1]} for p in old["prints"]}
for q, fl in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st, v, rev, raw, t1, shares, rsh, rows = read_release(q, fl)
    if q in FTENQ:                           # the 10-Q's own rows match the release
        for m in ("as", "is", "cs", "expense", "pretax", "nii"):
            rx = re.compile(r"(?:%s)(?: ?\([a-g]\))*(?=\s*\|)" % STMT[m], re.I)
            hit = [numbers(x[rx.match(x).end():])[:1] for x in lines(FTENQ[q]) if rx.match(x)]
            if [v[m][0]] not in hit:
                print("10-Q differs from the release:", q, m, v[m][0], hit[:4])
    yp = last[f"Q{qn} {fy - 1}"]
    for m in ("revenue_m", "expense_m", "fees_m", "pretax_m", "custody_t"):
        if yp["raw"][m] != raw[m + "_prior"]:
            moved.append((q, m, yp["raw"][m], raw[m + "_prior"]))
    if yp["eps_q"] != v["eps"][2]:
        moved.append((q, "eps", yp["eps_q"], v["eps"][2]))
    head = " ".join(lines(fl)[:60])
    dl = re.search(r"NEW YORK, (January|April|July|October) (\d+), (20\d\d) ?(?:—|--|–)", head)
    CHECK.setdefault(fl, []).append(dl.group(0))
    issued = f"{dl.group(1)[:3]} {dl.group(2)}"
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    assert "before the open" in filed and dt.date.fromisoformat(pub).day == int(dl.group(2)), q      # each release is filed the morning it is issued
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=v["eps"][0], eps_q_prior=v["eps"][2], tier1=t1,
             diluted_shares_m=round(shares[0] / 1000, 3), rows=rows, release=issued, period_end=f"{fy}-{PE[qn]}",
             release_time=f"before the open on {issued}, {pub[:4]}: 8-K {filed}", **texts(q, raw, v["eps"][0], v["eps"][2], t1, shares[0] / 1000),
             next_print=f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})")
    note, qs = NOTES[q]
    for x in qs:
        quote(fl, x)
    p["note"] = SUM + (f"; {note}" if note else "") + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        fa = full_year(q, fl, st, v, rev, shares, rsh)
        pv = [x for x in [PREV] + V if x["fy_label"] == f"FY{(fy - 1) % 100:02d}"][-1]
        assert abs(pv["revenue_usd_b"][str(fy - 1)] - rev[4] / 1000) < 1e-9, (q, "the year before's revenue moved: encode 'restates_revenue'")
        nv = [x for x in V if x["fy_label"] == f"FY{fy % 100:02d}"][0]
        print(q, "full year equals its 10-K:", (nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == (fa["revenue_usd_b"], fa["diluted_shares_m"]), fa["eps_gaap"])
        p["fy_actual"] = fa
    prints.append(p)
    last[q] = p

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as made (the capital plan 8-Ks say 'subject to' approval) ──
DQ = {"Q2 2018": (0.28, "Authorized to repurchase $2.4 billion of common shares through 2Q19 and increased quarterly dividend 17% to $0.28 per common share in 3Q18"),
      "Q2 2019": (0.31, "Authorized to repurchase $3.94 billion of common shares through 2Q20 and increased quarterly dividend 11% to $0.31 per common share in 3Q19"),
      "Q2 2021": (0.34, "Authorized to repurchase up to $6.0 billion of common shares through 4Q22 and increased quarterly dividend 10% to $0.34 per common share in 3Q21")}
DIVS = [dict(published=SRC[S[q]]["published"], quarterly=d, source=S[q], note=f"${d:.2f} a quarter: '{quote(FREL[q], x)}' ({q} release)") for q, (d, x) in DQ.items()]
CQ = {"plan18": "approved the repurchase of up to $2.4 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), over a four-quarter period beginning in the "
                "third quarter of 2018 and continuing through the second quarter of 2019.",
      "plan18b": "approved the repurchase of up to an additional $830 million of Common Stock, starting immediately and continuing through the second quarter of 2019. These repurchases are in "
                 "addition to the Company’s repurchase of $2.4 billion of Common Stock previously approved by the Board and announced on June 28, 2018.",
      "plan19": "approved the repurchase of up to $3.94 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), beginning in the third quarter of 2019 and "
                "continuing through the second quarter of 2020.",
      "Q1 2020": "1Q20 share repurchases completed prior to the temporary suspension announced jointly with the Financial Services Forum on March 15.",
      "ccar20": "The company will not conduct open market common stock repurchases during the third quarter of 2020 and will resume our common share repurchase program as early as possible",
      "Q3 2020": "Open market share repurchases temporarily suspended for 3Q20 and 4Q20 for CCAR banks.",
      "Q4 2020": "Open market share repurchases temporarily suspended for 4Q20 for CCAR banks. Expect to resume open market share repurchases in 1Q21.",
      "Q1 2021": "We were pleased to resume share repurchases in the first quarter",
      "plan21": "its Board approved the repurchase of up to $6.0 billion of the Company’s common stock, beginning in the third quarter of 2021 and continuing through the fourth quarter of 2022."}
CAPS = [dict(published=SRC[S[k]]["published"], source=S[k],
             text=f"'{quote(FEV[k] if k in FEV else FREL[k], x)}' ({k + ' release' if k in FREL else 'news release' if k == 'ccar20' else '8-K'}, {SRC[S[k]]['published']})")
        for k, x in CQ.items()]
assert [x["published"] for x in CAPS] == sorted(x["published"] for x in CAPS)

# ── notices: company filings on deals and segments, text only; a model shows those published since its latest 10-K ──────
NQ = [("pin", "On September 11, 2019, MCDI (Holdings) LLC, a wholly-owned subsidiary of BNY Mellon, along with the other holders of Promontory Interfinancial Network, LLC (“PIN”), entered "
              "into a definitive agreement to sell their interests in PIN. The transaction is expected to close in the fourth quarter of 2019, subject to customary closing conditions. Upon "
              "the closing of the transaction, BNY Mellon expects an after tax gain of approximately $600 million."),
      ("reseg", "The new business segments did not impact the previously reported consolidated financial results of the Company")]
NT = {"reseg": "Investment Services is divided into Securities Services and Market and Wealth Services: "}
quote(doc(EV["reseg"][0], "EX-99.1__"), "The business segment changes include creating the following two new segments by disaggregating the former Investment Services segment:")
NOTICES = [dict(published=SRC[S[k]]["published"], source=S[k], text=NT.get(k, "") + f"'{quote(FEV[k], x)}' (8-K, {SRC[S[k]]['published']})") for k, x in NQ]
assert [x["published"] for x in old["notices"] + NOTICES] == sorted(x["published"] for x in old["notices"] + NOTICES)

# ── goals and outlook words: none guides revenue or EPS for a quarter or a year in numbers, so no input; the texts name the latest until its period ends ──
quote(FEV["day18"], "2018 Outlook Net Interest Revenue Investment/Other Income Securities Gains/(Losses) Expense Tax Rate $60-70MM (Expect $40-60MM per quarter) ~($50MM) 4-5% vs. 1Q17")
for x in ("12-14%+ vs. 1Q17", "Continued reasonable operating performance based on 2017 earnings of $3.57", "Low- to mid- double digit ~75-100bps from 2018, (excluding 2018 real estate charge)",
          "Growth rate slightly up vs. 2017", "Equity Markets grow ~5% from year-end 2018"):
    quote(FEV["day18"], x)
O21 = [quote(FEV["slides20"], x) for x in ("expect ~1.5% organic fee growth in 2021", "impacted by headwinds from low-rate environment and associated money market fee waivers, offsetting organic "
                                           "fee growth", "expect approximately flat versus 2020 excluding notable items and the impact of currency")]
NG = "no revenue guide in numbers for a quarter or a year in any filing"
GOALS = [dict(published=SRC[S["Q4 2017"]]["published"], source=S["Q4 2017"], text="", closed="the 2015-2017 goals end with the report on 2017"),
         dict(published=SRC[S["day18"]]["published"], source=S["day18"],
              text=("the investor day of March 8, 2018 gives parts of the first quarter of 2018 (net interest revenue '12-14%+ vs. 1Q17', expense '4-5% vs. 1Q17'), the year 2018 in words "
                    "('Continued reasonable operating performance based on 2017 earnings of $3.57') and a profile of 2019 on assumed markets and interest rates: revenue 'Growth rate slightly up "
                    "vs. 2017' (2017: 4%), EPS 'Low- to mid- double digit' growth, operating margin '~75-100bps from 2018'; no figure for revenue or EPS is given and the "
                    "margin step rests on those assumptions, so nothing of it is an input"),
              guide_words="no revenue or EPS guide in numbers for the quarter or the year in any filing",
              cat3_words="gives no revenue or EPS outlook in numbers for a quarter or a year, only the words of its March 2018 investor day", no_guide=NG),
         dict(published=SRC[S["Q4 2019"]]["published"], source=S["Q4 2019"], text="", closed="the profile of 2019 ends with the report on 2019"),
         dict(published=SRC[S["slides20"]]["published"], source=S["slides20"],
              text=(f"the outlook for 2021 names parts: organic fee growth ('{O21[0]}'), revenue in words ('{O21[1]}') and expenses ('{O21[2]}'); none is a figure for revenue, EPS or margin"),
              guide_words="no revenue, EPS or margin guide in numbers for the quarter or the year in any filing",
              cat3_words="gives no revenue, EPS or margin outlook in numbers for a quarter or a year, only fee growth and expenses for 2021", no_guide=NG)]

# ── the priced share: Yahoo's series against the FY2017 10-K's quarterly table of 2016-2017 and the summaries' year-end closes (asserted) ────────
proof, odd = 0, []
a = first(F[2017], r"^Market price per share range")
hi, lo, cl = (row(F[2017], m, 8, a, a + 6)[1] for m in ("High", "Low", "Period end close"))
for j in range(8):
    yy, n_ = (2017, 4 - j) if j < 4 else (2016, 8 - j)
    ds = [d for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == n_ - 1]
    for lab, got, want in (("high", max(PX[d][0] for d in ds), hi[j]), ("low", min(PX[d][1] for d in ds), lo[j]), ("close", PX[ds[-1]][2], cl[j])):
        if abs(got - want) <= 0.02:
            proof += 1
        else:
            odd.append(("FY2017 10-K", yy, n_, lab, round(got, 2), want))
for y in (2018, 2019, 2020):
    v_ = row(F[y], "Closing stock price per common share", 5 if y < 2020 else 3)[1]
    got = PX[[d for d in TDAYS if d[:4] == str(y)][-1]][2]
    assert abs(got - v_[0]) <= 0.02, (y, got, v_)
    proof += 1

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["capital"] += CAPS
f["notices"] += NOTICES
f["goals"] = old["goals"] + GOALS
f["price_basis"] += f" The FY2017 10-K's table (2016-2017) and the year-end closes of 2018-2020 match it too: {proof} more printed prices."
f["_doc"] = f["_doc"].replace("and gen_bny_2014.py (2014-2017) from", ", gen_bny_2014.py (2014-2017) and gen_bny_2018.py (2018-2021) from")
assert "gen_bny_2018" in f["_doc"], f["_doc"]
for key, val in old.items():                 # every earlier fact is unchanged
    if key in ("_doc", "price_basis"):
        continue
    new = f[key]
    if isinstance(val, list):
        assert new[:len(val)] == val, key
    elif key == "sources":
        assert {i: new[i] for i in val} == val, key
    else:
        assert new == val, key
out = A.out or os.path.join(REPO, "retro", "facts", "BNY.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_bny_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched; not matched", odd)
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp",
          "eps_q", "eps_q_prior", "tier1", "diluted_shares_m")), p.get("ytd_sales_pct"), p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates_revenue"))
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
