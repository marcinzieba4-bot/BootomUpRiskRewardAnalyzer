#!/usr/bin/env python3
"""Extend retro/facts/C.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_c.py, gen_c_1013.py, gen_c_1417.py and gen_c_1821.py: each figure from its own row by label (the row
is kept), every rate computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings
accepted on or before 2026-12-11 are read. C's last range. Run (the downloads, CIK 831001):

    edgar.py index 831001 <dir>
    edgar.py fetch 831001 <dir> --from 2022-01-01 --to 2026-12-13 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/c/gen_c_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/C.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_c_2226.json

--facts-in is the 2008-2021 sheet gen_c_1821.py writes (default: retro/facts/C.json, which must then hold 2008-2021 only). A year no
2022-2026 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest filing that
reports it).

What is new in the range's filings, and how it is read (retro/README.md, "C 2022-2026"):
  - the FY2021 10-K reclassifies deposit insurance expenses from interest expense to operating expenses "for all periods presented"
    (revenues and expenses rise by the same amounts, pre-tax income unchanged): 2017-2021 from it as published, 2012-2016 carried (a
    seam), and the Q4 2021 release, which prints 2020 on the new basis first, restates FY2020's revenue from its date
    ('restates_revenue', the JPM encoding);
  - from the FY2022 10-K no 10-K prints selected quarterly data, so each 10-K's year is compared with its Q4 release's year (equal on
    every line, asserted): no fourth quarter is restated;
  - the releases print quarters excluding divestiture-related impacts and notable items, never a year but FY2025, which the Q4 2025
    supplement prints excluding the Banamex goodwill impairment and the Russia loss on sale ($7.97; GAAP $6.99): the ACN rule as
    decided for C in 2008; FY2023's figure excluding notable items and divestiture-related impacts ($6.44, the FY2023 10-K) also removes
    a transfer-risk reserve build, a lender's credit cost (the C 2020 reading), so FY2023 stays GAAP;
  - no release, 10-K, 10-Q or 8-K of the range gives a revenue, EPS or margin guide in numbers ('no_guide');
  - CRYPTO is acknowledged from the FY2021 10-K's competition risk factor ('crypto_quote', the JPM and WFC encoding); GENAI and GLP1 are
    read on each 10-K's words ('theme_text');
  - the Friday earnings 8-Ks accepted during the session date their own week (the SCHW rule).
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/C.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/C.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_c_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-11"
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
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2021 only"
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
    """A row on its non-empty cells (a cell holding only zero-width spaces, with or without blanks between them, is empty)."""
    return " | ".join(t for t in (x.strip().strip(ZW).strip() for x in merged(r).split("|")) if t.replace(ZW, "").strip())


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
K = {"K21": "0000831001-22-000036", "K22": "0000831001-23-000037", "K23": "0000831001-24-000033", "K24": "0000831001-25-000067",
     "K25": "0000831001-26-000011"}
FY = {"K21": 2021, "K22": 2022, "K23": 2023, "K24": 2024, "K25": 2025}
F = {k: doc_like(a, "10-K") for k, a in K.items()}
REL = {"Q4 2021": "0001104659-22-004263", "Q1 2022": "0001104659-22-045734", "Q2 2022": "0001104659-22-080048",
       "Q3 2022": "0001104659-22-108679", "Q4 2022": "0001104659-23-003663", "Q1 2023": "0001104659-23-045385",
       "Q2 2023": "0001104659-23-081050", "Q3 2023": "0001104659-23-108987", "Q4 2023": "0001104659-24-003564",
       "Q1 2024": "0001104659-24-046583", "Q2 2024": "0001104659-24-079431", "Q3 2024": "0001104659-24-108431",
       "Q4 2024": "0001104659-25-003638", "Q1 2025": "0001104659-25-034974", "Q2 2025": "0001410578-25-001455",
       "Q3 2025": "0001104659-25-099097", "Q4 2025": "0001104659-26-003604", "Q1 2026": "0001104659-26-042942",
       "Q2 2026": "0001104659-26-083383", "Q3 2026": "0001104659-26-115323"}
TENQ = {"Q1 2022": "0000831001-22-000056", "Q2 2022": "0000831001-22-000111", "Q3 2022": "0000831001-22-000146",
        "Q1 2023": "0000831001-23-000055", "Q2 2023": "0000831001-23-000097", "Q3 2023": "0000831001-23-000132",
        "Q1 2024": "0000831001-24-000051", "Q2 2024": "0000831001-24-000100", "Q3 2024": "0000831001-24-000134",
        "Q1 2025": "0000831001-25-000086", "Q2 2025": "0000831001-25-000131", "Q3 2025": "0000831001-25-000154",
        "Q1 2026": "0000831001-26-000019", "Q2 2026": "0000831001-26-000045", "Q3 2026": "0000831001-26-000056"}
FSUP = {q: doc_like(a, "EX-99.2") for q, a in REL.items()}
FPR = {q: doc_like(a, "EX-99.1") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q") for q, a in TENQ.items()}
for q in REL:          # the release is exhibit 99.1 and the financial data supplement exhibit 99.2 in every earnings 8-K (asserted)
    assert "For Immediate Release" in flat(FPR[q]) and "CITIGROUP CONSOLIDATED STATEMENT OF INCOME" in flat(FSUP[q]).upper(), q
# the 8-Ks that recast earlier periods for segment changes only (consolidated figures unchanged, asserted below): no vintage
RECAST = {"RC22A": ("0001104659-22-028867", "EX-99.1"), "RC22B": ("0001104659-22-045107", "EX-99.1"),
          "RC22K": ("0000831001-22-000059", "8-K"), "RC24": ("0001104659-24-002981", "EX-99.1"),
          "RC26": ("0001104659-26-039663", "EX-99.1")}
PRE23 = "0001104659-24-002981"         # 8-K (Items 2.02, 7.01) of 2024-01-10: the fourth quarter 2023 notable items, ahead of the release
MEX22 = "0001410578-22-000010"         # 8-K (Item 8.01) of 2022-01-11: the intended exit from Citibanamex's consumer and SBMM businesses
RUS22 = "0001410578-22-002736"         # 8-K (Item 8.01) of 2022-08-25: the Russia consumer and local commercial banking wind-down
BANAMEX25 = "0001104659-25-092977"     # 8-K (Items 2.06, 8.01) of 2025-09-24: the 25% Banamex stake sale and the goodwill impairment
RUS25 = "0001104659-25-124865"         # 8-K (Item 8.01) of 2025-12-29: the plan to sell AO Citibank (Russia)
CCAR = {"CCAR22": "0001104659-22-074860", "CCAR23": "0001410578-23-001468", "CCAR24": "0001410578-24-001065",
        "CCAR25": "0001104659-25-064857"}
DIVQ = {"DIV23": ("Q2 2023", 0.53), "DIV24": ("Q2 2024", 0.56), "DIV25": ("Q2 2025", 0.60), "DIV26": ("Q2 2026", 0.67)}

# ── sources, numbered in publication order from C105 ─────────────────────────────────────────────────────────
SRC, S, items = {}, {}, []
for q, a in REL.items():
    items.append((q, a, f"Citigroup {q} earnings release and financial data supplement (8-K exhibits 99.1 and 99.2)", HTM(FSUP[q]),
                  f"{q}: the statement of income, the balance sheet loans, the non-accrual loans and the Tier 1 ratio by quarter"
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Citigroup Inc. FY{y} 10-K", HTM(F[k]),
                  f"the five-year summary ({y - 4}-{y}) and the EPS note's diluted shares ({y - 2}-{y}): the FY{y % 100:02d} history "
                  "vintage; the business, risk factor, listing and theme sentences"))
for key, (q, rate) in DIVQ.items():
    items.append((key, TENQ[q], f"Citigroup Inc. {q} 10-Q", HTM(FTENQ[q]), "the quarterly common stock dividend declared"))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[1:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"C{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]

# ── annual: the five-year summary and the EPS note ─────────────────────────────────────────────────────────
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


FN = r"(\s*\(\d\))*"                  # a footnote mark after a label ('Operating expenses(1)')
SPEC = {"nii": rf"net interest (revenue|income){FN} \|", "nonint": rf"non-interest revenues?{FN} \|",
        "rev": rf"revenues, net of interest expense{FN} \|", "opex": rf"operating expenses{FN} \|",
        "prov": rf"provisions( \(release\))? for credit losses and for benefits and claims{FN} \|",
        "pretax": rf"income (\(loss\) )?from continuing operations before income taxes{FN} \|",
        "tax": rf"income taxes( \(benefits\))?{FN} \|"}


def summary(fp, y):
    """A five-year summary of selected financial data ("SUMMARY OF SELECTED FINANCIAL DATA", every 10-K of the range): measure ->
    (row, {year: value})."""
    L = lines(fp)
    i0 = [i for i, x in enumerate(L) if re.match(r"SUMMARY OF SELECTED FINANCIAL DATA", x.upper())
          and any(len(YEARRX.findall(L[j])) >= 5 for j in range(i + 1, min(i + 4, len(L))))][0]
    ih = [j for j in range(i0 + 1, i0 + 4) if len(YEARRX.findall(L[j])) >= 5][0]
    ys = [int(m.group(0)) for m in YEARRX.finditer(L[ih])][:5]
    assert ys == list(range(y, y - 5, -1)), (fp, ys)
    out = {m: rrow(fp, rx, ih, ih + 15, 5) for m, rx in SPEC.items()}
    idl = [j for j in range(ih, ih + 60) if re.match(r"diluted( ?\(\d\))*:?$", cl(L[j]), re.I)][0]
    out["eps"] = rrow(fp, r"income (\(loss\) )?from continuing operations \|", idl, idl + 2, 5)
    out["eps_ni"] = rrow(fp, r"net income (\(loss\) )?\|", idl, idl + 3, 5)
    res = {m: (row, dict(zip(ys, v))) for m, (row, v) in out.items()}
    for z in ys:            # the components add to the total, and the pre-tax line to its parts (checked)
        assert abs(res["nii"][1][z] + res["nonint"][1][z] - res["rev"][1][z]) < 1.5, (fp, z)
        assert abs(res["rev"][1][z] - res["opex"][1][z] - res["prov"][1][z] - res["pretax"][1][z]) < 1.5, (fp, z)
    return res


def eps_note_shares(fp, y):
    """The EPS note's adjusted weighted average diluted shares (three years)."""
    for x in lines(fp):
        if re.match(r"adjusted weighted(-| )average common shares outstanding applicable to diluted EPS", cl(x), re.I):
            v = cells(x)[:3]
            if None not in v and len(v) == 3 and all(z > 1000 for z in v):
                CHECK.setdefault(fp, []).append(x)
                return x, dict(zip([y, y - 1, y - 2], v))
    raise AssertionError((fp, "shares"))


ANN = {k: dict(summary=summary(F[k], FY[k]), shares=eps_note_shares(F[k], FY[k])) for k in K}
PUBK = {k: PUB(k) for k in ANN}
# the FY2021 10-K reclassifies deposit insurance expenses for all periods presented: revenues and operating expenses rise by the same
# amounts, pre-tax income and EPS do not move (asserted against the FY2020 vintage for 2017-2020)
RECL = quote(F["K21"], "During the fourth quarter of 2021, Citi reclassified deposit insurance expenses from Interest expense to Other operating "
                       "expenses for all periods presented.")
RECLA = quote(F["K21"], "Amounts reclassified for each year were $1,207 million for 2021, $1,203 million for 2020, $781 million for 2019, $1,182 "
                        "million for 2018 and $1,249 million for 2017.")
K20V = old["history_vintages"][-1]
assert K20V["fy_label"] == "FY20" and K20V["published"] == "2021-03-01"
for z, amt in ((2017, 1249), (2018, 1182), (2019, 781), (2020, 1203)):
    s21 = ANN["K21"]["summary"]
    assert round(s21["rev"][1][z] - K20V["revenue_usd_b"][str(z)] * 1000) == amt, z
    assert round(s21["eps"][1][z], 2) == (K20V["eps_normalized"][str(z)] if z not in (2017, 2018) else s21["eps"][1][z]), z
# each later 10-K prints the earlier years as the one before it did (asserted: no restatement of revenue, pre-tax income or EPS), but
# the FY2025 10-K, which moves certain transaction processing fees from operating expenses to contra-revenue from 2025 and conforms
# 2021-2024: revenues and operating expenses fall by the same amounts, pre-tax income and EPS do not move (asserted)
RECL25 = quote(F["K25"], "Effective January 1, 2025, certain transaction processing fees paid by Citi, primarily to credit card networks, reported "
                         "within USPB, Services, Wealth and All Other—Legacy Franchises (Mexico Consumer/SBMM and Asia Consumer), which were "
                         "previously presented within Other operating expenses, are presented as contra-revenue within Commissions and fees "
                         "reported in Non-interest revenue. Prior periods were conformed to reflect this change in presentation.")
for a, b in (("K21", "K22"), ("K22", "K23"), ("K23", "K24"), ("K24", "K25")):
    for z in ANN[a]["summary"]["rev"][1]:
        if z in ANN[b]["summary"]["rev"][1]:
            for m in ("pretax", "eps"):
                assert ANN[a]["summary"][m][1][z] == ANN[b]["summary"][m][1][z], (a, b, m, z)
            dr = ANN[b]["summary"]["rev"][1][z] - ANN[a]["summary"]["rev"][1][z]
            do = ANN[b]["summary"]["opex"][1][z] - ANN[a]["summary"]["opex"][1][z]
            if b == "K25":
                assert dr < 0 and abs(dr - do) < 1.5, (a, b, z, dr, do)
            else:
                assert dr == 0 and do == 0, (a, b, z, dr, do)
    for z in ANN[a]["shares"][1]:
        if z in ANN[b]["shares"][1]:
            assert ANN[a]["shares"][1][z] == ANN[b]["shares"][1][z], (a, b, "shares", z)

# ── FY2025 at the company's figure excluding its two notable items (the ACN rule); no other year has such a figure on one-offs only ──
F25S = FSUP["Q4 2025"]
X25 = quote(F25S, [x for x in lines(F25S) if cl(x).startswith("Total Citigroup Diluted EPS, Excluding Notable Items(*) | 1.34 | 1.96 | 1.96 | 2.24 | 1.81")][0])
A25 = quote(F25S, [x for x in lines(F25S) if cl(x).startswith("Total Citigroup Diluted EPS - As Reported | 1.34 | 1.96 | 1.96 | 1.86 | 1.19")][0])
assert cells(X25)[-2:] == [7.97, 34.0] or cells(X25)[-3:-1] == [5.94, 7.97], cells(X25)
W25R = quote(FPR["Q4 2025"], "Excluding a notable item related to the Banamex goodwill impairment in the third quarter(4) and the Russia-related "
                             "notable item(1), net income was $16.1 billion in full year 2025.")
W25G = quote(FPR["Q4 2025"], "As previously disclosed, third quarter 2025 results included a notable item consisting of a goodwill impairment of "
                             "$726 million ($714 million after-tax), recorded in Other expenses, related to Citi’s agreement to sell a 25% equity "
                             "stake in Grupo Financiero Banamex, S.A. de C.V.")
W25D = quote(F["K24"] if False else FPR["Q4 2025"], "Divestiture-related impacts") if "Divestiture-related impacts" in flat(FPR["Q4 2025"]) else None
# FY2023: the FY2023 10-K prints the year excluding its notable items and divestiture-related impacts, which include a transfer-risk
# reserve build (a provision: a lender's credit cost, the C 2020 reading), so the figure does not exclude only one-offs: GAAP stands
X23 = quote(F["K23"], "Excluding the notable items and divestiture-related impacts, EPS was $6.44.")
N23 = quote(F["K23"], "In total, on an after-tax basis the notable items were $(5.4) billion.")
EPS_ADJ = {2025: 7.97}
assert ANN["K25"]["summary"]["eps_ni"][1][2025] == 6.99, ANN["K25"]["summary"]["eps_ni"][1][2025]


def eps_override(k, z):
    """The company's figure excluding only one-offs for a year that has one, with its source and date (the release's supplement, the
    only filing that prints it)."""
    if z == 2025 and k == "K25":
        return 7.97, S["Q4 2025"], PUB("Q4 2025")
    return None


# the business, risk factor, listing and theme sentences, each 10-K's own
DIVERS = {k: quote(F[k], "Citigroup is a global diversified financial services holding company whose businesses provide consumers, "
                         "corporations, governments and institutions with a broad, yet focused, range of financial products and services")
          for k in K}
ECON = {"K21": "Macroeconomic, Geopolitical and Other Challenges and Uncertainties Globally Could Have a Negative Impact on Citi’s "
               "Businesses and Results of Operations."}
for k in ("K22", "K23", "K24", "K25"):
    ECON[k] = "Macroeconomic, Geopolitical and Other Challenges and Uncertainties Could Continue to Have a Negative Impact on Citi."
LIST = {"K21": "Citi’s common stock is listed on the NYSE under the ticker symbol “C”", "K22": "Citi’s common stock is listed on the NYSE under the ticker symbol “C”",
        "K23": "Citi’s common stock is listed on the NYSE under the ticker symbol “C”",
        "K24": "Citigroup’s common stock is listed on the NYSE under the ticker symbol “C”",
        "K25": "Citigroup’s common stock is listed on the NYSE under the ticker symbol “C”"}
THEMEW = {}
for k in K:
    quote(F[k], ECON[k])
    quote(F[k], LIST[k])
    txt = flat(F[k])
    # each 10-K's only form of the word is the countercyclical capital buffer (asserted); the theme words counted
    uses = [m.group(0).lower() for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    assert uses and all(u == "countercyclical" for u in uses), (k, uses)
    THEMEW[k] = {w: len(re.findall(rx, txt, re.I)) for w, rx in (
        ("e-commerce", r"e-commerce|ecommerce"), ("streaming", r"streaming|online video"),
        ("ev", r"electric vehicle|electric car|battery.electric"), ("generative", r"generative"),
        ("ai", r"artificial intelligence"), ("glp1", r"GLP-1|GLP1|obesity|weight.loss"))}
print("theme words", THEMEW)
for k in K:
    assert THEMEW[k]["e-commerce"] == 1 and THEMEW[k]["streaming"] == 0 and THEMEW[k]["ev"] == 0 and THEMEW[k]["glp1"] == 0, (k, THEMEW[k])
for k in ("K21", "K22"):
    assert THEMEW[k]["generative"] == 0 and THEMEW[k]["ai"] == 0, (k, THEMEW[k])
CYC = {k: "its only form of the word is the 'countercyclical' capital buffer" for k in K}
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and does not call the business cyclical ({cyc}), a cycle in the \"why\", not "
       "the company's own label (the JPM, WFC, SCHW, LOW and SHW reading); no theme in taxonomy_eras.json is live for a bank holding "
       "company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
ECOM = {}
for k in K:
    s = ("Citibank’s principal offerings include the following: •investment banking •commercial banking •cash management •trade finance and "
         "e-commerce" if k == "K25" else
         "Citibank’s principal offerings include investment banking, commercial banking, cash management, trade finance and e-commerce")
    ECOM[k] = quote(F[k], s)
CLOUD = {"K21": "For example, Citi continues to invest in its technology and digital capabilities across the franchise, including digital "
                "platforms and mobile and cloud-based solutions",
         "K22": "The increasing use of mobile and other digital banking platforms and services, cloud technologies and connectivity "
                "solutions to facilitate remote working for Citi’s employees all increase Citi’s exposure to cybersecurity risks.",
         "K23": "The increasing use of mobile and other digital banking platforms and services, cloud technologies and connectivity "
                "solutions to facilitate remote working for Citi’s employees all increase Citi’s exposure to cybersecurity risks.",
         "K24": "The increasing use of mobile and other digital banking platforms and services, cloud technologies, new and emerging "
                "technologies (such as AI) and connectivity solutions to facilitate remote working for Citi’s employees all increase Citi’s "
                "exposure to cybersecurity risks.",
         "K25": "The increasing use of cloud and new and emerging technologies (such as AI and digital assets), as well as connectivity "
                "solutions to facilitate remote working for Citi’s employees, all increase Citi’s exposure to cybersecurity risks."}
CLOUD = {k: quote(F[k], s) for k, s in CLOUD.items()}
CLIM = {"K21": "Climate Change Could Have a Negative Impact on Citi’s Results of Operations and Financial Condition",
        "K22": "Climate Change Presents Various Financial and Non-Financial Risks to Citi and its Customers and Clients",
        "K23": "Climate Change Presents Various Financial and Non-Financial Risks to Citi and Its Customers and Clients",
        "K24": "Climate Change Presents Various Financial and Non-Financial Risks to Citi and Its Customers and Clients",
        "K25": "Climate Change Presents Various Financial and Non-Financial Risks to Citi"}
CLIM = {k: quote(F[k], s) for k, s in CLIM.items()}
# CRYPTO: the competition risk factor of every 10-K of the range names digital assets among the emerging technologies that could
# intensify competition and disrupt the industry ('crypto_quote': company-acknowledged, the JPM and WFC encoding; text only)
CRYPTO = {"K21": "Moreover, emerging technologies have the potential to intensify competition and accelerate disruption in the financial "
                 "services industry. For example, there is increasing interest",
          "K22": "Emerging technologies have the potential to intensify competition and accelerate disruption in the financial services "
                 "industry. For example, despite recent turmoil in the digital asset market, there is sustained interest from clients and "
                 "investors in digital assets.",
          "K23": "In addition, emerging technologies have the potential to intensify competition and accelerate disruption in the financial "
                 "services industry. For example, despite difficulties and turmoil faced by the digital asset market in recent years, clients "
                 "and investors have exhibited a sustained interest in digital assets.",
          "K24": "Further, the introduction of mobile platforms and emerging technologies, such as artificial intelligence (AI) and digital "
                 "assets, and changes in the payments space (e.g., instant and 24/7 payments) are accelerating, and, as a result, certain of "
                 "Citi’s products and services could become less competitive.",
          "K25": "These emerging technologies, such as artificial intelligence (AI) and digital assets (including tokenized deposits, "
                 "cryptocurrencies, stablecoins and other assets and products that use distributed ledger or blockchain technology) and "
                 "changes in the payments space (e.g., instant and 24/7 payments) are accelerating, and, as a result, certain of Citi’s "
                 "products and services could become less competitive"}
CRYPTO = {k: [quote(F[k], s)] for k, s in CRYPTO.items()}
CRYPTO["K21"].append(quote(F["K21"], "from clients and investors in digital assets such as cryptocurrencies."))   # a page number between
AIQ = {"K23": "For example, failure to strategically embrace the potential of artificial intelligence (AI) may result in a competitive "
              "disadvantage to Citi.",
       "K24": "Citi has been working with AI and machine learning for a period of time and has more recently begun using Generative AI, a "
              "type of artificial intelligence that uses generative models to create text and other content.",
       "K25": "Citi has used AI and machine learning tools for many years and has more recently begun to broadly deploy Generative AI, "
              "including within its technology platforms and services."}
AIQ = {k: quote(F[k], s) for k, s in AIQ.items()}
THEME = {}
for k in K:
    lab = f"the FY{FY[k]} 10-K"
    ai = (f"{lab} names AI as a technology Citi adopts and a risk it manages ('{AIQ[k]}'), not as a substitute for a bank's products, "
          if k in AIQ else f"{lab} names neither generative nor artificial intelligence (asserted), ")
    THEME[k] = {
        "ECOMMERCE": (f"{lab}'s one use of the word is Citibank's own offering ('{ECOM[k]}'), so a bank holding company is out of its scope"),
        "STREAMING": f"{lab} names neither streaming nor online video (asserted), so it is out of scope",
        "ENERGY_TRANSITION": (f"Citigroup holds no reserves or refining of its own; {lab} names climate as a risk to Citi and its clients "
                              f"('{CLIM[k]}'), a lender's exposure that reaches the provision and non-accrual signals as credit costs, so "
                              "it is out of scope (the WFC, TRGP and OKE reading)"),
        "EV": (f"{lab} names no electric vehicle (asserted) and Citigroup makes no vehicle, part or fuel, so a bank holding company is out "
               "of its scope"),
        "GENAI": (ai + "and its scope names no bank, so it is out of scope (the JPM and WFC reading)"),
        "GLP1": f"{lab} names no obesity drug, obesity or weight loss (asserted), and its scope names no bank, so it is out of scope"}
CLOUDN = {k: (f"the FY{FY[k]} 10-K names cloud only as a technology Citi and its vendors use ('{CLOUD[k]}'), neither as a threat to nor "
              "as a business of the company") for k in K}

NORM0 = ("diluted EPS from income from continuing operations, each year from the latest filing that reports it, GAAP but where a filing "
         "prints the year excluding only its one-offs (the ACN rule); a loss year has no P/E and is excluded, the latest one with its "
         "days out of the P/E window and an earlier one a gap (the MU and NEM rule); the releases' figures excluding CVA/DVA (to 2015) "
         "also removed a recurring item, so none was used (the NEE and PEP 2008 core rule); FY17 $5.37 and FY18 $6.65 excluding the "
         "one-time impacts of Tax Reform (the FY2017-FY2020 10-Ks and the Q4 2018 release)")
NORMS = {"K21": NORM0 + (f"; 2017-2021 from the FY2021 10-K, which reclassifies deposit insurance ('{RECL}' '{RECLA}'), so their revenues "
                         "rise by those amounts while 2012-2016 keep the earlier basis (a seam, as published); EPS does not move; 2021's "
                         "Asia divestiture costs are given only for the fourth quarter, so FY21 is GAAP")}
NORMS["K22"] = NORMS["K21"] + ("; 2022's divestiture-related impacts are given only for quarters, never a year without them, so FY22 is "
                               "GAAP")
NORMS["K23"] = NORMS["K22"] + (f"; FY23 is GAAP: '{X23}' (the FY2023 10-K), but its notable items include a transfer-risk reserve build in "
                               f"the provision, a lender's credit cost (the C 2020 reading), so that figure does not exclude only one-offs "
                               f"('{N23}'); the items are under half the year's income without them, so FY23 is no distorted year")
NORMS["K24"] = NORMS["K23"] + "; FY24 is GAAP (no filing prints the year without its notable items)"
NORMS["K25"] = NORMS["K24"] + (f"; FY25 $7.97, the company's EPS excluding its two notable items, the loss on the planned sale of AO "
                               f"Citibank (Russia) and the Banamex goodwill impairment ('{W25G}' '{W25R}'; 'Total Citigroup Diluted EPS, "
                               "Excluding Notable Items' $7.97 against $6.99 as reported, the Q4 2025 supplement, the only filing that "
                               "prints it), the ACN rule")


def vintage(k, prev):
    """A history vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no
    2022-2026 filing reports keeps the previous vintage's figure, source and date)."""
    y, by = FY[k], PUBK[k]
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, (shrow, shv) = ANN[k]["summary"], ANN[k]["shares"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub, rev_src = {}, {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            ov = eps_override(k, int(z))
            if ov:
                eps[z], eps_src[z], eps_pub[z] = ov
            elif z in prev["eps_normalized"] and int(z) in (2017, 2018):
                # the company's figures excluding Tax Reform, kept from the vintage that holds them (the 2018-2021 encoding)
                eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            else:
                eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z], rev_src[z] = round(sm["rev"][1][int(z)] / 1000, 3), S[k]
        else:
            assert z in prev["eps_normalized"], (k, z)
            eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            rev[z], rev_src[z] = prev["revenue_usd_b"][z], prev["revenue_sources"][z]
        if int(z) in shv:
            sh[z], sh_src[z], sh_pub[z] = shv[int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    for z in years:                             # no loss year in the range (asserted)
        assert eps[z] > 0, (k, z)
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values()) + list(rev_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[1:]))
    lab = f"FY{y % 100:02d}"
    rev_y, pre, tax, prov = (sm[m][1][y] for m in ("rev", "pretax", "tax", "prov"))
    margin = r2(pre / rev_y * 100)
    nii, nonint = sm["nii"][1], sm["nonint"][1]
    groups = [["Net interest income", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Non-interest revenue", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    why = (f"'{DIVERS[k]}.' (FY{FY[k]} 10-K, the company) '{ECON[k]}' (FY{FY[k]} 10-K, risk factors); " + DUR.format(cyc=CYC[k]))
    rows = [sm[m][0] for m in ("rev", "opex", "prov", "pretax", "tax", "eps", "eps_ni", "nii", "nonint")] + [shrow]
    v = dict(
        published=by, sources=[S[k]] + used, fy_label=lab, kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded={}, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin,
        prev_fy_op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues net of interest expense {mm(rev_y)}",
        prev_fy_credit_cost=r2(prov / rev_y * 100),
        prev_fy_sales_growth=r1(pct(sm["rev"][1][y - 1], rev_y)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab} income taxes {mm(abs(tax))} on pre-tax {mm(pre)}",
        dividend_annual=0.0, dividend_note=None,
        business_line="bank holding company: services, markets, banking, U.S. personal banking and wealth management" if y >= 2023 else
        "bank holding company: institutional clients, personal banking and wealth management, legacy franchises",
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, non-interest revenue; {lab} growth)",
        company="Citigroup Inc.", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=NORMS[k], cloud_note=CLOUDN[k], theme_text=THEME[k], crypto_quote=CRYPTO[k])
    return v


newV, prev = [], old["history_vintages"][-1]
for k in K:
    v = vintage(k, prev)
    newV.append(v)
    prev = v
assert [v["published"] for v in newV] == sorted(v["published"] for v in newV)
f["history_vintages"] = old["history_vintages"] + newV

# ── the recast 8-Ks (segment changes, a revised 10-K and historical supplements) leave the consolidated figures as the vintage in force
#    prints them, so none is a vintage of its own: every full year each holds (RC_YEARS) has the vintage's revenue and pre-tax income in
#    its own text (asserted; on the vintage's revenue basis, as each recast is dated before the next reclassification) ─────────────
RC_YEARS = {"RC22A": range(2017, 2022), "RC22B": range(2019, 2022), "RC22K": range(2017, 2022), "RC24": range(2021, 2023),
            "RC26": range(2021, 2026)}
RECQ = {}
for key, (acc, typ) in RECAST.items():
    fp = doc_like(acc, typ)
    by = published(acc)[0]
    vin = [x for x in f["history_vintages"] if x["published"] <= by][-1]
    if key == "RC26":                       # dated after the Q4 2025 release, before the FY2025 10-K: the 10-K's figures (the same basis)
        vin = dict(revenue_usd_b={str(z): ANN["K25"]["summary"]["rev"][1][z] / 1000 for z in range(2021, 2026)})
        pre = {z: ANN["K25"]["summary"]["pretax"][1][z] for z in range(2021, 2026)}
    else:
        pre = {z: ANN[f"K{int(vin['fy_label'][2:])}"]["summary"]["pretax"][1][z] if f"K{int(vin['fy_label'][2:])}" in ANN else None
               for z in RC_YEARS[key]}
    nums = set()
    for x in lines(fp):
        for v in cells(x) if "|" in x else []:
            if v is not None:
                nums.add(round(v))
    for z in RC_YEARS[key]:
        assert round(vin["revenue_usd_b"][str(z)] * 1000) in nums, (key, z, "revenue")
        if pre.get(z) is not None:
            assert round(pre[z]) in nums, (key, z, "pre-tax")
    RECQ[key] = f"{min(RC_YEARS[key])}-{max(RC_YEARS[key])}"
print("recast 8-Ks: consolidated full years equal to the vintage in force", RECQ)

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
            # the year line is the next line whose first cells are years (from Q4 2025 a page's header may carry a blank line between)
            yl = [k for k in range(j + 1, j + 4) if all(re.match(r"\d{4}", t) for t in cl(L[k]).split(" | ")[:len(qs)])
                  and len(cl(L[k]).split(" | ")) >= len(qs)][0]
            yt = cl(L[yl]).split(" | ")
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
    h = [j for j, x in enumerate(L) if cl(x).upper().startswith("CONSOLIDATED STATEMENT OF INCOME")][0]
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
    "Q4 2021": ("from this release the supplement reclassifies deposit insurance expenses from interest expense to operating expenses, the "
                "year-ago quarter included, as published", []),
    "Q1 2022": ("from 2022 the supplement reports the new segments (Institutional Clients Group, Personal Banking and Wealth Management, "
                "Legacy Franchises); the exits of the consumer franchises (gains, losses and costs on the sales) are in the consolidated "
                "figures as published", []),
    "Q4 2023": ("the quarter's figures include the notable items the release lists (the FDIC special assessment, the restructuring charge, "
                "the Argentine peso devaluation and the transfer-risk reserve build), as published; its EPS stays GAAP", []),
    "Q1 2025": ("from 2025 certain transaction processing fees are contra-revenue instead of operating expenses, the year-ago quarter "
                "conformed in the supplement, as published", []),
    "Q3 2025": ("the quarter's operating expenses include the Banamex goodwill impairment, as published; its EPS stays GAAP", []),
    "Q4 2025": ("the quarter's revenues include the loss on the planned sale of AO Citibank (Russia), as published; its EPS stays GAAP, the "
                "year's EPS is the company's figure excluding its two notable items", []),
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
    st["shares"] = qcols(fp, r"Average Diluted \|", idl, idl + 20)
    st["loans"] = qcols(fp, r"Loans, net of unearned income \|")
    ina = [j for j, x in enumerate(L) if re.fullmatch(r"Non-Accrual Assets \(NAA\)\s*(\(\d\)\s*)*", cl(x), re.I)]
    if ina:                                 # (Q4 2021) the financial summary's non-accrual assets block, as in 2018-2021
        ina = ina[0]
        st["corp"] = qcols(fp, r"Corporate Non-Accrual Loans \|", ina, ina + 3)
        st["cons"] = qcols(fp, r"Consumer Non-Accrual (Basis )?Loans \|", ina, ina + 4)
        st["nal"] = qcols(fp, r"Non-Accrual Loans \(NAL\) \|", ina, ina + 5)
    else:                                   # from Q1 2022 the NON-ACCRUAL ASSETS page: the corporate (by segment) and consumer totals
        inp = [j for j, x in enumerate(L) if cl(x) == "NON-ACCRUAL ASSETS"][0]
        icp = [j for j in range(inp, inp + 30) if re.match(r"Corporate non-accrual loans( by [a-z ]+)?\s*(\(\d\))*$", cl(L[j]), re.I)][0]
        ics = [j for j in range(inp, inp + 40) if re.match(r"Consumer non-accrual loans\s*(\(\d\))*$", cl(L[j]), re.I)][0]
        st["corp"] = qcols(fp, r"Total \|", icp, icp + 10)
        st["cons"] = qcols(fp, r"Total \|", ics, ics + 10)
        st["nal"] = qcols(fp, r"Total non-accrual loans \(NAL\) \|", ics, ics + 14)
    tr = [x for x in L if re.match(r"((Estimated )?Basel III )?Tier 1 Capital Ratio\s*(\(\d+\)\s*)*\|", cl(x), re.I)][0]
    tlab = re.sub(r"\s*(\(\d+\)\s*)*$", "", cl(tr).split(" | ")[0]).strip()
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
    # every earnings 8-K of the range was accepted before the open or during the session (08:29-10:52 ET); one accepted during the
    # session keeps its date: on a Monday to Thursday the week's date is the next trading day, and on a Friday (2022-01-14, 2023-01-13,
    # 2023-04-14, 2024-01-12, 2024-04-12, 2024-07-12) the print dates its own week and meets that Friday's close (the SCHW rule)
    assert "before the open" in filed or "during market hours" in filed, (q, filed)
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
        fyv = {m: fy_pair(st[m][2], st[m][3], fy) for m in ("rev", "prov", "opex", "pretax", "tax", "eps", "shares")}
        rv0, rv = fyv["rev"]
        pre, tax, prov, eps, sh = fyv["pretax"][1], fyv["tax"][1], fyv["prov"][1], fyv["eps"][1], fyv["shares"][1]
        lab = f"FY{fy % 100:02d}"
        m_ = r2(pre / rv * 100)
        note_eps = f"{lab} {ep(eps)}, diluted EPS from continuing operations, GAAP ({q} release)"
        eps_used = eps
        if fy == 2025:          # the company's figure excluding its two notable items (the ACN rule)
            assert eps == 6.99, eps
            eps_used = 7.97
            note_eps = (f"FY25 $7.97, the company's EPS excluding its two notable items, the Banamex goodwill impairment and the loss on the "
                        f"planned sale of AO Citibank ('{W25G}' '{W25R}'; 'Total Citigroup Diluted EPS, Excluding Notable Items' in the "
                        "supplement; GAAP $6.99), the ACN rule")
        fa = dict(fy=fy, fy_label=lab, eps_normalized=eps_used, revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
                  normalization_note=note_eps,
                  op_margin=m_, op_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab} income from continuing operations before taxes {mm(pre)} / revenues {mm(rv)} ({q} release)",
                  credit_cost=r2(prov / rv * 100), sales_growth=r1(pct(rv0, rv)), tax_rate=round(tax / pre, 4),
                  tax_note=f"{lab} {'income tax benefit' if tax < 0 else 'income taxes'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                  rows=[st[m][0] for m in ("rev", "prov", "pretax", "tax", "eps", "shares")])
        # the year before as this release prints it, against the vintage in force: EPS as the vintage has it (asserted); revenue too,
        # but where the release is the first filing on a new basis (Q4 2021: deposit insurance reclassified; Q4 2025: transaction
        # processing fees as contra-revenue), which restates the year's revenue from its date ('restates_revenue', the JPM encoding)
        vin = [x for x in f["history_vintages"] if x["published"] <= pub][-1]
        e0, r0 = fyv["eps"][0], fyv["rev"][0]
        y0 = str(fy - 1)
        assert round(vin["eps_normalized"][y0], 2) == e0, (q, e0, vin["eps_normalized"][y0])
        if fy in (2021, 2025):
            assert abs(vin["revenue_usd_b"][y0] - r0 / 1000) > 0.1, (q, r0)
            nxt = {2021: "K21", 2025: "K25"}[fy]
            assert ANN[nxt]["summary"]["rev"][1][fy - 1] == r0, (q, r0)     # the next 10-K prints the year as the release did
            fa["restates_revenue"] = {y0: round(r0 / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{(fy - 1) % 100:02d} revenue {mm(r0)} as the {q} release prints it ("
                                           + ("deposit insurance reclassified from interest expense to operating expenses" if fy == 2021 else
                                              "certain transaction processing fees as contra-revenue from 2025, prior periods conformed")
                                           + f"; {mm(round(vin['revenue_usd_b'][y0] * 1000))} in the vintage in force), from {pub}")
        else:
            assert abs(vin["revenue_usd_b"][y0] - r0 / 1000) < 0.0006, (q, r0, vin["revenue_usd_b"][y0])
        p["fy_actual"] = fa
        p["_fyv"] = fyv
    prints.append(p)
PR = {p["quarter"]: p for p in prints}

# ── each 10-K's year against its Q4 release's year (no 10-K of the range after FY2021 prints selected quarterly data): every line equal
#    (asserted), so no fourth quarter is restated by its 10-K; the FY2021 10-K's quarterly table checked as before ───────────────────
for k in K:
    fy = FY[k]
    p = PR[f"Q4 {fy}"]
    fyv = p.pop("_fyv")
    sm = ANN[k]["summary"]
    for m in ("rev", "prov", "opex", "pretax", "tax", "eps"):
        assert sm[m][1][fy] == fyv[m][1], (k, m, sm[m][1][fy], fyv[m][1])
    assert ANN[k]["shares"][1][fy] == fyv["shares"][1], (k, "shares")
L21 = lines(F["K21"])
iq = [j for j, x in enumerate(L21) if cl(x).startswith("In millions of dollars, except per share amounts | Fourth")][-1]
kq = {m: rrow(F["K21"], rx, iq, iq + 14, 8)[1] for m, rx in (
    ("rev", rf"Revenues, net of interest expense{FN} \|"), ("opex", rf"Operating expenses{FN} \|"),
    ("prov", r"Provisions( \(release\))? for credit losses and for benefits and claims \|"),
    ("pretax", r"Income (\(loss\) )?from continuing operations before income taxes \|"))}
p = PR["Q4 2021"]
assert [kq["rev"][0], kq["opex"][0], kq["prov"][0], kq["pretax"][0]] == [p["raw"][x] for x in ("revenue_m", "expense_m", "provision_m", "pretax_m")]
assert [kq["rev"][4], kq["opex"][4], kq["prov"][4], kq["pretax"][4]] == [p["raw"][x] for x in ("revenue_prior_m", "expense_prior_m",
                                                                                                "provision_prior_m", "pretax_prior_m")]

# ── no guide: no release, 10-K, 10-Q or 8-K of the range gives revenue, EPS or a margin in numbers; the statements are words, cost and
#    capital components, return targets and references to targets given on calls (the earnings presentations are not filed: each
#    earnings 8-K's exhibit 99.3 lists the registered securities), quoted, not encoded (the WFC 'no_guide' record) ─────────────────
for q in REL:          # exhibit 99.3 of every earnings 8-K is the registered-securities list, not a presentation (asserted)
    e3 = doc_like(REL[q], "EX-99.3")
    assert "securities registered pursuant to Section 12(b)" in flat(e3), q
NG = [("K21", quote(F["K21"], "Citi expects that revenues in its markets and investment banking businesses will continue to reflect the overall "
                              "market environment during 2022."), "words on two businesses"),
      ("K22", quote(F["K22"], "Citi expects that revenues in its Markets and Investment banking businesses will continue to reflect the overall "
                              "market environment during 2023."), "words on two businesses"),
      ("Q4 2023", quote(FPR["Q4 2023"], "Revenues ex-divestitures grew by 4%(7) and we met our full-year expense guidance."),
       "a reference to a guide given on a call, not filed"),
      ("K23", quote(F["K23"], "Citi expects that revenues in its Markets business will continue to reflect the overall market environment during "
                              "2024."), "words on one business"),
      ("Q3 2024", quote(FPR["Q3 2024"], "We are on track to meet our expense and revenue targets for the year and look to close out 2024 with "
                                        "momentum as we prepare for 2025,” Ms."), "a reference to targets given on a call, not filed"),
      ("Q4 2024", quote(FPR["Q4 2024"], "While we now expect our 2026 RoTCE to be between 10% and 11% in order to make additional investments in "
                                        "our businesses and Transformation"), "a return on tangible common equity target, no revenue, EPS or margin"),
      ("K24", quote(F["K24"], "Citi expects that revenues in its Markets businesses will reflect the overall market environment during 2025."),
       "words on one business")]
f["no_guide"] = list(old["no_guide"]) + [dict(published=PUB(k), source=S[k], note=f"'{q_}': {why}") for k, q_, why in NG]
f["guides"] = list(old["guides"])

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as declared ─────────────────────────────
DQ = {"DIV23": "As previously disclosed, in July 2023 Citi’s Board of Directors declared a quarterly common stock dividend of $0.53 per share "
               "for the third quarter of 2023, up from $0.51 in the previous quarter.",
      "DIV24": "Citi paid common dividends of $0.53 per share for the second quarter of 2024, and on July 18, 2024, declared common dividends of "
               "$0.56 per share for the third quarter of 2024.",
      "DIV25": "Citi paid common dividends of $0.56 per share for the second quarter of 2025, and on July 14, 2025, declared common dividends of "
               "$0.60 per share for the third quarter of 2025.",
      "DIV26": "Citi also paid common dividends of $0.60 per share for the second quarter of 2026, and on July 21, 2026, declared common "
               "dividends of $0.67 per share and preferred stock dividends of approximately $353 million for the third quarter of 2026."}
CCQ = {"DIV23": quote(doc_like(CCAR["CCAR23"], "8-K"), "Citi’s Board of Directors approved a plan to increase the current quarterly common stock "
                                                      "dividend of $0.51 to $0.53 per share for the third quarter of 2023."),
       "DIV24": quote(doc_like(CCAR["CCAR24"], "8-K"), "Citi’s planned capital actions include an increase of Citi’s quarterly common stock "
                                                      "dividend from $0.53 to $0.56 per share (subject to quarterly approval by Citi’s Board of "
                                                      "Directors), starting in the third quarter of 2024."),
       "DIV25": quote(doc_like(CCAR["CCAR25"], "8-K"), "Citi’s planned capital actions include an increase of Citi's quarterly common stock "
                                                      "dividend from $0.56 to $0.60 per share, subject to quarterly approval by Citi's Board of "
                                                      "Directors, starting in the third quarter of 2025."),
       "DIV26": None}
# no release of the range states a declared per-share common dividend rate (asserted on each release's text)
for q, fp in FPR.items():
    assert not re.search(r"declared (a )?(quarterly )?common (stock )?dividends? of \$", flat(fp), re.I), q
f["dividends"] = list(old["dividends"])
for key, (q, rate) in DIVQ.items():
    s_ = quote(FTENQ[q], DQ[key])
    assert f"${rate:.2f}" in s_
    cc = (f"; the CCAR 8-K gave it as an intention: '{CCQ[key]}'" if CCQ[key] else "; no 8-K stated it before")
    f["dividends"].append(dict(published=PUB(key), quarterly=rate, source=S[key],
                               note=f"${rate:.2f} a quarter: '{s_}' ({q} 10-Q, the first filing that states it as declared{cc})"))

# ── the 8-Ks that change no figure the models read (the consumer exits, the Russia wind-down and sale, the Banamex stake, the consent
#    orders' penalties, the 2022 capital plan, the preliminary fourth quarter 2023 items) ─────────────────────────────────────────
NOCH = []
for acc, s_, why in (
        (MEX22, "As part of its previously disclosed strategic review, on January 11, 2022, Citigroup Inc. (Citi) announced that it intends to exit "
                "the consumer, small business and middle market banking operations of Citibanamex",
         "8-K of 2022-01-11: an intended exit, pending; the businesses stay in the figures as published until they are sold or separated"),
        (CCAR["CCAR22"], "Citi plans to maintain the current common dividend of $0.51 per share in the third quarter of 2022.",
         "8-K of 2022-06-27: the 2022 capital plan; the $0.51 rate unchanged"),
        (RUS22, "Citi has decided to wind down its consumer banking and local commercial banking operations in Russia.",
         "8-K of 2022-08-25: a wind-down decided, its estimated costs a component of later quarters; no field"),
        (PRE23, "Citi recorded a $1.3 billion reserve build in the quarter related to increases in transfer risk associated with exposures outside "
                "the U.S., driven by safety and soundness considerations under U.S. banking law",
         "8-K of 2024-01-10 (Items 2.02, 7.01): items of a quarter not yet released, which the 8-K says its earnings materials will "
         "reflect; no print (the WM rule)"),
        ("0001104659-24-079001", "On July 10, 2024, the Board of Governors of the Federal Reserve System entered into a Civil Money Penalty Consent "
                                 "Order with Citigroup Inc. (Citigroup) in the amount of $60,625,620",
         "8-K of 2024-07-10: penalties, no guide, restatement or dividend rate"),
        (BANAMEX25, "On September 24, 2025, Citi incurred a non-cash goodwill impairment of approximately USD 726 million within Other operating "
                    "expenses on the applicable reporting unit within All Other—Legacy Franchises.",
         "8-K of 2025-09-24 (Items 2.06, 8.01): the 25% Banamex stake sale agreed, pending, text until it closes; the impairment is a "
         "charge of the quarter in progress, no field"),
        (RUS25, "On December 29, 2025, the Citigroup Inc. (Citi) Board of Directors approved a plan to sell AO Citibank, which conducts Citi’s "
                "remaining operations in Russia",
         "8-K of 2025-12-29: the planned sale, pending, text until it closes; the held-for-sale loss is of the quarter in progress, no "
         "field")):
    q_ = quote(doc_like(acc, "8-K"), s_)
    NOCH.append(dict(published=published(acc)[0], note=f"'{q_}' ({why})"))
for key, (acc, typ) in RECAST.items():
    NOCH.append(dict(published=published(acc)[0], note=(f"the {typ} of {FILINGS[acc][0]} ({acc}) recasts earlier periods for a changed "
                                                         f"segment structure; its consolidated full years {RECQ[key]} equal the vintage in "
                                                         "force (asserted), so it is not a vintage")))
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
with open(A.checklist or os.path.join(SP, "checklist_c_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print("vintage", v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"])
    print("   rev", v["revenue_usd_b"])
    print("   shares", v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), p["release_time"])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
