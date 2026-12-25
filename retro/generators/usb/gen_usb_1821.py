#!/usr/bin/env python3
"""Extend retro/facts/USB.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. The sibling of gen_usb_1417.py, same discipline: each figure from its own row by label (the row is kept), every rate computed,
every quoted sentence asserted present in its own filing, a verbatim checklist written. No filing accepted after 2021-12-31 is read.
Run (the downloads, CIK 36104):

    edgar.py index 36104 <dir>
    edgar.py fetch 36104 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-Q 8-K 8-K/A

    python3 -I retro/generators/usb/gen_usb_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/USB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_usb_1821.json

--facts-in is the 2008-2017 sheet gen_usb_1417.py writes (default: retro/facts/USB.json, which must then hold 2008-2017 only).
A year no 2018-2021 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest
filing that reports it). FY2017 is the company's figure excluding notable items, which its Q4 2017 release prints (the ACN rule).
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/USB.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/USB.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_usb_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 36104
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("USB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "USB.json"), encoding="utf-8"))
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
K = {"K17": "0001193125-18-053893", "K18": "0001193125-19-047201", "K19": "0001193125-20-043622", "K20": "0001193125-21-052547"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}
REL = {"Q4 2017": "0001193125-18-011701", "Q1 2018": "0001193125-18-120196", "Q2 2018": "0001193125-18-220088",
       "Q3 2018": "0001193125-18-300595", "Q4 2018": "0001193125-19-010259", "Q1 2019": "0001193125-19-108357",
       "Q2 2019": "0001193125-19-195151", "Q3 2019": "0001193125-19-268090", "Q4 2019": "0001193125-20-007601",
       "Q1 2020": "0001193125-20-107589", "Q2 2020": "0001193125-20-192926", "Q3 2020": "0001193125-20-268950",
       "Q4 2020": "0001193125-21-011887", "Q1 2021": "0001193125-21-117074", "Q2 2021": "0001193125-21-215777",
       "Q3 2021": "0001193125-21-298251"}
TENQ = {"Q1 2018": "0001193125-18-150855", "Q2 2018": "0001193125-18-236628", "Q3 2018": "0001193125-18-316582",
        "Q1 2019": "0001193125-19-142913", "Q2 2019": "0001193125-19-210903", "Q3 2019": "0001193125-19-287486",
        "Q1 2020": "0001193125-20-136359", "Q2 2020": "0001193125-20-211979", "Q3 2020": "0001193125-20-286983",
        "Q1 2021": "0001193125-21-150169", "Q2 2021": "0001193125-21-234982", "Q3 2021": "0001193125-21-317037"}
INV19, MEET21, DEAL21 = "0001193125-19-243364", "0001193125-21-124903", "0001104659-21-117620"
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FINV, FMEET, FDEAL = doc_like(INV19, "EX-99.1__"), doc_like(MEET21, "8-K__"), doc_like(DEAL21, "EX-99.1__")
S = {}
n = max(int(x[3:]) for x in old["sources"]) + 1              # numbered in filing order after the 2008-2017 sources
EIGHTK = {"INV19": (INV19, FINV, "slides of the investor day of September 12, 2019",
                    "revised long-term growth expectations with no year of their own, not a guide"),
          "MEET21": (MEET21, FMEET, "clarification of statements at the 2021 annual meeting", "the long-term growth expectations restated, no year"),
          "DEAL21": (DEAL21, FDEAL, "press release on the agreement to acquire MUFG Union Bank",
                     "the agreement, its price and the company's expectations of it: no figure of a reported or current year")}
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()]
               + [(FILINGS[v[0]][1], "8-K", x, v[0]) for x, v in EIGHTK.items()])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"U.S. Bancorp {x} earnings release (8-K exhibit 99.1)", HTM(FREL[x]),
                      f"{x} statement of income, loans, nonperforming assets, Tier 1 ratio and diluted EPS"
                      + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else "") + ("; FY2017 EPS excluding notable items" if x == "Q4 2017" else "")
                      + {"Q2 2018": "; the dividend raised to $0.37", "Q2 2019": "; the dividend raised to $0.42",
                         "Q3 2021": "; the dividend raised to $.46"}.get(x, ""))
    elif kind == "10-K":
        S[x] = source(n, a, f"U.S. Bancorp FY{FY[x]} 10-K (annual report, exhibit 13)", HTM(F[x]),
                      f"the selected financial data, the five-year summaries and nonperforming assets ({FY[x] - 4}-{FY[x]}): the FY{x[1:]} "
                      "history vintage; general business description, competition and risk factors")
    else:
        S[x] = source(n, a, f"U.S. Bancorp 8-K (Item 7.01): {EIGHTK[x][2]}", HTM(EIGHTK[x][1]), EIGHTK[x][3])
    n += 1


# ── annual tables ─────────────────────────────────────────────────────────────────────────────────
def annual(k):
    """A 10-K's five-year tables on the reported (not taxable-equivalent) basis: measure -> (row, {year: value})."""
    p, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    L = lines(p)
    ii = [i for i, x in enumerate(L) if re.match(r"Consolidated Statement of Income ?[—–] ?Five.Year Summary", x, re.I)][-1]
    ib = [i for i, x in enumerate(L) if i < ii and re.match(r"Consolidated Balance Sheet ?[—–] ?Five.Year Summary", x, re.I)][-1]
    isel = first(p, r"^(Table 1 ?\|? ?)?SELECTED FINANCIAL DATA$")
    iq = min(i for i, x in enumerate(L) if i > ii and re.match(r"(Quarterly Consolidated Financial Data|Loans \|( [\d,]+ \|){7})", x, re.I))
    spec = {"nii": (r"Net interest income \|", ii), "provision": (r"Provision for credit losses \|", ii),
            "nonint": (r"Total noninterest income \|", ii), "expense": (r"Total noninterest expense \|", ii),
            "pretax": (r"Income before income taxes \|", ii), "tax": (r"Applicable income taxes \|", ii), "loans": (r"Loans \|", ib),
            "eps": (r"Diluted earnings per share \|", isel), "shares": (r"Average diluted common shares outstanding \|", isel)}
    out = {}
    for m, (lab, a) in spec.items():
        r, v = rrow(p, lab, a, {ii: iq, ib: ii}.get(a, a + 40), 5, regex=True, allow_none=True)
        assert None not in v and len(v) == 5, (k, m, r)
        out[m] = (r, dict(zip(ys, v)))
    r, v = rrow(p, "Total nonperforming assets |", ncells=5)
    out["npa"] = (r, dict(zip(ys, v)))
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        a = {m: out[m][1][z] for m in ("nii", "nonint", "provision", "expense", "pretax")}
        assert abs(a["nii"] + a["nonint"] - a["provision"] - a["expense"] - a["pretax"]) <= 2, (k, z, a)
    return out


ANN = {k: annual(k) for k in K}

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
COMP = {k: "The commercial banking business is highly competitive." for k in ("K17", "K18", "K19")}
COMP["K20"] = "The financial services industry is highly competitive."
ECON = {k: "Deterioration in business and economic conditions could adversely affect the Company’s lending business and the value of loans and "
           "debt securities it holds" for k in ("K18", "K19", "K20")}
ECON["K17"] = "Deterioration in business and economic conditions could adversely affect the financial services industry"
ACT = "The Company’s business activities and earnings are affected by general business conditions in the United States and abroad"
BUS = "U.S. Bancorp is a multi-state financial services holding company headquartered in Minneapolis, Minnesota."
LISTED = "is traded on the New York Stock Exchange, under the ticker symbol"
COVID = ("COVID-19 pandemic is adversely affecting U.S. Bancorp, its customers, counterparties, employees, and third-party service providers, and "
         "the ultimate extent of the impacts on its business, financial position, results of operations, liquidity, and prospects is uncertain.")
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY16"
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]            # the FY2016 vintage's reading, word for word
assert "'countercyclical', of a regulatory capital buffer" in DUR and "(OFFSHORE is scoped to IT services)" in DUR

# the live themes, each read on the vintage's own 10-K words (the WFC encoding, 'theme_text'); CRYPTO's scope names banks and every 10-K
# of the range names digital currencies among the ways customers can pay ('crypto_quote': the WFC and JPM encoding, on the watch list)
TECH = {k: "technology has lowered barriers to entry and made it possible for non-banks to offer products and services, such as loans and payment "
           "services, that traditionally were banking products" for k in ("K18", "K19", "K20")}
TECH["K17"] = ("technology has lowered barriers to entry and made it possible for non-banks to offer products and services that traditionally were "
               "banking products")
CLIM = "or by regulation, such as regulation related to climate change"
LOWC = "market shifts to low-carbon products could also impact the credit worthiness of some of the Company’s customers"
CRYPTO = {k: "innovative ways that customers can make payments or manage their accounts, such as through the use of mobile payments, digital wallets "
             "or digital currencies." for k in ("K18", "K19", "K20")}
CRYPTO["K17"] = ("innovative ways that customers can make payments or manage their accounts, such as through the use of digital wallets or digital "
                 "currencies.")


def theme_text(k):
    y = FY[k]
    for x in (TECH[k], CLIM, "off-lease vehicles" if k == "K17" else "residual value of leased vehicles") + ((LOWC,) if k == "K20" else ()):
        quote(F[k], x)
    own = f" and says '{LOWC}'" if k == "K20" else ""
    return {"ECOMMERCE": (f"its words on technology are of competition for banking products ('{TECH[k]}', FY{y} 10-K), not of physical retail, so "
                          "it is out of scope"),
            "STREAMING": f"no FY{y} 10-K words name streaming, so it is out of scope",
            "ENERGY_TRANSITION": (f"the FY{y} 10-K names climate change as a risk of borrowers ('{CLIM}'){own}: a credit matter, not reserves of "
                                  "its own, so it is out of scope"),
            "EV": f"no FY{y} 10-K words name electric vehicles; leased vehicles are a lender's collateral and residual value, so it is out of scope"}


REL17 = quote(FREL["Q4 2017"], "Earnings to common shareholders were $3.42 per diluted common share for 2017, excluding notable items.")
_r, _v = rrow(FREL["Q4 2017"], "Diluted earnings per common share, excluding notable items (a)/(b) |")
assert _v == [.88, 3.42]
EPS17, GAAP17 = 3.42, 3.51


def norm_text(k):
    assert FY[k] - 9 > 2002 and FY[k] - 9 <= 2017           # no year before 2003 is left; 2017 is in every vintage of the range
    return (f"diluted EPS, GAAP, each year from the latest filing that reports it, but 2017 at the company's ${EPS17:.2f} excluding notable items "
            f"(GAAP ${GAAP17:.2f}): '{REL17}' (Q4 2017 release); no year meets the AAPL FY2002 test or its mirror; the provision for credit "
            "losses is a bank's recurring cost, not a one-off item")


VS = {}


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2018-2021 reports keeps the FY2016 vintage's figure, source and date)."""
    y, by = FY[k], SRC[S[k]]["published"]
    eps, rev, sh, src, pub = {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        ks = [j for j in sorted(K) if FY[j] <= y and z in ANN[j]["nii"][1]]
        if ks:
            a = ANN[ks[-1]]
            eps[zs], sh[zs] = a["eps"][1][z], a["shares"][1][z]
            rev[zs] = round((a["nii"][1][z] + a["nonint"][1][z]) / 1000, 4)
            src[zs], pub[zs] = S[ks[-1]], SRC[S[ks[-1]]]["published"]
        else:
            assert zs not in PREV["eps_company"], zs
            eps[zs], rev[zs], sh[zs] = PREV["eps_normalized"][zs], PREV["revenue_usd_b"][zs], PREV["diluted_shares_m"][zs]
            assert PREV["eps_sources"][zs] == PREV["revenue_sources"][zs] == PREV["shares_sources"][zs]
            src[zs], pub[zs] = PREV["eps_sources"][zs], PREV["eps_published"][zs]
    assert eps["2017"] == GAAP17                           # the 10-Ks print GAAP; no later filing prints the year without the items
    esrc, epub = {**src, "2017": S["Q4 2017"]}, {**pub, "2017": SRC[S["Q4 2017"]]["published"]}
    eps["2017"] = EPS17
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income before income taxes ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M"
    for x in (ECON[k], ACT, BUS, LISTED):
        quote(F[k], x)
    quote(F10K[k], COMP[k])
    quote(F[k], CRYPTO[k])
    if k == "K20":
        quote(F[k], COVID)
    text = " ".join(lines(F10K[k]) + lines(F[k]))
    # none of these words is in the 10-K or its annual report; "countercyclical" (a capital buffer) is
    assert not re.search(r"(?<!counter)cyclical|\bcloud|streaming|e-commerce|electronic commerce|electric vehicle", text, re.I), k
    assert "countercyclical" in text, k
    used = sorted(set(src.values()) | set(esrc.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS}' '{COMP[k]}' '{ECON[k]}'; '{ACT}'; " + (f"'{COVID}'; " if k == "K20" else "")
             + f"it names '{CRYPTO[k]}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=esrc, eps_published=epub, eps_excluded={}, eps_first_excluded={},
        eps_company={"2017": f"${EPS17:.2f} excluding notable items (GAAP ${GAAP17:.2f})"},
        revenue_usd_b=rev, revenue_sources=src, diluted_shares_m=sh, shares_sources=src, shares_published=pub,
        margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_credit_cost=r2(g["provision"][y] / revy * 100),
        prev_fy_sales_growth=r1(pct(rev0, revy)), tax_rate=round(g["tax"][y] / g["pretax"][y], 4),
        tax_note=f"{lab} applicable income taxes ${g['tax'][y]:,.0f}M on pre-tax ${g['pretax'][y]:,.0f}M",
        dividend_annual=0.0, dividend_note=None, business_line=PREV["business_line"],
        groups=groups, groups_basis=f"{lab} revenue by component (net interest income, noninterest income; {lab} growth)",
        company="U.S. Bancorp", exchange="NYSE", pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in ("nii", "nonint", "provision", "expense", "pretax", "tax", "eps", "shares", "loans", "npa")],
        normalization=norm_text(k),
        cloud_note=f"the FY{y} 10-K and its annual report do not contain the word cloud",
        theme_text=theme_text(k), crypto_quote=CRYPTO[k])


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


COV = "loans and nonperforming assets are the release's totals, covered assets included"
SOLD = "the year-ago loans and nonperforming assets include covered assets, most of which were sold in Q4 2018"
SECT = "; the release gives the items' effect a share and no EPS without them, so EPS stays GAAP"
CECL = "the provision is on the expected-loss standard from this quarter, the year-ago quarter on the incurred-loss one, as published"
NEWB = "the provision is on the expected-loss standard, the year-ago quarter on the incurred-loss one, as published"
ALLOW = "a provision for credit losses of $993 million resulting in a $600 million increase in the allowance for credit losses in the first quarter of 2020"
NOTES = {
    "Q4 2017": (COV + "; the quarter's EPS is GAAP, with $0.09 of notable items (tax reform, a regulatory and legal accrual, a charitable contribution "
                "and a special bonus)", ["Diluted earnings per common share of $0.88 in the fourth quarter of 2017, excluding notable items"]),
    "Q1 2018": (COV, []), "Q2 2018": (COV, []), "Q3 2018": (COV, []),
    "Q4 2018": (SOLD + SECT + "; the year-ago quarter holds the notable items of 2017 ($825 million of expense)",
                ["The fourth quarter of 2018 included $0.03 per diluted common share of notable items"]),
    "Q1 2019": (SOLD, []), "Q2 2019": (SOLD, []), "Q3 2019": (SOLD, []),
    "Q4 2019": ("loans and nonperforming assets are the release's totals" + SECT,
                ["The fourth quarter of 2019 included $(0.18) per diluted common share of notable items related to restructuring charges"]),
    "Q1 2020": (CECL, [ALLOW]),
    "Q2 2020": (NEWB, ["resulting in a $1,300 million increase in the allowance for credit losses in the second quarter of 2020"]),
    "Q3 2020": (NEWB, ["resulting in a $120 million increase in the allowance for credit losses in the third quarter of 2020"]),
    "Q4 2020": (NEWB, []),
    "Q1 2021": ("a negative provision is a release of reserves, as published",
                ["provision for credit losses for the first quarter of 2021 was a benefit of $827 million"]),
    "Q2 2021": ("a negative provision is a release of reserves, as published",
                ["provision for credit losses for the second quarter of 2021 was a benefit of $170 million"]),
    "Q3 2021": ("a negative provision is a release of reserves, as published",
                ["provision for credit losses for the third quarter of 2021 was a benefit of $163 million"]),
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
    i2 = first(fl, r"^Total net revenue \|")
    rt2, t2 = rrow(fl, r"Total net revenue \|", i2, i2 + 1, 3, regex=True)
    ra, adj = rrow(fl, r"Taxable-equivalent adjustment \|", i2 - 5, i2 + 12, 3, regex=True)   # above the total from Q4 2016 on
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
    assert "before the open" in SRC[S[q]]["filed"], q           # every release of 2018-2021 was accepted before the open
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
        if fy == 2017:
            assert v["eps"][2] == GAAP17
            fa.update(eps_normalized=EPS17, normalization_note=f"FY17 ${EPS17:.2f}, the company's figure excluding notable items (GAAP "
                      f"${GAAP17:.2f}): '{REL17}' (Q4 2017 release)")
        pv = {**{2017: PREV}, **{2018 + i: V[i] for i in range(3)}}[fy]
        y0 = str(fy - 1)
        assert (GAAP17 if y0 == "2017" else pv["eps_normalized"][y0]) == v["eps"][3], (q, "the year before's EPS is revised: encode 'restates'")
        if abs(pv["revenue_usd_b"][y0] - revy0 / 1000) > 1e-9:         # the year before's revenue on the release's basis (the 2008 field)
            assert q == "Q4 2018", q
            fa["restates_revenue"] = {y0: round(revy0 / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{y0[2:]} revenue ${revy0 / 1000:.3f}B as the {q} release prints it (the FY{y0} 10-K's "
                                           f"${pv['revenue_usd_b'][y0]:.3f}B, on the revenue recognition standard adopted in 2018)")
        nv = [x for x in V if x["fy_label"] == lab][0]           # the 10-K that follows prints the year as the release did
        assert (nv["eps_normalized"][str(fy)], nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == \
            (fa["eps_normalized"], fa["revenue_usd_b"], fa["diluted_shares_m"]), q
        p["fy_actual"] = fa
    prints.append(p)
    byq[q] = p

# the 10-Ks' quarterly tables print each quarter's EPS as the releases did (checked)
for k in sorted(K):
    r_, v_ = rrow(F[k], "Diluted earnings per common share |", ncells=8)
    assert v_[:4] == [byq[f"Q{j} {FY[k]}"]["eps_q"] for j in (1, 2, 3, 4)], (k, v_)

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as declared ─────────────────────
def div_row(q):
    return [x for x in lines(FREL[q]) if x.startswith("Dividends declared per common share |")][-1]


for q in FREL:                              # every release's declared dividend is the rate in force
    d = dt.date(int(q[3:]), int(q[1]) * 3, 1).isoformat()
    want = .30 if d < "2018-09" else .37 if d < "2019-09" else .42 if d < "2021-09" else .46
    assert cells(div_row(q))[0] == want, (q, div_row(q))
D18 = quote(FREL["Q2 2018"], "the Company’s board of directors approved an increase of the Company’s quarterly dividend of 23% to $0.37 per common share "
                             "beginning in the third quarter of 2018")
D19 = quote(FREL["Q2 2019"], "the Company’s board of directors approved an increase in the Company’s quarterly dividend of 13.5% to $0.42 per common share "
                             "beginning in the third quarter of 2019")
quote(FREL["Q2 2021"], "the Company will recommend that its Board of Directors approve a 9.5 percent increase to its third quarter dividend")
quote(FREL["Q3 2021"], div_row("Q3 2021"))
DIVS = [dict(published=SRC[S["Q2 2018"]]["published"], quarterly=0.37, source=S["Q2 2018"], note=f"$0.37 a quarter: '{D18}' (Q2 2018 release)"),
        dict(published=SRC[S["Q2 2019"]]["published"], quarterly=0.42, source=S["Q2 2019"], note=f"$0.42 a quarter: '{D19}' (Q2 2019 release)"),
        dict(published=SRC[S["Q3 2021"]]["published"], quarterly=0.46, source=S["Q3 2021"],
             note="$0.46 a quarter: the Q3 2021 release's statement of income shows $.46 declared per common share, against $.42 a year earlier")]

# ── words beside the outlook, no input: the 2019 investor day, its restatement in 2021, the agreement of 2021-09-21 ───────────
OQ = quote(FINV, "2016 Growth Expectations Revised Long-term Growth Expectations Revenue 6-8% 5-7% Expense 3-5% 2-4% Net Income 6-8% 5-7% EPS 8-10% "
                 "7-10% Notes: Revised growth expectations represent growth rates by end of 3 year time frame.")
MQ = quote(FMEET, "the Company’s long-term net income growth expectation is 5% to 7% and its long-term EPS growth expectation is 7% to 10%, as "
                  "previously disclosed at the Company’s Investor Day in September 2019.")
quote(FMEET, "these goals represent the Company’s long-term expectations under normalized economic conditions.")
DQ = quote(FDEAL, "U.S, Bancorp will purchase MUFG Union Bank for approximately $8 billion, including $5.5 billion in cash and approximately 44 million "
                  "shares of U.S. Bancorp common stock.")
quote(FDEAL, "The transaction is expected to close in the first half of 2022.")
quote(FDEAL, "U.S. Bancorp expects the transaction to be approximately 6% accretive to earnings per share in 2023")
OUT = [dict(published=SRC[S["INV19"]]["published"], source=S["INV19"], quote=OQ,
            text="the investor day of 2019-09-12 lowered the long-term expectations (revenue 5-7%, EPS 7-10%), growth rates 'by end of 3 year time "
                 "frame' that name no quarter's or year's figure: again no guide and no input"),
       dict(published=SRC[S["MEET21"]]["published"], source=S["MEET21"], quote=MQ,
            text="the 8-K of 2021-04-21 restates them (EPS 7% to 10%) as goals 'under normalized economic conditions'"),
       dict(published=SRC[S["DEAL21"]]["published"], source=S["DEAL21"], quote=DQ,
            text="on 2021-09-21 U.S. Bancorp agreed to acquire MUFG Union Bank for about $8 billion, 'expected to close in the first half of 2022': "
                 "a pending purchase changes no reported year's figure and gives no figure for the current year, so it sets no input")]

# ── the priced share: Yahoo's closes against the FY2017 10-K's price table for 2016-2017 (asserted; the later 10-Ks have none) ───
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof, off_px = 0, []
for k in sorted(K):
    has = any(x.startswith("First quarter |") for x in lines(F[k]))
    assert has == (k == "K17"), k
    for j, name in enumerate(("First", "Second", "Third", "Fourth") if has else ()):
        r, c = rrow(F[k], f"{name} quarter |", ncells=8)
        for y, want in ((FY[k], c[0:3]), (FY[k] - 1, c[4:7])):
            ds = sorted(d for d in PX if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == j)
            got = (max(PX[d][0] for d in ds), min(PX[d][1] for d in ds), PX[ds[-1]][2])
            for a, b in zip(got, want):
                proof += abs(a - b) <= 0.011
                if abs(a - b) > 0.011:
                    off_px.append((k, y, name, round(a, 2), b))

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["outlook_words"] += OUT
assert not off_px, off_px
f["price_basis"] += f" So does the FY2017 10-K's (2016-2017): {proof} printed prices; the later 10-Ks print none."
_a = "gen_usb.py, gen_usb_1013.py (2010-2013) and gen_usb_1417.py (2014-2017)"
assert f["_doc"].count(_a) == 1
f["_doc"] = f["_doc"].replace(_a, "gen_usb.py, gen_usb_1013.py (2010-2013), gen_usb_1417.py (2014-2017) and gen_usb_1821.py (2018-2021)")
# every earlier fact is unchanged
for key, val in old.items():
    if key in ("_doc", "price_basis"):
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
with open(A.checklist or os.path.join(SP, "checklist_usb_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["npa_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
