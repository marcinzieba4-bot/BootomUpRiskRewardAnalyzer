#!/usr/bin/env python3
"""Generate retro/facts/USB.json (2008-2009) from U.S. Bancorp's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is
asserted present in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted
on or before 2009-12-31 are read. Run (the downloads, CIK 36104; Firstar Corporation, CIK 1074023, for the price proof only):

    edgar.py index 36104 <dir>
    edgar.py fetch 36104 <dir> --from 2002-01-01 --to 2009-12-31 --forms 10-K
    edgar.py fetch 36104 <dir> --from 2006-10-01 --to 2009-12-31 --forms 10-Q 10-Q/A
    edgar.py fetch 36104 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A
    edgar.py fetch 36104 <dir> --from 2001-04-17 --to 2001-04-17 --forms 8-K
    edgar.py index 1074023 <dir>/firstar
    edgar.py fetch 1074023 <dir>/firstar --from 2001-01-01 --to 2001-01-31 --forms 10-K/A

    python3 -I retro/generators/usb/gen_usb.py --filings <dir> [--out retro/facts/USB.json] [--checklist <dir>/checklist_usb.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_usb.json

The 8-K of 2001-04-17 and the FY2001 10-K are text documents: their tables are read line by line (label, dot leaders, then the
numbers in the printed order); the later ones are HTML, read from html2rows.py's rows ("label | cell | cell").
Later ranges extend this script or a sibling (gen_usb_1013.py) appending to the sheet, the SCHW and WFC pattern.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/usb -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/USB.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_usb.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 36104
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("USB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, name):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            p = os.path.join(d, name)
            assert os.path.exists(p), p
            return p
    raise AssertionError(acc)


def doc_like(acc, prefix, suffix=".rows.txt"):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


TEXT = {}


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    full = norm(" ".join(lines(path)))
    assert norm(s) in full, (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    t = t.strip("()%")
    v = float(t)
    return -v if neg else v


def cells(r):
    out = []
    for t in r.split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


def rrow(path, label, start=0, stop=None, k=None, ncells=None, regex=False, allow_none=False):
    """The unique rows-format line in [start, stop) that starts with `label` (a regex if `regex`), with exactly `ncells` cells
    if given; returns (row, the first k values)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    m = (lambda x: re.match(label, x, re.I)) if regex else (lambda x: x.startswith(label))
    idx = [i for i in range(start, stop) if m(L[i]) and (ncells is None or len(L[i].split("|")) - 1 == ncells)]
    assert len(idx) == 1, (path, label, len(idx), [L[i][:120] for i in idx[:3]])
    r = L[idx[0]]
    v = cells(r)
    v = v[:k] if k else v
    assert allow_none or None not in v, (path, label, r)
    CHECK.setdefault(path, []).append(r)
    return r, v


def trow(path, label, start=0, stop=None, k=None):
    """The unique text-format table line in [start, stop) made of `label`, dot leaders and then numbers; returns (the line as printed,
    the first k numbers)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    hits = []
    for i in range(start, stop):
        m = re.fullmatch(re.escape(label) + r"\.{2,}\s*((?:\$?\s*\(?[\d,]*\.?\d+\)?%?\s*)+)(?:\*+)?", L[i])
        if m:
            hits.append((L[i], [num(t) for t in m.group(1).replace("$", " ").split()]))
    assert len(hits) == 1, (path, label, len(hits), [h[0][:100] for h in hits[:3]])
    CHECK.setdefault(path, []).append(hits[0][0])
    return hits[0][0], hits[0][1][:k] if k else hits[0][1]


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert d <= CUT, acc
    if r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):     # EDGAR gives the date only
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}"
SRC = {}


def source(i, acc, title, fn, supports):
    p, filed = published(acc)
    SRC[f"USB{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"USB{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
# ── filings ─────────────────────────────────────────────────────────────────────
# K00 is the 8-K of 2001-04-17: the first statements of the company formed by the 2001-02-27 merger (2000 and before, pooled); the
# FY2000 10-K is the former U.S. Bancorp's alone, on another share
K = {"K00": "0000950124-01-500348", "K01": "0000950137-02-000971", "K02": "0000950134-03-003243", "K03": "0000950134-04-002667",
     "K04": "0000950134-05-003890", "K05": "0000950134-06-004429", "K06": "0000950124-07-001116", "K07": "0000950124-08-000806",
     "K08": "0000950152-09-002057"}
KF = {"K00": ("8-K__c61491e8-k.txt", "c61491e8-k.txt"), "K01": ("10-K__c66817e10-k.txt", "c66817e10-k.txt"),
      "K02": ("10-K__c74004e10vk.rows.txt", "c74004e10vk.htm"), "K03": ("10-K__c82279e10vk.rows.txt", "c82279e10vk.htm"),
      "K04": ("10-K__c89834e10vk.rows.txt", "c89834e10vk.htm"), "K05": ("10-K__c01303e10vk.rows.txt", "c01303e10vk.htm"),
      "K06": ("10-K__c11185e10vk.rows.txt", "c11185e10vk.htm"), "K07": ("EX-13__c22668exv13.rows.txt", "c22668exv13.htm"),
      "K08": ("EX-13__c48687exv13.rows.txt", "c48687exv13.htm")}
F = {k: doc(K[k], KF[k][0]) for k in K}
FY = {k: 2000 + int(k[1:]) for k in K}
F10K = {"K06": F["K06"], "K07": doc(K["K07"], "10-K__c22668e10vk.rows.txt"), "K08": doc(K["K08"], "10-K__c48687e10vk.rows.txt")}
REL = {"Q4 2006": "0000950124-07-000271", "Q1 2007": "0000950124-07-002206", "Q2 2007": "0000950137-07-010069",
       "Q3 2007": "0000950124-07-005139", "Q4 2007": "0000950124-08-000143", "Q1 2008": "0000950134-08-006623",
       "Q2 2008": "0000950134-08-012734", "Q3 2008": "0000950134-08-018202", "Q4 2008": "0000950152-09-000430",
       "Q1 2009": "0000950152-09-003915", "Q2 2009": "0000950123-09-024142", "Q3 2009": "0000950123-09-051761"}
TENQ = {"Q1 2007": "0000950124-07-002789", "Q2 2007": "0000950124-07-004098", "Q3 2007": "0000950124-07-005662",
        "Q1 2008": "0000950137-08-007222", "Q2 2008": "0000950137-08-010494", "Q3 2008": "0000950137-08-013575",
        "Q1 2009": "0000950137-09-003749", "Q2 2009": "0000950123-09-033037", "Q3 2009": "0000950123-09-059477"}
QA, DIV8K = "0000950124-07-005969", "0000950152-09-002147"
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FQA, FDIV = doc_like(QA, "10-Q_A__"), doc_like(DIV8K, "EX-99.1__")
HTM = lambda f: os.path.basename(f).split("__", 1)[1].replace(".rows.txt", ".htm")

S = {}
S["K00"] = source(1, K["K00"], "U.S. Bancorp 8-K (Item 5): consolidated financial statements for 2000 restated for the February 2001 merger "
                  "of Firstar Corporation and U.S. Bancorp", KF["K00"][1],
                  "the five-year statement of income and balance sheet summaries and nonperforming assets (1996-2000): the 1996-1997 "
                  "changes for rule T")
for i, k in enumerate(("K01", "K02", "K03", "K04", "K05"), start=2):
    y = FY[k]
    S[k] = source(i, K[k], f"U.S. Bancorp FY{y} 10-K (with the annual report)", KF[k][1],
                  f"the selected financial data, the five-year statement of income and balance sheet summaries and nonperforming assets "
                  f"({y - 4}-{y}): the {y - 4}-{y - 3} changes for rule T, the {y - 4} EPS, revenue and diluted shares")
S["K06"] = source(7, K["K06"], "U.S. Bancorp FY2006 10-K (with the annual report)", KF["K06"][1],
                  "the selected financial data, the five-year summaries and nonperforming assets (2002-2006): the FY06 history vintage; the "
                  "2002-2006 rule-T changes; Items 1, 1A and 5")
QS = lambda q: f"{q} statement of income, loans, nonperforming assets, Tier 1 ratio and diluted EPS"
for i, q in enumerate(("Q4 2006", "Q1 2007", "Q2 2007", "Q3 2007"), start=8):
    S[q] = source(i, REL[q], f"U.S. Bancorp {q} earnings release (8-K exhibit 99.1)", HTM(FREL[q]),
                  QS(q) + ("; FY2006 actuals; the dividend raised to $.40" if q == "Q4 2006" else ""))
S["QA"] = source(12, QA, "U.S. Bancorp 10-Q/A for the quarter ended September 30, 2007", HTM(FQA),
                 "Q3 2007 restated for a $115 million charge on Visa's settlement with American Express: diluted EPS $.62, not $.67")
S["Q4 2007"] = source(13, REL["Q4 2007"], "U.S. Bancorp Q4 2007 earnings release (8-K exhibit 99.1)", HTM(FREL["Q4 2007"]),
                      QS("Q4 2007") + "; FY2007 actuals; the dividend raised to $.425")
S["K07"] = source(14, K["K07"], "U.S. Bancorp FY2007 10-K (annual report, exhibit 13)", KF["K07"][1],
                  "the selected financial data, the five-year summaries and nonperforming assets (2003-2007): the FY07 history vintage; "
                  "general business description, competition and risk factors")
for i, q in enumerate(("Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008"), start=15):
    S[q] = source(i, REL[q], f"U.S. Bancorp {q} earnings release (8-K exhibit 99.1)", HTM(FREL[q]),
                  QS(q) + ("; FY2008 actuals" if q == "Q4 2008" else ""))
S["K08"] = source(19, K["K08"], "U.S. Bancorp FY2008 10-K (annual report, exhibit 13)", KF["K08"][1],
                  "the selected financial data, the five-year summaries and nonperforming assets (2004-2008): the FY08 history vintage; "
                  "general business description, competition and risk factors")
S["DIV09"] = source(20, DIV8K, "U.S. Bancorp 8-K (Item 8.01): reduction in the quarterly dividend", HTM(FDIV),
                    "the quarterly common stock dividend reduced from $0.425 to $0.05")
for i, q in enumerate(("Q1 2009", "Q2 2009", "Q3 2009"), start=21):
    S[q] = source(i, REL[q], f"U.S. Bancorp {q} earnings release (8-K exhibit 99.1)", HTM(FREL[q]), QS(q))

# ── annual tables: the selected data (EPS, shares), the five-year income statement and balance sheet summaries, nonperforming assets ──
TXT = ("K00", "K01")


def annual(k):
    """A filing's five-year tables on the reported (not taxable-equivalent) basis: measure -> (row, {year: value})."""
    f, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    L = lines(f)
    out = {}
    if k in TXT:
        ii = max(i for i, x in enumerate(L) if re.match(r"CONSOLIDATED STATEMENT OF INCOME -- FIVE-YEAR SUMMARY", x, re.I))
        ib = max(i for i, x in enumerate(L) if i < ii and re.search(r"FIVE-YEAR SUMMARY$", x, re.I))
        isel = first(f, r"^(TABLE 1 )?SELECTED FINANCIAL DATA$")
        spec = {"nii": ("Net interest income", ii), "provision": ("Provision for credit losses", ii),
                "nonint": ("Total noninterest income", ii), "expense": ("Total noninterest expense", ii),
                "pretax": ("Income before income taxes", ii), "tax": ("Applicable income taxes", ii), "loans": ("Total loans", ib),
                "eps": ("Diluted earnings per share", isel), "shares": ("Average diluted shares outstanding", isel)}
        for m, (lab, a) in spec.items():
            r, v = trow(f, lab, a, a + 90, 5)
            out[m] = (r, dict(zip(ys, v)))
        r, v = trow(f, "Total nonperforming assets", k=5)
        out["npa"] = (r, dict(zip(ys, v)))
        return out
    ii = [i for i, x in enumerate(L) if re.match(r"Consolidated Statement of Income — Five.Year Summary$", x, re.I)][-1]
    ib = [i for i, x in enumerate(L) if i < ii and re.match(r"Consolidated Balance Sheet — Five.Year Summary", x, re.I)][-1]
    isel = first(f, r"^Table 1 ?\|? ?SELECTED FINANCIAL DATA$")
    spec = {"nii": (r"Net interest income \|", ii), "provision": (r"Provision for credit losses \|", ii),
            "nonint": (r"Total noninterest income \|", ii), "expense": (r"Total noninterest expense \|", ii),
            "pretax": (r"Income (from continuing operations )?before income taxes( and cumulative effect of change in accounting principles)? \|", ii),
            "tax": (r"Applicable income taxes \|", ii), "loans": (r"Loans \|", ib),
            "eps": (r"Diluted earnings per share( from continuing operations| before cumulative effect of change in accounting principles) \|"
                    if k != "K08" else r"Diluted earnings per share \|", isel),
            "shares": (r"Average diluted (common )?shares outstanding \|", isel)}
    for m, (lab, a) in spec.items():
        stop = ii if a == ib else a + 75
        if a == isel:                      # the FY2002 10-K's Table 1 has a second part, "Supplemental Information"
            stop = min([stop] + [i for i in range(a + 1, a + 75) if L[i].startswith("Table 1")])
        elif a == ii:                      # the quarterly statement of income follows the five-year one
            stop = min([stop] + [i for i in range(a + 1, min(a + 75, len(L))) if re.match(r"Quarterly Consolidated Financial Data", L[i], re.I)])
        r, v = rrow(f, lab, a, stop, 5, regex=True, allow_none=True)
        assert None not in v and len(v) == 5, (k, m, r)
        out[m] = (r, dict(zip(ys, v)))
    r, v = rrow(f, "Total nonperforming assets |", ncells=5)
    out["npa"] = (r, dict(zip(ys, v)))
    return out


ANN = {k: annual(k) for k in K}
PUB = {k: SRC[S[k]]["published"] for k in K}
ORDER = sorted(K, key=lambda k: PUB[k])
for k in K:                                 # each filing's own arithmetic (rounding to $ millions)
    for y in ANN[k]["nii"][1]:
        a = {m: ANN[k][m][1][y] for m in ("nii", "nonint", "provision", "expense", "pretax")}
        assert abs(a["nii"] + a["nonint"] - a["provision"] - a["expense"] - a["pretax"]) <= 2, (k, y, a)


def latest(years, by):
    """The latest 10-K (or, for 1996, the 8-K of 2001-04-17) published by `by` that reports every one of `years`."""
    for k in reversed([k for k in ORDER if PUB[k] <= by]):
        if all(y in ANN[k]["nii"][1] for y in years):
            return k
    raise AssertionError((years, by))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest filing published by 2008-01-04 that reports
#    both years ─────────────────────────────────────────────────────────────────────────────────
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "npa_gap": (1, True),
               "pretax_margin": (10, False)}
MEAS = {"revenue": "revenue growth, % (net interest income plus noninterest income, the five-year statement of income summary)",
        "credit_cost": "change in the provision for credit losses as a share of revenue, bp",
        "expense_gap": "growth of noninterest expense less revenue growth, pp",
        "npa_gap": "growth of nonperforming assets less growth of year-end loans, pp",
        "pretax_margin": "change in the pre-tax margin (income from continuing operations before income taxes over revenue), bp"}
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        k = latest([y - 1, y], RT_BY)
        two = lambda m: [ANN[k][m][1][z] for z in (y - 1, y)]
        rev = [r1(a + b) for a, b in zip(two("nii"), two("nonint"))]
        base = [ANN[k]["nii"][0], ANN[k]["nonint"][0]]
        if key == "revenue":
            raw[str(y)] = dict(source=S[k], revenue_m=rev, rows=base)
            v = round(pct(*rev) + 0.0, 2)
        elif key == "credit_cost":
            p_ = two("provision")
            raw[str(y)] = dict(source=S[k], provision_m=p_, revenue_m=rev, rows=base + [ANN[k]["provision"][0]])
            v = round((p_[1] / rev[1] - p_[0] / rev[0]) * 10000 + 0.0, 1)
        elif key == "expense_gap":
            e_ = two("expense")
            raw[str(y)] = dict(source=S[k], expense_m=e_, revenue_m=rev, rows=base + [ANN[k]["expense"][0]])
            v = round(pct(*e_) - pct(*rev) + 0.0, 2)
        elif key == "npa_gap":
            n_, l_ = two("npa"), two("loans")
            raw[str(y)] = dict(source=S[k], npa_m=n_, loans_m=l_, rows=[ANN[k]["npa"][0], ANN[k]["loans"][0]])
            v = round(pct(*n_) - pct(*l_) + 0.0, 2)
        else:
            o_ = two("pretax")
            raw[str(y)] = dict(source=S[k], pretax_m=o_, revenue_m=rev, rows=base + [ANN[k]["pretax"][0]])
            v = round((o_[1] / rev[1] - o_[0] / rev[0]) * 10000 + 0.0, 1)
        vals[str(y)] = v
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest annual filing published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── EPS: the company's figure excluding merger and restructuring items where the latest filing that reports the year prints one on the
#    same basis (the ACN rule and its JPM reading): 1997 (FY2001 10-K) and 1998 (FY2002 10-K). 1999-2002 were republished without Piper
#    Jaffray (discontinued operations) by the FY2003 and later 10-Ks, which print no such figure, so those years are GAAP ──
i01 = first(F["K01"], r"^\(Operating Basis\)\(a\)")
OP97 = [x for x in lines(F["K01"])[i01:i01 + 6] if x.startswith("97 ")][0]
assert OP97.split() == ["97", "1.13", ".85"]
CHECK.setdefault(F["K01"], []).append(OP97)
iop = first(F["K02"], r"^Table 2 \| Reconciliation of Operating Earnings to Net Income")
idil = first(F["K02"], r"^Diluted earnings per share$", iop)
OP98, op_v = rrow(F["K02"], r"Operating earnings \(a\) \|", idil, idil + 3, 5, regex=True)
OPER = {"K01": {1997: 1.13}, "K02": dict(zip(range(2002, 1997, -1), op_v))}
assert OPER["K02"][1998] == 1.30
Q98 = quote(F["K02"], "Merger and restructuring-related items (after-tax) | (211.3) | (844.3) | (231.3) | (417.2) | (386.4)")
QPJ = quote(F["K03"], "In connection with the December 31, 2003 distribution, the results of Piper Jaffray Companies are reported in the "
                      "Company’s Consolidated Statement of Income separately as discontinued operations.")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = "The commercial banking business is highly competitive."
ECON = "The Company’s business and financial results are significantly affected by general business and economic conditions"
ACT = "The Company’s business activities and earnings are affected by general business conditions in the United States and abroad."
LISTED = "The common stock of U.S. Bancorp is traded on the New York Stock Exchange, under the ticker symbol “USB.”"
BUS = {"K06": "U.S. Bancorp is a multi-state financial holding company headquartered in Minneapolis, Minnesota.",
       "K07": "U.S. Bancorp is a multi-state financial services holding company headquartered in Minneapolis, Minnesota.",
       "K08": "U.S. Bancorp is a multi-state financial services holding company headquartered in Minneapolis, Minnesota."}
for k in ("K06", "K07", "K08"):
    for x in (COMP, ECON, ACT, LISTED, BUS[k]):
        quote(F[k], x)
    uses = re.findall(r"\S+ cyclical \S+ \S+", " ".join(lines(F10K[k]) + (lines(F[k]) if F[k] != F10K[k] else [])), re.I)
    assert uses == (["from cyclical low levels"] if k == "K06" else []), (k, uses)
CYC = {"K06": "the word is used only of gross charge-offs ('from cyclical low levels')", "K07": "the word is not in it", "K08": "the word is not in it"}
quote(F["K06"], "from cyclical low levels")
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and names competition, a cycle and a competitive field, and does not call "
       "its own business cyclical: {cyc} (the JPM, WFC and SCHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")


def norm_text(k):
    y0 = FY[k] - 9
    op = [z for z in (1997, 1998) if z >= y0]
    t = ("diluted EPS from continuing operations before the 2002 change in accounting principle, each year from the latest filing that "
         "reports it")
    if op:
        t += ("; " + " and ".join(f"{z} at the company's ${ {1997: 1.13, 1998: 1.30}[z]:.2f}" for z in op) + " excluding merger and restructuring-related items (GAAP "
              + ", ".join(f"${ {1997: .85, 1998: 1.10}[z]:.2f}" for z in op) + ")")
    t += ("; 1999-2002 GAAP, because the company's figures without merger items were printed before the FY2003 10-K restated those years for "
          "Piper Jaffray (discontinued operations) and on that earlier basis; no year meets the AAPL FY2002 test (2001's merger and "
          "restructuring-related items of $844.3M after tax against income from continuing operations of $1,524M); the provision for credit "
          "losses is a bank's recurring cost, not a one-off item")
    return t


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it."""
    y, by = FY[k], PUB[k]
    years = list(range(y - 9, y + 1))
    eps, rev, sh, src, pub, exc = {}, {}, {}, {}, {}, {}
    for z in years:
        ks = latest([z], by)
        a = ANN[ks]
        e = OPER.get(ks, {}).get(z, a["eps"][1][z])
        if e != a["eps"][1][z]:
            exc[str(z)] = f"${e:.2f} excluding merger and restructuring-related items (GAAP ${a['eps'][1][z]:.2f})"
        eps[str(z)] = e
        rev[str(z)] = round((a["nii"][1][z] + a["nonint"][1][z]) / 1000, 4)
        sh[str(z)] = a["shares"][1][z]
        src[str(z)], pub[str(z)] = S[ks], PUB[ks]
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income before income taxes ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M"
    used = sorted(set(src.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS[k]}' '{COMP}' '{ECON}'; '{ACT}' (FY{y} 10-K, business description and risk factors); " + DUR.format(cyc=CYC[k])),
        eps_normalized=eps, eps_sources=src, eps_published=pub, eps_excluded={}, eps_first_excluded={}, eps_company=exc,
        revenue_usd_b=rev, revenue_sources=src, diluted_shares_m=sh, shares_sources=src, shares_published=pub,
        margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_credit_cost=r2(g["provision"][y] / revy * 100),
        prev_fy_sales_growth=r1(pct(rev0, revy)), tax_rate=round(g["tax"][y] / g["pretax"][y], 4),
        tax_note=f"{lab} applicable income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: consumer and wholesale banking, wealth management and payment services",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company="U.S. Bancorp", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "shares", "loans", "npa")],
        normalization=norm_text(k))


V = [vintage("K06"), vintage("K07"), vintage("K08")]

# ── prints: each release's own statement of income (the quarter and the year-ago quarter), its five-quarter credit and capital tables,
#    the period-end loans of its balance sheet, and the quarter before from its Table 2 (taxable-equivalent less the adjustment) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"nii": r"Net interest income \|", "provision": r"Provision for credit losses \|", "nonint": r"Total noninterest income \|",
        "expense": r"Total noninterest expense \|", "pretax": r"Income before income taxes \|", "tax": r"Applicable income taxes \|",
        "eps": r"Diluted earnings per common share \|", "shares": r"Average diluted common shares outstanding \|"}


def statement(f, nc):
    """The consolidated statement of income: rows with nc cells (the quarter, the year-ago quarter[, the year, the year before])."""
    L = lines(f)
    e = [i for i, x in enumerate(L) if re.match(STMT["pretax"], x) and x.count("|") == nc][0]
    i0 = [i for i in range(e) if re.match(STMT["nii"], L[i]) and L[i].count("|") == nc][-1]
    return {m: rrow(f, lab, i0, e + 14, None, ncells=nc, regex=True) for m, lab in STMT.items()}


def der(r):
    cc, cc0 = r["provision_m"] / r["revenue_m"] * 100, r["provision_prior_m"] / r["revenue_prior_m"] * 100
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    g = lambda m: pct(r[f"{m}_prior_m"], r[f"{m}_m"])
    return dict(sales_pct=r1(g("revenue")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), credit_cost=r2(cc),
                credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(g("expense")), expense_gap_pp=r1(g("expense") - g("revenue")), npa_pct=r1(g("npa")), loans_pct=r1(g("loans")),
                npa_gap_pp=r1(g("npa") - g("loans")))


NOTES = {
    "Q4 2007": ("the release states what two items (its share of Visa's litigation and the valuation losses on securities bought from its "
                "money market funds) cost, never an EPS without them, so EPS stays GAAP",
                ["included two previously announced significant items that reduced the quarter’s earnings per diluted common share by 13 cents"]),
    "Q1 2008": ("items given in dollars, never an EPS without them, so EPS stays GAAP",
                ["including a $492 million gain related to the Visa Inc. initial public offering that occurred in March of 2008 (“Visa Gain”) "
                 "and $253 million of impairment charges on structured investment securities"]),
    "Q2 2008": ("the release gives the items' per-share effect, never an EPS without them",
                ["Together, these items reduced earnings per diluted common share by approximately $.11."]),
    "Q3 2008": ("the release gives the items' per-share effect, never an EPS without them",
                ["Included in the results were securities valuation losses representing $.18 per diluted common share and an incremental "
                 "provision for credit losses equal to $.10 per diluted common share."]),
    "Q4 2008": ("loans and nonperforming assets are the release's totals, the covered assets of the two banks bought from the FDIC on "
                "November 21, 2008 included; the release gives the items' per-share effect, never an EPS without them",
                ["Included in fourth quarter of 2008 results were securities and other market valuation losses totaling $.09 per diluted "
                 "common share and a provision for credit losses in excess of net charge-offs equal to $.25 per diluted common share."]),
    "Q1 2009": ("loans and nonperforming assets include covered assets; items' per-share effects only; the year-ago quarter as this release "
                "prints it",
                ["Included in first quarter of 2009 results were net securities losses totaling $.09 per diluted common share and a provision "
                 "for credit losses in excess of net charge-offs equal to $.23 per diluted common share."]),
    "Q2 2009": ("loans and nonperforming assets include covered assets; items' per-share effects only",
                ["Significant items impacting the second quarter of 2009 results included an FDIC special assessment equal to $.05 per diluted "
                 "common share and the accelerated amortization of the discount associated with the TARP preferred stock (“deemed dividend”) "
                 "redeemed on June 17, 2009, equal to $.08 per diluted common share."]),
    "Q3 2009": ("loans and nonperforming assets include covered assets; items' per-share effect only",
                ["These significant items, in total, reduced diluted earnings per common share by approximately $.19 in the third quarter of 2009."]),
}


def notes(p):
    """The display sentences of a print from its raw figures."""
    w = p["raw"]
    return dict(
        sales_note=(f"revenue (net interest income plus noninterest income) ${w['revenue_m']:,.0f}M vs ${w['revenue_prior_m']:,.0f}M a year "
                    f"earlier, ${w['revenue_prev_q_m']:,.0f}M the quarter before"),
        credit_note=(f"provision for credit losses ${w['provision_m']:,.0f}M vs ${w['provision_prior_m']:,.0f}M; nonperforming assets "
                     f"${w['npa_m']:,.0f}M vs ${w['npa_prior_m']:,.0f}M a year earlier; loans ${w['loans_m']:,.0f}M vs ${w['loans_prior_m']:,.0f}M"),
        eps_note=f"diluted EPS ${p['eps_q']:.2f} vs ${p['eps_q_prior']:.2f}, GAAP",
        shares_note=(f"diluted shares {p['diluted_shares_m']:,.0f}M; Tier 1 capital ratio {p['tier1']:.1f}%; noninterest expense "
                     f"${w['expense_m']:,.0f}M vs ${w['expense_prior_m']:,.0f}M"))


prints = []
for q, f in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(f, 2 if qn == 1 else 4)
    v = {m: st[m][1] for m in st}
    L = lines(f)
    # Table 2: taxable-equivalent revenue and the adjustment for the quarter, the quarter before and the year-ago quarter
    i2 = first(f, r"^Total net revenue \|")
    rt2, t2 = rrow(f, r"Total net revenue \|", i2, i2 + 1, 3, regex=True)
    ra, adj = rrow(f, r"Taxable-equivalent adjustment \|", i2, i2 + 12, 3, regex=True)
    rev = [v["nii"][j] + v["nonint"][j] for j in (0, 1)]
    assert abs(t2[0] - adj[0] - rev[0]) <= 1 and abs(t2[2] - adj[2] - rev[1]) <= 1, (q, t2, adj, rev)
    rn, vn = rrow(f, r"Total nonperforming assets \(a\) \|", ncells=5, regex=True)
    rt, vt = rrow(f, r"Tier 1 capital ratio \|", ncells=5, regex=True)
    ie = [i for i, x in enumerate(L) if x == "Consolidated Ending Balance Sheet"][-1]
    il = first(f, r"^Total loans \|", ie)
    rl, vl = rrow(f, r"Total loans \|", il, il + 1, regex=True)
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[1], revenue_prev_q_m=t2[1] - adj[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][1], expense_m=v["expense"][0], expense_prior_m=v["expense"][1], pretax_m=v["pretax"][0],
               pretax_prior_m=v["pretax"][1], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0], loans_prior_m=vl[-1])
    assert len(vl) == (2 if qn == 4 else 3), (q, rl)
    assert abs(rev[0] - v["provision"][0] - v["expense"][0] - v["pretax"][0]) <= 1, q
    if q in FTENQ:                          # the 10-Q's statement of income, loans and nonperforming assets match the release
        tq = statement(FTENQ[q], 2 if qn == 1 else 4)
        for m in STMT:
            assert tq[m][1][:2] == v[m][:2], (q, m, tq[m][1][:2], v[m][:2])
        for lab, x in (("Total nonperforming assets", vn[0]), ("Total loans", vl[0])):
            assert any(y_.startswith(lab + " |") and cells(y_)[0] == x for y_ in lines(FTENQ[q])), (q, lab, x)
    rel = dt.date.fromisoformat(SRC[S[q]]["published"])
    p = dict(quarter=q, fy=fy, q=qn, published=SRC[S[q]]["published"], source=S[q], raw=raw, **der(raw), eps_q=v["eps"][0],
             eps_q_prior=v["eps"][1], diluted_shares_m=v["shares"][0], tier1=vt[0], npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict({m: st[m][0] for m in st}, te_revenue=rt2, te_adjustment=ra, loans=rl, npa=rn, tier1=rt),
             release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    pre = "before the open" in SRC[S[q]]["filed"]
    assert pre or p["published"] < "2008", q           # every release of 2008-2009 was accepted before the open
    p["release_time"] = f"{'before the open on ' if pre else ''}{p['release']}: 8-K {SRC[S[q]]['filed']}"
    p.update(notes(p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(f, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        lab = f"FY{fy % 100:02d}"
        revy, revy0 = v["nii"][2] + v["nonint"][2], v["nii"][3] + v["nonint"][3]
        m = r2(v["pretax"][2] / revy * 100)
        mnote = f"{lab} income before income taxes ${v['pretax'][2]:,.0f}M / revenue ${revy:,.0f}M ({q} release)"
        fa = dict(fy=fy, fy_label=lab, eps_normalized=v["eps"][2], revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=v["shares"][2],
                  normalization_note=f"{lab} ${v['eps'][2]:.2f}, diluted EPS, GAAP ({q} release)", op_margin=m, op_margin_note=mnote,
                  pretax_margin=m, pretax_margin_note=mnote, credit_cost=r2(v["provision"][2] / revy * 100), sales_growth=r1(pct(revy0, revy)),
                  tax_rate=round(v["tax"][2] / v["pretax"][2], 4),
                  tax_note=f"{lab} applicable income taxes ${v['tax'][2]:,.0f}M on pre-tax ${v['pretax'][2]:,.0f}M", rows=[st[x][0] for x in st])
        pv = {2006: None, 2007: V[0], 2008: V[1]}[fy]
        if pv:
            y0 = str(fy - 1)
            assert pv["eps_normalized"][y0] == v["eps"][3], (q, "the year before's EPS is revised: encode 'restates'")
            if abs(pv["revenue_usd_b"][y0] - revy0 / 1000) > 1e-9:         # the year before's revenue on the release's basis (the JPM field)
                fa["restates_revenue"] = {y0: round(revy0 / 1000, 3)}
                fa["restates_revenue_note"] = (f"FY{y0[2:]} revenue ${revy0 / 1000:.3f}B as the {q} release prints it (the FY{y0} 10-K's "
                                               f"${pv['revenue_usd_b'][y0]:.3f}B, reclassified)")
        p["fy_actual"] = fa
    prints.append(p)

# ── Q3 2007 restated by the 10-Q/A of 2007-11-21 ('restated'): $115 million more expense for Visa's settlement with American Express ──
p37 = [p for p in prints if p["quarter"] == "Q3 2007"][0]
qa = statement(FQA, 4)
w = {m: x[1] for m, x in qa.items()}
raw37 = dict(p37["raw"], expense_m=w["expense"][0], pretax_m=w["pretax"][0])
assert w["nii"][0] + w["nonint"][0] == raw37["revenue_m"] and w["provision"][0] == raw37["provision_m"] and w["shares"][0] == p37["diluted_shares_m"]
assert w["expense"][0] - p37["raw"]["expense_m"] == 115
QV = quote(FQA, "the Company has restated its earnings for the quarter ended September 30, 2007, to record a $115 million charge for its "
                "proportionate share of the settlement.")
rs = dict(published=SRC[S["QA"]]["published"], source=S["QA"], raw=raw37, **der(raw37), eps_q=w["eps"][0], rows=[x[0] for x in qa.values()])
n37 = notes({**p37, **rs})
rs.update(eps_note=n37["eps_note"] + " (the 10-Q/A, restating the release's $0.67)", shares_note=n37["shares_note"],
          note=f"restated by the 10-Q/A of 2007-11-21: '{QV}' No filing prints an EPS without the charge for the restated quarter, so EPS stays GAAP")
p37["restated"] = [rs]
# the 10-Ks' quarterly tables print each quarter's EPS as the last filing before them did (checked)
for k, want in (("K07", [.63, .65, .62, .53]), ("K08", [.62, .53, .32, .15])):
    r_, v_ = rrow(F[k], "Diluted earnings per common share |", ncells=8)
    assert v_[:4] == want == [p.get("restated", [p])[-1]["eps_q"] for p in prints if p["fy"] == FY[k]], (k, v_)

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D1 = quote(FREL["Q4 2006"], "In December of 2006, the Company announced a 21 percent increase in its quarterly dividend to common shareholders, "
                            "increasing the dividend from $.33 per common share to $.40 per common share.")
D2 = quote(FREL["Q4 2007"], "in December, the Board of Directors approved a 6.25 percent increase in the dividend rate on our common stock")
D2r, d2v = rrow(FREL["Q4 2007"], "Dividends declared per common share |", ncells=4)
assert d2v[0] == .425
D3 = quote(FDIV, "has declared a quarterly dividend of $0.05 per common share, a reduction of $0.375, or 88.2 percent, from the $0.425 dividend "
                 "per common share paid in the same quarter of 2008.")
dividends = [dict(published=SRC[S["Q4 2006"]]["published"], quarterly=0.40, source=S["Q4 2006"], note=f"$0.40 a quarter: '{D1}' (Q4 2006 release)"),
             dict(published=SRC[S["Q4 2007"]]["published"], quarterly=0.425, source=S["Q4 2007"],
                  note=f"$0.425 a quarter: '{D2}' (Q4 2007 release, whose statement of income shows .425 declared)"),
             dict(published=SRC[S["DIV09"]]["published"], quarterly=0.05, source=S["DIV09"],
                  note=f"$0.05 a quarter: 'The board of directors of U.S. Bancorp (NYSE: USB) {D3}' (8-K of 2009-03-04)")]
quote(FDIV, "The board of directors of U.S. Bancorp (NYSE: USB) " + D3)

# ── the priced share: Yahoo's closes against every price table the annual reports print (asserted) ─────────────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof = 0
for k in ("K02", "K03", "K04", "K05", "K06", "K07", "K08"):
    ip = first(F[k], r"^Sales Price \| Sales Price$")
    for j, name in enumerate(("First", "Second", "Third", "Fourth")):
        r, c = rrow(F[k], f"{name} quarter |", ip, ip + 8, ncells=8)
        for y, (hi, lo, cl) in ((FY[k], c[0:3]), (FY[k] - 1, c[4:7])):
            ds = sorted(d for d in PX if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == j)
            got = (max(PX[d][0] for d in ds), min(PX[d][1] for d in ds), PX[ds[-1]][2])
            assert all(abs(a - b) <= 0.011 for a, b in zip(got, (hi, lo, cl))), (k, y, name, got, (hi, lo, cl))
            proof += 3
r = [x for x in lines(F["K01"]) if x.startswith("Closing price -- December 31")][0]
CHECK.setdefault(F["K01"], []).append(r)
assert [num(x) for x in r.split()[-2:]] == [20.93, 23.25] == [round(PX["2001-12-31"][2], 2), round(PX["2000-12-29"][2], 2)]
FFS = os.path.join(SP, "firstar", "tenk", "0000950124-01-000128", "EX-13__c59132aex13.txt")
if os.path.exists(FFS):                     # Firstar Corporation's FY1999 10-K/A (five years, on the post-1999-split basis)
    r = [x for x in lines(FFS) if x.startswith("Closing Price @ 12/31 (a)")][0]
    CHECK.setdefault(FFS, []).append(r)
    last = [max(d for d in PX if d[:4] == str(y)) for y in range(1995, 2000)]
    assert all(abs(PX[d][2] - num(x)) <= 0.011 for d, x in zip(last, r.split()[-5:])), (r, last)
    proof += 5
proof += 2

facts = dict(
    _doc=("Point-in-time fact sheet for USB retrospectives (retro/build_usb.py), generated by retro/generators/usb/gen_usb.py from U.S. "
          "Bancorp's own filings: every raw figure is read from the row it appears in (kept in 'rows'), checked against its filing, and "
          "every growth rate, margin, gap and rule-T value is computed from those figures. Every value carries a source with its "
          "publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close is dated the next trading day). "
          "Decisions: retro/README.md, 'USB'."),
    ticker="USB", sources=SRC, history_vintages=V, prints=prints, guides=[], dividends=dividends, events=[], company_names=[],
    splits=[], listings=[], distributions=[], rule_t=rule_t,
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F["K06"], "Year Ended December 31"), source=S["K06"]),
    price_basis=("Yahoo's USB series is Star Banc Corporation's stock to its acquisition of Firstar in November 1998, Firstar Corporation's to "
                 "the merger of 2001-02-27 (one Firstar share for one U.S. Bancorp share) and U.S. Bancorp's (NYSE: USB) since; the former "
                 "U.S. Bancorp's share is not in it. Its splits (1997-01-16, 1999-04-16) precede every per-share figure used (the filings "
                 "of 2002 on), so the closes and the EPS are on one basis and every close from 1999-04-16 on is the price as traded. "
                 f"{proof} printed prices (the quarterly high, low and close of 2001-2008, the year-end closes of 1995-2001) match it within a cent."))
out = A.out or os.path.join(REPO, "retro", "facts", "USB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_usb.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates_revenue"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
