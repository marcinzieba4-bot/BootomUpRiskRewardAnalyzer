#!/usr/bin/env python3
"""Extend retro/facts/C.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_c.py, gen_c_1013.py and gen_c_1417.py: each figure from its own row by label (the row is kept),
every rate computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on
or before 2021-12-31 are read. Run (the downloads, CIK 831001):

    edgar.py index 831001 <dir>
    edgar.py fetch 831001 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/c/gen_c_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/C.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_c_1821.json

--facts-in is the 2008-2017 sheet gen_c_1417.py writes (default: retro/facts/C.json, which must then hold 2008-2017 only). A year no
2018-2021 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest filing that
reports it). Later ranges extend this with a sibling (gen_c_2226.py appending to the sheet this writes).

What is new in the range's filings, and how it is read (retro/README.md, "C 2018-2021"):
  - from Q3 2020 the converted rows carry empty cells holding a zero-width space; every row is read on its non-empty cells (`cl`),
    while the checklist keeps the row as converted, so verbatim.py checks it against the filing as it is;
  - the 8-K of 2018-04-09 (Item 2.02) furnishes a revised historical supplement that restates 2013-2017 revenues and expenses for the
    revenue recognition standard (net income unchanged, asserted): a vintage of its own (the MSFT recast rule; the C 2014 re-filing);
  - FY2017 and FY2018 are the company's figures excluding the one-time impact of Tax Reform (the ACN rule): FY2017 $5.33 (net income
    basis) in the Q4 2017 release, then $5.37 (from continuing operations) in the FY2017 and every later 10-K; FY2018 $6.65 (net
    income basis) in the Q4 2018 release, the only filing that prints it;
  - the FY2017 10-K restates Q4 2017's EPS (the final Tax Reform charge) and the FY2020 10-K Q4 2020's operating expenses (a $390
    million adjustment for operational losses related to legal matters): each quarter from the 10-K's date ('restated');
  - the 8-K of 2020-10-16 files the Q3 2020 earnings call transcript, whose "full year revenues that are roughly flat" is the FY2020
    revenue guide (0%, the 'flat is 0' rule), C's first 'guides' fact.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/C.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/C.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_c_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 831001
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("C")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "C.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2017 only"
f = copy.deepcopy(old)
ZW = "​"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc_like(acc, prefix, suffix=".rows.txt"):
    """The one document of a filing whose type starts with `prefix` ('EX-99.2' matches 'EX-99.2__x' and 'EX-99.2 BYLAWS__x': the
    filer agent reused earlier file names in 2021, so the type, not the name, identifies the document)."""
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.endswith(suffix) and (x.startswith(prefix + "__") or x.startswith(prefix + " "))]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def flat(path):
    """The filing's text with zero-width spaces dropped and whitespace collapsed (for searching sentences)."""
    return norm(" ".join(lines(path)).replace(ZW, ""))


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def merged(r):
    """A rows-format line with a figure split over two cells joined back ('(4 | )%' -> '(4)%', '12.9 | %*' -> '12.9%*')."""
    r = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", r)
    return re.sub(r"(\d)\s*\|\s*%", r"\1%", r)


def cl(r):
    """A row on its non-empty cells (a cell holding only a zero-width space is empty)."""
    return " | ".join(t for t in (x.strip().strip(ZW).strip() for x in merged(r).split("|")) if t)


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    t = re.sub(r"(\s*\(\d\))+$", "", t)                  # a footnote mark after a figure
    if t in ("—", "-", "–", "--"):
        return 0.0
    if not re.fullmatch(r"\(?-?\d*\.?\d+\)?", t):
        raise ValueError(tok)
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()"))
    return -v if neg else v


def cells(r):
    out = []
    for t in cl(r).split(" | ")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert START <= d <= CUT, acc
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}"
HTM = lambda path: os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
mm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ep = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── filings ─────────────────────────────────────────────────────────────────────────────────────────────
K = {"K17": "0000831001-18-000040", "K18": "0000831001-19-000027", "K19": "0000831001-20-000031", "K20": "0000831001-21-000042"}
FY = {"K17": 2017, "K18": 2018, "K19": 2019, "K20": 2020}
F = {k: doc_like(a, "10-K") for k, a in K.items()}
# the 8-K of 2018-04-09 (Item 2.02) furnishes a revised historical supplement restating 2013-2017 for the revenue recognition standard
# ("adoption of the Revenue Recognition accounting standard (ASU No. 2014-09)"): revenues and operating expenses change by the same
# amounts, net income does not (asserted), so it is a vintage of its own (the MSFT recast rule; the C 2014 re-filing encoding), read
# from its full-year columns (2013-2017)
R = {"K17S": ("0001104659-18-022998", 2017)}
FR = {"K17S": doc_like(R["K17S"][0], "EX-99.1")}
REL = {"Q4 2017": "0001104659-18-002278", "Q1 2018": "0001104659-18-023840", "Q2 2018": "0001104659-18-044969",
       "Q3 2018": "0001104659-18-061705", "Q4 2018": "0001104659-19-001687", "Q1 2019": "0001104659-19-021242",
       "Q2 2019": "0001558370-19-006093", "Q3 2019": "0001144204-19-048230", "Q4 2019": "0001104659-20-003642",
       "Q1 2020": "0001104659-20-046612", "Q2 2020": "0001104659-20-083277", "Q3 2020": "0001104659-20-114299",
       "Q4 2020": "0001104659-21-004454", "Q1 2021": "0001104659-21-050513", "Q2 2021": "0001104659-21-091913",
       "Q3 2021": "0001104659-21-126046"}
TENQ = {"Q1 2018": "0000831001-18-000046", "Q2 2018": "0000831001-18-000091", "Q3 2018": "0000831001-18-000131",
        "Q1 2019": "0000831001-19-000033", "Q2 2019": "0000831001-19-000073", "Q3 2019": "0000831001-19-000105",
        "Q1 2020": "0000831001-20-000044", "Q2 2020": "0000831001-20-000078", "Q3 2020": "0000831001-20-000110",
        "Q1 2021": "0000831001-21-000066", "Q2 2021": "0000831001-21-000126", "Q3 2021": "0000831001-21-000167"}
FSUP = {q: doc_like(a, "EX-99.2") for q, a in REL.items()}
FPR = {q: doc_like(a, "EX-99.1") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q") for q, a in TENQ.items()}
TRANS20 = "0001104659-20-115678"       # 8-K (Item 2.02) of 2020-10-16: the Q3 2020 earnings review and the call's transcript
COMP18 = "0001144204-18-009424"        # 8-K (Item 8.01) of 2018-02-16: 2017 incentive compensation, quoting the year ex Tax Reform
CCAR = {"CCAR18": "0001144204-18-036389", "CCAR19": "0001144204-19-032776", "CCAR20": "0001104659-20-078290"}
AUS21 = "0001104659-21-102151"         # 8-K (Item 8.01) of 2021-08-09: the agreement to sell the Australia consumer banking business
CONSENT20 = "0001104659-20-113933"     # 8-K (Item 8.01) of 2020-10-09: the Federal Reserve and OCC consent orders, a $400 million penalty
EXIT21 = "0001104659-21-129208"        # 8-K (Item 2.05) of 2021-10-25: the Korea consumer wind-down decided
EXIT21A = "0001104659-21-135337"       # 8-K/A (Item 2.05) of 2021-11-08: the wind-down's estimated charges

# ── sources, numbered in publication order from C81 ─────────────────────────────────────────────────────────
SRC, S, items = {}, {}, []
for q, a in REL.items():
    items.append((q, a, f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", HTM(FSUP[q]),
                  f"{q}: the statement of income, the balance sheet loans, the non-accrual loans and the Tier 1 ratio by quarter"
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Citigroup Inc. FY{y} 10-K", HTM(F[k]),
                  f"the five-year summary ({y - 4}-{y}), the EPS note's diluted shares ({y - 2}-{y}), the 2017 results excluding Tax "
                  f"Reform and the selected quarterly financial data: the FY{y % 100:02d} history vintage; the business, risk factor, "
                  "listing and theme sentences"))
items.append(("K17S", R["K17S"][0], "Citigroup Inc. 8-K (Item 2.02) of 2018-04-09: the revised 4Q17 historical quarterly financial data "
              "supplement", HTM(FR["K17S"]), "the full years 2013-2017 restated for the revenue recognition standard: the FY17 vintage "
              "as revised"))
items.append(("TRANS20", TRANS20, "Citigroup Inc. 8-K (Item 2.02) of 2020-10-16: the Q3 2020 earnings review and conference call transcript",
              HTM(doc_like(TRANS20, "EX-99.2")), "the full-year 2020 revenue outlook ('roughly flat')"))
for key, a in (("DIV18", TENQ["Q3 2018"]), ("DIV19", TENQ["Q3 2019"])):
    items.append((key, a, f"Citigroup Inc. {[q for q, x in TENQ.items() if x == a][0]} 10-Q", HTM(FTENQ[[q for q, x in TENQ.items() if x == a][0]]),
                  "the quarterly common stock dividends declared"))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[1:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"C{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]

# ── annual: the five-year summary, the revised supplement's full years and the EPS note ─────────────────────────────
YEARRX = re.compile(r"\b(19|20)\d\d\b")


def rrow(path, rx, start, stop, n, lastn=False):
    """The first line in [start, stop) whose non-empty cells match regex rx (at the start, case-insensitive) with n numbers in its
    first (or last) n cells; returns (row as converted, the n values)."""
    L = lines(path)
    for i in range(start, stop):
        c = cl(L[i])
        if re.match(rx, c, re.I):
            v = cells(L[i])
            v = v[-n:] if lastn else v[:n]
            if len(v) == n and None not in v:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v
    raise AssertionError((path, rx, start, stop))


SPEC = {"nii": r"net interest revenue \|", "nonint": r"non-interest revenue \|", "rev": r"revenues, net of interest expense \|",
        "opex": r"operating expenses \|", "prov": r"provisions( \(release\))? for credit losses and for benefits and claims \|",
        "pretax": r"income (\(loss\) )?from continuing operations before income taxes \|",
        "tax": r"income taxes( \(benefits\))?(\s*\(\d\))* \|"}


def summary(fp, y):
    """A five-year summary of selected financial data: measure -> (row, {year: value}). Headed "SUMMARY OF SELECTED FINANCIAL
    DATA—PAGE 1" (FY2017-FY2019) or "SUMMARY OF SELECTED FINANCIAL DATA" (FY2020)."""
    L = lines(fp)
    i0 = [i for i, x in enumerate(L) if re.match(r"SUMMARY OF SELECTED FINANCIAL DATA", x.upper())
          and any(len(YEARRX.findall(L[j])) >= 5 for j in range(i + 1, min(i + 4, len(L))))][0]
    ih = [j for j in range(i0 + 1, i0 + 4) if len(YEARRX.findall(L[j])) >= 5][0]
    ys = [int(m.group(0)) for m in YEARRX.finditer(L[ih])][:5]
    assert ys == list(range(y, y - 5, -1)), (fp, ys)
    out = {m: rrow(fp, rx, ih, ih + 15, 5) for m, rx in SPEC.items()}
    idl = [j for j in range(ih, ih + 60) if re.match(r"diluted( ?\(\d\))*:?$", cl(L[j]), re.I)][0]
    out["eps"] = rrow(fp, r"income (\(loss\) )?from continuing operations \|", idl, idl + 2, 5)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:            # the components add to the total, and the pre-tax line to its parts (checked)
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def sup_years(fp):
    """The revised supplement's full years 2013-2017: its financial summary (revenue, expenses, provisions, pre-tax, taxes, EPS, diluted
    shares) and statement of income (net interest revenue, non-interest revenues), each from the last five cells of its row, under a
    header whose last five year labels are 2013-2017 (asserted)."""
    L = lines(fp)
    ih = [i for i, x in enumerate(L) if cl(x).split(" | ")[-5:] == ["2013", "2014", "2015", "2016", "2017"]]
    assert ih, fp
    h0 = ih[0]
    spec = {"rev": r"Total Revenues, Net of Interest Expense \|", "opex": r"Total Operating Expenses \|",
            "prov": r"Provisions for Credit Losses and for Benefits and Claims \|",
            "pretax": r"Income from Continuing Operations before Income Taxes \|", "tax": r"Income Taxes \(Benefits\) \|"}
    out = {m: rrow(fp, rx, h0, h0 + 15, 5, lastn=True) for m, rx in spec.items()}
    idl = [j for j in range(h0, h0 + 30) if cl(L[j]).startswith("Diluted Earnings Per Share")][0]
    out["eps"] = rrow(fp, r"Income \(Loss\) from Continuing Operations \|", idl, idl + 2, 5, lastn=True)
    out["shares"] = rrow(fp, r"Average Diluted \|", idl, idl + 6, 5, lastn=True)
    ist = [i for i in ih if i > h0 + 15][0]          # the statement of income's full-year header
    out["nii"] = rrow(fp, r"Net interest revenue \|", ist, ist + 30, 5, lastn=True)
    out["nonint"] = rrow(fp, r"Total non-interest revenues \|", ist, ist + 30, 5, lastn=True)
    rv = rrow(fp, r"Total revenues, net of interest expense \|", ist, ist + 30, 5, lastn=True)
    ys = [2013, 2014, 2015, 2016, 2017]
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:
        assert rv[1][ys.index(z)] == res["rev"][1][z], z
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def eps_note_shares(fp, y):
    """The EPS note's adjusted weighted average diluted shares (three years)."""
    for x in lines(fp):
        if re.match(r"adjusted weighted(-| )average common shares outstanding( applicable to diluted EPS| ?\(\d\) \|| \|)", cl(x), re.I):
            v = cells(x)[:3]
            if None not in v and len(v) == 3 and all(z > 1000 for z in v):
                CHECK.setdefault(fp, []).append(x)
                return x, dict(zip([y, y - 1, y - 2], v))
    raise AssertionError((fp, "shares"))


ANN = {k: dict(summary=summary(F[k], FY[k]), shares=eps_note_shares(F[k], FY[k])) for k in K}
SUPY = sup_years(FR["K17S"])
ANN["K17S"] = dict(summary=SUPY, shares=(SUPY["shares"][0], {z: SUPY["shares"][1][z] for z in (2015, 2016, 2017)}))
PUBK = {k: PUB(k) for k in ANN}
# the revised supplement changes revenues and operating expenses by the same amounts and leaves pre-tax income, EPS and the diluted
# shares as the FY2017 10-K printed them (asserted)
for z in range(2013, 2018):
    a, b = ANN["K17S"]["summary"], ANN["K17"]["summary"]
    assert a["pretax"][1][z] == b["pretax"][1][z] and a["eps"][1][z] == b["eps"][1][z], z
    assert abs((a["rev"][1][z] - b["rev"][1][z]) - (a["opex"][1][z] - b["opex"][1][z])) < 1.5, z
    assert a["rev"][1][z] != b["rev"][1][z], z
for z in (2015, 2016, 2017):
    assert ANN["K17S"]["shares"][1][z] == ANN["K17"]["shares"][1][z], z
# every later 10-K prints 2014-2017 on the revised basis (asserted against the supplement)
for k in ("K18", "K19", "K20"):
    for z in ANN[k]["summary"]["rev"][1]:
        if z <= 2017:
            assert ANN[k]["summary"]["rev"][1][z] == SUPY["rev"][1][z], (k, z)
RRS = quote(doc_like(R["K17S"][0], "8-K"), "Citi’s consolidated net income reported in its 2017 Annual Report on Form 10-K remains unchanged "
                                            "for all periods presented as a result of the above changes and reclassifications.")
RRA = quote(doc_like(R["K17S"][0], "8-K"), "adoption of the Revenue Recognition accounting standard (ASU No. 2014-09), which as previously "
                                            "disclosed occurred on January 1, 2018")

# ── FY2017 and FY2018 at the company's figures excluding the one-time impact of Tax Reform (the ACN rule) ─────────────────────
# the FY2017-FY2020 10-Ks each print a table of "2017 adjusted results" with the year's diluted EPS from continuing operations
# excluding Tax Reform ($5.37; GAAP $(2.94)); the Q4 2017 release prints only the net income figure ($5.33; GAAP $(2.76)), and the
# Q4 2018 release the 2018 net income figure without its $94 million benefit ($6.65; GAAP $6.68), which no later filing prints
ADJ17 = {}
for k in K:
    L = lines(F[k])
    i = [j for j, x in enumerate(L) if re.match(r"Income (\(loss\) )?from continuing operations \| (6\.69 \| )?\(2\.94\) \| \(8\.31\) \| 5\.37 \|",
                                               cl(x))]
    assert len(i) == 1, (k, i)
    CHECK.setdefault(F[k], []).append(L[i[0]])
    ADJ17[k] = L[i[0]]
TR17 = {k: quote(F[k], s) for k, s in (
    ("K17", "The financial results in the table below disclose the as-reported GAAP results for 2017 and 2016, the impact of Tax Reform and "
            "the 2017 adjusted results excluding the impact of Tax Reform."),
    ("K18", "The table below discloses the as-reported GAAP results for 2018 and 2017, as well as the 2017 adjusted results excluding the "
            "one-time 2017 impact of Tax Reform."))}
A17R = quote(FPR["Q4 2017"], "Adjusted EPS | 1.28 | 1.42 | 1.14 | 5.33 | 4.72")
R17R = quote(FPR["Q4 2017"], "Reported EPS | (7.15) | 1.42 | 1.14 | (2.76) | 4.72")
W17 = quote(FPR["Q4 2017"], "The net loss of $18.3 billion, or $7.15 per share, included an estimated one-time, non-cash charge of $22 billion, "
                            "or $8.43 per share, recorded in the tax line within Corporate / Other, related to the enactment of the Tax Cuts "
                            "and Jobs Act (Tax Reform)")
A18R = quote(FPR["Q4 2018"], "Adjusted EPS | 1.61 | 1.73 | 1.28 | 6.65 | 5.33")
W18 = quote(FPR["Q4 2018"], "Fourth quarter 2018 included a one-time benefit of $94 million, or $0.03 per share, recorded in the tax line in "
                            "Corporate / Other, due to the finalization of the provisional component of the impact based on Citi’s analysis "
                            "as well as additional guidance received from the U.S. Treasury Department related to Tax Reform.")
# no later filing prints 2018 without the benefit (the FY2018 10-K's table "does not reflect any adjustment to 2018 results")
NOADJ18 = quote(F["K18"], "The table below does not reflect any adjustment to 2018 results.")
EPS_ADJ = {2017: 5.37, 2018: 6.65}
assert ANN["K17"]["summary"]["eps"][1][2017] == -2.94 and ANN["K18"]["summary"]["eps"][1][2018] == 6.69


def eps_override(k, z):
    """The company's figure excluding only one-offs for a year that has one, with its source and date (the vintage's own 10-K where
    it prints the figure, else the release that does)."""
    if z == 2017 and k in ("K17", "K17S", "K18", "K19", "K20"):
        wk = "K17" if k == "K17S" else k
        return 5.37, S[wk], PUBK[wk]
    if z == 2018 and k in ("K18", "K19", "K20"):
        return 6.65, S["Q4 2018"], PUB("Q4 2018")
    return None


# the business, risk factor, listing and theme sentences, each 10-K's own
DIVERS = {k: quote(F[k], "Citigroup is a global diversified financial services holding company whose businesses provide consumers, "
                         "corporations, governments and institutions with a broad, yet focused, range of financial products and services")
          for k in K}
ECON = {"K17": "Macroeconomic and Geopolitical Challenges and Uncertainties Globally Could Have a Negative Impact on Citi’s Businesses and "
               "Results of Operations.",
        "K18": "Macroeconomic and Geopolitical Challenges and Uncertainties Globally Could Have a Negative Impact on Citi’s Businesses and "
               "Results of Operations.",
        "K19": "Macroeconomic, Geopolitical and Other Challenges and Uncertainties Globally Could Have a Negative Impact on Citi’s "
               "Businesses and Results of Operations.",
        "K20": "Macroeconomic, Geopolitical and Other Challenges and Uncertainties Globally Could Have a Negative Impact on Citi’s "
               "Businesses and Results of Operations."}
LIST = {"K17": "which is listed on the NYSE under the ticker symbol “C”"}
for k in ("K18", "K19", "K20"):
    LIST[k] = "Citi’s common stock is listed on the NYSE under the ticker symbol “C”"
THEMEW = {}
for k in K:
    quote(F[k], ECON[k])
    quote(F[k], LIST[k])
    txt = flat(F[k])
    # each 10-K's only form of the word is the countercyclical capital buffer (asserted); the theme words counted
    uses = [m.group(0).lower() for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    assert uses and all(u == "countercyclical" for u in uses), (k, uses)
    THEMEW[k] = {w: len(re.findall(rx, txt, re.I)) for w, rx in (
        ("cloud", r"cloud"), ("e-commerce", r"e-commerce|ecommerce"), ("streaming", r"streaming|online video"),
        ("crypto", r"crypto|digital currenc|digital asset|blockchain|distributed ledger|bitcoin"),
        ("ev", r"electric vehicle|electric car|battery.electric"))}
assert THEMEW["K17"] == {"cloud": 2, "e-commerce": 0, "streaming": 0, "crypto": 0, "ev": 0}, THEMEW["K17"]
for k in ("K18", "K19", "K20"):
    assert THEMEW[k] == {"cloud": 3, "e-commerce": 0, "streaming": 0, "crypto": 0, "ev": 0}, (k, THEMEW[k])
CYC = {k: "its only form of the word is the 'countercyclical' capital buffer" for k in K}
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and does not call the business cyclical ({cyc}), a cycle in the \"why\", not "
       "the company's own label (the JPM, WFC, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
CLOUD_RISK = {k: quote(F[k], s) for k, s in (
    ("K17", "With the evolving proliferation of new technologies and the increasing use of the Internet, mobile devices and cloud technologies "
            "to conduct financial transactions, large global financial institutions such as Citi have been, and will continue to be, subject "
            "to an increasing risk of operational disruption or cyber or information security incidents from these activities"),
    ("K18", "With the evolving proliferation of new technologies and the increasing use of the Internet, mobile devices and cloud technologies "
            "to conduct financial transactions, large global financial institutions such as Citi have been, and will continue to be, subject "
            "to an increasing risk of operational disruption or cyber or information security incidents from these activities"),
    ("K19", "With the evolving proliferation of new technologies and the increasing use of the internet, mobile devices and cloud technologies "
            "to conduct financial transactions, large global financial institutions such as Citi have been, and will continue to be, subject "
            "to an increasing risk of operational disruption or cyber or information security incidents from these activities"),
    ("K20", "With the evolving proliferation of new technologies and the increasing use of the internet, mobile devices and cloud technologies "
            "to conduct financial transactions, large global financial institutions such as Citi have been, and will continue to be, subject "
            "to an ever-increasing risk of operational loss, failure or disruption, including as a result of cyber or information security "
            "incidents"))}
CLOUD_OWN = {k: quote(F[k], s) for k, s in (
    ("K18", "For example, Citi continues to make investments to enhance its digital capabilities across the franchise, including digital "
            "platforms and mobile and cloud architecture"),
    ("K19", "For example, Citi continues to make investments to enhance its digital capabilities across the franchise, including digital "
            "platforms and mobile and cloud-based solutions"),
    ("K20", "For example, Citi continues to make investments to enhance its digital capabilities across the franchise, including digital "
            "platforms and mobile and cloud-based solutions"))}
CLOUDN = {}
for k in K:
    own = f"'{CLOUD_OWN[k]}'; " if k in CLOUD_OWN else ""
    CLOUDN[k] = (f"the FY{FY[k]} 10-K names cloud only as a technology Citi and its vendors use ({own}'{CLOUD_RISK[k]}', among its operational "
                 "and cyber risks), neither as a threat to nor as a business of the company")
CLIM = {"K17": quote(F["K17"], "Citigroup also has incorporated climate risk assessment and reporting criteria for certain obligors, as necessary."),
        "K18": quote(F["K18"], "Citigroup has also incorporated environmental factors such as climate risk assessment and reporting criteria for "
                               "certain obligors, as necessary."),
        "K19": quote(F["K19"], "Climate risk can arise from physical risks (risks related to the physical effects of climate change) and "
                               "transition risks (risks related to regulatory, legal, technological and market changes from a transition to a "
                               "low-carbon economy)."),
        "K20": quote(F["K20"], "Climate Change Could Have a Negative Impact on Citi’s Results of Operations and Financial Condition")}
ENER = {"K17": quote(F["K17"], "The significant decline in loan loss reserve builds was related to energy and energy-related exposures and was "
                               "driven by stabilization of commodities as oil prices continued to recover from lows in early 2016"),
        "K18": quote(F["K18"], "The 2016 increase in corporate non-accrual loans was primarily related to Citi’s North America and EMEA energy "
                               "and energy-related corporate credit exposure"),
        "K19": quote(F["K19"], "Citi’s Environmental and Social Risk Management Policy incorporates climate risk assessment for credit underwriting "
                               "purposes and reporting criteria for certain corporate obligors"),
        "K20": quote(F["K20"], "Sectors significantly impacted by the pandemic (including transportation; commercial real estate; energy and "
                               "energy-related; and consumer retail) drove approximately half of the ACL reserve build during 2020")}
THEME = {}
for k in K:
    lab = f"the FY{FY[k]} 10-K"
    THEME[k] = {
        "ECOMMERCE": f"{lab} does not contain the word e-commerce (asserted), so a bank holding company is out of its scope",
        "STREAMING": f"{lab} names neither streaming nor online video (asserted), so it is out of scope",
        "ENERGY_TRANSITION": (f"Citigroup holds no reserves or refining of its own; {lab} names energy as a sector it lends to and climate as "
                              f"a risk it assesses ('{ENER[k]}' '{CLIM[k]}'), a lender's exposure that reaches the provision and "
                              "non-accrual signals as credit costs, so it is out of scope (the WFC, TRGP and OKE reading)"),
        "EV": (f"{lab} names no electric vehicle (asserted) and Citigroup makes no vehicle, part or fuel, so a bank holding company is out "
               "of its scope"),
        "CRYPTO": (f"its scope names banks, so a bank holding company is in it, but {lab} names neither cryptocurrencies, digital "
                   "currencies or assets nor blockchain or distributed ledgers (asserted): the company does not acknowledge it, so it stays "
                   "off the watch list (the SCHW and FISV reading)")}

# the one-offs each Q4 release lists, under the AAPL FY2002 test (each vintage names only what its own date allows)
NORM0 = ("diluted EPS from income from continuing operations, each year from the latest filing that reports it, GAAP but where a filing "
         "prints the year excluding only its one-offs (the ACN rule); a loss year has no P/E and is excluded, the latest one with its "
         "days out of the P/E window and an earlier one a gap (the MU and NEM rule); the releases' figures excluding CVA/DVA (to 2015) "
         "also removed a recurring item, so none was used (the NEE and PEP 2008 core rule)")
NORMS = {
    "K17": NORM0 + (f"; FY17 $5.37, the company's figure excluding the one-time impact of Tax Reform ('{TR17['K17']}': 'Income (loss) from "
                    "continuing operations | (2.94) | (8.31) | 5.37', the FY2017 10-K; GAAP $(2.94), a loss on the $22.6 billion charge, which "
                    "would fail the AAPL FY2002 test)"),
}
NORMS["K17S"] = NORMS["K17"] + (f"; the 8-K of 2018-04-09 restates 2013-2017 revenues for the '{RRA}' ('{RRS}'): 2013-2017 revenue from "
                                "its revised supplement, EPS unchanged, earlier years from the latest filing that reports them")
NORMS["K18"] = (NORM0 + f"; FY17 $5.37 excluding the one-time impact of Tax Reform ('{TR17['K18']}', the FY2018 10-K), FY18 $6.65 excluding the "
                f"Tax Reform benefit ('{W18}' '{A18R}', the Q4 2018 release, the only filing that prints it: '{NOADJ18}' (the FY2018 10-K); "
                "GAAP $6.69 from continuing operations; the release's figure is on net income, $0.01 below)")
NORMS["K19"] = NORMS["K18"].replace("the FY2018 10-K), FY18", "the FY2018 and FY2019 10-Ks), FY18") + (
    "; 2019's discrete tax benefits (about $770 million, the valuation allowance releases of Q3 and Q4 2019) are given only as per-share "
    "effects of a quarter, never a year without them, and are a few percent of its income, so FY19 is GAAP")
NORMS["K20"] = NORMS["K19"].replace("the FY2018 and FY2019 10-Ks), FY18", "the FY2018-FY2020 10-Ks), FY18") + (
    "; 2020's provisions are a lender's credit costs and its listed items (the $400 million civil money penalty of the consent orders, "
    "the $390 million of operational losses related to legal matters the 10-K adds to the fourth quarter) are a few percent of its "
    "income, so FY20 is GAAP")


def vintage(k, prev):
    """A history vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no
    2018-2021 filing reports keeps the previous vintage's figure, source and date)."""
    y, by = (FY[k] if k in K else R[k][1]), PUBK[k]
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, (shrow, shv) = ANN[k]["summary"], ANN[k]["shares"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub, rev_src, rev_pub = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            ov = eps_override(k, int(z))
            if ov:
                eps[z], eps_src[z], eps_pub[z] = ov
            else:
                eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z], rev_src[z] = round(sm["rev"][1][int(z)] / 1000, 3), S[k]
        else:
            assert z in prev["eps_normalized"] or z in prev.get("eps_excluded", {}), (k, z)
            if z in prev["eps_normalized"]:
                eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            else:                                   # a loss year the earlier vintage excluded keeps its figure and note
                eps[z], eps_src[z], eps_pub[z] = None, prev["eps_sources"][z], prev["eps_published"][z]
            rev[z], rev_src[z] = prev["revenue_usd_b"][z], prev["revenue_sources"][z]
        if int(z) in shv:
            sh[z], sh_src[z], sh_pub[z] = shv[int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values()) + list(rev_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[1:]))
    wk = {"K17S": "K17"}.get(k, k)
    lab = f"FY{y % 100:02d}"
    rev_y, pre, tax, prov = (sm[m][1][y] for m in ("rev", "pretax", "tax", "prov"))
    margin = r2(pre / rev_y * 100)
    nii, nonint = sm["nii"][1], sm["nonint"][1]
    groups = [["Net interest revenue", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Non-interest revenues", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    why = (f"'{DIVERS[wk]}.' (FY{FY[wk]} 10-K, the company) '{ECON[wk]}' (FY{FY[wk]} 10-K, risk factors); "
           + DUR.format(cyc=CYC[wk]))
    excluded = {}
    for z in years:                            # every loss year: reported, but out of the EPS history (the F, MU and CRM loss rule)
        if eps[z] is None:
            excluded[z] = prev["eps_excluded"][z]
        elif eps[z] < 0:
            raise AssertionError((k, z, "a new loss year"))
    for z in excluded:
        eps.pop(z)
    tlabel = "income tax benefit" if tax < 0 else "income taxes"
    rows = [sm[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps", "nii", "nonint")] + [shrow]
    if k != "K17S":
        rows.append(ADJ17[wk])
    v = dict(
        published=by, sources=[S[k]] + ([S[wk]] if wk != k else []) + [s for s in used if s not in (S[k], S[wk])], fy_label=lab,
        kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded=excluded, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_credit_cost=r2(prov / rev_y * 100),
        prev_fy_sales_growth=r1(pct(sm["rev"][1][y - 1], rev_y)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} {tlabel} {mm(abs(tax))} on pre-tax {mm(pre)}" + (
            " (with the one-time Tax Reform charge, as published)" if y == 2017 else ""),
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: global consumer banking and cards, securities and banking, transaction services, wealth management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest revenue, non-interest revenues; {lab} growth)",
        company="Citigroup Inc.", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORMS[k], cloud_note=CLOUDN[wk], theme_text=THEME[wk])
    return v


newV, prev = [], old["history_vintages"][-1]
for k in ("K17", "K17S", "K18", "K19", "K20"):
    v = vintage(k, prev)
    newV.append(v)
    prev = v
assert [v["published"] for v in newV] == sorted(v["published"] for v in newV)
f["history_vintages"] = old["history_vintages"] + newV

# ── prints: each financial data supplement's quarterly columns, located by the page header ───────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
QTOK = {"1Q": 1, "2Q": 2, "3Q": 3, "4Q": 4, "March 31": 1, "June 30": 2, "September 30": 3, "December 31": 4}


def header(fp, i):
    """The quarter header above row i: [(q, year)] of the quarterly columns, and the year-line tokens (to find the full-year columns)."""
    L = lines(fp)
    for j in range(i - 1, max(i - 60, 0), -1):
        toks = cl(L[j]).split(" | ")
        qs = []
        for t in toks:              # '1Q' (the statements) or 'March 31,' (the balance sheet pages)
            t2 = t.rstrip(",")
            if t2 not in QTOK:
                break
            qs.append(QTOK[t2])
        if len(qs) >= 5:
            yt = cl(L[j + 1]).split(" | ")
            ys = [int(re.match(r"\d{4}", t).group(0)) for t in yt[:len(qs)]]
            return list(zip(qs, ys)), yt
    raise AssertionError((fp, i))


def qcols(fp, rx, start=0, stop=None):
    """The first row matching rx after `start`: (row, {(q, year): value}, values after the quarter columns, the header's year line)."""
    L = lines(fp)
    stop = len(L) if stop is None else stop
    txt = lambda j: L[j] if "|" in L[j] or j + 1 >= len(L) else L[j] + " " + L[j + 1]
    i = [j for j in range(start, stop) if re.match(rx, cl(txt(j)), re.I)][0]
    hd, yt = header(fp, i)
    row = txt(i)
    c = cells(row)
    vals = c[:len(hd)]
    assert None not in vals, (fp, row)
    CHECK.setdefault(fp, []).append(L[i])
    return row, dict(zip(hd, vals)), c, yt, i


def fy_pair(c, yt, fy):
    """The full-year columns of a Q4 supplement row: (prior year, current year), located by the year line's labels after the quarters."""
    j = [k for k, t in enumerate(yt) if t == str(fy - 1) and k + 1 < len(yt) and yt[k + 1] == str(fy) and k >= 5][-1]
    return c[j], c[j + 1]


def tenq_check(q, raw):
    """The 10-Q's statement of income for the quarter (the first column of its three-months statement) against the release; returns the
    differences."""
    fq = FTENQ[q]
    L = lines(fq)
    h = [j for j, x in enumerate(L) if cl(x).startswith("CONSOLIDATED STATEMENT OF INCOME")][0]
    out = {}
    for m, rx, v in (("revenue", r"Total revenues, net of interest expense(\s*\(\d\))* \|", raw["revenue_m"]),
                     ("provision", r"Total provisions( \(releases?\))? for credit losses and for benefits and claims(\s*\(\d\))* \|",
                      raw["provision_m"]),
                     ("expense", r"Total operating expenses(\s*\(\d\))* \|", raw["expense_m"]),
                     ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes(\s*\(\d\))* \|", raw["pretax_m"])):
        rows_ = [x for x in L[h:h + 150] if re.match(rx, cl(x), re.I)]
        assert rows_, (q, m, fq)
        row = rows_[0]
        if cells(row)[0] != v:
            out[m] = (cells(row)[0], v)
    return out


NOTES = {
    "Q4 2017": ("the quarter's tax line includes the one-time Tax Reform charge, as published; its EPS stays GAAP (the JPM Q4 2017 reading), "
                "the year's EPS is the company's figure excluding the charge", [W17]),
    "Q1 2018": ("from 2018 the revenue recognition standard (ASU 2014-09) is in the quarters as each supplement restates the year-ago quarter, "
                "as published", []),
    "Q1 2020": ("from 2020 the provision is on the CECL standard, the year-ago quarter on the earlier one, and COVID-19's reserve builds are "
                "in it, as published", []),
}
prints = []
for q, fp in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    L = lines(fp)
    ist = [j for j, x in enumerate(L) if re.match(r"CITIGROUP CONSOLIDATED STATEMENT OF INCOME", cl(x), re.I)][0]
    st = {m: qcols(fp, rx, ist, ist + 80) for m, rx in (
        ("rev", r"Total revenues, net of interest expense(\s*\(\d\))* \|"),
        ("prov", r"Total provisions( \(releases?\))? for credit losses and for benefits and claims(\s*\(\d\))* \|"),
        ("opex", r"Total operating expenses(\s*\(\d\))* \|"),
        ("pretax", r"Income (\(Loss\) )?from Continuing Operations before Income Taxes(\s*\(\d\))* \|"),
        ("tax", r"Provision (\(benefits?\) )?for income taxes(\s*\(\d\))* \|"))}
    idl = [j for j, x in enumerate(L) if re.match(r"Diluted Earnings Per Share", cl(x), re.I)][0]
    st["eps"] = qcols(fp, r"Income (\(Loss\) )?from Continuing Operations( \(\d\))* \|", idl, idl + 2)
    st["shares"] = qcols(fp, r"Average Diluted \|", idl, idl + 12)
    st["loans"] = qcols(fp, r"Loans, net of unearned income \|")
    ina = [j for j, x in enumerate(L) if re.fullmatch(r"Non-Accrual Assets \(NAA\)\s*(\(\d\)\s*)*", cl(x), re.I)][0]
    st["corp"] = qcols(fp, r"Corporate Non-Accrual Loans \|", ina, ina + 3)
    st["cons"] = qcols(fp, r"Consumer Non-Accrual (Basis )?Loans \|", ina, ina + 4)
    st["nal"] = qcols(fp, r"Non-Accrual Loans \(NAL\) \|", ina, ina + 5)
    tr = [x for x in L if re.match(r"((Estimated )?Basel III )?Tier 1 Capital Ratio\s*(\(\d\)\s*)*\|", cl(x), re.I)][0]
    tlab = re.sub(r"\s*(\(\d\)\s*)*$", "", cl(tr).split(" | ")[0]).strip()
    itr = L.index(tr)
    hd, _ = header(fp, itr)
    tier = dict(zip(hd, [float(c) for c in re.findall(r"(\d+\.\d+)", cl(tr).split(" | ", 1)[1])]))
    CHECK.setdefault(fp, []).append(tr)
    cur, ago = (qn, fy), (qn, fy - 1)
    prv = (qn - 1, fy) if qn > 1 else (4, fy - 1)
    v = {m: x[1] for m, x in st.items()}
    for z in (cur, ago):
        assert abs(v["corp"][z] + v["cons"][z] - v["nal"][z]) < 1.5, (q, z)          # the two rows add to the total (checked)
        assert abs(v["rev"][z] - v["prov"][z] - v["opex"][z] - v["pretax"][z]) < 1.5, (q, z)
    raw = dict(revenue_m=v["rev"][cur], revenue_prior_m=v["rev"][ago], revenue_prev_q_m=v["rev"][prv],
               provision_m=v["prov"][cur], provision_prior_m=v["prov"][ago], expense_m=v["opex"][cur], expense_prior_m=v["opex"][ago],
               pretax_m=v["pretax"][cur], pretax_prior_m=v["pretax"][ago], npa_m=v["nal"][cur], npa_prior_m=v["nal"][ago],
               loans_m=v["loans"][cur], loans_prior_m=v["loans"][ago])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
             credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
             npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
             npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))
    if q in TENQ:
        diffs = tenq_check(q, raw)
        assert not diffs, (q, diffs)            # every 10-Q's quarter matches its release on the statement rows (checked)
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    # every earnings 8-K of the range was accepted before the open but Q2 2019's, Q2 2020's, Q3 2020's and Q3 2021's (09:34-10:26 ET,
    # during the session of a Monday to Thursday: public before that day's close, and the week's date is the next trading day either way)
    nxt = next_tday(pub)
    assert "before the open" in filed or ("during market hours" in filed and dt.date.fromisoformat(nxt).isocalendar()[:2]
                                          == rel_date.isocalendar()[:2]), (q, filed)
    when = "before the open" if "before the open" in filed else "during the session"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][cur], eps_q_prior=v["eps"][ago],
             diluted_shares_m=v["shares"][cur], tier1=tier[cur], npa_b=round(raw["npa_m"] / 1000, 3), sales_b=round(raw["revenue_m"] / 1000, 3),
             release=rel, release_time=f"{when} on {rel}: 8-K {filed}", period_end=f"{fy}-{PE[qn]}",
             rows=dict(revenue=st["rev"][0], provision=st["prov"][0], expense=st["opex"][0], pretax=st["pretax"][0], eps=st["eps"][0],
                       shares=st["shares"][0], loans=st["loans"][0], npa_corporate=st["corp"][0], npa_consumer=st["cons"][0],
                       npa_total=st["nal"][0], tier1=tr))
    p["sales_note"] = (f"revenues, net of interest expense ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M a year earlier, "
                       f"${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provisions for credit losses and for benefits and claims ${raw['provision_m']:,.0f}M vs "
                        f"${raw['provision_prior_m']:,.0f}M; non-accrual loans ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M a year "
                        f"earlier; loans ${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    p["eps_note"] = f"diluted EPS from continuing operations {ep(p['eps_q'])} vs {ep(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}% (the supplement's '{tlab}'); "
                        f"operating expenses ${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(FPR[q], x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        fyv = {m: fy_pair(st[m][2], st[m][3], fy) for m in ("rev", "prov", "pretax", "tax", "eps", "shares")}
        rv0, rv = fyv["rev"]
        pre, tax, prov, eps, sh = fyv["pretax"][1], fyv["tax"][1], fyv["prov"][1], fyv["eps"][1], fyv["shares"][1]
        lab = f"FY{fy % 100:02d}"
        m_ = r2(pre / rv * 100)
        note_eps = f"{lab} {ep(eps)}, diluted EPS from continuing operations, GAAP ({q} release)"
        eps_used = eps
        if fy == 2017:          # the company's figure excluding the one-time impact of Tax Reform (the ACN rule)
            assert eps == -2.72, eps
            eps_used = 5.33
            note_eps = (f"FY17 $5.33, the company's EPS excluding the one-time impact of Tax Reform ('{W17}'; '{A17R}', Appendix A; the "
                        f"release prints it on net income, '{R17R}'; GAAP $(2.72) from continuing operations), the ACN rule")
        if fy == 2018:
            assert eps == 6.69, eps
            eps_used = 6.65
            note_eps = (f"FY18 $6.65, the company's EPS excluding the one-time Tax Reform benefit ('{W18}' '{A18R}', Appendix A, on net "
                        "income; GAAP $6.69 from continuing operations), the ACN rule")
        fa = dict(fy=fy, fy_label=lab, eps_normalized=eps_used, revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
                  normalization_note=note_eps,
                  op_margin=m_, op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  credit_cost=r2(prov / rv * 100), sales_growth=r1(pct(rv0, rv)), tax_rate=round(tax / pre, 4),
                  tax_note=f"{lab} {'income tax benefit' if tax < 0 else 'income taxes'} {mm(abs(tax))} on pre-tax {mm(pre)}"
                           + (" (with the one-time Tax Reform charge, as published)" if fy == 2017 else ""),
                  rows=[st[m][0] for m in ("rev", "prov", "pretax", "tax", "eps", "shares")])
        # the year before as this release prints it, against the vintage in force: every Q4 release of the range prints it as the
        # vintage does (asserted; for 2017 and 2018, whose vintage figures are the company's, against the GAAP figure of the 10-K)
        vin = [x for x in f["history_vintages"] if x["published"] <= pub][-1]
        e0, r0 = fyv["eps"][0], fyv["rev"][0]
        y0 = str(fy - 1)
        gaap0 = {"2017": ANN["K18"]["summary"]["eps"][1][2017], "2018": ANN["K19"]["summary"]["eps"][1][2018]}
        assert (gaap0[y0] if y0 in gaap0 else round(vin["eps_normalized"][y0], 2)) == e0, (q, e0, vin["eps_normalized"][y0])
        assert abs(vin["revenue_usd_b"][y0] - r0 / 1000) < 0.0006, (q, r0, vin["revenue_usd_b"][y0])
        p["fy_actual"] = fa
    prints.append(p)
PR = {p["quarter"]: p for p in prints}


# ── each 10-K's selected quarterly financial data against its Q4 release: a quarter the 10-K prints differently takes the 10-K's
#    figures from its date ('restated', the JPM encoding: a quarter from the latest filing that reports it) ──────────────────────
def k_quarter(k):
    fp = F[k]
    L = lines(fp)
    i = [j for j, x in enumerate(L) if cl(x).startswith("In millions of dollars, except per share amounts | Fourth")][-1]
    out = {m: rrow(fp, rx, i, i + 12, 8) for m, rx in (
        ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
        ("prov", r"Provisions( \(release\))? for credit losses and for benefits and claims \|"),
        ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|"))}
    idq = [j for j in range(i, i + 30) if cl(L[j]) == "Diluted"][0]
    out["eps"] = rrow(fp, r"Income (\(loss\) )?from continuing operations \|", idq, idq + 2, 8)
    return out


ADJ20 = quote(F["K20"], "As a result of new information Citi received subsequent to December 31, 2020, Citi adjusted downward its fourth "
                        "quarter of 2020 financial results from those previously reported on January 15, 2021, due to a $390 million increase "
                        "in operating expenses ($323 million after‐tax) recorded within ICG, resulting from operational losses related to "
                        "certain legal matters")
for k in K:
    fy = FY[k]
    p = PR[f"Q4 {fy}"]
    kq = k_quarter(k)
    v10 = {m: x[1] for m, x in kq.items()}          # Fourth, Third, Second, First of the year, then of the year before
    rel = dict(rev=p["raw"]["revenue_m"], opex=p["raw"]["expense_m"], prov=p["raw"]["provision_m"], pretax=p["raw"]["pretax_m"], eps=p["eps_q"])
    rel0 = dict(rev=p["raw"]["revenue_prior_m"], opex=p["raw"]["expense_prior_m"], prov=p["raw"]["provision_prior_m"],
                pretax=p["raw"]["pretax_prior_m"], eps=p["eps_q_prior"])
    diff = {m: (v10[m][0], rel[m]) for m in rel if v10[m][0] != rel[m]}
    diff0 = {m: (v10[m][4], rel0[m]) for m in rel0 if v10[m][4] != rel0[m]}
    print("10-K quarter check", k, "Q4:", diff, "year-ago Q4:", diff0)
    if fy == 2018:
        # the FY2018 10-K prints Q4 2017 with the final Tax Reform charge, as the FY2017 10-K did (EPS $(7.33)); the Q4 2018 release's
        # year-ago column has the same (asserted)
        assert not diff0 or set(diff0) == {"eps"}, diff0
    else:
        assert not diff0 or (fy == 2020 and False), (k, diff0)
    if fy in (2018, 2019):
        assert not diff, (k, diff)                      # the 10-K prints the fourth quarter as released (checked)
        continue
    if fy == 2017:
        # the FY2017 10-K (2018-02-23) prints the quarter with the final Tax Reform charge ($22,594 million against the release's
        # estimated $22 billion): the tax line and EPS differ, the pre-tax and signal rows do not (asserted)
        assert set(diff) == {"eps"} and v10["eps"][0] == -7.33, diff
        rs = dict(published=PUB(k), source=S[k], raw=dict(p["raw"]), **{kk: p[kk] for kk in (
            "sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp", "expense_pct", "expense_gap_pp",
            "npa_pct", "loans_pct", "npa_gap_pp")}, eps_q=v10["eps"][0], eps_q_prior=v10["eps"][4],
                  eps_note=f"diluted EPS from continuing operations {ep(v10['eps'][0])} vs {ep(v10['eps'][4])}, GAAP (the FY2017 10-K's quarter, "
                           "with the final Tax Reform charge)",
                  rows=[x[0] for x in kq.values()])
        p["restated"] = [rs]
        continue
    # FY2020: the 10-K adds $390 million of operating expenses to the fourth quarter (asserted: the expense and pre-tax lines differ by
    # exactly that amount, revenue and the provision do not)
    assert set(diff) == {"opex", "pretax", "eps"}, diff
    assert v10["opex"][0] - rel["opex"] == 390 == -(v10["pretax"][0] - rel["pretax"]), (v10, rel)
    raw10 = dict(p["raw"], expense_m=v10["opex"][0], pretax_m=v10["pretax"][0])
    assert raw10["revenue_m"] == v10["rev"][0] and raw10["provision_m"] == v10["prov"][0]
    cc, cc0 = raw10["provision_m"] / raw10["revenue_m"] * 100, raw10["provision_prior_m"] / raw10["revenue_prior_m"] * 100
    pm, pm0 = raw10["pretax_m"] / raw10["revenue_m"] * 100, raw10["pretax_prior_m"] / raw10["revenue_prior_m"] * 100
    der = {kk: p[kk] for kk in ("sales_pct", "seq_pct", "npa_pct", "loans_pct", "npa_gap_pp")}
    der10 = dict(der, credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                 expense_pct=r1(pct(raw10["expense_prior_m"], raw10["expense_m"])),
                 expense_gap_pp=r1(pct(raw10["expense_prior_m"], raw10["expense_m"]) - pct(raw10["revenue_prior_m"], raw10["revenue_m"])))
    rs = dict(published=PUB(k), source=S[k], raw=raw10, **der10, eps_q=v10["eps"][0], eps_q_prior=v10["eps"][4],
              eps_note=f"diluted EPS from continuing operations {ep(v10['eps'][0])} vs {ep(v10['eps'][4])}, GAAP (the FY2020 10-K's quarter: "
                       f"'{ADJ20}')",
              shares_note=(f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}% (the supplement's 'Tier 1 Capital ratio'); "
                           f"operating expenses ${raw10['expense_m']:,.0f}M vs ${raw10['expense_prior_m']:,.0f}M (the FY2020 10-K's quarter)"),
              rows=[x[0] for x in kq.values()])
    p["restated"] = [rs]

# ── the FY2020 revenue guide: the Q3 2020 call's transcript, filed (furnished) by the 8-K of 2020-10-16, gives the year's revenues as
#    "roughly flat", which the 'flat is 0' rule reads as 0% (the SPGI, AMD and SBUX encoding); the expense and credit outlooks beside it
#    are components (no field). It is C's first guide; the next-quarter revenue words ("down year-over-year") give no number ─────────
TR = doc_like(TRANS20, "EX-99.2")
G20 = quote(TR, "In total, we expect this to result in full year revenues that are roughly flat, with the decline in net interest revenues "
                "more or less offset by non-interest revenues on a full year basis, consistent with prior guidance.")
G20E = quote(TR, "As a result, we could see expenses that are up a couple percent or so, on a full year basis.")
G20Q = quote(TR, "As we look to the fourth quarter, we expect the continuation of these dynamics with both net interest revenues and "
                 "non-interest revenues down year-over-year, reflecting the impact of lower rates and lower levels of activity related to "
                 "COVID-19, as well as a normalization in trading and investment banking activity.")
f["guides"] = list(old["guides"]) + [dict(
    published=PUB("TRANS20"), source=S["TRANS20"], fy=2020, kind="fy_revenue_growth", revenue_growth=[0.0, 0.0],
    note=(f"FY2020 revenue growth 0%: '{G20}' (the Q3 2020 call, transcript furnished by the 8-K of 2020-10-16; 'roughly flat' is 0, the "
          f"'flat is 0' rule; 'prior guidance' was given on an earlier call and never filed, unused); the expense outlook ('{G20E}') is a "
          f"cost component and the fourth quarter's words ('{G20Q}') give no number, so neither is a field"))]

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as declared ─────────────────────────────
CC = {key: quote(doc_like(a, "8-K"), s) for key, a, s in (
    ("CCAR18", CCAR["CCAR18"], "The planned capital actions include an increase of Citi’s quarterly common stock dividend from $0.32 to $0.45 "
                               "per share (subject to quarterly approval by Citi’s Board of Directors)"),
    ("CCAR19", CCAR["CCAR19"], "The planned capital actions include an increase of Citi’s quarterly common stock dividend from $0.45 to $0.51 "
                               "per share (subject to quarterly approval by Citi’s Board of Directors)"))}
DQ = {"DIV18": (0.45, "Common dividends declared were $0.32 per share in the first and second quarters and $0.45 per share in the third "
                      "quarter of 2018.", "CCAR18", "Q3 2018 10-Q"),
      "DIV19": (0.51, "Common dividends declared were $0.45 per share in the first and second quarters of 2019 and $0.51 per share in the "
                      "third quarter of 2019.", "CCAR19", "Q3 2019 10-Q")}
DACC = {"DIV18": TENQ["Q3 2018"], "DIV19": TENQ["Q3 2019"]}
# no release of the range states a declared per-share rate (asserted on each release's text)
for q, fp in FPR.items():
    assert not re.search(r"declared a (quarterly|common) (common stock )?dividend of \$", flat(fp), re.I), q
f["dividends"] = list(old["dividends"])
for key, (rate, s_, cc, lab) in DQ.items():
    s_ = quote(doc_like(DACC[key], "10-Q"), s_)
    f["dividends"].append(dict(published=PUB(key), quarterly=rate, source=S[key],
                               note=f"${rate:.2f} a quarter: '{s_}' ({lab}, the first filing that states it as declared; the CCAR 8-K gave it as "
                                    f"an intention: '{CC[cc]}')"))
NOCH = []
C20 = quote(doc_like(CCAR["CCAR20"], "8-K"), "Citi’s planned capital actions include common dividends of $0.51 per share in the third quarter")
NOCH.append(dict(published=published(CCAR["CCAR20"])[0], note=f"'{C20}' (8-K of 2020-06-29: the 2020 capital plan; the $0.51 rate unchanged)"))
AUSQ = quote(doc_like(AUS21, "8-K"), "As a result, Citi’s third quarter 2021 financial results will include an approximate pretax loss on "
                                     "sale of $670 million ($580 million after-tax)")
NOCH.append(dict(published=published(AUS21)[0], note=f"'{AUSQ}' (8-K of 2021-08-09: the Australia consumer banking sale agreed, pending, "
                                                      "text until it closes; the estimated loss of a quarter in progress is no field)"))

# ── the 8-Ks that change no figure the models read ──────────────────────────────────────────────────────────────────────
COMPQ = quote(doc_like(COMP18, "8-K"), "Although Citi reported a net loss of $6.2 billion for full year 2017, or $2.76 per share, these results "
                                       "included an estimated $22 billion non-cash charge related to the impact of the Tax Cuts and Jobs Act of 2017 "
                                       "(Tax Reform).")
NOCH.append(dict(published=published(COMP18)[0], note=f"'{COMPQ}' (8-K of 2018-02-16: 2017 incentive compensation; it repeats the Q4 2017 "
                                                       "release's figures, no new one)"))
CONSQ = quote(doc_like(CONSENT20, "8-K"), "Citibank also entered into a Consent Order with the OCC to pay a civil money penalty of $400 million.")
NOCH.append(dict(published=published(CONSENT20)[0], note=f"'{CONSQ}' (8-K of 2020-10-09: the consent orders; a penalty, no guide, restatement "
                                                          "or dividend rate)"))
EXQ = quote(doc_like(EXIT21, "8-K"), "In connection with the wind down plan, Citi expects to incur significant wind down and related charges "
                                    "through the end of 2023, consisting of cash expenditures related to voluntary termination benefits and related "
                                    "charges.")
EXQA = quote(doc_like(EXIT21A, "8-K_A"), "In connection with the wind down plan for its Korea consumer banking business, Citi expects to incur total "
                                         "estimated cash charges ranging from approximately $1.2 billion to $1.5 billion, related to voluntary "
                                         "termination benefits and related costs.")
NOCH.append(dict(published=published(EXIT21)[0], note=f"'{EXQ}' (8-K of 2021-10-25, Item 2.05: the Korea consumer wind-down decided; no "
                                                        "estimate, no figure the models read)"))
NOCH.append(dict(published=published(EXIT21A)[0], note=f"'{EXQA}' (8-K/A of 2021-11-08, Item 2.05: the wind-down's estimated charges, a cost "
                                                         "component of later quarters; no field)"))

# ── the releases, 10-Ks and 8-Ks give no EPS or margin outlook in numbers, and no revenue outlook but the FY2020 one: the remaining
#    statements are words, cost components and return targets, quoted, not encoded (the WFC 'no_guide' record) ─────────────────────
NG = [("Q4 2017", quote(FPR["Q4 2017"], "Tax reform does not change our capital return goals as we remain committed to returning at least $60 "
                                        "billion of capital in the current and next two CCAR cycles, subject to regulatory approval."),
       "a capital return goal, not a revenue, EPS or margin guide"),
      ("Q4 2018", quote(FPR["Q4 2018"], "For 2019, we remain committed to delivering a 12% RoTCE and continuing to improve our operating "
                                        "efficiency during the year,” Mr. Corbat concluded."),
       "a return on tangible common equity target and words"),
      ("K18", quote(F["K18"], "Citi expects that revenues in its markets and investment banking businesses will likely reflect the overall "
                              "market environment during 2019."), "words on two businesses"),
      ("K19", quote(F["K19"], "Citi expects that retail banking revenues will likely be impacted by the lower interest rate environment in "
                              "the near term."), "words on one business"),
      ("K20", quote(F["K20"], "In 2021, Citi expects overall revenues to decline from 2020, largely driven by normalization in the ICG markets "
                              "businesses."), "a direction in words, no number")]
f["no_guide"] = list(old["no_guide"]) + [dict(published=(PUB(k) if k in S else published(k)[0]), source=(S[k] if k in S else None),
                                              note=f"'{q}': {why}") for k, q, why in NG]
f["no_change_8k"] = list(old["no_change_8k"]) + sorted(NOCH, key=lambda x: x["published"])

f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints
for key in ("_doc", "ticker", "events", "company_names", "listings", "distributions", "rule_t", "no_dividend_fact",
            "fiscal_calendar", "price_basis", "splits"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends", "no_guide", "no_change_8k", "guides"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "C.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_c_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print("vintage", v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["tax_rate"])
    print("   rev", v["revenue_usd_b"])
    print("   shares", v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
