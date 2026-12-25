#!/usr/bin/env python3
"""Generate retro/facts/BNY.json (2008-2009) from The Bank of New York Mellon Corporation's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is asserted present
in its own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are
read. Two registrants: The Bank of New York Company, Inc. (CIK 9626, to the merger of 2007-07-01) and The Bank of New York Mellon
Corporation (CIK 1390777, since). Run:

    edgar.py index 1390777 <dir>/bny
    edgar.py fetch 1390777 <dir>/bny --from 2007-07-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-K
    edgar.py index 9626 <dir>/bnyold
    edgar.py fetch 9626 <dir>/bnyold --from 1999-01-01 --to 2007-06-30 --forms 10-K

    python3 -I retro/generators/bny/gen_bny.py --filings <dir> [--out retro/facts/BNY.json] [--checklist <dir>/checklist_bny.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bny.json

The annual reports of FY1998-FY2001 are text documents (label, then the numbers in the printed order); the later filings are HTML, read
from html2rows.py's rows ("label | cell | cell"). Later ranges extend this script or a sibling (gen_bny_1013.py) appending to the sheet.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/bny -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding bny/ and bnyold/ as edgar.py wrote them; keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/BNY.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_bny.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = {"bny": 1390777, "bnyold": 9626}
FILINGS = {r[3]: (reg, r) for reg in CIK for r in json.load(open(os.path.join(SP, reg, "allrows.json")))}
chart = retro_tool.chart("BNY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK = {}          # verbatim checklist: file -> strings
TEXT = {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix, suffix=".rows.txt"):
    reg = FILINGS[acc][0]
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, reg, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
            hits = [x for x in hits if suffix or not x.endswith(".rows.txt")]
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


NUM = r"\(?-?\$? ?\(?(?:\d[\d,]*\.?\d*|\.\d+)\)?"


def numbers(rest):
    """The numbers of a row after its label: pipe cells or text columns; dashes are zero, footnote marks and percent signs are dropped."""
    out = []
    toks = rest.split("|") if "|" in rest else re.split(r"\s+", re.sub(r"\$\s+", "$", rest))
    for t in toks:
        t = t.strip().replace("$", "").replace("*", "").replace(" ", "").rstrip("%")
        if t in ("—", "-", "–", "--"):
            out.append(0.0)
        elif re.fullmatch(r"\(?(\d[\d,]*\.?\d*|\.\d+)\)?", t):
            v = float(t.strip("()").replace(",", ""))
            out.append(-v if t.startswith("(") else v)
    return out


def row(path, label, n, start=0, stop=None, exact=True, occ=0):
    """The first line in [start, stop) that starts with `label` (a regex) followed by exactly `n` numbers (at least, if not exact):
    (row, first n values). `occ` picks a later one."""
    L = lines(path)
    rx = re.compile(r"(?:%s)(?=\s|\||\$|$|\*)" % label, re.I)
    seen = 0
    for i in range(start, len(L) if stop is None else stop):
        m = rx.match(L[i])
        if not m:
            continue
        v = numbers(L[i][m.end():])
        if (len(v) == n) if exact else (len(v) >= n):
            if seen == occ:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v[:n]
            seen += 1
    raise AssertionError((path, label, n, start, stop))


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc][1]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert d <= CUT, acc
    if t.strftime("%H:%M:%S") == "00:00:00":                            # EDGAR gives the date only
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return min(x for x in TDAYS if x >= d), f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


SRC = {}


def source(i, acc, path, title, supports):
    p, filed = published(acc)
    fn = re.sub(r"\.rows\.txt$", ".htm", os.path.basename(path).split("__", 1)[1])
    base = f"https://www.sec.gov/Archives/edgar/data/{CIK[FILINGS[acc][0]]}/{acc.replace('-', '')}/"
    url = base + fn if "." in fn else base + acc + ".txt"               # an unnamed document: the full submission
    SRC[f"BNY{i}"] = dict(published=p, filed=filed, title=title, url=url, supports=supports)
    return f"BNY{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100

# ── filings ─────────────────────────────────────────────────────────────────────
K = {1998: ("0000009626-99-000010", "EX-13__", ""), 1999: ("0000009626-00-000016", "EX-13__", ""),
     2000: ("0000009626-01-000009", "EX-13__", ".txt"), 2001: ("0000009626-02-000017", "EX-13__", ".txt"),
     2002: ("0000950130-03-002085", "10-K__", ".rows.txt"), 2003: ("0001193125-04-037461", "10-K__", ".rows.txt"),
     2004: ("0001193125-05-039401", "10-K__", ".rows.txt"), 2005: ("0001193125-06-041777", "10-K__", ".rows.txt"),
     2006: ("0001193125-07-038124", "10-K__", ".rows.txt"), 2007: ("0001193125-08-041952", "EX-13.1__", ".rows.txt"),
     2008: ("0001193125-09-041050", "EX-13.1__", ".rows.txt")}


def kdoc(y):
    acc, pre, suf = K[y]
    if suf == ".txt":
        d = os.path.join(SP, FILINGS[acc][0], "tenk", acc)
        return os.path.join(d, [x for x in os.listdir(d) if x.startswith(pre) and x.endswith(".txt") and not x.endswith(".rows.txt")][0])
    return doc(acc, pre, suf)


F = {y: kdoc(y) for y in K}
F10K = {2006: F[2006], 2007: doc(K[2007][0], "10-K__"), 2008: doc(K[2008][0], "10-K__")}
REL = {"Q2 2007": "0001193125-07-158975", "Q3 2007": "0001193125-07-221980", "Q4 2007": "0001193125-08-008571",
       "Q1 2008": "0001193125-08-084561", "Q2 2008": "0001193125-08-153577", "Q3 2008": "0001193125-08-212265",
       "Q4 2008": "0001193125-09-008985", "Q1 2009": "0001193125-09-084549", "Q2 2009": "0001193125-09-154020",
       "Q3 2009": "0001193125-09-211113"}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
TENQ = {"Q2 2007": "0001193125-07-175390", "Q3 2007": "0001193125-07-241880", "Q1 2008": "0001193125-08-109227",
        "Q2 2008": "0001193125-08-171298", "Q3 2008": "0001193125-08-229568", "Q1 2009": "0001193125-09-105511",
        "Q2 2009": "0001193125-09-169196", "Q3 2009": "0001193125-09-227567"}
CAP = {"tarp": ("0001193125-08-212364", "8-K__"), "issue": ("0001193125-08-220414", "8-K__"), "offer": ("0000950123-09-008628", "8-K__"),
       "approve": ("0001193125-09-128038", "8-K__"), "repay": ("0001193125-09-135757", "8-K__"), "warrant": ("0001193125-09-167140", "8-K__")}
FCAP = {k: doc(a, p) for k, (a, p) in CAP.items()}

S = {}
BK, BNYM = "The Bank of New York Company, Inc.", "The Bank of New York Mellon Corporation"
for i, y in enumerate(range(1998, 2006), start=1):
    S[y] = source(i, K[y][0], F[y], f"{BK} FY{y} 10-K (annual report)",
                  f"the statement of income (securities servicing fees, diluted shares, {y - 2}-{y})"
                  + (f", the selected financial data ({y - 4}-{y})" if y >= 2000 else "")
                  + (f", assets under custody (1997-{y})" if y == 1999 else f", assets under custody (1998-{y})" if y == 2000 else
                     f", assets under custody ({y - 4}-{y})" if y >= 2003 else "") + ": rule T and the history's older years")
S[2006] = source(9, K[2006][0], F[2006], f"{BK} FY2006 10-K (annual report)",
                 "the selected financial data (2002-2006), the statement of income, assets under custody: the FY06 history vintage; the "
                 "2002-2006 rule-T changes; the risk factors, the listing")
QS = "statement of income, assets under custody and administration, Tier 1 ratio and diluted EPS"
for i, q in enumerate(("Q2 2007", "Q3 2007", "Q4 2007"), start=10):
    S[q] = source(i, REL[q], FREL[q], f"{BNYM} {q} earnings release (8-K exhibit 99.1)",
                  f"{q} {QS}" + ("; the merger's exchange ratio; the dividend of 24 cents" if q == "Q2 2007" else
                                 "; FY2007 actuals" if q == "Q4 2007" else ""))
S[2007] = source(13, K[2007][0], F[2007], f"{BNYM} FY2007 10-K (annual report, exhibit 13.1)",
                 "the financial summary (2003-2007), the statement of income: the FY07 history vintage; the price table; with the 10-K's "
                 "risk factors and listing")
for i, q in enumerate(("Q1 2008", "Q2 2008", "Q3 2008"), start=14):
    S[q] = source(i, REL[q], FREL[q], f"{BNYM} {q} earnings release (8-K exhibit 99.1)", f"{q} {QS}")
S["tarp"] = source(17, CAP["tarp"][0], FCAP["tarp"], f"{BNYM} 8-K (Item 8.01): participation in the Treasury's capital program",
                   "the agreement to sell $3 billion of preferred stock and warrants to the U.S. Treasury")
S["issue"] = source(18, CAP["issue"][0], FCAP["issue"], f"{BNYM} 8-K (Item 3.02): preferred stock and warrant sold to the U.S. Treasury",
                    "3,000,000 preferred shares and a warrant for 14,516,129 common shares at $31.00")
S["Q4 2008"] = source(19, REL["Q4 2008"], FREL["Q4 2008"], f"{BNYM} Q4 2008 earnings release (8-K exhibit 99.1)", f"Q4 2008 {QS}; FY2008 actuals")
S[2008] = source(20, K[2008][0], F[2008], f"{BNYM} FY2008 10-K (annual report, exhibit 13.1)",
                 "the financial summary (2004-2008), the statement of income: the FY08 history vintage; the price table; with the 10-K's "
                 "risk factors and listing")
S["Q1 2009"] = source(21, REL["Q1 2009"], FREL["Q1 2009"], f"{BNYM} Q1 2009 earnings release (8-K exhibit 99.1)",
                      f"Q1 2009 {QS}; the dividend reduced to 9 cents")
S["offer"] = source(22, CAP["offer"][0], FCAP["offer"], f"{BNYM} 8-K (Item 8.01): pricing of a common stock offering", "42,000,000 shares at $28.75")
S["approve"] = source(23, CAP["approve"][0], FCAP["approve"], f"{BNYM} 8-K (Item 8.01): approval to repurchase the Treasury's preferred stock",
                      "approval to repurchase all 3,000,000 Series B shares")
S["repay"] = source(24, CAP["repay"][0], FCAP["repay"], f"{BNYM} 8-K (Items 5.03 and 8.01): the Treasury's preferred stock repurchased",
                    "the repurchase of the Series B preferred stock on June 17, 2009")
S["Q2 2009"] = source(25, REL["Q2 2009"], FREL["Q2 2009"], f"{BNYM} Q2 2009 earnings release (8-K exhibit 99.1)", f"Q2 2009 {QS}")
S["warrant"] = source(26, CAP["warrant"][0], FCAP["warrant"], f"{BNYM} 8-K (Item 8.01): the Treasury's warrant repurchased", "the warrant repurchased for $136 million")
S["Q3 2009"] = source(27, REL["Q3 2009"], FREL["Q3 2009"], f"{BNYM} Q3 2009 earnings release (8-K exhibit 99.1)", f"Q3 2009 {QS}")
SN = lambda s: int(s[3:])
PUB = {y: SRC[S[y]]["published"] for y in K}

# ── the exchange ratio: one Bank of New York share became 0.9434 of a share of the merged company on 2007-07-01 ────────────────
RATIO = 0.9434
QR = quote(FREL["Q2 2007"], "The Bank of New York shareholders received .9434 shares of The Bank of New York Mellon common stock for each share of "
                            "The Bank of New York common stock outstanding on the closing date of the merger.")

# ── annual tables ─────────────────────────────────────────────────────────────────
SEL, STM = {}, {}
for y in range(2000, 2009):                                   # the five-year selected data
    f, ys = F[y], list(range(y, y - 5, -1))
    d = {}
    if y <= 2006:
        a = first(f, r"^Net Interest Income.*(\d.*){5}")
        spec = {"nii": "Net Interest Income", "nonint": "Noninterest Income", "provision": "Provision for Credit Losses",
                "expense": "Noninterest Expense"}
        for m, lab in spec.items():
            d[m] = row(f, lab, 5, a, a + 30)
        if y == 2006:
            j = first(f, r"^Diluted EPS:$", a)
            d["eps"] = row(f, "Income from Continuing Operations", 5, j, j + 3)
            d["pretax"] = row(f, "Income from Continuing Operations Before Income Taxes", 5, a, a + 20)
        else:
            d["eps"] = row(f, r"Diluted Earnings", 5, a, a + 40)
        if y >= 2003:
            d["auc"] = row(f, "Total Assets Under Custody", 5, a, a + 60)
        d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
        d["revenue"] = ([d["nii"][0], d["nonint"][0]], {z: d["nii"][1][z] + d["nonint"][1][z] for z in ys})
        d["expense"] = ([d["expense"][0]], d["expense"][1])
    else:
        a = first(f, r"^Fee and other revenue \|(.*\d){5}")
        ex = [row(f, r"Merger and integration (\(“M&I”\) )?expenses?", 5, a, a + 12),
              row(f, r"Noninterest expense excluding (merger and integration expense|M&I and restructuring charge)", 5, a, a + 12)]
        if y == 2008:
            ex.append(row(f, "Restructuring charge", 5, a, a + 12))
        for m, lab in {"nonint": "Fee and other revenue", "nii": "Net interest revenue", "rev": "Total revenue", "provision":
                       "Provision for credit losses", "pretax": "Income from continuing operations before income taxes", "tax": "Income taxes",
                       "eps": r"Income from continuing operations(?= \|)",
                       "eps_exmi": r"Income from continuing operations excluding (merger and integration expense|M&I expenses \(c\))"}.items():
            j = first(f, r"^Per common share – diluted", a) if m.startswith("eps") else a
            d[m] = row(f, lab, 5, j, j + (8 if m.startswith("eps") else 14))
        d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
        d["revenue"] = ([d["rev"][0]], d["rev"][1])
        d["expense"] = ([r for r, _ in ex], {z: sum(v[k] for _, v in ex) for k, z in enumerate(ys)})
        assert all(abs(d["nii"][1][z] + d["nonint"][1][z] - d["rev"][1][z]) <= 1 for z in ys), y
    if "pretax" not in d:                                       # income before income taxes, by the statement's own identity
        d["pretax"] = ([d["provision"][0]], {})
    ident = {z: d["revenue"][1][z] - d["provision"][1][z] - d["expense"][1][z] for z in ys}
    for z, v in d["pretax"][1].items():
        assert abs(v - ident[z]) <= 1, (y, z, v, ident[z])
    d["pretax"] = (d["pretax"][0], {z: d["pretax"][1].get(z, ident[z]) for z in ys})
    SEL[y] = d
for y in range(1998, 2009):                                   # the three-year statement of income: fees, pre-tax income, taxes, shares
    f, ys = F[y], [y, y - 1, y - 2]
    if y <= 2006:
        n = {2005: 5, 2006: 5}.get(y, 3)                        # two percent columns follow the three years from the FY2005 10-K
        a = [i for i, x in enumerate(lines(f)) if re.match(r"(CONSOLIDATED STATEMENTS? OF INCOME)$", x, re.I)
             and any(re.match(r"Diluted Shares", z, re.I) for z in lines(f)[i:i + 90])][-1]
        d = {"fees": row(f, r"Securities Servicing Fees" if y == 2006 else "Securities", n, a, a + 60),
             "pretax": row(f, "Income from Continuing Operations before Income Taxes" if y == 2006 else "Income Before Income Taxes", n if y != 2006 else 5, a, a + 80),
             "tax": row(f, "Income Taxes", n, a, a + 80), "shares": row(f, r"Diluted Shares( Outstanding)?", n, a, a + 90)}
        if y == 2006:
            d["am"] = row(f, "Private Banking and Asset Management Fees", 5, a, a + 60)
    else:
        a = lines(f).index("CONSOLIDATED INCOME STATEMENT")
        d = {"fees": row(f, "Total securities servicing fees", 3, a, a + 20), "am": row(f, "Asset and wealth management fees", 3, a, a + 20),
             "pretax": row(f, "Income from continuing operations before income taxes", 3, a, a + 60),
             "tax": row(f, "Provision for income taxes", 3, a, a + 60), "expense": row(f, "Total noninterest expense", 3, a, a + 60),
             "shares": row(f, "Diluted", 3, a, a + 100)}
        assert all(abs(d["expense"][1][k] - SEL[y]["expense"][1][z]) <= 1 for k, z in enumerate(ys)), y
    d = {m: (r, dict(zip(ys, v[:3]))) for m, (r, v) in d.items()}
    if y >= 2007:
        d["shares"] = (d["shares"][0], {z: v / 1000 for z, v in d["shares"][1].items()})       # thousands -> millions
    if y in SEL:
        assert all(abs(d["pretax"][1][z] - SEL[y]["pretax"][1][z]) <= 1 for z in ys), (y, d["pretax"], SEL[y]["pretax"][1])
    STM[y] = d
AUC = {y: (SEL[y]["auc"][0], SEL[y]["auc"][1]) for y in range(2003, 2007)}
AUC[1999] = (quote(F[1999], "custody reaching $6.3 trillion in 1999 up from $5.1 trillion in 1998 and $3.9 trillion in 1997."), {1999: 6.3, 1998: 5.1, 1997: 3.9})
AUC[2000] = (quote(F[2000], "resulted in assets under custody reaching $7.0 trillion in 2000, up from $6.3 trillion in 1999 and $5.1 trillion in 1998."),
             {2000: 7.0, 1999: 6.3, 1998: 5.1})


def latest(tab, years, by):
    """The latest 10-K published by `by` whose table `tab` reports every one of `years`."""
    for y in sorted(tab, reverse=True):
        if PUB[y] <= by and all(z in tab[y] for z in years):
            return y
    raise AssertionError((years, by))


# ── rule T over the decade of the FY2006 10-K (1997-2006), each change from the latest 10-K published by 2008-01-04 reporting both years ──
RT_BY = "2008-01-04"
RULE_T_KEYS = {"revenue": (1, False), "custody": (1, False), "expense_gap": (1, True), "fee": (1, False), "pretax_margin": (10, False)}
MEAS = {"revenue": "revenue growth, % (net interest income plus noninterest income, the selected financial data)",
        "custody": "growth of year-end assets under custody, % (trillions of dollars to one decimal, as printed)",
        "expense_gap": "growth of noninterest expense less revenue growth, pp",
        "fee": "growth of securities servicing fees, % (the statement of income)",
        "pretax_margin": "change in the pre-tax margin (income before income taxes over revenue), bp"}
YS = {k: {y: SEL[y]["revenue"][1] for y in SEL} for k in ("revenue", "expense_gap", "pretax_margin")}
YS["custody"] = {y: AUC[y][1] for y in AUC}
YS["fee"] = {y: STM[y]["fees"][1] for y in STM}
rule_t = {}
for key, (unit, lower) in RULE_T_KEYS.items():
    vals, raw = {}, {}
    for y in range(1998 if key == "custody" else 1997, 2007):  # the first figure of assets under custody is 1997's
        k = latest(YS[key], [y - 1, y], RT_BY)
        two = lambda tab, m: [tab[k][m][1][z] for z in (y - 1, y)]
        if key == "custody":
            v_ = [AUC[k][1][z] for z in (y - 1, y)]
            raw[str(y)], v = dict(source=S[k], custody_t=v_, rows=[AUC[k][0]]), round(pct(*v_) + 0.0, 2)
        elif key == "fee":
            v_ = two(STM, "fees")
            raw[str(y)], v = dict(source=S[k], fees_m=v_, rows=[STM[k]["fees"][0]]), round(pct(*v_) + 0.0, 2)
        else:
            rev, base = two(SEL, "revenue"), list(SEL[k]["revenue"][0])
            if key == "revenue":
                raw[str(y)], v = dict(source=S[k], revenue_m=rev, rows=base), round(pct(*rev) + 0.0, 2)
            elif key == "expense_gap":
                e_ = two(SEL, "expense")
                raw[str(y)], v = dict(source=S[k], expense_m=e_, revenue_m=rev, rows=base + SEL[k]["expense"][0]), round(pct(*e_) - pct(*rev) + 0.0, 2)
            else:
                o_ = two(SEL, "pretax")
                rows_ = SEL[k]["pretax"][0]
                raw[str(y)] = dict(source=S[k], pretax_m=o_, revenue_m=rev, rows=base + (rows_ if isinstance(rows_, list) else [rows_]) + SEL[k]["expense"][0])
                v = round((o_[1] / rev[1] - o_[0] / rev[0]) * 10000 + 0.0, 1)
        vals[str(y)] = v
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    th = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))
    rule_t[key] = dict(measure=MEAS[key] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)",
                       unit=unit, lower_is_better=lower, values=vals, thresholds=th, raw=raw)

# ── EPS ───────────────────────────────────────────────────────────────────────────
# the company's figure excluding merger and integration costs alone where the latest filing that reports the year prints one (the ACN
# rule, the JPM reading): 2006 (FY2006 10-K), 2003 and 2006-2007 (FY2007 10-K), 2006-2008 (FY2008 10-K); every other year GAAP
R06, v06 = row(F[2006], r"Diluted Earnings Per Share Excluding Merger & Integration Costs andGain on Sale of Retail Business", 6)
assert v06[0] == 2.02 and v06[3] == 1.74
N99 = quote(F[2001], "a provision normalization of $75 million")
N01 = quote(F[2001], "special provision associated with the creation of an accelerated loan disposition program")
G99, v99 = row(F[2001], "Net Income", 5, first(F[2001], "^SELECTED FINANCIAL DATA - AS REPORTED"))
assert v99[2] == 1739
quote(F[2001], "The 1999 reported results reflect the $1,020 million gain on the sale of BNY Financial Corporation")

BUS = {2006: "The Bank of New York Company, Inc. (NYSE: BK) is a global leader in providing a comprehensive array of services that enable "
             "institutions and individuals to move and manage their financial assets in more than 100 markets worldwide.",
       2007: "The Bank of New York Mellon is a leading provider of financial services for institutions, corporations and high-net-worth "
             "individuals, providing superior asset and wealth management, asset servicing, issuer services, clearing and execution services, "
             "and treasury services",
       2008: None}
FEE = {2006: "The Company is dependent on fee-based business for a substantial majority of its revenue and the Company’s fee-based revenues "
             "could be adversely affected by a slowing in capital market activity, significant declines in market values or negative trends "
             "in savings rates or in individual investment preferences.",
       2007: "We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely "
             "affected by a slowing in capital market activity, significant declines in market values or negative trends in savings rates or "
             "in individual investment preferences."}
FEE[2008] = FEE[2007]
CMP = {2006: "Many businesses in which the Company operates are intensely competitive around the world.",
       2007: "Many businesses in which we operate are intensely competitive around the world."}
CMP[2008] = CMP[2007]
LST = {2006: "The NYSE symbol for the Company’s Common Stock is BK.",
       2007: "The Bank of New York Mellon’s common stock is traded on the New York Stock Exchange under the trading symbol BK.",
       2008: "The Bank of New York Mellon Corporation’s common stock is traded on the New York Stock Exchange under the trading symbol BK."}
for y in (2006, 2007, 2008):
    for x in (FEE[y], CMP[y], LST[y]):
        quote(F10K[y], x)
    if BUS[y]:
        quote(F[y], BUS[y])
    assert not re.search("cyclical", " ".join(lines(F10K[y]) + lines(F[y])), re.I), y
WHY = ("{bus}'{fee}' '{cmp}' (FY{y} 10-K, {who}): DURABLE, risk 2: the 10-K ties results to markets and names intense competition, a cycle and a "
       "competitive field, and nowhere uses the word cyclical of its business (the JPM, SCHW and USB reading); no theme in "
       "taxonomy_eras.json is live for a custody bank and asset manager on these dates (OFFSHORE is scoped to IT services), so the watch "
       "list is empty and these words stay here (the PEP obesity rule)")


def eps_of(z, by):
    """(EPS on the merged company's share, the 10-K, a note if it is the company's figure or a converted one)."""
    ks = latest({y: SEL[y]["eps"][1] for y in SEL}, [z], by)
    if ks >= 2007:
        e, g = SEL[ks]["eps_exmi"][1][z], SEL[ks]["eps"][1][z]
        return e, ks, (f"${e:.2f} excluding merger and integration expense (GAAP ${g:.2f})" if e != g else None)
    e, g = (2.02 if (ks, z) == (2006, 2006) else SEL[ks]["eps"][1][z]), SEL[ks]["eps"][1][z]
    return round(e / RATIO, 4), ks, (f"${e:.2f} as printed excluding merger and integration costs (GAAP ${g:.2f}), over {RATIO}" if e != g else
                                     f"${e:.2f} as printed, over {RATIO}")


def shares_of(z, by):
    ks = latest({y: STM[y]["shares"][1] for y in STM}, [z], by)
    s = STM[ks]["shares"][1][z]
    return (round(s, 3) if ks >= 2007 else round(s * RATIO, 3)), ks


def norm_text(y):
    y0 = y - 9
    t = "diluted EPS from continuing operations before extraordinary items, each year from the latest 10-K that reports it, on the merged company's share: "
    if y == 2006:
        t += (f"{BK}'s figures over the exchange ratio of {RATIO} ({S['Q2 2007']}); 1997-2001 include the retail business, discontinued from the "
              "FY2006 10-K, whose restatement starts with 2002; 2006 at the company's $2.02 excluding merger and integration costs (GAAP $1.93)")
    else:
        a = y - 4
        t += (f"{a}-{y} as the FY{y} 10-K prints them excluding merger and integration expense (GAAP " +
              ", ".join(f"{z} ${SEL[y]['eps'][1][z]:.2f}" for z in range(a, y + 1) if SEL[y]['eps'][1][z] != SEL[y]['eps_exmi'][1][z]) + ")"
              + ("; 2003 at $1.45 likewise from the FY2007 10-K (GAAP $1.36)" if y == 2008 else "")
              + f"; {y0}-2002 are {BK}'s figures over the exchange ratio of {RATIO}; {y0}-2001 include the retail business, discontinued from "
                "2002 on in the FY2006 10-K")
    t += ("; 1999 and 2001 GAAP: the company's normalized figures for them also adjust the provision for credit losses, a bank's recurring cost, "
          "so they do not remove one-off items alone; no year meets the AAPL FY2002 test or its mirror (1999's $1,020M gain before tax "
          "against $1,739M of net income)")
    if y == 2008:
        t += ("; FY08's support agreement, tax settlement and restructuring charges stay in, because this 10-K prints no EPS without them")
    return t


def vintage(y):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest 10-K that reports it."""
    by = PUB[y]
    eps, rev, sh, src, ssrc, exc = {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        e, ks, note = eps_of(z, by)
        eps[str(z)], src[str(z)] = e, S[ks]
        if note:
            exc[str(z)] = note
        rev[str(z)] = round(SEL[ks]["revenue"][1][z] / 1000, 4)
        sh[str(z)], k2 = shares_of(z, by)
        ssrc[str(z)] = S[k2]
    a, st = SEL[y], STM[y]
    revy, rev0, pt = a["revenue"][1][y], a["revenue"][1][y - 1], a["pretax"][1][y]
    margin = r2(pt / revy * 100)
    lab = f"FY{y % 100:02d}"
    am = "Private banking and asset management fees" if y == 2006 else "Asset and wealth management fees"
    comp = {"Securities servicing fees": st["fees"][1], am: st["am"][1], "Net interest revenue" if y > 2006 else "Net interest income": a["nii"][1]}
    oth = {z: a["revenue"][1][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    comp["Other fee revenue, securities gains and losses"] = oth
    groups = [[n, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y]))] for n, c in comp.items()]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income from continuing operations before income taxes ${pt:,.0f}M / revenue ${revy:,.0f}M"
    used = sorted(set(src.values()) | set(ssrc.values()), key=SN)
    v = dict(
        published=by, sources=[S[y]] + [s for s in used if s != S[y]], fy_label=lab, kind="DURABLE",
        why=WHY.format(bus=f"'{BUS[y]}' " if BUS[y] else "", fee=FEE[y], cmp=CMP[y], y=y,
                       who=("the last one of The Bank of New York Company, Inc., which merged with Mellon Financial Corporation on July 1, 2007"
                            if y == 2006 else "business description and risk factors")),
        eps_normalized=eps, eps_sources=src, eps_excluded={}, eps_first_excluded={}, eps_company=exc, revenue_usd_b=rev, revenue_sources=src,
        diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin,
        prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(st["tax"][1][y] / pt, 4), tax_note=f"{lab} income taxes ${st['tax'][1][y]:,.0f}M on pre-tax ${pt:,.0f}M",
        business_line="custody bank and asset manager: securities servicing, asset and wealth management, treasury services",
        groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=BNYM, exchange="NYSE", symbol="BK",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=[x for m in ("revenue", "expense") for x in a[m][0]] + [st[m][0] for m in ("fees", "am", "pretax", "tax", "shares")]
             + [a["eps"][0]] + ([a["eps_exmi"][0]] if y > 2006 else [R06]),
        normalization=norm_text(y))
    if y == 2006:
        v["ratio_source"] = S["Q2 2007"]
    return v


V = [vintage(2006), vintage(2007), vintage(2008)]
# the FY2007 10-K's own conversion of 2005 and 2006 is the ratio's, to the cent
assert [round(1.93 / RATIO, 2), round(2.02 / RATIO, 2), round(1.74 / RATIO, 2)] == [2.05, 2.14, 1.84]
row(F[2007], "Diluted – adjusted for exchange ratio – excluding merger and integration expense", 3, exact=False)

# ── prints: each release's own condensed statement of income (the quarter, the quarter before, the year-ago quarter[, year to date]) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"fees": r"Total securities servicing fees", "am": "Asset and wealth management fees", "nonint": "Total fee and other revenue",
        "nii": "Net interest revenue", "provision": "Provision for credit losses", "expense": "Total noninterest expense",
        "pretax": r"Income (\(loss\) )?from continuing operations before income taxes( and extraordinary \(loss\))?",
        "tax": r"Provision (\(benefit\) )?for income taxes"}


def statement(f, n):
    a = first(f, r"^(Condensed )?Consolidated Income Statement( \(a\))?$")
    d = {m: row(f, lab, n, a, a + 62) for m, lab in STMT.items()}
    j = first(f, r"^Diluted:", a)
    assert j < a + 100, f
    d["eps"] = row(f, r"Income (\(loss\) )?from continuing operations( before extraordinary \(loss\))?", n, j, j + 3)
    return d


def derived(r):
    """Growth rates, margins and gaps from the raw figures. A ratio needs a positive base (the RCL, MS and AIG rule): over negative
    revenue a margin has no value (None)."""
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    pm = lambda i, v: i / v * 100 if v > 0 else None
    m1, m0 = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_m_prior"], r["revenue_m_prior"])
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(g("revenue_m")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(g("expense_m") - g("revenue_m")),
                fee_pct=r1(g("fees_m")), pretax_margin=None if m1 is None else r2(m1), pretax_margin_bp=None if m1 is None else r1((m1 - m0) * 100))


OLDCO = "the year-ago quarter is The Bank of New York alone, so growth rates carry the merger with Mellon Financial Corporation, as published"
NOTES = {
    "Q2 2007": ("The Bank of New York alone, before the merger", []),
    "Q3 2007": (OLDCO + "; the release also prints pro forma combined growth, which no input uses",
                ["Excluding merger and integration expense ($218 million) and intangible amortization ($131 million), noninterest expense on a "
                 "pro forma combined basis increased 16% compared to the third quarter of 2006"]),
    "Q4 2007": (OLDCO, ["The results of continuing operations for the fourth quarter of 2007 include 10 cents per share for the CDO write-down."]),
    "Q1 2008": (OLDCO, []),
    "Q2 2008": (OLDCO, []),
    "Q3 2008": ("the first quarter against a year-ago quarter of the merged company", []),
    "Q4 2008": ("securities write-downs are in revenue, as published",
                ["$0.65 per share resulting from securities write-downs primarily due to credit market illiquidity",
                 "are expected to reduce earnings per share by approximately $0.16 per common share in 2009."]),
    "Q1 2009": ("securities losses are in revenue, as published", ["reflects our commitment to build capital"]),
    "Q2 2009": ("securities losses are in revenue, as published; the prior periods are as this release prints them, with a business in "
                "discontinued operations", []),
    "Q3 2009": ("the investment securities portfolio restructuring is in revenue, as published, and turns it negative: a pre-tax margin "
                "over negative revenue has no value (n/r, scored BASE), and revenue growth is below -100%; the $125-175 million is a component, not a guide",
                ["CONTINUING EPS OF $0.54 (excluding investment securities portfolio restructuring and M&I expenses)",
                 "is expected to benefit net interest revenue by $125-$175 million in 2010"]),
}


def notes(p):
    w = p["raw"]
    neg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    return dict(
        sales_note=(f"revenue (fee and other revenue plus net interest revenue) {neg(w['revenue_m'])} vs {neg(w['revenue_m_prior'])} a year earlier, "
                    f"{neg(w['revenue_prev_q_m'])} the quarter before"),
        custody_note=(f"assets under custody and administration ${w['custody_t']:.1f} trillion vs ${w['custody_t_prior']:.1f} trillion a year earlier; "
                      f"assets under management ${w['aum_b']:,.0f} billion; securities servicing fees ${w['fees_m']:,.0f}M vs ${w['fees_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS from continuing operations {usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP",
        shares_note=(f"provision for credit losses {neg(w['provision_m'])} vs {neg(w['provision_m_prior'])}; Tier 1 capital ratio {p['tier1']:.1f}%; diluted shares {p['diluted_shares_m']:,.0f}M; "
                     f"noninterest expense ${w['expense_m']:,.0f}M vs ${w['expense_m_prior']:,.0f}M"))


prints = []
for q, f in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(f, 3 if qn == 1 else 5)
    v = {m: st[m][1] for m in st}
    rev = [v["nonint"][j] + v["nii"][j] for j in range(len(v["nii"]))]
    for j in range(len(rev)):
        assert abs(rev[j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j)
    ih = first(f, r"^Financial Highlights")
    AUC_LAB = r"Assets under custody and administration ?(at period end )?\(in trillions\)"
    ra, va = row(f, AUC_LAB, 3, ih, ih + 60, exact=False)
    rm, vm = row(f, r"Assets under management (at period end )?\(in billions\)( \(d\))?", 3, ih, ih + 60, exact=False)
    rd, vd = row(f, r"Diluted( \(e\))?(?= \|)", 3, ih, ih + 60, exact=False)      # average diluted shares of the quarter, thousands
    assert vd[0] > 500000, (q, rd)
    it = [i for i, x in enumerate(lines(f)) if re.match(r"Tier (I|1) capital ratio", x)][0]
    rt = lines(f)[it]
    t1 = float(re.search(r"\| (\d+\.\d+)", rt).group(1))
    CHECK.setdefault(f, []).append(rt)
    raw = dict(revenue_m=rev[0], revenue_m_prior=rev[2], revenue_prev_q_m=rev[1], custody_t=va[0], custody_t_prior=va[2], aum_b=vm[0])
    for m, k in (("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k], raw[k + "_prior"] = v[m][0], v[m][2]
    if q in TENQ:                                               # the 10-Q's own rows match the release
        tq = doc(TENQ[q], "10-Q__")
        for m in ("fees", "expense", "pretax"):
            assert any(re.match(STMT[m], x, re.I) and numbers(x[re.match(STMT[m], x, re.I).end():])[:1] == [v[m][0]] for x in lines(tq)), (q, m, v[m][0])
    pub = SRC[S[q]]["published"]
    dl = re.search(r"(January|April|July|Oct(?:ober|\.)) (\d+), (200\d) (?:—|--)", " ".join(lines(f)[:25]))
    issued = f"{dl.group(1)[:3]} {dl.group(2)}"
    CHECK.setdefault(f, []).append(dl.group(0))
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=v["eps"][0], eps_q_prior=v["eps"][2], tier1=t1,
             diluted_shares_m=round(vd[0] / 1000, 3),
             rows=dict({m: st[m][0] for m in st}, custody=ra, aum=rm, tier1=rt, shares=rd), release=issued, period_end=f"{fy}-{PE[qn]}",
             release_time=f"dated {issued}, {fy + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(notes(p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        lab = f"FY{fy % 100:02d}"
        g_ = v["eps"][3]
        if fy == 2007:
            re_, ve = row(f, r"Excluding merger and integration expense and non-operating items detailed on page 11\(b\)", 5)
            adj, what = ve[3], "merger and integration expense and the non-operating items the release lists"
        else:
            j = first(f, r"^Continuing operations excluding M&I expenses, the restructuring charge, SILO/LILO/tax settlements and support agreement charges",
                      first(f, r"^EPS – GAAP to Non-GAAP"))
            re_, ve = row(f, r"Continuing operations excluding M&I expenses, the restructuring charge, SILO/LILO/tax settlements and support agreement charges", 4, j, j + 1)
            adj, what = ve[1], ("merger and integration expense, the restructuring charge, the tax settlements on structured leases and the "
                                "support agreement charges; securities write-downs stay in")
        assert {2007: 2.62, 2008: 2.38}[fy] == adj, adj
        m = r2(v["pretax"][3] / rev[3] * 100)
        mnote = f"{lab} income from continuing operations before income taxes ${v['pretax'][3]:,.0f}M / revenue ${rev[3]:,.0f}M ({q} release)"
        rs_, vs_ = row(f, r"Diluted(?= \|)", 5, ih, ih + 60)
        fa = dict(fy=fy, fy_label=lab, eps_normalized=adj, eps_gaap=g_, revenue_usd_b=round(rev[3] / 1000, 3), diluted_shares_m=round(vs_[3] / 1000, 3),
                  normalization_note=f"{lab} ${adj:.2f}, the {q} release's figure excluding {what} (GAAP ${g_:.2f})", op_margin=m, op_margin_note=mnote,
                  pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev[4], rev[3])), tax_rate=round(v["tax"][3] / v["pretax"][3], 4),
                  tax_note=f"{lab} income taxes ${v['tax'][3]:,.0f}M on pre-tax ${v['pretax'][3]:,.0f}M", rows=[re_, rs_])
        pv = {2007: V[0], 2008: V[1]}[fy]
        y0 = str(fy - 1)
        if abs(pv["revenue_usd_b"][y0] - rev[4] / 1000) > 1e-9:    # the year before's revenue on the release's basis (the JPM and USB field)
            fa["restates_revenue"] = {y0: round(rev[4] / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{y0[2:]} revenue ${rev[4] / 1000:.3f}B as the {q} release prints it (the FY{y0} 10-K's ${pv['revenue_usd_b'][y0]:.3f}B)")
        p["fy_actual"] = fa
    prints.append(p)
# the last release was filed twice: the version filed on 2009-11-06 with the 10-Q prints the same statement
F2 = doc("0001193125-09-226974", "EX-99.1__")
s1, s2 = statement(FREL["Q3 2009"], 5), statement(F2, 5)
assert {m: x[1] for m, x in s1.items()} == {m: x[1] for m, x in s2.items()}

# ── dividends and the government's capital (text) ─────────────────────────────────────────────────
D1 = quote(FREL["Q2 2007"], "On July 10, 2007, The Bank of New York Mellon declared a quarterly common stock dividend of 24 cents per share.")
D2 = quote(FREL["Q1 2009"], "on April 21, 2009, The Bank of New York Mellon Corporation declared a quarterly common stock dividend of 9 cents per common share.")
D3 = quote(FREL["Q1 2009"], "The decision to reduce the quarterly dividend from 24 cents reflects our commitment to build capital")
for q in ("Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008"):
    quote(FREL[q], "declared a quarterly common stock dividend of 24 cents per")
for q in ("Q2 2009", "Q3 2009"):
    quote(FREL[q], "declared a quarterly common stock dividend of 9 cents per common share.")
dividends = [dict(published=SRC[S["Q2 2007"]]["published"], quarterly=0.24, source=S["Q2 2007"], note=f"$0.24 a quarter: '{D1}' (Q2 2007 release)"),
             dict(published=SRC[S["Q1 2009"]]["published"], quarterly=0.09, source=S["Q1 2009"], note=f"$0.09 a quarter: '{D2}' '{D3}' (Q1 2009 release)")]
CQ = {"tarp": "The Company has agreed to issue and sell to the U.S. Treasury preferred stock and warrants to purchase shares of common stock of the "
              "Company in accordance with the terms of the Capital Purchase Program for an aggregate purchase price of $3 billion.",
      "issue": "for an aggregate purchase price of $3.0 billion in cash.",
      "offer": "announced the pricing of its underwritten public offering of 42,000,000 shares of its common stock ($0.01 par value) at a price of $28.75 per share.",
      "approve": "announcing that it has received approval from the United States Department of the Treasury (the “Treasury”) to repurchase all "
                 "3,000,000 shares of its Fixed Rate Cumulative Perpetual Preferred Stock, Series B",
      "repay": "On June 17, 2009, The Bank of New York Mellon Corporation (the “Company”) repurchased all 3,000,000 shares of its Fixed Rate "
               "Cumulative Perpetual Preferred Stock, Series B",
      "warrant": "the Registrant announced that it has repurchased for $136 million the warrant to purchase approximately 14.5 million shares of the "
                 "Registrant’s common stock that the Registrant had issued to the U.S. Treasury"}
CT = {"issue": "the U.S. Treasury bought 3,000,000 preferred shares and a ten-year warrant for 14,516,129 common shares at $31.00 "}
capital = []
for k in ("tarp", "issue", "offer", "approve", "repay", "warrant"):
    quote(FCAP[k], CQ[k])
    if k == "issue":
        quote(FCAP[k], "at an exercise price of $31.00 per share")
        quote(FCAP[k], "14,516,129")
    capital.append(dict(published=SRC[S[k]]["published"], source=S[k], text=CT.get(k, "") + f"'{CQ[k]}' (8-K, {SRC[S[k]]['published']})"))

# ── the priced share: Yahoo's series against the prices the annual reports print (asserted), each stretch on its own basis ─────────
QD = lambda y, n: [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == n - 1]
proof, odd = {"before": 0, "after": 0}, []
for y in range(1998, 2007):                                      # quarterly high and low of the closes, year-end closes: old shares
    f = F[y]
    a = first(f, r"^Stock Price$")
    rh, hi = row(f, "High", 8, a, a + 6)
    rl, lo = row(f, "Low", 8, a, a + 6)
    for j in range(8):
        yy, n = (y, 4 - j) if j < 4 else (y - 1, 8 - j)
        cl = [PX[d][2] * RATIO for d in QD(yy, n)]
        for got, want in ((max(cl), hi[j]), (min(cl), lo[j])):
            if abs(got - want) <= 0.02:
                proof["before"] += 1
            else:
                odd.append((f"FY{y} 10-K", yy, n, round(got, 2), want))
rc, ye = row(F[2001], "Market Value at Year-End", 5)
assert all(abs(PX[QD(z, 4)[-1]][2] * RATIO - w) <= 0.011 for z, w in zip(range(2001, 1996, -1), ye))
rc, ye2 = row(F[2004], "Market Value at Year-End", 5)
assert all(abs(PX[QD(z, 4)[-1]][2] * RATIO - w) <= 0.011 for z, w in zip(range(2004, 1999, -1), ye2))
proof["before"] += 8
for y in (2007, 2008):                                           # quarterly high, low and close, on the merged company's share throughout
    a = first(F[y], r"^Market price per share range")
    hi, lo, cl = (row(F[y], m, 8, a, a + 6)[1] for m in ("High", "Low", "Period end close"))
    for j in range(8):
        yy, n = (y, 4 - j) if j < 4 else (y - 1, 8 - j)
        ds = QD(yy, n)
        kh, kl = (0, 1) if yy == 2008 or (yy, n) >= (2007, 3) else (2, 2)      # before the merger the tables print the range of the closes
        for lab, got, want in (("high", max(PX[d][kh] for d in ds), hi[j]), ("low", min(PX[d][kl] for d in ds), lo[j]), ("close", PX[ds[-1]][2], cl[j])):
            if abs(got - want) <= 0.02:
                proof["after"] += 1
            else:
                odd.append((f"FY{y} 10-K", yy, n, lab, round(got, 2), want))

assert [x[:4] for x in odd] == [("FY2008 10-K", 2008, 3, "high")], odd      # 43.00 printed, 40.65 the highest trade Yahoo keeps

facts = dict(
    _doc=("Point-in-time fact sheet for BNY retrospectives (retro/build_bny.py), generated by retro/generators/bny/gen_bny.py from the filings of "
          "The Bank of New York Mellon Corporation and, to 2007-07-01, The Bank of New York Company, Inc.: every raw figure is read from the row it "
          "appears in (kept in 'rows'), checked against its filing, and every growth rate, margin, gap and rule-T value is computed from those "
          "figures. Every value carries a source with its publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close "
          "is dated the next trading day). Decisions: retro/README.md, 'BNY'."),
    ticker="BNY", sources=SRC, history_vintages=V, prints=prints, guides=[], dividends=dividends, capital=capital, events=[], company_names=[],
    splits=[], listings=[], distributions=[], rule_t=rule_t,
    exchange_ratio=dict(effective="2007-07-02", ratio=RATIO, source=S["Q2 2007"], quote=QR),
    fiscal_calendar=dict(rule="the calendar year", quote=quote(F[2006], "For the years endedDecember 31,"), source=S[2006]),
    price_basis=(f"Yahoo's BNY series is The Bank of New York Company's stock to 2007-06-29 and The Bank of New York Mellon Corporation's (NYSE: BK) since; "
                 f"its closes before 2007-07-02 are the traded price over {RATIO}, the merger's exchange ratio, so they and the EPS are on the merged "
                 f"company's share. {proof['before']} printed prices of 1997-2006 match it times {RATIO} and {proof['after']} of 2006-2008 match it as it stands, within two cents."))
out = A.out or os.path.join(REPO, "retro", "facts", "BNY.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_bny.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", proof, "not matched", odd)
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"], {y: r["source"] for y, r in v["raw"].items()})
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp",
          "eps_q", "eps_q_prior", "tier1", "release")), p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("diluted_shares_m"), p.get("fy_actual", {}).get("restates_revenue"))
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
