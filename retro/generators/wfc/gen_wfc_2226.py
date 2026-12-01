#!/usr/bin/env python3
"""Extend retro/facts/WFC.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_wfc.py to gen_wfc_1821.py: each figure from its own row by label (the row is kept), every rate
computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before
2026-11-27 are read. Run (the downloads, CIK 72971):

    edgar.py index 72971 <dir>
    edgar.py fetch 72971 <dir> --from 2022-01-01 --to 2026-11-27 --forms 10-K 10-Q
    edgar.py fetch 72971 <dir> --from 2022-01-01 --to 2026-11-27 --forms 8-K 8-K/A --acc <every 8-K with an item besides 9.01>

    python3 -I retro/generators/wfc/gen_wfc_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/WFC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wfc_2226.json

--facts-in is the 2008-2021 sheet gen_wfc_1821.py writes (default: retro/facts/WFC.json, which must then hold 2008-2021 only).
Each 10-K of the period gives three years (its Table 1, "Summary of Selected Financial Data", and the statement of income); a year
no 2022-2026 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest filing
that reports it), and a year a later filing republishes on a revised basis takes the later filing's figure from its date.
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/WFC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/WFC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_wfc_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
CIK = 72971
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WFC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "WFC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2021 only"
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


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()%"))
    return -v if neg else v


def cells(r):
    out = []
    for t in r.split("|")[1:]:
        try:
            out.append(num(t))
        except ValueError:
            out.append(None)
    return out


FN = r"(?: ?\(\d+\))*"          # footnote marks after a label, read as part of it


def lab(name):
    """A row label as a regex: the name, optional footnote marks, then the first cell."""
    return rf"{name}{FN} \|"


def rrow(path, label, start=0, stop=None, k=None, ncells=None, allow_none=False, pick=None, first_only=False):
    """The unique rows-format line in [start, stop) whose label matches the regex `label` (case-insensitive), with at least
    `ncells` cells if given (and, with `pick`, the one whose cells satisfy it); returns (row, the first k values)."""
    L = lines(path)
    stop = len(L) if stop is None else stop
    idx = [i for i in range(start, stop) if re.match(label, L[i], re.I) and (ncells is None or len(L[i].split("|")) - 1 >= ncells)
           and (pick is None or pick(cells(L[i])))]
    if first_only:
        idx = idx[:1]
    assert len(idx) == 1, (path, label, len(idx), [L[i][:120] for i in idx[:3]])
    r = L[idx[0]]
    v = cells(r)
    v = v[:k] if k else v
    assert allow_none or None not in v, (path, label, r)
    CHECK.setdefault(path, []).append(r)
    return r, v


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

# ── filings ─────────────────────────────────────────────────────────────────────────────────────────────
K = {"K21": "0000072971-22-000096", "K22": "0000072971-23-000071", "K23": "0000072971-24-000064", "K24": "0000072971-25-000066",
     "K25": "0000072971-26-000133"}
FY = {"K21": 2021, "K22": 2022, "K23": 2023, "K24": 2024, "K25": 2025}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}                 # the annual reports (exhibit 13)
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}               # the 10-K documents (Items 1, 1A, 5)
REL = {"Q4 2021": "0000072971-22-000003", "Q1 2022": "0000072971-22-000107", "Q2 2022": "0000072971-22-000155",
       "Q3 2022": "0000072971-22-000190", "Q4 2022": "0000072971-23-000003", "Q1 2023": "0000072971-23-000083",
       "Q2 2023": "0000072971-23-000126", "Q3 2023": "0000072971-23-000158", "Q4 2023": "0000072971-24-000004",
       "Q1 2024": "0000072971-24-000115", "Q2 2024": "0000072971-24-000170", "Q3 2024": "0000072971-24-000218",
       "Q4 2024": "0000072971-25-000007", "Q1 2025": "0000072971-25-000101", "Q2 2025": "0000072971-25-000170",
       "Q3 2025": "0000072971-25-000239", "Q4 2025": "0000072971-26-000009", "Q1 2026": "0000072971-26-000213",
       "Q2 2026": "0000072971-26-000288", "Q3 2026": "0000072971-26-000318"}
TENQ = {"Q1 2022": "0000072971-22-000113", "Q2 2022": "0000072971-22-000174", "Q3 2022": "0000072971-22-000205",
        "Q1 2023": "0000072971-23-000102", "Q2 2023": "0000072971-23-000138", "Q3 2023": "0000072971-23-000170",
        "Q1 2024": "0000072971-24-000129", "Q2 2024": "0000072971-24-000185", "Q3 2024": "0000072971-24-000243",
        "Q1 2025": "0000072971-25-000129", "Q2 2025": "0000072971-25-000201", "Q3 2025": "0000072971-25-000253",
        "Q1 2026": "0000072971-26-000217", "Q2 2026": "0000072971-26-000302", "Q3 2026": "0000072971-26-000327"}
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}           # the quarterly supplements (the statements)
FPRES = {q: doc_like(a, "EX-99.3__") for q, a in REL.items()}          # the presentations
SUPQ = tuple(REL)                                                       # every release's tables are in its supplement
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
DIVQ = ("Q2 2022", "Q2 2023", "Q2 2024", "Q2 2025", "Q2 2026")          # the 10-Qs that state a dividend increase

# ── sources, numbered in publication order from the next free WFC number ───────────────────────────────────────
SRC = {}
S = {}
items = []
for q, a in REL.items():
    items.append((q, a, f"Wells Fargo {q} earnings release (8-K exhibits 99.1 and 99.2, the quarterly supplement, and the presentation, "
                  "exhibit 99.3)", HTM(FSUP[q]),
                  f"{q} statement of income (five quarters), period-end loans, nonperforming assets, a capital ratio and diluted EPS, "
                  "in the supplement" + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    items.append((k, a, f"Wells Fargo & Company FY{y} 10-K (annual report, exhibit 13, and Items 1, 1A and 5)", HTM(F[k]),
                  f"the three-year summary ({y - 2}-{y}) and the {y - 2}-{y} consolidated statement of income: the FY{y % 100:02d} "
                  "history vintage; Items 1, 1A and 5 and the annual report's risk factors"))
for q in TENQ:
    items.append((q + "Q", TENQ[q], f"Wells Fargo & Company {q} 10-Q", HTM(FTENQ[q]),
                  f"the {q} statement of income, period-end loans and nonperforming assets, compared with the release"
                  + ("; the quarterly common stock dividend the Board approved" if q in DIVQ else "")))
items.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1], x[0]))
n0 = max(int(k[3:]) for k in old["sources"]) + 1
for i, (key, acc, title, fn, supports) in enumerate(items, start=n0):
    p, filed = published(acc)
    sid = f"WFC{i}"
    SRC[sid] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    S[key] = sid
PUB = lambda key: SRC[S[key]]["published"]


# ── the annual reports: the summary of selected financial data and the consolidated statement of income ────────────────
def summary(k):
    """A 10-K's three-year summary of selected financial data (Table 1; its columns interleave the changes): measure -> (row,
    {year: value})."""
    fp, y = F[k], FY[k]
    ys, pos = [y, y - 1, y - 2], [0, 1, 4]
    i0 = first(fp, r"^Table 1: Summary of Selected Financial Data$")
    hdr = lines(fp)[i0 + 2]
    assert [c.strip() for c in hdr.split("|")][1:3] == [str(y), str(y - 1)] and hdr.split("|")[5].strip() == str(y - 2), (k, hdr)
    spec = {"nii": "Net interest income", "nonint": "Noninterest income", "provision": "Provision for credit losses",
            "expense": "Noninterest expense", "eps": "Diluted earnings per common share", "loans": "Loans"}
    out = {}
    for m, name in spec.items():
        r, v = rrow(fp, lab(name), i0, i0 + 40, allow_none=True)
        assert all(v[j] is not None for j in pos), (fp, name, r)
        out[m] = (r, {z: v[j] for z, j in zip(ys, pos)})
    return out


STATEMENT = {"nii": "Net interest income", "nonint": "Total noninterest income", "provision": "Provision for credit losses",
             "expense": "Total noninterest expense", "pretax": r"Income (?:\(loss\) )?before income tax expense(?: \(benefit\))?",
             "tax": r"Income tax expense(?: \(benefit\))?", "eps": r"Diluted earnings(?: \(loss\))? per common share",
             "shares": "Diluted average common shares outstanding"}


def statement(k):
    """A 10-K's consolidated statement of income (three years): measure -> (row, {year: value})."""
    fp, y = F[k], FY[k]
    ys = [y, y - 1, y - 2]
    i = first(fp, r"^Consolidated Statement of Income$", last=True)
    out = {}
    for m, name in STATEMENT.items():
        r, v = rrow(fp, lab(name), i, i + 70, ncells=3, allow_none=True, first_only=True)
        assert None not in v[:3], (fp, name, r)
        out[m] = (r, dict(zip(ys, v[:3])))
    return out


ANN = {k: dict(summary=summary(k), statement=statement(k)) for k in K}
for k in K:     # the statement and the summary agree on the years both print (checked)
    sm, st = ANN[k]["summary"], ANN[k]["statement"]
    for z in st["nii"][1]:
        for m in ("nii", "nonint", "provision", "expense", "eps"):
            assert sm[m][1][z] == st[m][1][z], (k, m, z)

# ── the risk words and the durability reading, each 10-K's own ───────────────────────────────────────────────────
def qq(k, s):
    """Quote a sentence from the 10-K document or its annual report, whichever holds it."""
    return quote(F10K[k] if norm(s) in norm(" ".join(lines(F10K[k]))) else F[k], s)


def ktext(k):
    return norm(" ".join(lines(F10K[k]) + lines(F[k])))


DIVERS = {k: "Wells Fargo & Company is a diversified financial services company." if k in ("K21", "K22", "K23") else
          "Wells Fargo & Company is a leading financial services company." for k in K}
COMP = "The financial services industry is highly competitive."
ECON = {k: "Our financial results have been, and will continue to be, materially affected by general economic conditions" for k in K}
LIST = {k: "As a company with securities listed on the New York Stock Exchange (NYSE), the Parent is subject to the rules of the NYSE "
           "for listed companies" for k in K}
SEGS = {k: "Consumer Banking and Lending; Commercial Banking; Corporate and Investment Banking; and Wealth and Investment Management"
        for k in K}
SEG = {k: f"As of December 31, {FY[k]}, we had four reportable operating segments for management reporting purposes: {SEGS[k]}." for k in K}
# each 10-K's own uses of 'cyclical' (and its forms): none calls the business cyclical (asserted)
CYC_KNOWN = (("business and economic cyclicality", "in the forward-looking factors"), ("countercyclical buffer", "of a capital rule"))
CYC_ALLOWED, CYC_USE = {}, {}
for k in K:
    for s in (DIVERS[k], COMP, ECON[k], LIST[k], SEG[k]):
        qq(k, s)
    txt = ktext(k)
    uses = [txt[max(0, m.start() - 70):m.end() + 50] for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    known = [a for a, _ in CYC_KNOWN]
    assert uses and all(any(a.lower() in u.lower() for a in known) for u in uses), (k, [u for u in uses if not any(
        a.lower() in u.lower() for a in known)])
    CYC_ALLOWED[k] = [(a, w) for a, w in CYC_KNOWN if a.lower() in txt.lower()]
    CYC_USE[k] = "the words are used " + ", ".join(f"{w} ('{a}')" for a, w in CYC_ALLOWED[k][:-1]) + \
        (" and " if len(CYC_ALLOWED[k]) > 1 else "") + "{} ('{}')".format(CYC_ALLOWED[k][-1][1], CYC_ALLOWED[k][-1][0])
    # no 10-K of the period names streaming, online video, electric vehicles, GLP-1 drugs or obesity (asserted)
    assert not re.search(r"streaming|online video|electric vehicle|GLP-1|obesity", txt, re.I), k
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and names competition, a cycle and a competitive field, and does not call "
       "its own business cyclical: {cyc} (the JPM, SCHW, LOW and SHW reading){crypto}; no theme in taxonomy_eras.json is live for a bank "
       "holding company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
# the live themes read on each 10-K's own words (text only; each sentence asserted in its own 10-K)
ECOM = {k: ("Continued technological advances and the growth of e-commerce have made it possible for non-depository institutions to "
            "offer products and services that traditionally were banking products") if k != "K25" else None for k in K}
OILG = {"K21": "Oil, gas and pipelines loans included $5.8 billion and $7.5 billion of senior secured loans outstanding at December 31, "
               "2021 and 2020, respectively",
        "K22": "$1.2 billion and $1.7 billion in the oil, gas and pipelines industry",
        "K23": "$2.0 billion and $1.2 billion in the oil, gas and pipelines industry",
        "K24": "$2.3 billion and $2.0 billion in the oil, gas and pipelines industry",
        "K25": "$1.8 billion and $2.3 billion in the oil, gas and pipelines industry"}
CLIMATE = {k: "The Company expects that climate change will increasingly impact the risk types it manages" if k in ("K21", "K22", "K23")
           else "Our operations and business could be adversely affected by the impacts of climate change." if k == "K24"
           else "Our operations and business could be adversely affected by the impacts of climate change and sustainability-related matters."
           for k in K}
CLOUD = {k: "the use of the internet, mobile devices, and cloud technologies to conduct financial transactions" for k in K}
# the digital currencies sentence (FY2021-FY2024; in the FY2021 annual report a page break falls inside it, so its two halves are
# asserted apart) and the FY2025 10-K's digital assets sentence
CR1 = "In addition, technological advances, including digital currencies and alternative payment methods, may diminish the importance of depository institutions and other"
CR2 = "financial intermediaries in the transfer of funds between parties."
CR25 = ("Additionally, digital assets and alternative payment methods, such as cryptocurrencies, stablecoins, and tokens, as well as "
        "distributed ledger-based payment, clearing, and settlement processes have the potential to reduce reliance on traditional "
        "depository institutions and other financial intermediaries, could lead to a reduction in deposits at banks, and could lead to "
        "changes in how financial services are accessed, offered, and delivered.")
AI = {"K21": "We also use artificial intelligence to help further inform or automate our business decisions and risk management practices",
      "K22": "We also use artificial intelligence to help further inform or automate our business decisions and risk management practices",
      "K23": "We also use artificial intelligence to help further inform or automate certain business decisions, operations, and risk "
             "management practices, as well as to improve our customer service",
      "K24": "Furthermore, technological advances, such as artificial intelligence, and other innovations may be leveraged by competitors to "
             "improve their products and services, efficiencies, operations, and customer service.",
      "K25": "Furthermore, technological advances, such as AI, and other innovations may be leveraged by competitors to develop and improve "
             "their products and services, efficiencies, operations, and customer service."}
CRYPTO, THEME_TEXT = {}, {}
for k in K:
    txt = ktext(k)
    if ECOM[k]:
        qq(k, ECOM[k])
    else:
        assert not re.search(r"e-commerce", txt, re.I), k
    qq(k, OILG[k])
    qq(k, CLIMATE[k])
    qq(k, CLOUD[k])
    qq(k, AI[k])
    if k == "K25":
        CRYPTO[k] = qq(k, CR25)
    else:
        qq(k, CR1)
        qq(k, CR2)
        CRYPTO[k] = f"{CR1} {CR2}"
    THEME_TEXT[k] = dict(
        ECOMMERCE=(f"its words on e-commerce are of competition for banking products ('{ECOM[k]}', FY{FY[k]} 10-K), not of physical "
                   "retail, so it is out of scope") if ECOM[k] else
                  f"no FY{FY[k]} 10-K words name e-commerce, and a bank is not physical retail, so it is out of scope",
        STREAMING=f"no FY{FY[k]} 10-K words name streaming or online video, so it is out of scope",
        ENERGY_TRANSITION=(f"Wells Fargo lends to oil and gas companies ('{OILG[k]}', FY{FY[k]} annual report; '{CLIMATE[k]}') and holds "
                           "no reserves or refining of its own: a lender's exposure, which reaches the provision and nonaccrual signals as "
                           "credit costs, so it is out of scope (the TRGP and OKE reading)"),
        EV=f"no FY{FY[k]} 10-K words name electric vehicles, and a lender is outside the scope's powertrains, parts and fuel retail, so "
           "it is out of scope",
        CLOUD=(f"its cloud words are of cyber risk and its own use of cloud services ('{CLOUD[k]}', FY{FY[k]} annual report), not of "
               "on-premise hardware or data-center outsourcing it sells, so it is out of scope"),
        GENAI=(f"its artificial intelligence words are of its own use of AI" + (" and of competitors'" if k in ("K24", "K25") else "")
               + f" ('{AI[k]}', FY{FY[k]} 10-K), and the scope names no bank, so it is out of scope (the JPM 2022-2026 reading)"),
        GLP1=f"no FY{FY[k]} 10-K words name GLP-1 drugs or obesity, and a bank sells none of the scope's products, so it is out of "
             "scope")


# ── FY2020: excluded as a distorted year since the Q4 2020 print (WFC 2018-2021); the FY2021 and FY2022 10-Ks republish it on the
# revised basis of the 2021 accounting change ($0.43, income before income tax $2,505M), against which the same listed items are
# tested again: it stays excluded, a gap in every vintage that holds 2020 ──────────────────────────────────────────────────
REM = "2020 impacted by customer remediation accruals of $2.2 billion"
IMP = "an impairment of securities of $950 million, or $(0.17) per share"
RS4 = "$(781) million, or ($0.14) per share, impact of restructuring charges"
X20_OLD = old["history_vintages"][-1]["eps_excluded"]["2020"]
assert all(x in X20_OLD for x in (REM, IMP, RS4, "$4,649M"))


def x20(k):
    st = ANN[k]["statement"]
    pre, eps = st["pretax"][1][2020], st["eps"][1][2020]
    assert pre < (pre + 4649) / 2 and eps < (eps + 0.83) / 2, (k, pre, eps)     # under half the year without the items
    return (f"FY20 ${eps:.2f} (diluted EPS, GAAP, as the FY{FY[k]} 10-K republishes it on the revised basis of the 2021 low-income housing "
            f"tax credit accounting change; $0.41 as first reported) stays a distorted year (the AAPL FY2002 test, decided at the Q4 2020 "
            f"print): the items the filings list for 2020 besides the provision, '{REM}' (the Q4 2020 presentation), the year's "
            f"restructuring charges ($1,499M) and '{IMP}' (the Q1 2020 release), are $4,649M before tax against the year's ${pre:,.0f}M "
            f"of income before income tax as revised, and about $0.83 a share at the releases' own conversion ('{RS4}') against "
            f"${eps:.2f}, so reported EPS is under half the year's EPS without them; no filing publishes a figure excluding them, so the "
            "year stays excluded with its own days (the NKE FY2018 rule), a gap once FY2021 is in the history")


def vintage(k, prev):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no 2022-2026
    10-K reports keeps the previous vintage's figure, source and date; FY2020 stays excluded)."""
    y, by = FY[k], PUB(k)
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, st = ANN[k]["summary"], ANN[k]["statement"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub, excl = {}, {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if z == "2020":
            excl[z] = x20(k) if 2020 in sm["eps"][1] else prev["eps_excluded"][z]
        if int(z) in sm["eps"][1]:
            if z != "2020":
                eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z] = round((sm["nii"][1][int(z)] + sm["nonint"][1][int(z)]) / 1000, 3)
        else:
            if z != "2020":
                eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            rev[z] = prev["revenue_usd_b"][z]
        if int(z) in st["shares"][1]:
            sh[z], sh_src[z], sh_pub[z] = st["shares"][1][int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    rev_src = {z: (S[k] if int(z) in sm["eps"][1] else prev["revenue_sources"][z]) for z in years}
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values()) + list(rev_src.values())) if s != S[k]]
    used.sort(key=lambda s: int(s[3:]))
    rows = [sm[m][0] for m in ("nii", "nonint", "provision", "expense", "eps", "loans")] + \
           [st[m][0] for m in ("nii", "nonint", "pretax", "tax", "shares")]
    revy = st["nii"][1][y] + st["nonint"][1][y]
    assert abs(revy / 1000 - rev[str(y)]) < 0.0006
    pre, tax, prov = st["pretax"][1][y], st["tax"][1][y], st["provision"][1][y]
    margin = r2(pre / revy * 100)
    nii, nonint = st["nii"][1], st["nonint"][1]
    groups = [["Net interest income", round(nii[y] / 1000, 3), r1(pct(nii[y - 1], nii[y]))],
              ["Noninterest income", round(nonint[y] / 1000, 3), r1(pct(nonint[y - 1], nonint[y]))]]
    groups.sort(key=lambda g: -g[1])
    lab_ = f"FY{y % 100:02d}"
    crypto = (f"; it names digital {'assets' if k == 'K25' else 'currencies'} as a technology that may reduce the importance of depository "
              f"institutions ('{CRYPTO[k]}', FY{y} 10-K)")
    why = (f"'{DIVERS[k]}' '{COMP}' (FY{y} 10-K, Item 1) '{ECON[k]}' (FY{y} annual report, risk factors); "
           f"{DUR.format(cyc=CYC_USE[k], crypto=crypto)}")
    normalization = ("diluted EPS, each year from the latest filing that reports it, GAAP: no filing publishes a full year excluding "
                     "one-offs; the provision for credit losses, reserve builds and releases included, is a bank's recurring credit cost, "
                     "not a one-off item; FY2020 is excluded as a distorted year (the AAPL FY2002 test)")
    v = dict(
        published=by, sources=[S[k]] + used, fy_label=lab_, kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded=excl, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=f"{lab_} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab_} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_credit_cost=r2(prov / revy * 100), prev_fy_sales_growth=r1(pct(nii[y - 1] + nonint[y - 1], revy)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab_} income tax expense ${tax:,.0f}M on pre-tax ${pre:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line=f"bank holding company: {SEGS[k]}", theme_text=THEME_TEXT[k],
        groups=groups, groups_basis=f"{lab_} revenue by component (net interest income, noninterest income; {lab_} growth)",
        company="Wells Fargo & Company", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=normalization, crypto_quote=CRYPTO[k])
    return v


newV = []
prev = old["history_vintages"][-1]
for k in K:
    v = vintage(k, prev)
    newV.append(v)
    prev = v
# a year a later 10-K republishes on a revised basis takes the later figure from that 10-K's date (each year from the latest filing
# that reports it): the differences are listed and reported
RESTATED_YEARS = {}
for v0, v1 in zip([old["history_vintages"][-1]] + newV, newV):
    for fld in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        d_ = {z: (v0[fld][z], v1[fld][z]) for z in v1[fld] if z in v0[fld] and abs(v0[fld][z] - v1[fld][z]) > 1e-9}
        if d_:
            RESTATED_YEARS[(v1["fy_label"], fld)] = d_


# ── prints: each release's statement of income (five quarters) and its loans and nonperforming assets ──────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def five_q(fp, sup):
    """The five-quarter statement of income (the release's to Q3 2020, the supplement's from Q4 2020): measure -> (row, five values,
    latest first). The supplement's rows carry the % changes and, in the fourth quarter, the years after the five quarters."""
    i = first(fp, r"^CONSOLIDATED STATEMENT OF INCOME$" if sup else r"^FIVE QUARTER CONSOLIDATED STATEMENT OF INCOME$")
    out = {}
    for m, name in STATEMENT.items():
        if m == "provision" and split_provision(fp, i):
            out[m] = split_provision(fp, i)
            continue
        if sup and m == "shares":      # the supplement's statement has no share count: its summary financial data has it
            r, v = rrow(fp, lab(name), first(fp, r"^SUMMARY FINANCIAL DATA$"), i, ncells=5, allow_none=True)
        else:
            r, v = rrow(fp, lab(name), i, i + 75, ncells=5, allow_none=True, first_only=(m == "nii"))
        assert None not in v[:5], (fp, m, r)
        out[m] = (r, v[:5])
    return out


def split_provision(fp, i, n=5):
    """The Q1-Q3 2020 statements print the provision in two rows under "Provision for credit losses:" (debt securities and loans,
    the first quarters of CECL); the provision is their sum (the release's "Provision expense for loans and debt securities of $4.0
    billion"). None where the statement prints one row."""
    L = lines(fp)
    h = [j for j in range(i, i + 40) if L[j] in ("Provision for credit losses:", "Provision (reversal of provision) for credit losses:")]
    if not h:
        return None
    rd, vd = rrow(fp, lab("Debt securities"), h[0] + 1, h[0] + 2, ncells=n)
    rl, vl = rrow(fp, lab("Loans"), h[0] + 2, h[0] + 3, ncells=n)
    return f"{rd} + {rl}", [a + b for a, b in zip(vd[:n], vl[:n])]


def year_stmt(fp, nii_q, sup):
    """The Q4 release's statement of income for the quarter and the year: measure -> (row, the year, the prior year). In the
    releases to Q4 2019, a table of four figures with % changes (quarter, year-ago quarter, %, year, prior year, %); in the Q4 2020
    supplement, the five-quarter statement's year columns (five quarters, two % changes, year, prior year, %)."""
    L = lines(fp)
    if sup:
        i = first(fp, r"^CONSOLIDATED STATEMENT OF INCOME$")
        out = {}
        for m, name in STATEMENT.items():
            r, v = rrow(fp, lab(name), first(fp, r"^SUMMARY FINANCIAL DATA$") if m == "shares" else i, i if m == "shares" else i + 75,
                        ncells=10, allow_none=True, first_only=(m == "nii"))
            assert v[0] is not None and v[7] is not None and v[8] is not None, (fp, m, r)
            out[m] = (r, v[7], v[8])
        return out
    i = [j for j, x in enumerate(L) if re.match(lab("Net interest income"), x, re.I) and len(x.split("|")) == 7
         and cells(x)[0] == nii_q][0]
    out = {}
    for m, name in STATEMENT.items():
        r, v = rrow(fp, lab(name), i - 2, i + 45, ncells=6, allow_none=True, first_only=(m == "nii"))
        assert v[0] is not None and v[3] is not None and v[4] is not None, (fp, m, r)
        out[m] = (r, v[3], v[4])
    return out


def balance(fp, sup):
    """Period-end loans and nonperforming assets (five quarters, latest first). To Q3 2020, the release's five-quarter loans table
    ("Total loans", the row just above the five-quarter nonperforming-assets table) and that table's total; from Q4 2020, the
    supplement's consolidated balance sheet ("Loans") and its nonperforming-assets table, whose rows alternate the amount and its
    percent of loans."""
    L = lines(fp)
    if sup:
        ib = first(fp, r"^CONSOLIDATED BALANCE SHEET$")
        rl, vl = rrow(fp, lab("Loans"), ib, ib + 40, ncells=5)
        h = first(fp, r"^NONPERFORMING ASSETS \(NONACCRUAL LOANS AND FORECLOSED ASSETS\)$")
        rn, vn = rrow(fp, lab("Total nonperforming assets"), h, h + 40, ncells=10, allow_none=True, first_only=True)
        vn = [vn[j] for j in (0, 2, 4, 6, 8)]
        return (rl, vl[:5]), (rn, vn)
    h = first(fp, r"^FIVE QUARTER NONPERFORMING ASSETS")
    il = [j for j in range(h - 20, h) if re.match(lab(r"Total loans(?: \(net of unearned income\))?"), L[j]) and len(L[j].split("|")) == 6]
    assert len(il) == 1, (fp, [L[j] for j in il])
    rl, vl = rrow(fp, re.escape(L[il[0]].split("|")[0].strip()) + r" \|", il[0], il[0] + 1, ncells=5)
    rn, vn = rrow(fp, lab("Total nonperforming assets"), h, h + 40, ncells=5)
    return (rl, vl), (rn, vn)


def capital(q):
    """The release's Common Equity Tier 1 ratio (display only): to Q3 2020 the release's Basel III table (fully phased-in to Q3
    2019); from Q4 2020 the supplement's selected data, the lower of the Standardized and Advanced Approaches."""
    if q in SUPQ:
        r, v = rrow(FREL[q], r"Common Equity Tier 1 \(CET1\) ratio ?(?:\(b\)|\d) \|", allow_none=True)
        return r, v[0], "Common Equity Tier 1 ratio (the Standardized Approach, the binding ratio, estimated)"
    fp = FREL[q]
    r, v = rrow(fp, r"Common Equity Tier 1 to total RWAs anticipated under Basel III( \(Fully Phased-In\))?" + FN + r" \|",
                allow_none=True)
    full = "Fully Phased-In" in r
    return r, v[1], ("Common Equity Tier 1 ratio (fully phased-in, estimated)" if full else "Common Equity Tier 1 ratio (estimated)")


def tenq_check(fq, v, vl, vn):
    """Every signal row of the 10-Q (the quarter and the year-ago quarter: its statement's first two columns) and its
    period-end loans and nonperforming assets must match the release; returns the differences."""
    L = lines(fq)
    h = [j for j, x in enumerate(L) if re.match(r"^Consolidated Statement of Income( \(Unaudited\))?$", x)][0]
    diffs = {}
    for m in ("nii", "provision", "nonint", "expense", "pretax", "eps", "shares"):
        rows_ = [x for x in L[h:h + 90] if re.match(lab(STATEMENT[m]), x, re.I) and len(x.split("|")) >= 3]
        if m == "provision" and split_provision(fq, h, 2):
            rows_ = [split_provision(fq, h, 2)]
            c = rows_[0][1]
            rows_ = [rows_[0][0]]
        else:
            assert rows_, (fq, m)
            c = cells(rows_[0])
        if [c[0], c[1]] != [v[m][0], v[m][4]]:
            diffs[m] = ([c[0], c[1]], [v[m][0], v[m][4]], rows_[0])
    npa = [c for x in L if re.match(lab("Total nonperforming assets"), x, re.I) for c in cells(x)]
    loans = [c for x in L if re.match(lab("Total loans"), x) or re.match(lab("Loans"), x) for c in cells(x)]
    if vn[0] not in npa:
        diffs["npa"] = vn[0]
    if vl[0] not in loans:
        diffs["loans"] = vl[0]
    return diffs


def k_quarter(k):
    """The 10-K's quarterly financial data (eight quarters, latest first): measure -> (row, values)."""
    fp = F[k]
    iq = first(fp, r"^Quarterly Financial Data$", last=True)
    out = {}
    for m, name in STATEMENT.items():
        if m == "tax":
            continue
        out[m] = rrow(fp, lab(name), iq, iq + 60, ncells=8, first_only=(m == "nii"))
    return out


KQ = {k: k_quarter(k) for k in K}


def derived_(raw):
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    return dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
                credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
                expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
                npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
                npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))


prints = []
for q in REL:
    qn, fy = int(q[1]), int(q[3:])
    sup = True
    fp = FSUP[q]
    st = five_q(fp, sup)
    (rl, vl), (rn, vn) = balance(fp, sup)
    v = {m: st[m][1] for m in st}
    rt, cap, cap_label = capital(q)
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][4], expense_m=v["expense"][0], expense_prior_m=v["expense"][4],
               pretax_m=v["pretax"][0], pretax_prior_m=v["pretax"][4], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0],
               loans_prior_m=vl[4])
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    e = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived_(raw), eps_q=v["eps"][0], eps_q_prior=v["eps"][4],
             diluted_shares_m=v["shares"][0], tier1=cap, capital_label=cap_label, npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict(nii=st["nii"][0], nonint=st["nonint"][0], provision=st["provision"][0], expense=st["expense"][0],
                       pretax=st["pretax"][0], eps=st["eps"][0], shares=st["shares"][0], loans=rl, npa=rn, tier1=rt),
             release=rel, release_time=f"before the open on {rel}: 8-K {filed}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in filed, (q, filed)
    p["sales_note"] = (f"revenue (net interest income plus noninterest income) ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M "
                       f"a year earlier, ${raw['revenue_prev_q_m']:,.0f}M the quarter before")
    p["credit_note"] = (f"provision for credit losses ${raw['provision_m']:,.0f}M vs ${raw['provision_prior_m']:,.0f}M; nonperforming "
                        f"assets ${raw['npa_m']:,.0f}M vs ${raw['npa_prior_m']:,.0f}M a year earlier; loans "
                        f"${raw['loans_m']:,.0f}M vs ${raw['loans_prior_m']:,.0f}M")
    p["eps_note"] = f"diluted EPS {e(p['eps_q'])} vs {e(p['eps_q_prior'])}, GAAP"
    p["shares_note"] = (f"diluted shares {p['diluted_shares_m']:,.1f}M; {cap_label} {p['tier1']:.2f}%; noninterest expense "
                        f"${raw['expense_m']:,.0f}M vs ${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    # the release's listed items (its bullets with a per-share effect), quoted: none comes with an EPS excluding it but Q4 2025's
    # quarter, which stays GAAP (the year has no such figure)
    its = [x[1:].strip() for x in lines(FREL[q]) if x.startswith("◦") and re.search(r"per share", x)]
    for x in its:
        quote(FREL[q], x)
    head = [x for x in lines(FREL[q]) if "excluding a notable item" in x]
    if head:
        h0 = quote(FREL[q], "Net income, excluding a notable item, of $5.8 billion, or $1.76 per diluted share")
        p["note"] = (f"the release gives the quarter's EPS excluding its notable item ('{h0}'), a quarter only: the print stays GAAP and "
                     "the year has no figure excluding it; its listed items: " + "; ".join(f"'{x}'" for x in its))
    elif its:
        p["note"] = ("the release gives these items' per-share effects, never an EPS without them, so EPS stays GAAP: "
                     + "; ".join(f"'{x}'" for x in its))
    else:
        p["note"] = ""
    if q in FTENQ:
        p["_tenq"] = tenq_check(FTENQ[q], v, vl, vn)
    if qn == 4:
        a = year_stmt(fp, v["nii"][0], sup)
        revy, revy0 = a["nii"][1] + a["nonint"][1], a["nii"][2] + a["nonint"][2]
        lab_ = f"FY{fy % 100:02d}"
        m_ = r2(a["pretax"][1] / revy * 100)
        fa = dict(fy=fy, fy_label=lab_, eps_normalized=a["eps"][1], revenue_usd_b=round(revy / 1000, 3), diluted_shares_m=a["shares"][1],
                  normalization_note=f"{lab_} ${a['eps'][1]:.2f}, diluted EPS, GAAP ({q} release)",
                  op_margin=m_, op_margin_note=f"{lab_} income before income tax expense ${a['pretax'][1]:,.0f}M / revenue ${revy:,.0f}M ({q} release)",
                  pretax_margin=m_, pretax_margin_note=f"{lab_} income before income tax expense ${a['pretax'][1]:,.0f}M / revenue ${revy:,.0f}M ({q} release)",
                  credit_cost=r2(a["provision"][1] / revy * 100), sales_growth=r1(pct(revy0, revy)),
                  tax_rate=round(a["tax"][1] / a["pretax"][1], 4),
                  tax_note=f"{lab_} income tax expense ${a['tax'][1]:,.0f}M on pre-tax ${a['pretax'][1]:,.0f}M",
                  rows=[a[m][0] for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares")])
        # the year before as this release prints it, against the vintage in force: a revised figure restates it from the release
        vin = [x for x in f["history_vintages"] + newV if x["published"] <= pub][-1]
        p["_prior"] = (vin["eps_normalized"].get(str(fy - 1)), a["eps"][2], vin["revenue_usd_b"][str(fy - 1)], round(revy0 / 1000, 3))
        # the year as the next 10-K prints it, against the release
        kk = f"K{fy % 100:02d}"
        stK = ANN[kk]["statement"]
        p["_k"] = {m: (stK[m][1][fy], a[m][1]) for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares") if stK[m][1][fy] != a[m][1]}
        kq = KQ[kk]
        p["_kq"] = {m: (kq[m][1][:5], v[m]) for m in ("nii", "provision", "nonint", "expense", "pretax", "eps", "shares")
                    if not (kq[m][1][0] == v[m][0] and kq[m][1][4] == v[m][4])}
        p["fy_actual"] = fa
    prints.append(p)

if os.environ.get("WFC_PROBE"):
    for p in prints:
        print(p["quarter"], p["published"], p["raw"]["revenue_m"], p["eps_q"], p["eps_q_prior"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"),
              "TENQ", p.get("_tenq"), "PRIOR", p.get("_prior"), "K", p.get("_k"), "KQ", p.get("_kq"))
    for v in newV:
        print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["prev_fy_op_margin"], v["tax_rate"])
    print("RESTATED_YEARS", RESTATED_YEARS)
    sys.exit(0)

# every 10-Q's signal rows match its release, every 10-K's year its Q4 release's and its quarterly table the release's fourth and
# year-ago quarters (checked)
for p in prints:
    assert not p.pop("_kq", {}), p["quarter"]
    assert not p.pop("_k", {}), p["quarter"]
    assert not p.pop("_tenq", {}), p["quarter"]

# ── a Q4 release that prints the year before on a revised basis restates it from its own date ('restates', 'restates_revenue'):
# Q4 2021 prints FY2020's revenue as the 2021 accounting change revised it (FY2020's EPS stays excluded), Q4 2023 prints FY2022
# as ASU 2018-12 revised it; every other Q4 release's year before equals the vintage in force (checked) ───────────────────────
LIHTC = quote(FSUP["Q4 2021"], "In second quarter 2021, we elected to change our accounting method for low-income housing tax credit "
                               "(LIHTC) investments. We also elected to change the presentation of investment tax credits related to solar energy investments.")
LDTI = quote(FSUP["Q4 2023"], "In first quarter 2023, we adopted Financial Accounting Standards Board (FASB) Accounting Standards Update "
                              "(ASU) 2018-12. We adopted this ASU with retrospective application, which required revision of prior period "
                              "financial statements.")
REVISE = {"Q4 2021": f"the Q4 2021 release prints FY2020's revenue on the revised basis ('{LIHTC}')",
          "Q4 2023": f"the Q4 2023 release prints FY2022 on the revised basis ('{LDTI}')"}
for p in prints:
    pr = p.pop("_prior", None)
    if not pr:
        continue
    e0, e1, r0, r1_ = pr
    lab0 = f"FY{(p['fy'] - 1) % 100:02d}"
    if p["quarter"] in REVISE:
        fa = p["fy_actual"]
        if e0 is not None and e0 != e1:
            fa["restates"] = {str(p["fy"] - 1): e1}
            fa["restates_note"] = f"{lab0} ${e1:.2f} from ${e0:.2f}: {REVISE[p['quarter']]}"
        assert abs(r0 - r1_) > 0.0006
        fa["restates_revenue"] = {str(p["fy"] - 1): r1_}
        fa["restates_revenue_note"] = f"{lab0} revenue ${r1_:.3f}B from ${r0:.3f}B: {REVISE[p['quarter']]}"
    else:
        assert e0 == e1 and abs(r0 - r1_) < 0.0006, (p["quarter"], pr)
assert prints[0]["fy_actual"]["restates_revenue"] == {"2020": 74.264} and "restates" not in prints[0]["fy_actual"]
assert [p for p in prints if p["quarter"] == "Q4 2023"][0]["fy_actual"]["restates"] == {"2022": 3.27}

f["history_vintages"] = old["history_vintages"] + newV
f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as approved or declared ───────
D22a = qq("K21", "On January 25, 2022, the Board approved an increase to the Company’s first quarter 2022 common stock dividend to $0.25 per share.")
D22 = quote(FTENQ["Q2 2022"], "On July 26, 2022, the Board approved an increase to the Company’s third quarter 2022 common stock dividend to $0.30 per share.")
D23 = quote(FTENQ["Q2 2023"], "On July 25, 2023, the Board approved an increase to the Company's third quarter 2023 common stock dividend to $0.35 per share.")
D24 = quote(FTENQ["Q2 2024"], "On July 23, 2024, the Board approved an increase to the Company's third quarter 2024 common stock dividend to $0.40 per share.")
D25 = quote(FTENQ["Q2 2025"], "On July 29, 2025, the Board approved an increase to the Company’s third quarter 2025 common stock dividend to $0.45 per share.")
D26 = quote(FTENQ["Q2 2026"], "On July 28, 2026, the Board approved an increase to the Company’s third quarter 2026 common stock dividend to $0.50 per share.")
# the Q2 releases state each rate only as expected, before the Board's meeting: not yet declared (the 2013 reading)
for q, x in (("Q2 2022", "Third quarter 2022 common stock dividend is expected to be $0.30 per share"),
             ("Q2 2023", "Third quarter 2023 common stock dividend is expected to be $0.35 per share"),
             ("Q2 2024", "Third quarter 2024 common stock dividend is expected to be $0.40 per share"),
             ("Q2 2025", "Third quarter 2025 common stock dividend is expected to be $0.45 per share"),
             ("Q2 2026", "Third quarter 2026 common stock dividend is expected to be $0.50 per share")):
    quote(FREL[q], x)
f["dividends"] = old["dividends"] + [
    dict(published=PUB("K21"), quarterly=0.25, source=S["K21"], note=f"$0.25 a quarter: '{D22a}' (FY2021 annual report; no earlier filing "
         "read states the rate)"),
    dict(published=PUB("Q2 2022Q"), quarterly=0.30, source=S["Q2 2022Q"],
         note=f"$0.30 a quarter: '{D22}' (Q2 2022 10-Q; the Q2 2022 release gave it as an expected rate)"),
    dict(published=PUB("Q2 2023Q"), quarterly=0.35, source=S["Q2 2023Q"],
         note=f"$0.35 a quarter: '{D23}' (Q2 2023 10-Q; the Q2 2023 release gave it as an expected rate)"),
    dict(published=PUB("Q2 2024Q"), quarterly=0.40, source=S["Q2 2024Q"],
         note=f"$0.40 a quarter: '{D24}' (Q2 2024 10-Q; the Q2 2024 release gave it as an expected rate, 'subject to approval')"),
    dict(published=PUB("Q2 2025Q"), quarterly=0.45, source=S["Q2 2025Q"],
         note=f"$0.45 a quarter: '{D25}' (Q2 2025 10-Q; the Q2 2025 release gave it as an expected rate)"),
    dict(published=PUB("Q2 2026Q"), quarterly=0.50, source=S["Q2 2026Q"],
         note=f"$0.50 a quarter: '{D26}' (Q2 2026 10-Q; the Q2 2026 release gave it as an expected rate)"),
]

# the outlooks the presentations give are net interest income and noninterest expense (components of revenue and cost) and a return
# target in words: quoted, not encoded
NII = ("net interest income, a component of revenue (noninterest income is not guided), so no revenue guide is derived (the MSFT "
       "segment rule, as JPM's and WFC 2021's net interest income outlooks), not encoded")
EXP = "an expense level: a cost component, not encoded"
NG = [("Q4 2021", FPRES, "2022 net interest income could potentially be up to ~ 8% higher than the full year 2021 level of $35.8 billion", NII),
      ("Q4 2022", FPRES, "2023 net interest income could potentially be ~ 10% higher than the full year 2022 level of $45.0 billion", NII),
      ("Q4 2023", FPRES, "2024 net interest income could potentially be ~7-9% lower than the full year 2023 level of $52.4 billion", NII),
      ("Q2 2024", FPRES, "Expect 2024 noninterest expense to be ~$54.0 billion, up from prior guidance of ~$52.6 billion", EXP),
      ("Q4 2024", FPRES, "2025 net interest income is expected to be ~1 to 3% higher than 2024 net interest income of $47.7 billion", NII),
      ("Q4 2024", FPRES, "Expect 2025 noninterest expense to be ~$54.2 billion", EXP),
      ("Q4 2025", FREL, "have set a new medium-term target of 17-18%",
       "a return on average tangible common equity target, a ratio of earnings to equity with no year or level of earnings: words, not "
       "encoded"),
      ("Q1 2026", FPRES, "Expect 2026 net interest income (NII) to be +/- $50 billion, unchanged from prior guidance", NII),
      ("Q1 2026", FPRES, "Expect 2026 noninterest expense to be ~$55.7 billion, unchanged from prior guidance", EXP)]
DOC = {id(FPRES): "the presentation, exhibit 99.3", id(FREL): "the release, exhibit 99.1"}
f["no_guide"] = old["no_guide"] + [
    dict(published=PUB(q), source=S[q], note=f"'{quote(src[q], t)}' ({q}, {DOC[id(src)]}): {why}") for q, src, t, why in NG]

for key in ("_doc", "ticker", "guides", "events", "company_names", "splits", "listings", "distributions", "rule_t", "no_print",
            "fiscal_calendar", "price_basis"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends", "no_guide"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "WFC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_wfc_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
print("RESTATED_YEARS", RESTATED_YEARS)
for v in newV:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["tax_rate"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), p["note"][:80])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
