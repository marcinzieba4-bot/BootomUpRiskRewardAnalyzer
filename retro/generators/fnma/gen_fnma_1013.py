#!/usr/bin/env python3
"""Extend retro/facts/FNMA.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fnma.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Run (the downloads, CIK 310522):

    edgar.py index 310522 <dir>
    edgar.py fetch 310522 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q 8-K        # some 10-Qs are 70 MB: repeat after a cut
    edgar.py fetch 310522 <dir> --from 2010-06-28 --to 2010-06-28 --forms 25

    python3 -I retro/generators/fnma/gen_fnma_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/FNMA.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fnma_1013.json

--facts-in is the 2008-2009 sheet gen_fnma.py writes (default: retro/facts/FNMA.json, which must then hold 2008-2009 only). A year that no
2010-2013 filing reports keeps the last earlier vintage's figure and source (each year from the latest filing that reports it).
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
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/FNMA.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/FNMA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_fnma_1013.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 310522
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FNMA.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) < START, "--facts-in must hold 2008-2009 only"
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
    i = f"FN{len(SRC) + 1}"      # numbered on from the 2008-2009 sheet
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

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2009: "0000950123-10-018235", 2010: "0000950123-11-017972", 2011: "0001193125-12-087297", 2012: "0000310522-13-000065"}
F = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2009": "0000950123-10-018360", "Q1 2010": "0000950123-10-046832", "Q2 2010": "0000950123-10-073440", "Q3 2010": "0000950123-10-101777",
       "Q4 2010": "0000950123-11-018000", "Q1 2011": "0000950123-11-046667", "Q2 2011": "0000950123-11-073256", "Q3 2011": "0000950123-11-096526",
       "Q4 2011": "0001193125-12-087330", "Q1 2012": "0001193125-12-220461", "Q2 2012": "0000310522-12-000092", "Q3 2012": "0000310522-12-000143",
       "Q4 2012": "0000310522-13-000067", "Q1 2013": "0000310522-13-000078", "Q2 2013": "0000310522-13-000138", "Q3 2013": "0000310522-13-000206"}
TQ = {"Q1 2010": "0000950123-10-046823", "Q2 2010": "0000950123-10-073427", "Q3 2010": "0000950123-10-101740", "Q1 2011": "0000950123-11-046606",
      "Q2 2011": "0000950123-11-073250", "Q3 2011": "0000950123-11-096510", "Q1 2012": "0001193125-12-220406", "Q2 2012": "0000310522-12-000090",
      "Q3 2012": "0000310522-12-000141", "Q1 2013": "0000310522-13-000077", "Q2 2013": "0000310522-13-000137", "Q3 2013": "0000310522-13-000205"}
FR = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TQ.items()}
DELIST, FORM25, AMEND3 = "0001299933-10-002367", "0000950123-10-061709", "0001193125-12-359930"
QS = list(REL)
S = {}


def add(key, acc, title, path, supports):
    S[key] = source(acc, title, path, supports)


for q in QS:                                    # in order of publication
    if q[1] == "4":
        y = int(q[3:])
        add(f"K{y}", K[y], f"Fannie Mae FY{y} 10-K", F[y], f"the {y - 2}-{y} statement of operations and EPS: the FY{y % 100:02d} history vintage; the "
            f"{q} serious delinquency rate and share count; the business and risk factor sentences")
        add(q, REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} and FY{y} results")
    else:
        add("T" + q, TQ[q], f"Fannie Mae {q} 10-Q", FQ[q], f"{q}: the serious delinquency rates")
        add(q, REL[q], f"Fannie Mae {q} news release (8-K exhibit 99.1)", FR[q], f"{q} results against the quarter before and a year earlier")
    if q == "Q1 2010":
        add("DELIST", DELIST, "Fannie Mae 8-K (Item 3.01) of 2010-06-16: intention to delist", doc(DELIST, "EX-99.1__"),
            "the directive to delist from the NYSE; the over-the-counter market expected")
        add("FORM25", FORM25, "Fannie Mae Form 25 of 2010-06-28: removal from listing on the NYSE", doc(FORM25, "25__"),
            "the withdrawal of the listing, effective ten days after the filing")
    if q == "Q2 2012":
        add("AMEND3", AMEND3, "Fannie Mae 8-K of 2012-08-17: third amendment of the senior preferred stock purchase agreement", doc(AMEND3, "8-K__"),
            "the dividend on Treasury's senior preferred stock from 2013")
PUBK = {y: SRC[S[f"K{y}"]]["published"] for y in K}
Q109 = next(p for p in old["prints"] if p["quarter"] == "Q1 2009")
QP = {p["quarter"]: p for p in old["prints"]}

# ── the price series: the 10-Ks' quarterly high and low prices against Yahoo's, on the NYSE and over the counter ──────────────────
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
assert len(quarters) == 20 and off_ == [(2010, 3, 0.42, 0.19, 0.45, 0.02)], (quarters, off_)

# ── annual statements ──────────────────────────────────────────────────────────────────────────────
ANN, EPS, SH, EPS5 = {}, {}, {}, {}
for k in K:
    f, ys = F[k], [k, k - 1, k - 2]
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 3
             and any("before federal income taxes" in z for z in lines(f)[j:j + 35]) and any("Weighted-average common shares" in z for z in lines(f)[j:j + 45]))
    g = lambda rx, n=3: row(f, rx, n, i, i + 45)
    tab = lambda r, s=1: {y: s * v + 0.0 for y, v in zip(ys, r[1][-3:] if "imputed" in r[0] else r[1][:3])}
    has = lambda rx: any(re.match(rx, x) for x in lines(f)[i:i + 45])
    parts = {"Net interest income": g(r"Net interest income \|")}
    if has(r"Guaranty fee income"):
        parts["Guaranty fee income"] = g(r"Guaranty fee income")
    if has(r"Trust management income \|"):
        parts["Trust management income"] = g(r"Trust management income \|")
    parts["Fee and other income"] = g(r"Fee and other income \|")
    comp = {nm: tab(p) for nm, p in parts.items()}
    cr = []                                       # the lines of credit-related expenses, as expenses
    for rx, s in ((r"Provision for credit losses \|", 1), (r"Benefit \(provision\) for credit losses \|", -1), (r"Provision for loan losses \|", -1),
                  (r"Provision for guaranty losses \|", 1), (r"Foreclosed property (\(income\) )?expense \|", 1)):
        if has(rx):
            cr.append((g(rx), s))
    adm, pre = g(r"Total administrative expenses \|"), g(r"(Loss|Income \(loss\)) before federal income taxes")
    tax = g(r"(Provision|Benefit)( \(benefit\))? for federal income taxes \|")
    # FY2009 to FY2011 print the benefit as a negative provision, FY2012 as a positive benefit
    ts = -1 if k == 2012 else 1
    ANN[k] = dict(comp=comp, rev={y: sum(c[y] for c in comp.values()) for y in ys}, credit={y: sum(tab(r, s)[y] for r, s in cr) for y in ys},
                  admin=tab(adm), pretax=tab(pre), tax=tab(tax, ts),
                  rows=dict(rev=[p[0] for p in parts.values()], credit=[r[0] for r, _ in cr], admin=[adm[0]], pretax=[pre[0]], tax=[tax[0]]))
    e = g(r"(Loss per share ?— ?Basic and Diluted|Diluted) \|")
    w = [x for x in lines(f)[i:i + 45] if re.match(r"(Weighted-average common shares outstanding ?— ?Basic and Diluted|Diluted) \|", x) and nums(x)[0] > 900][0]
    CHECK.setdefault(f, []).append(w)
    EPS[k], SH[k] = (e[0], tab(e)), (w, dict(zip(ys, nums(w))))
    ext = [x for x in lines(f)[i:i + 45] if x.startswith("Extraordinary losses")]
    assert all(nums(x)[0] == 0 for x in ext), (k, "an extraordinary item in the vintage's own year needs the before-extraordinary EPS")
assert ANN[2009]["credit"] == {2009: 73536, 2008: 29809, 2007: 5012}, ANN[2009]["credit"]
assert ANN[2010]["credit"][2010] == 26614 and ANN[2011]["credit"][2011] == 27498 and ANN[2012]["credit"][2012] == -1106
for a in K:                                        # no later 10-K moves a year's net revenues, credit costs, pre-tax income or EPS
    for b in K:
        for y in set(ANN[a]["rev"]) & set(ANN[b]["rev"]):
            for m in ("rev", "credit", "admin", "pretax", "tax"):
                assert ANN[a][m][y] == ANN[b][m][y], (a, b, y, m)
            assert EPS[a][1][y] == EPS[b][1][y] and SH[a][1][y] == SH[b][1][y], (a, b, y)

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
BIZ = {2009: "Fannie Mae is a government-sponsored enterprise that was chartered by Congress in 1938 to support liquidity, stability and affordability in "
             "the secondary mortgage market, where existing mortgage-related assets are purchased and sold.",
       2011: "Fannie Mae is a government-sponsored enterprise (“GSE”) that was chartered by Congress in 1938. Our public mission is to support liquidity "
             "and stability in the secondary mortgage market, where existing mortgage-related assets are purchased and sold, and increase the supply "
             "of affordable housing."}
BIZ[2010], BIZ[2012] = BIZ[2009], BIZ[2011]
RISK = {2009: "our financial condition and earnings depend almost entirely on conditions in a single sector of the U.S. economy, specifically, the "
              "U.S. housing market.",
        2011: "our financial condition and results of operations depend almost entirely on conditions in a single sector of the U.S. economy, "
              "specifically, the U.S. housing market."}
RISK[2010], RISK[2012] = RISK[2009], RISK[2011]
LIST = {2009: "Our common stock is listed on the New York Stock Exchange (“NYSE”) and traded under the symbol “FNM.”",
        2010: "Our common stock is traded in the over-the-counter market and quoted on the OTC Bulletin Board under the ticker symbol “FNMA.”"}
LIST[2011] = LIST[2012] = LIST[2010]
for k in K:
    text = " ".join(lines(F[k]))
    for t in (BIZ, LIST):
        quote(F[k], t[k])
    if k != 2011:                                  # the FY2011 10-K's page break cuts the sentence before the quoted words, not in them
        quote(F[k], RISK[k])
    else:
        quote(F[k], RISK[k].replace("our financial", "financial", 1))
        RISK[k] = RISK[k].replace("our financial", "financial", 1)
    assert not re.search(r"cyclical", text, re.I), (k, "a 10-K that uses the word cyclical needs its own reading")
    assert not re.search(r"\bclouds?\b", text, re.I), (k, "a 10-K that uses the word cloud needs its own reading")
DUR = ("DURABLE, risk 2: the 10-K ties results to the housing market and the economy and does not call the business cyclical (the word is not in it), "
       "a cycle in the \"why\", not the 10-K's own label (the JPM, WFC, C and SCHW reading); no theme in taxonomy_eras.json is live for a mortgage "
       "guarantor on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")
NT11 = ("such amounts are not available to common stockholders under the amended terms of the senior preferred stock purchase agreement")


def vintage(k):
    """The ten fiscal years to k: each from the latest 10-K that reports it, else the 2008-2009 sheet's last vintage."""
    by, lab, v0 = PUBK[k], f"FY{k % 100:02d}", old["history_vintages"][-1]
    allv = old["history_vintages"]
    eps, rev, sh, es, rs, ss, excluded = {}, {}, {}, {}, {}, {}, {}
    for y in range(k - 9, k + 1):
        a = max((a for a in K if a <= k and y in ANN[a]["rev"]), default=None)
        s = str(y)
        ov = next((v for v in reversed(allv) if s in v["revenue_usd_b"]), v0)
        if a:
            rev[s], rs[s], sh[s], ss[s] = round(ANN[a]["rev"][y] / 1000, 3), S[f"K{a}"], SH[a][1][y], S[f"K{a}"]
        else:
            rev[s], rs[s], sh[s], ss[s] = ov["revenue_usd_b"][s], ov["revenue_sources"][s], ov["diluted_shares_m"][s], ov["shares_sources"][s]
        if y >= 2009:
            eps[s], es[s] = EPS[a][1][y], S[f"K{a}"]
            if eps[s] < 0:
                excluded[s] = f"a loss ({ep(eps[s])} a diluted share, source {es[s]}): no P/E, so it is excluded with its own days"
                eps.pop(s)
        elif s in v0["eps_excluded"]:           # 2007 and 2008: the last filing with a figure before extraordinary items
            excluded[s], es[s] = v0["eps_excluded"][s], v0["eps_sources"][s]
        else:
            eps[s], es[s] = ov["eps_normalized"][s], ov["eps_sources"][s]
    a = ANN[k]
    rv, pre, tax = a["rev"][k], a["pretax"][k], a["tax"][k]
    m = r2(pre / rv * 100)
    groups = [[nm, round(c[k] / 1000, 3), r1(pct(c[k - 1], c[k])) if c[k - 1] > 0 else None] for nm, c in a["comp"].items()]
    groups.sort(key=lambda g: -g[1])
    why = f"'{BIZ[k]}' '{RISK[k]}' (FY{k} 10-K); {DUR}"
    norm_ = ("diluted EPS before extraordinary items and the cumulative effect of accounting changes, GAAP, each year from the latest 10-K that reports "
             "it on that basis; fair value losses, impairments and credit costs recur and stay in; no filing gives an EPS without one-offs, and no "
             "profitable year has listed one-offs over half its income (the AAPL FY2002 test and its mirror)")
    if "2001" in eps:
        norm_ += v0["normalization"][v0["normalization"].index("; 2001 is as first filed"):]
    if k == 2012:
        norm_ += ("; FY12 is the net income attributable to common stockholders, after the dividends on Treasury's senior preferred stock and the "
                  "undistributed earnings available to it; the FY2012 10-K keeps the valuation allowance on deferred tax assets in full")
    used = list(dict.fromkeys([S[f"K{k}"]] + list(es.values()) + list(rs.values()) + list(ss.values()) + (["FN3"] if "2001" in eps else [])))
    last = max(int(y) for y in eps)
    out = dict(published=by, sources=used, fy_label=lab, kind="DURABLE", why=why, eps_normalized=eps, eps_sources=es, eps_excluded=excluded,
               eps_first_excluded={}, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
               margin_signal_name="Pre-tax margin change", prev_fy_op_margin=m,
               prev_fy_op_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}", prev_fy_pretax_margin=m,
               prev_fy_pretax_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}",
               prev_fy_credit_cost=r2(a["credit"][k] / rv * 100), prev_fy_sales_growth=r1(pct(a["rev"][k - 1], rv)), tax_rate=round(tax / pre + 0.0, 4),
               tax_note=f"{lab} federal income tax {'benefit' if tax < 0 else 'provision'} {mm(abs(tax))} on pre-tax {mm(pre)}",
               business_line="secondary mortgage market: guarantees of mortgage-backed securities and a mortgage portfolio", groups=groups,
               groups_basis=f"{lab} net revenues by component ({lab} growth)", company="Fannie Mae (Federal National Mortgage Association)",
               exchange="NYSE" if k == 2009 else "OTC", symbol="FNM" if k == 2009 else "FNMA", pe_window_start=None, normalization=norm_,
               anchor_shares_m=sh[str(last)], net_eps_note=f"{lab} diluted EPS {ep(EPS[k][1][k])}",
               rows=[EPS[k][0], SH[k][0]] + [x for r in a["rows"].values() for x in r])
    if k >= 2011:                                 # the vintages in force from 2012-10-30
        out["cloud_note"] = f"the FY{k} 10-K never uses the word"
    return out


assert old["sources"]["FN3"]["title"].startswith("Fannie Mae 8-K (Item 4.02) of 2004-12-22")
V = [vintage(k) for k in K]

# ── prints ───────────────────────────────────────────────────────────────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
RT = {}
for q in QS:
    f = FR[q]
    if q == "Q3 2012":                            # this release has no summary table in text: the statement of operations' three-month columns
        i = [j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 4][0]
        g = lambda rx: row(f, rx, 4, i, i + 25)
        r_ = {"nii": g(r"Net interest income \|"), "prov": g(r"Provision for credit losses \|"), "fo": g(r"Fee and other income \|"),
              "admin": g(r"Total administrative expenses \|"), "fcl": g(r"Foreclosed property \(income\) expense \|"),
              "pretax": g(r"Income \(loss\) before federal income taxes \|")}
        c = lambda m, j: r_[m][1][j]
        t = {j: dict(revenue=c("nii", j) + c("fo", j), credit=-c("prov", j) + c("fcl", j), admin=c("admin", j), pretax=c("pretax", j)) for j in (0, 1)}
        prv = RT["Q2 2012"]["cur"]
        RT[q] = dict(cur=t[0], ago=t[1], prv=prv, rows={m: x[0] for m, x in r_.items()})
        continue
    i = [j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 6][0]
    g = lambda rx: row(f, rx, 6, i, i + 22)
    r_ = {"nii": g(r"Net interest income \|")}
    for m, rx in (("gf", r"Guaranty fee income \|"), ("tm", r"Trust management income \|")):
        if any(re.match(rx, x) for x in lines(f)[i:i + 22]):
            r_[m] = g(rx)
    r_.update(fo=g(r"Fee and other income( ?\(\d\))* \|"), rev=g(r"Net revenues \|"),
              credit=g(r"(Credit-related expenses( ?\(\d\))*|Total credit-related (expenses|income)( \(expenses?\))?) \|"), admin=g(r"Administrative expenses \|"),
              pretax=g(r"(Income \(loss\)|Loss|Income) before federal income taxes"))
    for c in range(6):
        assert abs(sum(r_[m][1][c] for m in ("nii", "gf", "tm", "fo") if m in r_) - r_["rev"][1][c]) <= 1, (q, c)
    col = lambda c: dict(revenue=r_["rev"][1][c], credit=-r_["credit"][1][c], admin=-r_["admin"][1][c], pretax=r_["pretax"][1][c])
    RT[q] = dict(cur=col(0), prv=col(1), ago=None if q[1] == "4" else col(4), rows={m: x[0] for m, x in r_.items()})
# a fourth-quarter release prints no year-ago quarter: it is the 'quarter before' of that year's first-quarter release (the 2008-2009 rule)
qr = Q109["rows"]
RT["Q4 2009"]["ago"] = dict(revenue=nums(qr["rev"])[1], credit=-nums(qr["credit"])[-5] if len(nums(qr["credit"])) == 7 else -nums(qr["credit"])[1],
                            admin=-nums(qr["admin"])[1], pretax=nums(qr["pretax"])[1])
assert RT["Q4 2009"]["ago"] == dict(revenue=5636, credit=11976, admin=554, pretax=-24805), RT["Q4 2009"]["ago"]
for y in (2010, 2011, 2012):
    RT[f"Q4 {y}"]["ago"] = RT[f"Q1 {y}"]["prv"]
for a, b in zip(QS, QS[1:]):                      # each release prints the quarter before as the release before it did
    if RT[b]["prv"] != RT[a]["cur"]:
        print("restated quarter before:", a, RT[a]["cur"], "->", b, RT[b]["prv"])

# the serious delinquency rate and its year-ago value: position in the row "Serious delinquency rate" (the latest column first)
DLQ, EPSQ, SHQ = {}, {}, {}
for q in QS:
    y, qn = int(q[3:]), int(q[1])
    fd = F[y] if qn == 4 else FQ[q]
    x, v = row(fd, r"Serious delinquency rate ?\(\d\) \|", 3)
    DLQ[q] = (x, v[0], v[1] if q == "Q4 2012" else v[{1: 5, 2: 6, 3: 6, 4: 5}[qn]])
    if qn == 4:                                     # the 10-K's quarterly table
        L = lines(fd)
        e = [x for x in L if re.match(r"(Loss per share ?— ?Basic and Diluted|Diluted) \|", x) and len(nums(x)) == 4 and abs(nums(x)[0]) < 50][0]
        w = [x for x in L if re.match(r"(Weighted-average common shares outstanding ?— ?Basic and Diluted|Diluted) \|", x) and len(nums(x)) == 4
             and nums(x)[0] > 900][0]
        CHECK.setdefault(fd, []).extend([e, w])
        EPSQ[q], SHQ[q] = (e, nums(e)[3]), (w, nums(w)[3])
    else:
        L = lines(FR[q])
        e = [x for x in L if re.match(r"(Loss per share ?— ?Basic and Diluted|Diluted) \|", x) and len(nums(x)) in (2, 4) and abs(nums(x)[0]) < 50][0]
        w = [x for x in L if re.match(r"(Weighted-average common shares outstanding ?— ?Basic and Diluted|Diluted) \|", x) and len(nums(x)) in (2, 4)
             and nums(x)[0] > 900][0]
        CHECK.setdefault(FR[q], []).extend([e, w])
        EPSQ[q], SHQ[q] = (e, nums(e)[0], nums(e)[1]), (w, nums(w)[0])
for q in QS:                                        # every year-ago rate and EPS equals the one printed a year before
    b = f"{q[:3]}{int(q[3:]) - 1}"
    d0, e0 = (DLQ[b][1], EPSQ[b][1]) if b in DLQ else (QP[b]["delinquency"], QP[b]["eps_q"])
    assert DLQ[q][2] == d0, (q, DLQ[q], d0)
    if q[1] != "4":
        assert EPSQ[q][2] == e0, (q, EPSQ[q], e0)

CAP = {   # net worth in the release's words (or its balance sheet's total equity) and the short form
    "Q4 2009": ("resulted in a net worth deficit of $15.3 billion as of December 31, 2009", "a net worth deficit of $15.3B at the end of Q4 2009"),
    "Q1 2010": ("resulted in a net worth deficit of $8.4 billion as of March 31, 2010", "a net worth deficit of $8.4B at the end of Q1 2010"),
    "Q2 2010": ("has requested $1.5 billion of funds from Treasury on the company’s behalf under the terms of the senior preferred stock purchase agreement "
                "between Fannie Mae and Treasury to eliminate the company’s net worth deficit as of June 30, 2010.",
                "$1.5B requested from Treasury for the net worth deficit at the end of Q2 2010"),
    "Q3 2010": ("the company’s net worth deficit of $2.4 billion as of September 30, 2010", "a net worth deficit of $2.4B at the end of Q3 2010"),
    "Q4 2010": ("the company’s net worth deficit of $2.5 billion as of December 31, 2010", "a net worth deficit of $2.5B at the end of Q4 2010"),
    "Q1 2011": ("As of March 31, 2011, the company’s net worth deficit was $8.4 billion.", "a net worth deficit of $8.4B at the end of Q1 2011"),
    "Q2 2011": ("The company’s net worth deficit of $5.1 billion as of June 30, 2011", "a net worth deficit of $5.1B at the end of Q2 2011"),
    "Q3 2011": ("The company’s net worth deficit of $7.8 billion as of September 30, 2011", "a net worth deficit of $7.8B at the end of Q3 2011"),
    "Q4 2011": ("The company’s net worth deficit of $4.6 billion as of December 31, 2011", "a net worth deficit of $4.6B at the end of Q4 2011"),
    "Q1 2012": ("Fannie Mae’s net worth of $268 million as of March 31, 2012", "a net worth of $268M at the end of Q1 2012"),
    "Q2 2012": ("Fannie Mae’s net worth of $2.8 billion as of June 30, 2012", "a net worth of $2.8B at the end of Q2 2012"),
    "Q3 2012": ("Total equity (deficit) | 2,412 |", "total equity $2,412M at the end of Q3 2012"),
    "Q4 2012": ("the company’s net worth of $7.2 billion at December 31, 2012", "a net worth of $7.2B at the end of Q4 2012"),
    "Q1 2013": ("Based on net worth of $62.4 billion at March 31, 2013, the company’s dividend obligation to Treasury will be $59.4 billion by June 30, 2013.",
                "a net worth of $62.4B at the end of Q1 2013, of which $59.4B is due to Treasury as a dividend"),
    "Q2 2013": ("Fannie Mae reported a positive net worth of $13.2 billion as of June 30, 2013 and will pay $10.2 billion to taxpayers as a dividend on the "
                "senior preferred stock.", "a net worth of $13.2B at the end of Q2 2013, of which $10.2B is due to Treasury as a dividend"),
    "Q3 2013": ("Fannie Mae reported a positive net worth of $11.6 billion as of September 30, 2013 and will pay $8.6 billion to taxpayers as a dividend on "
                "the senior preferred stock.", "a net worth of $11.6B at the end of Q3 2013, of which $8.6B is due to Treasury as a dividend")}
WORDS = {
    "Q4 2009": ["we expect that our credit-related expenses will remain high in the near term"],
    "Q1 2010": ["a $3.3 billion reduction in our deficit related to the adoption of new accounting standards",
                "we now recognize both contractual guaranty fees and the amortization of deferred cash fees received after December 31, 2009 through interest "
                "income"],
    "Q2 2010": ["The company expects that its credit-related expenses will remain high in 2010."],
    "Q3 2010": ["The company expects serious delinquency rates may be affected in the future by home price changes"],
    "Q4 2010": ["expects that defaults on these loans and the resulting charge-offs will occur over a period of years"],
    "Q1 2011": ["The company expects that future defaults on its legacy book and the resulting charge-offs will occur over a period of years."],
    "Q2 2011": ["Fannie Mae expects its credit-related expenses to remain elevated in 2011 due to these factors."],
    "Q3 2011": ["The company expects that future defaults on loans in its legacy book and the resulting charge-offs will occur over a period of years."],
    "Q4 2011": ["The company expects its loss reserves will remain significantly elevated relative to historical levels for an extended period"],
    "Q1 2012": ["the company will not request a draw from Treasury for the quarter under the senior preferred stock purchase agreement"],
    "Q2 2012": ["our results for the second half of 2012 may not be as strong as the first half"],
    "Q3 2012": ["Beginning in 2013, the required senior preferred stock dividends each quarter will equal the amount, if any, by which the company’s net worth "
                "as of the end of the preceding quarter exceeds an applicable capital reserve amount."],
    "Q4 2012": ["Fannie Mae determined that the valuation allowance on the company’s deferred tax assets was still appropriate as of December 31, 2012.",
                "the company expects to remain profitable for the foreseeable future"],
    "Q1 2013": ["The release of the valuation allowance resulted in the recognition of $50.6 billion as a benefit for federal income taxes."],
    "Q2 2013": ["Fannie Mae expects to remain profitable for the foreseeable future."],
    "Q3 2013": ["Fannie Mae expects to remain profitable for the foreseeable future."]}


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
    when = "before the open" if "before the open" in filed or "after the close" in filed else "during the session"
    quote(FR[q], CAP[q][0])
    words = [quote(FR[q], w) for w in WORDS[q]]
    e1 = EPSQ[q][1]
    prior = f"Q4 {fy - 1}"
    e0 = EPSQ[q][2] if qn != 4 else EPSQ[prior][1] if prior in EPSQ else QP[prior]["eps_q"]
    # the year-ago quarter's own sources: the first-quarter release that prints it, and the report with its EPS
    extra = [sid] + ({2009: [Q109["source"], QP["Q4 2008"]["source"]]}.get(fy, [S.get(f"Q1 {fy}"), S.get(f"K{fy - 1}")]) if qn == 4 else [])
    extra += [S["Q2 2012"]] if q == "Q3 2012" else []
    basis = ("; the two quarters are on different bases: from January 1, 2010 the guaranty fees of consolidated trusts are in interest income (new accounting "
             "standards), before it in guaranty fee income" if fy == 2010 else "")
    prints.append(dict(
        quarter=q, fy=fy, q=qn, published=pub, source=S[q], extra_sources=extra, release=f"{rd:%b} {rd.day}",
        release_time=f"{when} on {rd:%b} {rd.day}: 8-K {filed}", period_end=f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
        raw=raw, **der, delinquency=d1, sales_b=round(raw["revenue_m"] / 1000, 3), eps_q=e1, eps_q_prior=e0, diluted_shares_m=SHQ[q][1], capital=CAP[q][1],
        sales_note=f"net revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier, {mm(raw['revenue_prev_q_m'])} the quarter before" + basis,
        credit_note=f"{credit_words(raw['credit_m'], raw['credit_prior_m'])}; conventional single-family serious delinquency rate {d1:.2f}% vs {d0:.2f}% a year earlier",
        eps_note=f"diluted EPS {ep(e1)} vs {ep(e0)}, as the {'10-K' if qn == 4 else 'release'} prints it",
        shares_note=(f"diluted shares {SHQ[q][1]:,.0f}M (with the shares under Treasury's warrant); administrative expenses {mm(raw['admin_m'])} vs "
                     f"{mm(raw['admin_prior_m'])}"),
        note="; ".join(f"'{w}'" for w in words), next_print=f"Q{qn % 4 + 1} {fy + (qn == 4)} print (the quarter ends in {Q_END[qn % 4 + 1]})",
        rows=dict(**r_["rows"], delinquency=DLQ[q][0], eps=EPSQ[q][0], shares=SHQ[q][0], capital=CAP[q][0])))

# ── the listing: the NYSE to 2010-07-07, over the counter from 2010-07-08; the new symbol from the first filing that states it ────────
D8, R16, F25 = doc(DELIST, "8-K__"), doc(DELIST, "EX-99.1__"), doc(FORM25, "25__")
L1 = quote(D8, "we notified the NYSE and the Chicago Stock Exchange (the \"CSE\") that we intend to withdraw our common and preferred stock from listing")
L2 = quote(D8, "will be effective 10 days after we file the Form 25")
L3 = quote(R16, "will be traded in the over-the-counter market and quoted on the OTC Bulletin Board (OTCBB), a centralized electronic quotation service for "
                "over-the-counter securities, under a ticker symbol that has yet to be assigned")
quote(F25, "NOTIFICATION OF REMOVAL FROM LISTING AND/OR")
L4 = quote(FQ["Q2 2010"], "The last trading day for our listed securities on these exchanges was July 7, 2010, and since July 8, 2010, these securities have been "
                          "quoted on the over-the-counter market.")
quote(FR["Q1 2010"], "(FNM/NYSE)")
quote(FR["Q2 2010"], "(FNMA/OTC)")
pubd = lambda k: SRC[S[k]]["published"]
listings = [dict(published=pubd("FORM25"), effective="2010-07-08", exchange="OTC", symbol="new symbol not in a filing to date", source=S["FORM25"],
                 note=f"Form 25 of 2010-06-28, '{L2}' (8-K of 2010-06-16)", extra_sources=[S["DELIST"]]),
            dict(published=pubd("Q2 2010"), effective=pubd("Q2 2010"), exchange="OTC", symbol="FNMA", source=S["Q2 2010"],
                 note="'(FNMA/OTC)' in the Q2 2010 release", extra_sources=[])]

# ── notices, text only ─────────────────────────────────────────────────────────────────────────────
A8 = doc(AMEND3, "8-K__")
A1 = quote(A8, "For each dividend period from January 1, 2013 through and including December 31, 2017, the dividend amount will be the amount, if any, by which our "
               "net worth as of the end of the immediately preceding fiscal quarter exceeds an applicable capital reserve amount.")
A2 = quote(A8, "For each dividend period thereafter, the dividend amount will be the amount of our net worth, if any, as of the end of the immediately preceding "
               "fiscal quarter.")
quote(F[2012], NT11)
notices = [dict(topic="listing", published=pubd("DELIST"), source=S["DELIST"], text=f"'{L1}'; the stock '{L3}' (8-K of 2010-06-16)"),
           dict(topic="listing", published=pubd("TQ2 2010"), source=S["TQ2 2010"], text=f"'{L4}' (Q2 2010 10-Q)"),
           dict(topic="commitment", published=pubd("AMEND3"), source=S["AMEND3"], text=f"the senior preferred stock's dividend changes: '{A1}' '{A2}' (8-K of 2012-08-17)"),
           dict(topic="earnings", published=pubd("K2012"), source=S["K2012"],
                text=f"of the $0.24 attributable to common stockholders for 2012 the company says '{NT11}' (FY2012 10-K)")]
# no common dividend in the period: the 8-K of 2008-09-11 stands (none), and each 10-K's price table says so
for k in K:
    assert re.search(r"No dividends were declared on shares of our common stock|dividend", " ".join(lines(F[k])), re.I), k

new = copy.deepcopy(old)
new["sources"] = SRC
new["history_vintages"] += V
new["prints"] += prints
new["notices"] += notices
new["listings"] += listings
new["price_basis_2010_2013"] = (
    "Yahoo's FNMA series is the common stock, on the NYSE (FNM) to 2010-07-07 and over the counter from 2010-07-08, one series without a break. The 10-Ks' quarterly "
    "highs and lows for 2008 to 2012 equal it in 19 of 20 quarters. In Q3 2010 they print 0.42 and 0.19 against its 0.45 (2010-07-28) and 0.02 (2010-07-08, the first day "
    "over the counter). Highs and lows enter only the 52-week range, which is display; every rule reads closes.")
new["_doc"] = old["_doc"]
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
with open(A.checklist or os.path.join(SP, "checklist_fnma_1013.json"), "w", encoding="utf-8") as fh:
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
