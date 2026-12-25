#!/usr/bin/env python3
"""Extend retro/facts/USB.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_usb.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2013-12-31 are read.
Run (the downloads, CIK 36104):

    edgar.py index 36104 <dir>
    edgar.py fetch 36104 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/usb/gen_usb_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/USB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_usb_1013.json

--facts-in is the 2008-2009 sheet gen_usb.py writes (default: retro/facts/USB.json, which must then hold 2008-2009 only).
A year no 2010-2013 filing reports keeps the last earlier vintage's figure, source and publication date (each year from the latest
filing that reports it, as gen_usb.py does with the earlier filings).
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
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/USB.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/USB.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_usb_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 36104
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("USB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}          # verbatim checklist: file -> strings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "USB.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2009 only"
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
K = {"K09": "0000950123-10-018123", "K10": "0000950123-11-019888", "K11": "0001193125-12-075125", "K12": "0001193125-13-071069"}
FY = {k: 2000 + int(k[1:]) for k in K}
F = {k: doc_like(a, "EX-13__") for k, a in K.items()}
F10K = {k: doc_like(a, "10-K__") for k, a in K.items()}
REL = {"Q4 2009": "0000950123-10-003578", "Q1 2010": "0000950123-10-036065", "Q2 2010": "0000950123-10-066678",
       "Q3 2010": "0000950123-10-094347", "Q4 2010": "0000950123-11-003606", "Q1 2011": "0000950123-11-036634",
       "Q2 2011": "0001193125-11-191831", "Q3 2011": "0001193125-11-274367", "Q4 2011": "0001193125-12-014709",
       "Q1 2012": "0001193125-12-165418", "Q2 2012": "0001193125-12-305363", "Q3 2012": "0001193125-12-425324",
       "Q4 2012": "0001193125-13-013874", "Q1 2013": "0001193125-13-155921", "Q2 2013": "0001193125-13-292360",
       "Q3 2013": "0001193125-13-400537"}
TENQ = {"Q1 2010": "0000950123-10-046495", "Q2 2010": "0000950123-10-074384", "Q3 2010": "0000950123-10-102514",
        "Q1 2011": "0000950123-11-046628", "Q2 2011": "0000950123-11-074425", "Q3 2011": "0000950123-11-095416",
        "Q1 2012": "0001193125-12-212780", "Q2 2012": "0001193125-12-334354", "Q3 2012": "0001193125-12-451606",
        "Q1 2013": "0001193125-13-199123", "Q2 2013": "0001193125-13-324389", "Q3 2013": "0001193125-13-422783"}
DIV11, DIV12, INV10 = "0000950123-11-026851", "0001193125-12-114027", "0000950123-10-086230"
FREL = {q: doc_like(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc_like(a, "10-Q__") for q, a in TENQ.items()}
FD11, FD12, FINV = (doc_like(a, "EX-99.1__") for a in (DIV11, DIV12, INV10))
S = {}
n = 24                                      # USB1-USB23 are the 2008-2009 sources; numbered in filing order from here
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", k, a) for k, a in K.items()]
               + [(FILINGS[a][1], "8-K", x, a) for x, a in (("DIV11", DIV11), ("DIV12", DIV12), ("INV10", INV10))])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, f"U.S. Bancorp {x} earnings release (8-K exhibit 99.1)", HTM(FREL[x]),
                      f"{x} statement of income, loans, nonperforming assets, Tier 1 ratio and diluted EPS"
                      + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else "") + ("; the dividend raised to $.230" if x == "Q2 2013" else ""))
    elif kind == "10-K":
        S[x] = source(n, a, f"U.S. Bancorp FY{FY[x]} 10-K (annual report, exhibit 13)", HTM(F[x]),
                      f"the selected financial data, the five-year summaries and nonperforming assets ({FY[x] - 4}-{FY[x]}): the FY{x[1:]} "
                      "history vintage; general business description, competition and risk factors")
    elif x == "INV10":
        S[x] = source(n, a, "U.S. Bancorp 8-K (Item 7.01): slides of the investor conference of September 15, 2010", HTM(FINV),
                      "long-term growth expectations with no year attached; not a guide")
    else:
        S[x] = source(n, a, "U.S. Bancorp 8-K (Item 8.01): increase in the quarterly dividend and a new share repurchase authorization",
                      HTM(FD11 if x == "DIV11" else FD12),
                      "the quarterly common stock dividend raised to " + ("$0.125" if x == "DIV11" else "$0.195"))
    n += 1


# ── annual tables ─────────────────────────────────────────────────────────────────────────────────
def annual(k):
    """A 10-K's five-year tables on the reported (not taxable-equivalent) basis: measure -> (row, {year: value})."""
    p, y = F[k], FY[k]
    ys = list(range(y, y - 5, -1))
    L = lines(p)
    ii = [i for i, x in enumerate(L) if re.match(r"Consolidated Statement of Income ?— ?Five.Year Summary", x, re.I)][-1]
    ib = [i for i, x in enumerate(L) if i < ii and re.match(r"Consolidated Balance Sheet ?— ?Five.Year Summary", x, re.I)][-1]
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
COMP = "The commercial banking business is highly competitive."
ECON = "Difficult business and economic conditions may continue to adversely affect the financial services industry"
ACT = "The Company’s business activities and earnings are affected by general business conditions in the United States and abroad"
BUS = "U.S. Bancorp is a multi-state financial services holding company headquartered in Minneapolis, Minnesota."
LISTED = "is traded on the New York Stock Exchange, under the ticker symbol"
DUR = [v for v in old["history_vintages"] if v["fy_label"] == "FY08"][0]["why"]
DUR = DUR[DUR.index("DURABLE, risk 2:"):]                    # the FY2008 vintage's reading, word for word (the word is not in it)
assert "the word is not in it" in DUR and "(OFFSHORE is scoped to IT services)" in DUR
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY08"


def norm_text(k):
    y0 = FY[k] - 9
    t = ("diluted EPS from continuing operations before the 2002 change in accounting principle, each year from the latest filing that "
         "reports it" if y0 <= 2002 else "diluted EPS, GAAP, each year from the latest filing that reports it")
    if y0 <= 2002:
        t += (f"; {y0}-2002 GAAP" if y0 < 2002 else "; 2002 GAAP") + (
            ", because the company's figures without merger items were printed before the FY2003 10-K restated those years for Piper Jaffray "
            "(discontinued operations) and on that earlier basis")
    t += "; no year meets the AAPL FY2002 test"
    if y0 <= 2001:
        t += (" (2001's merger and restructuring-related items of $844.3M after tax against income from continuing operations of $1,524M)")
    return t + "; the provision for credit losses is a bank's recurring cost, not a one-off item"


VS = {}


def vintage(k):
    """A 10-K vintage: the ten fiscal years to the latest one, each year from the latest filing that reports it (a year no filing of
    2010-2013 reports keeps the FY2008 vintage's figure, source and date)."""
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
    a = ANN[k]
    g = {m: a[m][1] for m in a}
    revy, rev0 = g["nii"][y] + g["nonint"][y], g["nii"][y - 1] + g["nonint"][y - 1]
    margin = r2(g["pretax"][y] / revy * 100)
    lab = f"FY{y % 100:02d}"
    groups = [["Net interest income", round(g["nii"][y] / 1000, 3), r1(pct(g["nii"][y - 1], g["nii"][y]))],
              ["Noninterest income", round(g["nonint"][y] / 1000, 3), r1(pct(g["nonint"][y - 1], g["nonint"][y]))]]
    groups.sort(key=lambda x: -x[1])
    mnote = f"{lab} income before income taxes ${g['pretax'][y]:,.0f}M / revenue ${revy:,.0f}M"
    for x in (ECON, ACT, BUS, LISTED):
        quote(F[k], x)
    quote(F[k] if k == "K09" else F10K[k], COMP)
    text = " ".join(lines(F10K[k]) + lines(F[k]))
    assert not re.search(r"cyclical|\bcloud", text, re.I), k         # neither word is in the 10-K or its annual report
    used = sorted(set(src.values()), key=lambda s: int(s[3:]))
    return dict(
        published=by, sources=[S[k]] + [s for s in used if s != S[k]], fy_label=lab, kind="DURABLE",
        why=(f"'{BUS}' '{COMP}' '{ECON}'; '{ACT}' (FY{y} 10-K, business description and risk factors); " + DUR),
        eps_normalized=eps, eps_sources=src, eps_published=pub, eps_excluded={}, eps_first_excluded={}, eps_company={},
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
        cloud_note=f"the FY{y} 10-K and its annual report do not contain the word cloud")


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
NOTES = {
    "Q4 2009": (COV + "; items' per-share effect only, never an EPS without them, so EPS stays GAAP",
                ["These significant items, in total, reduced diluted earnings per common share by approximately $.18 in the fourth quarter of 2009."]),
    "Q1 2010": (COV + "; items' per-share effect only",
                ["These items, in total, reduced first quarter of 2010 diluted earnings per common share by approximately $.08."]),
    "Q2 2010": (COV + "; the item's per-share effect only",
                ["Earnings per diluted common share included a $.05 benefit related to a non-recurring exchange of perpetual preferred stock "
                 "for outstanding income trust securities during the quarter."]),
    "Q3 2010": (COV, []),
    "Q4 2010": (COV + "; items' per-share effect only",
                ["In total, these items increased fourth quarter 2010 diluted earnings per common share by $.03."]),
    "Q1 2011": (COV + "; the item's per-share effect only (the purchase of First Community Bank of New Mexico from the FDIC)",
                ["Included in the first quarter of 2011 was a $46 million FCB gain that increased first quarter of 2011 diluted earnings per "
                 "common share by approximately $.02."]),
    "Q2 2011": (COV, []),
    "Q3 2011": (COV, []),
    "Q4 2011": (COV + "; items' per-share effect only",
                ["Notable items in the fourth quarter of 2011 included a $263 million merchant settlement gain, partially offset by a $130 "
                 "million accrual related to mortgage servicing matters, which together increased diluted earnings per common share for the "
                 "current quarter by $.05."]),
    "Q1 2012": (COV, []),
    "Q2 2012": (COV + "; the item's per-share effect only",
                ["the Company recorded an accrual related to its portion of indemnification obligations associated with Visa Inc. (NYSE: V) "
                 "litigation matters, which reduced diluted earnings per common share by $.02 (“Visa accrual”)."]),
    "Q3 2012": (COV + "; the release's notable items net to nothing",
                ["Taken together, these items had no impact on third quarter diluted earnings per common share."]),
    "Q4 2012": (COV + "; the item's per-share effect only",
                ["the Company recorded an $80 million expense accrual for a mortgage foreclosure-related regulatory settlement, which reduced "
                 "diluted earnings per common share by $.03."]),
    "Q1 2013": (COV, []),
    "Q2 2013": (COV, []),
    "Q3 2013": (COV, []),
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
    ra, adj = rrow(fl, r"Taxable-equivalent adjustment \|", i2, i2 + 12, 3, regex=True)
    rev = [v["nii"][j] + v["nonint"][j] for j in (0, 1)]
    assert abs(t2[0] - adj[0] - rev[0]) <= 1 and abs(t2[2] - adj[2] - rev[1]) <= 1, (q, t2, adj, rev)
    rn, vn = rrow(fl, r"Total nonperforming assets( \([a-c]\))+ \|", ncells=5, regex=True)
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
    assert "before the open" in SRC[S[q]]["filed"], q           # every release of 2010-2013 was accepted before the open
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
        pv = {**{2009: PREV}, **{2010 + i: V[i] for i in range(3)}}[fy]
        y0 = str(fy - 1)
        assert pv["eps_normalized"][y0] == v["eps"][3], (q, "the year before's EPS is revised: encode 'restates'")
        assert abs(pv["revenue_usd_b"][y0] - revy0 / 1000) < 1e-9, (q, "the year before's revenue is reclassified: encode 'restates_revenue'")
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
D1 = quote(FD11, "has approved a 150 percent increase in the dividend rate on U.S. Bancorp common stock to $0.50 on an annualized basis, or "
                 "$0.125 on a quarterly basis.")
D2 = quote(FD12, "has approved a 56 percent increase in the dividend rate on U.S. Bancorp common stock to $0.78 on an annualized basis, or "
                 "$0.195 on a quarterly basis.")
for q in FREL:                              # every release's declared dividend is the rate in force, and .230 first appears in Q2 2013's
    r_, v_ = [(x, cells(x)) for x in lines(FREL[q]) if x.startswith("Dividends declared per common share |")][-1]
    want = {2009: .05, 2010: .05, 2011: .125, 2012: .195}.get(int(q[3:]), .195 if q == "Q1 2013" else .23)
    assert v_[0] == want, (q, r_)
D3r = [x for x in lines(FREL["Q2 2013"]) if x.startswith("Dividends declared per common share |")][-1]
quote(FREL["Q2 2013"], D3r)
DIVS = [dict(published=SRC[S["DIV11"]]["published"], quarterly=0.125, source=S["DIV11"],
             note=f"$0.125 a quarter: the board of directors '{D1}' (8-K of 2011-03-18)"),
        dict(published=SRC[S["DIV12"]]["published"], quarterly=0.195, source=S["DIV12"],
             note=f"$0.195 a quarter: the Board of Directors '{D2}' (8-K of 2012-03-14)"),
        dict(published=SRC[S["Q2 2013"]]["published"], quarterly=0.23, source=S["Q2 2013"],
             note="$0.23 a quarter: the Q2 2013 release's statement of income shows .230 declared per common share, against .195 a year earlier")]

# ── the investor conference's long-term growth expectations: words beside the outlook, no input ──────────────────────────────
OQ = quote(FINV, "Long-term Growth Expectations Net Interest Income 5-7% Noninterest Income 8-10% Total Revenue 7-8% Noninterest Expense 4-5% "
                 "Provision for Credit Losses 6-8% Net Income 8-9% EPS 8-10%")
OUT = [dict(published=SRC[S["INV10"]]["published"], source=S["INV10"], quote=OQ,
            text="the investor conference of 2010-09-15 showed long-term growth expectations (total revenue 7-8%, EPS 8-10% a year) with no "
                 "year attached: an ambition, not a guide, so they set no input")]

# ── the priced share: Yahoo's closes against the 10-Ks' price tables for 2009-2012 (asserted) ────────────────────────────────
PX = {}
_q = chart["indicators"]["quote"][0]
for t, h_, l_, c_ in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]):
    if c_ is not None:
        PX[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (h_, l_, c_)
proof, off_px = 0, []
for k in sorted(K):
    for j, name in enumerate(("First", "Second", "Third", "Fourth")):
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
f["outlook_words"] = OUT
assert not off_px, off_px
f["price_basis"] += f" The FY2009-FY2012 10-Ks' tables (the quarterly high, low and close of 2008-2012) match it too: {proof} more printed prices."
f["_doc"] = f["_doc"].replace("generated by retro/generators/usb/gen_usb.py", "generated by retro/generators/usb/gen_usb.py and gen_usb_1013.py (2010-2013)")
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
with open(A.checklist or os.path.join(SP, "checklist_usb_1013.json"), "w", encoding="utf-8") as fh:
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
