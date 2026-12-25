#!/usr/bin/env python3
"""Extend retro/facts/FNMA.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fnma_1417.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Run (the downloads, CIK 310522):

    edgar.py index 310522 <dir>
    edgar.py fetch 310522 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/fnma/gen_fnma_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/FNMA.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fnma_1821.json

--facts-in is the 2008-2017 sheet gen_fnma_1417.py writes (default: retro/facts/FNMA.json, which must then hold 2008-2017 only). A year that no
2018-2021 filing reports keeps the last earlier vintage's figure and source (each year from the latest filing that reports it).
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
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/FNMA.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/FNMA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_fnma_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 310522
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FNMA.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) < START, "--facts-in must hold 2008-2017 only"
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


def cells(x):
    """A row's cells after its label by position: a number, or None ('NM', a percentage, a blank)."""
    out = []
    for c in x.split("|")[1:]:
        v = nums("|" + c) if "%" not in c else []
        out.append(v[0] if len(v) == 1 else None)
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
    i = f"FN{len(SRC) + 1}"      # numbered on from the 2008-2017 sheet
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
K = {2017: "0000310522-18-000107", 2018: "0000310522-19-000116", 2019: "0000310522-20-000121", 2020: "0000310522-21-000156"}
F = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2017": "0000310522-18-000108", "Q1 2018": "0000310522-18-000118", "Q2 2018": "0000310522-18-000237", "Q3 2018": "0000310522-18-000364",
       "Q4 2018": "0000310522-19-000117", "Q1 2019": "0000310522-19-000137", "Q2 2019": "0000310522-19-000255", "Q3 2019": "0000310522-19-000386",
       "Q4 2019": "0000310522-20-000122", "Q1 2020": "0000310522-20-000139", "Q2 2020": "0000310522-20-000279", "Q3 2020": "0000310522-20-000419",
       "Q4 2020": "0000310522-21-000158", "Q1 2021": "0000310522-21-000193", "Q2 2021": "0000310522-21-000389", "Q3 2021": "0000310522-21-000558"}
TQ = {"Q1 2018": "0000310522-18-000117", "Q2 2018": "0000310522-18-000236", "Q3 2018": "0000310522-18-000363", "Q1 2019": "0000310522-19-000136",
      "Q2 2019": "0000310522-19-000254", "Q3 2019": "0000310522-19-000385", "Q1 2020": "0000310522-20-000138", "Q2 2020": "0000310522-20-000278",
      "Q3 2020": "0000310522-20-000418", "Q1 2021": "0000310522-21-000192", "Q2 2021": "0000310522-21-000387", "Q3 2021": "0000310522-21-000557"}
FR = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TQ.items()}
LETTERS = {"LET19": "0000310522-19-000374", "LET21": "0000310522-21-000004", "LET21B": "0000310522-21-000543"}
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
    if q == "Q2 2019":
        add("LET19", LETTERS["LET19"], "Fannie Mae 8-K of 2019-10-01: letter agreement with Treasury", doc(LETTERS["LET19"], "8-K__"),
            "the capital reserve amount of $25 billion and the liquidation preference that rises with net worth")
    if q == "Q3 2020":
        add("LET21", LETTERS["LET21"], "Fannie Mae 8-K of 2021-01-20: letter agreement with Treasury", doc(LETTERS["LET21"], "8-K__"),
            "the capital reserve amount at the capital rule's requirements, the dividend after it, the liquidation preference")
    if q == "Q2 2021":
        add("LET21B", LETTERS["LET21B"], "Fannie Mae 8-K of 2021-09-20: letter agreement with Treasury", doc(LETTERS["LET21B"], "8-K__"),
            "the suspension of four business restrictions")
PUBK = {y: SRC[S[f"K{y}"]]["published"] for y in K}
QP = {p["quarter"]: p for p in old["prints"]}
v0 = old["history_vintages"][-1]
assert v0["fy_label"] == "FY16"

# ── the price series: the FY2017 10-K's quarterly high and low prices (2016 and 2017) against Yahoo's; no later 10-K prints a table ──
checked = []
L = lines(F[2017])
n0 = next(i for i, x in enumerate(L) if re.match(r"First Quarter \|", x) and nums(x) and nums(x)[0] < 100)
for j, x in enumerate([x for x in L[n0:n0 + 12] if re.match(r"(First|Second|Third|Fourth) Quarter \|", x)]):
    y, qn = 2016 + j // 4, j % 4
    d = [t for t in TDAYS if t[:4] == str(y) and (int(t[5:7]) - 1) // 3 == qn]
    checked.append((y, qn + 1, nums(x)[0], nums(x)[1], round(max(PX[t][0] for t in d), 2), round(min(PX[t][1] for t in d), 2)))
    CHECK.setdefault(F[2017], []).append(x)
print("price check:", len(checked), "quarters", [c for c in checked if abs(c[2] - c[4]) > 0.011 or abs(c[3] - c[5]) > 0.011])
assert len(checked) == 8 and all(abs(c[2] - c[4]) <= 0.011 and abs(c[3] - c[5]) <= 0.011 for c in checked), checked
for k in (2018, 2019, 2020):
    assert not any(re.match(r"First Quarter \|", x) and nums(x) and nums(x)[0] < 100 for x in lines(F[k])), k

# ── annual statements ──────────────────────────────────────────────────────────────────────────────
ANN, EPS, SH = {}, {}, {}
for k in K:
    f, ys = F[k], [k, k - 1, k - 2]
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 3
             and any("before federal income taxes" in z for z in lines(f)[j:j + 35]) and any("Weighted-average common shares" in z for z in lines(f)[j:j + 45]))
    g = lambda rx, n=3: row(f, rx, n, i, i + 45)
    tab = lambda r, s=1: {y: s * v + 0.0 for y, v in zip(ys, r[1][:3])}
    parts = {"Net interest income": g(r"Net interest income \|"), "Fee and other income": g(r"Fee and other income \|")}
    comp = {nm: tab(p) for nm, p in parts.items()}
    cr = [(g(r"Benefit( \(provision\))? for credit losses \|"), -1), (g(r"Foreclosed property expense \|"), -1)]   # benefits positive, expenses negative
    adm, pre = g(r"Total administrative expenses \|"), g(r"Income before federal income taxes \|")
    tax, net = g(r"Provision for federal income taxes \|"), g(r"Net income \|")
    div = g(r"Dividends distributed or (available for distribution to senior preferred stockholder|amounts attributable to senior preferred stock) \|")
    com = g(r"Net income( \(loss\))? attributable to common stockholders \|")
    ANN[k] = dict(comp=comp, rev={y: sum(c[y] for c in comp.values()) for y in ys}, credit={y: sum(tab(r, s)[y] for r, s in cr) for y in ys},
                  admin=tab(adm, -1), pretax=tab(pre), tax=tab(tax, -1), net=tab(net), common=tab(com),
                  rows=dict(rev=[p[0] for p in parts.values()], credit=[r[0] for r, _ in cr], admin=[adm[0]], pretax=[pre[0]], tax=[tax[0]],
                            common=[net[0], div[0], com[0]]))
    assert all(abs(net[1][j] + div[1][j] - com[1][j]) <= 1 for j in range(3)), (k, "net income less Treasury's part is not the common stock's income")
    e = g(r"Diluted \|")
    w = [x for x in lines(f)[i:i + 45] if re.match(r"Diluted \|", x) and nums(x)[0] > 900][0]
    CHECK.setdefault(f, []).append(w)
    EPS[k], SH[k] = (e[0], tab(e)), (w, dict(zip(ys, nums(w))))
    assert not any(re.match(r"Extraordinary", x) for x in lines(f)[i:i + 45]), (k, "an extraordinary item needs its own reading")
assert {k: EPS[k][1][k] for k in K} == {2017: -1.12, 2018: 0.57, 2019: 0.03, 2020: 0.0}, EPS
assert {k: ANN[k]["common"][k] for k in K} == {2017: -6481, 2018: 3346, 2019: 191, 2020: 15}
MOVED = []
for a in K:                                        # a later 10-K that moves a year's figure
    for b in K:
        for y in set(ANN[a]["rev"]) & set(ANN[b]["rev"]):
            if a < b:
                MOVED += [(m, y, a, ANN[a][m][y], b, ANN[b][m][y]) for m in ("rev", "credit", "admin", "pretax", "tax", "net", "common") if ANN[a][m][y] != ANN[b][m][y]]
            assert EPS[a][1][y] == EPS[b][1][y] and SH[a][1][y] == SH[b][1][y], (a, b, y)
# the FY2020 10-K reclassifies parts of interest income and other income: net revenues of 2018 and 2019 move, nothing else
assert MOVED == [("rev", 2018, 2018, 21930, 2020, 21828), ("rev", 2018, 2019, 21930, 2020, 21828), ("rev", 2019, 2019, 22138, 2020, 21859)] or \
    sorted(MOVED) == sorted([("rev", 2018, 2018, 21930, 2020, 21828), ("rev", 2018, 2019, 21930, 2020, 21828), ("rev", 2019, 2019, 22138, 2020, 21859)]), MOVED
for y in (2015, 2016):                              # nor does the FY2017 10-K move the FY2016 vintage's years
    s = str(y)
    assert round(ANN[2017]["rev"][y] / 1000, 3) == v0["revenue_usd_b"][s] and SH[2017][1][y] == v0["diluted_shares_m"][s], y
assert EPS[2017][1][2016] == v0["eps_normalized"]["2016"] == 0.01

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
BIZ = {2017: "Fannie Mae provides a stable source of liquidity to the mortgage market and increases the availability and affordability of housing in the United States.",
       2018: "Fannie Mae provides a stable source of liquidity to the mortgage market and supports the availability and affordability of housing in the United States.",
       2019: "Fannie Mae is a leading source of financing for mortgages in the United States. Our earnings are primarily driven by guaranty fees we receive for "
             "managing the credit risk on mortgage-backed securities we issue.",
       2020: "Fannie Mae is a leading source of financing for mortgages in the United States, with $4.0 trillion in assets as of December 31, 2020."}
RISK = ("our financial condition and results of operations depend almost entirely on conditions in a single sector of the U.S. economy, specifically, the "
        "U.S. housing market.")
LIST = {2017: "Our common stock is traded in the over-the-counter market and quoted on the OTC Bulletin Board under the ticker symbol “FNMA.”"}
for k in (2018, 2019, 2020):
    LIST[k] = "Our common stock is traded in the over-the-counter market and quoted on the OTCQB, operated by OTC Markets Group Inc., under the ticker symbol “FNMA.”"
VENDOR = "including on cloud-based systems"
MIGRATE = "we have been transitioning our core information technology systems to third-party cloud-based platforms"
CYC = {2019: ("homebuilding and of real estate", "potentially altering the cyclical performance of the real estate sector"),
       2020: ("homebuilding", "Homebuilding has typically been a cyclical leading indicator")}
CLIM19, CLIM20 = ("legal or regulatory responses to concerns about global climate change may impact the housing markets and, as a result, our business",
                  "a potentially disruptive transition away from carbon-intense industries")
CLIM18 = "may also be impacted by climate change"
COUNT = {"cyclical": (0, 0, 2, 1), r"\bcloud": (1, 1, 3, 6), "e-commerce|electronic commerce": (1, 1, 1, 1), "streaming|cord-cutting": (0, 0, 0, 1),
         r"electric vehicle|electric car|automobile|autonomous": (0, 0, 0, 0), "crypto|bitcoin|blockchain|digital currenc|digital asset|distributed ledger|decentrali": (0, 1, 3, 3),
         r"\boil\b|\bcoal\b|natural gas|fossil|decarboni": (0, 0, 0, 0), "climate change|global warming": (0, 1, 1, 13)}
NOTE, DURW = {}, {}
D0 = v0["why"][v0["why"].index("DURABLE, risk 2:"):]
NOCYC = "does not call the business cyclical (the word is not in it)"
assert D0.count(NOCYC) == 1
for j, k in enumerate(K):
    text = " ".join(lines(F[k]))
    for t in (BIZ[k], LIST[k], RISK):
        quote(F[k], t)
    n = {w: len(re.findall(w, text, re.I)) for w in COUNT}
    assert all(n[w] == c[j] for w, c in COUNT.items()), (k, n, "a changed use of a theme word needs its own reading")
    DURW[k] = D0 if k < 2019 else D0.replace(NOCYC, f"does not call the business cyclical (it uses the word of {CYC[k][0]}, '{quote(F[k], CYC[k][1])}')")
    cloud = (f"the FY{k} 10-K uses the word once, on its vendors' storage of information ('{quote(F[k], VENDOR)}'), not on its own business" if k < 2019 else
             f"the FY{k} 10-K uses the word of its own systems and its vendors' ('{quote(F[k], MIGRATE)}'), not of a rival to its business")
    assert re.search(r"Merrill Lynch in the areas of risk management, trading, debt syndication and e-commerce", text), k
    t = {"ECOMMERCE": f"the FY{k} 10-K has the word only in a director's biography",
         "STREAMING": f"the FY{k} 10-K never uses the word" if k < 2020 else
                      f"the FY{k} 10-K has the word only of its own data systems ('{quote(F[k], 'streaming data capabilities')}')",
         "ENERGY_TRANSITION": f"the FY{k} 10-K names no oil, natural gas or coal" + (
             "" if k == 2017 else f"; it names climate change as a risk to housing ('{quote(F[k], {2018: CLIM18, 2019: CLIM19, 2020: CLIM20}[k])}')"
             if k < 2020 else f"; it names climate change as a risk to housing and regional economies ('{quote(F[k], CLIM20)}')")}
    if k >= 2018:                   # EV is live from 2020-01-01, CRYPTO from 2020-10-21: the FY2018, FY2019 and FY2020 10-Ks are in force after those days
        t["EV"] = f"the FY{k} 10-K names no electric vehicle and no car maker"
    if k >= 2019:
        assert "Blockchain Luxembourg SA" in text and "with a focus on crypto currencies and blockchain" in text, k
        t["CRYPTO"] = f"the FY{k} 10-K has the words only in two directors' biographies"
    NOTE[k] = (cloud, t)


def vintage(k):
    """The ten fiscal years to k: each from the latest 10-K that reports it, else the 2008-2017 sheet's last vintage."""
    by, lab = PUBK[k], f"FY{k % 100:02d}"
    eps, rev, sh, es, rs, ss, excluded = {}, {}, {}, {}, {}, {}, {}
    for y in range(k - 9, k + 1):
        a = max((a for a in K if a <= k and y in ANN[a]["rev"]), default=None)
        s = str(y)
        if a:
            rev[s], rs[s], sh[s], ss[s] = round(ANN[a]["rev"][y] / 1000, 3), S[f"K{a}"], SH[a][1][y], S[f"K{a}"]
            eps[s], es[s] = EPS[a][1][y], S[f"K{a}"]
            if eps[s] < 0:
                excluded[s] = (f"a loss ({ep(eps[s])} a diluted share after the dividends on Treasury's senior preferred stock, on net income of "
                               f"{mm(ANN[a]['net'][y])}, source {es[s]}): no P/E, so it is excluded with its own days")
                eps.pop(s)
            elif eps[s] == 0:                       # the rule for a year of $0.00 a share (retro/README.md, the FY2007 precedent of the F rule)
                excluded[s] = (f"$0.00 a diluted share as filed ({mm(ANN[a]['common'][y])} for the common stock of a net income of {mm(ANN[a]['net'][y])}, source {es[s]}): "
                               "no P/E, so it is excluded with its own days")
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
    why = f"'{BIZ[k]}' '{RISK}' (FY{k} 10-K); {DURW[k]}"
    norm_ = v0["normalization"] + (f"; FY17 is a loss after a one-time tax charge of $9.9 billion, and no filing gives an EPS without it")
    if k >= 2019:
        norm_ += "; from FY19 the amounts attributed to the senior preferred stock include those that raise its liquidation preference and are not paid"
    if k >= 2020:
        norm_ += "; FY20 prints $0.00 and has no P/E; net revenues of FY18 and FY19 are as the FY2020 10-K reclassifies them"
    used = list(dict.fromkeys([S[f"K{k}"]] + list(es.values()) + list(rs.values()) + list(ss.values())))
    last = max(int(y) for y in eps)
    return dict(published=by, sources=used, fy_label=lab, kind="DURABLE", why=why, eps_normalized=eps, eps_sources=es, eps_excluded=excluded,
                eps_first_excluded={}, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
                margin_signal_name="Pre-tax margin change", prev_fy_op_margin=m,
                prev_fy_op_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}", prev_fy_pretax_margin=m,
                prev_fy_pretax_margin_note=f"{lab} income before federal income taxes {mm(pre)} / net revenues {mm(rv)}",
                prev_fy_credit_cost=r2(a["credit"][k] / rv * 100), prev_fy_sales_growth=r1(pct(a["rev"][k - 1], rv)), tax_rate=round(tax / pre + 0.0, 4),
                tax_note=f"{lab} federal income tax provision {mm(tax)} on pre-tax {mm(pre)}",
                business_line="secondary mortgage market: guarantees of mortgage-backed securities and a mortgage portfolio", groups=groups,
                groups_basis=f"{lab} net revenues by component ({lab} growth)", company="Fannie Mae (Federal National Mortgage Association)",
                exchange="OTC", symbol="FNMA", pe_window_start=None, normalization=norm_, anchor_shares_m=sh[str(last)],
                net_eps_note=f"{lab} diluted EPS {ep(EPS[k][1][k])}", rows=[EPS[k][0], SH[k][0]] + [x for r in a["rows"].values() for x in r],
                cloud_note=NOTE[k][0], theme_notes=NOTE[k][1])


V = [vintage(k) for k in K]

# ── prints ───────────────────────────────────────────────────────────────────────────────────────
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
RT = {}
# the columns of (this quarter, the quarter before, the year-ago quarter) in each release's summary table, and its header
COL = {q: (0, 1, 4) for q in QS}
COL.update({q: (0, 1, 3) for q in ("Q3 2019", "Q1 2020", "Q2 2020", "Q3 2020")})
COL.update({q: (0, 1, None) for q in ("Q4 2017", "Q4 2018", "Q4 2019")}, **{"Q4 2020": (4, 5, None)})
for q in QS:
    f = FR[q]
    qn, y = int(q[1]), int(q[3:])
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(cells(x)) >= 5)
    name = lambda n_, y_: (f"{n_}Q{y_ % 100:02d}", f"Q{n_}{y_ % 100:02d}", f"Q{n_} {y_}")
    head = next(x for x in reversed(lines(f)[max(0, i - 4):i]) if "Variance" in x or "Change" in x or "$" in x).split("|")[1:]
    head = [h.strip() for h in head]
    want = [(qn, y), (qn - 1, y) if qn > 1 else (4, y - 1), (qn, y - 1)]
    for c, w_ in zip(COL[q], want):
        assert c is None or head[c] in name(*w_), (q, head, c, w_)
    CHECK.setdefault(f, []).append(lines(f)[i - 1])
    g = lambda rx: (lambda r: (r[0], cells(r[0])))(row(f, rx, 3, i, i + 24))
    r_ = {"nii": g(r"Net interest income \|"), "fo": g(r"Fee and other income \|"), "rev": g(r"Net revenues \|"),
          "credit": g(r"(Total credit|Credit)-related income( \(expenses?\))? \|"),
          "admin": g(r"Administrative expenses \|"), "pretax": g(r"Income before federal income taxes \|")}
    for c in [c for c in COL[q] if c is not None]:
        assert abs(r_["nii"][1][c] + r_["fo"][1][c] - r_["rev"][1][c]) <= 1, (q, c)
    col = lambda c: dict(revenue=r_["rev"][1][c], credit=-r_["credit"][1][c], admin=-r_["admin"][1][c], pretax=r_["pretax"][1][c])
    RT[q] = dict(cur=col(COL[q][0]), prv=col(COL[q][1]), ago=None if qn == 4 else col(COL[q][2]), rows={m: x[0] for m, x in r_.items()})
# a fourth-quarter release that prints no year-ago quarter: it is the 'quarter before' of that year's first-quarter release (the 2008-2009 rule)
qr = QP["Q1 2017"]["rows"]
RT["Q4 2017"]["ago"] = dict(revenue=nums(qr["rev"])[1], credit=-nums(qr["credit"])[1], admin=-nums(qr["admin"])[1], pretax=nums(qr["pretax"])[1])
r0 = QP["Q4 2016"]["raw"]
assert RT["Q4 2017"]["ago"] == dict(revenue=r0["revenue_m"], credit=r0["credit_m"], admin=r0["admin_m"], pretax=r0["pretax_m"]), (RT["Q4 2017"]["ago"], r0)
for y in (2018, 2019):
    RT[f"Q4 {y}"]["ago"] = RT[f"Q1 {y}"]["prv"]
# the Q4 2020 release does print it, in its statement of operations for the three months (this quarter, a year earlier, the two years)
f = FR["Q4 2020"]
i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 4)
z = {m: row(f, rx, 4, i, i + 30) for m, rx in dict(nii=r"Net interest income \|", ben=r"Benefit \(provision\) for credit losses \|", fo=r"Fee and other income \|",
     admin=r"Total administrative expenses \|", fore=r"Foreclosed property expense \|", pretax=r"Income before federal income taxes \|").items()}
st = [dict(revenue=z["nii"][1][c] + z["fo"][1][c], credit=-(z["ben"][1][c] + z["fore"][1][c]), admin=-z["admin"][1][c], pretax=z["pretax"][1][c]) for c in (0, 1)]
assert st[0] == RT["Q4 2020"]["cur"], (st[0], RT["Q4 2020"]["cur"])
RT["Q4 2020"]["ago"] = st[1]
RT["Q4 2020"]["rows"]["year_ago"] = " / ".join(x[0] for x in z.values())
for a, b in zip(QS, QS[1:]):                      # each release prints the quarter before, and the year-ago quarter, as the release of that quarter did
    if RT[b]["prv"] != RT[a]["cur"]:
        print("restated quarter before:", a, RT[a]["cur"], "->", b, RT[b]["prv"])
for q in QS:
    b = f"{q[:3]}{int(q[3:]) - 1}"
    c = RT[b]["cur"] if b in RT else {m: QP[b]["raw"][m + "_m"] for m in ("revenue", "credit", "admin", "pretax")}
    if RT[q]["ago"] != c:
        print("restated year-ago quarter:", b, c, "->", q, RT[q]["ago"])

# the serious delinquency rate, conventional single-family loans: (this quarter, the year's end, a year ago) in a 10-Q, three years' ends in a 10-K
DLQ, EPSQ, SHQ = {}, {}, {}
for q in QS:
    y, qn = int(q[3:]), int(q[1])
    fd = F[y] if qn == 4 else FQ[q]
    x, v = row(fd, r"Seriously delinquent \(“SDQ”\) \|", 3)
    DLQ[q] = (x, v[0], v[1] if qn == 4 else v[2])
    L, n = (lines(fd), (4,)) if qn == 4 else (lines(FR[q]), (2, 4))
    e = [x for x in L if re.match(r"Diluted \|", x) and len(nums(x)) in n and abs(nums(x)[0]) < 50][0]
    w = [x for x in L if re.match(r"Diluted \|", x) and len(nums(x)) in n and nums(x)[0] > 900][0]
    CHECK.setdefault(fd if qn == 4 else FR[q], []).extend([e, w])
    EPSQ[q], SHQ[q] = ((e, nums(e)[3]), (w, nums(w)[3])) if qn == 4 else ((e, nums(e)[0], nums(e)[1]), (w, nums(w)[0]))
for q in QS:                                        # every year-ago rate and EPS equals the one printed a year before
    b = f"{q[:3]}{int(q[3:]) - 1}"
    d0, e0 = (DLQ[b][1], EPSQ[b][1]) if b in DLQ else (QP[b]["delinquency"], QP[b]["eps_q"])
    assert DLQ[q][2] == d0, (q, DLQ[q], d0)
    if q[1] != "4":
        assert EPSQ[q][2] == e0, (q, EPSQ[q], e0)

_t = lambda s: "a net worth of " + s
KEEP = "the company may retain quarterly earnings until its net worth reaches $25 billion"
CAP = {   # the net worth and what is due to Treasury in the release's words, and the short form
    "Q4 2017": (["The company reported a net worth deficit of $3.7 billion as of December 31, 2017.", "will submit a request to Treasury on the company’s behalf for $3.7 billion."],
                "a net worth deficit of $3.7B at the end of Q4 2017, for which a draw of $3.7B on Treasury is expected"),
    "Q1 2018": (["Fannie Mae’s net worth of $3.9 billion as of March 31, 2018", "Fannie Mae expects to pay a $938 million dividend to Treasury by June 30, 2018."],
                _t("$3.9B at the end of Q1 2018, of which $938M is due to Treasury as a dividend")),
    "Q2 2018": (["The company reported a net worth of $7.5 billion as of June 30, 2018. As a result, Fannie Mae expects to pay a $4.5 billion dividend to Treasury in September 2018."],
                _t("$7.5B at the end of Q2 2018, of which $4.5B is due to Treasury as a dividend")),
    "Q3 2018": (["The company reported a net worth of $7.0 billion as of September 30, 2018. As a result, Fannie Mae expects to pay a $4.0 billion dividend to Treasury by December 31, 2018."],
                _t("$7.0B at the end of Q3 2018, of which $4.0B is due to Treasury as a dividend")),
    "Q4 2018": (["The company reported a net worth of $6.2 billion as of December 31, 2018. As a result, Fannie Mae expects to pay a $3.2 billion dividend to Treasury by March 31, 2019."],
                _t("$6.2B at the end of Q4 2018, of which $3.2B is due to Treasury as a dividend")),
    "Q1 2019": (["The company reported a net worth of $5.4 billion as of March 31, 2019. As a result, Fannie Mae expects to pay a $2.4 billion dividend to Treasury by June 30, 2019."],
                _t("$5.4B at the end of Q1 2019, of which $2.4B is due to Treasury as a dividend")),
    "Q2 2019": (["The company reported a net worth of $6.4 billion as of June 30, 2019. As a result, Fannie Mae expects to pay a $3.4 billion dividend to Treasury by September 30, 2019."],
                _t("$6.4B at the end of Q2 2019, of which the company expects to pay $3.4B to Treasury as a dividend")),
    "Q3 2019": (["Fannie Mae’s net worth increased to $10.3 billion as of September 30, 2019.", "no dividends were payable to Treasury for the third quarter of 2019"],
                _t("$10.3B at the end of Q3 2019, with no dividend due to Treasury until it passes $25B")),
    "Q4 2019": (["Fannie Mae’s net worth increased to $14.6 billion as of December 31, 2019", KEEP], _t("$14.6B at the end of Q4 2019, with no dividend due to Treasury until it passes $25B")),
    "Q1 2020": (["Fannie Mae’s net worth declined from $14.6 billion as of December 31, 2019 to $13.9 billion as of March 31, 2020.", KEEP],
                _t("$13.9B at the end of Q1 2020, with no dividend due to Treasury until it passes $25B")),
    "Q2 2020": (["Fannie Mae’s net worth increased from $13.9 billion as of March 31, 2020 to $16.5 billion as of June 30, 2020.", KEEP],
                _t("$16.5B at the end of Q2 2020, with no dividend due to Treasury until it passes $25B")),
    "Q3 2020": (["Fannie Mae’s net worth increased from $16.5 billion as of June 30, 2020 to $20.7 billion as of September 30, 2020.", KEEP],
                _t("$20.7B at the end of Q3 2020")),
    "Q4 2020": (["with net worth reaching $25.3 billion as of December 31, 2020",
                 "to permit Fannie Mae to retain increases in net worth until its net worth exceeds the amount of adjusted total capital necessary to meet the capital requirements and "
                 "buffers under the enterprise regulatory capital framework."], _t("$25.3B at the end of Q4 2020, retained until it meets the capital rule's requirements")),
    "Q1 2021": (["Net worth increased to $30.2 billion as of March 31, 2021"], _t("$30.2B at the end of Q1 2021, retained until it meets the capital rule's requirements")),
    "Q2 2021": (["Net worth increased to $37.3 billion as of June 30, 2021"], _t("$37.3B at the end of Q2 2021, retained until it meets the capital rule's requirements")),
    "Q3 2021": (["Net worth increased to $42.2 billion as of September 30, 2021"], _t("$42.2B at the end of Q3 2021, retained until it meets the capital rule's requirements"))}
STAY = "expects to remain profitable on an annual basis for the foreseeable future"
LOWER = "expects the impact of the COVID-19 pandemic to continue to negatively affect its financial results, contributing to lower net income in 2020 than in 2019."
WORDS = {
    "Q4 2017": ["This one-time charge was due to the remeasurement of the company’s deferred tax assets using the lower corporate tax rate enacted in the fourth quarter of 2017",
                "The company expects its effective tax rate to be approximately 20 percent in 2018."],
    "Q1 2018": [STAY], "Q2 2018": [STAY], "Q3 2018": [STAY], "Q4 2018": [STAY],
    "Q1 2019": [STAY, "Fannie Mae’s implementation of the CECL standard will likely decrease, perhaps substantially, the company’s retained earnings and increase its allowance for credit losses"],
    "Q2 2019": [STAY, "its implementation of the CECL standard will result in a reduction in the company’s retained earnings in the first quarter of 2020 of up to $4 billion on an after-tax basis"],
    "Q3 2019": ["Fannie Mae is not required to pay further dividends to Treasury until the company has accumulated over $25 billion in net worth."],
    "Q4 2019": ["the company expects the volatility of its financial results associated with changes in interest rates will be reduced substantially"],
    "Q1 2020": ["The company increased its allowance for loan losses to reflect the losses it currently expects to incur, including $4.1 billion as a result of the economic disruption caused by the COVID-19 outbreak",
                "its net worth declined as a result of a $1.1 billion charge to retained earnings due to implementation of the Current Expected Credit Loss (CECL) standard on January 1, 2020.",
                "expects the impact of the COVID-19 national emergency to continue to negatively affect its financial results and contribute to lower net income in 2020 than in 2019."],
    "Q2 2020": [LOWER, "5.7% of Fannie Mae’s single-family guaranty book of business based on loan count"],
    "Q3 2020": [LOWER, "4.1% of Fannie Mae’s single-family guaranty book of business based on loan count"],
    "Q4 2020": ["3.0% of the single-family guaranty book of business based on loan count, or 524,555 loans, was in forbearance"],
    "Q1 2021": ["Implemented hedge accounting in the first quarter of 2021, which improved first quarter pretax income by approximately $1.2 billion",
                "2.5% of the single-family guaranty book of business based on loan count, or 429,592 loans, was in forbearance"],
    "Q2 2021": ["1.8% of the single-family guaranty book of business based on loan count, or 313,679 loans, was in forbearance"],
    "Q3 2021": ["1.2% of the single-family guaranty book of business based on loan count, or 206,293 loans, was in forbearance"]}
FORB = {"Q2 2020": "loans in forbearance: ", "Q3 2020": "loans in forbearance: "}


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
    # the year-ago quarter's own sources: the first-quarter release that prints it (not needed for Q4 2020), and the report with its EPS
    extra = [sid] + (([QP["Q1 2017"]["source"], QP["Q4 2016"]["extra_sources"][0]] if fy == 2017 else
                      ([S[f"Q1 {fy}"]] if fy < 2020 else []) + [S[f"K{fy - 1}"]]) if qn == 4 else [])
    treas = ("after the dividends on Treasury's senior preferred stock" if pub < "2019-10-02" else
             "after the amounts attributable to Treasury's senior preferred stock")
    prints.append(dict(
        quarter=q, fy=fy, q=qn, published=pub, source=S[q], extra_sources=extra, release=f"{rd:%b} {rd.day}",
        release_time=f"before the open on {rd:%b} {rd.day}: 8-K {filed}", period_end=f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
        raw=raw, **der, delinquency=d1, sales_b=round(raw["revenue_m"] / 1000, 3), eps_q=e1, eps_q_prior=e0, diluted_shares_m=SHQ[q][1], capital=CAP[q][1],
        sales_note=f"net revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier, {mm(raw['revenue_prev_q_m'])} the quarter before",
        credit_note=f"{credit_words(raw['credit_m'], raw['credit_prior_m'])}; conventional single-family serious delinquency rate {d1:.2f}% vs {d0:.2f}% a year earlier",
        eps_note=f"diluted EPS {ep(e1)} vs {ep(e0)}, as the {'10-K' if qn == 4 else 'release'} prints it, {treas}",
        shares_note=(f"diluted shares {SHQ[q][1]:,.0f}M (with the shares under Treasury's warrant); administrative expenses {mm(raw['admin_m'])} vs "
                     f"{mm(raw['admin_prior_m'])}"),
        note="; ".join((FORB.get(q, "") if w.startswith(("5.7%", "4.1%")) else "") + f"'{w}'" for w in words),
        next_print=f"Q{qn % 4 + 1} {fy + (qn == 4)} print (the quarter ends in {Q_END[qn % 4 + 1]})",
        rows=dict(**r_["rows"], delinquency=DLQ[q][0], eps=EPSQ[q][0], shares=SHQ[q][0], capital=" / ".join(CAP[q][0]))))

# ── notices, text only ─────────────────────────────────────────────────────────────────────────────
D19, D21, D21B = (doc(LETTERS[k], "8-K__") for k in ("LET19", "LET21", "LET21B"))
pubd = lambda k: SRC[S[k]]["published"]
NOTCOM = "our net income is not available to common shareholders or preferred shareholders other than Treasury as holder of the senior preferred stock."
NOAMT = {2020: "no amounts would be available to distribute as dividends to common or preferred stockholders (other than to Treasury as the holder of the senior preferred stock)."}
EARN = {2017: "a loss of $1.12 for 2017 is what its statement of operations attributes to them", 2018: "the $0.57 for 2018 is what its statement of operations attributes to them",
        2019: "the $0.03 for 2019 is what its statement of operations attributes to them", 2020: "its statement of operations attributes $0.00 a share for 2020 to them"}
Q17 = quote(FR["Q4 2017"], "a $9.9 billion provision for federal income taxes resulting from the enactment of the Tax Act.")
Q17B = quote(FR["Q4 2017"], "The company reported a net worth deficit of $3.7 billion as of December 31, 2017.")
Q18 = quote(FR["Q1 2018"], "its receipt of $3.7 billion from Treasury during the quarter pursuant to its senior preferred stock purchase agreement with Treasury to eliminate the company’s "
                           "net worth deficit as of December 31, 2017.")
A1 = quote(D19, "The letter agreement modifies the dividend provisions of the senior preferred stock to increase the applicable capital reserve amount from $3 billion to $25 billion, "
                "effective for dividend periods beginning July 1, 2019.")
A2 = quote(D19, "the liquidation preference of the senior preferred stock will increase by an amount equal to the increase in the net worth amount, if any, during the immediately prior "
                "fiscal quarter, until such time as the liquidation preference has increased by $22 billion.")
A3 = quote(D19, "Accordingly, we did not pay a dividend to Treasury for the third quarter of 2019.")
B1 = quote(D21, "from $25 billion to the amount of adjusted total capital necessary for us to meet the capital requirements and buffers set forth in the final enterprise capital rule "
                "published by FHFA in the Federal Register on December 17, 2020")
B2 = quote(D21, "the liquidation preference of the senior preferred stock will be increased by an amount equal to the increase in our net worth, if any, during the immediately prior "
                "fiscal quarter.")
C1 = quote(F[2020], "we would have been required to hold approximately $185 billion in adjusted total capital, of which approximately $135 billion must be in the form of common equity "
                    "tier 1 capital.")
E1 = quote(D21B, "These suspended provisions were new business restrictions contained in the January 14, 2021 letter agreement to the SPSPA.")
notices = [dict(topic="earnings", published=PUBK[k], source=S[f"K{k}"],
                text=f"on the terms of Treasury's senior preferred stock the company says '{quote(F[k], NOAMT.get(k, NOTCOM))}' (FY{k} 10-K); {EARN[k]}") for k in K]
notices += [
    dict(topic="tax", published=pubd("Q4 2017"), source=S["Q4 2017"], text=f"the tax law of December 2017 cost '{Q17}' '{Q17B}' (Q4 2017 release)"),
    dict(topic="tax", published=pubd("Q1 2018"), source=S["Q1 2018"],
         text=f"the tax law of December 2017 cost $9.9 billion in the fourth quarter of 2017; the first quarter of 2018 reflects '{Q18}' (Q1 2018 release)"),
    dict(topic="commitment", published=pubd("LET19"), source=S["LET19"], text=f"a letter agreement with Treasury of 2019-09-27: '{A1}' '{A3}' And '{A2}' (8-K of 2019-10-01)"),
    dict(topic="commitment", published=pubd("LET21"), source=S["LET21"],
         text=f"a letter agreement with Treasury of 2021-01-14 raises the applicable capital reserve amount '{B1}'; through the capital reserve end date '{B2}' (8-K of 2021-01-20)"),
    dict(topic="capital", published=PUBK[2020], source=S["K2020"],
         text=f"had the regulator's new capital framework applied at the end of 2020, '{C1}' Net worth was $25.3 billion (FY2020 10-K)"),
    dict(topic="restrictions", published=pubd("LET21B"), source=S["LET21B"],
         text=f"a letter agreement with Treasury of 2021-09-14 suspends four limits on what the company may buy: '{E1}' (8-K of 2021-09-20)")]
quote(FR["Q4 2020"], "$25.3 billion as of December 31, 2020")
notices.sort(key=lambda x: x["published"])
assert (pubd("LET19"), pubd("LET21"), pubd("LET21B")) == ("2019-10-02", "2021-01-21", "2021-09-20"), [pubd(k) for k in LETTERS]

new = copy.deepcopy(old)
new["sources"] = SRC
new["history_vintages"] += V
new["prints"] += prints
new["notices"] += notices
new["price_basis_2018_2021"] = (
    "Yahoo's FNMA series is the common stock, over the counter throughout. The FY2017 10-K's quarterly highs and lows for 2016 and 2017 equal it in all eight quarters. "
    "The FY2018, FY2019 and FY2020 10-Ks print no price table.")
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
with open(A.checklist or os.path.join(SP, "checklist_fnma_1821.json"), "w", encoding="utf-8") as fh:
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
