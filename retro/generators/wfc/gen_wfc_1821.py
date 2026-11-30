#!/usr/bin/env python3
"""Extend retro/facts/WFC.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wfc.py and gen_wfc_1417.py: each figure from its own row by label (the row is kept), every rate
computed, every quoted sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before
2021-12-31 are read. Run (the downloads, CIK 72971):

    edgar.py index 72971 <dir>
    edgar.py fetch 72971 <dir> --from 2017-12-31 --to 2021-12-31 --forms 10-K 10-Q
    edgar.py fetch 72971 <dir> --from 2017-12-31 --to 2021-12-31 --forms 8-K 8-K/A --acc <every 8-K with an item besides 9.01>

    python3 -I retro/generators/wfc/gen_wfc_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/WFC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wfc_1821.json

--facts-in is the 2008-2017 sheet gen_wfc_1417.py writes (default: retro/facts/WFC.json, which must then hold 2008-2017 only).
A year no 2018-2021 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest
filing that reports it). The FY2020 10-K gives three years (its Table 1, "Summary of Selected Financial Data"), the earlier 10-Ks six.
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/WFC.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/WFC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_wfc_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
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
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2017 only"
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
K = {"K17": "0000072971-18-000272", "K18": "0000072971-19-000227", "K19": "0000072971-20-000217", "K20": "0000072971-21-000197"}
FY = {"K17": 2017, "K18": 2018, "K19": 2019, "K20": 2020}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}                 # the annual reports (exhibit 13)
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}               # the 10-K documents (Items 1, 1A, 5)
REL = {"Q4 2017": "0000072971-18-000006", "Q1 2018": "0000072971-18-000299", "Q2 2018": "0000072971-18-000365",
       "Q3 2018": "0000072971-18-000434", "Q4 2018": "0000072971-19-000013", "Q1 2019": "0000072971-19-000243",
       "Q2 2019": "0000072971-19-000311", "Q3 2019": "0000072971-19-000383", "Q4 2019": "0000072971-20-000011",
       "Q1 2020": "0000072971-20-000230", "Q2 2020": "0000072971-20-000280", "Q3 2020": "0000072971-20-000332",
       "Q4 2020": "0000072971-21-000008", "Q1 2021": "0000072971-21-000206", "Q2 2021": "0000072971-21-000254",
       "Q3 2021": "0000072971-21-000294"}
TENQ = {"Q1 2018": "0000072971-18-000324", "Q2 2018": "0000072971-18-000408", "Q3 2018": "0000072971-18-000471",
        "Q1 2019": "0000072971-19-000254", "Q2 2019": "0000072971-19-000331", "Q3 2019": "0000072971-19-000406",
        "Q1 2020": "0000072971-20-000236", "Q2 2020": "0000072971-20-000288", "Q3 2020": "0000072971-20-000338",
        "Q1 2021": "0000072971-21-000221", "Q2 2021": "0000072971-21-000267", "Q3 2021": "0000072971-21-000317"}
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FSUP = {q: doc_like(a, "EX-99.2__") for q, a in REL.items()}           # the quarterly supplements (from Q4 2020: the statements)
FPRES = {q: doc_like(a, "EX-99.3__") for q, a in REL.items() if q in ("Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021")}
SUPQ = ("Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021")                     # the releases whose tables are in the supplement
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
CFPB = "0000072971-18-000305"                                         # the 8-K of 2018-04-20 (Items 2.02, 8.01) revising Q1 2018
CFPBA = "0000072971-18-000307"                                        # its 8-K/A (Item 2.02), the same evening
FCFPB, FCFPBA = doc_like(CFPB, "8-K__"), doc_like(CFPBA, "8-K_A__")
ASSET = "0000072971-18-000229"                                        # the 8-K of 2018-02-02 (Item 8.01): the consent order
FASSET = doc_like(ASSET, "EX-99.2__")

# ── sources, numbered in publication order from WFC77 ─────────────────────────────────────────────────────────
SRC = {}
S = {}
items = []
for q, a in REL.items():
    sup = q in SUPQ
    items.append((q, a, f"Wells Fargo {q} earnings release (8-K exhibit" + ("s 99.1 and 99.2, the quarterly supplement" if sup else " 99.1")
                  + (", and the presentation, exhibit 99.3" if q in FPRES else "") + ")",
                  HTM(FSUP[q] if sup else FREL[q]),
                  f"{q} " + ("statement of income (five quarters), period-end loans, nonperforming assets, a capital ratio and diluted EPS, "
                             "in the supplement" if sup else
                             "five-quarter statement of income, period-end loans, nonperforming assets, a capital ratio and diluted EPS")
                  + ("; the full year's actuals" if q.startswith("Q4") else "")))
for k, a in K.items():
    y = FY[k]
    span = f"{y - 2}-{y}" if k == "K20" else f"{y - 5}-{y}"
    items.append((k, a, f"Wells Fargo & Company FY{y} 10-K (annual report, exhibit 13, and Items 1, 1A and 5)", HTM(F[k]),
                  f"the {'three' if k == 'K20' else 'six'}-year summary ({span}), the {y - 2}-{y} consolidated statement of income and the "
                  f"quarterly financial data: the FY{y % 100:02d} history vintage; Items 1, 1A and 5 and the annual report's risk factors"))
items.append(("CFPB", CFPB, "Wells Fargo & Company 8-K (Items 2.02 and 8.01) of 2018-04-20: first quarter 2018 results revised for an "
              "additional legal accrual", HTM(FCFPB), "Q1 2018 diluted EPS revised to $0.96 from $1.12 (an additional $800 million legal "
              "accrual in noninterest expense, not tax deductible)"))
for q in ("Q2 2018", "Q2 2019", "Q2 2020", "Q2 2021"):
    items.append((q + "Q", TENQ[q], f"Wells Fargo & Company {q} 10-Q", HTM(FTENQ[q]),
                  {"Q2 2018": "the quarterly common stock dividend increased to $0.43 a share on July 24, 2018, as approved by the Board",
                   "Q2 2019": "the quarterly common stock dividend increased to $0.51 a share on July 23, 2019, as approved by the Board",
                   "Q2 2020": "the third quarter 2020 common stock dividend reduced to $0.10 a share on July 28, 2020",
                   "Q2 2021": "the third quarter 2021 common stock dividend increased to $0.20 a share, approved by the Board on July 27, 2021"}[q]))
items.append(("ASSET", ASSET, "Wells Fargo & Company 8-K (Item 8.01) of 2018-02-02: the consent order with the Federal Reserve, its press "
              "release and presentation", HTM(FASSET), "the consent order's asset cap and the presentation's estimate of its 2018 net "
              "income effect (no guide)"))
for q in ("Q1 2018",):
    items.append((q + "Q", TENQ[q], f"Wells Fargo & Company {q} 10-Q", HTM(FTENQ[q]),
                  "the first quarter 2018 statement of income with the additional $800 million legal accrual"))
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
    """A 10-K's summary of selected financial data (six years to FY2019, three in the FY2020 10-K, whose columns interleave the
    changes): measure -> (row, {year: value})."""
    fp, y = F[k], FY[k]
    if k == "K20":
        ys, pos = [y, y - 1, y - 2], [0, 1, 4]
        i0 = first(fp, r"^Table 1: Summary of Selected Financial Data$")
    else:
        ys, pos = list(range(y, y - 6, -1)), list(range(6))
        i0 = first(fp, r"^Table 1: Six-Year Summary of Selected Financial Data")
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
        r, v = rrow(fp, lab(name), i, i + 70, ncells=3, allow_none=True)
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
DIVERS = {k: "Wells Fargo & Company is a diversified financial services company." for k in K}
COMP = "The financial services industry is highly competitive."
ECON = {k: ("our" if k != "K20" else "Our") + " financial results have been, and will continue to be, materially affected by general "
           "economic conditions" for k in K}
LIST = {k: "As a company with securities listed on the New York Stock Exchange (NYSE), the Parent is subject to the rules of the NYSE "
           "for listed companies" for k in K}
SEGS = {"K17": "Community Banking; Wholesale Banking; and Wealth and Investment Management",
        "K18": "Community Banking; Wholesale Banking; and Wealth and Investment Management",
        "K19": "Community Banking; Wholesale Banking; and Wealth and Investment Management",
        "K20": "Consumer Banking and Lending; Commercial Banking; Corporate and Investment Banking; and Wealth and Investment Management"}
SEG = {"K17": f"We have three operating segments for management reporting purposes: {SEGS['K17']}.",
       "K18": f"We have three operating segments for management reporting purposes: {SEGS['K18']}.",
       "K19": f"As of December 31, 2019, we had three operating segments for management reporting purposes: {SEGS['K19']}.",
       "K20": f"As of December 31, 2020, we had four reportable operating segments for management reporting purposes: {SEGS['K20']}."}
# each 10-K's own uses of 'cyclical' (and 'cyclically', 'cyclicality', 'countercyclical'): none calls the business cyclical (asserted)
CYC_KNOWN = (("business and economic cyclicality", "in the forward-looking factors"), ("countercyclical buffer", "of a capital rule"),
             ("Cyclical retailers", "of a loan category"))
CYC_ALLOWED, CYC_USE = {}, {}
for k in K:
    quote(F10K[k] if norm(DIVERS[k]) in norm(" ".join(lines(F10K[k]))) else F[k], DIVERS[k])
    quote(F10K[k] if norm(COMP) in norm(" ".join(lines(F10K[k]))) else F[k], COMP)
    quote(F[k] if norm(ECON[k]) in norm(" ".join(lines(F[k]))) else F10K[k], ECON[k])
    quote(F10K[k] if norm(LIST[k]) in norm(" ".join(lines(F10K[k]))) else F[k], LIST[k])
    quote(F10K[k] if norm(SEG[k]) in norm(" ".join(lines(F10K[k]))) else F[k], SEG[k])
    txt = norm(" ".join(lines(F10K[k]) + lines(F[k])))
    uses = [txt[max(0, m.start() - 70):m.end() + 50] for m in re.finditer(r"\w*cyclical\w*", txt, re.I)]
    known = [a for a, _ in CYC_KNOWN]
    assert uses and all(any(a.lower() in u.lower() for a in known) for u in uses), (k, [u for u in uses if not any(
        a.lower() in u.lower() for a in known)])
    CYC_ALLOWED[k] = [(a, w) for a, w in CYC_KNOWN if a.lower() in txt.lower()]
    CYC_USE[k] = "the words are used " + ", ".join(f"{w} ('{a}')" for a, w in CYC_ALLOWED[k][:-1]) + \
        (" and " if len(CYC_ALLOWED[k]) > 1 else "") + "{} ('{}')".format(CYC_ALLOWED[k][-1][1], CYC_ALLOWED[k][-1][0])
    # no 10-K of the period names streaming, online video or electric vehicles (asserted)
    assert not re.search(r"streaming|online video|electric vehicle", txt, re.I), k
DUR = ("DURABLE, risk 2: the 10-K ties results to the economy and names competition, a cycle and a competitive field, and does not call "
       "its own business cyclical: {cyc} (the JPM, SCHW, LOW and SHW reading){crypto}; no theme in taxonomy_eras.json is live for a bank "
       "holding company on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP "
       "obesity rule)")
# the live themes read on each 10-K's own words (text only; each sentence asserted in its own 10-K)
ECOM = {k: "Continued technological advances and the growth of e-commerce have made it possible for non-depository institutions to "
           "offer products and services that traditionally were banking products" for k in K}
OILG = {"K17": "The oil and gas loan portfolio totaled $12.5 billion, or 1% of total outstanding loans at December 31, 2017",
        "K18": "The oil and gas loan portfolio totaled $12.2 billion, or 1% of total outstanding loans at December 31, 2018",
        "K19": "Oil, gas and pipeline loans totaled $13.6 billion, or 1% of total outstanding loans, at December 31, 2019",
        "K20": "Oil, gas and pipelines loans included $7.5 billion and $9.2 billion of senior secured loans outstanding at December 31, "
               "2020 and 2019, respectively"}
CLIMATE = {k: ("changes in consumer behavior or other market conditions, such as in response to climate change and other environmental and "
               "sustainability concerns, may adversely affect borrowers in certain industries or sectors") if k in ("K19", "K20") else None
           for k in K}
CLOUD = {k: ("the use of the internet, mobile devices, and cloud technologies to conduct financial transactions") if k != "K17" else None
         for k in K}
CRYPTO = {k: ("In addition, technological advances, including digital currencies, may diminish the importance of depository "
              "institutions and other financial intermediaries in the transfer of funds between parties.") if k != "K17" else None
          for k in K}
THEME_TEXT = {}
for k in K:
    txt = norm(" ".join(lines(F10K[k]) + lines(F[k])))
    quote(F[k] if norm(ECOM[k]) in norm(" ".join(lines(F[k]))) else F10K[k], ECOM[k])
    quote(F[k], OILG[k])
    if CLIMATE[k]:
        quote(F[k] if norm(CLIMATE[k]) in norm(" ".join(lines(F[k]))) else F10K[k], CLIMATE[k])
    if CLOUD[k]:
        quote(F[k] if norm(CLOUD[k]) in norm(" ".join(lines(F[k]))) else F10K[k], CLOUD[k])
    else:
        assert not re.search(r"\bcloud", txt, re.I), k
    if CRYPTO[k]:
        quote(F[k] if norm(CRYPTO[k]) in norm(" ".join(lines(F[k]))) else F10K[k], CRYPTO[k])
    else:
        assert not re.search(r"crypto|digital currenc|digital asset|blockchain|distributed ledger", txt, re.I), k
    if k != "K17":   # no other crypto words: the one sentence is the 10-K's only use
        assert len(re.findall(r"crypto|digital currenc|digital asset|blockchain|distributed ledger", txt, re.I)) == 1, k
    THEME_TEXT[k] = dict(
        ECOMMERCE=f"its words on e-commerce are of competition for banking products ('{ECOM[k]}', FY{FY[k]} 10-K), not of physical "
                  "retail, so it is out of scope",
        STREAMING=f"no FY{FY[k]} 10-K words name streaming or online video, so it is out of scope",
        ENERGY_TRANSITION=(f"Wells Fargo lends to oil and gas companies ('{OILG[k]}', FY{FY[k]} annual report"
                           + (f"; '{CLIMATE[k]}'" if CLIMATE[k] else "") + ") and holds no reserves or refining of its own: a lender's "
                           "exposure, which reaches the provision and nonaccrual signals as credit costs, so it is out of scope (the TRGP "
                           "and OKE reading)"),
        EV=f"no FY{FY[k]} 10-K words name electric vehicles, and a lender is outside the scope's powertrains, parts and fuel retail, so "
           "it is out of scope",
        CLOUD=(f"its cloud words are of cyber risk and its own use of cloud services ('{CLOUD[k]}', FY{FY[k]} annual report), not of "
               "on-premise hardware or data-center outsourcing it sells, so it is out of scope") if CLOUD[k] else None)


def vintage(k, prev):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no 2018-2021
    10-K reports keeps the previous vintage's figure, source and date)."""
    y, by = FY[k], PUB(k)
    years = [str(z) for z in range(y - 9, y + 1)]
    sm, st = ANN[k]["summary"], ANN[k]["statement"]
    eps, rev, sh, eps_src, eps_pub, sh_src, sh_pub = {}, {}, {}, {}, {}, {}, {}
    for z in years:
        if int(z) in sm["eps"][1]:
            eps[z], eps_src[z], eps_pub[z] = sm["eps"][1][int(z)], S[k], by
            rev[z] = round((sm["nii"][1][int(z)] + sm["nonint"][1][int(z)]) / 1000, 3)
        else:
            eps[z], eps_src[z], eps_pub[z] = prev["eps_normalized"][z], prev["eps_sources"][z], prev["eps_published"][z]
            rev[z] = prev["revenue_usd_b"][z]
            assert prev["revenue_sources"][z] == prev["eps_sources"][z]
        if int(z) in st["shares"][1]:
            sh[z], sh_src[z], sh_pub[z] = st["shares"][1][int(z)], S[k], by
        else:
            sh[z], sh_src[z], sh_pub[z] = prev["diluted_shares_m"][z], prev["shares_sources"][z], prev["shares_published"][z]
    used = [s for s in dict.fromkeys(list(eps_src.values()) + list(sh_src.values())) if s != S[k]]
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
    crypto = (f"; it names digital currencies as a technology that 'may diminish the importance of depository institutions' ('{CRYPTO[k]}', "
              f"FY{y} 10-K)") if CRYPTO[k] else ""
    why = (f"'{DIVERS[k]}' '{COMP}' (FY{y} 10-K, Item 1) '{ECON[k]}' (FY{y} annual report, risk factors); "
           f"{DUR.format(cyc=CYC_USE[k], crypto=crypto)}")
    normalization = ("diluted EPS, each year from the latest filing that reports it, GAAP: no filing publishes a figure excluding "
                     "one-offs; the provision for credit losses, reserve builds and releases included, is a bank's recurring credit cost, "
                     "not a one-off item")
    v = dict(
        published=by, sources=[S[k]] + used, fy_label=lab_, kind="DURABLE", why=why,
        eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_excluded={}, eps_first_excluded={},
        revenue_usd_b=rev, revenue_sources=dict(eps_src), diluted_shares_m=sh, shares_sources=sh_src, shares_published=sh_pub,
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=margin, prev_fy_op_margin_note=f"{lab_} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_pretax_margin=margin,
        prev_fy_pretax_margin_note=f"{lab_} income before income tax expense ${pre:,.0f}M / revenue ${revy:,.0f}M",
        prev_fy_credit_cost=r2(prov / revy * 100), prev_fy_sales_growth=r1(pct(nii[y - 1] + nonint[y - 1], revy)),
        tax_rate=round(tax / pre, 4), tax_note=f"{lab_} income tax expense ${tax:,.0f}M on pre-tax ${pre:,.0f}M",
        dividend_annual=0.0, dividend_note=None,
        business_line=f"bank holding company: {SEGS[k]}", theme_text={t: x for t, x in THEME_TEXT[k].items() if x},
        groups=groups, groups_basis=f"{lab_} revenue by component (net interest income, noninterest income; {lab_} growth)",
        company="Wells Fargo & Company", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year", rows=rows,
        normalization=normalization)
    if CRYPTO[k]:
        v["crypto_quote"] = CRYPTO[k]
    return v


newV = []
prev = old["history_vintages"][-1]
for k in K:
    v = vintage(k, prev)
    newV.append(v)
    prev = v
# every year a later 10-K republishes must equal the earlier vintage's (EPS, revenue, diluted shares): the differences are listed
# (none, checked below)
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
        r, v = rrow(FREL[q], r"CET1 (ratio )?\(b\) \|", allow_none=True)
        return r, v[0], "Common Equity Tier 1 ratio (the lower of the Standardized and Advanced Approaches, estimated)"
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
NOTES = {
    "Q4 2017": ("the release gives the Tax Act's, the insurance sale's and the litigation accruals' per-share effects, never an EPS "
                "without them, so EPS stays GAAP; it revises the 2017 quarters for ASU 2017-12 (each print's own columns are used)",
                ["$3.35 billion after-tax benefit, or $0.67 per share, from the Tax Cuts & Jobs Act (Tax Act)",
                 "$848 million pre-tax gain, or $0.11 per share, on sale of Wells Fargo Insurance Services USA",
                 "$3.25 billion pre-tax expense, or $(0.59) per share, from litigation accruals for a variety of matters"]),
    "Q1 2018": ("a preliminary print: the release says its results 'may need to be revised to reflect additional accruals for the "
                "CFPB/OCC matter'; the 8-K of 2018-04-20 revises them (below)",
                ["Our preliminary financial results may need to be revised to reflect additional accruals for the CFPB/OCC matter"]),
    "Q2 2018": ("the release gives the discrete tax expense's per-share effect, never an EPS without it, so EPS stays GAAP",
                ["Diluted EPS of $0.98 included net discrete income tax expense of $0.10 per share"]),
    "Q3 2019": ("the release gives the litigation accrual's and the IRT gain's per-share effects, never an EPS without them, so EPS "
                "stays GAAP",
                ["Diluted EPS of $0.92 included the impact of a discrete litigation accrual of $(0.35) per share and a gain on the sale of "
                 "our Institutional Retirement and Trust business of $0.20 per share"]),
    "Q4 2019": ("the release gives the litigation accruals' per-share effect, never an EPS without them, so EPS stays GAAP",
                ["Diluted EPS of $0.60 included the impact of litigation accruals of $(0.33) per share"]),
    "Q1 2020": ("CECL from January 1, 2020: the provision is on the new basis, the year-ago quarter on the old one, as published; the "
                "release gives the reserve build's and the securities impairment's per-share effects, never an EPS without them",
                ["Included the impact of a reserve build1 of $3.1 billion, or $(0.56) per share, and an impairment of securities of $950 "
                 "million, or $(0.17) per share, driven by economic and market conditions"]),
    "Q2 2020": ("the COVID-19 reserve build is in the provision as published (a bank's credit cost); operating losses and the "
                "pandemic's expenses are in noninterest expense",
                ["Operating losses of $1.2 billion, primarily due to customer remediation accruals",
                 "Personnel, occupancy, and technology expense of $382 million related to the COVID-19 pandemic"]),
    "Q3 2020": ("the release lists the quarter's items before tax, with no per-share effect: they are in the figures as published",
                ["$961 million of customer remediation accruals", "$718 million of restructuring charges, predominantly severance expense",
                 "$452 million of noninterest income related to nonmarketable equity securities"]),
    "Q4 2020": ("the release gives the restructuring charges', the student loan reserve release's and the customer remediation "
                "accruals' per-share effects, never an EPS without them",
                ["$(781) million, or ($0.14) per share, impact of restructuring charges",
                 "$757 million, or $0.14 per share, reserve release due to the announced sale of our student loan portfolio",
                 "$(321) million, or ($0.06) per share, impact of customer remediation accruals"]),
    "Q2 2021": ("the release revises 2020 and the first quarter of 2021 for the accounting change for low-income housing tax credit "
                "and solar energy investments; the year-ago quarter is the release's own (revised) column, as published",
                ["In second quarter 2021, we elected to change our accounting method for low-income housing tax credit (LIHTC) "
                 "investments. We also elected to change the presentation of investment tax credits related to solar energy investments. "
                 "Prior period financial statement line items have been revised to conform with the current period presentation."]),
}
prints = []
for q in REL:
    qn, fy = int(q[1]), int(q[3:])
    sup = q in SUPQ
    fp = FSUP[q] if sup else FREL[q]
    st = five_q(fp, sup)
    (rl, vl), (rn, vn) = balance(fp, sup)
    v = {m: st[m][1] for m in st}
    rt, cap, cap_label = capital(q)
    rev = [v["nii"][j] + v["nonint"][j] for j in range(5)]
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], provision_m=v["provision"][0],
               provision_prior_m=v["provision"][4], expense_m=v["expense"][0], expense_prior_m=v["expense"][4],
               pretax_m=v["pretax"][0], pretax_prior_m=v["pretax"][4], npa_m=vn[0], npa_prior_m=vn[4], loans_m=vl[0],
               loans_prior_m=vl[4])
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    d = dict(sales_pct=r1(pct(rev[4], rev[0])), seq_pct=r1(pct(rev[1], rev[0])), credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100),
             pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100), expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(rev[4], rev[0])),
             npa_pct=r1(pct(vn[4], vn[0])), loans_pct=r1(pct(vl[4], vl[0])), npa_gap_pp=r1(pct(vn[4], vn[0]) - pct(vl[4], vl[0])))
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    rel_date = dt.date.fromisoformat(pub)
    rel = f"{rel_date:%b} {rel_date.day}"
    e = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **d, eps_q=v["eps"][0], eps_q_prior=v["eps"][4],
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
    note, qs = NOTES.get(q, ("", []))
    for x in qs:
        quote(FREL[q] if norm(x) in norm(" ".join(lines(FREL[q]))) else fp, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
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
        # the year before as this release prints it must equal the vintage in force (checked)
        vin = [x for x in f["history_vintages"] + newV if x["published"] <= pub][-1]
        assert vin["eps_normalized"][str(fy - 1)] == a["eps"][2], (q, vin["eps_normalized"][str(fy - 1)], a["eps"][2])
        assert abs(vin["revenue_usd_b"][str(fy - 1)] - revy0 / 1000) < 0.0006, (q, vin["revenue_usd_b"][str(fy - 1)], revy0)
        # the year as the next 10-K prints it must equal the release (checked)
        kk = f"K{fy % 100:02d}"
        stK = ANN[kk]["statement"]
        dif = {m: (stK[m][1][fy], a[m][1]) for m in ("nii", "nonint", "provision", "pretax", "tax", "eps", "shares") if stK[m][1][fy] != a[m][1]}
        assert not dif, (q, dif)
        # and the 10-K's quarterly table prints the fourth quarter and the year-ago quarter as released (checked)
        kq = KQ[kk]
        dq = {m: (kq[m][1][:5], v[m]) for m in ("nii", "provision", "nonint", "expense", "pretax", "eps", "shares")
              if not (kq[m][1][0] == v[m][0] and kq[m][1][4] == v[m][4])}
        p["_kq"] = dq
        p["fy_actual"] = fa
    prints.append(p)

if __name__ == "__main__" and os.environ.get("WFC_PROBE"):
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
              p["eps_q"], p["eps_q_prior"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), "TENQ", p.get("_tenq"), "KQ", p.get("_kq"))
    for v in newV:
        print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["prev_fy_op_margin"], v["tax_rate"])
    print("RESTATED_YEARS", RESTATED_YEARS)
    sys.exit(0)

# every 10-Q's signal rows match its release but Q1 2018's (the $800 million accrual), and every 10-K's quarterly table prints the
# fourth quarter and its year-ago quarter as released (checked)
for p in prints:
    assert not p.pop("_kq", {}), p["quarter"]
    t = p.pop("_tenq", {})
    assert set(t) == (set() if p["quarter"] != "Q1 2018" else {"expense", "pretax", "eps"}), (p["quarter"], t)
assert not RESTATED_YEARS, RESTATED_YEARS      # no 10-K of the period restates a year an earlier vintage held (checked)


def derived_(raw):
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    return dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
                credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
                expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
                expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
                npa_pct=r1(pct(raw["npa_prior_m"], raw["npa_m"])), loans_pct=r1(pct(raw["loans_prior_m"], raw["loans_m"])),
                npa_gap_pp=r1(pct(raw["npa_prior_m"], raw["npa_m"]) - pct(raw["loans_prior_m"], raw["loans_m"])))


# ── Q1 2018 restated: the 8-K of 2018-04-20 (an additional $800 million legal accrual in noninterest expense, not tax deductible; the
# quarter's diluted EPS $0.96) and the Q1 2018 10-Q (the same figures); nonperforming assets and loans as released ──────────────
CFPB_T = quote(FCFPB, "In connection with the resolution of these matters, the Company, subsequent to the announcement of its first quarter "
                      "2018 financial results on April 13, 2018, has provided for an additional legal accrual which increased operating "
                      "losses within noninterest expense by $800 million and was not tax deductible.")
CFPB_E = quote(FCFPB, "As a result, the Company reduced its net income for the quarter ended March 31, 2018, by $800 million, or $0.16 "
                      "per diluted common share, to $4.7 billion, or $0.96 per diluted common share.")
quote(FCFPBA, "This Form 8-K/A is to clarify that the additional legal accrual we provided in connection with the resolution of these "
              "matters reduced our previously reported net income to $5.1 billion and our previously reported net income applicable to "
              "common stock to $4.7 billion.")
q18 = [p for p in prints if p["quarter"] == "Q1 2018"][0]
raw18 = {**q18["raw"], "expense_m": q18["raw"]["expense_m"] + 800, "pretax_m": q18["raw"]["pretax_m"] - 800}
fq18 = FTENQ["Q1 2018"]
h18 = first(fq18, r"^Consolidated Statement of Income \(Unaudited\)$")
r18 = {m: rrow(fq18, lab(STATEMENT[m]), h18, h18 + 60, ncells=2, first_only=True) for m in ("expense", "pretax", "eps")}
assert (r18["expense"][1][0], r18["pretax"][1][0], r18["eps"][1][0]) == (raw18["expense_m"], raw18["pretax_m"], 0.96)
sn = lambda x: q18["shares_note"].replace(f"${q18['raw']['expense_m']:,.0f}M vs", f"${x:,.0f}M vs")
q18["restated"] = [
    dict(published=PUB("CFPB"), source=S["CFPB"], raw=raw18, **derived_(raw18), eps_q=0.96, rows=[CFPB_T, CFPB_E],
         shares_note=sn(raw18["expense_m"]),
         eps_note="diluted EPS $0.96 vs $1.03, GAAP (the 8-K of 2018-04-20 revises the release's $1.12 for an additional $800 million "
                  "legal accrual, not tax deductible)"),
    dict(published=PUB("Q1 2018Q"), source=S["Q1 2018Q"], raw=raw18, **derived_(raw18), eps_q=0.96,
         rows=[r18[m][0] for m in ("expense", "pretax", "eps")], shares_note=sn(raw18["expense_m"]),
         eps_note="diluted EPS $0.96 vs $1.03, GAAP (the Q1 2018 10-Q, with the 8-K's $800 million accrual)"),
]

# ── FY2020: a distorted latest year (the AAPL FY2002 test), excluded from the history and its days from the P/E window ───────────
# The items the filings list for 2020 besides the provision (a bank's recurring credit cost, the 2008 reading): the Q4 2020
# presentation's customer remediation accruals and the statement's restructuring charges, and the Q1 impairment of securities
REM = quote(FPRES["Q4 2020"], "2020 impacted by customer remediation accruals of $2.2 billion")
st20 = ANN["K20"]["statement"]
i20 = first(FSUP["Q4 2020"], r"^CONSOLIDATED STATEMENT OF INCOME$")
rs20 = rrow(FSUP["Q4 2020"], lab("Restructuring charges"), i20, i20 + 75, ncells=10, allow_none=True)
rs20 = (rs20[0], [rs20[1][7]])                  # the year column of the Q4 2020 supplement's statement (the 10-K's too, checked)
rk20 = rrow(F["K20"], lab("Restructuring charges"), first(F["K20"], r"^Consolidated Statement of Income$", last=True), None,
            ncells=3, first_only=True)
assert rk20[1][0] == rs20[1][0]
IMP = quote(FREL["Q1 2020"], "an impairment of securities of $950 million, or $(0.17) per share")
RS4 = quote(FREL["Q4 2020"], "$(781) million, or ($0.14) per share, impact of restructuring charges")
pre20 = year_stmt(FSUP["Q4 2020"], None, True)["pretax"][1]
assert pre20 == st20["pretax"][1][2020]         # the Q4 2020 supplement's year, as the 10-K prints it (checked)
items_pre = 2200 + rs20[1][0] + 950
per_share = round((2200 + rs20[1][0]) * 0.14 / 781 + 0.17, 2)
assert (pre20, rs20[1][0], st20["eps"][1][2020]) == (581.0, 1499.0, 0.41) and items_pre > pre20 and per_share > st20["eps"][1][2020]
X20 = (f"FY20 $0.41 (diluted EPS, GAAP) is a distorted latest year (the AAPL FY2002 test): the items the filings list for 2020 besides "
       f"the provision, '{REM}' (the Q4 2020 presentation), the year's restructuring charges ($1,499M, the Q4 2020 supplement's "
       f"statement of income) and '{IMP}' (the Q1 2020 "
       f"release), are ${items_pre:,.0f}M before tax against the year's ${pre20:,.0f}M of income before income tax, and about "
       f"${per_share:.2f} a share at the releases' own conversion ('{RS4}') against $0.41, so reported EPS is under half the year's EPS "
       "without them; no filing publishes a figure excluding them, so the year is excluded with its own days (the NKE FY2018 rule)")
q20 = [p for p in prints if p["quarter"] == "Q4 2020"][0]
q20["fy_actual"].update(eps_normalized=None, excluded_note=X20,
                        normalization_note="FY20 $0.41, diluted EPS, GAAP (Q4 2020 release): excluded as a distorted latest year")
v20 = newV[-1]
for fld in ("eps_normalized", "eps_sources", "eps_published"):
    v20[fld].pop("2020")
v20["eps_excluded"] = {"2020": X20}
v20["normalization"] += "; FY2020 is excluded as a distorted latest year (the AAPL FY2002 test)"
f["history_vintages"] = old["history_vintages"] + newV

# ── dividends: the latest declared quarterly rate, each from the first filing that states it ─────────────────────────────
D18 = quote(FTENQ["Q2 2018"], "On July 24, 2018, the Company increased its quarterly common stock dividend to $0.43 per share, as approved by "
                               "the Board")
D19a = quote(F["K18"], "raise the per share quarterly dividend from its current level of $0.45 per share as declared by the Company’s Board "
                       "of Directors on January 22, 2019")
D19 = quote(FTENQ["Q2 2019"], "On July 23, 2019, the Company increased its quarterly common stock dividend to $0.51 per share, as approved by "
                               "the Board")
D20 = quote(FTENQ["Q2 2020"], "On July 28, 2020, the Company reduced its third quarter 2020 common stock dividend to $0.10 per share")
D21 = quote(FTENQ["Q2 2021"], "On July 27, 2021, the Board approved an increase to the Company's third quarter 2021 common stock dividend to "
                               "$0.20 per share")
# the Q2 2018, Q2 2019, Q2 2020 and Q2 2021 releases state the rate only as expected or intended, 'subject to' the Board: not yet
# declared (the JPM and WFC 2013 reading)
D18i = quote(FREL["Q2 2018"], "the Company expects to increase its third quarter 2018 common stock dividend to $0.43 per share from $0.39 per "
                              "share, subject to approval by the Company's Board of Directors")
D19i = quote(FREL["Q2 2019"], "the Company expects to increase its third quarter 2019 common stock dividend to $0.51 per share from $0.45 per "
                              "share, subject to approval by the Company's Board of Directors")
D20i = quote(FREL["Q2 2020"], "Board of Directors intends to reduce third quarter 2020 common stock dividend to $0.10 per share")
f["dividends"] = old["dividends"] + [
    dict(published=PUB("Q2 2018Q"), quarterly=0.43, source=S["Q2 2018Q"],
         note=f"$0.43 a quarter: '{D18}' (Q2 2018 10-Q; the Q2 2018 release gave it as an expected rate 'subject to approval')"),
    dict(published=PUB("K18"), quarterly=0.45, source=S["K18"],
         note=f"$0.45 a quarter: '{D19a}' (FY2018 annual report; no earlier filing read states the rate)"),
    dict(published=PUB("Q2 2019Q"), quarterly=0.51, source=S["Q2 2019Q"],
         note=f"$0.51 a quarter: '{D19}' (Q2 2019 10-Q; the Q2 2019 release gave it as an expected rate 'subject to approval')"),
    dict(published=PUB("Q2 2020Q"), quarterly=0.10, source=S["Q2 2020Q"],
         note=f"$0.10 a quarter: '{D20}' (Q2 2020 10-Q; the Q2 2020 release gave it as an intention of the Board)"),
    dict(published=PUB("Q2 2021Q"), quarterly=0.20, source=S["Q2 2021Q"],
         note=f"$0.20 a quarter: '{D21}' (Q2 2021 10-Q; the Q2 2021 release gave it as an expected rate)"),
]
D21i = quote(FREL["Q2 2021"], "Third quarter 2021 common stock dividend is expected to be $0.20 per share")

f["sources"] = {**old["sources"], **SRC}
f["prints"] = old["prints"] + prints
# the outlooks the supplements, presentations and 8-Ks give are cost components, a tax rate, words and one action's effect: quoted,
# not encoded
NG = [("Q4 2017", FSUP, "We currently expect our full year 2018 effective income tax rate to be ~19%",
       "a tax rate: method r2 has no input for it (the EPS check reads the last full year's rate), not encoded"),
      ("ASSET", None, "Based on our preliminary analysis, Net Income after Tax impact of Balance Sheet optimization to manage to the asset "
       "cap is estimated to be ~$(300 – 400) million in 2018",
       "one action's effect on net income (the consent order's asset cap; the 8-K of 2018-02-02, exhibit 99.2), not a guide (the 2008 "
       "Wachovia reading)"),
      ("Q1 2018", FSUP, "We expect efficiency initiatives will reduce expenses by $2 billion annually by year-end 2018",
       "an expense saving: a cost component, not encoded"),
      ("Q2 2019", FSUP, "Currently expect the effective income tax rate for the remainder of 2019 to be ~18%, excluding the impact of any "
       "unanticipated discrete items", "a tax rate: not encoded"),
      ("Q3 2019", FSUP, "We currently expect 2019 noninterest expense to be", "an expense level: a cost component, not encoded"),
      ("Q4 2020", FPRES, "Currently expect 2021 net interest income to be flat to down 4% from the annualized 4Q20 level of $36.8 billion",
       "net interest income, a component of revenue (noninterest income is not guided), so no revenue guide is derived (the MSFT segment "
       "rule, as JPM's net interest income outlooks), not encoded"),
      ("Q4 2020", FPRES, "2021 Outlook (ex. restructuring charges and business exits)",
       "an expense level (~$53 billion in the presentation's chart): a cost component, not encoded")]
f["no_guide"] = old["no_guide"] + [
    dict(published=PUB(q), source=S[q],
         note=f"'{quote(src[q] if src else FASSET, t)}' ({'the quarterly supplement, exhibit 99.2' if src is FSUP else 'the presentation, exhibit 99.3' if src is FPRES else 'the consent order presentation'}): {why}")
    for q, src, t, why in NG]

for key in ("_doc", "ticker", "guides", "events", "company_names", "splits", "listings", "distributions", "rule_t", "no_print",
            "fiscal_calendar", "price_basis"):
    assert f[key] == old[key], key
for key in ("history_vintages", "prints", "dividends", "no_guide"):
    assert f[key][:len(old[key])] == old[key], key
assert list(f["sources"].items())[:len(old["sources"])] == list(old["sources"].items())
out = A.out or os.path.join(REPO, "retro", "facts", "WFC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_wfc_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in newV:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["eps_excluded"], v["prev_fy_op_margin"], v["tax_rate"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["tier1"], p.get("fy_actual", {}).get("eps_normalized"), [r["published"] for r in p.get("restated", [])])
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
print(X20)
