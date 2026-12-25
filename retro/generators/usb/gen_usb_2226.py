#!/usr/bin/env python3
"""Extend retro/facts/USB.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. The sibling of gen_usb_1821.py, same discipline: each figure from its own row by label (the row is kept), every rate computed,
every quoted sentence asserted present in its own filing, a verbatim checklist written. No filing accepted after 2026-12-18 is read.
Run (the downloads, CIK 36104):

    edgar.py index 36104 <dir>
    edgar.py fetch 36104 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/usb/gen_usb_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/USB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_usb_2226.json

--facts-in is the 2008-2021 sheet gen_usb_1821.py writes (default: retro/facts/USB.json, which must then hold 2008-2021 only).
A year no 2022-2026 filing reports keeps the FY2020 vintage's figure, source and publication date (each year from the latest filing that
reports it; the 10-Ks print three years from FY2021 on). FY2022, FY2023 and FY2024 are the company's figures excluding notable items,
which its Q4 releases print (the ACN rule); FY2021 and FY2025 are GAAP. The slides of the releases guide total revenue in numbers from
July 2022 to October 2023 (the next quarter) and from January 2025 (the year): 'guides', with the growth over the year-ago base computed here.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/usb -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/USB.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/USB.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_usb_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 36104
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("USB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "USB.json"), encoding="utf-8"))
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
    assert START <= d <= CUT, acc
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
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
HTM = lambda p: os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")


def source(i, acc, title, fn, supports):
    p, filed = published(acc)
    assert f"USB{i}" not in f["sources"] and f"USB{i}" not in SRC
    SRC[f"USB{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"USB{i}"


# ── filings ─────────────────────────────────────────────────────────────────────
K = {"K21": "0001193125-22-048709", "K22": "0001193125-23-050691", "K23": "0000036104-24-000018", "K24": "0000036104-25-000016",
     "K25": "0000036104-26-000011"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}
REL = {"Q4 2021": "0001193125-22-011895", "Q1 2022": "0001193125-22-104893", "Q2 2022": "0001193125-22-194092",
       "Q3 2022": "0001193125-22-262572", "Q4 2022": "0001193125-23-014710", "Q1 2023": "0001193125-23-105633",
       "Q2 2023": "0001193125-23-189190", "Q3 2023": "0001193125-23-258045", "Q4 2023": "0000036104-24-000007",
       "Q1 2024": "0000036104-24-000033", "Q2 2024": "0000036104-24-000048", "Q3 2024": "0000036104-24-000062",
       "Q4 2024": "0000036104-25-000005", "Q1 2025": "0000036104-25-000025", "Q2 2025": "0000036104-25-000044",
       "Q3 2025": "0000036104-25-000060", "Q4 2025": "0000036104-26-000005", "Q1 2026": "0000036104-26-000021",
       "Q2 2026": "0000036104-26-000039", "Q3 2026": "0000036104-26-000054"}
TENQ = {"Q1 2022": "0001193125-22-138788", "Q2 2022": "0001193125-22-212040", "Q3 2022": "0001193125-22-275036",
        "Q1 2023": "0001193125-23-137980", "Q2 2023": "0001193125-23-204050", "Q3 2023": "0001193125-23-268341",
        "Q1 2024": "0000036104-24-000037", "Q2 2024": "0000036104-24-000052", "Q3 2024": "0000036104-24-000072",
        "Q1 2025": "0000036104-25-000028", "Q2 2025": "0000036104-25-000055", "Q3 2025": "0000036104-25-000064",
        "Q1 2026": "0000036104-26-000024", "Q2 2026": "0000036104-26-000044", "Q3 2026": "0000036104-26-000058"}
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
# the slides that carry an outlook in numbers: exhibit 99.2 to 2023, 99.3 from 2024 (exhibit 99.2 is then a supplement)
DECK = {q: doc_like(REL[q], "EX-99.2__" if int(q[3:]) < 2024 else "EX-99.3__") for q in REL
        if q in ("Q2 2022", "Q3 2022", "Q4 2022", "Q1 2023", "Q2 2023", "Q3 2023") or (int(q[3:]) >= 2024)}
CLOSE22, CONF24, DIV24, INV24, BTIG26 = "0001193125-22-296642", "0001193125-24-041600", "0001193125-24-217446", "0001193125-24-217564", "0001193125-26-011142"
S = {}
n = max(int(x[3:]) for x in old["sources"]) + 1              # numbered in filing order after the 2008-2021 sources
DELAY22 = "0001193125-22-150841"
EIGHTK = {"DELAY22": (DELAY22, doc_like(DELAY22, "8-K__"), "8.01", "expected closing of the MUFG Union Bank acquisition", "the closing moved to the second "
                      "half of 2022"),
          "CLOSE22": (CLOSE22, doc_like(CLOSE22, "8-K__"), "2.01", "completion of the acquisition of MUFG Union Bank", "the closing of the acquisition"),
          "CONF24": (CONF24, doc_like(CONF24, "EX-99.1__"), "7.01", "slides of the Bank of America 2024 Financial Services Conference",
                     "the 2024 guidance by component: no total revenue figure"),
          "DIV24": (DIV24, doc_like(DIV24, "EX-99.1__"), "8.01", "press release on dividends and a share repurchase program",
                    "the dividend raised to $0.50"),
          "INV24": (INV24, doc_like(INV24, "EX-99.1__"), "7.01", "slides of the investor day of September 12, 2024",
                    "medium-term targets for 2026 and 2027 without a revenue or EPS figure, not a guide"),
          "BTIG26": (BTIG26, doc_like(BTIG26, "EX-99.1__"), "7.01", "press release on the agreement to acquire BTIG",
                     "the agreement and its price: no figure of a reported or current year")}
order = sorted([(FILINGS[a][1], 0, "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], 0, "10-K", k, a) for k, a in K.items()]
               + [(FILINGS[REL[q]][1], 1, "deck", q, REL[q]) for q in DECK]
               + [(FILINGS[v[0]][1], 0, "8-K", x, v[0]) for x, v in EIGHTK.items()])
DIVQ = {"Q3 2022": "; the dividend raised to $.48", "Q4 2023": "; the dividend raised to $.49", "Q3 2025": "; the dividend raised to $.52",
        "Q3 2026": "; the dividend raised to $.54"}
for _, _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"U.S. Bancorp {x} earnings release (8-K exhibit 99.1)", HTM(FREL[x]),
                      f"{x} statement of income, loans, nonperforming assets, Tier 1 ratio and diluted EPS"
                      + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else "")
                      + (f"; FY{x[3:]} EPS excluding notable items" if x in ("Q4 2022", "Q4 2023", "Q4 2024") else "") + DIVQ.get(x, ""))
    elif kind == "deck":
        S[f"deck {x}"] = source(n, a, f"U.S. Bancorp {x} earnings conference call slides (8-K exhibit {os.path.basename(DECK[x])[3:7]})",
                                HTM(DECK[x]), "the outlook slide: the company's guidance as printed")
    elif kind == "10-K":
        S[x] = source(n, a, f"U.S. Bancorp FY{FY[x]} 10-K (annual report, exhibit 13)", HTM(F[x]),
                      f"the selected financial data, the statement of income ({FY[x] - 2}-{FY[x]}) and nonperforming assets: the FY{x[1:]} "
                      "history vintage; general business description, competition and risk factors")
    else:
        S[x] = source(n, a, f"U.S. Bancorp 8-K (Item {EIGHTK[x][2]}): {EIGHTK[x][3]}", HTM(EIGHTK[x][1]), EIGHTK[x][4])
    n += 1


# ── annual tables ─────────────────────────────────────────────────────────────────────────────────
def annual(k):
    """A 10-K's three-year tables on the reported (not taxable-equivalent) basis: measure -> (row, {year: value}). The five-year
    summaries end with the FY2020 10-K; loans at year end and nonperforming assets are printed for two years."""
    p, y = F[k], FY[k]
    ys = [y, y - 1, y - 2]
    L = lines(p)
    isel = first(p, r"^TABLE 1 \| Selected Financial Data$")
    e = [i for i, x in enumerate(L) if re.match(r"Income before income taxes \|", x) and x.count("|") == 3][0]
    i0 = [i for i in range(e) if re.match(r"Net interest income \|", L[i]) and L[i].count("|") == 3][-1]
    spec = {"nii": (r"Net interest income \|", i0), "provision": (r"Provision for credit losses \|", i0),
            "nonint": (r"Total noninterest income \|", i0), "expense": (r"Total noninterest expense \|", i0),
            "pretax": (r"Income before income taxes \|", i0), "tax": (r"Applicable income taxes \|", i0),
            "eps": (r"Diluted earnings per share \|", isel), "shares": (r"Average diluted common shares outstanding \|", isel)}
    out = {}
    for m, (lab, a) in spec.items():
        r, v = rrow(p, lab, a, a + 45, 3, ncells=3, regex=True)
        out[m] = (r, dict(zip(ys, v)))
    ib = first(p, r"^Consolidated Balance Sheet$", i0 - 80)
    r, v = rrow(p, r"Total loans \|", ib, i0, 2, ncells=2, regex=True)
    out["loans"] = (r, dict(zip(ys, v)))
    r, v = rrow(p, "Total nonperforming assets |", ncells=2)
    out["npa"] = (r, dict(zip(ys, v)))
    r, v = rrow(p, r"Diluted earnings per common share \|", i0, i0 + 45, 3, ncells=3, regex=True)
    assert v == [out["eps"][1][z] for z in ys], k
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        a = {m: out[m][1][z] for m in ("nii", "nonint", "provision", "expense", "pretax")}
        assert abs(a["nii"] + a["nonint"] - a["provision"] - a["expense"] - a["pretax"]) <= 2, (k, z, a)
    return out


ANN = {k: annual(k) for k in K}

# ── the company's full-year EPS excluding notable items, as its Q4 releases print it (the ACN rule) ───────────────────────────────
ADJ, GAAP = {2017: 3.42}, {2017: 3.51, 2021: 5.10, 2022: 3.69, 2023: 3.27, 2024: 3.79, 2025: 4.62}
ADJ_Q = {2022: "Full year net income of $5,825 million and diluted earnings per common share of $3.69 as reported, $4.45 excluding notable items from "
               "the acquisition of MUFG Union Bank",
         2023: "Full year net income of $5,429 million and diluted earnings per common share of $3.27 as reported, $4.31 excluding notable items"}
for y_, lab_ in ((2022, r"Diluted earnings per common share, excluding notable items \(j\)/\(k\) \|"),
                 (2023, r"Diluted earnings per common share, excluding notable items \(f\)/\(g\) \|"),
                 (2024, r"Diluted earnings per common share, excluding notable items \(f\)/\(g\) \|")):
    r_, v_ = rrow(FREL[f"Q4 {y_}"], lab_, regex=True)
    ADJ[y_] = v_[0]
    ADJ_Q.setdefault(y_, r_)
    quote(FREL[f"Q4 {y_}"], ADJ_Q[y_])
    if y_ > 2022:                            # each release prints the year before's figure as the year before's release did
        assert v_[1] == ADJ[y_ - 1], y_
assert (ADJ[2022], ADJ[2023], ADJ[2024]) == (4.45, 4.31, 3.98)
r_, v_ = rrow(FREL["Q4 2025"], r"Diluted earnings per common share, excluding notable items \(c\)/\(d\) \|", regex=True, allow_none=True)
assert v_[:2] == [4.62, 3.98]               # FY2025 has no notable items: the company's figure is the GAAP one
assert not re.search("excluding notable items", " ".join(lines(FREL["Q4 2021"])), re.I)       # FY2021: no such figure
ITEMS = {2022: "merger and integration charges, balance sheet optimization and the acquisition's provision for credit losses",
         2023: "merger and integration charges, the FDIC special assessment, balance sheet actions and a charitable contribution",
         2024: "merger and integration charges, the FDIC special assessment, lease impairments and efficiency actions"}

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = {k: "The financial services industry is highly competitive." for k in ("K21", "K22", "K23", "K24")}
COMP["K25"] = "The financial services industry is highly competitive and constantly evolving."
ECON = {k: "Deterioration in business and economic conditions could adversely affect the Company’s lending business and the value of loans and "
           "debt securities it holds" for k in ("K22", "K23", "K24")}
ECON["K21"] = "Deterioration in business and economic conditions could adversely affect the Company"      # its converted text breaks the apostrophe
ECON["K25"] = "Deterioration in business and economic conditions could adversely affect the Company’s business and the value of the assets it holds"
ACT = {k: "The Company’s business activities and earnings are affected by general business conditions in the United States and abroad"
       for k in ("K21", "K22", "K23", "K24")}
ACT["K25"] = "The Company’s business activities and earnings are affected by general business and economic conditions in the United States and abroad"
LISTED = "is traded on the New York Stock Exchange, under the ticker symbol"
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY20"
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]            # the FY2016 vintage's reading, word for word
assert "'countercyclical', of a regulatory capital buffer" in DUR and "(OFFSHORE is scoped to IT services)" in DUR
# the live themes, each read on the vintage's own 10-K words (the WFC encoding, 'theme_text'); CRYPTO by 'crypto_quote', on the watch list
TECH = ("technology has lowered barriers to entry and made it possible for non-banks to offer products and services, such as loans and payment "
        "services, that traditionally were banking products")
CLIM = "could be materially adversely affected by the impacts related to climate change"
LOWC = "low-carbon economy could also negatively affect the business of customers in carbon-intensive industries"
CLOUDQ = "Third parties provide key components of the Company’s business infrastructure, such as internet connections, cloud services, network access"
CRYPTO = {k: "innovative ways that customers can make payments or manage their accounts, such as through the use of mobile payments, digital wallets "
             "or digital currencies." for k in ("K21", "K22", "K23", "K24")}
CRYPTO["K25"] = ("innovative ways that customers can make payments, manage their accounts, or manage their assets such as through the use of mobile "
                 "payments, digital wallets, digital assets, digital currencies, and other emerging technologies.")
STABLE = ("consumers and businesses may view payment stablecoins as a substitute for traditional bank deposits, which could result in deposit "
          "withdrawals and increased competition with USBNA’s deposit products.")
NEWT = {"K23": "The adoption and rapid growth of new technologies, including generative artificial intelligence, cryptocurrencies and blockchain and other "
               "distributed ledger technologies, have required the Company to invest resources to adapt its systems, products and services",
        "K24": "The adoption and rapid growth of new technologies, including generative AI, cryptocurrencies and blockchain and other distributed ledger "
               "technologies, have required the Company to invest resources to adapt its systems, products and services",
        "K25": "The adoption and rapid growth of new technologies, including generative AI, cryptocurrencies, stablecoins, other digital assets, "
               "blockchain and other distributed ledger technologies, have required, and will continue to require, the Company to incur substantial "
               "expense to adapt its systems, products and services"}


def theme_text(k):
    y = FY[k]
    for x in (TECH, CLIM, "residual value of leased vehicles") + ((NEWT[k],) if k in NEWT else ()):
        quote(F[k], x)
    text = " ".join(lines(F10K[k]) + lines(F[k]))
    if k in NEWT:
        gen = (f"the FY{y} 10-K names it among the technologies the bank adapts to ('{NEWT[k]}'): a cost and a competitive field, not a substitute "
               "for deposits, loans or payments, so it is out of scope")
    else:
        assert not re.search(r"generative|artificial intelligence", text, re.I), k
        gen = f"no FY{y} 10-K words name generative or artificial intelligence, so it is out of scope"
    assert not re.search(r"GLP-?1|obesity|semaglutide", text, re.I), k
    return {"ECOMMERCE": (f"its words on technology are of competition for banking products ('{TECH}', FY{y} 10-K), not of physical retail, so "
                          "it is out of scope"),
            "STREAMING": f"no FY{y} 10-K words name streaming, so it is out of scope",
            "ENERGY_TRANSITION": (f"the FY{y} 10-K says its performance and customers '{CLIM}': a credit and operating matter, not reserves of its "
                                  "own, so it is out of scope"),
            "EV": f"no FY{y} 10-K words name electric vehicles; leased vehicles are a lender's collateral and residual value, so it is out of scope",
            "GENAI": gen,
            "GLP1": f"no FY{y} 10-K words name weight-loss drugs, and a bank sells none of the scope's products, so it is out of scope"}


def norm_text(k):
    y = FY[k]
    assert y - 9 > 2002 and y - 9 <= 2017                    # no year before 2003 is left; 2017 is in every vintage of the range
    ad = [z for z in sorted(ADJ) if z <= y]
    lst = ", ".join(f"{z} at ${ADJ[z]:.2f} (GAAP ${GAAP[z]:.2f}; Q4 {z} release)" for z in ad)
    return (f"diluted EPS, GAAP, each year from the latest filing that reports it, but the company's figure excluding notable items where its Q4 "
            f"release prints one: {lst}; no year meets the AAPL FY2002 test or its mirror; the provision for credit losses is a bank's "
            "recurring cost, not a one-off item")


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2022-2026 reports keeps the FY2020 vintage's figure, source and date)."""
    y, by = FY[k], SRC[S[k]]["published"]
    eps, rev, sh, src, pub, esrc, epub = {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        ks = [j for j in sorted(K) if FY[j] <= y and z in ANN[j]["nii"][1]]
        if ks:
            a = ANN[ks[-1]]
            eps[zs], sh[zs] = a["eps"][1][z], a["shares"][1][z]
            rev[zs] = round((a["nii"][1][z] + a["nonint"][1][z]) / 1000, 4)
            src[zs], pub[zs] = S[ks[-1]], SRC[S[ks[-1]]]["published"]
            esrc[zs], epub[zs] = src[zs], pub[zs]
            if z in GAAP:
                assert eps[zs] == GAAP[z], (k, z)
            if z in ADJ:
                eps[zs], esrc[zs] = ADJ[z], S[f"Q4 {z}"]
                epub[zs] = SRC[S[f"Q4 {z}"]]["published"]
        else:
            eps[zs], rev[zs], sh[zs] = PREV["eps_normalized"][zs], PREV["revenue_usd_b"][zs], PREV["diluted_shares_m"][zs]
            assert PREV["revenue_sources"][zs] == PREV["shares_sources"][zs]
            src[zs], pub[zs] = PREV["revenue_sources"][zs], PREV["shares_published"][zs]
            esrc[zs], epub[zs] = PREV["eps_sources"][zs], PREV["eps_published"][zs]
    assert eps["2017"] == ADJ[2017]
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income before income taxes ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M"
    for x in (ECON[k], ACT[k], LISTED):
        quote(F[k], x)
    quote(F10K[k], COMP[k])
    quote(F[k], CRYPTO[k])
    text = " ".join(lines(F10K[k]) + lines(F[k]))
    # none of these words is in the 10-K or its annual report; "countercyclical" (a capital buffer) is
    assert not re.search(r"(?<!counter)cyclical|streaming|e-commerce|electronic commerce|electric vehicle", text, re.I), k
    assert "countercyclical" in text, k
    crypto = CRYPTO[k]
    if k == "K25":
        crypto += "' and says '" + quote(F[k], STABLE)
    if k in ("K21", "K22"):
        assert not re.search(r"\bcloud", text, re.I), k
        cloud = f"the FY{y} 10-K and its annual report do not contain the word cloud"
    else:
        quote(F[k], CLOUDQ)
        cloud = f"the FY{y} 10-K names cloud services only as something third parties supply to it ('{CLOUDQ}')"
    used = sorted(set(src.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{COMP[k]}' '{ECON[k]}'; '{ACT[k]}'; it names '{crypto}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={}, eps_first_excluded={},
        eps_company={str(z): f"${ADJ[z]:.2f} excluding notable items (GAAP ${GAAP[z]:.2f})" for z in sorted(ADJ) if z <= y},
        revenue_usd_b=rev, revenue_sources=src, diluted_shares_m=sh, shares_sources=src, shares_published=pub,
        margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_credit_cost=r2(g["provision"][y] / revy * 100),
        prev_fy_sales_growth=r1(pct(rev0, revy)), tax_rate=round(g["tax"][y] / g["pretax"][y], 4),
        tax_note=f"{lab} applicable income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None, business_line=PREV["business_line"],
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company="U.S. Bancorp", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "shares", "loans", "npa")],
        normalization=norm_text(k), cloud_note=cloud, theme_text=theme_text(k), crypto_quote=crypto)


V = [vintage(k) for k in sorted(K)]


# ── prints ── (gen_usb.py's reading of each release)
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


REP = "the quarter's EPS, revenue and margins are as reported"
BACK = "a year-ago negative provision was a release of reserves, as published"
NOTES = {
    "Q4 2021": ("a negative provision is a release of reserves, as published",
                ["provision for credit losses for the fourth quarter of 2021 was a benefit of $13 million"]),
    "Q1 2022": (BACK, ["a benefit of $827 million in the first quarter of 2021"]),
    "Q2 2022": (BACK + "; " + REP, ["Merger and integration-related charges of $197 million ($153 million net of tax or $(0.10) per diluted common share) "
                                    "related to the planned acquisition of MUFG Union Bank"]),
    "Q3 2022": (BACK + "; " + REP, ["Merger and integration-related charges of $42 million ($33 million net of tax or $(0.02) per diluted common share) "
                                    "associated with the planned acquisition of MUFG Union Bank"]),
    "Q4 2022": ("one month of MUFG Union Bank, acquired on 2022-12-01, is in the figures; " + REP,
                ["including balance sheet optimization charges of $399 million, merger and integration-related charges of $90 million and impacts to "
                 "provision for credit losses of $791 million"]),
    "Q1 2023": ("the year-ago quarter predates MUFG Union Bank; " + REP,
                ["Merger and integration-related charges of $244 million ($183 million net-of-tax or $(0.12) per diluted common share)"]),
    "Q2 2023": ("the year-ago quarter predates MUFG Union Bank; " + REP,
                ["merger and integration-related charges of $310 million and balance sheet optimization costs of $265 million, with a total impact, net of "
                 "tax, of $(0.28) on diluted earnings per common share"]),
    "Q3 2023": ("the year-ago quarter predates MUFG Union Bank; " + REP,
                ["Reported results include merger and integration-related charges of $213 million net-of-tax, or $(0.14) per diluted common share"]),
    "Q4 2023": (REP, ["we reported diluted earnings per share of $0.99, excluding $(0.50) of notable items"]),
    "Q1 2024": (REP, ["Net income of $1,518 million and diluted earnings per common share of $0.90, as adjusted for notable items"]),
    "Q2 2024": (REP, ["both as adjusted for a $26 million notable item for an increase in the Federal Deposit Insurance Corporation (\"FDIC\") special "
                      "assessment"]),
    "Q3 2024": (REP, ["Results included an $89 million after-tax net securities loss largely offset by lower income tax expense"]),
    "Q4 2024": (REP, ["Results included notable items of $109 million ($82 million net-of-tax) related to lease impairments and operational efficiency "
                      "actions"]),
    "Q1 2025": ("the year-ago quarter holds notable items", ["The first quarter of 2024 included notable items of $199 million or ($0.12) per diluted "
                                                             "common share."]),
    "Q2 2025": ("", []), "Q3 2025": ("", []), "Q4 2025": ("", []), "Q1 2026": ("", []),
    "Q2 2026": ("BTIG is in the figures from its closing in the quarter",
                ["Completed the acquisition of BTIG, reflecting approximately $98 million in fee revenue and $84 million of noninterest expense"]),
    "Q3 2026": ("the year-ago quarter predates BTIG", ["We reported a full quarter of BTIG results"]),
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
byq = {p["quarter"]: p for p in old["prints"]}
moved = []                      # year-ago columns that differ from the figure first printed for that quarter (read, not used)
for q, fl in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(fl, 2 if qn == 1 else 4)
    v = {m: st[m][1] for m in st}
    L = lines(fl)
    # Table 2: taxable-equivalent revenue and the adjustment for the quarter, the quarter before and the year-ago quarter
    i2 = [i for i, x in enumerate(L) if x.startswith("Total net revenue |") and any(y.startswith("Taxable-equivalent adjustment |") for y in L[i - 5:i])][0]
    rt2, t2 = rrow(fl, r"Total net revenue \|", i2, i2 + 1, 3, regex=True)
    ra, adj = rrow(fl, r"Taxable-equivalent adjustment \|", i2 - 5, i2, 3, regex=True)
    rev = [v["nii"][j] + v["nonint"][j] for j in (0, 1)]
    assert abs(t2[0] - adj[0] - rev[0]) <= 1 and abs(t2[2] - adj[2] - rev[1]) <= 1, (q, t2, adj, rev)
    rn, vn = rrow(fl, r"Total nonperforming assets( \([a-c]\))* \|", ncells=5, regex=True)
    rt, vt = rrow(fl, r"Tier 1 capital ratio \|", ncells=5, regex=True)
    ie = [i for i, x in enumerate(L) if re.match(r"Consolidated Ending Balance Sheet$", x, re.I)][-1]
    il = first(fl, r"^Total loans \|", ie)
    rl, vl = rrow(fl, r"Total loans \|", il, il + 1, regex=True)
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
            assert any(re.match(lab + r"( \([a-c]\))* \|", y_) and cells(y_)[0] == x for y_ in lines(FTENQ[q])), (q, lab, x)
    yp = byq[f"Q{qn} {fy - 1}"]
    yp = {**yp, **(yp.get("restated") or [{}])[-1]}
    for m in ("revenue", "provision", "expense", "pretax", "npa", "loans"):
        if yp["raw"][f"{m}_m"] != raw[f"{m}_prior_m"]:
            moved.append((q, m, yp["raw"][f"{m}_m"], raw[f"{m}_prior_m"]))
    if yp["eps_q"] != v["eps"][1]:
        moved.append((q, "eps", yp["eps_q"], v["eps"][1]))
    rel = dt.date.fromisoformat(SRC[S[q]]["published"])
    p = dict(quarter=q, fy=fy, q=qn, published=SRC[S[q]]["published"], source=S[q], raw=raw, **der(raw), eps_q=v["eps"][0],
             eps_q_prior=v["eps"][1], diluted_shares_m=v["shares"][0], tier1=vt[0], npa_b=round(vn[0] / 1000, 3), sales_b=round(rev[0] / 1000, 3),
             rows=dict({m: st[m][0] for m in st}, te_revenue=rt2, te_adjustment=ra, loans=rl, npa=rn, tier1=rt),
             release=f"{rel:%b} {rel.day}", period_end=f"{fy}-{PE[qn]}")
    assert "before the open" in SRC[S[q]]["filed"], q           # every release of 2022-2026 was accepted before the open
    p["release_time"] = f"before the open on {p['release']}: 8-K {SRC[S[q]]['filed']}"
    p.update(notes(p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(fl, x)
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
        assert v["eps"][2] == GAAP[fy], q
        if fy in ADJ:
            fa.update(eps_normalized=ADJ[fy], normalization_note=f"{lab} ${ADJ[fy]:.2f}, the company's figure excluding notable items ({ITEMS[fy]}; "
                      f"GAAP ${GAAP[fy]:.2f}): '{ADJ_Q[fy]}' ({q} release)")
        pv = {**{2021: PREV}, **{2022 + i: V[i] for i in range(4)}}[fy]
        y0 = str(fy - 1)
        assert GAAP.get(fy - 1, pv["eps_normalized"][y0]) == v["eps"][3], (q, "the year before's EPS is revised: encode 'restates'")
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is revised: encode 'restates_revenue'")
        nv = [x for x in V if x["fy_label"] == lab][0]           # the 10-K that follows prints the year as the release did
        assert (nv["eps_normalized"][str(fy)], nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == \
            (fa["eps_normalized"], fa["revenue_usd_b"], fa["diluted_shares_m"]), q
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the reclassifications of 2026 (the 8-K of 2026-04-08) move no consolidated figure used here: its quarters equal the first prints
FSUP = doc_like("0000036104-26-000017", "EX-99.1__")
for lab_, m in (("Net interest income |", "nii"), ("Total noninterest income |", "nonint"), ("Provision for credit losses |", "provision"),
                ("Total noninterest expense |", "expense"), ("Income before income taxes |", "pretax")):
    r_, v_ = rrow(FSUP, lab_, ncells=8)
    for x, q in zip(v_, ("Q4 2025", "Q3 2025", "Q2 2025", "Q1 2025", "Q4 2024", "Q3 2024", "Q2 2024", "Q1 2024")):
        assert cells(byq[q]["rows"][m])[0] == x, (q, m)

# ── guides: total net revenue in numbers, on the slides of the releases ─────────────────────────────────────────────────────────
# The company guides on its headline basis (taxable-equivalent; from 2023 'adjusted', without notable items). A guide in dollars, or against the
# quarter before, becomes growth over the year-ago quarter's figure on the same basis, each from a filing public at the guide.
# A guide's 'growth' is what the builder uses; it re-derives it from 'raw'.
def deck(q, pattern):
    """The outlook sentence of a release's slides, matched by pattern and kept word for word."""
    t = norm(" ".join(lines(DECK[q])))
    ms = list(re.finditer(pattern, t))
    assert len(ms) == 1, (q, pattern, len(ms))
    CHECK.setdefault(DECK[q], []).append(ms[0].group(0))
    return ms[0].group(0), [float(x.replace(",", "")) for x in ms[0].groups()]


GUIDES = []


def guide(q, kind, period, fy, quote_, raw, basis, base=None):
    lo, hi = raw["guide_m"]
    g = [r1(pct(raw["base_m"], lo)), r1(pct(raw["base_m"], hi))]
    GUIDES.append(dict(published=SRC[S[f"deck {q}"]]["published"], source=S[f"deck {q}"], given_with=q, kind=kind, period=period, fy=fy,
                       growth=g, raw=raw, quote=quote_, note=basis, **({"base_source": byq[base]["source"]} if base else {})))


te = lambda q: cells(byq[q]["rows"]["te_revenue"])[0]            # the headline revenue a release printed for its own quarter
SEQ = r"{} Guidance Revenue Up (\d) – (\d)% Compared to {} of \$([\d,]+)"
YR22 = r"Full Year 2022 Guidance Up (\d) – (\d)% Compared to FY 2021 of \$([\d,]+)"
ALONE = "for U.S. Bancorp alone, without MUFG Union Bank"
s_, (a_, b_, c_) = deck("Q2 2022", SEQ.format("3Q 2022", "2Q 2022"))
assert c_ == te("Q2 2022")
guide("Q2 2022", "q_revenue", "Q3 2022", 2022, s_, dict(guide_m=[round(c_ * (1 + a_ / 100), 1), round(c_ * (1 + b_ / 100), 1)], base_m=te("Q3 2021")),
      f"Q3 2022 revenue up {a_:.0f}% to {b_:.0f}% on Q2 2022's ${c_:,.0f}M, {ALONE}; growth over Q3 2021's ${te('Q3 2021'):,.0f}M", "Q3 2021")
s_, (a_, c_) = deck("Q3 2022", r"4Q 2022 Guidance Revenue Up ~ (\d)% Compared to 3Q 2022 of \$([\d,]+)")
assert c_ == te("Q3 2022")
guide("Q3 2022", "q_revenue", "Q4 2022", 2022, s_, dict(guide_m=[round(c_ * (1 + a_ / 100), 1)] * 2, base_m=te("Q4 2021")),
      f"Q4 2022 revenue up about {a_:.0f}% on Q3 2022's ${c_:,.0f}M, {ALONE}; growth over Q4 2021's ${te('Q4 2021'):,.0f}M", "Q4 2021")
for q in ("Q2 2022", "Q3 2022"):
    s_, (a_, b_, c_) = deck(q, YR22)
    r_, v_ = rrow(FREL["Q4 2021"], "Total net revenue | 5,684 |")
    assert c_ == v_[5] == 22827, v_
    guide(q, "fy_revenue", "FY2022", 2022, s_, dict(guide_m=[round(c_ * (1 + a_ / 100), 1), round(c_ * (1 + b_ / 100), 1)], base_m=c_),
          f"2022 revenue up {a_:.0f}% to {b_:.0f}% on 2021's ${c_:,.0f}M, {ALONE}", "Q4 2021")
# the bases without notable items: the Q4 2022 release's combined column ($6,767M) and the year with the same $399M added back
r_, v_ = rrow(FREL["Q4 2022"], "Total net revenue | $6,465 |", k=5)
ADJ_Q422, REPQ422 = v_[2], v_[4]
assert (v_[3], REPQ422, ADJ_Q422) == (-399, te("Q4 2022"), 6767)
r_, v_ = rrow(FREL["Q4 2022"], "Total net revenue | 6,368 |")
ADJ_FY22 = v_[5] - (REPQ422 - ADJ_Q422)
assert (v_[5], ADJ_FY22) == (24302, 24701)
D = r"\$([\d.]+)[bB]"
for q, nx, pat, fyr in (
        ("Q4 2022", "Q1 2023", rf"Total Revenue, adjusted3 \$6\.8b {D} - {D} {D} - {D}", True),
        ("Q1 2023", "Q2 2023", rf"Total Revenue \$7\.2b {D} - {D} {D} - {D}", True),
        ("Q2 2023", "Q3 2023", rf"Total Revenue, adjusted3 \$7\.2B {D} - {D} {D} - {D}", True),
        ("Q3 2023", "Q4 2023", rf"Total Revenue, adjusted3 \$21\.4B {D} - {D}", False)):
    s_, x_ = deck(q, pat)
    yq = f"Q{nx[1]} 2022"
    base = ADJ_Q422 if yq == "Q4 2022" else te(yq)
    guide(q, "q_revenue", nx, 2023, s_, dict(guide_m=[round(x_[0] * 1000, 1), round(x_[1] * 1000, 1)], base_m=base),
          f"{nx} revenue of ${x_[0]:.1f} billion to ${x_[1]:.1f} billion, adjusted, with MUFG Union Bank; growth over {yq}'s ${base:,.0f}M"
          + (" without notable items" if yq == "Q4 2022" else ", before the acquisition"), yq)
    if fyr:
        guide(q, "fy_revenue", "FY2023", 2023, s_, dict(guide_m=[round(x_[2] * 1000, 1), round(x_[3] * 1000, 1)], base_m=ADJ_FY22),
              f"2023 revenue of ${x_[2]:.1f} billion to ${x_[3]:.1f} billion, adjusted, with MUFG Union Bank; growth over 2022's ${ADJ_FY22:,.0f}M "
              "without notable items", "Q4 2022")
P = r"\+(\d)% to (\d)% vs\. "
BT = "excluding the pending BTIG acquisition"
for q, pat, yr, note in (
        ("Q4 2024", P + r"FY 2024 of \$([\d.]+)B1,4", 2025, "excluding securities losses"),
        ("Q1 2025", r"Total net revenue " + P + r"FY 2024 of \$([\d.]+)B1,4", 2025, "excluding securities losses"),
        ("Q2 2025", r"Total net revenue2 " + P + r"FY 2024 of \$([\d.]+)B1,2", 2025, "excluding notable items and securities gains and losses"),
        ("Q4 2025", P + r"FY25 of \$([\d.]+)B1,2 200\+ bps", 2026, "excluding securities gains and losses and the pending BTIG acquisition"),
        ("Q1 2026", P + r"FY25 of \$([\d.]+)B1 200\+ bps", 2026, BT),
        ("Q2 2026", r"Total net revenue Positive operating leverage " + P + r"FY25 of \$([\d.]+)B1 \+5% to 7% excluding BTIG", 2026,
         "including BTIG (5% to 7% without it)"),
        ("Q3 2026", P + r"FY25 of \$([\d.]+)B1 \+6% to 7% excluding BTIG", 2026, "including BTIG (6% to 7% without it)")):
    s_, (a_, b_, c_) = deck(q, pat)
    c_ *= 1000
    guide(q, "fy_revenue", f"FY{yr}", yr, s_, dict(guide_m=[round(c_ * (1 + a_ / 100), 1), round(c_ * (1 + b_ / 100), 1)], base_m=round(c_, 1)),
          f"{yr} total net revenue up {a_:.0f}% to {b_:.0f}% on {yr - 1}'s ${c_ / 1000:.1f} billion, {note}")
    assert GUIDES[-1]["growth"] == [a_, b_], GUIDES[-1]
# the slides that guide no total revenue for the current year or the next quarter say so: components only
for q in ("Q1 2024", "Q2 2024", "Q3 2024", "Q3 2025"):
    assert not re.search(r"Total [Nn]et [Rr]evenue2?(?=[^|]{0,60}(\+\d|\$\d))", norm(" ".join(x for x in lines(DECK[q]) if "Guidance" in x))), q
COMPONENTS = []
F24 = EIGHTK["CONF24"][1]
_t = "Guidance – 1Q and FY 2024 1Q 2024 Guidance 1 Net interest income $4.0B – $4.1B FY 2024 Guidance 1 ~$16.6B+ Net interest income"
COMPONENTS.append(dict(published=SRC[S["CONF24"]]["published"], source=S["CONF24"], given_with="Q4 2023", fy=2024, quote=quote(F24, _t),
                       text="2024 net interest income of about $16.6 billion or more, noninterest income growth in the mid-single digits and expense "
                            "of about $17.0 billion"))
for q, pat, text in (
        ("Q1 2024", r"\$16\.8B or less \$16\.1 to \$16\.4B Guidance – 2Q and FY 2024 Relatively stable vs\. Q1 2024 of ~\$4\.0B",
         "2024 net interest income of $16.1 billion to $16.4 billion, noninterest income growth in the mid-single digits and expense of $16.8 billion or less"),
        ("Q2 2024", r"\$16\.8B or less \$16\.1B to \$16\.4B Guidance – 3Q and FY 2024 Relatively stable vs\. Q2 2024 of \$4,052M",
         "2024 net interest income of $16.1 billion to $16.4 billion, noninterest income growth in the mid-single digits and expense of $16.8 billion or less"),
        ("Q3 2024", r"\$16\.8B3 \$16\.1B to \$16\.4B Relatively stable vs\. Q3 2024 of \$4,166M",
         "2024 net interest income of $16.1 billion to $16.4 billion, noninterest income growth in the mid-single digits and expense of $16.8 billion")):
    s_, _ = deck(q, pat)
    COMPONENTS.append(dict(published=SRC[S[f"deck {q}"]]["published"], source=S[f"deck {q}"], given_with=q, fy=2024, quote=s_, text=text))

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as declared ─────────────────────
def div_row(q):
    return [x for x in lines(FREL[q]) if x.startswith("Dividends declared per common share |")][-1]


for q in FREL:                              # every release's declared dividend is the rate in force
    d = dt.date(int(q[3:]), int(q[1]) * 3, 1).isoformat()
    want = (.46 if d < "2022-09" else .48 if d < "2023-12" else .49 if d < "2024-09" else .50 if d < "2025-09" else .52 if d < "2026-09" else .54)
    assert cells(div_row(q))[0] == want, (q, div_row(q))
D24 = quote(EIGHTK["DIV24"][1], "It also declared a regular quarterly dividend of $0.50 per common share, payable October 15, 2024")
DIVS = []
for q, now, was in (("Q3 2022", .48, .46), ("Q4 2023", .49, .48), ("DIV24", .50, None), ("Q3 2025", .52, .50), ("Q3 2026", .54, .52)):
    if q == "DIV24":
        note = f"$0.50 a quarter: '{D24}' (8-K of 2024-09-12)"
    else:
        x = quote(FREL[q], div_row(q))
        assert cells(x)[:2] == [now, was], x
        note = f"${now:.2f} a quarter: the {q} release's statement of income shows ${now:.2f} declared per common share, against ${was:.2f} a year earlier"
    DIVS.append(dict(published=SRC[S[q]]["published"], quarterly=now, source=S[q], note=note))

# ── words beside the outlook, no input: the closing of 2022-12-01, the investor day of 2024-09-12, the BTIG agreement ──────────
CQ = quote(EIGHTK["CLOSE22"][1], "On December 1, 2022, U.S. Bancorp (the “Company”) announced that it completed the acquisition of MUFG Union Bank N.A.’s core "
                                 "regional banking franchise from Mitsubishi UFJ Financial Group, Inc.")
FINV24 = EIGHTK["INV24"][1]
IQ = quote(FINV24, "Medium-term represents 2026 & 2027; FY2025 guidance will be provided on our fourth quarter earnings call in January")
FB = EIGHTK["BTIG26"][1]
BQ = quote(FB, "Targeted consideration for the transaction is up to $1 billion, with a target purchase price of $725 million")
CB = quote(FREL["Q2 2026"], NOTES["Q2 2026"][1][0])
DLQ = quote(EIGHTK["DELAY22"][1], "At this time, U.S. Bancorp expects closing and system integration to occur in the second half of 2022.")
OUT = [dict(published=SRC[S["DELAY22"]]["published"], source=S["DELAY22"], quote=DLQ,
            text="the 8-K of 2022-05-16 moves the expected closing to the second half of 2022"),
       dict(published=SRC[S["CLOSE22"]]["published"], source=S["CLOSE22"], quote=CQ,
            text="the purchase of MUFG Union Bank closed on 2022-12-01; it enters the figures as the releases report it"),
       dict(published=SRC[S["INV24"]]["published"], source=S["INV24"], quote=IQ,
            text="the investor day of 2024-09-12 set medium-term targets for 2026 and 2027 (returns, fee income growth, efficiency) without a total "
                 "revenue or EPS figure: no guide and no input"),
       dict(published=SRC[S["BTIG26"]]["published"], source=S["BTIG26"], quote=BQ,
            text="on 2026-01-13 U.S. Bancorp announced an agreement to acquire BTIG for up to $1 billion: a pending purchase changes no reported "
                 "figure, so it sets no input"),
       dict(published=SRC[S["Q2 2026"]]["published"], source=S["Q2 2026"], quote=CB,
            text="the purchase of BTIG closed in the second quarter of 2026; it enters the figures as the releases report it")]

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["outlook_words"] += OUT
f["guides"] = list(f["guides"]) + GUIDES
f["component_outlooks"] = COMPONENTS
for k in K:                                 # the 10-Ks of the range print no price table
    assert not any(x.startswith("First quarter |") for x in lines(F[k])), k
_a = "gen_usb_1417.py (2014-2017) and gen_usb_1821.py (2018-2021)"
assert f["_doc"].count(_a) == 1
f["_doc"] = f["_doc"].replace(_a, "gen_usb_1417.py (2014-2017), gen_usb_1821.py (2018-2021) and gen_usb_2226.py (2022-2026)")
# every earlier fact is unchanged
for key, val in old.items():
    if key == "_doc":
        continue
    new = f[key]
    if isinstance(val, list):
        assert new[:len(val)] == val, key
    elif key == "sources":
        assert {i: new[i] for i in val} == val, key
    else:
        assert new == val, key
out = A.out or os.path.join(REPO, "retro", "facts", "USB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_usb_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for g in GUIDES:
    print(g["published"], g["kind"], g["period"], g["growth"], g["raw"], "|", g["quote"])
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
