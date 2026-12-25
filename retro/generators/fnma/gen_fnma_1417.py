#!/usr/bin/env python3
"""Extend retro/facts/FNMA.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fnma_1013.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Run (the downloads, CIK 310522):

    edgar.py index 310522 <dir>
    edgar.py fetch 310522 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/fnma/gen_fnma_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/FNMA.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fnma_1417.json

--facts-in is the 2008-2013 sheet gen_fnma_1013.py writes (default: retro/facts/FNMA.json, which must then hold 2008-2013 only). A year that no
2014-2017 filing reports keeps the last earlier vintage's figure and source (each year from the latest filing that reports it).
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2013 fact sheet to extend (default retro/facts/FNMA.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/FNMA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_fnma_1417.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 310522
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FNMA.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) < START, "--facts-in must hold 2008-2013 only"
chart = retro_tool.chart("FNMA")
off = chart["meta"]["gmtoffset"]
QT = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], QT["high"], QT["low"], QT["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix):
    for sub in ("tenk", "tenq", "eightk", "other"):
        d = os.path.join(SP, sub, acc)
        if os.path.isdir(d):
            hits = sorted(x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(".rows.txt"))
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
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:140])
    CHECK.setdefault(path, []).append(s)
    return s


def nums(row):
    """The numbers of a converted row after its label, in the printed order ('(1,234)' and '(39 | )%' are negatives)."""
    s = "|".join(row.split("|")[1:])
    s = re.sub(r"\(([^|()]*)\|\s*\)", r"(\1)", s)
    out = []
    for c in s.split("|"):
        c = c.strip().replace("$", "").replace("%", "")
        neg = c.startswith("(") and c.endswith(")")
        c = c.strip("()").replace(",", "").strip()
        if c in ("—", "–", "-"):
            out.append(0.0)
        elif re.match(r"^\d*\.?\d+$", c):
            out.append(-float(c) if neg else float(c))
    return out


def row(path, rx, n, start=0, stop=None):
    """The first row in [start, stop) whose text matches regex `rx` at its start and that has at least n numbers."""
    L = lines(path)
    for i in range(start, len(L) if stop is None else stop):
        if re.match(rx, L[i], re.I) and "|" in L[i] and len(nums(L[i])) >= n:
            CHECK.setdefault(path, []).append(L[i])
            return L[i], nums(L[i])
    raise AssertionError((path, rx, start, stop))


def first(path, rx, start=0):
    for i, x in enumerate(lines(path)):
        if i >= start and re.search(rx, x):
            return i
    raise AssertionError((path, rx))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    d, hm = t.date().isoformat(), t.strftime("%H:%M")
    assert START <= d <= CUT, acc
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    return d, f"accepted {d} {hm} ET " + ("(before the open)" if hm < "09:30" else "(during market hours)")


SRC = copy.deepcopy(old["sources"])


def source(acc, title, path, supports):
    i = f"FN{len(SRC) + 1}"      # numbered on from the 2008-2013 sheet
    p, filed = published(acc)
    fn = os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
    SRC[i] = dict(published=p, filed=filed, title=title, url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}",
                  supports=supports)
    return i


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
mm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ep = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# Yahoo's lows of March 2013 (0.09, 0.10) and of 2014-12-01 (0.01) are bad ticks: the 10-Ks print 0.26 and 1.43
PRICE_DIFFS = [(2013, 1, 1.47, 0.26, 1.47, 0.09), (2014, 4, 2.61, 1.43, 2.61, 0.01)]
# ── filings ─────────────────────────────────────────────────────────────────────
K = {2013: "0000310522-14-000067", 2014: "0000310522-15-000081", 2015: "0000310522-16-000453", 2016: "0000310522-17-000096"}
F = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2013": "0000310522-14-000069", "Q1 2014": "0000310522-14-000084", "Q2 2014": "0000310522-14-000159", "Q3 2014": "0000310522-14-000236",
       "Q4 2014": "0000310522-15-000082", "Q1 2015": "0000310522-15-000096", "Q2 2015": "0000310522-15-000180", "Q3 2015": "0000310522-15-000270",
       "Q4 2015": "0000310522-16-000454", "Q1 2016": "0000310522-16-000468", "Q2 2016": "0000310522-16-000570", "Q3 2016": "0000310522-16-000673",
       "Q4 2016": "0000310522-17-000097", "Q1 2017": "0000310522-17-000112", "Q2 2017": "0000310522-17-000218", "Q3 2017": "0000310522-17-000333"}
TQ = {"Q1 2014": "0000310522-14-000083", "Q2 2014": "0000310522-14-000158", "Q3 2014": "0000310522-14-000235", "Q1 2015": "0000310522-15-000095",
      "Q2 2015": "0000310522-15-000179", "Q3 2015": "0000310522-15-000269", "Q1 2016": "0000310522-16-000467", "Q2 2016": "0000310522-16-000569",
      "Q3 2016": "0000310522-16-000672", "Q1 2017": "0000310522-17-000111", "Q2 2017": "0000310522-17-000217", "Q3 2017": "0000310522-17-000332"}
FR = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TQ.items()}
LETTER = "0000310522-17-000432"
QS = list(REL)
S = {}


def add(key, acc, title, path, supports):
    S[key] = source(acc, title, path, supports)


for q in QS:                                    # in order of publication
    if q[1] == "4":
        y = int(q[3:])
        add(f"K{y}", K[y], f"Fannie Mae FY{y} 10-K", F[y], f"the {y - 2}-{y} statement of operations and EPS: the FY{y % 100:02d} history vintage; the "
            f"{q} serious delinquency rate, EPS and share count; the business and risk factor sentences")
        add(q, REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} and FY{y} results")
    else:
        add("T" + q, TQ[q], f"Fannie Mae {q} 10-Q", FQ[q], f"{q}: the serious delinquency rates")
        add(q, REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} results against the quarter before and a year earlier")
add("LETTER", LETTER, "Fannie Mae 8-K of 2017-12-21: letter agreement with Treasury; the expected charge from the tax legislation", doc(LETTER, "8-K__"),
    "the capital reserve amount from 2018, the liquidation preference, the expected one-time tax charge and draw")
PUBK = {y: SRC[S[f"K{y}"]]["published"] for y in K}
QP = {p["quarter"]: p for p in old["prints"]}
v0 = old["history_vintages"][-1]
assert v0["fy_label"] == "FY12"

# ── the price series: the 10-Ks' quarterly high and low prices against Yahoo's, over the counter ──────────────────────────────────
checked = []
for k in K:
    L = lines(F[k])
    n0 = next(i for i, x in enumerate(L) if re.match(r"First Quarter \|", x, re.I) and nums(x) and nums(x)[0] < 100)
    for j, x in enumerate([x for x in L[n0:n0 + 12] if re.match(r"(First|Second|Third|Fourth) Quarter \|", x, re.I)]):
        y, qn = k - 1 + j // 4, j % 4
        d = [t for t in TDAYS if t[:4] == str(y) and (int(t[5:7]) - 1) // 3 == qn]
        checked.append((y, qn + 1, nums(x)[0], nums(x)[1], round(max(PX[t][0] for t in d), 2), round(min(PX[t][1] for t in d), 2)))
        CHECK.setdefault(F[k], []).append(x)
off_ = sorted({c for c in checked if abs(c[2] - c[4]) > 0.011 or abs(c[3] - c[5]) > 0.011})
quarters = sorted({c[:2] for c in checked})
print("price check:", len(quarters), "quarters", quarters[0], quarters[-1], "differences:", off_)
assert len(quarters) == 20 and off_ == PRICE_DIFFS, (quarters, off_)
for y, qn, hi, lo, *_ in checked:                  # every close lies inside the 10-K's range of its quarter
    c = [PX[t][2] for t in TDAYS if t[:4] == str(y) and (int(t[5:7]) - 1) // 3 == qn - 1]
    assert lo - 0.011 <= min(c) and max(c) <= hi + 0.011, (y, qn, lo, min(c), max(c), hi)

# ── annual statements ──────────────────────────────────────────────────────────────────────────────
ANN, EPS, SH, NI = {}, {}, {}, {}
for k in K:
    f, ys = F[k], [k, k - 1, k - 2]
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 3
             and any("before federal income taxes" in z for z in lines(f)[j:j + 35]) and any("Weighted-average common shares" in z for z in lines(f)[j:j + 45]))
    g = lambda rx, n=3: row(f, rx, n, i, i + 45)
    tab = lambda r, s=1: {y: s * v + 0.0 for y, v in zip(ys, r[1][:3])}
    parts = {"Net interest income": g(r"Net interest income \|"), "Fee and other income": g(r"Fee and other income \|")}
    comp = {nm: tab(p) for nm, p in parts.items()}
    cr = [(g(r"Benefit( \(provision\))? for credit losses \|"), -1), (g(r"Foreclosed property (\(income\) expense|expense \(income\)|expense) \|"), 1)]
    adm, pre = g(r"Total administrative expenses \|"), g(r"Income( \(loss\))? before federal income taxes \|")
    # all four 10-Ks print a benefit as positive and a provision as negative
    tax = g(r"(Provision|Benefit|\(Provision\) benefit|Benefit \(provision\)) for federal income taxes \|")
    net, div = g(r"Net income( \(loss\))? attributable to Fannie Mae \|"), g(r"Dividends distributed or available for distribution to senior preferred stockholder")
    com = g(r"Net (\(loss\) income|loss|income \(loss\)) attributable to common stockholders")
    ANN[k] = dict(comp=comp, rev={y: sum(c[y] for c in comp.values()) for y in ys}, credit={y: sum(tab(r, s)[y] for r, s in cr) for y in ys},
                  admin=tab(adm), pretax=tab(pre), tax=tab(tax, -1), net=tab(net), common=tab(com),
                  rows=dict(rev=[p[0] for p in parts.values()], credit=[r[0] for r, _ in cr], admin=[adm[0]], pretax=[pre[0]], tax=[tax[0]],
                            common=[net[0], div[0], com[0]]))
    n = nums(div[0].replace("(Note 11)", ""))
    assert all(abs(net[1][j] + n[j] - com[1][j]) <= 1 for j in range(3)), (k, "net income less the dividends to Treasury is not the common stock's income")
    e = g(r"(Loss per share: Basic and Diluted|Diluted) \|")
    w = [x for x in lines(f)[i:i + 45] if re.match(r"(Weighted-average common shares outstanding: Basic and Diluted|Diluted) \|", x) and nums(x)[0] > 900][0]
    CHECK.setdefault(f, []).append(w)
    EPS[k], SH[k] = (e[0], tab(e)), (w, dict(zip(ys, nums(w))))
    assert not any(re.match(r"Extraordinary", x) for x in lines(f)[i:i + 45]), (k, "an extraordinary item needs its own reading")
assert {k: EPS[k][1][k] for k in K} == {2013: -0.25, 2014: -0.19, 2015: -0.05, 2016: 0.01}, EPS
assert ANN[2013]["credit"][2013] == -11788 and ANN[2016]["credit"][2016] == -1511 and ANN[2015]["credit"][2015] == 834
for a in K:                                        # no later 10-K moves a year's net revenues, credit costs, pre-tax income or EPS
    for b in K:
        for y in set(ANN[a]["rev"]) & set(ANN[b]["rev"]):
            for m in ("rev", "credit", "admin", "pretax", "tax", "net", "common"):
                assert ANN[a][m][y] == ANN[b][m][y], (a, b, y, m)
            assert EPS[a][1][y] == EPS[b][1][y] and SH[a][1][y] == SH[b][1][y], (a, b, y)
for y in (2011, 2012):                              # nor the FY2012 vintage's
    assert round(ANN[2013]["rev"][y] / 1000, 3) == v0["revenue_usd_b"][str(y)] and SH[2013][1][y] == v0["diluted_shares_m"][str(y)], y
assert EPS[2014][1][2012] == v0["eps_normalized"]["2012"] == 0.24

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
BIZ = {2013: "Fannie Mae is a government-sponsored enterprise (“GSE”) that was chartered by Congress in 1938. We serve an essential role in the functioning of "
             "the U.S. housing market and we are investing in improvements to the U.S. housing finance system.",
       2014: "Fannie Mae is a government-sponsored enterprise (“GSE”) that was chartered by Congress in 1938. We serve an essential role in the functioning of "
             "the U.S. housing market and are investing in improvements to the U.S. housing finance system.",
       2016: "Fannie Mae is a government-sponsored enterprise (“GSE”) chartered by Congress. We serve as a stable source of liquidity for purchases of homes and "
             "financing of multifamily rental housing, as well as for refinancing existing mortgages."}
BIZ[2015] = BIZ[2014]
RISK = ("our financial condition and results of operations depend almost entirely on conditions in a single sector of the U.S. economy, specifically, the "
        "U.S. housing market.")
LIST = "Our common stock is traded in the over-the-counter market and quoted on the OTC Bulletin Board under the ticker symbol “FNMA.”"
CLOUD16 = "including on cloud-based systems"
OIL15 = "the decline in global oil prices is negatively affecting economic conditions in some areas of the United States"
NOTE = {}
for k in K:
    text = " ".join(lines(F[k]))
    for t in (BIZ[k], LIST, RISK):
        quote(F[k], t)
    assert not re.search(r"cyclical", text, re.I), (k, "a 10-K that uses the word cyclical needs its own reading")
    n = len(re.findall(r"\bclouds?\b", text, re.I))
    assert n == (1 if k == 2016 else 0), (k, n, "a 10-K that uses the word cloud needs its own reading")
    cloud = f"the FY{k} 10-K never uses the word" if n == 0 else (
        f"the FY{k} 10-K uses the word once, on its vendors' storage of information ('{quote(F[k], CLOUD16)}'), not on its own business")
    e = re.findall(r"e-commerce|electronic commerce", text, re.I)
    assert e == ["e-commerce"] and re.search(r"Merrill Lynch in the areas of risk management, trading, debt syndication and e-commerce", text), (k, e)
    assert not re.search(r"streaming|cord-cutting", text, re.I), (k, "streaming needs its own reading")
    assert not re.search(r"\bcoal\b|natural gas|fossil|greenhouse|climate change|global warming|decarboni", text, re.I), (k, "the energy transition needs its own reading")
    o = re.findall(r"\boil\b", text, re.I)
    assert bool(o) == (k == 2015), (k, o)
    NOTE[k] = (cloud, {"ECOMMERCE": f"the FY{k} 10-K has the word only in a director's biography",
                       "STREAMING": f"the FY{k} 10-K never uses the word",
                       "ENERGY_TRANSITION": (f"the FY{k} 10-K names no oil, gas or coal" if not o else
                                             f"the FY{k} 10-K names oil only as a regional risk to borrowers ('{quote(F[k], OIL15)}')")})
DUR = v0["why"][v0["why"].index("DURABLE, risk 2:"):]


def vintage(k):
    """The ten fiscal years to k: each from the latest 10-K that reports it, else the 2008-2013 sheet's last vintage."""
    by, lab = PUBK[k], f"FY{k % 100:02d}"
    eps, rev, sh, es, rs, ss, excluded = {}, {}, {}, {}, {}, {}, {}
    for y in range(k - 9, k + 1):
        a = max((a for a in K if a <= k and y in ANN[a]["rev"]), default=None)
        s = str(y)
        if a:
            rev[s], rs[s], sh[s], ss[s] = round(ANN[a]["rev"][y] / 1000, 3), S[f"K{a}"], SH[a][1][y], S[f"K{a}"]
            eps[s], es[s] = EPS[a][1][y], S[f"K{a}"]
            if eps[s] < 0:
                more = (f" after the dividends on Treasury's senior preferred stock, on net income of {mm(ANN[a]['net'][y])}" if ANN[a]["net"][y] > 0 else "")
                excluded[s] = f"a loss ({ep(eps[s])} a diluted share{more}, source {es[s]}): no P/E, so it is excluded with its own days"
                eps.pop(s)
        else:
            rev[s], rs[s], sh[s], ss[s] = v0["revenue_usd_b"][s], v0["revenue_sources"][s], v0["diluted_shares_m"][s], v0["shares_sources"][s]
            es[s] = v0["eps_sources"][s]
            if s in v0["eps_excluded"]:
                excluded[s] = v0["eps_excluded"][s]
            else:
                eps[s] = v0["eps_normalized"][s]
    a = ANN[k]
    rv, pre, tax = a["rev"][k], a["pretax"][k], a["tax"][k]
    m = r2(pre / rv * 100)
    groups = [[nm, round(c[k] / 1000, 3), r1(pct(c[k - 1], c[k]))] for nm, c in a["comp"].items()]
    groups.sort(key=lambda g: -g[1])
    why = f"'{BIZ[k]}' '{RISK}' (FY{k} 10-K); {DUR}"
    norm_ = ("diluted EPS before extraordinary items and the cumulative effect of accounting changes, GAAP, each year from the latest 10-K that reports "
             "it on that basis; fair value losses, impairments and credit costs recur and stay in; no filing gives an EPS without one-offs, and no "
             "profitable year has listed one-offs over half its income (the AAPL FY2002 test and its mirror); from FY12 it is the net income attributable to common "
             "stockholders, after the dividends on Treasury's senior preferred stock and the undistributed earnings available to it; "
             f"FY13 is a loss on that basis although net income holds a tax benefit of {mm(-ANN[2013]['tax'][2013])}, and no filing gives an EPS without the benefit")
    used = list(dict.fromkeys([S[f"K{k}"]] + list(es.values()) + list(rs.values()) + list(ss.values())))
    last = max(int(y) for y in eps)
    return dict(published=by, sources=used, fy_label=lab, kind="DURABLE", why=why, eps_normalized=eps, eps_sources=es, eps_excluded=excluded,
                eps_first_excluded={}, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
                margin_signal_name="Pre-tax margin change", prev_fy_op_margin=m,
                prev_fy_op_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}", prev_fy_pretax_margin=m,
                prev_fy_pretax_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}",
                prev_fy_credit_cost=r2(a["credit"][k] / rv * 100), prev_fy_sales_growth=r1(pct(a["rev"][k - 1], rv)), tax_rate=round(tax / pre + 0.0, 4),
                tax_note=f"{lab} federal income tax {'benefit' if tax < 0 else 'provision'} {mm(abs(tax))} on pre-tax {mm(pre)}",
                business_line="secondary mortgage market: guarantees of mortgage-backed securities and a mortgage portfolio", groups=groups,
                groups_basis=f"{lab} net revenues by component ({lab} growth)", company="Fannie Mae (Federal National Mortgage Association)",
                exchange="OTC", symbol="FNMA", pe_window_start=None, normalization=norm_, anchor_shares_m=sh[str(last)],
                net_eps_note=f"{lab} diluted EPS {ep(EPS[k][1][k])}", rows=[EPS[k][0], SH[k][0]] + [x for r in a["rows"].values() for x in r],
                cloud_note=NOTE[k][0], theme_notes=NOTE[k][1])


V = [vintage(k) for k in K]

# ── prints ───────────────────────────────────────────────────────────────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
RT = {}
for q in QS:
    f = FR[q]
    i = [j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 6][0]
    g = lambda rx: row(f, rx, 6, i, i + 22)
    r_ = {"nii": g(r"Net interest income \|"), "fo": g(r"Fee and other income \|"), "rev": g(r"Net revenues \|"),
          "credit": g(r"Total credit-related \(?(income|expense)\)?( \(?(income|expense)\)?)? \|"),
          "admin": g(r"Administrative expenses \|"), "pretax": g(r"Income before federal income taxes \|")}
    for c in range(6):
        assert abs(r_["nii"][1][c] + r_["fo"][1][c] - r_["rev"][1][c]) <= 1, (q, c)
    col = lambda c: dict(revenue=r_["rev"][1][c], credit=-r_["credit"][1][c], admin=-r_["admin"][1][c], pretax=r_["pretax"][1][c])
    RT[q] = dict(cur=col(0), prv=col(1), ago=None if q[1] == "4" else col(4), rows={m: x[0] for m, x in r_.items()})
# a fourth-quarter release prints no year-ago quarter: it is the 'quarter before' of that year's first-quarter release (the 2008-2009 rule)
qr = QP["Q1 2013"]["rows"]
RT["Q4 2013"]["ago"] = dict(revenue=nums(qr["rev"])[1], credit=-nums(qr["credit"])[1], admin=-nums(qr["admin"])[1], pretax=nums(qr["pretax"])[1])
r0 = QP["Q4 2012"]["raw"]
assert RT["Q4 2013"]["ago"] == dict(revenue=r0["revenue_m"], credit=r0["credit_m"], admin=r0["admin_m"], pretax=r0["pretax_m"]), (RT["Q4 2013"]["ago"], r0)
for y in (2014, 2015, 2016):
    RT[f"Q4 {y}"]["ago"] = RT[f"Q1 {y}"]["prv"]
for a, b in zip(QS, QS[1:]):                      # each release prints the quarter before, and the year-ago quarter, as the release of that quarter did
    if RT[b]["prv"] != RT[a]["cur"]:
        print("restated quarter before:", a, RT[a]["cur"], "->", b, RT[b]["prv"])
for q in QS:
    b = f"{q[:3]}{int(q[3:]) - 1}"
    c = RT[b]["cur"] if b in RT else {m: QP[b]["raw"][m + "_m"] for m in ("revenue", "credit", "admin", "pretax")}
    if RT[q]["ago"] != c:
        print("restated year-ago quarter:", b, c, "->", q, RT[q]["ago"])

# the serious delinquency rate and its year-ago value: position in the row (the latest column first)
DLQ, EPSQ, SHQ = {}, {}, {}
E_RX = r"(\(?Loss\)?( earnings)? per share: basic and diluted|Basic and Diluted|Diluted) \|"
W_RX = r"(Weighted-average common shares outstanding: basic and diluted|Basic and Diluted|Diluted) \|"
for q in QS:
    y, qn = int(q[3:]), int(q[1])
    fd = F[y] if qn == 4 else FQ[q]
    x, v = row(fd, r"(Serious delinquency rate ?\(\d\)|Single-family serious delinquency rate, at end of period ?\(\d\)) \|", 2)
    DLQ[q] = (x, v[0], v[1] if qn == 4 or y == 2017 else v[{1: 5, 2: 6, 3: 6}[qn]])
    L, n = (lines(fd), (4,)) if qn == 4 else (lines(FR[q]), (2, 4))
    e = [x for x in L if re.match(E_RX, x, re.I) and len(nums(x)) in n and abs(nums(x)[0]) < 50][0]
    w = [x for x in L if re.match(W_RX, x, re.I) and len(nums(x)) in n and nums(x)[0] > 900][0]
    CHECK.setdefault(fd if qn == 4 else FR[q], []).extend([e, w])
    EPSQ[q], SHQ[q] = ((e, nums(e)[3]), (w, nums(w)[3])) if qn == 4 else ((e, nums(e)[0], nums(e)[1]), (w, nums(w)[0]))
for q in QS:                                        # every year-ago rate and EPS equals the one printed a year before
    b = f"{q[:3]}{int(q[3:]) - 1}"
    d0, e0 = (DLQ[b][1], EPSQ[b][1]) if b in DLQ else (QP[b]["delinquency"], QP[b]["eps_q"])
    assert DLQ[q][2] == d0, (q, DLQ[q], d0)
    if q[1] != "4":
        assert EPSQ[q][2] == e0, (q, EPSQ[q], e0)

_t = lambda s: "a net worth of " + s
CAP = {   # the net worth and the dividend to Treasury in the release's words, and the short form
    "Q4 2013": (["positive net worth of $9.6 billion as of December 31, 2013", "Fannie Mae will pay Treasury $7.2 billion in March 2014 as a dividend on the senior preferred stock"],
                _t("$9.6B at the end of Q4 2013, of which $7.2B is due to Treasury as a dividend")),
    "Q1 2014": (["The company reported a positive net worth of $8.1 billion as of March 31, 2014 and expects to pay $5.7 billion to Treasury in June as a dividend"],
                _t("$8.1B at the end of Q1 2014, of which $5.7B is due to Treasury as a dividend")),
    "Q2 2014": (["The company reported a positive net worth of $6.1 billion as of June 30, 2014 and expects to pay $3.7 billion to Treasury in September 2014 as a dividend"],
                _t("$6.1B at the end of Q2 2014, of which $3.7B is due to Treasury as a dividend")),
    "Q3 2014": (["The company reported a positive net worth of $6.4 billion as of September 30, 2014 resulting in a dividend obligation to Treasury of $4.0 billion"],
                _t("$6.4B at the end of Q3 2014, of which $4.0B is due to Treasury as a dividend")),
    "Q4 2014": (["The company reported a positive net worth of $3.7 billion as of December 31, 2014, resulting in a dividend obligation to Treasury of $1.9 billion"],
                _t("$3.7B at the end of Q4 2014, of which $1.9B is due to Treasury as a dividend")),
    "Q1 2015": (["The company reported a positive net worth of $3.6 billion as of March 31, 2015 resulting in a dividend obligation to Treasury of $1.8 billion"],
                _t("$3.6B at the end of Q1 2015, of which $1.8B is due to Treasury as a dividend")),
    "Q2 2015": (["The company reported a positive net worth of $6.2 billion as of June 30, 2015 resulting in a dividend obligation to Treasury of $4.4 billion"],
                _t("$6.2B at the end of Q2 2015, of which $4.4B is due to Treasury as a dividend")),
    "Q3 2015": (["The company reported a positive net worth of $4.0 billion as of September 30, 2015 resulting in a dividend obligation to Treasury of $2.2 billion"],
                _t("$4.0B at the end of Q3 2015, of which $2.2B is due to Treasury as a dividend")),
    "Q4 2015": (["The company reported a positive net worth of $4.1 billion as of December 31, 2015, resulting in a dividend obligation to Treasury of $2.9 billion"],
                _t("$4.1B at the end of Q4 2015, of which $2.9B is due to Treasury as a dividend")),
    "Q1 2016": (["The company reported a positive net worth of $2.1 billion as of March 31, 2016, which the company expects will result in its paying Treasury a $919 million "
                 "dividend in June 2016."], _t("$2.1B at the end of Q1 2016, of which $919M is due to Treasury as a dividend")),
    "Q2 2016": (["The company reported a positive net worth of $4.1 billion as of June 30, 2016.", "the company expects to pay Treasury a $2.9 billion dividend in September 2016."],
                _t("$4.1B at the end of Q2 2016, of which $2.9B is due to Treasury as a dividend")),
    "Q3 2016": (["The company reported a positive net worth of $4.2 billion as of September 30, 2016.", "the company expects to pay Treasury a $3.0 billion dividend in December 2016."],
                _t("$4.2B at the end of Q3 2016, of which $3.0B is due to Treasury as a dividend")),
    "Q4 2016": (["The company reported a positive net worth of $6.1 billion as of December 31, 2016.", "Fannie Mae expects to pay Treasury a dividend of $5.5 billion for the first "
                 "quarter of 2017"], _t("$6.1B at the end of Q4 2016, of which $5.5B is due to Treasury as a dividend")),
    "Q1 2017": (["The company reported a positive net worth of $3.4 billion as of March 31, 2017.", "the company expects to pay Treasury a $2.8 billion dividend in June 2017."],
                _t("$3.4B at the end of Q1 2017, of which $2.8B is due to Treasury as a dividend")),
    "Q2 2017": (["The company reported a positive net worth of $3.7 billion as of June 30, 2017.", "the company will pay Treasury a $3.1 billion dividend in September 2017 if the "
                 "Federal Housing Finance Agency (FHFA) declares a dividend in this amount."],
                _t("$3.7B at the end of Q2 2017, of which $3.1B goes to Treasury if the FHFA declares the dividend")),
    "Q3 2017": (["The company reported a positive net worth of $3.6 billion as of September 30, 2017.", "the company will pay Treasury a $3.0 billion dividend in December 2017 if the "
                 "Federal Housing Finance Agency (FHFA) declares a dividend in this amount."],
                _t("$3.6B at the end of Q3 2017, of which $3.0B goes to Treasury if the FHFA declares the dividend"))}
STAY = "expects to remain profitable on an annual basis for the foreseeable future"
DEF = "the company could experience a net worth deficit in a future quarter"
CUTTAX = "the current Administration proposes reducing the U.S. corporate income tax rate."
WORDS = {
    "Q4 2013": ["Fannie Mae expects to remain profitable for the foreseeable future.",
                "the company does not expect to repeat its 2013 financial results, as those results were positively affected by the release of the company’s valuation allowance "
                "against its deferred tax assets"],
    "Q1 2014": ["Fannie Mae expects to remain profitable for the foreseeable future.",
                "Net revenues included $4.1 billion in revenue from settlement agreements in the first quarter of 2014 relating to private-label mortgage-related securities sold "
                "to Fannie Mae."],
    "Q2 2014": ["due primarily to a decline in the amount of income recognized by the company from settlement agreements related to private-label mortgage-related securities sold to "
                "Fannie Mae."],
    "Q3 2014": ["Higher net revenues were driven primarily by an increase in income from settlement agreements"],
    "Q4 2014": ["the company expects its earnings in future years will be substantially lower than its earnings for 2014"],
    "Q1 2015": ["we expect to remain profitable on an annual basis for the foreseeable future"],
    "Q2 2015": [], "Q3 2015": [],
    "Q4 2015": [STAY, "certain factors, such as changes in interest rates or home prices, could result in significant volatility in our financial results from quarter to quarter and "
                      "year to year."],
    "Q1 2016": [STAY, DEF], "Q2 2016": [STAY, DEF], "Q3 2016": [STAY, DEF],
    "Q4 2016": [STAY, "it could experience a net worth deficit in a future quarter", CUTTAX],
    "Q1 2017": [STAY, DEF, CUTTAX], "Q2 2017": [STAY, DEF, CUTTAX],
    "Q3 2017": ["approximately $975 million (pre-tax) from a settlement agreement resolving legal claims relating to private-label mortgage-related securities the company purchased.",
                STAY, DEF, CUTTAX]}


def credit_words(x, x0):
    """Credit costs in words: an expense, or income where a benefit outweighs it."""
    w = lambda v: mm(v) if v >= 0 else f"an income of {mm(-v)}"
    return f"credit-related expenses (provision for credit losses plus foreclosed property expense) {w(x)} vs {w(x0)}"


prints = []
for q in QS:
    qn, fy, r_ = int(q[1]), int(q[3:]), RT[q]
    c, a, b = r_["cur"], r_["ago"], r_["prv"]
    sid = S[f"K{fy}"] if qn == 4 else S["T" + q]
    d1, d0 = DLQ[q][1], DLQ[q][2]
    raw = dict(revenue_m=c["revenue"], revenue_prior_m=a["revenue"], revenue_prev_q_m=b["revenue"], credit_m=c["credit"], credit_prior_m=a["credit"],
               admin_m=c["admin"], admin_prior_m=a["admin"], pretax_m=c["pretax"], pretax_prior_m=a["pretax"], delinquency=d1, delinquency_prior=d0)
    raw = {k: v + 0.0 for k, v in raw.items()}
    cc, cc0 = raw["credit_m"] / raw["revenue_m"] * 100, raw["credit_prior_m"] / raw["revenue_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    der = dict(sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
               credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100), pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
               expense_pct=r1(pct(raw["admin_prior_m"], raw["admin_m"])),
               expense_gap_pp=r1(pct(raw["admin_prior_m"], raw["admin_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
               delinquency_pct=r1(pct(d0, d1)))
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    assert SRC[sid]["published"] == pub, (q, "the report and the release have the same date")
    rd = dt.date.fromisoformat(pub)
    assert "before the open" in filed, (q, filed)
    for x in CAP[q][0]:
        quote(FR[q], x)
    words = [quote(FR[q], w) for w in WORDS[q]]
    e1 = EPSQ[q][1]
    prior = f"Q4 {fy - 1}"
    e0 = EPSQ[q][2] if qn != 4 else EPSQ[prior][1] if prior in EPSQ else QP[prior]["eps_q"]
    # the year-ago quarter's own sources: the first-quarter release that prints it, and the report with its EPS
    extra = [sid] + (([QP["Q1 2013"]["source"], QP["Q4 2012"]["extra_sources"][0]] if fy == 2013 else [S[f"Q1 {fy}"], S[f"K{fy - 1}"]]) if qn == 4 else [])
    prints.append(dict(
        quarter=q, fy=fy, q=qn, published=pub, source=S[q], extra_sources=extra, release=f"{rd:%b} {rd.day}",
        release_time=f"before the open on {rd:%b} {rd.day}: 8-K {filed}", period_end=f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
        raw=raw, **der, delinquency=d1, sales_b=round(raw["revenue_m"] / 1000, 3), eps_q=e1, eps_q_prior=e0, diluted_shares_m=SHQ[q][1], capital=CAP[q][1],
        sales_note=f"net revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier, {mm(raw['revenue_prev_q_m'])} the quarter before",
        credit_note=f"{credit_words(raw['credit_m'], raw['credit_prior_m'])}; conventional single-family serious delinquency rate {d1:.2f}% vs {d0:.2f}% a year earlier",
        eps_note=f"diluted EPS {ep(e1)} vs {ep(e0)}, as the {'10-K' if qn == 4 else 'release'} prints it, after the dividends on Treasury's senior preferred stock",
        shares_note=(f"diluted shares {SHQ[q][1]:,.0f}M (with the shares under Treasury's warrant); administrative expenses {mm(raw['admin_m'])} vs "
                     f"{mm(raw['admin_prior_m'])}"),
        note="; ".join(f"'{w}'" for w in words), next_print=f"Q{qn % 4 + 1} {fy + (qn == 4)} print (the quarter ends in {Q_END[qn % 4 + 1]})",
        rows=dict(**r_["rows"], delinquency=DLQ[q][0], eps=EPSQ[q][0], shares=SHQ[q][0], capital=" / ".join(CAP[q][0]))))

# ── notices, text only ─────────────────────────────────────────────────────────────────────────────
D8 = doc(LETTER, "8-K__")
pubd = lambda k: SRC[S[k]]["published"]
N1 = quote(F[2016], "As a result, our net income is not available to common stockholders.")
N2 = quote(F[2016], "no amounts are available to distribute as dividends to common or preferred stockholders (other than to Treasury as holder of the senior preferred stock).")
L1 = quote(D8, "The capital reserve amount would have decreased to zero on January 1, 2018. For dividend periods beginning January 1, 2018, the letter agreement increases the "
               "applicable capital reserve amount back up to $3 billion.")
L2 = quote(D8, "the liquidation preference on the senior preferred stock, which is currently $117.1 billion, will increase by $3 billion on December 31, 2017.")
T1 = quote(D8, "On December 20, 2017, Congress passed tax legislation that, among other things, reduces the corporate income tax rate from 35% to 21%.")
T2 = quote(D8, "This will result in an estimated one-time charge through our provision for federal income taxes of approximately $10 billion in that period.")
T3 = quote(D8, "will result in our being required to draw from Treasury under our Senior Preferred Stock Purchase Agreement with Treasury.")
notices = [dict(topic="earnings", published=pubd("K2016"), source=S["K2016"],
                text=f"on the terms of Treasury's senior preferred stock the company says '{N1}' and '{N2}' (FY2016 10-K); the $0.01 for 2016 is what its statement of "
                     "operations attributes to them"),
           dict(topic="commitment", published=pubd("LETTER"), source=S["LETTER"], text=f"a letter agreement with Treasury: '{L1}' '{L2}' (8-K of 2017-12-21)"),
           dict(topic="tax", published=pubd("LETTER"), source=S["LETTER"], text=f"'{T1}' '{T2}' The company expects that this '{T3}' (8-K of 2017-12-21)")]
assert pubd("LETTER") == "2017-12-22"

new = copy.deepcopy(old)
new["sources"] = SRC
new["history_vintages"] += V
new["prints"] += prints
new["notices"] += notices
new["price_basis_2014_2017"] = (
    "Yahoo's FNMA series is the common stock, over the counter throughout. The 10-Ks' quarterly highs and lows for 2012 to 2016 equal it in 18 of 20 quarters, and every close "
    "lies inside them. Two lows are bad ticks: 0.09 in Q1 2013 (10-K 0.26) and 0.01 on 2014-12-01 (10-K 1.43 for the quarter). Highs and lows enter only the 52-week range, "
    "which is display; every rule reads closes. No 10-K of the range prints 2017.")
# every earlier fact is unchanged
for k, v in old.items():
    if isinstance(v, list):
        assert new[k][:len(v)] == v, k
    elif k == "sources":
        assert {i: new[k][i] for i in v} == v, k
    else:
        assert new[k] == v, k
assert all(x["published"] >= START for k in ("history_vintages", "prints", "notices", "listings") for x in new[k][len(old[k]):])
out = A.out or os.path.join(REPO, "retro", "facts", "FNMA.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_fnma_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", len(SRC) - len(old["sources"]), "new sources;", sum(len(v) for v in CHECK.values()), "checklist strings")
for v in V:
    print("vintage", v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"],
          v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_credit_cost"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "credit_cost", "credit_cost_bp", "expense_gap_pp", "delinquency", "delinquency_pct",
                                                           "pretax_margin_bp", "eps_q", "eps_q_prior", "diluted_shares_m")})
for s_ in list(SRC)[len(old["sources"]):]:
    print(s_, SRC[s_]["published"], SRC[s_]["filed"], SRC[s_]["title"][:60])
