#!/usr/bin/env python3
"""Extend retro/facts/BNY.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_bny.py and gen_bny_2010.py: each figure from its own row by label (the row is kept), every rate
computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before
2017-12-31 are read. Run (the downloads, CIK 1390777):

    edgar.py index 1390777 <dir>/bny
    edgar.py fetch 1390777 <dir>/bny --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/bny/gen_bny_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/BNY.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bny_2014.json

--facts-in is the 2008-2013 sheet gen_bny_2010.py writes (default: retro/facts/BNY.json, which must then hold 2008-2013 only). A year or
a figure no 2014-2017 filing reports keeps the last earlier vintage's figure and source.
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
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/BNY.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/BNY.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_bny_2014.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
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
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2013 only"
f = copy.deepcopy(old)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY12"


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
K = {2013: "0001445305-14-000745", 2014: "0001628280-15-001194", 2015: "0001390777-16-000204", 2016: "0001390777-17-000065"}
F = {y: doc(a, "EX-13.1__") for y, a in K.items()}
F10K = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2013": "0001193125-14-013737", "Q1 2014": "0001193125-14-151630", "Q2 2014": "0001193125-14-272281",
       "Q3 2014": "0001445305-14-004319", "Q4 2014": "0001628280-15-000217", "Q1 2015": "0001390777-15-000078",
       "Q2 2015": "0001390777-15-000103", "Q3 2015": "0001390777-15-000131", "Q4 2015": "0001390777-16-000144",
       "Q1 2016": "0001390777-16-000221", "Q2 2016": "0001390777-16-000244", "Q3 2016": "0001390777-16-000253",
       "Q4 2016": "0001390777-17-000006", "Q1 2017": "0001390777-17-000074", "Q2 2017": "0001390777-17-000092",
       "Q3 2017": "0001390777-17-000104"}
AGAIN = {"Q4 2013": "0001193125-14-023342", "Q1 2014": "0001193125-14-178711", "Q4 2015": "0001390777-16-000197",
         "Q4 2016": "0001390777-17-000007"}      # the same releases filed a second time
ADJ = "0001628280-15-000790"                     # Q4 2014 as adjusted for litigation on 2015-02-17
TENQ = {"Q1 2014": "0001445305-14-002075", "Q2 2014": "0001445305-14-003583", "Q3 2014": "0001445305-14-004959",
        "Q1 2015": "0001390777-15-000085", "Q2 2015": "0001390777-15-000107", "Q3 2015": "0001390777-15-000132",
        "Q1 2016": "0001390777-16-000226", "Q2 2016": "0001390777-16-000246", "Q3 2016": "0001390777-16-000255",
        "Q1 2017": "0001390777-17-000076", "Q2 2017": "0001390777-17-000095", "Q3 2017": "0001390777-17-000106"}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FADJ = doc(ADJ, "EX-99.1__")
FTENQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
EV = {"plan14": ("0001193125-14-116603", "8-K__"), "div14": ("0001193125-14-135475", "8-K__"), "winghang": ("0001193125-14-178711", "8-K__"),
      "wallst": ("0001193125-14-212956", "8-K__"), "plan15": ("0001193125-15-087482", "8-K__"), "fx": ("0001193125-15-098743", "8-K__"),
      "goals": ("0001628280-15-002249", "EX-99.1__"), "fca": ("0001193125-15-130136", "8-K__"), "fxsec": ("0001193125-15-197053", "8-K__"),
      "sentinel": ("0001193125-16-430028", "8-K__"), "resplan": ("0001193125-16-541590", "8-K__"), "plan16": ("0001193125-16-636687", "8-K__"),
      "plan17": ("0001193125-17-216597", "8-K__")}
FEV = {k: doc(a, p) for k, (a, p) in EV.items()}
EVT = {"plan14": ("8-K (Item 8.01): share repurchase of up to $1.74 billion", "the 2014 capital plan"),
       "div14": ("8-K (Item 8.01): dividend raised", "the quarterly dividend raised to $0.17"),
       "winghang": ("8-K (Item 8.01): sale of the investment in Wing Hang Bank agreed", "the agreement of 2014-03-31"),
       "wallst": ("8-K (Items 1.01 and 8.01): sale of the headquarters; a charge for administrative errors", "the sale of One Wall Street for $585 million; the "
                  "charge of the second quarter of 2014"),
       "plan15": ("8-K (Item 8.01): share repurchase of up to $2.4 billion", "the 2015 capital plan"),
       "fx": ("8-K (Item 8.01): settlements of the foreign exchange-related actions", "$714 million in settlement payments"),
       "goals": ("annual meeting presentation (8-K exhibit 99.1)", "the financial goals for 2015 through 2017, as compound annual growth rates"),
       "fca": ("8-K (Item 8.01): settlement with the UK Financial Conduct Authority", "a fine of GBP126 million"),
       "fxsec": ("8-K (Item 8.01): settlement of a securities class action", "$180 million, with a charge of $50 million in the second quarter of 2015"),
       "sentinel": ("8-K (Item 2.02): impairment charge on the loan to Sentinel", "a charge of about $170 million in the fourth quarter of 2015"),
       "resplan": ("8-K (Item 8.01): the regulators' finding on the 2015 resolution plan", "the joint determination of 2016-04-13"),
       "plan16": ("8-K (Item 8.01): share repurchase of up to $2.14 billion", "the 2016 capital plan"),
       "plan17": ("8-K (Item 8.01): share repurchase of up to $2.6 billion", "the 2017 capital plan")}
S, n = {}, max(int(i[3:]) for i in old["sources"]) + 1                # numbered in filing order after the 2008-2013 sources
assert n == 61
QS = "statement of income, assets under custody and administration, Tier 1 ratio and diluted EPS"
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", y, a) for y, a in K.items()]
               + [(FILINGS[a][1], "ev", k, a) for k, (a, _) in EV.items()] + [(FILINGS[ADJ][1], "adj", "Q4 2014 adjusted", ADJ)])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, FREL[x], f"{BNYM} {x} earnings release (8-K exhibit 99.1)", f"{x} {QS}" + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else ""))
    elif kind == "10-K":
        S[x] = source(n, a, F[x], f"{BNYM} FY{x} 10-K (annual report, exhibit 13.1)",
                      f"the financial summary ({x - 4}-{x}), the statement of income, the reconciliation of EPS: the FY{x % 100:02d} history vintage; the price "
                      "table; with the 10-K's business description and risk factors")
    elif kind == "adj":
        S[x] = source(n, a, FADJ, f"{BNYM} Q4 2014 earnings release as adjusted for litigation expense (8-K exhibit 99.1)", f"Q4 2014 and FY2014 as adjusted: {QS}")
    else:
        S[x] = source(n, a, FEV[x], f"{BNYM} {EVT[x][0]}", EVT[x][1])
    n += 1
PUB = {y: SRC[S[y]]["published"] for y in K}

# ── annual tables ─────────────────────────────────────────────────────────────────
FUND = r"(\(loss\) )?Income( \(loss\))? (of|from) consolidated (asset|investment) management funds"
SEL, STM, CO = {}, {}, {}
for y in K:
    fl, ys = F[y], list(range(y, y - 5, -1))
    a = first(fl, r"^(Fee revenue|Fee and other revenue)( \([a-g]\))? \|(.*\d){5}")
    d = {}
    for m, lab in {"fee_rev": "(Fee revenue|Fee and other revenue)", "sec": r"Net securities gains( \(losses\))?", "nii": "Net interest revenue", "fund": FUND,
                   "rev": "Total revenue", "provision": "Provision for credit losses", "expense": "Noninterest expense",
                   "pretax": r"Income (\(loss\) )?(from continuing operations )?before income taxes"}.items():
        if m == "sec" and y == 2016:           # the FY2016 summary prints one line, securities gains in
            d[m] = ("", [0.0] * 5)
            continue
        d[m] = row(fl, lab, 5, a, a + 14)
    j = first(fl, r"^Earnings per (diluted common )?share applicable to common shareholders", a)
    d["eps"] = row(fl, {2013: r"Net income \(loss\) from continuing operations", 2014: "Net income from continuing operations",
                        2015: "Net income applicable to common stock", 2016: "Diluted"}[y], 5, j, j + 4)
    d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: d[m][1][z] for m in d}
        assert abs(g["fee_rev"] + g["sec"] + g["fund"] + g["nii"] - g["rev"]) <= 1, (y, z, g)
        assert abs(g["rev"] - g["provision"] - g["expense"] - g["pretax"]) <= 1, (y, z, g)
    SEL[y] = d
    ys3 = [y, y - 1, y - 2]                                      # the three-year statement of income
    a = lines(fl).index("Consolidated Income Statement", a + 900)
    d = {"as": row(fl, "Asset servicing", 3, a, a + 20), "is": row(fl, "Issuer services", 3, a, a + 20), "cs": row(fl, "Clearing services", 3, a, a + 20),
         "am": row(fl, "Investment management and performance fees", 3, a, a + 20),
         "pretax": row(fl, r"Income before income taxes", 3, a, a + 70), "tax": row(fl, r"Provision for income taxes", 3, a, a + 70),
         "shares": row(fl, "Diluted", 3, a, a + 110)}
    d = {m: (r, dict(zip(ys3, v))) for m, (r, v) in d.items()}
    d["shares"] = (d["shares"][0], {z: v / 1000 for z, v in d["shares"][1].items()})             # thousands -> millions
    d["fees"] = ([d[m][0] for m in ("as", "is", "cs")], {z: sum(d[m][1][z] for m in ("as", "is", "cs")) for z in ys3})
    assert all(abs(d["pretax"][1][z] - SEL[y]["pretax"][1][z]) <= 1 for z in ys3), y
    assert 900 < d["shares"][1][y] < 1300, y
    STM[y] = d
    # the company's own diluted EPS for the year without the items it names, from the 10-K's reconciliation
    lab, pick = {2013: (r"Net income applicable to common shareholders of The Bank of New York Mellon Corporation – Non-GAAP", {2013: 1}),
                 2014: (r"Net income applicable to common shareholders of The Bank of New York Mellon Corporation – Non-GAAP", {2014: 1, 2013: 3}),
                 2015: (r"Net income applicable to common shareholders of The Bank of New York Mellon Corporation – Non-GAAP", {2015: 2, 2014: 3}),
                 2016: (r"Adjusted net income applicable to common shareholders of The Bank of New York Mellon Corporation – Non-GAAP", {2016: 1, 2015: 3, 2014: 5})}[y]
    r_, v_ = row(fl, lab, max(pick.values()) + 1, exact=False)
    CO[y] = (r_, {z: v_[i] for z, i in pick.items()})
assert {y: CO[y][1] for y in K} == {2013: {2013: 2.24}, 2014: {2014: 2.39, 2013: 2.28}, 2015: {2015: 2.85, 2014: 2.39}, 2016: {2016: 3.17, 2015: 2.85, 2014: 2.39}}, CO
GAAP = {2013: {2013: 1.74, 2012: 2.03, 2011: 2.03, 2010: 2.11, 2009: -0.93}, 2014: {2014: 2.15, 2013: 1.73, 2012: 2.03, 2011: 2.02, 2010: 2.10},
        2015: {2015: 2.71, 2014: 2.15, 2013: 1.73, 2012: 2.03, 2011: 2.02}, 2016: {2016: 3.15, 2015: 2.71, 2014: 2.15, 2013: 1.73, 2012: 2.03}}
assert {y: SEL[y]["eps"][1] for y in K} == GAAP
XCL = {2013: "without the net charge of the U.S. Tax Court's decisions",
       2014: "without litigation and restructuring charges, the charge related to investment management funds, the gains on Wing Hang and One Wall Street and the benefit "
             "primarily related to a tax carryback claim",
       2015: "without the impairment charge on the loan to Sentinel and litigation and restructuring charges",
       2016: "without merger and integration, litigation and restructuring charges and the recovery related to Sentinel"}
X13B = "without litigation and restructuring charges, the charge related to investment management funds and the U.S. Tax Court's decisions"
quote(F[2013], "Excluding the net impact of the U.S. Tax Court’s decision related to the disallowance of certain foreign tax credits, net income applicable to common "
               "shareholders totaled $2.64 billion, or $2.24 per diluted common share, in 2013 - Non-GAAP.")
quote(F[2014], "or $2.8 billion or $2.39 per diluted common share, adjusted for gains related to the sales of our equity investment in Wing Hang and the One Wall Street "
               "building, the benefit primarily related to a tax carryback claim, litigation and restructuring charges and the charge related to investment management funds, "
               "net of incentives.")
quote(F[2016], "or $3.5 billion, or $3.17 per diluted common share, adjusted for M&I, litigation and restructuring charges and the recovery related to Sentinel (Non-GAAP).")

BUS = {y: "BNY Mellon is a global investments company dedicated to helping its clients manage and service their financial assets throughout the investment lifecycle."
       if y <= 2014 else "BNY Mellon is a global investments company dedicated to improving lives through investing." for y in K}
FEE = {2013: "We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely affected by a slowing in capital "
             "market activity, weak financial markets or negative trends in savings rates or in individual investment preferences.",
       2014: "We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely affected by a slowing in market "
             "activity, weak financial markets, underperformance and/or negative trends in savings rates or in investment preferences."}
FEE[2015], FEE[2016] = FEE[2014], FEE[2014].replace("by a slowing", "by slowing")
CMP = "Many businesses in which we operate are intensely competitive around the world."
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]      # the reading of the earlier vintages, word for word
WORDS = {"CLOUD": r"\bcloud", "ECOMMERCE": r"e-?commerce|electronic commerce", "STREAMING": r"streaming|television|cord-cutting"}
for y in K:
    quote(F[y], FEE[y])
    quote(F[y], CMP)
    quote(F[y], BUS[y] if y <= 2014 else BUS[y])
    quote(F[y], "(NYSE symbol: BK)")
    t = " ".join(lines(F10K[y]) + lines(F[y]))
    assert not re.search(r"\bcyclical", t, re.I), y
    assert {k: len(re.findall(rx, t, re.I)) for k, rx in WORDS.items()} == {"CLOUD": 1 if y == 2015 else 0, "ECOMMERCE": 0, "STREAMING": 0}, y
NET = quote(F[2013], "technological advances and the growth of internet-based commerce have made it possible for other types of institutions, such as outsourcing companies and data "
                     "processing companies, to offer a variety of products and services competitive with certain areas of our business.")
PRIV = quote(F[2015], "We believe that this capability, combined with Digital Pulse, our “Big Data” analytics platform, and our private cloud, provide a holistic and powerful way for "
                      "our clients to conduct business with us and deliver excellence to their clients.")
CLI = {y: quote(F[y], ("Due to BNY Mellon’s robust business recovery systems and processes, " if y < 2016 else
                       "Due to the nature of our business and our robust business recovery systems and processes, ")
                + "we are not materially impacted by climate change, nor do we expect material impacts in the near term.") for y in (2014, 2015, 2016)}
CLOUD = {y: f"the FY{y} 10-K and its annual report do not contain the word cloud" if y != 2015 else
         f"the FY2015 annual report uses the word once, of the company's own systems ('{PRIV}')" for y in K}


def theme_notes(y):
    """What the 10-K in force says on each era theme whose scope names no bank (read before any model was built)."""
    out = {"ECOMMERCE": (f"the FY{y} annual report does not contain the word" if y > 2013 else
                         f"the FY2013 annual report names internet commerce only as a way in for competitors: '{NET}'")}
    if y >= 2014:
        out["STREAMING"] = f"the FY{y} annual report does not contain the word"
        out["ENERGY_TRANSITION"] = f"the FY{y} annual report says '{CLI[y]}'"
    return out


def norm_text(y):
    y0 = y - 9
    span = f"{y0}-2008" if y0 < 2008 else "2008"
    co = {2013: f"2013 ${CO[2013][1][2013]:.2f} is the company's own figure {XCL[2013]} (GAAP $1.74)",
          2014: f"2013 $2.28 {X13B} (GAAP $1.73) and 2014 $2.39 {XCL[2014]} (GAAP $2.15) are the company's own figures",
          2015: f"2013 $2.28 {X13B} (GAAP $1.73), 2014 $2.39 {XCL[2014]} (GAAP $2.15) and 2015 $2.85 {XCL[2015]} (GAAP $2.71) are the company's own figures",
          2016: f"2013 $2.28 {X13B} (GAAP $1.73), 2014 $2.39 {XCL[2014]} (GAAP $2.15), 2015 $2.85 {XCL[2015]} (GAAP $2.71) and 2016 $3.17 {XCL[2016]} (GAAP $3.15) are "
                "the company's own figures"}[y]
    return (f"diluted EPS from continuing operations, on the merged company's share: the company's figures excluding merger and integration expense stand for {span} as its "
            f"10-Ks of FY2007 and FY2008 first printed them (the later 10-Ks print those years at GAAP only); 2010-2012 GAAP, no filing prints those years without one-off items; {co}; "
            f"2009 is excluded, {X09}; no year in the history needs the AAPL FY2002 test or its mirror")


X09 = "a loss of $(0.93), and no 10-K to date prints an EPS for the year without one-off items"


def vintage(y):
    """A 10-K vintage: the ten fiscal years to the latest one, each figure from the latest filing that reports it."""
    by = PUB[y]
    eps, rev, sh, esrc, rsrc, ssrc, comp_ = {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        k5 = [k for k in K if k <= y and z in SEL[k]["rev"][1]]
        k3 = [k for k in K if k <= y and z in STM[k]["shares"][1]]
        kc = [k for k in K if k <= y and z in CO[k][1]]
        rev[zs], rsrc[zs] = (round(SEL[k5[-1]]["rev"][1][z] / 1000, 4), S[k5[-1]]) if k5 else (PREV["revenue_usd_b"][zs], PREV["revenue_sources"][zs])
        sh[zs], ssrc[zs] = (round(STM[k3[-1]]["shares"][1][z], 3), S[k3[-1]]) if k3 else (PREV["diluted_shares_m"][zs], PREV["shares_sources"][zs])
        if z <= 2008:
            eps[zs], esrc[zs] = PREV["eps_normalized"][zs], PREV["eps_sources"][zs]
            if zs in PREV["eps_company"]:
                comp_[zs] = PREV["eps_company"][zs]
        elif kc:                              # the company's own figure, from the latest 10-K that prints one
            eps[zs], esrc[zs] = CO[kc[-1]][1][z], S[kc[-1]]
            gk = [k for k in K if k <= y and z in SEL[k]["eps"][1]][-1]
            comp_[zs] = f"${eps[zs]:.2f} {X13B if z == 2013 and kc[-1] > 2013 else XCL[z]} (GAAP ${SEL[gk]['eps'][1][z]:.2f})"
        elif z != 2009:
            eps[zs], esrc[zs] = SEL[k5[-1]]["eps"][1][z], S[k5[-1]]
    a, st = SEL[y], STM[y]
    revy, rev0, pt = a["rev"][1][y], a["rev"][1][y - 1], a["pretax"][1][y]
    margin, lab = r2(pt / revy * 100), f"FY{y % 100:02d}"
    comp = {"Securities servicing fees": st["fees"][1], "Investment management and performance fees": st["am"][1], "Net interest revenue": a["nii"][1]}
    comp["Other fee revenue, securities gains and losses, consolidated funds"] = {z: a["rev"][1][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    groups = [[g, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y])) if c[y - 1] > 0 and c[y] > 0 else None] for g, c in comp.items()]
    groups.sort(key=lambda x: -x[1])
    assert all(g[1] > 0 and g[2] is not None for g in groups), groups
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${revy:,.0f}M"
    used = sorted(set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()), key=SN)
    return dict(
        published=by, sources=[S[y]] + [s for s in used if s != S[y]], fy_label=lab, kind="DURABLE",
        why=f"'{BUS[y]}' '{FEE[y]}' '{CMP}' (FY{y} 10-K, business description and risk factors): " + DUR,
        eps_normalized=eps, eps_sources=esrc, eps_excluded={"2009": X09}, eps_first_excluded={}, eps_company=comp_, revenue_usd_b=rev, revenue_sources=rsrc,
        diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(st["tax"][1][y] / pt, 4), tax_note=f"{lab} income taxes ${st['tax'][1][y]:,.0f}M on pre-tax ${pt:,.0f}M",
        business_line=PREV["business_line"], groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=BNYM, exchange="NYSE", symbol="BK",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in a if a[m][0]] + st["fees"][0] + [st[m][0] for m in ("am", "pretax", "tax", "shares")] + [CO[y][0]],
        normalization=norm_text(y), cloud_note=CLOUD[y], theme_notes=theme_notes(y))


V = [vintage(y) for y in K]

# ── prints: each release's own condensed statement of income (the quarter, the quarter before, the year-ago quarter[, year to date, prior]) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: ("March", 31), 2: ("June", 30), 3: ("Sept", 30), 4: ("Dec", 31)}
STMT = {"as": "Asset servicing", "is": "Issuer services", "cs": "Clearing services", "nonint": "Total fee and other revenue", "nii": "Net interest revenue",
        "fund": FUND, "provision": "Provision for credit losses", "expense": "Total noninterest expense", "pretax": "Income before income taxes",
        "tax": r"(Provision|\(Benefit\) provision|Provision \(benefit\)|Benefit) ?for income taxes"}


def statement(fl, n):
    a = first(fl, r"^(Condensed )?Consolidated Income Statement( \(unaudited\))?$")
    d = {m: row(fl, lab, n, a, a + 62) for m, lab in STMT.items()}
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
        if re.match(r"Capital ratios \|", lines(fl)[j], re.I):
            h = re.findall(r"(March|June|Sept|Dec)\.? ?(\d\d), ?(\d{4})", lines(fl)[j])
            CHECK.setdefault(fl, []).append(lines(fl)[i])
            return numbers(lines(fl)[i].split("|", 1)[1])[h.index((m, str(d), q[3:]))]
    raise AssertionError((fl, i, q))


def derived(r):
    """Growth rates, margins and gaps from the raw figures. A ratio needs a positive base (the RCL, MS and AIG rule): over negative revenue a
    margin, and against a negative quarter a growth rate, has no value (None)."""
    g = lambda m: pct(r[f"{m}_prior"], r[m]) if r[f"{m}_prior"] > 0 else None
    pm = lambda i, v: i / v * 100 if v > 0 else None
    rnd = lambda x: None if x is None else r1(x)
    m1, m0, rg = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_m_prior"], r["revenue_m_prior"]), g("revenue_m")
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=rnd(rg), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])) if r["revenue_prev_q_m"] > 0 else None,
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=None if rg is None else r1(g("expense_m") - rg),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=None if m0 is None else r1((m1 - m0) * 100))




SUM = "securities servicing fees are the sum of asset, issuer and clearing services"
NOTES = {
    "Q4 2013": ("the loss on an equity investment is in revenue, as published",
                ["Excluding the after-tax loss of $115 million, or $0.10 per diluted common share, related to an equity investment"]),
    "Q1 2014": ("the year-ago loss holds the U.S. Tax Court charge; the year-ago columns are restated for new accounting on affordable housing investments",
                ["Excluding the charge related to the U.S. Tax Court’s disallowance of certain foreign tax credits of $854 million, or $0.73 per diluted common share"]),
    "Q2 2014": ("the charges are in, as published",
                ["Excluding the after-tax impact of the previously disclosed charges related to investment management funds and severance of $161 million, or $0.14 per diluted common share"]),
    "Q3 2014": ("the gains on the sales of the investment in Wing Hang Bank ($490 million) and of One Wall Street ($346 million) are in revenue and in its growth, as published; "
                "they are single sales, not a pace of growth", ["Gain on the sale of our investment in Wing Hang | — | — | — | — | 490",
                                                                "Gain on the sale of the One Wall Street building | — | — | — | — | 346"]),
    "Q4 2014": ("the tax benefit is in, GAAP as published", ["adjusted for the previously disclosed benefit of a tax carryback claim, net of litigation and restructuring charges"]),
    "Q1 2015": ("", []),
    "Q2 2015": ("the litigation and restructuring charges are in, as published", ["adjusted for litigation and restructuring charges"]),
    "Q3 2015": ("the year-ago quarter's revenue holds the two gains of 2014, so the decline is that of the published figures",
                ["Total revenue was $3.8 billion, a decrease of 18%, or an increase of 1% (Non-GAAP), excluding the impact of 3Q14 gains on the sales of our equity investment in "
                 "Wing Hang and the One Wall Street building."]),
    "Q4 2015": ("the impairment charge on the loan to Sentinel is in the provision, and the year-ago quarter holds the litigation expense of February 2015, as published",
                ["adjusted for the impairment charge related to a recent court decision, litigation and restructuring charges"]),
    "Q1 2016": ("", []),
    "Q2 2016": ("", []),
    "Q3 2016": ("a recovery on the loan to Sentinel is in the provision, as published", ["Less: Recovery related to Sentinel | 0.01 | N/A | 8 | N/A"]),
    "Q4 2016": ("the year-ago quarter's provision holds the charge on the loan to Sentinel", ["Impairment charge related to Sentinel | N/A | 0.10 | N/A | 106"]),
    "Q1 2017": ("", []),
    "Q2 2017": ("lease-related gains are in revenue, as published", ["Investment and other income increased $48 million driven by lease-related gains."]),
    "Q3 2017": ("", []),
}
FYQ = {2013: "Excluding the impact of the U.S. Tax Court’s decisions related to the disallowance of certain foreign tax credits, net income applicable to common shareholders "
             "totaled $2.640 billion, or $2.24 per diluted common share, in 2013.",
       2014: "In 2014, net income applicable to common shareholders totaled $3.1 billion, or $2.67 per diluted common share, or $2.8 billion, or $2.39 per diluted common share, "
             "adjusted for the gains on the sales of our investment in Wing Hang Bank and the One Wall Street building, the benefit primarily related to a tax carryback claim, "
             "litigation and restructuring charges and the charge related to investment management funds, net of incentives.",
       2015: "In 2015, net income applicable to common shareholders totaled $3.1 billion, or $2.71 per diluted common share, or $3.2 billion, or $2.85 per diluted common share, "
             "adjusted for the impairment charge related to a recent court decision, litigation and restructuring charges.",
       2016: "In 2016, net income applicable to common shareholders totaled $3.43 billion, or $3.15 per diluted common share, or $3.45 billion, or $3.17 per diluted common share, "
             "as adjusted (Non-GAAP)."}
FYQA = ("In 2014, net income applicable to common shareholders totaled $2.5 billion, or $2.15 per diluted common share, or $2.8 billion, or $2.39 per diluted common share, "
        "adjusted for the subsequent litigation provision, the charge related to investment management funds, net of incentives, the gains on the sales of our investment in Wing Hang "
        "Bank and the One Wall Street building, the benefit primarily related to a tax carryback claim, litigation and restructuring charges.")
XREL = {**XCL, 2016: "as the release adjusts it, without merger and integration, litigation and restructuring charges and the recovery related to Sentinel"}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
negm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
AUC_LAB = r"(Assets under custody and/or administration|AUC/A at period end) \(in trillions\)"
AUM_LAB = r"(Assets under management \(in billions\)|Ending balance of AUM)"


def find(fl, rx, k=0):
    hits = [i for i, x in enumerate(lines(fl)) if re.match(rx + r"(?: ?\([a-g]\))*\s*\|", x)]
    assert hits, (fl, rx)
    return hits[k]


def read_release(q, fl):
    """One release: raw figures, EPS, Tier 1 ratio, shares, the statement's rows and its full year (Q4)."""
    qn = int(q[1])
    st = statement(fl, 3 if qn == 1 else 5)
    v = {m: st[m][1] for m in st}
    rev = [v["nonint"][j] + v["fund"][j] + v["nii"][j] for j in range(len(v["nii"]))]
    for j in range(len(rev)):
        assert abs(rev[j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j, rev[j], v)
    yo = f"Q{qn} {int(q[3:]) - 1}"
    ia, im = find(fl, AUC_LAB), find(fl, AUM_LAB)
    if q in ("Q4 2013", "Q1 2014", "Q2 2014"):              # the older highlights table: this quarter, the one before, the year-ago one
        va, vm = row(fl, AUC_LAB, 3, ia, ia + 1, exact=False)[1], row(fl, AUM_LAB, 3, im, im + 1, exact=False)[1]
        a1, a0, am = va[0], va[2], vm[0]
    else:
        a1, a0, am = by_quarter(fl, ia, q), by_quarter(fl, ia, yo), by_quarter(fl, im, q)
    assert 25 < a1 < 35 and 25 < a0 < 35 and 1300 < am < 1900, (q, a1, a0, am)
    it = [i for i, x in enumerate(lines(fl)) if re.match(r"(Basel I )?Tier 1 capital ratio(?: ?\([a-g]\))*\s*\|", x)
          and any(re.match(r"Capital ratios \|", lines(fl)[j], re.I) for j in range(max(0, i - 22), i))]
    TA = 1 if (q[3:], q[:2]) >= ("2016", "Q2") else 0
    t1 = by_date(fl, it[TA], q)      # two approaches are printed from Q2 2016: the Advanced one, the second
    dil = [i for i, x in enumerate(lines(fl)) if re.match(r"Diluted(?: ?\([a-g]\))*\s*\|", x) and max(map(abs, numbers(x.split("|", 1)[1])[:3])) > 500000]
    rd, vd = row(fl, "Diluted", 3 if qn == 1 else 5, dil[-1], dil[-1] + 1)                            # average diluted shares, thousands
    raw = dict(revenue_m=rev[0], revenue_m_prior=rev[2], revenue_prev_q_m=rev[1], custody_t=a1, custody_t_prior=a0, aum_b=am)
    for m, k in (("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k], raw[k + "_prior"] = v[m][0], v[m][2]
    rows = dict({m: st[m][0] for m in st}, custody=lines(fl)[ia], aum=lines(fl)[im], tier1=lines(fl)[it[TA]], shares=rd)
    return st, v, rev, raw, t1, vd, rd, rows


def texts(raw, eps, eps0, t1, dil):
    parts = "fee and other revenue, income of consolidated investment management funds and net interest revenue"
    return dict(
        sales_note=f"revenue ({parts}) {negm(raw['revenue_m'])} vs {negm(raw['revenue_m_prior'])} a year earlier, {negm(raw['revenue_prev_q_m'])} the quarter before",
        custody_note=(f"assets under custody and administration ${raw['custody_t']:.1f} trillion vs ${raw['custody_t_prior']:.1f} trillion a year earlier; "
                      f"assets under management ${raw['aum_b']:,.0f} billion; securities servicing fees ${raw['fees_m']:,.0f}M vs ${raw['fees_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS {usd(eps)} vs {usd(eps0)}, GAAP",
        shares_note=(f"provision for credit losses {negm(raw['provision_m'])} vs {negm(raw['provision_m_prior'])}; Tier 1 capital ratio {t1:.1f}%; diluted shares "
                     f"{dil:,.0f}M; noninterest expense ${raw['expense_m']:,.0f}M vs ${raw['expense_m_prior']:,.0f}M"))


def full_year(q, fl, st, v, rev, vd, rd, sentence, words):
    """FY actuals of a Q4 release: EPS at the company's own figure without the items it names, the rest GAAP."""
    fy = int(q[3:])
    lab = f"FY{fy % 100:02d}"
    quote(fl, sentence)
    e_, g_ = float(re.findall(r"\$(\d\.\d\d) per diluted", sentence)[-1]), v["eps"][3]
    assert e_ == CO[fy][1][fy], (q, e_)
    m = r2(v["pretax"][3] / rev[3] * 100)
    mnote = f"{lab} income before income taxes {negm(v['pretax'][3])} / revenue ${rev[3]:,.0f}M ({words})"
    return dict(fy=fy, fy_label=lab, eps_normalized=e_, eps_gaap=g_, revenue_usd_b=round(rev[3] / 1000, 3), diluted_shares_m=round(vd[3] / 1000, 3),
                normalization_note=f"{lab} ${e_:.2f} is the company's own figure {XREL[fy]} (GAAP ${g_:.2f}, {words})",
                op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev[4], rev[3])),
                tax_rate=round(v["tax"][3] / v["pretax"][3], 4), tax_note=f"{lab} income taxes {negm(v['tax'][3])} on pre-tax {negm(v['pretax'][3])}",
                rows=[st["eps"][0], rd])


prints, moved, last = [], [], {p["quarter"]: {**p, **(p.get("restated") or [{}])[-1]} for p in old["prints"]}
for q, fl in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st, v, rev, raw, t1, vd, rd, rows = read_release(q, fl)
    if q in AGAIN:                           # the version filed again prints the same statement
        s2 = statement(doc(AGAIN[q], "EX-99.1__"), 3 if qn == 1 else 5)
        assert {m: x[1] for m, x in s2.items()} == v, q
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
    head = " ".join(lines(fl)[:40])
    dl = re.search(r"NEW YORK, (January|April|July|October) (\d+), (20\d\d) ?(?:—|--|–)", head)
    CHECK.setdefault(fl, []).append(dl.group(0))
    issued = f"{dl.group(1)[:3]} {dl.group(2)}"
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    assert "before the open" in filed and dt.date.fromisoformat(pub).day == int(dl.group(2)), q      # each release is filed the morning it is issued
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=v["eps"][0], eps_q_prior=v["eps"][2], tier1=t1,
             diluted_shares_m=round(vd[0] / 1000, 3), rows=rows, release=issued, period_end=f"{fy}-{PE[qn]}",
             release_time=f"before the open on {issued}, {pub[:4]}: 8-K {filed}", **texts(raw, v["eps"][0], v["eps"][2], t1, vd[0] / 1000),
             next_print=f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})")
    note, qs = NOTES[q]
    for x in qs:
        quote(fl, x)
    p["note"] = SUM + (f"; {note}" if note else "") + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        fa = full_year(q, fl, st, v, rev, vd, rd, FYQ[fy], f"{q} release")
        pv = {2013: PREV, 2014: V[0], 2015: V[1], 2016: V[2]}[fy]
        y0 = str(fy - 1)
        if abs(pv["revenue_usd_b"][y0] - rev[4] / 1000) > 1e-9:
            fa["restates_revenue"] = {y0: round(rev[4] / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{y0[2:]} revenue ${rev[4] / 1000:.3f}B as the {q} release prints it (the FY{y0} 10-K's ${pv['revenue_usd_b'][y0]:.3f}B)")
        nv = [x for x in V if x["fy_label"] == f"FY{fy % 100:02d}"][0]
        print(q, "full year equals its 10-K:", (nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == (fa["revenue_usd_b"], fa["diluted_shares_m"]), fa["eps_gaap"])
        p["fy_actual"] = fa
    if q == "Q4 2014":                       # adjusted by the company on 2015-02-17 for litigation expense: the quarter from the latest filing that reports it
        s2, w, rv, raw2, t2, vd2, rd2, rows2 = read_release(q, FADJ)
        assert rv == rev and w["fees"] == v["fees"] and w["eps"][:4] == [0.18, 0.93, 0.44, 2.15] and w["pretax"][1:3] == v["pretax"][1:3] and vd2 == vd
        i_ = S["Q4 2014 adjusted"]
        X = "to include an additional after-tax litigation expense of $598 million in anticipation of the resolution of several previously disclosed matters, including substantially all of the foreign exchange-related actions."
        quote(FADJ, X)
        rs = dict(published=SRC[i_]["published"], source=i_, raw=raw2, **derived(raw2), eps_q=w["eps"][0], eps_q_prior=w["eps"][2], tier1=t2, rows=rows2,
                  **texts(raw2, w["eps"][0], w["eps"][2], t2, vd2[0] / 1000))
        rs["note"] = (SUM + f"; expense, pre-tax income and EPS as the company adjusted them on Feb. 17, 2015 '{X}' (the release of Jan. 23 printed {negm(raw['expense_m'])}, "
                      f"{negm(raw['pretax_m'])} and {usd(v['eps'][0])})")
        fa2 = full_year(q, FADJ, s2, w, rv, vd2, rd2, FYQA, "Q4 2014 release as adjusted")
        fa2.update({k: x for k, x in p["fy_actual"].items() if k.startswith("restates")})
        rs["fy_actual"] = fa2
        p["restated"] = [rs]
    prints.append(p)
    last[q] = {**p, **(p.get("restated") or [{}])[-1]}

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as approved or declared ─────────────────
D1 = quote(FEV["div14"], "BNY Mellon’s Board of Directors approved a 13 percent increase in its quarterly common stock dividend from $0.15 per share to $0.17 per share.")
D2 = quote(FREL["Q2 2016"], "declared a quarterly common stock dividend of $0.19 per common share, an increase from the prior dividend amount of $0.17 per common share.")
D3 = quote(FREL["Q2 2017"], "declared a quarterly common stock dividend of $0.24 per share, an increase from the prior dividend amount of $0.19 per common share.")
DIVS = [dict(published=SRC[S["div14"]]["published"], quarterly=0.17, source=S["div14"], note=f"$0.17 a quarter: '{D1}' (8-K of 2014-04-08)"),
        dict(published=SRC[S["Q2 2016"]]["published"], quarterly=0.19, source=S["Q2 2016"], note=f"$0.19 a quarter: '{D2}' (Q2 2016 release)"),
        dict(published=SRC[S["Q2 2017"]]["published"], quarterly=0.24, source=S["Q2 2017"], note=f"$0.24 a quarter: '{D3}' (Q2 2017 release)")]
for q, fl in FREL.items():                   # every release's own declaration is the rate in force on its day
    want = [d["quarterly"] for d in old["dividends"] + DIVS if d["published"] <= SRC[S[q]]["published"]][-1]
    got = re.search(r"declared a quarterly common stock dividend of \$(0\.\d\d) per|quarterly common stock dividend, from \$0\.15 per common share to \$(0\.17) per", " ".join(lines(fl)))
    assert got and float(got.group(1) or got.group(2)) == want, (q, got and got.group(0), want)
CQ = {"plan14": "its Board of Directors approved the repurchase of up to $1.74 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), beginning in the "
                "second quarter of 2014 and continuing through the first quarter of 2015",
      "plan15": "approved the repurchase of up to $2.4 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), over a five-quarter period beginning in the "
                "second quarter of 2015 and continuing through the second quarter of 2016.",
      "plan16": "approved the repurchase of up to $2.14 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), over a four-quarter period beginning in the "
                "third quarter of 2016 and continuing through the second quarter of 2017.",
      "plan17": "approved the repurchase of up to $2.6 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), over a four-quarter period beginning in the "
                "third quarter of 2017 and continuing through the second quarter of 2018."}
CAPS = [dict(published=SRC[S[k]]["published"], source=S[k], text=f"'{quote(FEV[k], x)}' (8-K, {SRC[S[k]]['published']})") for k, x in CQ.items()]

# ── notices: company filings on deals, litigation and supervision, text only; a model shows those published since its latest 10-K ──────
FX10K = quote(F[2013], "Continued litigation and regulatory investigations and proceedings involving our foreign exchange standing instruction program and resulting adverse "
                       "publicity could affect our reputation and negatively impact our foreign exchange business.")
NQ = [("winghang", "BNY International Financing Corp., a subsidiary of BNY Mellon, agreed to sell our equity investment in Wing Hang Bank Limited (“Wing Hang”), which is located in Hong "
                   "Kong, to Oversea-Chinese Banking Corporation Limited."),
      ("wallst", "The sale will result in the Company’s recognizing an after-tax gain of approximately $200 million, or approximately $345 million pre-tax, which is expected to be recorded in "
                 "the third quarter of 2014 (subject to the closing of the sale)."),
      ("wallst", "the Company expects to record a charge of approximately $100 million after-tax, or approximately $125 million pre-tax, in the second quarter of 2014 in connection with "
                 "previously disclosed administrative errors relating to certain funds that it manages."),
      ("fx", "it has resolved substantially all of the foreign exchange (“FX”)-related actions currently pending against the Company, resulting in a total of $714 million in settlement "
             "payments, which are fully covered by preexisting reserves."),
      ("fca", "the firms agreed to pay a fine in the amount of £126 million, after reduction for an early stage settlement"),
      ("fxsec", "BNY Mellon will make a payment of $180 million, resulting in a pre-tax charge of $50 million in the second quarter of 2015"),
      ("sentinel", "BNY Mellon expects to take an impairment charge in the fourth quarter of 2015 of approximately $170 million on a pre-tax basis or, on an after-tax basis, approximately "
                   "$105 million."),
      ("resplan", "The agencies determined that the Corporation’s 2015 resolution plan was not credible or would not facilitate an orderly resolution under the U.S. Bankruptcy Code")]
NT = {"wallst": "the headquarters at 1 Wall Street and errors in certain funds: ", "fx": "currency pricing litigation: ", "fca": "the UK Financial Conduct Authority on client assets: ",
      "fxsec": "the currency pricing securities class action: ", "sentinel": "the loan to Sentinel Management Group: "}
NOTICES = [dict(published=PUB[2013], source=S[2013], text=f"currency pricing litigation: '{FX10K}' (FY2013 10-K)")]
NOTICES += [dict(published=SRC[S[k]]["published"], source=S[k], text=NT.get(k, "") + f"'{quote(FEV[k], x)}' (8-K, {SRC[S[k]]['published']})") for k, x in NQ]
assert [x["published"] for x in old["notices"] + NOTICES] == sorted(x["published"] for x in old["notices"] + NOTICES)

# ── goals over several years: no guide for a quarter or a year, so no input (the ACN rule on multi-year ambitions); the texts name them ──────
GT = quote(FEV["goals"], "Financial Goals – Operating Basis: 2015 Through 2017 Flat Normalizing Revenue Growth1 3.5 – 4.5% 6 – 8% EPS Growth1 7 – 9% 12 – 15%")
quote(FEV["goals"], "1 Represents compound annual growth rates (CAGR).")
GOALS = [dict(published=SRC[S["goals"]]["published"], source=S["goals"],
              text=("the company's financial goals for 2015 through 2017 are compound annual growth rates over three years in two interest-rate cases, 'Flat' (revenue 3.5 – 4.5%, EPS 7 – 9%) "
                    "and 'Normalizing' (revenue 6 – 8%, EPS 12 – 15%), so they guide no quarter and no year"))]
for q in ("Q1 2015", "Q2 2015", "Q3 2015", "Q4 2015", "Q1 2016"):      # the fact sheets repeat the same ranges
    d = [x for x in os.listdir(os.path.dirname(FREL[q])) if x.startswith("EX-99.3__") and x.endswith(".rows.txt")]
    k_ = os.path.join(os.path.dirname(FREL[q]), d[0])
    assert any(re.match(r"Revenue Growth\d \| 3.5 - 4.5% \| 6 - 8%", x) for x in lines(k_)) and any(re.match(r"EPS Growth\d \| 7 - 9% \| 12 - 15%", x) for x in lines(k_)), q

# ── the priced share: Yahoo's series against the 10-Ks' quarterly high, low and close of 2012-2016 (asserted) ────────────────────────
proof, odd = 0, []
for y in K:
    a = first(F[y], r"^Market price per share range")
    hi, lo, cl = (row(F[y], m, 8, a, a + 6)[1] for m in ("High", "Low", "Period end close"))
    for j in range(8):
        yy, n_ = (y, 4 - j) if j < 4 else (y - 1, 8 - j)
        ds = [d for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == n_ - 1]
        for lab, got, want in (("high", max(PX[d][0] for d in ds), hi[j]), ("low", min(PX[d][1] for d in ds), lo[j]), ("close", PX[ds[-1]][2], cl[j])):
            if abs(got - want) <= 0.02:
                proof += 1
            else:
                odd.append((f"FY{y} 10-K", yy, n_, lab, round(got, 2), want))

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["capital"] += CAPS
f["notices"] += NOTICES
f["goals"] = GOALS
f["price_basis"] += f" The FY2013-FY2016 10-Ks' tables (the quarterly high, low and close of 2012-2016) match it too: {proof} more printed prices."
f["_doc"] = f["_doc"].replace("gen_bny_2010.py (2010-2013) from", "gen_bny_2010.py (2010-2013) and gen_bny_2014.py (2014-2017) from").replace(
    "gen_bny.py and gen_bny_2010.py", "gen_bny.py, gen_bny_2010.py")
assert "gen_bny_2014" in f["_doc"]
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
with open(A.checklist or os.path.join(SP, "checklist_bny_2014.json"), "w", encoding="utf-8") as fh:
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
