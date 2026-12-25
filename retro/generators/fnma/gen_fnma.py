#!/usr/bin/env python3
"""Generate retro/facts/FNMA.json (2008-2009) from Fannie Mae's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted
present in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before
2009-12-31 are read. Run (the downloads, CIK 310522):

    edgar.py index 310522 <dir>
    edgar.py fetch 310522 <dir> --from 2003-01-01 --to 2009-12-31 --forms 10-K 10-Q
    edgar.py fetch 310522 <dir> --from 2004-12-20 --to 2004-12-31 --forms 8-K
    edgar.py fetch 310522 <dir> --from 2006-11-01 --to 2009-12-31 --forms 8-K 8-K/A

    python3 -I retro/generators/fnma/gen_fnma.py --filings <dir> [--out retro/facts/FNMA.json] [--checklist <dir>/checklist_fnma.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fnma.json

A later range extends this script with a sibling (gen_fnma_2010.py appending to the sheet and asserting every earlier fact
unchanged, the C and WFC pattern).
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/FNMA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_fnma.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 310522
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FNMA")
off = chart["meta"]["gmtoffset"]
QT = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], QT["high"], QT["low"], QT["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = sorted(x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(".rows.txt"))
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
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:140])
    CHECK.setdefault(path, []).append(s)
    return s


def nums(row):
    """The numbers of a converted row after its label, in the printed order ('(1,234)' and '(39 | )%' are negatives)."""
    s = "|".join(row.split("|")[1:])
    s = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", s)
    out = []
    for c in s.split("|"):
        c = c.strip().replace("$", "").replace("%", "")
        neg = c.startswith("(") and c.endswith(")")
        c = c.strip("()").replace(",", "").strip()
        if c in ("—", "–", "-"):
            out.append(0.0)
        elif re.match(r"^\d*\.?\d+$", c):
            out.append(-float(c) if neg else float(c))
    return out


def row(path, rx, n, start=0, stop=None):
    """The first row in [start, stop) whose text matches regex `rx` at its start and that has at least n numbers."""
    L = lines(path)
    for i in range(start, len(L) if stop is None else stop):
        if re.match(rx, L[i], re.I) and "|" in L[i] and len(nums(L[i])) >= n:
            CHECK.setdefault(path, []).append(L[i])
            return L[i], nums(L[i])
    raise AssertionError((path, rx, start, stop))


def first(path, rx, start=0):
    for i, x in enumerate(lines(path)):
        if i >= start and re.search(rx, x):
            return i
    raise AssertionError((path, rx))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    d, hm = t.date().isoformat(), t.strftime("%H:%M")
    assert d <= CUT, acc
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    return d, f"accepted {d} {hm} ET " + ("(before the open)" if hm < "09:30" else "(during market hours)")


SRC = {}


def source(acc, title, path, supports):
    i = f"FN{len(SRC) + 1}"
    p, filed = published(acc)
    fn = os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
    SRC[i] = dict(published=p, filed=filed, title=title, url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}",
                  supports=supports)
    return i


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
mm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ep = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2002: "0000950133-03-001151", 2003: "0000950133-04-000928", 2004: "0000950133-06-005230", 2005: "0000950133-07-002009",
     2006: "0000950133-07-003508", 2007: "0000950133-08-000795", 2008: "0000950133-09-000487"}
F = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q3 2007": "0000950133-07-004593", "Q4 2007": "0000950133-08-000808", "Q1 2008": "0000950133-08-001804",
       "Q2 2008": "0000950133-08-002718", "Q3 2008": "0000950133-08-003687", "Q4 2008": "0000950133-09-000491",
       "Q1 2009": "0000950133-09-001521", "Q2 2009": "0000950123-09-031380", "Q3 2009": "0000950123-09-058485"}
TQ = {"Q2 2007": "0000950133-07-004524", "Q3 2007": "0000950133-07-004526", "Q1 2008": "0000950133-08-001803",
      "Q2 2008": "0000950133-08-002717", "Q3 2008": "0000950133-08-003686", "Q1 2009": "0000950133-09-001520",
      "Q2 2009": "0000950123-09-031364", "Q3 2009": "0000950123-09-058443"}
FR = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TQ.items()}
NONREL, DIV50, DIV35, CONS, NYSE1, NYSE2, AMEND = ("0001299933-04-002429", "0001299933-07-006077", "0000950133-08-000266",
                                                   "0000950133-08-003096", "0001299933-08-005442", "0001299933-09-003635",
                                                   "0000950123-09-074293")
S = {}
S["K2002"] = source(K[2002], "Fannie Mae FY2002 10-K", F[2002], "selected financial data 1998-2002: the 1998 EPS, revenue and diluted shares; "
                    "the 1999 rule-T changes; the 2000-2001 serious delinquency rates")
S["K2003"] = source(K[2003], "Fannie Mae FY2003 10-K", F[2003], "the five-year statement of income and selected financial data 1999-2003: the "
                    "1999-2001 EPS, revenue and diluted shares; the 2000-2002 rule-T changes")
S["NONREL"] = source(NONREL, "Fannie Mae 8-K (Item 4.02) of 2004-12-22: non-reliance on the statements from January 2001 to the second quarter "
                     "of 2004", doc(NONREL, "8-K__"), "the notice on 2001's figures")
S["K2004"] = source(K[2004], "Fannie Mae FY2004 10-K (2003 and 2002 restated)", F[2004], "the 2002-2004 statement of income: 2002's revenue; the "
                    "2003 rule-T changes")
S["K2005"] = source(K[2005], "Fannie Mae FY2005 10-K", F[2005], "the 2003-2005 statement of income: 2003's revenue; the 2004 rule-T changes")
S["K2006"] = source(K[2006], "Fannie Mae FY2006 10-K", F[2006], "selected financial data 2002-2006 and the 2004-2006 statement of income: the "
                    "FY06 history vintage; the 2005-2006 rule-T changes; the business, risk factor and listing sentences")
S["DIV50"] = source(DIV50, "Fannie Mae 8-K of 2007-10-22: fourth quarter 2007 dividend", doc(DIV50, "EX-99.1__"), "a quarterly dividend of $0.50")
for q in ("Q2 2007", "Q3 2007"):
    S["T" + q] = source(TQ[q], f"Fannie Mae {q} 10-Q", FQ[q], f"{q}: the serious delinquency rates and the diluted share count")
S["Q3 2007"] = source(REL["Q3 2007"], "Fannie Mae 8-K/A of 2007-11-09: news release on the 2007 10-Qs (the exhibit as issued)", FR["Q3 2007"],
                      "2007 and 2006 results by quarter: Q2 and Q3 2007")
S["DIV35"] = source(DIV35, "Fannie Mae 8-K of 2008-01-25: first quarter 2008 dividend", doc(DIV35, "EX-99.2__"), "a quarterly dividend of $0.35")
S["K2007"] = source(K[2007], "Fannie Mae FY2007 10-K", F[2007], "selected financial data 2003-2007 and the 2005-2007 statement of operations: the "
                    "FY07 history vintage; the Q4 2007 serious delinquency rate and share count")
S["Q4 2007"] = source(REL["Q4 2007"], "Fannie Mae Q4 2007 news release (8-K exhibit 99.1)", FR["Q4 2007"], "Q4 2007 and Q4 2006 results")
for q in ("Q1 2008", "Q2 2008"):
    S["T" + q] = source(TQ[q], f"Fannie Mae {q} 10-Q", FQ[q], f"{q}: the serious delinquency rates and the diluted share count"
                        + ("; the dividend cut to $0.05" if q == "Q2 2008" else ""))
    S[q] = source(REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} results against the quarter before and a year earlier")
S["CONS"] = source(CONS, "Fannie Mae 8-K of 2008-09-11: conservatorship, the senior preferred stock and the warrant", doc(CONS, "8-K__"),
                   "the conservatorship; no common dividend; Treasury's senior preferred stock and warrant for 79.9% of the common stock")
S["TQ3 2008"] = source(TQ["Q3 2008"], "Fannie Mae Q3 2008 10-Q", FQ["Q3 2008"], "Q3 2008: the serious delinquency rates and the diluted share count")
S["Q3 2008"] = source(REL["Q3 2008"], "Fannie Mae Q3 2008 news release (8-K exhibit 99.1)", FR["Q3 2008"],
                      "Q3 2008 results against the quarter before and a year earlier")
S["NYSE1"] = source(NYSE1, "Fannie Mae 8-K (Item 3.01) of 2008-11-18: NYSE price criteria", doc(NYSE1, "8-K__"),
                    "the common stock below the NYSE's $1.00 average price criterion")
S["K2008"] = source(K[2008], "Fannie Mae FY2008 10-K", F[2008], "the 2006-2008 statement of operations and EPS: the FY08 history vintage; the Q4 "
                    "2008 serious delinquency rate and share count")
S["Q4 2008"] = source(REL["Q4 2008"], "Fannie Mae Q4 2008 news release (8-K exhibit 99.1)", FR["Q4 2008"], "Q4 2008 and FY2008 results")
for q in ("Q1 2009", "Q2 2009"):
    S["T" + q] = source(TQ[q], f"Fannie Mae {q} 10-Q", FQ[q], f"{q}: the serious delinquency rates and the diluted share count")
    S[q] = source(REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} results against the quarter before and a year earlier")
S["NYSE2"] = source(NYSE2, "Fannie Mae 8-K of 2009-09-04: return to compliance with the NYSE price criterion", doc(NYSE2, "8-K__"),
                    "the common stock back above the NYSE's price criterion")
S["TQ3 2009"] = source(TQ["Q3 2009"], "Fannie Mae Q3 2009 10-Q", FQ["Q3 2009"], "Q3 2009: the serious delinquency rates and the diluted share count")
S["Q3 2009"] = source(REL["Q3 2009"], "Fannie Mae Q3 2009 news release (8-K exhibit 99.1)", FR["Q3 2009"],
                      "Q3 2009 results against the quarter before and a year earlier")
S["AMEND"] = source(AMEND, "Fannie Mae 8-K of 2009-12-30: second amendment of the senior preferred stock purchase agreement", doc(AMEND, "8-K__"),
                    "Treasury's funding commitment raised")
PUBK = {y: SRC[S[f"K{y}"]]["published"] for y in K}

# ── the price series is the common stock: the 10-Ks' quarterly high and low sale prices against Yahoo's ──────────────────────
checked = []
for k, (y0, y1) in {2004: (2003, 2006), 2005: (2006, 2006), 2007: (2006, 2007), 2008: (2007, 2008)}.items():
    L = lines(F[k])
    q4s = [i for i, x in enumerate(L) if re.match(r"Fourth Quarter \|", x, re.I) and len(nums(x)) >= 2]
    y = None
    for i, x in enumerate(L):
        if re.match(r"(20\d\d)( \|)?$", x) or re.match(r"20\d\d \| *$", x):
            y = int(x[:4])
        m = re.match(r"(First|Second|Third|Fourth) Quarter \|", x, re.I)
        if m and y and y0 <= y <= y1 and len(nums(x)) >= 2 and nums(x)[0] < 100:
            qn = ("first", "second", "third", "fourth").index(m.group(1).lower())
            d = [t for t in TDAYS if t[:4] == str(y) and (int(t[5:7]) - 1) // 3 == qn]
            h, lo = max(PX[t][0] for t in d), min(PX[t][1] for t in d)
            checked.append((y, qn + 1, nums(x)[0], nums(x)[1], round(h, 2), round(lo, 2)))
            CHECK.setdefault(F[k], []).append(x)
for x in lines(F[2003]):                                  # the FY2003 10-K prints 2003 and 2002 side by side
    m = re.match(r"(First|Second|Third|Fourth) \|", x)
    if m and len(nums(x)) >= 6 and 50 < nums(x)[3] < 100:
        qn = ("First", "Second", "Third", "Fourth").index(m.group(1))
        d = [t for t in TDAYS if t[:4] == "2002" and (int(t[5:7]) - 1) // 3 == qn]
        checked.append((2002, qn + 1, nums(x)[3], nums(x)[4], round(max(PX[t][0] for t in d), 2), round(min(PX[t][1] for t in d), 2)))
        CHECK.setdefault(F[2003], []).append(x)
off_ = sorted({c for c in checked if abs(c[2] - c[4]) > 0.011 or abs(c[3] - c[5]) > 0.011})
quarters = sorted({c[:2] for c in checked})
print("price check:", len(quarters), "quarters", quarters[0], quarters[-1], "differences:", off_)
assert len(quarters) == 28 and off_ == [(2004, 3, 77.8, 63.05, 77.8, 63.0)], (quarters, off_)

# ── annual statements: measure -> (rows, {year: value}); net revenues = net interest income + guaranty fee income + trust management
#    income (its own line from the FY2007 10-K) + fee and other income, the lines the company's releases add up as 'net revenues'
ANN = {}


def annual(k, start, years, sign, stop=80):
    """One income statement. sign: -1 where the table prints expenses as negatives (the five-year tables of FY2002 and FY2003)."""
    f, n = F[k], len(years)
    g = lambda rx: row(f, rx, n, start, start + stop)
    tab = lambda v: dict(zip(years, v[-n:] if False else v[:n]))
    parts = [g(r"Net interest income \|")]
    gf = g(r"Guaranty fee income")
    # the label's parenthesis (imputed interest) holds figures of its own: only the cells after the label count
    parts += [gf]
    tm = [x for x in lines(f)[start:start + stop] if re.match(r"Trust management income \|", x)]
    names = ["Net interest income", "Guaranty fee income"]
    if tm:
        parts.append(g(r"Trust management income \|"))
        names.append("Trust management income")
    parts.append(g(r"Fee and other income( \(expense\))?(, net)? \|"))
    names.append("Fee and other income")
    comp = {nm: tab(p[1]) for nm, p in zip(names, parts)}
    rev = {y: sum(c[y] for c in comp.values()) for y in years}
    prov = g(r"Provision for (credit )?losses \|")
    fore = g(r"Foreclosed property (income \(expense\)|expense( \(income\))?) \|")
    adm = g(r"(Total )?administrative expenses? \|")
    pre = g(r"Income (\(loss\) )?before federal income taxes")
    tax = g(r"(Provision|Provision \(benefit\)) for federal income taxes \|")
    tb = lambda r, s=1: {y: s * v for y, v in tab(r[1]).items()}
    cr_p, cr_f = tb(prov, sign), tb(fore, sign)
    ANN[k] = dict(comp=comp, rev=rev, credit={y: cr_p[y] + cr_f[y] for y in years}, admin=tb(adm, sign), pretax=tb(pre), tax=tb(tax, sign),
                  rows=dict(rev=[p[0] for p in parts], credit=[prov[0], fore[0]], admin=[adm[0]], pretax=[pre[0]], tax=[tax[0]]))


yrs = lambda a, b: list(range(a, b - 1, -1))
annual(2002, first(F[2002], r"^Income Statement Data: \| 2002"), yrs(2002, 1998), -1)
i03 = [i for i, x in enumerate(lines(F[2003])) if x.startswith("Net interest income |") and len(nums(x)) >= 5][-1]
annual(2003, i03, yrs(2003, 1999), -1)
for k in (2004, 2005, 2006, 2007, 2008):
    i = [j for j, x in enumerate(lines(F[k])) if re.match(r"Consolidated Statements of (Income|Operations)$", x)
         and any(re.match(r"Total interest income \|", z) for z in lines(F[k])[j:j + 20])][0]
    annual(k, i, yrs(k, k - 2), 1)
assert ANN[2007]["rev"][2007] == 10991 and ANN[2007]["rev"][2006] == 11785, "the Q4 2007 release's net revenues"
assert ANN[2008]["rev"][2008] == 17436 and ANN[2008]["rev"][2007] == 11205, "the Q4 2008 release's net revenues"

# diluted EPS before extraordinary items and the cumulative effect of accounting changes; diluted shares
EPS, SH, EPSN = {}, {}, {}
f = F[2002]
i = first(f, r"^Diluted earnings per common share:$")
r_ = row(f, r"Earnings before cumulative effect of change in accounting principle \|", 5, i, i + 3)
EPS[2002] = (r_[0], dict(zip(yrs(2002, 1998), r_[1])))
r_ = row(f, r"Weighted-average diluted common shares outstanding \|", 5)
SH[2002] = (r_[0], dict(zip(yrs(2002, 1998), r_[1])))
f = F[2003]
i = [j for j, x in enumerate(lines(f)) if x == "Diluted earnings per common share:"][-1]
r_ = row(f, r"Earnings before cumulative effect of change in accounting principle \|", 5, i, i + 3)
EPS[2003] = (r_[0], dict(zip(yrs(2003, 1999), r_[1])))
r_ = row(f, r"Weighted-average diluted common shares outstanding \|", 5)
SH[2003] = (r_[0], dict(zip(yrs(2003, 1999), r_[1])))
for k in (2006, 2007):
    f = F[k]
    i = first(f, r"^Earnings (\(loss\) )?per share before extraordinary gains")
    r_ = row(f, r"Diluted \|", 5, i, i + 4)
    EPS[k] = (r_[0], dict(zip(yrs(k, k - 4), r_[1])))
    i = first(f, r"^Weighted-average common shares outstanding:", i)
    r_ = row(f, r"Diluted \|", 5, i, i + 4)
    SH[k] = (r_[0], dict(zip(yrs(k, k - 4), r_[1])))
    i = first(f, r"^Earnings (\(loss\) )?per share after extraordinary gains")
    EPSN[k] = row(f, r"Diluted \|", 5, i, i + 4)[1]
f = F[2008]
i = [j for j, x in enumerate(lines(f)) if x == "Diluted earnings (loss) per share:"][0]
r_ = row(f, r"Earnings \(loss\) before extraordinary gains \(losses\) \|", 3, i, i + 3)
EPS[2008] = (r_[0], dict(zip(yrs(2008, 2006), r_[1])))
EPSN[2008] = row(f, r"Diluted earnings \(loss\) per share \|", 3, i, i + 5)[1]
i = first(f, r"^Weighted-average common shares outstanding:")
r_ = row(f, r"Diluted \|", 5, i, i + 4)
SH[2008] = (r_[0], dict(zip(yrs(2008, 2004), r_[1])))

# conventional single-family serious delinquency rate (loans three months or more past due or in foreclosure), year-end
DLQ = {}
for k, rx in {2002: r"Total conventional loans \|", 2003: r"Total conventional loans \|", 2004: r"Total conventional single-family loans \|",
              2005: r"Total conventional single-family loans \|", 2006: r"Total conventional single-family loans \|",
              2007: r"Total conventional single-family loans \|", 2008: r"Total conventional single-family loans \|"}.items():
    i = [j for j, x in enumerate(lines(F[k])) if re.match(r"Table \d+:( \|)? (Conventional Single-Family )?Serious Delinquency Rates", x)][-1]
    r_ = row(F[k], rx, 6, i, i + 30)
    DLQ[k] = (r_[0], dict(zip(yrs(k, k - 2), r_[1][1:6:2])))
assert DLQ[2006][1] == {2006: 0.65, 2005: 0.79, 2004: 0.63}, DLQ[2006]


def latest(table, ys, by, sub=None):
    """The latest 10-K published by `by` that reports every year of ys."""
    for k in sorted(table, reverse=True):
        t = table[k][sub] if sub else table[k][1]
        if PUBK[k] <= by and all(y in t for y in ys):
            return k, t
    raise AssertionError((ys, by, sub))


# ── rule T: the annual changes of the decade of the FY2006 10-K, the vintage public on 2008-01-04 ───────────────────────────────
RT_BY = "2008-01-04"
RULE_T = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "delinquency": (1, True), "pretax_margin": (10, False)}
MEAS = {"revenue": "growth of net revenues (net interest income, guaranty fee income, trust management income, fee and other income), %",
        "credit_cost": "change in credit-related expenses (provision for credit losses plus foreclosed property expense) as a share of net "
                       "revenues, bp",
        "expense_gap": "growth of administrative expenses less growth of net revenues, pp",
        "delinquency": "change in the conventional single-family serious delinquency rate at year-end, % of the year-ago rate",
        "pretax_margin": "change in the pre-tax margin (income before federal income taxes, extraordinary items and cumulative effects over "
                         "net revenues), bp"}
rule_t = {}
for key, (unit, lower) in RULE_T.items():
    vals, rw = {}, {}
    for y in range(2001 if key == "delinquency" else 1999, 2007):
        ys = [y - 1, y]
        if key == "delinquency":
            k, t = latest(DLQ, ys, RT_BY)
            v = [t[z] for z in ys]
            rw[str(y)] = dict(source=S[f"K{k}"], delinquency=v, rows=[DLQ[k][0]])
            vals[str(y)] = round(pct(*v) + 0.0, 1)
            continue
        k, rv = latest(ANN, ys, RT_BY, "rev")
        rv = [rv[z] for z in ys]
        e = dict(source=S[f"K{k}"], revenue_m=rv, rows=list(ANN[k]["rows"]["rev"]))
        if key == "revenue":
            vals[str(y)] = round(pct(*rv) + 0.0, 2)
        else:
            sub = {"credit_cost": "credit", "expense_gap": "admin", "pretax_margin": "pretax"}[key]
            x = [ANN[k][sub][z] for z in ys]
            e.update({f"{sub}_m": x})
            e["rows"] += ANN[k]["rows"][sub]
            vals[str(y)] = (round(pct(*x) - pct(*rv) + 0.0, 2) if key == "expense_gap" else
                            round((x[1] / rv[1] - x[0] / rv[0]) * 10000 + 0.0, 1))
        rw[str(y)] = e
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)", unit=unit,
                       lower_is_better=lower, values=vals,
                       thresholds=dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best)))), raw=rw)

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
BIZ = {2006: "We are a government-sponsored enterprise (“GSE”) chartered by the U.S. Congress under the name “Federal National Mortgage "
             "Association” and are aligned with national policies to support expanded access to housing and increased opportunities for "
             "homeownership.",
       2008: "Fannie Mae is a government-sponsored enterprise (“GSE”) that was chartered by Congress in 1938 to support liquidity and stability "
             "in the secondary mortgage market, where existing mortgage loans are purchased and sold."}
BIZ[2007] = BIZ[2006]
RISK = {2006: "Our financial condition and results of operations may be adversely affected by changes in general market and economic conditions "
              "in the U.S. and abroad.",
        2007: "Our earnings and financial condition may be adversely affected by changes in general market and economic conditions in the "
              "United States and abroad.",
        2008: "Our earnings and financial condition may continue to be materially adversely affected by unfavorable market and economic "
              "conditions in the United States and abroad."}
LIST = {2006: "Our common stock is listed on the New York Stock Exchange (“NYSE”), and traded under the symbol “FNM.”",
        2007: "Our common stock is listed on the New York Stock Exchange, and traded under the symbol “FNM.”",
        2008: "Our common stock is listed on the New York Stock Exchange (“NYSE”) and traded under the symbol “FNM.”"}
NR = quote(doc(NONREL, "8-K__"), "for the periods from January 2001 through the second quarter of 2004 should no longer be relied upon")
RE_ADJ = quote(F[2004], "All restatement adjustments relating to periods prior to January 1, 2002 have been presented as adjustments to "
                        "retained earnings as of December 31, 2001")
for k in (2006, 2007, 2008):
    for t in (BIZ, RISK, LIST):
        quote(F[k], t[k])
    assert not re.search(r"cyclical", " ".join(lines(F[k])), re.I), (k, "a 10-K that uses the word cyclical needs its own reading")
DUR = ("DURABLE, risk 2: the 10-K ties results to housing, interest rates and the economy and does not call the business cyclical (the word is "
       "not in it), a cycle in the \"why\", not the 10-K's own label (the JPM, WFC, C and SCHW reading); no theme in taxonomy_eras.json is live "
       "for a mortgage guarantor on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the "
       "PEP obesity rule)")


def vintage(k):
    """A history vintage: the ten fiscal years to the latest one that a filing on EDGAR reports, each from the latest 10-K that reports it."""
    by, lab = PUBK[k], f"FY{k % 100:02d}"
    years = [y for y in range(k - 9, k + 1) if y >= 1998]          # 1997 is in no filing on EDGAR (the company registered in 2003)
    eps, rev, sh, es, rs, ss = {}, {}, {}, {}, {}, {}
    for y in years:
        a, t = latest(EPS, [y], by)
        eps[str(y)], es[str(y)] = t[y], S[f"K{a}"]
        a, t = latest(ANN, [y], by, "rev")
        rev[str(y)], rs[str(y)] = round(t[y] / 1000, 3), S[f"K{a}"]
        a, t = latest(SH, [y], by)
        sh[str(y)], ss[str(y)] = t[y], S[f"K{a}"]
    excluded = {}
    for y in [y for y in eps if eps[y] < 0]:
        excluded[y] = f"a loss ({ep(eps[y])} a diluted share before extraordinary items, source {es[y]}): no P/E, so it is excluded with its own days"
        eps.pop(y)
    a = ANN[k]
    rv, pre, tax = a["rev"][k], a["pretax"][k], a["tax"][k]
    m = r2(pre / rv * 100)
    groups = [[nm, round(c[k] / 1000, 3), r1(pct(c[k - 1], c[k])) if c[k - 1] > 0 else None] for nm, c in a["comp"].items()]
    groups.sort(key=lambda g: -g[1])
    why = f"'{BIZ[k]}' '{RISK[k]}' (FY{k} 10-K); {DUR}"
    n01 = (f"; 2001 is as first filed: the 8-K of 2004-12-22 says the statements '{NR}', and no filing to date restates that year's EPS (the "
           "FY2004 10-K books the earlier effects in retained earnings), so the filed figure stands with this notice (the PPG rule)")
    norm_ = ("diluted EPS before extraordinary items and the cumulative effect of accounting changes, GAAP, each year from the latest 10-K that "
             "reports it; fair value losses on derivatives, impairments and credit costs recur and stay in; no filing gives an EPS without "
             "one-offs, and no profitable year has listed one-offs over half its income (the AAPL FY2002 test and its mirror)" + n01)
    used = list(dict.fromkeys([S[f"K{k}"]] + list(es.values()) + list(rs.values()) + list(ss.values()) + [S["NONREL"]]))
    net = EPSN[k][0]
    last = max(int(y) for y in eps)
    return dict(published=by, sources=used, fy_label=lab, kind="DURABLE", why=why, eps_normalized=eps, eps_sources=es, eps_excluded=excluded,
                eps_first_excluded={}, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
                margin_signal_name="Pre-tax margin change", prev_fy_op_margin=m,
                prev_fy_op_margin_note=f"{lab} income before federal income taxes and extraordinary items {mm(pre)} / net revenues {mm(rv)}",
                prev_fy_pretax_margin=m,
                prev_fy_pretax_margin_note=f"{lab} income before federal income taxes and extraordinary items {mm(pre)} / net revenues {mm(rv)}",
                prev_fy_credit_cost=r2(a["credit"][k] / rv * 100), prev_fy_sales_growth=r1(pct(a["rev"][k - 1], rv)),
                tax_rate=round(tax / pre, 4), tax_note=f"{lab} federal income tax {'benefit' if tax < 0 else 'provision'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                business_line="secondary mortgage market: guarantees of mortgage-backed securities and a mortgage portfolio",
                groups=groups, groups_basis=f"{lab} net revenues by component ({lab} growth)", company="Fannie Mae (Federal National Mortgage Association)",
                exchange="NYSE", symbol="FNM", pe_window_start=None, normalization=norm_,
                anchor_shares_m=sh[str(last)], net_eps_note=f"{lab} diluted EPS after extraordinary items {ep(net)}",
                rows=[EPS[k][0], SH[k][0]] + [x for r in a["rows"].values() for x in r])


V = [vintage(k) for k in (2006, 2007, 2008)]

# ── prints ───────────────────────────────────────────────────────────────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
LAB = {"nii": r"Net interest income \|", "gf": r"Guaranty fee income \|", "tm": r"Trust management income\*? \|", "fo": r"Fee and other income \|",
       "rev": r"(Net revenues|Revenue) \|", "credit": r"Credit-related expenses( \(\d\))* \|", "admin": r"Administrative expenses \|",
       "pretax": r"(Income \(loss\)|Loss|Pre-tax income).*\|", "eps": r"Diluted (earnings|loss)( \(loss\))? per common share \|"}
RT = {}
for q, f in FR.items():
    i = [j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x, re.I) and len(nums(x)) >= 4][0]
    n = 8 if q == "Q3 2007" else 4 if q == "Q4 2007" else 5 if q in ("Q1 2008", "Q2 2008", "Q3 2008") else 6
    j = i
    RT[q] = {}
    for m, rx in LAB.items():
        if m == "pretax":
            r_ = row(f, r"(Income \(loss\)|Loss) before federal (income )?taxes and extraordinary|Pre-tax income \|", n, i, i + 32)
        else:
            r_ = row(f, rx, n, i, i + 32)
        assert len(r_[1]) == n, (q, m, r_)
        RT[q][m] = r_
    for c in range(n):
        s_ = sum(RT[q][m][1][c] for m in ("nii", "gf", "tm", "fo"))
        assert abs(s_ - RT[q]["rev"][1][c]) <= 1, (q, c, s_, RT[q]["rev"])
# (release, column) of the quarter, the quarter before and the year-ago quarter; Q4 2008's release prints no Q4 2007 column, so the
# year-ago quarter is the Q1 2008 release's (as reclassified there); Q4 2007's prints no Q3 2007 column (the 8-K/A's)
COL = {"Q2 2007": (("Q3 2007", 1), ("Q3 2007", 0), ("Q3 2007", 5)), "Q3 2007": (("Q3 2007", 2), ("Q3 2007", 1), ("Q3 2007", 6)),
       "Q4 2007": (("Q4 2007", 2), ("Q3 2007", 2), ("Q4 2007", 3)), "Q4 2008": (("Q4 2008", 0), ("Q4 2008", 1), ("Q1 2008", 1))}
for q in ("Q1 2008", "Q2 2008", "Q3 2008"):
    COL[q] = ((q, 0), (q, 1), (q, 3))
for q in ("Q1 2009", "Q2 2009", "Q3 2009"):
    COL[q] = ((q, 0), (q, 1), (q, 4))
# capital in the company's own words; from the conservatorship, net worth
CAPQ = {"Q2 2007": None,
        "Q3 2007": "Fannie Mae’s core capital in the third quarter was $41.7 billion, $2.3 billion above the level mandated by the OFHEO-directed 30 "
                   "percent capital surplus requirement.",
        "Q4 2007": "Core capital was $45.4 billion as of December 31, 2007, compared to $42.0 billion as of December 31, 2006.",
        "Q1 2008": "Core capital as of March 31, 2008 was an estimated $42.7 billion, compared with $45.4 billion as of December 31, 2007.",
        "Q2 2008": "Our core capital as of June 30, 2008 was $47.0 billion, $14.3 billion above our statutory minimum capital requirement and $9.4 "
                   "billion above our regulator-directed 15 percent surplus requirement.",
        "Q3 2008": None,
        "Q4 2008": "We had a net worth deficit of $15.2 billion on December 31, 2008, compared with a positive net worth of $9.4 billion on September "
                   "30, 2008.",
        "Q1 2009": "We had a net worth deficit of $18.9 billion as of March 31, 2009.",
        "Q2 2009": "We had a net worth deficit of $10.6 billion as of June 30, 2009.",
        "Q3 2009": "We had a net worth deficit of $15.0 billion as of September 30, 2009."}
CAPS = {"Q2 2007": "", "Q3 2007": "core capital $41.7B at the end of Q3 2007", "Q4 2007": "core capital $45.4B at the end of Q4 2007",
        "Q1 2008": "core capital an estimated $42.7B at the end of Q1 2008", "Q2 2008": "core capital $47.0B at the end of Q2 2008",
        "Q3 2008": None, "Q4 2008": "a net worth deficit of $15.2B at the end of Q4 2008", "Q1 2009": "a net worth deficit of $18.9B at the end of Q1 2009",
        "Q2 2009": "a net worth deficit of $10.6B at the end of Q2 2009", "Q3 2009": "a net worth deficit of $15.0B at the end of Q3 2009"}
WORDS = {"Q4 2007": ["The company now expects a credit loss ratio in 2008 of 11 to 15 basis points"],
         "Q1 2008": ["management now expects that the credit loss ratio will be between 13 and 17 basis points for the full year 2008"],
         "Q2 2008": ["we are increasing our forecast for our credit loss ratio to 23 to 26 basis points for 2008",
                     "We expect that 2008 will be our peak year for credit-related expenses"],
         "Q3 2008": ["a $21.4 billion non-cash charge to establish a valuation allowance against the company’s deferred tax assets"],
         "Q4 2008": ["We expect the market conditions that contributed to our net loss for each quarter of 2008 to continue and possibly worsen in 2009"],
         "Q1 2009": ["we expect to have a net worth deficit in future periods"],
         "Q2 2009": ["we expect to have a net worth deficit in future periods"],
         "Q3 2009": ["We expect that our credit losses and credit loss ratio will continue to increase for the remainder of 2009 and during 2010."]}
prints = []
for q in ("Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"):
    qn, fy = int(q[1]), int(q[3:])
    rel = "Q3 2007" if q == "Q2 2007" else q
    fr = FR[rel]
    cur, prv, ago = COL[q]
    g = lambda c, m: RT[c[0]][m][1][c[1]]
    if qn == 4:
        fd, sid = F[fy], S[f"K{fy}"]
        dr, dv = DLQ[fy]
        d1, d0 = dv[fy], dv[fy - 1]
        # the quarterly table of the 10-K's supplementary data: diluted shares, first to fourth quarter
        srows = [(x, nums(x)) for x in lines(fd) if re.match(r"Diluted \|", x) and len(nums(x)) == 4]
        srow, sv = srows[0]
        share = sv[3]
        CHECK.setdefault(fd, []).append(srow)
    else:
        fd, sid = FQ[q], S["T" + q]
        if q in ("Q2 2009", "Q3 2009"):
            pat = r"The serious delinquency rate for our conventional single-family guaranty book of business rose to (\d\.\d\d)% as of \w+ 30, 2009, from (\d\.\d\d)% as of December 31, 2008, and (\d\.\d\d)% as of \w+ 30, 2008\."
            m = re.search(pat, norm(" ".join(lines(fd))))
            dr = quote(fd, m.group(0))
            d1, d0 = float(m.group(1)), float(m.group(3))
        else:
            dr, dv = row(fd, r"Total conventional single-family loans \|", 6)
            d1, d0 = dv[1], dv[5]
        srow, sv = [(x, nums(x)) for x in lines(fd) if re.match(r"(Basic and )?Diluted(\(\d\))? \|", x) and nums(x) and nums(x)[0] > 900][0]
        share = sv[0]
        CHECK.setdefault(fd, []).append(srow)
    raw = dict(revenue_m=g(cur, "rev"), revenue_prior_m=g(ago, "rev"), revenue_prev_q_m=g(prv, "rev"), credit_m=-g(cur, "credit"),
               credit_prior_m=-g(ago, "credit"), admin_m=-g(cur, "admin"), admin_prior_m=-g(ago, "admin"), pretax_m=g(cur, "pretax"),
               pretax_prior_m=g(ago, "pretax"), delinquency=d1, delinquency_prior=d0)
    cc, cc0 = raw["credit_m"] / raw["revenue_m"] * 100, raw["credit_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    der = dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
               credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
               expense_pct=r1(pct(raw["admin_prior_m"], raw["admin_m"])),
               expense_gap_pp=r1(pct(raw["admin_prior_m"], raw["admin_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
               delinquency_pct=r1(pct(d0, d1)))
    pub = SRC[S[rel]]["published"]
    assert qn == 4 or q.endswith("2007") or SRC[sid]["published"] == pub, (q, "the 10-Q and the release have the same date")
    rd = dt.date.fromisoformat(pub)
    filed = SRC[S[rel]]["filed"]
    when = ("before the open" if "before the open" in filed or "after the close" in filed else "during the session")
    if q == "Q3 2008":
        eq = quote(FR["Q4 2008"], "compared with a positive net worth of $9.4 billion on September 30, 2008")   # a check, not the print's fact
        x = [z for z in lines(fr) if re.match(r"Total stockholders’ equity \|", z)][0]
        CHECK.setdefault(fr, []).append(x)
        CAPS[q] = f"total stockholders' equity {mm(nums(x)[0])} at the end of Q3 2008"
        CAPQ[q] = x
    elif CAPQ[q]:
        quote(fr, CAPQ[q])
    words = [quote(fr, w) for w in WORDS.get(q, [])]
    e1, e0 = g(cur, "eps"), g(ago, "eps")
    srcs = [sid] + ([S["Q1 2008"]] if q == "Q4 2008" else [S["Q3 2007"]] if q == "Q4 2007" else [])
    prints.append(dict(
        quarter=q, fy=fy, q=qn, published=pub, source=S[rel], extra_sources=srcs, release=f"{rd:%b} {rd.day}",
        release_time=f"{when} on {rd:%b} {rd.day}: 8-K {filed}", period_end=f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
        raw=raw, **der, delinquency=d1, sales_b=round(raw["revenue_m"] / 1000, 3), eps_q=e1, eps_q_prior=e0, diluted_shares_m=share,
        capital=CAPS[q],
        sales_note=f"net revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier, {mm(raw['revenue_prev_q_m'])} the quarter before",
        credit_note=(f"credit-related expenses (provision for credit losses plus foreclosed property expense) {mm(raw['credit_m'])} vs "
                     f"{mm(raw['credit_prior_m'])}; conventional single-family serious delinquency rate {d1:.2f}% vs {d0:.2f}% a year earlier"),
        eps_note=f"diluted EPS {ep(e1)} vs {ep(e0)}, as the release prints it",
        shares_note=(f"diluted shares {share:,.0f}M" + (" (with the shares under Treasury's warrant from September 7, 2008)" if pub >= "2008-09-12" else "")
                     + f"; administrative expenses {mm(raw['admin_m'])} vs {mm(raw['admin_prior_m'])}"),
        note="; ".join(f"'{w}'" for w in words), next_print=f"Q{qn % 4 + 1} {fy + (qn == 4)} print (the quarter ends in {Q_END[qn % 4 + 1]})",
        rows=dict(**{m: x[0] for m, x in RT[cur[0]].items()}, delinquency=dr, shares=srow, capital=CAPQ[q])))

# ── dividends: the latest declared quarterly rate, each from the first filing that states the declaration ────────────────────────
D0 = quote(doc(DIV50, "EX-99.1__"), "today declared a fourth quarter dividend on the company’s common stock of fifty cents ($0.50) per share.")
D1 = quote(doc(DIV35, "EX-99.2__"), "today declared a first quarter dividend on the company’s common stock of thirty-five cents ($0.35) per share.")
D2 = quote(FQ["Q2 2008"], "on August 7, 2008, our Board of Directors declared common stock dividends of $0.05 per share for the third quarter of 2008")
D3 = quote(doc(CONS, "8-K__"), "FHFA announced on September 7, 2008 that Fannie Mae would not pay any dividends on the common stock or on any series of "
                             "preferred stock.")
dividends = [dict(published=SRC[S["DIV50"]]["published"], quarterly=0.50, source=S["DIV50"], note=f"$0.50 a quarter: '{D0}' (8-K of 2007-10-22)"),
             dict(published=SRC[S["DIV35"]]["published"], quarterly=0.35, source=S["DIV35"], note=f"$0.35 a quarter: '{D1}' (8-K of 2008-01-25)"),
             dict(published=SRC[S["TQ2 2008"]]["published"], quarterly=0.05, source=S["TQ2 2008"], note=f"$0.05 a quarter: '{D2}' (Q2 2008 10-Q)"),
             dict(published=SRC[S["CONS"]]["published"], quarterly=0.0, source=S["CONS"], note=f"none: '{D3}' (8-K of 2008-09-11)")]

# ── notices: company events that change no scored input, shown as text from their own dates ──────────────────────────────────
C8 = doc(CONS, "8-K__")
N1 = [quote(C8, "The rights of holders of our common and preferred stock have been materially limited by the entry of Fannie Mae (formally, the "
                "Federal National Mortgage Association) into conservatorship on September 6, 2008."),
      quote(C8, "The Senior Preferred Stock ranks prior to Fannie Mae common stock")]
WAR = [x for x in lines(C8) if "79.9%" in x][0]
m = re.search(r"[^.]*79\.9%[^.]*", WAR)
WQ = quote(C8, norm(m.group(0)))
N2 = quote(doc(NYSE1, "8-K__"), "the average closing price of our common stock during the 30 consecutive trading days ended November 12, 2008 was less "
                              "than $1.00 per share")
N3 = quote(doc(NYSE2, "8-K__"), "the company has returned to compliance with the NYSE's minimum share price continued listing requirement")
N4 = quote(doc(AMEND, "8-K__"), "Treasury’s maximum funding commitment to us under the agreement was increased from $200 billion to the greater of (a) "
                              "$200 billion or (b) $200 billion plus the cumulative amount of our net worth deficit")
pubd = lambda k: SRC[S[k]]["published"]
notices = [dict(topic="conservatorship", published=pubd("CONS"), source=S["CONS"], text=f"'{N1[0]}' '{N1[1]}' '{WQ}' (8-K of 2008-09-11)"),
           dict(topic="listing", published=pubd("NYSE1"), source=S["NYSE1"], text=f"below the NYSE's price criterion: '{N2}' (8-K of 2008-11-18)"),
           dict(topic="listing", published=pubd("NYSE2"), source=S["NYSE2"], text=f"'{N3}' (8-K of 2009-09-04)"),
           dict(topic="commitment", published=pubd("AMEND"), source=S["AMEND"], text=f"'{N4}' (8-K of 2009-12-30)")]

facts = dict(
    _doc=("Point-in-time fact sheet for FNMA (Fannie Mae) retrospectives (retro/build_fnma.py), generated by retro/generators/fnma/gen_fnma.py "
          "from the company's own filings: every raw figure is read from the row it appears in (kept in 'rows') and every growth rate, margin "
          "and rule-T value is computed. Every value carries a source with its publication date (EDGAR acceptance time, ET; a filing accepted "
          "after the 16:00 ET close is dated the next trading day). Decisions: retro/README.md, 'FNMA'."),
    ticker="FNMA", sources=SRC, history_vintages=V, prints=prints, guides=[], dividends=dividends, notices=notices, events=[], company_names=[],
    splits=[], listings=[], distributions=[], rule_t=rule_t,
    price_basis=("Yahoo's FNMA series is the common stock, NYSE: FNM on every date of 2008-2009. Its quarterly highs and lows equal the 10-Ks' tables of "
                 "sale prices for every quarter from 2002 to 2008, but for one low (Q3 2004: 63.00 against 63.05). The 10-Ks on EDGAR print no price table of "
                 "1998-2001. Its one split, four-for-one on 1996-01-16, precedes every P/E window, so every close in a window is as traded."))
out = A.out or os.path.join(REPO, "retro", "facts", "FNMA.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_fnma.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", len(SRC), "sources;", sum(len(v) for v in CHECK.values()), "checklist strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print("vintage", v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"],
          v["groups"], v["tax_rate"], v["prev_fy_op_margin"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "seq_pct", "credit_cost_bp", "expense_gap_pp", "delinquency", "delinquency_pct",
                                                           "pretax_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "capital")})
for n in notices + dividends:
    print(n["published"], n.get("text", n.get("note"))[:900])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
