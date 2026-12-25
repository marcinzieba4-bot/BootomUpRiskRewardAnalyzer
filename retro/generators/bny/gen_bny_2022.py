#!/usr/bin/env python3
"""Extend retro/facts/BNY.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as the four earlier generators: each figure from its own row by label (the row is kept), every rate computed,
every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2026-12-18 are
read. Run (the downloads, CIK 1390777):

    edgar.py index 1390777 <dir>/bny
    edgar.py fetch 1390777 <dir>/bny --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/bny/gen_bny_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/BNY.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bny_2022.json

--facts-in is the 2008-2021 sheet gen_bny_2018.py writes (default: retro/facts/BNY.json, which must then hold 2008-2021 only). A year or
a figure no 2022-2026 filing reports keeps the last earlier vintage's figure and source.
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/BNY.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/BNY.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_bny_2022.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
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
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2021 only"
f = copy.deepcopy(old)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY20"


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
K = {2021: "0001390777-22-000043", 2022: "0001390777-23-000033", 2023: "0001390777-24-000051", 2024: "0001390777-25-000046", 2025: "0001390777-26-000033"}
F = {y: doc(a, "EX-13.1__") for y, a in K.items()}
F10K = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2021": "0001390777-22-000002", "Q1 2022": "0001390777-22-000048", "Q2 2022": "0001390777-22-000074", "Q3 2022": "0001390777-22-000100",
       "Q4 2022": "0001390777-23-000002", "Q1 2023": "0001390777-23-000042", "Q2 2023": "0001390777-23-000066", "Q3 2023": "0001390777-23-000088",
       "Q4 2023": "0001390777-24-000003", "Q1 2024": "0001390777-24-000061", "Q2 2024": "0001390777-24-000091", "Q3 2024": "0001390777-24-000115",
       "Q4 2024": "0001390777-25-000015", "Q1 2025": "0001390777-25-000056", "Q2 2025": "0001390777-25-000100", "Q3 2025": "0001390777-25-000144",
       "Q4 2025": "0001390777-26-000004", "Q1 2026": "0001390777-26-000042", "Q2 2026": "0001390777-26-000071", "Q3 2026": "0001390777-26-000104"}
TENQ = {"Q1 2022": "0001390777-22-000049", "Q2 2022": "0001390777-22-000075", "Q3 2022": "0001390777-22-000101", "Q1 2023": "0001390777-23-000046",
        "Q2 2023": "0001390777-23-000081", "Q3 2023": "0001390777-23-000103", "Q1 2024": "0001390777-24-000075", "Q2 2024": "0001390777-24-000105",
        "Q3 2024": "0001390777-24-000133", "Q1 2025": "0001390777-25-000084", "Q2 2025": "0001390777-25-000118", "Q3 2025": "0001390777-25-000159",
        "Q1 2026": "0001390777-26-000060", "Q2 2026": "0001390777-26-000086", "Q3 2026": "0001390777-26-000120"}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc(a, "EX-99.2__") for q, a in REL.items()}               # the financial supplement: the group's custody assets over five quarters
FSLI = {q: doc(a, "EX-99.3__") for q, a in REL.items()}               # the slides
FTENQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
EV = {"out22": (REL["Q4 2021"], "EX-99.3__"), "russia": ("0001193125-22-078398", "8-K__"), "alcentra": ("0001193125-22-163216", "8-K__"),
      "div23": (REL["Q2 2023"], "EX-99.3__"), "out24": (REL["Q4 2023"], "EX-99.3__"), "recast": ("0001390777-24-000055", "EX-99.1__"),
      "div24": (REL["Q2 2024"], "EX-99.3__"), "out25": (REL["Q4 2024"], "EX-99.3__"), "upd25": (REL["Q2 2025"], "EX-99.3__"), "div25": (TENQ["Q2 2025"], "10-Q__"),
      "out26": (REL["Q4 2025"], "EX-99.3__"), "sym": ("0001193125-26-269610", "8-K__"), "upd26": (REL["Q2 2026"], "EX-99.3__"), "div26": (TENQ["Q2 2026"], "10-Q__")}
FEV = {k: doc(a, p) for k, (a, p) in EV.items()}
EVT = {"out22": ("Q4 2021 financial highlights (8-K exhibit 99.3)", "the outlook for parts of 2022"),
       "russia": ("8-K (Item 7.01): business in Russia", "banking business in Russia ceased; the expected effect on revenue"),
       "alcentra": ("8-K (Item 8.01): sale of Alcentra agreed", "the agreement with Franklin Resources and its terms"),
       "div23": ("Q2 2023 financial highlights (8-K exhibit 99.3)", "the quarterly dividend of $0.42"),
       "out24": ("Q4 2023 financial highlights (8-K exhibit 99.3)", "the outlook for parts of 2024 and the medium-term targets"),
       "recast": ("revised financial supplement (8-K exhibit 99.1)", "the quarters from Q4 2022 and the years 2022 and 2023 restated for ASU 2023-02"),
       "div24": ("Q2 2024 financial highlights (8-K exhibit 99.3)", "the quarterly dividend of $0.47"),
       "out25": ("Q4 2024 quarterly update slides (8-K exhibit 99.3)", "the outlook for parts of 2025"),
       "upd25": ("Q2 2025 quarterly update slides (8-K exhibit 99.3)", "the updated outlook for parts of 2025"),
       "div25": ("Q2 2025 10-Q", "the quarterly dividend of $0.53"),
       "out26": ("Q4 2025 quarterly update slides (8-K exhibit 99.3)", "the 2026 outlook for total revenue and expenses; the new medium-term targets"),
       "sym": ("8-K (Item 8.01) naming the common stock's trading symbol BNY", "the trading symbol on the cover"),
       "upd26": ("Q2 2026 quarterly update slides (8-K exhibit 99.3)", "the updated 2026 outlook for total revenue and expenses"),
       "div26": ("Q2 2026 10-Q", "the quarterly dividend of $0.63")}
S, n = {}, max(int(i[3:]) for i in old["sources"]) + 1                # numbered in filing order after the 2008-2021 sources
assert n == 124
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", y, a) for y, a in K.items()]
               + [(FILINGS[a][1], "x" + k, k, a) for k, (a, _) in EV.items()])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, FREL[x], f"{BNYM} {x} earnings release (8-K exhibit 99.1)",
                      f"{x} statement of income, Tier 1 ratio and diluted EPS; the 8-K's financial supplement (exhibit 99.2) for assets under custody and administration"
                      + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else ""))
    elif kind == "10-K":
        S[x] = source(n, a, F[x], f"{BNYM} FY{x} 10-K (annual report, exhibit 13.1)",
                      f"the statement of income ({x - 2}-{x}): the FY{x % 100:02d} history vintage; with the business description and risk factors")
    else:
        S[x] = source(n, a, FEV[x], f"{BNYM} {EVT[x][0]}", EVT[x][1])
    n += 1
PUB = {y: SRC[S[y]]["published"] for y in K}

# ── annual tables: the 10-K's three-year statement of income; the revised supplement's full years ──────────────────────
NII = "Net interest (revenue|income)"
INV = "Investment services fees"
STM = {}
for y in K:
    fl, ys = F[y], [y, y - 1, y - 2]
    a = first(fl, r"^Consolidated Income Statement$")
    d = {m: row(fl, lab, 3, a, a + 48) for m, lab in {"fees": INV, "am": "Investment management and performance fees", "nonint": "Total fee and other revenue", "nii": NII,
                                                     "rev": "Total revenue", "provision": "Provision for credit losses", "expense": "Total noninterest expense",
                                                     "pretax": "Income before (income )?taxes", "tax": "Provision for income taxes"}.items()}
    ds = [i for i in range(a, a + 80) if re.match(r"Diluted \|", lines(fl)[i])]
    assert len(ds) == 2, (y, ds)
    d["shares"], d["eps"] = row(fl, "Diluted", 3, ds[0], ds[0] + 1), row(fl, "Diluted", 3, ds[1], ds[1] + 1)
    d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
    d["shares"] = (d["shares"][0], {z: v / 1000 for z, v in d["shares"][1].items()})             # thousands -> millions
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: d[m][1][z] for m in d}
        assert abs(g["nonint"] + g["nii"] - g["rev"]) <= 1 and abs(g["rev"] - g["provision"] - g["expense"] - g["pretax"]) <= 1, (y, z, g)
    assert row(fl, "Total revenue", 3, 60, 400)[1] == [d["rev"][1][z] for z in ys], y       # the financial summary prints the same revenue
    STM[y] = d
GAAP = {2021: {2021: 4.14, 2020: 3.83, 2019: 4.51}, 2022: {2022: 2.90, 2021: 4.14, 2020: 3.83}, 2023: {2023: 3.87, 2022: 2.90, 2021: 4.14},
        2024: {2024: 5.80, 2023: 3.89, 2022: 2.88}, 2025: {2025: 7.40, 2024: 5.80, 2023: 3.89}}
assert {y: STM[y]["eps"][1] for y in K} == GAAP, {y: STM[y]["eps"][1] for y in K}

# the revised supplement of 2024-03-26: five quarters (newest first), then 2023 and 2022
fl = FEV["recast"]
a = first(fl, r"^CONDENSED CONSOLIDATED INCOME STATEMENT$")
RC = {}
for m, lab in {"fees": INV, "am": "Investment management and performance fees", "nonint": "Total fee and other revenue", "nii": NII, "rev": "Total revenue",
               "provision": "Provision for credit losses", "expense": "Total noninterest expense", "pretax": "Income before (income )?taxes", "tax": "Provision for income taxes"}.items():
    i = next(i for i in range(a, a + 60) if re.match(rf"(?:{lab})(?: ?\([a-g]\))*\s*\|", lines(fl)[i]) and len(numbers(lines(fl)[i].split("|", 1)[1])) >= 7)
    v = numbers(lines(fl)[i].split("|", 1)[1])
    CHECK.setdefault(fl, []).append(lines(fl)[i])
    RC[m] = (lines(fl)[i], v[:5], v[-3:-1] if len(v) == 10 else None, v)
for r_, w in (("Total revenue", [4358, 4420, 4504, 4415, 3946, 17697, 16529]), ("Income before income taxes", [279, 1328, 1388, 1288, 713, 4283, 3480]),
              ("Provision for income taxes", [73, 285, 315, 306, 179, 979, 937])):       # the exhibit's own bridge from the figures first reported
    assert row(fl, r_, 7)[1] == w, r_
row(fl, r"Earnings per common share \(Diluted\)", 7)

# the company's own diluted EPS for the year without the items it names: from the FY2022 10-K on the annual reports print it, for two years each
CO = {2022: {2022: 4.59, 2021: 4.24}, 2023: {2023: 5.05, 2022: 4.59}, 2024: {2024: 6.03, 2023: 5.07}, 2025: {2025: 7.50, 2024: 6.03}}
CO_ROW = {}
for y in CO:
    r_, v_ = row(F[y], "Adjusted diluted earnings per share – Non-GAAP", 2, exact=False)
    assert dict(zip((y, y - 1), v_)) == CO[y], (y, v_)
    CO_ROW[y] = r_
assert not re.search("excluding notable|adjusted diluted", " ".join(lines(F[2021]) + lines(F10K[2021])), re.I)
CO_REL = {"Q4 2022": {2022: 4.59, 2021: 4.24}, "Q4 2023": {2023: 5.05, 2022: 4.59}, "Q4 2024": {2024: 6.03, 2023: 5.07}, "Q4 2025": {2025: 7.50, 2024: 6.03}}
CO_RROW = {}
for q, w in CO_REL.items():
    a = first(FREL[q], "^FULL-YEAR CONSOLIDATED FINANCIAL HIGHLIGHTS|^FULL-YEAR.*HIGHLIGHTS")
    r_, v_ = row(FREL[q], "Adjusted diluted earnings per common share", 2, a, a + 45, exact=False)
    assert dict(zip(w, v_)) == w, (q, v_)
    CO_RROW[q] = r_
assert not [x for x in lines(fl) if re.search("diluted", x, re.I) and re.search(r"\b(5\.05|5\.07|4\.59|4\.57)\b", x)]        # the revised supplement prints no EPS without the items
quote(F[2022], "Notable items in 2022 include the goodwill impairment, the net loss from repositioning the securities portfolio, severance expense, litigation reserves, the accelerated "
               "amortization of deferred costs for depositary receipts services related to Russia and net gains on disposals (reflected in investment and other revenue).")
quote(F[2022], "Notable items in 2021 include litigation reserves, severance expense and gains on disposals (reflected in investment and other revenue).")
quote(F[2023], "consideration receivable related to a prior year divestiture, litigation reserves and net losses on disposals.")
quote(F[2024], "Notable items in 2024 include severance expense, litigation reserves and the net impact of adjustments for the Federal Deposit Insurance Corporation (“FDIC”) special assessment.")
quote(F[2025], "Notable items in 2025 include disposal gains, severance expense, litigation reserves and the net impact of adjustments for the Federal Deposit Insurance Corporation "
               "(“FDIC”) special assessment.")
XCL = {2021: "without the notable items it names (litigation reserves, severance expense and gains on disposals)",
       2022: "without the notable items it names (the goodwill impairment in the Investment Management unit, the net loss from repositioning the securities portfolio, severance expense, "
             "litigation reserves, accelerated amortization related to Russia and net gains on disposals)",
       2023: "without the notable items it names (the FDIC special assessment, severance expense, the reduction in the fair value of a contingent consideration receivable, litigation "
             "reserves and net losses on disposals)",
       2024: "without the notable items it names (severance expense, litigation reserves and adjustments for the FDIC special assessment)",
       2025: "without the notable items it names (disposal gains, severance expense, litigation reserves and adjustments for the FDIC special assessment)"}
G21 = "GAAP: neither the Q4 2021 release nor the FY2021 10-K prints an EPS for the year without the litigation reserves and severance expense they name"
quote(FREL["Q4 2021"], "Notable items in 2021 include litigation reserves, severance expense and gains on disposals (reflected in investment and other revenue).")

BUS = {2021: "With a history of more than 235 years, BNY Mellon is a global company that manages and services assets for financial institutions, corporations and individual investors in 35 countries.",
       2022: "With a history of more than 235 years, BNY Mellon is a global company dedicated to helping its clients manage and service their financial assets throughout the investment life cycle.",
       2023: "BNY Mellon is a global leader in providing a broad range of financial products and services in domestic and international markets.",
       2024: "BNY is a global financial services company that helps make money work for the world – managing it, moving it and keeping it safe.",
       2025: "BNY is a global financial services platforms company at the heart of the world’s capital markets."}
FEE = {y: ("We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely affected by slowing " + ("in " if y < 2023 else "")
           + "market activity, weak financial markets, underperformance and/or negative trends in savings rates or in investment preferences.") for y in K}
CMP = "The businesses in which we operate are intensely competitive around the world."
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]      # the reading of the earlier vintages, word for word
WORDS = {"ECOMMERCE": r"e-?commerce|electronic commerce", "STREAMING": r"streaming|television|cord-cutting", "EV": r"electric[- ](vehicle|car)",
         "GLP1": r"GLP-?1|obesity|semaglutide", "CYC": r"\bcyclical"}
for y in K:
    quote(F[y], FEE[y])
    quote(F[y], CMP)
    quote(F[y], BUS[y])
    quote(F[y], "NYSE: BK" if "NYSE: BK" in " ".join(lines(F[y])) else "NYSE symbol: BK")
    t = " ".join(lines(F10K[y]) + lines(F[y]))
    assert {k: len(re.findall(rx, t, re.I)) for k, rx in WORDS.items()} == dict.fromkeys(WORDS, 0), (y, {k: re.findall(rx, t, re.I) for k, rx in WORDS.items()})
OWN = "only of the company's own systems"
CLOUD = {2021: quote(F[2021], "we and third parties have begun to incorporate cloud technologies and as our reliance on this technology grows, it may become critical to the operation of our "
                              "systems and platforms.")}
for y in (2022, 2023, 2024):
    CLOUD[y] = quote(F[y], "cloud technologies are becoming increasingly critical to the operation of our systems and platforms")
CLOUD[2025] = quote(F[2025], "emerging technologies such as artificial intelligence and cloud computing are becoming increasingly critical to the operation of our systems and platforms")
CLOUD = {y: f"the FY{y} annual report uses the word {OWN} and its suppliers' ('{x}')" for y, x in CLOUD.items()}
CLI = {2021: "Climate change concerns could adversely affect our business, affect client activity levels and damage our reputation.",
       2022: "Climate change concerns could adversely affect our business, affect client activity levels and damage our reputation.",
       2023: "ESG concerns, including climate change, could adversely affect our business, affect client activity levels, subject us to additional regulatory requirements and damage our "
             "reputation."}
GEN = {y: "names artificial intelligence once, as a source of operational error ('" +
          quote(F[y], "The use of automation, artificial intelligence and other emerging technologies in connection with automated processes " + ("amplifies" if y == 2021 else "may amplify")
                + " the impact of any such error or delay") + "'), and not as a substitute for its services" for y in (2021, 2022, 2023)}
GEN[2023] = ("names generative artificial intelligence as a tool of its own ('" + quote(F[2023], "we have begun to incorporate artificial intelligence technologies, including generative artificial "
             "intelligence, into some of our products, services and processes") + "'), and not as a substitute for its services")
GEN[2024] = ("names artificial intelligence as a tool and a matter of competition ('" + quote(F[2024], "The failure to strategically embrace the potential of artificial intelligence may result "
             "in a competitive disadvantage for us.") + "'), and not as a substitute for its services")
GEN[2025] = ("names artificial intelligence as a tool and a matter of competition ('" + quote(F[2025], "present risks and challenges that may fundamentally alter the competitive landscape and the "
             "markets in which we operate.") + "'), and not as a substitute for its services")
CRY = {y: "In the future, financial technology firms may be able to provide traditional banking products and services by obtaining a bank-like charter, such as the OCC’s fintech charter, or offer "
          "cryptocurrencies." for y in (2021, 2022, 2023)}
CRY[2024] = "In the future, financial technology firms may be able to provide traditional banking products and services by obtaining a bank-like charter or offer cryptocurrencies."
CRY[2025] = ("In the future, financial technology firms may be able to provide traditional banking products and services by obtaining a bank-like charter or offering stablecoins or "
             "cryptocurrencies.")
CRO = {2021: "In 2021, we also announced a strategic initiative to develop a multi-asset digital custody and administration platform for traditional and digital assets, including "
             "cryptocurrencies.",
       2022: "As part of this initiative, we have started to provide custody services for a limited number of cryptocurrencies for select U.S. institutional clients",
       2023: "Our Digital Asset Custody platform offers custody and administration services for Bitcoin and Ether for select U.S. institutional clients",
       2024: "Our Digital Asset Custody platform offers custody and administration services for Bitcoin and Ether for select U.S. institutional clients",
       2025: "digital asset custody and administration services for our clients"}


def theme_notes(y):
    """What the 10-K in force says on each era theme whose scope names no bank (read before any model of the range was built)."""
    if y <= 2023:
        cl = f"has a risk factor on clients and reputation: '{quote(F[y], CLI[y])}'"
    elif y == 2024:
        cl = "names climate change among the sustainability concerns of its clients: '" + quote(F[y], "Sustainability concerns, including a focus on climate change and diversity, could "
             "adversely affect our business, affect client activity levels, subject us to additional regulatory requirements and damage our reputation.") + "'"
    else:
        assert not re.search("climate change", " ".join(lines(F[y]) + lines(F10K[y])), re.I)
        cl = "does not contain the words climate change"
    return {"ECOMMERCE": f"the FY{y} annual report does not contain the word", "STREAMING": f"the FY{y} annual report does not contain the word",
            "ENERGY_TRANSITION": f"the FY{y} annual report {cl}", "EV": f"the FY{y} 10-K and its annual report do not name electric vehicles",
            "GENAI": f"the FY{y} annual report {GEN[y]}", "GLP1": f"the FY{y} 10-K and its annual report name neither the drugs nor obesity"}


def co_text(z, y):
    """The company's own figure of year z as the vintage of year y holds it, with GAAP beside it."""
    if z <= 2020:
        return PREV["eps_company"][str(z)]
    e = [CO[k][z] for k in CO if k <= y and z in CO[k]][-1]
    g = [GAAP[k][z] for k in K if k <= y and z in GAAP[k]][-1]
    return f"${e:.2f} {XCL[z]} (GAAP ${g:.2f})"


def norm_text(y, recast=False):
    y0 = y - 9
    parts = ["diluted EPS from continuing operations, on the merged company's share"]
    if y0 <= 2012:
        parts[0] += ": 2012 GAAP, no filing prints that year without one-off items"
    co = [f"{z} {co_text(z, y)}" for z in range(max(2013, y0), y + 1) if z != 2021 or y > 2021]
    parts.append(", ".join(co[:-1]) + " and " + co[-1] + " are the company's own figures, kept where its later 10-Ks print the years at GAAP only or no longer print them")
    if y == 2021:
        parts.append(f"2021 $4.14 is {G21}")
    if recast:
        parts.append("the revised supplement restates revenue, pre-tax income and GAAP EPS of 2022 ($2.88) and 2023 ($3.89) for new accounting on renewable energy investments and prints no EPS "
                     "without the notable items, so the 10-K's figures stand")
    parts.append("no year in the history needs the AAPL FY2002 test or its mirror")
    return "; ".join(parts)


V = []


def vintage(y, recast=False):
    """A 10-K vintage: the ten fiscal years to the latest one, each figure from the latest filing that reports it. recast: the FY2023 history again on
    2024-03-26, when the revised supplement restates revenue and pre-tax income of 2022 and 2023 (a recast 8-K is a vintage from its own day where it
    moves a consolidated figure)."""
    by, st, me = SRC[S["recast"]]["published"] if recast else PUB[y], STM[y], S["recast"] if recast else S[y]
    pv = V[-1] if V else PREV
    fig = {m: dict(st[m][1]) for m in ("rev", "pretax", "tax", "fees", "am", "nii")}
    if recast:
        for m in fig:
            fig[m] = {2023: RC[m][3][RC_FY[m]], 2022: RC[m][3][RC_FY[m] + 1]}
    eps, rev, sh, esrc, rsrc, ssrc, comp_ = {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        rev[zs], rsrc[zs] = (round(fig["rev"][z] / 1000, 4), me) if z in fig["rev"] else (pv["revenue_usd_b"][zs], pv["revenue_sources"][zs])
        sh[zs], ssrc[zs] = (round(st["shares"][1][z], 3), S[y]) if z in st["shares"][1] else (pv["diluted_shares_m"][zs], pv["shares_sources"][zs])
        if y >= 2022 and z in CO[y]:                  # the company's own figure in this 10-K
            eps[zs], esrc[zs] = CO[y][z], S[y]
        elif z == 2021 and y == 2021:
            eps[zs], esrc[zs] = st["eps"][1][z], S[y]
        else:
            eps[zs], esrc[zs] = pv["eps_normalized"][zs], pv["eps_sources"][zs]
        if z >= 2013 and not (z == 2021 and y == 2021):
            comp_[zs] = co_text(z, y)
    revy, rev0, pt, tx = fig["rev"][y], fig["rev"][y - 1], fig["pretax"][y], fig["tax"][y]
    margin, lab = r2(pt / revy * 100), f"FY{y % 100:02d}"
    ni = "Net interest income" if y >= 2024 or recast else "Net interest revenue"
    comp = {INV: fig["fees"], "Investment management and performance fees": fig["am"], ni: fig["nii"]}
    comp["Other fee revenue, investment and other revenue"] = {z: fig["rev"][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    groups = [[g, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y]))] for g, c in comp.items()]
    groups.sort(key=lambda x: -x[1])
    assert all(c[z] > 0 for c in comp.values() for z in (y, y - 1)), groups
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${revy:,.0f}M" + (" (as restated on 2024-03-26)" if recast else "")
    used = sorted(set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {S[y], me}, key=SN)
    out = dict(
        published=by, sources=[me] + [s for s in used if s != me], fy_label=lab, kind="DURABLE",
        why=f"'{BUS[y]}' '{FEE[y]}' '{CMP}' (FY{y} 10-K, business description and risk factors): " + DUR,
        eps_normalized=eps, eps_sources=esrc, eps_excluded={}, eps_first_excluded={}, eps_company=comp_, revenue_usd_b=rev,
        revenue_sources=rsrc, diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin,
        prev_fy_op_margin_note=mnote, prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(tx / pt, 4), tax_note=f"{lab} income taxes ${tx:,.0f}M on pre-tax ${pt:,.0f}M",
        business_line=PREV["business_line"], groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=BNYM, exchange="NYSE", symbol="BK",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=([RC[m][0] for m in fig] if recast else [st[m][0] for m in st]) + ([CO_ROW[y]] if y in CO_ROW else []),
        normalization=norm_text(y, recast), cloud_note=CLOUD[y], theme_notes=theme_notes(y), crypto_quote=quote(F[y], CRY[y]), crypto_own_quote=quote(F[y], CRO[y]))
    if recast:
        out["tenk_published"] = PUB[y]         # notices still count from the 10-K
    return out


RC_FY = {}                                     # where each row's full years start: after the five quarters and any growth columns
for m, w in {"rev": (17697, 16529), "pretax": (4283, 3480), "tax": (979, 937), "fees": (8843, 8529), "am": (3058, 3299), "nii": (4345, 3504)}.items():
    v = RC[m][3]
    RC_FY[m] = next(i for i in range(5, len(v) - 1) if (v[i], v[i + 1]) == w)
for y_, r_ in ((2021, False), (2022, False), (2023, False), (2023, True), (2024, False), (2025, False)):
    V.append(vintage(y_, r_))
assert [v["published"] for v in V] == sorted(v["published"] for v in V)
assert all(V[4]["revenue_usd_b"][z] == V[3]["revenue_usd_b"][z] for z in ("2022", "2023"))     # the FY2024 10-K repeats the restated revenue

# ── prints: each release's own condensed statement of income (the quarter, the quarter before, the year-ago quarter[, year to date, prior]) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"fees": INV, "nonint": "Total fee and other revenue", "nii": NII, "provision": "Provision for credit losses", "expense": "Total noninterest expense",
        "pretax": "Income before (income )?taxes", "tax": "Provision for income taxes"}


def statement(fl, n_):
    a_ = first(fl, r"^Condensed Consolidated Income Statement$")
    d_ = {m: row(fl, lab, n_, a_, a_ + 62) for m, lab in STMT.items()}
    tot = row(fl, "Total revenue", n_, a_, a_ + 45)[1]
    assert all(abs(d_["nonint"][1][j] + d_["nii"][1][j] - tot[j]) <= 1 for j in range(n_))
    d_["rev"] = (row(fl, "Total revenue", n_, a_, a_ + 45)[0], tot)
    i_ = next(i for i in range(a_, a_ + 70) if re.match(r"Diluted(?: ?\([a-g]\))*\s*\|", lines(fl)[i]))
    d_["eps"] = row(fl, "Diluted", n_, i_, i_ + 1)
    assert max(map(abs, d_["eps"][1])) < 10
    return d_


def five(q, fl):
    """Assets under custody and administration at the quarter's end and a year earlier: the financial supplement's first row, newest quarter first."""
    i_ = next(i for i, x in enumerate(lines(fl)) if re.match(r"(Assets under custody and/or administration \(“AUC/A”\)|AUC/A( at period end)?)", x) and "trillions" in x and "|" in x)
    head_ = next(lines(fl)[j] for j in range(i_, 0, -1) if len(re.findall(r"\b\dQ\d\d\b", lines(fl)[j])) >= 5 and lines(fl)[j].count("|") >= 4 and re.match(r"\dQ\d\d \|", lines(fl)[j]))
    h_ = re.findall(r"\b\dQ\d\d\b", head_)[:5]
    v_ = numbers(lines(fl)[i_].split("|", 1)[1])
    lab = lambda y_: f"{q[1]}Q{y_ % 100:02d}"
    CHECK.setdefault(fl, []).append(lines(fl)[i_])
    assert h_[0] == lab(int(q[3:])) and h_[4] == lab(int(q[3:]) - 1), (q, h_)
    return v_[0], v_[4], lines(fl)[i_]


def derived(r):
    """Growth rates, margins and gaps from the raw figures."""
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    m1, m0, rg = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_m_prior"] / r["revenue_m_prior"] * 100, g("revenue_m")
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(rg), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(g("expense_m") - rg),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=r1((m1 - m0) * 100))


SUM = "investment services fees are the release's own line, treasury services in; the releases no longer print asset, issuer and clearing services fees of the group"
NOTES = {
    "Q4 2021": ("waived money market fees are in, as published", ["Fee revenue increased 4%; or 8% excluding money market fee waivers (c)"]),
    "Q1 2022": ("the charge on business in Russia is in revenue, as published", ["Fee revenue decreased 3%; or was flat excluding an $88 million reduction related to Russia (b)"]),
    "Q2 2022": ("litigation reserves are in expense, as published", ["Notable items related to increased litigation reserves reduced EPS by $0.12."]),
    "Q3 2022": ("the goodwill impairment is in expense and in the margin, as published",
                ["3Q22 results include $(664) million, or $(0.81) per share, primarily related to impairment of goodwill associated with the Investment Management reporting unit, which was driven "
                 "by lower market values and a higher discount rate."]),
    "Q4 2022": ("the loss on the securities portfolio is in revenue and in its growth, as published",
                ["Total revenue of $3.9 billion, decreased 2%; or increased 9% excluding notable items (a)", "Investment and other revenue in 4Q22 included $449 million net loss from repositioning "
                 "the securities portfolio"]),
    "Q1 2023": ("", []),
    "Q2 2023": ("", []),
    "Q3 2023": ("the year-ago quarter's expense holds the goodwill impairment", ["Noninterest expense decreased 16%, primarily related to the 3Q22 goodwill impairment associated with the "
                                                                                 "Investment Management reporting unit."]),
    "Q4 2023": ("the FDIC special assessment is in expense, and the year-ago quarter's revenue holds the loss on the securities portfolio, as published",
                ["Results include $752 million of noninterest expense related to the FDIC special assessment, severance and litigation reserves and a $150 million reduction in investment and "
                 "other revenue primarily related to a fair value adjustment of a contingent consideration receivable related to a prior year divestiture",
                 "Total revenue of $4.3 billion, increased 10%"]),
    "Q1 2024": ("", []),
    "Q2 2024": ("", []),
    "Q3 2024": ("", []),
    "Q4 2024": ("the year-ago quarter's expense holds the FDIC special assessment", ["Total revenue of $4.8 billion, increased 11%; or 8% excluding notable items (a)",
                "Noninterest expense of $3.4 billion, decreased 16%; or increased 2% excluding notable items (a)"]),
    "Q1 2025": ("a disposal gain is in revenue, as published", ["Total revenue of $4.8 billion, increased 6%; or 5% excluding notable items (a)"]),
    "Q2 2025": ("", []), "Q3 2025": ("", []), "Q4 2025": ("", []), "Q1 2026": ("", []), "Q2 2026": ("", []), "Q3 2026": ("", []),
}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
negm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
AVG_LAB = r"Average common shares and equivalents outstanding - diluted( \(in thousands\))?"


def read_release(q, fl):
    """One release: raw figures, EPS, Tier 1 ratio, average diluted shares (quarter[, year]) and the statement's rows."""
    qn = int(q[1])
    st = statement(fl, 3 if qn == 1 else 5)
    v = {m: st[m][1] for m in st}
    for j in range(len(v["rev"])):
        assert abs(v["rev"][j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j, v)
    a1, a0, rc = five(q, FSUP[q])
    im = [i for i, x in enumerate(lines(fl)) if re.match(r"AUM \(in billions\)", x)]
    assert len(im) == 1, (q, im)
    am = numbers(lines(fl)[im[0]].split("|", 1)[1])[0]
    CHECK.setdefault(fl, []).append(lines(fl)[im[0]])
    assert 40 < a1 < 70 and 40 < a0 < 70 and 1700 < am < 2500, (q, a1, a0, am)
    it = [i for i, x in enumerate(lines(fl)) if re.match(r"Tier 1 capital ratio(?: ?\([a-g]\))*\s*\|", x)]
    assert len(it) == 1, (q, it)
    t1 = numbers(lines(fl)[it[0]].split("|", 1)[1])[0]             # the quarter's end is the table's first column
    hd = next(lines(fl)[j] for j in range(it[0], it[0] - 12, -1) if re.match(r"Capital and liquidity ratios", lines(fl)[j], re.I) or re.match(r"(March|June|Sept|Dec)[a-z.]* \d\d, ", lines(fl)[j]))
    want = {1: "March 31", 2: "June 30", 3: "Sept. 30", 4: "Dec. 31"}[qn] + f", {q[3:]}"
    assert re.search(r"(March|June|Sept|Dec)[a-z.]* \d\d, \d{4}", hd).group(0) == want, (q, hd)
    CHECK.setdefault(fl, []).append(lines(fl)[it[0]])
    ix = [i for i, x in enumerate(lines(fl)) if re.match(AVG_LAB + r"\s*\|", x)]
    assert len(ix) == (2 if qn == 4 else 1), (q, ix)
    rs_ = [row(fl, AVG_LAB, 2, i, i + 1, exact=False) for i in ix]
    shares, rsh = [x[1][0] for x in rs_], [x[0] for x in rs_]
    assert all(650000 < x < 900000 for x in shares), (q, shares)
    raw = dict(revenue_m=v["rev"][0], revenue_m_prior=v["rev"][2], revenue_prev_q_m=v["rev"][1], custody_t=a1, custody_t_prior=a0, aum_b=am)
    for m, k_ in (("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k_], raw[k_ + "_prior"] = v[m][0], v[m][2]
    rows = dict({m: st[m][0] for m in st}, custody=rc, aum=lines(fl)[im[0]], tier1=lines(fl)[it[0]], shares=rsh)
    return st, v, raw, t1, shares, rsh, rows


def texts(q, raw, eps, eps0, t1, dil):
    ni = "net interest income" if q[3:] >= "2024" else "net interest revenue"
    return dict(
        sales_note=f"revenue (fee and other revenue and {ni}) {negm(raw['revenue_m'])} vs {negm(raw['revenue_m_prior'])} a year earlier, {negm(raw['revenue_prev_q_m'])} the quarter before",
        custody_note=(f"assets under custody and administration ${raw['custody_t']:.1f} trillion vs ${raw['custody_t_prior']:.1f} trillion a year earlier; "
                      f"assets under management ${raw['aum_b']:,.0f} billion; investment services fees ${raw['fees_m']:,.0f}M vs ${raw['fees_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS {usd(eps)} vs {usd(eps0)}, GAAP",
        shares_note=(f"provision for credit losses {negm(raw['provision_m'])} vs {negm(raw['provision_m_prior'])}; Tier 1 capital ratio {t1:.1f}%; diluted shares "
                     f"{dil:,.0f}M; noninterest expense ${raw['expense_m']:,.0f}M vs ${raw['expense_m_prior']:,.0f}M"))


GREL = {"Q4 2021": 4.14, "Q4 2022": 2.90, "Q4 2023": 4.00, "Q4 2024": 5.80, "Q4 2025": 7.40}


def full_year(q, st, v, shares, rsh):
    """FY actuals of a Q4 release: EPS at the company's own figure without the items it names where the release prints one, the rest GAAP."""
    fy = int(q[3:])
    lab, g_ = f"FY{fy % 100:02d}", v["eps"][3]
    assert g_ == GREL[q], (q, g_)
    if fy == 2021:
        e_, rows = g_, [st["eps"][0]] + rsh
        nn = f"{lab} ${e_:.2f} is GAAP: the {q} release prints no EPS for the year without the litigation reserves and severance expense it names"
        assert not re.search(r"4\.24", " ".join(lines(FREL[q]) + lines(FSLI[q]) + lines(FSUP[q])))
    else:
        e_, rows = CO_REL[q][fy], [st["eps"][0], CO_RROW[q]] + rsh
        nn = f"{lab} ${e_:.2f} is the company's own figure {XCL[fy]} (GAAP ${g_:.2f}, {q} release)"
    m = r2(v["pretax"][3] / v["rev"][3] * 100)
    mnote = f"{lab} income before income taxes {negm(v['pretax'][3])} / revenue ${v['rev'][3]:,.0f}M ({q} release)"
    return dict(fy=fy, fy_label=lab, eps_normalized=e_, eps_gaap=g_, revenue_usd_b=round(v["rev"][3] / 1000, 3), diluted_shares_m=round(shares[1] / 1000, 3), normalization_note=nn,
                op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(v["rev"][4], v["rev"][3])),
                tax_rate=round(v["tax"][3] / v["pretax"][3], 4), tax_note=f"{lab} income taxes {negm(v['tax'][3])} on pre-tax {negm(v['pretax'][3])}", rows=rows)


prints, moved, last = [], [], {p["quarter"]: {**p, **(p.get("restated") or [{}])[-1]} for p in old["prints"]}
for q, fl in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st, v, raw, t1, shares, rsh, rows = read_release(q, fl)
    if q in FTENQ:                           # the 10-Q's own rows match the release
        for m in ("fees", "rev", "expense", "pretax", "nii"):
            rx = re.compile(r"(?:%s)(?: ?\([a-g]\))*(?=\s*\|)" % {**STMT, "rev": "Total revenue"}[m], re.I)
            hit = [numbers(x[rx.match(x).end():])[:1] for x in lines(FTENQ[q]) if rx.match(x)]
            if [v[m][0]] not in hit:
                print("10-Q differs from the release:", q, m, v[m][0], hit[:4])
    yp = last[f"Q{qn} {fy - 1}"]
    for m in ("revenue_m", "expense_m", "fees_m", "pretax_m", "custody_t"):
        if yp["raw"][m] != raw[m + "_prior"] and not (m == "fees_m" and q <= "Q4 2021" and fy == 2021 or m == "fees_m" and fy == 2022 and qn < 4):   # treasury services: another line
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
             diluted_shares_m=round(shares[0] / 1000, 3), rows=rows, release=issued, period_end=f"{fy}-{PE[qn]}", fee_line=INV,
             release_time=f"before the open on {issued}, {pub[:4]}: 8-K {filed}", **texts(q, raw, v["eps"][0], v["eps"][2], t1, shares[0] / 1000),
             next_print=f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})")
    note, qs = NOTES[q]
    for x in qs:
        quote(fl, x)
    p["note"] = SUM + (f"; {note}" if note else "") + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        fa = full_year(q, st, v, shares, rsh)
        pv = [x for x in [PREV] + V if x["fy_label"] == f"FY{(fy - 1) % 100:02d}"][-1]
        assert abs(pv["revenue_usd_b"][str(fy - 1)] - v["rev"][4] / 1000) < 1e-9, (q, "the year before's revenue moved: encode 'restates_revenue'")
        nv = [x for x in V if x["fy_label"] == f"FY{fy % 100:02d}"][0]
        print(q, "full year equals its 10-K:", (nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == (fa["revenue_usd_b"], fa["diluted_shares_m"]), fa["eps_gaap"],
              nv["eps_normalized"][str(fy)])
        p["fy_actual"] = fa
    if q == "Q4 2023":                       # restated twice: the special assessment (FY2023 10-K), then the new accounting on renewable energy investments (the revised supplement)
        t_ = quote(F[2023], "In February 2024, BNY Mellon adjusted its financial results for the fourth quarter and full year ended Dec. 31, 2023 to include an additional $127 million pre-tax "
                            "($97 million after-tax) increase in noninterest expense related to a revised estimate of the FDIC special assessment")
        ra = dict(raw, expense_m=raw["expense_m"] + 127, pretax_m=raw["pretax_m"] - 127)
        assert STM[2023]["expense"][1][2023] == v["expense"][3] + 127 and STM[2023]["pretax"][1][2023] == v["pretax"][3] - 127      # the 10-K's year holds the same step
        ea = r2((256 - 97) / 772.102)
        row(fl, "Net income applicable to common shareholders of The Bank of New York Mellon Corporation", 5)
        rb = dict(raw)
        for m, k_ in (("rev", "revenue_m"), ("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
            rb[k_], rb[k_ + "_prior"] = RC[m][3][0], RC[m][3][4]
        rb["revenue_prev_q_m"] = RC["rev"][3][1]
        assert rb["expense_m"] == ra["expense_m"] and rb["fees_m"] == raw["fees_m"] and rb["fees_m_prior"] == raw["fees_m_prior"], (rb, ra)
        t2 = quote(doc(EV["recast"][0], "8-K__"), "The adoption of ASU 2023-02 had an impact on investment and other revenue and on provision for income taxes on the Company’s consolidated income "
                                                  "statement but did not materially impact the consolidated net income or earnings per share")
        p["restated"] = [
            dict(published=PUB[2023], source=S[2023], raw=ra, **derived(ra), eps_q=ea, eps_q_prior=0.62, rows=[t_], **texts(q, ra, ea, 0.62, t1, shares[0] / 1000),
                 note=p["note"] + f"; the FY2023 10-K adjusts the quarter: '{t_}' (the quarter's EPS after it is computed from net income)"),
            dict(published=SRC[S["recast"]]["published"], source=S["recast"], raw=rb, **derived(rb), eps_q=0.21, eps_q_prior=0.61, rows=[RC[m][0] for m in ("rev", "expense", "pretax", "fees")],
                 **texts(q, rb, 0.21, 0.61, t1, shares[0] / 1000),
                 note=p["note"] + f"; the FY2023 10-K adds $127 million to the FDIC special assessment, and the revised supplement of 2024-03-26 restates both years' quarters: '{t2}'")]
        assert ea == 0.21
    prints.append(p)
    last[q] = {**p, **(p.get("restated") or [{}])[-1]}

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as made (the 8-Ks of June and July say 'subject to' approval) ──
DQ = [("Q2 2022", 0.37, FREL["Q2 2022"], "our Board of Directors approved an increase of the quarterly cash dividend on our common shares by 9% to $0.37 per share.", "Q2 2022 release"),
      ("div23", 0.42, FEV["div23"], "Increased quarterly dividend by 14% to $0.42 per common share in 3Q23", "slides of the Q2 2023 release"),
      ("div24", 0.47, FEV["div24"], "Increased quarterly dividend by 12% to $0.47 per common share in 3Q24", "slides of the Q2 2024 release"),
      ("div25", 0.53, FEV["div25"], "increase in the quarterly cash dividend on our common stock, from $0.47 to $0.53 per share.", "Q2 2025 10-Q"),
      ("div26", 0.63, FEV["div26"], "increase in the quarterly cash dividend on our common stock, from $0.53 to $0.63 per share.", "Q2 2026 10-Q")]
for q_, amt in (("Q2 2025", r"0\.53"), ("Q2 2026", r"0\.63")):        # the release and its exhibits do not state the new rate
    assert not [x for k_ in (FREL, FSLI, FSUP) for x in lines(k_[q_]) if re.search(r"\$?" + amt + r"\b.{0,40}(per (common )?share|quarterly)|(dividend).{0,60}" + amt, x) and "Cash dividends" not in x], q_
DIVS = [dict(published=SRC[S[k]]["published"], quarterly=d, source=S[k], note=f"${d:.2f} a quarter: '{quote(p_, x)}' ({w})") for k, d, p_, x, w in DQ]
CQ = [("Q4 2022", "Board of Directors authorized a new common share repurchase program of $5 billion, effective Jan. 1, 2023."),
      ("Q1 2024", "Board of Directors authorized a new common share repurchase program of $6 billion"),
      ("Q1 2026", "Board of Directors authorized a new common share repurchase program of $10 billion")]
CAPS = [dict(published=SRC[S[k]]["published"], source=S[k], text=f"'{quote(FREL[k], x)}' ({k} release, {SRC[S[k]]['published']})") for k, x in CQ]
assert [x["published"] for x in CAPS] == sorted(x["published"] for x in CAPS)

# ── notices: company filings on deals and business in Russia, text only; a model shows those published since its latest 10-K ──────
NQ = [("russia", FEV["russia"], "Government sanctions and these actions are expected to result in an approximately $100 million one-time reduction in revenue in the first quarter of 2022, and also "
                               "impact the firm’s annual revenue by an estimated $80 million to $100 million going forward.", "8-K", "BNY Mellon has ceased new banking business in Russia: "),
      ("alcentra", FEV["alcentra"], "they have entered into a definitive agreement, pursuant to which Franklin Templeton will acquire BNY Alcentra Group Holdings, Inc. (together with its "
                                    "subsidiaries, “Alcentra”) from the Company.", "8-K", ""),
      ("Q4 2022", FREL["Q4 2022"], "the divestiture of Alcentra", "Q4 2022 release", "assets under management fell in part with "),
      ("Q3 2024", FREL["Q3 2024"], "the announcement of the planned acquisition of Archer, that will deliver an enterprise solution to clients in the fast-growing managed account ecosystem",
       "Q3 2024 release", ""),
      ("Q4 2024", FREL["Q4 2024"], "announced and closed our first acquisition in several years", "Q4 2024 release", "the company ")]
quote(FEV["russia"], "BNY Mellon has ceased new banking business in Russia and suspended investment management purchases of Russian securities.")
NOTICES = [dict(published=SRC[S[k]]["published"], source=S[k], text=f"{t}'{quote(p_, x)}' ({w}, {SRC[S[k]]['published']})") for k, p_, x, w, t in NQ]
assert [x["published"] for x in old["notices"] + NOTICES] == sorted(x["published"] for x in old["notices"] + NOTICES)

# ── outlooks. 2022, 2024 and 2025 guide components or words only: text, no input. From 2026-01-13 the slides guide the year's total revenue in
# numbers ('guides'): method r2's full-year fallback, since no filing guides a quarter ────────────────────────────────────────────
for k, xs in {"out22": ("Total fee revenue ~7% 2022 Outlook Net interest revenue 2022 vs. 2021 $2,618mm ~10%", "Expenses (excluding notable items)(a) ~5.5%$11,385mm"),
              "out24": ("$4.3bn Down ~10% YoY", "$12.3bn ~ Flat YoY", "MEDIUM-TERM FINANCIAL TARGETS ≥33% Pre-tax Margin ≥23% ROTCE", "Note: Medium-term refers to a 3-5 year time horizon."),
              "out25": ("Up YoY Up 1 – 2% YoY 100% +/- Positive $4.3bn $13.6bn $12.5bn Up Mid-Single-Digits % YoY",),
              "upd25": ("Up High-Single-Digits % YoY", "Up ~3%"),
              "out26": (">100 bpsOperating Leverage Up 3–4% YoY $20,028mm $12,912mm Up 5% +/- YoY", "38% +/- Pre-tax Margin (excluding notable items)", "Note: Medium-term refers to a 3-5 year horizon."),
              "upd26": ("UPDATED 2026 OUTLOOK Up 10-11% YoY Up 6-7% YoY ~400 bps",)}.items():
    for x in xs:
        quote(FEV[k], x)
E22 = quote(FREL["Q4 2021"], "As we look to 2022 and beyond, we expect double-digit EPS growth")
for q in FSLI:                                 # no other slides of the range hold an outlook for a year
    has = bool(re.search(r"20\d\d (Financial )?Outlook", " ".join(lines(FSLI[q]))))
    assert has == (q in ("Q4 2021", "Q4 2023", "Q4 2024", "Q2 2025", "Q4 2025", "Q2 2026")), q
NG = "no revenue guide in numbers for a quarter or a year in any filing"
GW = "no revenue, EPS or margin guide in numbers for the quarter or the year in any filing"
MT = "medium-term targets over three to five years"
GOALS = [
    dict(published=SRC[S["out22"]]["published"], source=S["out22"], guide_words=GW, no_guide=NG,
         text=(f"the outlook for 2022 names parts: net interest revenue '~10%' above 2021's $2,618 million, total fee revenue '~7%' above $12,977 million, expenses without notable items '~5.5%' "
               f"above $11,385 million, and EPS in words ('{E22}'); none is a figure for total revenue, EPS or margin"),
         cat3_words="gives no total revenue, EPS or margin outlook in numbers for a quarter or a year, only net interest revenue, fee revenue and expenses for 2022"),
    dict(published=SRC[S["Q4 2022"]]["published"], source=S["Q4 2022"], text="", closed="the outlook for 2022 ends with the report on 2022"),
    dict(published=SRC[S["out24"]]["published"], source=S["out24"], guide_words=GW, no_guide=NG,
         text=(f"the outlook for 2024 names parts: net interest revenue 'Down ~10% YoY' from $4.3 billion and expenses without notable items '~ Flat YoY' at $12.3 billion; the {MT} "
               "(pre-tax margin of at least 33%, return on tangible common equity of at least 23%) guide no year; none is an input"),
         cat3_words="gives no total revenue, EPS or margin outlook in numbers for a quarter or a year, only net interest revenue and expenses for 2024 and medium-term targets"),
    dict(published=SRC[S["out25"]]["published"], source=S["out25"], guide_words=GW, no_guide=NG,
         text=(f"the outlook for 2025 names parts: net interest income 'Up Mid-Single-Digits % YoY', fee revenue 'Up YoY' and expenses without notable items 'Up 1 – 2% YoY'; the {MT} (pre-tax margin of at least 33%) "
               "guide no year; none is a figure for total revenue, EPS or a year's margin"),
         cat3_words="gives no total revenue, EPS or margin outlook in numbers for a quarter or a year, only net interest income, fee revenue and expenses for 2025"),
    dict(published=SRC[S["upd25"]]["published"], source=S["upd25"], guide_words=GW, no_guide=NG,
         text=("the outlook for 2025, updated on 2025-07-15, names parts: net interest income 'Up High-Single-Digits % YoY', fee revenue up in words and expenses without notable items 'Up ~3%'; "
               f"the {MT} (pre-tax margin of at least 33%) guide no year; none is a figure for total revenue, EPS or a year's margin"),
         cat3_words="gives no total revenue, EPS or margin outlook in numbers for a quarter or a year, only net interest income, fee revenue and expenses for 2025"),
    dict(published=SRC[S["out26"]]["published"], source=S["out26"], guide_words=GW, no_guide=NG,
         text=("the same slides guide expenses without notable items 'Up 3–4% YoY' and operating leverage above 100 basis points, components that set no margin step, and new "
               f"{MT} (pre-tax margin of 38% +/-, without notable items), which guide no year"), cat3_words=""),
    dict(published=SRC[S["upd26"]]["published"], source=S["upd26"], guide_words=GW, no_guide=NG,
         text=("the same slides guide expenses without notable items 'Up 6-7% YoY' and operating leverage of about 400 basis points, components that set no margin step; the medium-term targets of January 2026 "
               "over three to five years (pre-tax margin of 38% +/-, without notable items) guide no year"), cat3_words="")]
BASIS = "total revenue without notable items, over 2025's $20,028 million"
row(FREL["Q4 2025"], "Adjusted total revenue – Non-GAAP|Adjusted total revenue", 2, exact=False)
GUIDES = [dict(published=SRC[S["out26"]]["published"], source=S["out26"], kind="fy_revenue", fy=2026, growth=[5.0, 5.0], quote="Up 5% +/- YoY", basis=BASIS),
          dict(published=SRC[S["upd26"]]["published"], source=S["upd26"], kind="fy_revenue", fy=2026, growth=[10.0, 11.0], quote="Up 10-11% YoY", basis=BASIS)]
SYMBOLS = [dict(published=SRC[S["sym"]]["published"], source=S["sym"], symbol="BNY", quote=quote(FEV["sym"], "Common Stock, $0.01 par value | BNY | New York Stock Exchange"),
                note="the first company filing whose cover gives the symbol BNY; the 10-Q of 2026-05-01 still gives BK")]
quote(FTENQ["Q1 2026"], "Common Stock, $0.01 par value | BK | New York Stock Exchange")

# ── the priced share: Yahoo's series against the annual reports' year-end closes (asserted) ───────────────────────────────────
proof = 0
for y in K:
    v_ = row(F[y], "Closing stock price per common share", 3)[1]
    for z, w in zip((y, y - 1, y - 2), v_):
        got = PX[[d for d in TDAYS if d[:4] == str(z)][-1]][2]
        assert abs(got - w) <= 0.02, (z, got, w)
    proof += 1

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["guides"] = old["guides"] + GUIDES
f["dividends"] += DIVS
f["capital"] += CAPS
f["notices"] += NOTICES
f["goals"] = old["goals"] + GOALS
f["symbols"] = SYMBOLS
f["price_basis"] += f" The year-end closes of 2021-2025 match it too: {proof} more."
f["_doc"] = f["_doc"].replace("and gen_bny_2018.py (2018-2021) from", ", gen_bny_2018.py (2018-2021) and gen_bny_2022.py (2022-2026) from")
assert "gen_bny_2022" in f["_doc"], f["_doc"]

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
with open(A.checklist or os.path.join(SP, "checklist_bny_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "year-end closes matched")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp",
          "eps_q", "eps_q_prior", "tier1", "diluted_shares_m")), p.get("ytd_sales_pct"), p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates_revenue"))
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
