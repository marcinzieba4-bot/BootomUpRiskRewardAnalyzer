#!/usr/bin/env python3
"""Extend retro/facts/FNMA.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_fnma_1821.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Run (the downloads, CIK 310522):

    edgar.py index 310522 <dir>
    edgar.py fetch 310522 <dir> --from 2022-01-01 --to 2026-12-31 --forms 10-K 10-Q 8-K 10-K/A 10-Q/A 8-K/A
    edgar.py fetch 310522 <dir> --from 2021-10-01 --to 2021-12-31 --forms 10-Q --acc 0000310522-21-000557

    python3 -I retro/generators/fnma/gen_fnma_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/FNMA.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fnma_2226.json

--facts-in is the 2008-2021 sheet gen_fnma_1821.py writes (default: retro/facts/FNMA.json, which must then hold 2008-2021 only). A year that no
2022-2026 filing reports keeps the last earlier vintage's figure and source (each year from the latest filing that reports it).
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
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/FNMA.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/FNMA.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_fnma_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 310522
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FNMA.json"), encoding="utf-8"))
assert max(s["published"] for s in old["sources"].values()) < START, "--facts-in must hold 2008-2021 only"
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
    for c in x.replace("— | %*", "—%").split("|")[1:]:      # "— | %*" is one cell: a change that rounds to zero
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
    i = f"FN{len(SRC) + 1}"      # numbered on from the 2008-2021 sheet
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
K = {2021: "0000310522-22-000174", 2022: "0000310522-23-000184", 2023: "0000310522-24-000184", 2024: "0000310522-25-000199", 2025: "0000310522-26-000015"}
F = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2021": "0000310522-22-000175", "Q1 2022": "0000310522-22-000202", "Q2 2022": "0000310522-22-000395", "Q3 2022": "0000310522-22-000579",
       "Q4 2022": "0000310522-23-000185", "Q1 2023": "0000310522-23-000211", "Q2 2023": "0000310522-23-000398", "Q3 2023": "0000310522-23-000590",
       "Q4 2023": "0000310522-24-000185", "Q1 2024": "0000310522-24-000240", "Q2 2024": "0000310522-24-000443", "Q3 2024": "0000310522-24-000633",
       "Q4 2024": "0000310522-25-000200", "Q1 2025": "0000310522-25-000236", "Q2 2025": "0000310522-25-000467", "Q3 2025": "0000310522-25-000513",
       "Q4 2025": "0000310522-26-000016", "Q1 2026": "0000310522-26-000041", "Q2 2026": "0000310522-26-000065", "Q3 2026": "0000310522-26-000090"}
TQ = {"Q1 2022": "0000310522-22-000201", "Q2 2022": "0000310522-22-000394", "Q3 2022": "0000310522-22-000578", "Q1 2023": "0000310522-23-000210",
      "Q2 2023": "0000310522-23-000396", "Q3 2023": "0000310522-23-000589", "Q1 2024": "0000310522-24-000239", "Q2 2024": "0000310522-24-000442",
      "Q3 2024": "0000310522-24-000632", "Q1 2025": "0000310522-25-000235", "Q2 2025": "0000310522-25-000466", "Q3 2025": "0000310522-25-000512",
      "Q1 2026": "0000310522-26-000040", "Q2 2026": "0000310522-26-000064", "Q3 2026": "0000310522-26-000089"}
FR = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FQ = {q: doc(a, "10-Q__") for q, a in TQ.items()}
FQ["Q3 2021"] = doc("0000310522-21-000557", "10-Q__")      # already in the sheet: its nine months give the fourth quarter of 2021
LET25 = "0000310522-25-000004"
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
    if q == "Q3 2024":
        add("LET25", LET25, "Fannie Mae 8-K of 2025-01-07: letter agreement with Treasury", doc(LET25, "8-K__"),
            "Treasury's consent to an end of the conservatorship, the removal of the suspended covenants, the side letter with FHFA")
PUBK = {y: SRC[S[f"K{y}"]]["published"] for y in K}
QP = {p["quarter"]: p for p in old["prints"]}
v0 = old["history_vintages"][-1]
assert v0["fy_label"] == "FY20"

# ── the price series: no 10-K prints a price table; each cover gives the market value of the common stock held by non-affiliates at the closing
# price of the last business day of June, and the shares outstanding ──
MV = {2021: ("June 30, 2021", 1.8e9), 2022: ("June 30, 2022", 498e6), 2023: ("June 30, 2023", 510e6), 2024: ("June 28, 2024", 1.7e9), 2025: ("June 30, 2025", 11.0e9)}
for k, (day, mv) in MV.items():
    d = dt.datetime.strptime(day, "%B %d, %Y").date().isoformat()
    amount = f"${mv / 1e9:.1f} billion" if mv >= 1e9 else f"${mv / 1e6:.0f} million"
    quote(F[k], f"quoted on the OTCQB on {day} (the last business day of the registrant’s most recently completed second fiscal quarter) was approximately {amount}.")
    quote(F[k], "there were 1,158,087,567 shares of common stock of the registrant outstanding.")
    v = PX[d][2] * 1158087567
    assert abs(v - mv) <= (0.05e9 if mv >= 1e9 else 0.5e6), (k, d, PX[d][2], v, mv)
    print("price check:", d, round(PX[d][2], 2), "x 1,158,087,567 =", f"{v / 1e6:,.0f}M", "against", amount)
    assert not any(re.match(r"First Quarter \|", x) and nums(x) and nums(x)[0] < 100 and len(nums(x)) == 2 for x in lines(F[k])), k

# ── annual statements ──────────────────────────────────────────────────────────────────────────────
ANN, EPS, SH = {}, {}, {}
for k in K:
    f, ys = F[k], [k, k - 1, k - 2]
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(nums(x)) == 3
             and any("before federal income taxes" in z for z in lines(f)[j:j + 35]) and any("weighted-average common shares" in z.lower() for z in lines(f)[j:j + 45]))
    g = lambda rx, n=3: row(f, rx, n, i, i + 45)
    tab = lambda r, s=1: {y: s * v + 0.0 for y, v in zip(ys, r[1][:3])}
    parts = {"Net interest income": g(r"Net interest income \|"), "Fee and other income": g(r"Fee and other income \|")}
    comp = {nm: tab(p) for nm, p in parts.items()}
    # benefits positive, expenses negative; from the FY2022 10-K foreclosed property is inside other expenses and has no row
    cr = [(g(r"(Benefit \(provision\)|\(Provision\) benefit) for credit losses \|"), -1)] + ([(g(r"Foreclosed property expense \|"), -1)] if k == 2021 else [])
    # from the FY2024 10-K administrative expenses are two rows, and other administrative expenses are gone from them
    adms = [g(r"Total administrative expenses \|")] if k < 2024 else [g(r"Salaries and employee benefits \|"), g(r"Professional services, technology, and occupancy \|")]
    pre = g(r"Income before federal income taxes \|")
    tax, net = g(r"Provision for federal income taxes \|"), g(r"Net income \|")
    div = g(r"Dividends distributed or (available for distribution to senior preferred stockholder|amounts attributable to senior preferred stock) \|")
    com = g(r"Net income( \(loss\))? attributable to common stockholders \|")
    ANN[k] = dict(comp=comp, rev={y: sum(c[y] for c in comp.values()) for y in ys}, credit={y: sum(tab(r, s)[y] for r, s in cr) for y in ys},
                  admin={y: sum(tab(r, -1)[y] for r in adms) for y in ys}, pretax=tab(pre), tax=tab(tax, -1), net=tab(net), common=tab(com),
                  rows=dict(rev=[p[0] for p in parts.values()], credit=[r[0] for r, _ in cr], admin=[r[0] for r in adms], pretax=[pre[0]], tax=[tax[0]],
                            common=[net[0], div[0], com[0]]))
    assert all(abs(net[1][j] + div[1][j] - com[1][j]) <= 1 for j in range(3)), (k, "net income less Treasury's part is not the common stock's income")
    e = g(r"Diluted \|")
    w = [x for x in lines(f)[i:i + 45] if re.match(r"Diluted \|", x) and nums(x)[0] > 900][0]
    CHECK.setdefault(f, []).append(w)
    EPS[k], SH[k] = (e[0], tab(e)), (w, dict(zip(ys, nums(w))))
    assert not any(re.match(r"Extraordinary", x) for x in lines(f)[i:i + 45]), (k, "an extraordinary item needs its own reading")
assert {k: EPS[k][1][k] for k in K} == {2021: 0.01, 2022: 0.0, 2023: 0.0, 2024: 0.0, 2025: 0.0}, EPS
assert {k: ANN[k]["common"][k] for k in K} == {2021: 78, 2022: 3, 2023: 3, 2024: 3, 2025: 9}
MOVED = []
for a in K:                                        # a later 10-K that moves a year's figure
    for b in K:
        for y in set(ANN[a]["rev"]) & set(ANN[b]["rev"]):
            if a < b:
                MOVED += [(m, y, a, ANN[a][m][y], b, ANN[b][m][y]) for m in ("rev", "credit", "admin", "pretax", "tax", "net", "common") if ANN[a][m][y] != ANN[b][m][y]]
            assert EPS[a][1][y] == EPS[b][1][y] and SH[a][1][y] == SH[b][1][y], (a, b, y)
# net revenues, pre-tax income, tax and net income never move; credit costs lose foreclosed property with the FY2022 10-K, administrative expenses
# lose their third row with the FY2024 10-K
assert {m for m, *_ in MOVED} == {"credit", "admin"}, MOVED
assert {(m, y, x, b, z) for m, y, x, a, b, z in [(m, y, a, x, b, z) for m, y, a, x, b, z in MOVED] if m == "credit"} == {
    ("credit", 2020, 2021, 2022, 678), ("credit", 2021, 2021, 2022, -5130), ("credit", 2021, 2021, 2023, -5130)}, MOVED
for y in (2019, 2020):                              # nor does the FY2021 10-K move the FY2020 vintage's years
    s = str(y)
    assert round(ANN[2021]["rev"][y] / 1000, 3) == v0["revenue_usd_b"][s] and SH[2021][1][y] == v0["diluted_shares_m"][s], y
assert EPS[2021][1][2019] == v0["eps_normalized"]["2019"] == 0.03 and EPS[2021][1][2020] == 0.0

# ── history vintages ──────────────────────────────────────────────────────────────────────────────
BIZ = {2021: "Fannie Mae is a leading source of financing for mortgages in the United States, with $4.2 trillion in assets as of December 31, 2021.",
       2022: "Fannie Mae is a leading source of financing for mortgages in the United States."}
for k in (2023, 2024, 2025):
    BIZ[k] = "Fannie Mae is a leading source of financing for residential mortgages in the United States."
RISK = ("our financial condition and results of operations depend almost entirely on conditions in a single sector of the U.S. economy, specifically, the "
        "U.S. housing market.")
LIST = {k: "Our common stock is traded in the over-the-counter market and quoted on the OTCQB, operated by OTC Markets Group Inc., under the ticker symbol “FNMA.”" for k in K}
CLOUDQ = "we use third-party service providers for cloud infrastructure services"
HB = "Homebuilding has typically been a cyclical leader"
CYC = {2021: ("home prices and homebuilding", "Home price growth is cyclical"), 2022: ("homebuilding", HB), 2023: ("homebuilding", HB), 2024: ("homebuilding", HB)}
CLIM = {2021: "legal or regulatory responses to concerns about global climate change may impact the housing markets and, as a result, our business",
        2022: "legal or regulatory responses to concerns about global climate change may impact the housing markets and, as a result, our business",
        2023: "Our business, financial condition and results of operations could be materially adversely affected by impacts related to climate change.",
        2024: "Our business, financial condition and results of operations could be materially adversely affected by impacts related to climate change."}
AIQ = {2022: "We have begun to use artificial intelligence and machine learning technology to help manage some of the operational risks we face",
       2023: "We use artificial intelligence and machine learning technology to help manage some of the operational risks we face",
       2024: "We use artificial intelligence and machine learning technology to help manage some of the operational risks we face",
       2025: "We use artificial intelligence and machine learning technology to help manage some of the operational risks we face"}
COUNT = {"cyclical": (3, 8, 12, 6, 6), r"\bcloud": (9, 8, 8, 11, 9), "e-commerce|electronic commerce": (1, 1, 1, 0, 0), "streaming|cord-cutting": (0, 0, 0, 0, 0),
         r"electric vehicle|electric car|automobile|autonomous": (0, 0, 0, 1, 0),
         "crypto|bitcoin|blockchain|digital currenc|digital asset|distributed ledger|decentrali": (3, 2, 2, 2, 2),
         r"\boil\b|\bcoal\b|natural gas|fossil|decarboni": (0, 0, 0, 0, 0), "climate change|global warming": (22, 30, 20, 12, 0),
         r"generative|artificial intelligence|\bAI\b|machine learning": (0, 10, 30, 37, 48), "GLP-1|obesity|weight.loss|semaglutide": (0, 0, 0, 0, 0)}
NOTE, DURW = {}, {}
D0 = v0["why"][v0["why"].index("DURABLE, risk 2:"):]
NOCYC = "does not call the business cyclical (it uses the word of homebuilding, 'Homebuilding has typically been a cyclical leading indicator')"
assert D0.count(NOCYC) == 1
for j, k in enumerate(K):
    text = " ".join(lines(F[k]))
    for t in (BIZ[k], LIST[k], RISK):
        quote(F[k], t)
    n = {w: len(re.findall(w, text, re.I)) for w in COUNT}
    assert all(n[w] == c[j] for w, c in COUNT.items()), (k, n, "a changed use of a theme word needs its own reading")
    anti = len(re.findall("counter-? ?cyclical", text, re.I))
    if k == 2025:
        assert n["cyclical"] == anti
        DURW[k] = D0.replace(NOCYC, "does not call the business cyclical (the word is in it only of a countercyclical capital buffer and adjustment)")
    else:
        DURW[k] = D0.replace(NOCYC, f"does not call the business cyclical (it uses the word of {CYC[k][0]}, '{quote(F[k], CYC[k][1])}'"
                             + (", '" + quote(F[k], HB) + "')" if k == 2021 else ")"))
    assert n["cyclical"] - anti == {2021: 2, 2022: 1, 2023: 1, 2024: 1, 2025: 0}[k], (k, n["cyclical"], anti)
    cloud = f"the FY{k} 10-K uses the word of its own systems and its vendors' ('{quote(F[k], CLOUDQ)}'), not of a rival to its business"
    bios = "two directors' biographies" if k == 2021 else "a director's biography"
    assert "with a focus on crypto currencies and blockchain" in text and ("Blockchain Luxembourg SA" in text) == (k == 2021), k
    assert k > 2023 or re.search(r"risk management, trading, debt syndication and e-commerce", text), k
    assert k != 2024 or "Rivian Automotive, Inc., an electric vehicle manufacturer" in text
    t = {"ECOMMERCE": f"the FY{k} 10-K has the word only in an executive's biography" if k < 2024 else f"the FY{k} 10-K never uses the word",
         "STREAMING": f"the FY{k} 10-K never uses the word",
         "EV": f"the FY{k} 10-K names no electric vehicle and no car maker" if k != 2024 else "the FY2024 10-K has the word only in a biography",
         "CRYPTO": f"the FY{k} 10-K has the words only in {bios}",
         "ENERGY_TRANSITION": f"the FY{k} 10-K names no oil, natural gas or coal" + (
             f"; it names climate change as a risk to its business ('{quote(F[k], CLIM[k])}')" if k in CLIM else ", nor climate change"),
         # GENAI is live from 2022-11-30 (the FY2021 10-K is then in force), GLP1 from 2023-08-08 (the FY2022 10-K)
         "GENAI": f"the FY{k} 10-K never names artificial intelligence" if k == 2021 else
                  f"the FY{k} 10-K names artificial intelligence as a tool and an operational and security risk ('{quote(F[k], AIQ[k])}'), not as a substitute for its guaranty"}
    if k >= 2022:
        t["GLP1"] = f"the FY{k} 10-K names no such drug"
    NOTE[k] = (cloud, t)


def vintage(k):
    """The ten fiscal years to k: each from the latest 10-K that reports it, else the 2008-2021 sheet's last vintage."""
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
    norm_ = v0["normalization"]
    if k >= 2022:
        norm_ += "; FY22" + (f" to FY{k % 100:02d} print" if k > 2022 else " prints") + " $0.00 and " + ("have" if k > 2022 else "has") + " no P/E"
        norm_ += "; credit costs are the provision for credit losses alone, because foreclosed property has no row of its own from the FY2022 10-K"
    if k >= 2024:
        norm_ += "; administrative expenses are without the other administrative expenses that the FY2024 10-K moves to other lines"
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
COL.update({q: (4, 5, None) for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024")}, **{"Q4 2025": (0, 1, None)})
for q in QS:
    f = FR[q]
    qn, y = int(q[1]), int(q[3:])
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and len(cells(x)) >= 5)
    name = lambda n_, y_: (f"{n_}Q{y_ % 100:02d}", f"Q{n_}{y_ % 100:02d}", f"Q{n_} {y_}", f"{n_}Q{y_}")
    head = next(x for x in reversed(lines(f)[max(0, i - 4):i]) if "Variance" in x or "Change" in x or "$" in x).split("|")[1:]
    head = [h.strip() for h in head]
    want = [(qn, y), (qn - 1, y) if qn > 1 else (4, y - 1), (qn, y - 1)]
    for c, w_ in zip(COL[q], want):
        assert c is None or head[c] in name(*w_), (q, head, c, w_)
    CHECK.setdefault(f, []).append(lines(f)[i - 1])
    g = lambda rx: (lambda r: (r[0], cells(r[0])))(row(f, rx, 3, i, i + 24))
    r_ = {"nii": g(r"Net interest income \|"), "fo": g(r"Fee and other income \|"), "rev": g(r"Net revenues \|"),
          "credit": g(r"(Credit-related income \(expense\)|Benefit \(provision\) for credit losses|\(Provision\) benefit for credit losses|Provision for credit losses) \|"),
          "admin": g(r"Administrative expenses(\(\d\))? \|"), "pretax": g(r"Income before federal income taxes \|")}
    for c in [c for c in COL[q] if c is not None]:
        assert abs(r_["nii"][1][c] + r_["fo"][1][c] - r_["rev"][1][c]) <= 1, (q, c)
    col = lambda c: dict(revenue=r_["rev"][1][c], credit=-r_["credit"][1][c], admin=-r_["admin"][1][c], pretax=r_["pretax"][1][c])
    RT[q] = dict(cur=col(COL[q][0]), prv=col(COL[q][1]), ago=None if qn == 4 else col(COL[q][2]), rows={m: x[0] for m, x in r_.items()})
# a fourth-quarter release prints no year-ago quarter: it is the 'quarter before' of that year's first-quarter release (the 2008-2009 rule)
qr = {m: cells(QP["Q1 2021"]["rows"][m])[1] for m in ("rev", "credit", "admin", "pretax")}
RT["Q4 2021"]["ago"] = dict(revenue=qr["rev"], credit=-qr["credit"], admin=-qr["admin"], pretax=qr["pretax"])
r0 = QP["Q4 2020"]["raw"]
assert RT["Q4 2021"]["ago"] == dict(revenue=r0["revenue_m"], credit=r0["credit_m"], admin=r0["admin_m"], pretax=r0["pretax_m"]), (RT["Q4 2021"]["ago"], r0)
for y in (2022, 2023, 2024, 2025):
    RT[f"Q4 {y}"]["ago"] = dict(RT[f"Q1 {y}"]["prv"])
# the Q4 2022 release's credit line is the provision alone, without foreclosed property. The year-ago quarter on that basis: the year 2021 in the
# FY2022 10-K less its first nine months in the Q3 2022 10-Q
x9, v9 = row(FQ["Q3 2022"], r"Benefit \(provision\) for credit losses \|", 4, first(FQ["Q3 2022"], r"^Total administrative expenses \|") - 15)
f9, w9 = row(FQ["Q3 2022"], r"Foreclosed property income \(expense\) \|", 4, first(FQ["Q3 2022"], r"^Total administrative expenses \|"))
c21 = -ANN[2022]["credit"][2021] - v9[3]
assert (v9[3], c21) == (4290, 840) and -RT["Q4 2022"]["ago"]["credit"] == 912 == c21 + (-33 - w9[3]), (v9, w9, c21)
RT["Q4 2022"]["ago"]["credit"] = -c21
RT["Q4 2022"]["rows"]["year_ago"] = " / ".join((ANN[2022]["rows"]["credit"][0], x9, f9))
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
    x, v = row(fd, r"Seriously delinquent \(“SDQ”\):? \|", 3)
    DLQ[q] = (x, v[0], v[1] if qn == 4 else v[2])
    if qn == 4:     # no 10-K of the range prints quarters: the year's income for the common stock less its first nine months, over the year's shares
        x9, v9 = row(FQ[f"Q3 {y}"], r"Net income( \(loss\))? attributable to common stockholders \|", 4)
        c4 = ANN[y]["common"][y] - v9[2]
        EPSQ[q], SHQ[q] = (f"{ANN[y]['rows']['common'][2]} / {x9}", abs(round(c4 / SH[y][1][y], 2)), c4), (SH[y][0], SH[y][1][y])
        assert EPSQ[q][1] == 0.0 and abs(c4) < 0.005 * SH[y][1][y], (q, c4)
        continue
    L = lines(FR[q])
    e = [x for x in L if re.match(r"Diluted \|", x) and len(nums(x)) in (2, 4) and abs(nums(x)[0]) < 50][0]
    w = [x for x in L if re.match(r"Diluted \|", x) and len(nums(x)) in (2, 4) and nums(x)[0] > 900][0]
    CHECK.setdefault(FR[q], []).extend([e, w])
    EPSQ[q], SHQ[q] = (e, nums(e)[0], nums(e)[1]), (w, nums(w)[0])
for q in QS:                                        # every year-ago rate and EPS equals the one printed a year before
    b = f"{q[:3]}{int(q[3:]) - 1}"
    d0, e0 = (DLQ[b][1], EPSQ[b][1]) if b in DLQ else (QP[b]["delinquency"], QP[b]["eps_q"])
    assert DLQ[q][2] == d0, (q, DLQ[q], d0)
    if q[1] != "4":
        assert EPSQ[q][2] == e0, (q, EPSQ[q], e0)

_t = lambda s: "a net worth of " + s
UNTIL = ", retained until it meets the capital rule's requirements"
NW = {"Q4 2021": ("47.4", "net worth reaching ${} billion as of December 31, 2021"), "Q1 2022": ("51.8", "net worth reaching ${} billion as of March 31, 2022"),
      "Q2 2022": ("56.4", "net worth reaching ${} billion as of June 30, 2022"), "Q3 2022": ("58.8", "net worth reaching ${} billion as of September 30, 2022"),
      "Q4 2022": ("60.3", "net worth reaching ${} billion as of December 31, 2022"), "Q1 2023": ("64.0", "net worth reaching ${} billion as of March 31, 2023"),
      "Q2 2023": ("69.0", "net worth reaching ${} billion as of June 30, 2023"), "Q3 2023": ("73.7", "net worth reaching ${} billion as of September 30, 2023"),
      "Q4 2023": ("77.7", "net worth reaching ${} billion as of December 31, 2023"), "Q1 2024": ("82.0", "net worth reaching ${} billion as of March 31, 2024"),
      "Q2 2024": ("86.5", "net worth reaching ${} billion as of June 30, 2024"), "Q3 2024": ("90.5", "net worth reaching ${} billion as of September 30, 2024"),
      "Q4 2024": ("94.7", "net worth reaching ${} billion as of December 31, 2024"), "Q1 2025": ("98.3", "net worth reaching ${} billion as of March 31, 2025"),
      "Q2 2025": ("101.6", "Grew net worth to ${} billion"), "Q3 2025": ("105.5", "net worth increased to ${} billion."),
      "Q4 2025": ("109.0", "increased its net worth to ${} billion as of December 31, 2025"), "Q1 2026": ("112.7", "increased its net worth to ${} billion as of March 31, 2026"),
      "Q2 2026": ("116.5", "increased its net worth to ${} billion as of June 30, 2026"), "Q3 2026": ("119.6", "increased its net worth to ${} billion as of September 30, 2026")}
CAP = {q: ([w.format(v)], _t(f"${v}B at the end of {q}{UNTIL}")) for q, (v, w) in NW.items()}
WORDS = {
    "Q4 2021": ["Net income increased $10.4 billion in 2021, compared with 2020 driven primarily by a shift from credit-related expense to credit-related income, higher net "
                "interest income, and a shift from fair value losses to fair value gains."],
    "Q1 2022": ["Credit-related expense in the first quarter of 2022 was driven primarily by increases in actual and projected interest rates related to a population of "
                "previously modified loans."],
    "Q2 2022": ["Credit-related expense for the second quarter was driven in part by an increase in interest rates that was partially offset by home price growth."],
    "Q3 2022": ["Credit-related expense for the third quarter was primarily driven by lower actual and projected home prices during the quarter."],
    "Q4 2022": ["Net income decreased $9.3 billion in 2022, compared with 2021, primarily driven by a $11.4 billion shift from benefit for credit losses to provision for credit "
                "losses and a $1.6 billion shift from investment gains to investment losses, partially offset by a $1.1 billion increase in fair value gains."],
    "Q1 2023": ["Net income increased $2.3 billion in the first quarter of 2023, compared with the fourth quarter of 2022, primarily driven by a $3.2 billion decrease in "
                "provision for credit losses.",
                "The company expects the credit performance of the loans in its single-family guaranty book of business will decline compared to recent performance, which could lead "
                "to an increase in the single-family serious delinquency rate later this year."],
    "Q2 2023": ["The benefit for credit losses for the second quarter of 2023 was driven by a single-family credit benefit, partially offset by a modest multifamily provision."],
    "Q3 2023": ["Net income decreased $295 million in the third quarter of 2023, compared with the second quarter of 2023, primarily driven by a decrease in benefit for credit "
                "losses, partially offset by an increase in fair value gains."],
    "Q4 2023": ["Net income increased $4.5 billion in 2023 compared with 2022, primarily driven by a $7.9 billion shift to a benefit for credit losses in 2023 from provision for "
                "credit losses in 2022."],
    "Q1 2024": ["The benefit for credit losses in the first quarter of 2024 reflects a $335 million single-family benefit for credit losses, partially offset by a $155 million "
                "multifamily provision for credit losses."],
    "Q2 2024": ["The benefit for credit losses in the second quarter of 2024 reflects a $548 million single-family benefit for credit losses, partially offset by a $248 million "
                "multifamily provision for credit losses."],
    "Q3 2024": ["Net income decreased $440 million in the third quarter of 2024 compared with the second quarter of 2024, primarily driven by a decrease in fair value gains and a "
                "decrease in benefit for credit losses."],
    "Q4 2024": ["The single-family serious delinquency rate increased to 0.56% as of December 31, 2024 from 0.55% as of December 31, 2023."],
    "Q1 2025": ["The single-family serious delinquency rate remained flat at 0.56% as of March 31, 2025 compared to December 31, 2024."],
    "Q2 2025": ["Recorded provision for credit losses of $946 million, primarily reflecting lower actual and projected home price growth"],
    "Q3 2025": ["Provision for credit losses of $338 million, largely attributable to single-family provision reflecting the loans we acquired during the period."],
    "Q4 2025": ["$141 million reduction in non-interest expenses from 2024, including a $40 million reduction in administrative expenses"],
    "Q1 2026": ["Administrative expenses fell 19% from prior quarter, reflecting cost-cutting actions and enhanced operational efficiency"],
    "Q2 2026": ["Single-family serious delinquency rate remained unchanged at 0.58% as of June 30, 2026, compared with prior quarter end."],
    "Q3 2026": ["The single-family provision primarily reflects higher actual and projected interest rates, newly acquired loans, and newly delinquent loans.",
                "Single-family serious delinquency rate increased to 0.62% as of Sep. 30, 2026, compared with 0.58% as of prior quarter end."]}
ALONE = "Q4 2022"       # from this print the credit line is the provision alone
OWN = {   # the builder's own words where a print's basis changed
    "Q4 2022": ("credit costs are the provision for credit losses alone in this print, for both quarters: foreclosed property has moved into other expenses. The year-ago quarter's "
                "$840M benefit is the year 2021 in the FY2022 10-K less its first nine months in the Q3 2022 10-Q"),
    "Q4 2024": ("administrative expenses are salaries and employee benefits with professional services, technology and occupancy in this print (2023 is $3,445M on that basis, "
                "$3,604M as first printed). No filing gives the year-ago quarter on it, so that quarter stands as first printed")}


def credit_words(q, x, x0):
    """Credit costs in words: an expense, or income where a benefit outweighs it."""
    w = lambda v: mm(v) if v >= 0 else f"an income of {mm(-v)}"
    return (f"credit-related expenses ({'provision for credit losses plus foreclosed property expense' if QS.index(q) < QS.index(ALONE) else 'provision for credit losses'}) "
            f"{w(x)} vs {w(x0)}")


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
    # the year-ago quarter's own sources: the first-quarter release that prints it, the report with its EPS, and the nine months of this year
    extra = [sid]
    if qn == 4:
        extra += ([QP["Q1 2021"]["source"], QP["Q4 2020"]["extra_sources"][0], QP["Q3 2021"]["extra_sources"][0]] if fy == 2021 else
                  [S[f"Q1 {fy}"], S[f"K{fy - 1}"], S[f"TQ3 {fy}"]])
        assert SRC[extra[-1]]["title"] == f"Fannie Mae Q3 {fy} 10-Q", extra
    treas = "after the amounts attributable to Treasury's senior preferred stock"
    prints.append(dict(
        quarter=q, fy=fy, q=qn, published=pub, source=S[q], extra_sources=extra, release=f"{rd:%b} {rd.day}",
        release_time=f"before the open on {rd:%b} {rd.day}: 8-K {filed}", period_end=f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn],
        raw=raw, **der, delinquency=d1, sales_b=round(raw["revenue_m"] / 1000, 3), eps_q=e1, eps_q_prior=e0, diluted_shares_m=SHQ[q][1], capital=CAP[q][1],
        sales_note=f"net revenues {mm(raw['revenue_m'])} vs {mm(raw['revenue_prior_m'])} a year earlier, {mm(raw['revenue_prev_q_m'])} the quarter before",
        credit_note=f"{credit_words(q, raw['credit_m'], raw['credit_prior_m'])}; conventional single-family serious delinquency rate {d1:.2f}% vs {d0:.2f}% a year earlier",
        eps_note=(f"diluted EPS {ep(e1)} vs {ep(e0)}, " + (f"the year's income for the common stock less its first nine months ({mm(EPSQ[q][2] + 0.0)}) over the year's shares"
                                                           if qn == 4 else "as the release prints it") + f", {treas}"),
        shares_note=(f"diluted shares {SHQ[q][1]:,.0f}M (with the shares under Treasury's warrant); administrative expenses {mm(raw['admin_m'])} vs "
                     f"{mm(raw['admin_prior_m'])}"),
        note="; ".join([f"'{w}'" for w in words] + ([OWN[q]] if q in OWN else [])),
        next_print=f"Q{qn % 4 + 1} {fy + (qn == 4)} print (the quarter ends in {Q_END[qn % 4 + 1]})",
        rows=dict(**r_["rows"], delinquency=DLQ[q][0], eps=EPSQ[q][0], shares=SHQ[q][0], capital=" / ".join(CAP[q][0]))))

# ── notices, text only ─────────────────────────────────────────────────────────────────────────────
D25 = doc(LET25, "8-K__")
pubd = lambda k: SRC[S[k]]["published"]
NOAMT = "no amounts would be available to distribute as dividends to common or preferred stockholders (other than to Treasury as the holder of the senior preferred stock)."
LIQ = {2021: "The aggregate liquidation preference of the senior preferred stock was $163.7 billion as of December 31, 2021.",
       2022: "The aggregate liquidation preference of the senior preferred stock was $180.3 billion as of December 31, 2022.",
       2023: "The aggregate liquidation preference of the senior preferred stock was $195.2 billion as of December 31, 2023",
       2024: "The aggregate liquidation preference of the senior preferred stock was $212.0 billion as of December 31, 2024",
       2025: "The aggregate liquidation preference of the senior preferred stock was $227.0 billion as of December 31, 2025"}
SHORT = {2022: "we had a $258 billion shortfall of our available capital (deficit) to this requirement.",
         2023: "we had a $243 billion shortfall of our available capital (deficit) to our required risk-based adjusted total capital level (including buffers).",
         2024: "we had a $227 billion shortfall to our risk-based adjusted total capital requirement, including buffers, of $190 billion, as we had an available capital deficit of $37 billion.",
         2025: "our available capital for purposes of our risk-based adjusted total capital requirement was a deficit of $22 billion, resulting in a $215 billion shortfall to our "
               "risk-based adjusted total capital requirement, including buffers, of $193 billion."}
FUT = {2024: ("The conservatorship has been in place since 2008, is indefinite in duration, and the timing, conditions and likelihood of our emerging from conservatorship are uncertain.",
              "Actions taken in connection with the termination of our conservatorship could substantially dilute or eliminate any value associated with our existing common stock and "
              "preferred stock."),
       2025: ("Actions taken by the conservator or by a receiver could substantially dilute or eliminate any value associated with our existing common stock and preferred stock.",
              "In recent months, the Administration has made public comments suggesting it is considering various options for the future of Fannie Mae and Freddie Mac.")}
for k, t in {2022: "Exercise of the Treasury warrant would substantially dilute the investment of current shareholders."}.items():
    quote(F[k], t)
G1 = quote(D25, "As modified, Article 5.3 now requires Treasury’s prior written consent for the termination of our conservatorship in all cases other than a mandatory receivership.")
G2 = quote(D25, "FHFA and Treasury agreed to complete certain actions prior to the termination of the conservatorship of Fannie Mae or Freddie Mac")
G3 = quote(D25, "The January 2025 Letter Agreement removed the restrictive covenants in the SPSPA that had previously been suspended by a September 14, 2021 letter agreement.")
M1 = quote(F[2025], "In January 2026, FHFA increased the prior limitation on our agency MBS investments to allow us to further support the secondary mortgage market, while generating "
                    "viable economic returns.")
J1 = quote(FQ["Q3 2023"], "$491 million of expense attributable to a jury verdict and an award of prejudgment interest for Fannie Mae preferred shareholders in two cases consolidated for "
                          "trial in the U.S. District Court for the District of Columbia.")
J2 = quote(FQ["Q2 2026"], "affirmed the district court’s final judgment")
J3 = quote(FQ["Q3 2026"], "On October 16, 2026, the D.C. Circuit denied the petition.")
J4 = quote(FQ["Q3 2026"], "Defendants may seek review by the U.S. Supreme Court by filing a petition within 90 days of the D.C. Circuit’s denial.")
notices = [dict(topic="earnings", published=PUBK[k], source=S[f"K{k}"],
                text=(f"on the terms of Treasury's senior preferred stock the company says '{quote(F[k], NOAMT)}' (FY{k} 10-K); "
                      + (f"the $0.01 for {k} is what its statement of operations attributes to them" if k == 2021 else
                         f"its statement of operations attributes $0.00 a share for {k} to them")
                      + f". '{quote(F[k], LIQ[k])}'")) for k in K]
notices += [dict(topic="capital", published=PUBK[k], source=S[f"K{k}"],
                 text=f"against the regulator's capital framework, which does not bind it in conservatorship, at the end of {k} '{quote(F[k], t)}' (FY{k} 10-K)") for k, t in SHORT.items()]
notices += [dict(topic="future", published=PUBK[k], source=S[f"K{k}"], text=" ".join(f"'{quote(F[k], x)}'" for x in t) + f" (FY{k} 10-K)") for k, t in FUT.items()]
notices += [
    dict(topic="litigation", published=pubd("TQ3 2023"), source=S["TQ3 2023"], text=f"the third quarter of 2023 holds '{J1}' (Q3 2023 10-Q)"),
    dict(topic="litigation", published=pubd("TQ2 2026"), source=S["TQ2 2026"],
         text=f"an appeals court '{J2}' for the preferred stockholders in the two cases on the third amendment, for which the company recognized $495 million in 2023 (Q2 2026 10-Q)"),
    dict(topic="litigation", published=pubd("TQ3 2026"), source=S["TQ3 2026"],
         text=f"in the two cases on the third amendment, won by the preferred stockholders and affirmed on appeal, the defendants asked for a rehearing: '{J3}' '{J4}' (Q3 2026 10-Q)"),
    dict(topic="commitment", published=pubd("LET25"), source=S["LET25"],
         text=(f"a letter agreement with Treasury of 2025-01-02: '{G1}' In a side letter '{G2}'. The rise of the liquidation preference with net worth, agreed in January 2021, "
               "is not among the changes it lists (8-K of 2025-01-07)")),
    dict(topic="restrictions", published=pubd("LET25"), source=S["LET25"], text=f"the limits on what the company may buy that were suspended in September 2021 are gone: '{G3}' (8-K of 2025-01-07)"),
    dict(topic="restrictions", published=PUBK[2025], source=S["K2025"], text=f"on what the company may hold: '{M1}' (FY2025 10-K)")]
quote(FQ["Q2 2026"], "We recognized $495 million in 2023 related to the jury verdict and estimated prejudgment interest through December 31, 2023")
# 2026: the common stock's income is no longer near zero. It is the other comprehensive loss, which lowers net worth and so Treasury's part, not net income
for q, per in (("Q1 2026", "first"), ("Q2 2026", "second"), ("Q3 2026", "third")):
    f = FQ[q]
    i = next(j for j, x in enumerate(lines(f)) if re.match(r"Net interest income \|", x) and any("weighted-average common shares" in z.lower() for z in lines(f)[j:j + 45]))
    n_, o_, t_, c_ = (row(f, rx, 2, i, i + 40)[1][0] for rx in (r"Net income \|", r"Other comprehensive (income \(loss\)|loss) \|",
                      r"Dividends distributed or amounts attributable to senior preferred stock \|", r"Net income( \(loss\))? attributable to common stockholders \|"))
    assert n_ + t_ == c_ == -o_ > 0, (q, n_, o_, t_, c_)
    notices.append(dict(topic="oci", published=pubd("T" + q), source=S["T" + q],
                        text=(f"the {ep(EPSQ[q][1])} a share of the {per} quarter of 2026 is {mm(c_)}: net income of {mm(n_)} less {mm(-t_)}, the rise in net worth that is attributed to "
                              f"Treasury. The gap is the quarter's other comprehensive loss of {mm(-o_)}, not a payment to common stockholders ({q} 10-Q)")))
notices.sort(key=lambda x: x["published"])
assert (pubd("LET25"), pubd("TQ3 2023")) == ("2025-01-08", "2023-10-31"), pubd("LET25")

new = copy.deepcopy(old)
new["sources"] = SRC
new["history_vintages"] += V
new["prints"] += prints
new["notices"] += notices
new["price_basis_2022_2026"] = (
    "Yahoo's FNMA series is the common stock, over the counter throughout. No 10-K of these years prints a price table. The five covers (FY2021 to FY2025) give the market value of the "
    "common stock held by non-affiliates at the last June close; Yahoo's close times the 1,158,087,567 shares outstanding gives each of them to its last printed digit.")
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
with open(A.checklist or os.path.join(SP, "checklist_fnma_2226.json"), "w", encoding="utf-8") as fh:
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
