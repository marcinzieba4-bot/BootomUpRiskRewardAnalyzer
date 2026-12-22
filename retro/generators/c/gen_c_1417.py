#!/usr/bin/env python3
"""Extend retro/facts/C.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_c.py and gen_c_1013.py: each figure from its own row by label (the row is kept), every rate
computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before
2017-12-31 are read. Run (the downloads, CIK 831001):

    edgar.py index 831001 <dir>
    edgar.py fetch 831001 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q
    edgar.py fetch 831001 <dir> --from 2014-01-01 --to 2017-12-31 --acc <every 8-K with an item besides 9.01, 5.02 and 5.03 alone>

    python3 -I retro/generators/c/gen_c_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/C.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_c_1417.json

--facts-in is the 2008-2013 sheet gen_c_1013.py writes (default: retro/facts/C.json, which must then hold 2008-2013 only). A year no
2014-2017 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest filing that
reports it). Later ranges extend this with a sibling (gen_c_1821.py appending to the sheet this writes).

From the FY2014 10-K the five-year summary is headed "SUMMARY OF SELECTED FINANCIAL DATA—PAGE 1" (its rows otherwise the same); the
8-K of 2014-06-13 re-files the FY2013 10-K's statements with revenues and expenses reclassified, so it is a vintage read from its
statement of income (three years). The financial data supplements keep the 2012-2013 layout (the latest five quarters).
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
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/C.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/C.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_c_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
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
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2013 only"
f = copy.deepcopy(old)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc_like(acc, prefix, suffix=".rows.txt"):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(suffix)]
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


def merged(r):
    """A rows-format line with a figure split over two cells joined back ('(4 | )%' -> '(4)%', '12.9 | %*' -> '12.9%*')."""
    r = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", r)
    return re.sub(r"(\d)\s*\|\s*%", r"\1%", r)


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
    for t in merged(r).split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


def first(path, pattern, start=0, last=False):
    rx = re.compile(pattern, re.I)
    hits = [i for i, x in enumerate(lines(path)) if i >= start and rx.search(x)]
    assert hits, (path, pattern)
    return hits[-1] if last else hits[0]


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
K = {"K13": "0001104659-14-015152", "K14": "0000831001-15-000043", "K15": "0000831001-16-000235", "K16": "0000831001-17-000038"}
FY = {"K13": 2013, "K14": 2014, "K15": 2015, "K16": 2016}
F = {k: doc_like(a, "10-K__") for k, a in K.items()}
# the 8-K of 2014-06-13 re-files the FY2013 10-K's financial statements with revenues and expenses reclassified ("Exhibit 99.01
# reflects certain reclassifications in revenues and expenses on Citi's Consolidated Statement of Income"): revenue and operating
# expenses change, so it is a vintage of its own (the MSFT recast rule; the C 2008-2009 and Credicard encodings), read from its
# statement of income (three years)
R = {"K13R": ("0001445305-14-002590", 2013)}
FR = {"K13R": doc_like(R["K13R"][0], "EX-99.1__")}
# the 8-K of 2015-05-27 (filed with Item 9.01 alone in EDGAR's index, its text Item 8.01) re-files the FY2014 10-K's financial statements
# and five-year summary for the 2015 realignment and the adoption of ASU 2014-01 (qualified affordable housing projects), which changes
# 2010-2014 revenue, pre-tax income and EPS: a vintage of its own, read from its five-year summary (exhibit 99.01) and the EPS figures of
# its statements (exhibit 99.02)
R["K14R"] = ("0000831001-15-000096", 2014)
FR["K14R"] = doc_like(R["K14R"][0], "EX-99.01__")
QADJ3 = "0000831001-14-000134"         # 8-K of 2014-10-30 (filed with Item 9.01 alone in EDGAR's index): Q3 2014 adjusted for legal accruals
SEG16 = "0000831001-16-000286"         # 8-K of 2016-06-17: the FY2015 10-K's statements conformed for the 2016 realignment
REL = {"Q4 2013": "0001104659-14-002647", "Q1 2014": "0001104659-14-027417", "Q2 2014": "0001104659-14-051296",
       "Q3 2014": "0001104659-14-071433", "Q4 2014": "0001104659-15-002497", "Q1 2015": "0001104659-15-027834",
       "Q2 2015": "0001104659-15-051368", "Q3 2015": "0001104659-15-070778", "Q4 2015": "0001104659-16-089985",
       "Q1 2016": "0001104659-16-111627", "Q2 2016": "0001104659-16-132737", "Q3 2016": "0001104659-16-150143",
       "Q4 2016": "0001104659-17-002691", "Q1 2017": "0001104659-17-023234", "Q2 2017": "0001104659-17-044902",
       "Q3 2017": "0001104659-17-061887"}
TENQ = {"Q1 2014": "0001104659-14-033774", "Q2 2014": "0000831001-14-000082", "Q3 2014": "0000831001-14-000136",
        "Q1 2015": "0000831001-15-000056", "Q2 2015": "0000831001-15-000111", "Q3 2015": "0000831001-15-000157",
        "Q1 2016": "0000831001-16-000241", "Q2 2016": "0000831001-16-000292", "Q3 2016": "0000831001-16-000334",
        "Q1 2017": "0000831001-17-000048", "Q2 2017": "0000831001-17-000098", "Q3 2017": "0000831001-17-000139"}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}
FPR = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
QADJ = "0001144204-14-012282"          # 8-K (Items 2.02, 8.01) of 2014-02-28: the fourth quarter and full year 2013 adjusted (Banamex)
QSUP = "0001104659-14-015170"          # 8-K (Item 2.02) of 2014-03-03: the revised Q4 2013 supplement, the same morning as the FY2013 10-K
REVSUP = {"0001104659-14-025203": "2014-04-02", "0001104659-15-026528": "2015-04-08", "0001104659-16-110864": "2016-04-12",
          "0001104659-17-022014": "2017-04-06"}           # revised historical supplements (Item 2.02): segment reclassifications only
SEG17 = "0000831001-17-000093"         # 8-K of 2017-06-16: the FY2016 10-K's statements conformed for Citi Holdings in Corporate/Other
CCAR = {"CCAR14": "0001144204-14-017993", "CCAR15": "0001144204-15-015432", "CCAR16": "0001144204-16-110555",
        "CCAR17": "0001144204-17-034666"}
CHG14 = "0001144204-14-072909"         # 8-K of 2014-12-09: expected fourth quarter 2014 legal and repositioning charges

# ── sources, numbered in publication order from C54 ─────────────────────────────────────────────────────────
SRC, S, items = {}, {}, []
for q, a in REL.items():
    items.append((q, a, f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", HTM(FSUP[q]),
                  f"{q}: the statement of income, the balance sheet loans, the non-accrual loans and the Tier 1 ratio by quarter"
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Citigroup Inc. FY{y} 10-K", HTM(F[k]),
                  f"the five-year summary ({y - 4}-{y}), the EPS note's diluted shares ({y - 2}-{y}) and the selected quarterly financial "
                  f"data: the FY{y % 100:02d} history vintage; the business, risk factor, listing and theme sentences"))
items.append(("K13R", R["K13R"][0], "Citigroup Inc. 8-K (Item 8.01) of 2014-06-13: the FY2013 10-K's financial statements with revenues "
              "and expenses reclassified", HTM(FR["K13R"]), "the statement of income (2011-2013) as reclassified: the FY13 vintage as "
              "reclassified"))
items.append(("K14R", R["K14R"][0], "Citigroup Inc. 8-K (Item 8.01) of 2015-05-27: the FY2014 10-K's five-year summary and financial "
              "statements conformed for the 2015 realignment and ASU 2014-01", HTM(FR["K14R"]), "the five-year summary (2010-2014) as "
              "conformed: the FY14 vintage as revised"))
items.append(("QADJ3", QADJ3, "Citigroup Inc. 8-K (Items 2.02 and 8.01) of 2014-10-30: third quarter 2014 results adjusted for legal accruals",
              HTM(doc_like(QADJ3, "EX-99.01__")), "Q3 2014 as reported on October 14, 2014 and as adjusted"))
items.append(("QADJ", QADJ, "Citigroup Inc. 8-K (Items 2.02 and 8.01) of 2014-02-28: fourth quarter and full year 2013 results adjusted for "
              "the fraud loss in Mexico", HTM(doc_like(QADJ, "EX-99.01__")), "FY2013 as reported on January 16, 2014 and as adjusted"))
for key, a in (("DIV15", TENQ["Q2 2015"]), ("DIV16", TENQ["Q3 2016"]), ("DIV17", TENQ["Q3 2017"])):
    items.append((key, a, f"Citigroup Inc. {[q for q, x in TENQ.items() if x == a][0]} 10-Q", HTM(doc_like(a, "10-Q__")),
                  "the quarterly common stock dividends declared"))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[1:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"C{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]

# ── annual: the five-year summary, the recast's statement of income and the EPS note ─────────────────────────────
YEARRX = re.compile(r"\b(19|20)\d\d\b")


def rrow(path, rx, start, stop, n):
    """The first line in [start, stop) matching regex rx (at the start, case-insensitive) with at least n numbers in its first n
    cells; returns (row, the first n values)."""
    L = lines(path)
    for i in range(start, stop):
        if re.match(rx, L[i], re.I):
            v = cells(L[i])[:n]
            if len(v) == n and None not in v:
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v
    raise AssertionError((path, rx, start, stop))


def summary(fp, y):
    """A five-year summary of selected financial data: measure -> (row, {year: value}). Headed "FIVE-YEAR SUMMARY OF SELECTED
    FINANCIAL DATA" (FY2013) or "SUMMARY OF SELECTED FINANCIAL DATA—PAGE 1" (from FY2014)."""
    L = lines(fp)
    i0 = [i for i, x in enumerate(L) if re.match(r"(FIVE-YEAR )?SUMMARY OF SELECTED FINANCIAL DATA", x.upper())
          and any(len(YEARRX.findall(L[j])) >= 5 for j in range(i + 1, min(i + 4, len(L))))][0]
    ih = [j for j in range(i0 + 1, i0 + 4) if len(YEARRX.findall(L[j])) >= 5][0]
    ys = [int(m.group(0)) for m in YEARRX.finditer(L[ih])][:5]
    assert ys == list(range(y, y - 5, -1)), (fp, ys)
    spec = {"nii": r"net interest revenue \|", "nonint": r"non-interest revenue \|", "rev": r"revenues, net of interest expense \|",
            "opex": r"operating expenses \|", "prov": r"provisions for credit losses and for benefits and claims \|",
            "pretax": r"income (\(loss\) )?from continuing operations before income taxes \|", "tax": r"income taxes( \(benefits\))? \|"}
    out = {m: rrow(fp, rx, ih, ih + 15, 5) for m, rx in spec.items()}
    idl = [j for j in range(ih, ih + 60) if re.match(r"diluted( ?\(\d\))*:?$", L[j], re.I)][0]
    out["eps"] = rrow(fp, r"income (\(loss\) )?from continuing operations \|", idl, idl + 2, 5)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:            # the components add to the total, and the pre-tax line to its parts (checked)
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def statement(fp, y):
    """A consolidated statement of income (three years): the same measures as summary()."""
    L = lines(fp)
    i0 = [i for i, x in enumerate(L) if x.upper().startswith("CONSOLIDATED STATEMENT OF INCOME")
          and any(L[j].startswith("In millions of dollars, except per share amounts |") for j in range(i + 1, min(i + 5, len(L))))][0]
    ih = [j for j in range(i0, i0 + 5) if L[j].startswith("In millions of dollars, except per share amounts |")][0]
    ys = [int(m.group(0)) for m in YEARRX.finditer(L[ih])][:3]
    assert ys == [y, y - 1, y - 2], (fp, ys)
    spec = {"nii": r"net interest revenue \|", "nonint": r"total non-interest revenues \|",
            "rev": r"total revenues, net of interest expense \|", "opex": r"total operating expenses( \(\d\))* \|",
            "prov": r"total provisions for credit losses and for benefits and claims \|",
            "pretax": r"income (\(loss\) )?from continuing operations before income taxes \|", "tax": r"provision for income taxes \|"}
    out = {m: rrow(fp, rx, ih, ih + 50, 3) for m, rx in spec.items()}
    idl = [j for j in range(ih, ih + 70) if re.match(r"diluted earnings per share", L[j], re.I)][0]
    out["eps"] = rrow(fp, r"income (\(loss\) )?from continuing operations \|", idl, idl + 2, 3)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def eps_note_shares(fp, y):
    """The EPS note's adjusted weighted average diluted shares (three years)."""
    for x in lines(fp):
        if re.match(r"adjusted weighted(-| )average common shares outstanding( applicable to diluted EPS| ?\(\d\) \|| \|)", x, re.I):
            v = cells(x)[:3]
            if None not in v and len(v) == 3 and all(z > 1000 for z in v):
                CHECK.setdefault(fp, []).append(x)
                return x, dict(zip([y, y - 1, y - 2], v))
    raise AssertionError((fp, "shares"))


ANN = {k: dict(summary=summary(F[k], FY[k]), shares=eps_note_shares(F[k], FY[k])) for k in K}
ANN["K13R"] = dict(summary=statement(FR["K13R"], 2013), shares=eps_note_shares(FR["K13R"], 2013))
ANN["K14R"] = dict(summary=summary(FR["K14R"], 2014), shares=eps_note_shares(doc_like(R["K14R"][0], "EX-99.02__"), 2014))
PUBK = {k: PUB(k) for k in ANN}
# the reclassification changes revenue and operating expenses by the same amounts and leaves pre-tax income and EPS as the FY2013
# 10-K printed them (asserted)
for z in (2011, 2012, 2013):
    a, b = ANN["K13R"]["summary"], ANN["K13"]["summary"]
    assert a["pretax"][1][z] == b["pretax"][1][z] and a["eps"][1][z] == b["eps"][1][z], z
    assert abs((a["rev"][1][z] - b["rev"][1][z]) - (a["opex"][1][z] - b["opex"][1][z])) < 1.5, z
    assert a["rev"][1][z] != b["rev"][1][z], z
RCL = quote(doc_like(R["K13R"][0], "8-K__"), "Exhibit 99.01 reflects certain reclassifications in revenues and expenses on Citi’s "
                                             "Consolidated Statement of Income included in its 2013 Form 10-K related to the immaterial "
                                             "reclassification affecting ICG described above.")

# the business, risk factor, listing and theme sentences, each 10-K's own
DIVERS = {k: quote(F[k], m.group(0)) for k in K
          for m in [re.search(r"Citigroup is a global diversified financial services holding company,? whose businesses provide consumers, "
                              r"corporations, governments and institutions with a broad(, yet focused,)? range of financial products and "
                              r"services", norm(" ".join(lines(F[k]))))]}
ECON = {"K13": "Concerns about the overall level of U.S. government debt and/or a U.S. government default, as well as uncertainty "
               "relating to actions that may or may not be taken to address these and related issues, have adversely affected, and could "
               "continue to adversely affect, U.S. and global financial markets, economic conditions and Citi’s businesses and results of "
               "operations.",
        "K14": "Macroeconomic Challenges in the U.S. and Globally, Including in the Emerging Markets, Could Have a Negative Impact on "
               "Citi’s Businesses and Results of Operations.",
        "K15": "Macroeconomic and Geopolitical Challenges Globally Could Have a Negative Impact on Citi’s Businesses and Results of "
               "Operations.",
        "K16": "Macroeconomic and Geopolitical Challenges Globally Could Have a Negative Impact on Citi’s Businesses and Results of "
               "Operations."}
LIST = {"K13": "Citigroup common stock is listed on the NYSE under the ticker symbol “C”"}
for k in ("K14", "K15", "K16"):
    LIST[k] = "which is listed on the NYSE under the ticker symbol “C”"
THEMEW = {}
for k in K:
    quote(F[k], ECON[k])
    quote(F[k], LIST[k])
    txt = norm(" ".join(lines(F[k])))
    # each 10-K's only form of the word is the countercyclical capital buffer (asserted); the cloud, e-commerce and streaming words
    uses = [m.group(0).lower() for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    assert uses and all(u == "countercyclical" for u in uses), (k, uses)
    THEMEW[k] = {w: len(re.findall(rx, txt, re.I)) for w, rx in (("cloud", r"cloud"), ("e-commerce", r"e-commerce|ecommerce"),
                                                               ("streaming", r"streaming|online video"))}
assert THEMEW["K13"] == {"cloud": 0, "e-commerce": 1, "streaming": 0}, THEMEW["K13"]
for k in ("K14", "K15"):
    assert THEMEW[k] == {"cloud": 0, "e-commerce": 0, "streaming": 0}, (k, THEMEW[k])
assert THEMEW["K16"] == {"cloud": 2, "e-commerce": 0, "streaming": 0}, THEMEW["K16"]
CNTC = {k: [x for x in re.findall(r"[^.|]*countercyclical[^.|]*", norm(" ".join(lines(F[k]))), re.I)][:1] for k in K}
for k, v in CNTC.items():
    quote(F[k], v[0].strip())
CYC = {k: "its only form of the word is the 'countercyclical' capital buffer" for k in K}
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and does not call the business cyclical ({cyc}), a cycle in the \"why\", not "
       "the company's own label (the JPM, WFC, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
CLOUD16 = [quote(F["K16"], "With the evolving proliferation of new technologies and the increasing use of the Internet, mobile devices and cloud "
                           "technologies to conduct financial transactions, large, global financial institutions such as Citi have been, and "
                           "will continue to be, subject to an increasing risk of operational disruption or cyber or information security "
                           "incidents from these activities"),
           quote(F["K16"], "failures by Internet, mobile technology, cloud service providers or other vendors to adequately safeguard their "
                           "systems and prevent system disruptions or cyber attacks")]
CLOUDN = {k: f"the FY{FY[k]} 10-K does not contain the word cloud (asserted), so it names cloud computing neither as a threat to nor as a "
             "business of the company" for k in ("K13", "K14", "K15")}
CLOUDN["K16"] = (f"the FY2016 10-K names cloud only as a technology Citi and its vendors use, among its operational and cyber risks ('{CLOUD16[0]}'; "
                 f"'{CLOUD16[1]}'), neither as a threat to nor as a business of the company")
# the 2015 themes, read on each 10-K's own words (the WFC 2014-2017 encoding, 'theme_text'): ECOMMERCE (live 2015-01-01), STREAMING
# (2015-08-04) and ENERGY_TRANSITION (2015-12-12)
ECOM13 = quote(F["K13"], "Citibank’s principal offerings include: Consumer finance, mortgage lending, and retail banking products and "
                         "services; investment banking, commercial banking, cash management, trade finance and e-commerce products and "
                         "services; and private banking products and services.")
CLIM = {k: quote(F[k], "Citigroup also has incorporated climate risk assessment and reporting criteria for certain obligors, as necessary.")
        for k in K}
ENER = {"K13": quote(F["K13"], "Citi has developed programs for its properties to achieve long-term energy efficiency objectives and reduce its "
                               "greenhouse gas emissions to lessen its impact on climate change."),
        "K14": quote(F["K14"], "There has recently been a focus on the energy sector, given the decline in oil prices during the latter part "
                               "of 2014. As of December 31, 2014, Citi’s total corporate credit exposure to the energy and energy-related "
                               "sector (see footnote 1 to the table above) was approximately $60 billion, with approximately $22 billion, "
                               "or 3%, of Citi’s total outstanding loans consisting of direct outstanding funded loans."),
        "K15": quote(F["K15"], "To the extent commodity prices remain at year-end 2015 levels, or deteriorate further, ICG expects to incur "
                               "additional loan loss reserve builds in its energy and energy-related portfolios, which could be significant, "
                               "and Citi’s corporate non-accrual loans could be negatively impacted."),
        "K16": quote(F["K16"], "Citi’s commercial banking business, reported within GCB retail banking, had total credit exposure to the "
                               "energy and energy-related sector of approximately $1.9 billion as of December 31, 2016")}
THEME = {}
for k in K:
    ec = (f"the FY{FY[k]} 10-K names e-commerce only among Citibank's own offerings ('{ECOM13}'), not physical retail or distribution"
          if k == "K13" else f"the FY{FY[k]} 10-K does not contain the word e-commerce (asserted)")
    THEME[k] = {
        "ECOMMERCE": ec + ", so a bank holding company is out of its scope",
        "STREAMING": f"the FY{FY[k]} 10-K names neither streaming nor online video (asserted), so it is out of scope",
        "ENERGY_TRANSITION": (f"Citigroup holds no reserves or refining of its own; the FY{FY[k]} 10-K names energy as a sector it lends to "
                              f"and assesses ('{ENER[k]}' '{CLIM[k]}'), a lender's exposure that reaches the provision and non-accrual "
                              "signals as credit costs, so it is out of scope (the WFC, TRGP and OKE reading)")}

# the one-offs each Q4 release lists, under the AAPL FY2002 test (each vintage names only what its own date allows)
CVA13 = quote(FPR["Q4 2013"], "Full year 2013 results included negative CVA/DVA of $342 million ($213 million after-tax), compared to negative "
                              "$2.3 billion ($1.4 billion after-tax) in the prior year.")
CRED13 = quote(FPR["Q4 2013"], "Fourth quarter 2013 results also included a $189 million after-tax benefit related to the divestiture of "
                               "Citi’s Credicard business in Brazil")
MORT14 = quote(FPR["Q4 2014"], "Citigroup full year 2014 results also included a charge of $3.8 billion ($3.7 billion after-tax) to settle RMBS "
                               "and CDO-related claims.")
TAX14 = quote(FPR["Q4 2014"], "In addition, Citigroup recorded a tax charge of $210 million in the first quarter of 2014 related to corporate "
                              "tax reforms enacted in two states, and a tax benefit of $176 million in the third quarter 2013 related to the "
                              "resolution of certain tax audit items.")
CVA15 = quote(FPR["Q4 2015"], "Full year 2015 results included CVA/DVA of $254 million ($162 million after-tax), compared to negative $390 "
                              "million (negative $240 million after-tax) in 2014.")
DVA16 = quote(FPR["Q1 2016"], "Effective January 1, 2016, Citigroup early adopted on a prospective basis the amendment in ASU No. 2016-01")
NORM0 = ("diluted EPS from income from continuing operations, each year from the latest filing that reports it, GAAP; a loss year has no "
         "P/E and is excluded, the latest one with its days out of the P/E window and an earlier one a gap (the MU and NEM rule); the "
         "releases' figures excluding CVA/DVA (the credit and debt valuation adjustments, marks recorded every quarter) also remove a "
         "recurring item, so none excludes only one-offs and none is used (the NEE and PEP 2008 core rule)")
NORMS = {
    "K13": NORM0 + ("; no year meets the AAPL FY2002 test (2013's listed items, the Credicard benefit and the Mexico fraud loss, are a "
                    "few percent of its income: '" + CRED13 + "', Q4 2013 release); FY13 as the 8-K of 2014-02-28 adjusted it for the fraud "
                    "loss and the 10-K prints it"),
    "K14": NORM0 + ("; no year meets the AAPL FY2002 test or its mirror: 2014's listed one-offs, '" + MORT14 + "' and '" + TAX14
                    + "', $3.9 billion after tax, are under its $7.5 billion of income from continuing operations (Q4 2014 release)"),
}
NORMS["K13R"] = NORMS["K13"] + (f"; the 8-K of 2014-06-13 re-files the FY2013 10-K's statements ('{RCL}'): revenues and operating expenses "
                                "for 2011-2013 from it (pre-tax income and EPS unchanged), earlier years from the latest filing that "
                                "reports them")
ASU14 = quote(doc_like(R["K14R"][0], "8-K__"), "In accordance with ASC 280, Segment Reporting, attached as Exhibit 99.02 to this Form 8-K "
                                                "are the historical audited consolidated financial statements for Citi’s Annual Report on "
                                                "Form 10-K for the fiscal year ended December 31, 2014 (2014 Form 10-K), conformed to "
                                                "reflect these reclassifications and accounting change.")
NORMS["K14R"] = NORMS["K14"] + (f"; the 8-K of 2015-05-27 ('{ASU14}') revises 2010-2014 for the adoption of ASU 2014-01 (investments in "
                                "qualified affordable housing projects): 2010-2014 from it, earlier years from the latest filing that "
                                "reports them")
NORMS["K15"] = NORMS["K14"] + f" ('{CVA15}', Q4 2015 release: 2015 lists no other item)"
NORMS["K16"] = NORMS["K15"] + (f"; from 2016 the DVA on fair value option liabilities leaves revenue ('{DVA16}', Q1 2016 release), as "
                               "published")


def vintage(k, prev):
    """A history vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no
    2014-2017 filing reports keeps the previous vintage's figure, source and date)."""
    y, by = (FY[k] if k in K else R[k][1]), PUBK[k]
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, (shrow, shv) = ANN[k]["summary"], ANN[k]["shares"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub, rev_src = {}, {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z] = round(sm["rev"][1][int(z)] / 1000, 3)
        else:
            assert z in prev["eps_normalized"] or z in prev.get("eps_excluded", {}), (k, z)
            if z in prev["eps_normalized"]:
                eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            else:                                   # a loss year the earlier vintage excluded keeps its figure and note
                eps[z], eps_src[z], eps_pub[z] = None, prev["eps_sources"][z], prev["eps_published"][z]
            rev[z] = prev["revenue_usd_b"][z]
            assert prev["revenue_sources"][z] == prev["eps_sources"][z]
        if int(z) in shv:
            sh[z], sh_src[z], sh_pub[z] = shv[int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[1:]))
    wk = {"K13R": "K13", "K14R": "K14"}.get(k, k)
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
            excluded[z] = (f"a loss ({ep(eps[z])} diluted from continuing operations, source {eps_src[z]}): no P/E, so it is excluded"
                           + (", as the latest year, its days out of the P/E window (the NKE FY2018 and XOM FY2020 rules)" if z == str(y)
                              else ", a gap: its days leave the P/E window and EPS growth is measured only between years in the history "
                                   "(the MU and NEM rule)"))
    for z in excluded:
        eps.pop(z)
    tlabel = "income tax benefit" if tax < 0 else "income taxes"
    rows = [sm[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps", "nii", "nonint")] + [shrow]
    v = dict(
        published=by, sources=[S[k]] + ([S[wk]] if wk != k else []) + [s for s in used if s not in (S[k], S[wk])], fy_label=lab,
        kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded=excluded, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=dict(eps_src), diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_credit_cost=r2(prov / rev_y * 100),
        prev_fy_sales_growth=r1(pct(sm["rev"][1][y - 1], rev_y)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} {tlabel} {mm(abs(tax))} on pre-tax {mm(pre)}",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: global consumer banking and cards, securities and banking, transaction services, wealth management",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest revenue, non-interest revenues; {lab} growth)",
        company="Citigroup Inc.", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORMS[k], cloud_note=CLOUDN[wk], theme_text=THEME[wk])
    return v


newV, prev = [], old["history_vintages"][-1]
for k in ("K13", "K13R", "K14", "K14R", "K15", "K16"):
    v = vintage(k, prev)
    newV.append(v)
    prev = v
assert [v["published"] for v in newV] == sorted(v["published"] for v in newV)
f["history_vintages"] = old["history_vintages"] + newV

# ── prints: each financial data supplement's quarterly columns, located by the page header ───────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def header(fp, i):
    """The quarter header above row i: [(q, year)] of the quarterly columns, and the year-line tokens (to find the full-year columns)."""
    L = lines(fp)
    for j in range(i - 1, max(i - 60, 0), -1):
        toks = [t.strip() for t in L[j].split("|")]
        qs = []
        for t in toks:              # '1Q' (the statements) or 'March 31,' (the balance sheet pages)
            mq = re.fullmatch(r"([1-4])Q", t) or re.fullmatch(r"(March 31|June 30|September 30|December 31),?", t)
            if not mq:
                break
            qs.append(int(t[0]) if t[1] == "Q" else {"March 31": 1, "June 30": 2, "September 30": 3, "December 31": 4}[mq.group(1)])
        if len(qs) >= 5:
            yt = [t.strip() for t in L[j + 1].split("|")]
            ys = [int(re.match(r"\d{4}", t).group(0)) for t in yt[:len(qs)]]
            return list(zip(qs, ys)), yt
    raise AssertionError((fp, i))


def qcols(fp, rx, start=0, stop=None):
    """The first row matching rx after `start`: (row, {(q, year): value}, values after the quarter columns, the header's year line)."""
    L = lines(fp)
    stop = len(L) if stop is None else stop
    txt = lambda j: L[j] if "|" in L[j] or j + 1 >= len(L) else L[j] + " " + L[j + 1]
    i = [j for j in range(start, stop) if re.match(rx, txt(j))][0]
    hd, yt = header(fp, i)
    row = txt(i)
    c = cells(row)
    vals = c[:len(hd)]
    assert None not in vals, (fp, row)
    CHECK.setdefault(fp, []).append(row)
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
    h = first(fq, r"^CONSOLIDATED STATEMENT OF INCOME")
    out = {}
    for m, rx, v in (("revenue", r"Total revenues, net of interest expense \|", raw["revenue_m"]),
                     ("provision", r"Total provisions for credit losses and for benefits and claims \|", raw["provision_m"]),
                     ("expense", r"Total operating expenses( \(\d\))* \|", raw["expense_m"]),
                     ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|", raw["pretax_m"])):
        row = [x for x in L[h:h + 120] if re.match(rx, x, re.I)][0]
        if cells(row)[0] != v:
            out[m] = (cells(row)[0], v)
    return out


NOTES = {
    "Q4 2013": ("the quarter includes the Credicard divestiture's benefit and CVA/DVA, as published; EPS is GAAP", [CRED13]),
    "Q2 2014": ("the quarter includes the mortgage settlement charge (legal expenses and a provision), as published; EPS is GAAP",
                ["Second quarter 2014 results included the impact of a $3.8 billion charge ($3.7 billion after-tax) to settle RMBS and "
                 "CDO-related claims"]),
    "Q4 2014": ("the quarter includes $3.5 billion of legal and related expenses and repositioning charges, as published; EPS is GAAP",
                ["Legal and related expenses and repositioning charges totaled $3.5 billion in the current quarter, compared to $1.0 "
                 "billion in the prior year period."]),
    "Q1 2016": ("from 2016 the DVA on Citigroup's fair value option liabilities is in other comprehensive income, not revenue, as "
                "published; the year-ago quarter keeps it", [DVA16]),
}
prints = []
for q, fp in FSUP.items():
    qn, fy = int(q[1]), int(q[3:])
    L = lines(fp)
    i0 = [j for j, x in enumerate(L) if x.startswith("Total revenues, net of interest expense |")][0]
    st = {m: qcols(fp, rx, i0, i0 + 40) for m, rx in (
        ("rev", r"Total revenues, net of interest expense \|"),
        ("prov", r"Total provisions for credit losses and for benefits and claims \|"),
        ("opex", r"Total operating expenses \|"),
        ("pretax", r"Income (\(Loss\) )?from Continuing Operations before Income Taxes \|"),
        ("tax", r"Provision \(benefits\) for income taxes \|"))}
    idl = [j for j, x in enumerate(L) if x.startswith("Diluted Earnings Per Share")][0]
    st["eps"] = qcols(fp, r"Income (\(Loss\) )?from Continuing Operations( \(\d\))* \|", idl, idl + 2)
    st["shares"] = qcols(fp, r"Average Diluted \|", idl, idl + 12)
    st["loans"] = qcols(fp, r"Loans, net of unearned income \|")
    ina = [j for j, x in enumerate(L) if x.startswith("Non-Accrual Assets (NAA)")][0]
    st["corp"] = qcols(fp, r"Corporate Non-Accrual Loans \|", ina, ina + 3)
    st["cons"] = qcols(fp, r"Consumer Non-Accrual (Basis )?Loans \|", ina, ina + 4)
    st["nal"] = qcols(fp, r"Non-Accrual Loans \(NAL\) \|", ina, ina + 5)
    tr = [x for x in L if re.match(r"((Estimated )?Basel III )?Tier 1 Capital Ratio\s*(\(\d\)\s*)*\|", x)][0]
    tlab = re.sub(r"\s*(\(\d\)\s*)*$", "", tr.split("|")[0]).strip()
    itr = L.index(tr)
    hd, _ = header(fp, itr)
    tier = dict(zip(hd, [float(c) for c in re.findall(r"(\d+\.\d+)", tr.split("|", 1)[1])]))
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
        if q == "Q3 2014":                      # the 8-K of 2014-10-30 adjusts the quarter; its 10-Q, the same evening, prints it so
            assert set(diffs) == {"expense", "pretax"}, diffs
        else:
            assert not diffs, (q, diffs)        # every other 10-Q's quarter matches its release on the statement rows (checked)
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    assert "before the open" in filed, (q, filed)
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][cur], eps_q_prior=v["eps"][ago],
             diluted_shares_m=v["shares"][cur], tier1=tier[cur], npa_b=round(raw["npa_m"] / 1000, 3), sales_b=round(raw["revenue_m"] / 1000, 3),
             release=rel, release_time=f"before the open on {rel}: 8-K {filed}", period_end=f"{fy}-{PE[qn]}",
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
        fa = dict(fy=fy, fy_label=lab, eps_normalized=eps, revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
                  normalization_note=f"{lab} {ep(eps)}, diluted EPS from continuing operations, GAAP ({q} release)",
                  op_margin=m_, op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  credit_cost=r2(prov / rv * 100), sales_growth=r1(pct(rv0, rv)), tax_rate=round(tax / pre, 4),
                  tax_note=f"{lab} {'income tax benefit' if tax < 0 else 'income taxes'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                  rows=[st[m][0] for m in ("rev", "prov", "pretax", "tax", "eps", "shares")])
        assert eps > 0, q
        # the year before as this release prints it, against the vintage in force: a year a release republishes on a new basis
        # restates it from the release until the next 10-K ('restates' and 'restates_revenue', the CB, LMT and JPM encodings)
        vin = [x for x in f["history_vintages"] if x["published"] <= pub][-1]
        e0, r0 = fyv["eps"][0], fyv["rev"][0]
        y0 = str(fy - 1)
        RESTATE_WHY = {2015: "on the adoption of ASU 2014-01 (investments in qualified affordable housing projects) from 2015-01-01, "
                             "applied to the prior years"}
        if round(vin["eps_normalized"][y0], 2) != e0:
            fa["restates"] = {y0: e0}
            fa["restates_note"] = (f"FY{(fy - 1) % 100:02d} {ep(e0)} as the {q} release prints it {RESTATE_WHY[fy]} (the vintage's "
                                   f"{ep(vin['eps_normalized'][y0])}: the release's figure in force until the next 10-K)")
        if abs(vin["revenue_usd_b"][y0] - r0 / 1000) > 0.0006:
            fa["restates_revenue"] = {y0: round(r0 / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{(fy - 1) % 100:02d} revenues {mm(r0)} as the {q} release prints them {RESTATE_WHY[fy]} "
                                           f"(the vintage's {mm(vin['revenue_usd_b'][y0] * 1000)}), until the next 10-K")
        p["fy_actual"] = fa
    prints.append(p)
PR = {p["quarter"]: p for p in prints}

# ── Q3 2014, adjusted by the 8-K of 2014-10-30 (after the close: 2014-10-31), which names the quarter's lines ("Operating expenses |
#    12,355 | 600 | 12,955"); its 10-Q, accepted the same evening, prints the quarter so (asserted): from that date the print is the
#    adjusted quarter ('restated', the JPM encoding; the WFC 2016 reading of an 8-K that names the line) ──────────────────────────
p = PR["Q3 2014"]
QA3 = doc_like(QADJ3, "EX-99.01__")
L = lines(QA3)
ia = [j for j, x in enumerate(L) if x.startswith("In millions of dollars, except per-share amounts and ratios | 3Q14")][0]
a3 = {m: rrow(QA3, rx, ia, ia + 20, 3) for m, rx in (
    ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
    ("pretax", r"Income from continuing operations before income taxes \|"), ("tax", r"Income taxes \|"))}
ie = [j for j in range(ia, ia + 30) if L[j] == "Diluted earnings per share"][0]
a3["eps"] = rrow(QA3, r"Income from continuing operations \|", ie, ie + 2, 3)
assert a3["opex"][1][0] == p["raw"]["expense_m"] and a3["pretax"][1][0] == p["raw"]["pretax_m"] and a3["eps"][1][0] == p["eps_q"]
assert a3["rev"][1][2] == p["raw"]["revenue_m"]
raw3 = dict(p["raw"], expense_m=a3["opex"][1][2], pretax_m=a3["pretax"][1][2])
assert tenq_check("Q3 2014", raw3) == {}, tenq_check("Q3 2014", raw3)
cc, cc0 = raw3["provision_m"] / raw3["revenue_m"] * 100, raw3["provision_prior_m"] / raw3["revenue_prior_m"] * 100
pm, pm0 = raw3["pretax_m"] / raw3["revenue_m"] * 100, raw3["pretax_prior_m"] / raw3["revenue_prior_m"] * 100
W3 = quote(QA3, "New York — Citi announced today that it is adjusting downward its third quarter 2014 financial results, from those reported "
                "on October 14, 2014, due to a $600 million increase in legal accruals.")
p["restated"] = [dict(published=PUB("QADJ3"), source=S["QADJ3"], raw=raw3,
                      **{kk: p[kk] for kk in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "npa_pct", "loans_pct", "npa_gap_pp")},
                      pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                      expense_pct=r1(pct(raw3["expense_prior_m"], raw3["expense_m"])),
                      expense_gap_pp=r1(pct(raw3["expense_prior_m"], raw3["expense_m"]) - pct(raw3["revenue_prior_m"], raw3["revenue_m"])),
                      eps_q=a3["eps"][1][2],
                      eps_note=f"diluted EPS from continuing operations {ep(a3['eps'][1][2])} vs {ep(p['eps_q_prior'])}, GAAP, as adjusted by the "
                               f"8-K of 2014-10-30 ('{W3}'; {ep(p['eps_q'])} as released)",
                      shares_note=p["shares_note"].replace(f"operating expenses ${p['raw']['expense_m']:,.0f}M",
                                                           f"operating expenses ${raw3['expense_m']:,.0f}M (as adjusted)"),
                      rows=[a3[m][0] for m in ("rev", "opex", "pretax", "tax", "eps")])]
assert "(as adjusted)" in p["restated"][0]["shares_note"]
assert PUB("QADJ3") == published(TENQ["Q3 2014"])[0] == "2014-10-31"


# ── each 10-K's selected quarterly financial data against its Q4 release: a quarter the 10-K prints differently takes the 10-K's
#    figures from its date ('restated', the JPM encoding: a quarter from the latest filing that reports it) ──────────────────────
def k_quarter(k):
    fp = F[k]
    L = lines(fp)
    i = [j for j, x in enumerate(L) if x.startswith("In millions of dollars, except per share amounts | Fourth")][-1]
    out = {m: rrow(fp, rx, i, i + 12, 8) for m, rx in (
        ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
        ("prov", r"Provisions for credit losses and for benefits and claims \|"),
        ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|"))}
    idq = [j for j in range(i, i + 30) if L[j] == "Diluted"][0]
    out["eps"] = rrow(fp, r"Income (\(loss\) )?from continuing operations \|", idq, idq + 2, 8)
    return out


QADJ_DOC = doc_like(QADJ, "EX-99.01__")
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
    # the year-ago quarter as each 10-K prints it equals its release's year-ago column but for the FY2014 10-K's $1 million rounding of
    # Q4 2013's expense and pre-tax lines (asserted; the print keeps its release's own columns)
    assert all(abs(a_ - b_) <= 1.0 for a_, b_ in diff0.values()) and (not diff0 or k == "K14"), (k, diff0)
    if fy != 2013:
        assert not diff, (k, diff)                      # the 10-K prints the fourth quarter as released (checked)
        continue
    # FY2013: the 8-K of 2014-02-28 (before the open) adjusts the year for the fraud loss in Mexico, stating the year only; the
    # FY2013 10-K (2014-03-03, before the open) then prints the quarter with the charge (the C 2010-2013 encoding of FY2011)
    assert set(diff) == {"opex", "pretax", "eps"}, diff
    L = lines(QADJ_DOC)
    ia = [j for j, x in enumerate(L) if x.startswith("In millions of dollars, except per-share amounts and ratios | 2013 As previously reported")][0]
    adj = {m: rrow(QADJ_DOC, rx, ia, ia + 30, 3) for m, rx in (
        ("rev", r"Revenues, net of interest expense \|"), ("opex", r"Operating expenses \|"),
        ("prov", r"Provisions for credit losses and for benefits and claims \|"),
        ("pretax", r"Income from continuing operations before income taxes \|"), ("tax", r"Income taxes \|"))}
    ide = [j for j in range(ia, ia + 40) if L[j] == "Diluted earnings per share"][0]
    adj["eps"] = rrow(QADJ_DOC, r"Income from continuing operations \|", ide, ide + 2, 3)
    fa = p["fy_actual"]
    assert adj["eps"][1][0] == fa["eps_normalized"] and adj["rev"][1][0] == fa["revenue_usd_b"] * 1000, (adj["eps"], fa["eps_normalized"])
    W1 = quote(QADJ_DOC, "Citi announced today that it is adjusting downward its fourth quarter and full year 2013 financial results, from "
                         "those reported on January 16, 2014, by an estimated $235 million after-tax ($360 million pre-tax) as a result of a "
                         "fraud recently discovered in its subsidiary in Mexico.")
    rv, pre, tax, prov, eps = adj["rev"][1][2], adj["pretax"][1][2], adj["tax"][1][2], adj["prov"][1][2], adj["eps"][1][2]
    # the quarter's adjustment is the year's (the fraud loss is booked in the fourth quarter): the 10-K's quarter differs from the release
    # by exactly the 8-K's $360 million of expense (asserted)
    assert v10["opex"][0] - rel["opex"] == adj["opex"][1][1] == -(v10["pretax"][0] - rel["pretax"]), (v10, rel)
    fa8 = {kk: vv for kk, vv in fa.items() if kk != "rows"}
    m_ = r2(pre / rv * 100)
    fa8.update(eps_normalized=eps, normalization_note=f"FY13 {ep(eps)}, diluted EPS from continuing operations, GAAP, as adjusted by the 8-K "
                                                      f"of 2014-02-28 ('{W1}'; {ep(fa['eps_normalized'])} as the Q4 2013 release reported it)",
               op_margin=m_, op_margin_note=f"FY13 income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} (the 8-K of 2014-02-28, as adjusted)",
               pretax_margin=m_, pretax_margin_note=f"FY13 income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} (the 8-K of 2014-02-28, as adjusted)",
               credit_cost=r2(prov / rv * 100), tax_rate=round(tax / pre, 4),
               tax_note=f"FY13 income taxes {mm(abs(tax))} on pre-tax {mm(pre)} (as adjusted)")
    der = {kk: p[kk] for kk in ("sales_pct", "seq_pct", "credit_cost", "credit_cost_bp", "pretax_margin", "pretax_margin_bp", "expense_pct",
                                "expense_gap_pp", "npa_pct", "loans_pct", "npa_gap_pp")}
    rs0 = dict(published=PUB("QADJ"), source=S["QADJ"], raw=dict(p["raw"]), **der, fy_actual=fa8,
               rows=[adj[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps")])
    raw10 = dict(p["raw"], expense_m=v10["opex"][0], pretax_m=v10["pretax"][0])
    assert raw10["revenue_m"] == v10["rev"][0] and raw10["provision_m"] == v10["prov"][0]
    cc, cc0 = raw10["provision_m"] / raw10["revenue_m"] * 100, raw10["provision_prior_m"] / raw10["revenue_prior_m"] * 100
    pm, pm0 = raw10["pretax_m"] / raw10["revenue_m"] * 100, raw10["pretax_prior_m"] / raw10["revenue_prior_m"] * 100
    der10 = dict(der, credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                 expense_pct=r1(pct(raw10["expense_prior_m"], raw10["expense_m"])),
                 expense_gap_pp=r1(pct(raw10["expense_prior_m"], raw10["expense_m"]) - pct(raw10["revenue_prior_m"], raw10["revenue_m"])))
    rs = dict(published=PUB(k), source=S[k], raw=raw10, **der10, eps_q=v10["eps"][0], eps_q_prior=v10["eps"][4], fy_actual=fa8,
              eps_note=f"diluted EPS from continuing operations {ep(v10['eps'][0])} vs {ep(v10['eps'][4])}, GAAP (the FY2013 10-K's quarter, "
                       "with the fraud loss in Mexico)",
              shares_note=(f"diluted shares {p['diluted_shares_m']:,.1f}M; Tier 1 capital ratio {p['tier1']:.2f}% (the supplement's 'Tier 1 Capital Ratio'); "
                           f"operating expenses ${raw10['expense_m']:,.0f}M vs ${raw10['expense_prior_m']:,.0f}M (the FY2013 10-K's quarter)"),
              rows=[x[0] for x in kq.values()])
    p["restated"] = [rs0, rs]
    # the revised supplement furnished the same morning (8-K of 2014-03-03, after the 10-K) prints the quarter as the 10-K does (asserted)
    fq = doc_like(QSUP, "EX-99.01__")
    Lq = lines(fq)
    iq = [j for j, x in enumerate(Lq) if x.startswith("Total revenues, net of interest expense |")][0]
    ro = qcols(fq, r"Total operating expenses \|", iq, iq + 40)[1]
    assert ro[(4, 2013)] == v10["opex"][0], (ro, v10["opex"][0])

# ── the 8-Ks that change no figure the models read ──────────────────────────────────────────────────────────────────────
NOCH = []
for a, dte in REVSUP.items():
    fp = doc_like(a, "8-K__")
    m = re.search(r"Attached hereto as Exhibit 99\.1 is [^.]*\.", norm(" ".join(lines(fp))))
    NOCH.append(dict(published=published(a)[0], note=f"'{quote(fp, m.group(0).strip())}' (the 8-K of {dte}: a revised historical "
                                                       "supplement reclassifying segments, each later release printing its own year-ago "
                                                       "columns; not a vintage)"))
SEGQ = quote(doc_like(SEG17, "8-K__"), "Citi’s consolidated results remain unchanged for all periods presented as a result of these "
                                       "reclassifications.")
# the conformed statements equal the FY2016 10-K's (asserted), so the 8-K is not a vintage
st17 = statement(doc_like(SEG17, "EX-99.02__"), 2016)
for z in (2014, 2015, 2016):
    for m in ("rev", "opex", "prov", "pretax", "eps"):
        assert st17[m][1][z] == ANN["K16"]["summary"][m][1][z], (m, z)
st16 = statement(doc_like(SEG16, "EX-99.02__"), 2015)
for z in (2013, 2014, 2015):
    for m in ("rev", "opex", "prov", "pretax", "eps"):
        assert st16[m][1][z] == ANN["K15"]["summary"][m][1][z], (m, z)
SEGQ16 = quote(doc_like(SEG16, "8-K__"), "Citi’s consolidated results remain unchanged for all periods presented as a result of these "
                                         "reclassifications.")
NOCH.append(dict(published=published(SEG16)[0], note=f"'{SEGQ16}' (the 8-K of 2016-06-17: the FY2015 10-K's statements conformed for "
                                                     "the 2016 realignment; every consolidated figure the models read equal, so not a "
                                                     "vintage)"))
NOCH.append(dict(published=published(SEG17)[0], note=f"'{SEGQ}' (the 8-K of 2017-06-16: the FY2016 10-K's statements conformed for "
                                                      "Citi Holdings in Corporate/Other; every consolidated figure the models read equal, "
                                                      "so not a vintage)"))

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
CC = {key: quote(doc_like(a, "8-K__"), s) for key, a, s in (
    ("CCAR14", CCAR["CCAR14"], "These include a $1.2 billion common stock repurchase program and a common stock dividend of $0.01 per share "
                               "per quarter."),
    ("CCAR15", CCAR["CCAR15"], "The planned capital actions include an increase of Citi’s quarterly common stock dividend to $0.05 per share "
                               "(subject to quarterly approval by Citi’s Board of Directors)"),
    ("CCAR16", CCAR["CCAR16"], "The planned capital actions include an increase of Citi’s quarterly common stock dividend to $0.16 per share "
                               "(subject to quarterly approval by Citi’s Board of Directors)"),
    ("CCAR17", CCAR["CCAR17"], "The planned capital actions include an increase of Citi’s quarterly common stock dividend to $0.32 per share "
                               "(subject to quarterly approval by Citi’s Board of Directors)"))}
DQ = {"DIV15": (0.05, "Common dividends declared were $0.01 per share in the first quarter and $0.05 in the second quarter of 2015", "CCAR15",
                "Q2 2015 10-Q"),
      "DIV16": (0.16, "Common dividends declared were $0.05 per share in the first and second quarters and $0.16 per share in the third "
                      "quarter of 2016", "CCAR16", "Q3 2016 10-Q"),
      "DIV17": (0.32, "Common dividends declared were $0.16 per share in the first and second quarters and $0.32 per share in the third "
                      "quarter of 2017.", "CCAR17", "Q3 2017 10-Q")}
DACC = {"DIV15": TENQ["Q2 2015"], "DIV16": TENQ["Q3 2016"], "DIV17": TENQ["Q3 2017"]}
f["dividends"] = list(old["dividends"])
for key, (rate, s_, cc, lab) in DQ.items():
    s_ = quote(doc_like(DACC[key], "10-Q__"), s_)
    f["dividends"].append(dict(published=PUB(key), quarterly=rate, source=S[key],
                               note=f"${rate:.2f} a quarter: '{s_}' ({lab}, the first filing that states it as declared; the CCAR 8-K gave it as "
                                    f"an intention: '{CC[cc]}')"))
NOCH.append(dict(published=published(CCAR["CCAR14"])[0], note=f"'{CC['CCAR14']}' (8-K of 2014-03-26: the Federal Reserve's objection to the "
                                                               "2014 capital plan; the $0.01 rate unchanged)"))

# ── the releases and 8-Ks give no revenue, EPS or margin outlook in numbers: the targets are returns and efficiency ratios and a quarter
#    in progress's estimated charges (cost components), quoted, not encoded (the WFC 'no_guide' record) ──────────────────────────────
NG = [("Q4 2013", quote(FPR["Q4 2013"], "We enter 2014 as a strong and stable institution that is committed to achieving our 2015 financial "
                                        "targets and our objective of returning capital to our shareholders."), "words; the targets are not in "
                                        "a filing of the period"),
      ("CHG14", quote(doc_like(CHG14, "8-K__"), "On December 9, 2014, Citi announced that it expects to incur legal and related charges of "
                                                "approximately $2.7 billion and repositioning costs of approximately $800 million in the "
                                                "fourth quarter of 2014."), "cost components of a quarter in progress, which method r2 has no "
                                                "input for"),
      ("Q3 2015", quote(FPR["Q3 2015"], "We remain on track to deliver our full-year efficiency and ROA targets."), "words: an efficiency "
                                        "ratio and a return on assets, not a revenue, EPS or margin guide"),
      ("Q3 2017", quote(FPR["Q3 2017"], "We made further progress towards the targets we discussed on investor day in terms of ROTCE, 9.8% "
                                        "ex-DTA year-to-date, and efficiency ratio, 57% year-to-date."), "a return on tangible common equity "
                                        "and an efficiency ratio, actuals against targets given at an investor day not filed")]
f["no_guide"] = list(old["no_guide"]) + [dict(published=published(CHG14 if k == "CHG14" else REL[k])[0],
                                              source=(S[k] if k in S else None), note=f"'{q}': {why}") for k, q, why in NG]
f["no_change_8k"] = list(old["no_change_8k"]) + sorted(NOCH, key=lambda x: x["published"])

f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints
for key in ("_doc", "ticker", "guides", "events", "company_names", "listings", "distributions", "rule_t", "no_dividend_fact",
            "fiscal_calendar", "price_basis", "splits"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends", "no_guide", "no_change_8k"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "C.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_c_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print("vintage", v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["tax_rate"])
    print("   rev", v["revenue_usd_b"])
    print("   shares", v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates"),
          p.get("fy_actual", {}).get("restates_revenue"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
