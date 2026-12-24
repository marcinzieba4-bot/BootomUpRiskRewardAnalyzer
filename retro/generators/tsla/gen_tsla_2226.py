#!/usr/bin/env python3
"""Extend retro/facts/TSLA.json to 2022-2026 from Tesla's own filings (retro/README.md, "TSLA 2022-2026"). Reads the sheet gen_tsla.py writes,
takes its own additions out again (a second run gives the same file) and asserts that every fact of 2008-2021 is unchanged.

    python3 retro/tools/edgar.py fetch 1318605 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-K/A 10-Q 8-K 8-K/A   # after gen_tsla.py's downloads
    python3 -I retro/generators/tsla/gen_tsla_2226.py --filings <dir>       # retro/facts/TSLA.json and <dir>/checklist_tsla_2226.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_tsla_2226.json

What it adds: 20 prints (Q4 2021 to Q3 2026), the FY2021-FY2025 10-K vintages, the Q4 updates' years, the 10-Qs' interims, the outlook statements
(none gives revenue, EPS or a margin in numbers), 20 delivery releases, the three-for-one split, the 10-Ks' words.
The updates of Q4 2021 to Q1 2023 print their tables as images: IMG holds the figures transcribed once from the slides (named there), each asserted
against the text of the 10-Q or 10-K of the same period. From Q2 2023 the updates' tables are text and are read from their rows, then checked
the same way. Rule T is not touched: the thresholds were frozen on the filings public on 2021-01-29.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "TSLA.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
LAST_BASE, CUT, CIK = "2021-12-31", "2026-12-18", 1318605
BASE_SHA = "789d6f092a0b773f965081a7a3cc25b01bddc957309cc527bbb40077d4a4c76c"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json"), encoding="utf-8"))}
_c = retro_tool.chart("^GSPC")
TDAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}

# ── the sheet of 2008-2021, unchanged ───────────────────────────────────────────────────────────────────────────────────────────────
with open(A.sheet, encoding="utf-8") as fh:
    F = json.load(fh)
for k in ("history_vintages", "q4_actuals", "interims", "listings", "company_names", "splits", "no_dividend", "dividends", "events", "non_gaap_basis",
          "prints", "guides", "deliveries"):
    F[k] = [x for x in F[k] if x["published"] <= LAST_BASE]
F["sources"] = {k: v for k, v in F["sources"].items() if v["published"] <= LAST_BASE}
sha = hashlib.sha256(json.dumps(F, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert sha == BASE_SHA, ("a fact of 2008-2021 changed", sha)
N0 = max(int(k[2:]) for k in F["sources"])


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


FLAT = {}


def flat(p):
    if p not in FLAT:
        FLAT[p] = norm(" ".join(lines(p)))
    return FLAT[p]


def quote(p, s):
    assert norm(s) in flat(p), (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").strip()
    if c in ("--", "—", "-"):
        return 0.0
    return -float(c.strip("()")) if c.startswith("(") else float(c)


def is_num(c):
    try:
        num(c)
        return True
    except ValueError:
        return False


def row(p, pattern, cols, start=0, nth=0):
    """The nth row from line `start` whose first cell matches `pattern` and which holds exactly `cols` numbers; it goes on the checklist."""
    k = 0
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if len(cells) < 2 or not re.fullmatch(pattern, cells[0]):
            continue
        body = [c for c in cells[1:] if c]
        if len(body) != cols or not all(is_num(c) for c in body):
            continue
        if k < nth:
            k += 1
            continue
        CHECK.setdefault(p, []).append(x)
        return [num(c) for c in body]
    raise AssertionError((p, pattern, cols, nth))


TOK = r"(?:\$ ?)?(?:\([\d,]+(?:\.\d+)?\)|[\d,]*\d(?:\.\d+)?|—|-)(?![\d%])"


def five(p, label, start, nth=0):
    """Five columns printed after a label in an update's table text (from Q2 2023), from character `start`; the string goes on the checklist."""
    m = list(re.finditer(rf"(?:{label})(?: ?\(\d\))*((?: {TOK}){{5}})(?= |$)", flat(p)[start:]))
    assert len(m) > nth, (p, label, nth)
    CHECK.setdefault(p, []).append(m[nth].group(0))
    v = [num(t) for t in re.findall(TOK, re.sub(r"\$ ", "$", m[nth].group(1)))]
    assert len(v) == 5, (p, label, v)
    return v


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert LAST_BASE < day and r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else "before the open" if (t.hour, t.minute) < (9, 30) else "during the session"
    if t.date().isoformat() not in TDAYS:
        when = "not a trading day"
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


# ── the documents read ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
UPD = {(2021, 4): "0001564590-22-002476", (2022, 1): "0001564590-22-014917", (2022, 2): "0001564590-22-026048", (2022, 3): "0001564590-22-034639",
       (2022, 4): "0001564590-23-000799", (2023, 1): "0001564590-23-005959", (2023, 2): "0000950170-23-033544", (2023, 3): "0001628280-23-034588",
       (2023, 4): "0000950170-24-007073", (2024, 1): "0000950170-24-046895", (2024, 2): "0001628280-24-032603", (2024, 3): "0001628280-24-043432",
       (2024, 4): "0001628280-25-002993", (2025, 1): "0001628280-25-018851", (2025, 2): "0001628280-25-035738", (2025, 3): "0001628280-25-045861",
       (2025, 4): "0001628280-26-003837", (2026, 1): "0001628280-26-026551", (2026, 2): "0001628280-26-049213", (2026, 3): "0001628280-26-066738"}
TENK = {2021: "0000950170-22-000796", 2022: "0000950170-23-001409", 2023: "0001628280-24-002390", 2024: "0001628280-25-003063", 2025: "0001628280-26-003952"}
DELIV = {(2021, 4): "0001564590-22-000009", (2022, 1): "0001564590-22-013264", (2022, 2): "0001564590-22-025153", (2022, 3): "0001564590-22-033053",
         (2022, 4): "0001564590-23-000002", (2023, 1): "0001564590-23-005126", (2023, 2): "0000950170-23-031241", (2023, 3): "0000950170-23-050938",
         (2023, 4): "0000950170-24-000282", (2024, 1): "0000950170-24-040274", (2024, 2): "0001628280-24-030714", (2024, 3): "0001628280-24-041816",
         (2024, 4): "0001628280-25-000007", (2025, 1): "0001628280-25-016070", (2025, 2): "0001628280-25-033842", (2025, 3): "0001628280-25-043530",
         (2025, 4): "0001628280-26-000016", (2026, 1): "0001628280-26-022956", (2026, 2): "0001628280-26-046717", (2026, 3): "0001628280-26-064366"}
SPLIT = "0001564590-22-028207"
TENQ = sorted(r[3] for r in FILINGS.values() if r[2] == "10-Q" and LAST_BASE < r[0] <= CUT)
assert len(TENQ) == 15
_accs = list(UPD.values()) + list(TENK.values()) + list(DELIV.values()) + [SPLIT] + TENQ
assert len(set(_accs)) == len(_accs)
SID = {a: f"TS{i}" for i, a in enumerate(sorted(_accs, key=lambda a: (published(a)[0], FILINGS[a][1])), N0 + 1)}
SOURCES = {}


def source(acc, p, title, supports):
    day, filed = published(acc)
    f = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    assert os.path.exists(p.replace(".rows.txt", ".htm")), p
    SOURCES[SID[acc]] = {"published": day, "filed": filed, "accession": acc, "title": title, "supports": supports,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{f}"}
    return SID[acc], day


def period(y, eps, rev, sh, **kw):
    return {"issuer": "Tesla, Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev, "eps_diluted": eps, "diluted_shares_m": sh, **kw}


ROWS = {"rev": ("Total revenues", 0), "auto": ("Total automotive revenues?", 0), "auto_cost": ("Total automotive cost of revenues", 0),
        "credits": ("Automotive regulatory credits", 0), "energy": ("Energy generation and storage", 0), "services": ("Services and other", 0),
        "opex": ("Total operating expenses", 0), "op": (r"Income \(loss\) from operations|Income from operations", 0),
        "pti": (r"Income \(loss\) before income taxes|Income before income taxes", 0),
        "tax": (r"Provision for income taxes|\(Benefit from\) provision for income taxes|Provision for \(benefit from\) income taxes", 0),
        "net": (r"Net income( \(loss\))? attributable to common stockholders", 0), "eps": ("Diluted", 0), "shares": ("Diluted", 1)}


def stmt(p, cols):
    """The first line of the consolidated statement of operations: its Revenues heading with a Total automotive revenue row of `cols` numbers."""
    L = lines(p)
    ok = lambda y: y.startswith("Total automotive revenue") and len([c for c in y.split("|")[1:] if c.strip()]) == cols and "%" not in y
    return next(i for i, x in enumerate(L) if x == "Revenues" and any(ok(y) for y in L[i:i + 14]))


# ── the 10-Ks: three years of statements each; earlier years carried from the 10-K that last reported them ──────────────────────────────
WANT = {2021: {2021: 4.90, 2020: 0.64, 2019: -0.98}, 2022: {2022: 3.62, 2021: 1.63, 2020: 0.21}, 2023: {2023: 4.30, 2022: 3.62, 2021: 1.63},
        2024: {2024: 2.04, 2023: 4.30, 2022: 3.62}, 2025: {2025: 1.08, 2024: 2.04, 2023: 4.30}}
NO_DIV = "We have never declared or paid cash dividends on our common stock."
RIVALS = "many established and new automobile manufacturers have entered or have announced plans to enter the market for electric and other alternative fuel vehicles"
DEMAND = "Our future growth and success are dependent upon consumers’ demand for electric vehicles and specifically our vehicles"
CYC = "an automotive industry that is generally competitive, cyclical and volatile"
BUSINESS = ("We design, develop, manufacture, sell and lease high-performance fully electric vehicles and energy generation and storage systems, and offer services "
            "related to our products.")
AI = "we are increasingly focused on products and services based on artificial intelligence, robotics and automation"
AI_RIVALS = "as well as the market for self-driving technology and other vehicle applications and software platforms"
WORDS = {
    2021: dict(industry=CYC, business=BUSINESS, ev_demand=DEMAND, ev_rivals=RIVALS, ai=AI, ai_rivals=AI_RIVALS,
               crypto="we invested certain of such cash in bitcoin and also accepted bitcoin as a form of payment for sales of certain of our products in specified "
                      "regions, subject to applicable laws, and suspended this practice in May 2021"),
    2022: dict(industry=CYC, business=BUSINESS, ev_demand=DEMAND, ev_rivals=RIVALS, ai=AI, ai_rivals=AI_RIVALS,
               crypto="In the first quarter of 2021, we invested an aggregate $1.50 billion in bitcoin."),
    2023: dict(industry=CYC, business=BUSINESS, ev_demand=DEMAND, ev_rivals=RIVALS, ai=AI, ai_rivals=AI_RIVALS,
               crypto="We currently account for all digital assets held as indefinite-lived intangible assets"),
    2024: dict(industry=CYC, business=BUSINESS, ev_demand=DEMAND, ev_rivals=RIVALS, ai=AI.replace("artificial intelligence", "AI"), ai_rivals=AI_RIVALS,
               crypto="remeasurement of our bitcoin digital assets to fair value in 2024"),
    2025: dict(industry="Sales of vehicles in the automotive industry tend to be cyclical in many markets, which may expose us to further volatility.",
               business="we design, develop, manufacture, sell and lease high-performance fully electric vehicles and energy generation and storage systems that increasingly "
                        "deliver AI-related and enhanced software and services to our customers",
               ev_demand="If the market for electric vehicles in general and Tesla vehicles in particular does not develop as we expect, develops more slowly than we expect, or "
                         "if demand for our vehicles decreases",
               ev_rivals=RIVALS, ai="We are focused on bringing artificial intelligence (“AI”) into the real world, through products and services like Full Self-Driving "
               "(“FSD”) (Supervised) and Robotaxi", ai_rivals="as well as the market for self-driving technology and services and other vehicle applications and software platforms",
               crypto="mark-to-market on our bitcoin digital assets")}
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
prev = F["history_vintages"][-1]
assert prev["fy_label"] == "FY2020"
K, KS, vintages, no_dividend = {}, {}, [], []
for fy, acc in TENK.items():
    p = K[fy] = path(acc, "10-K__*.rows.txt")
    s = stmt(p, 3)
    g = KS[fy] = {k: row(p, lab, 3, s, nth) for k, (lab, nth) in ROWS.items()}
    ys = [fy, fy - 1, fy - 2]
    assert g["eps"] == [WANT[fy][y] for y in ys], (fy, g["eps"])
    sid, day = source(acc, p, f"Tesla FY{fy} 10-K", "the consolidated statements of operations: revenues by line, income from operations, taxes, net income per share and its "
                      "weighted average shares for three years; Item 5: the dividend policy; Items 1, 1A and 7: the business, its industry, competition and digital assets, "
                      "capital expenditures")
    per = {str(y): period(y, g["eps"][i], g["rev"][i], g["shares"][i]) for i, y in enumerate(ys)}
    carried = {}
    for y, v in prev["periods"].items():
        if y not in per and int(y) > fy - 10:
            per[y] = v
            carried[y] = prev["carried_from"].get(y, prev["source"])
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy}", "periods": dict(sorted(per.items())), "carried_from": dict(sorted(carried.items()))}
    v["split_note"] = ("2019-2021 after the five-for-one split of 2020-08-31, as this 10-K reports them; the carried years as each earlier 10-K printed them" if fy == 2021 else
                       "the years from 2020 after the three-for-one split of 2022-08-25, as the 10-Ks since report them; the carried years before 2020 as each earlier 10-K "
                       "printed them")
    T = flat(p).lower()
    for w in ("our business is cyclical", "our business is highly cyclical", "e-commerce", "glp-1", "generative ai"):
        assert w not in T, (fy, w, "needs its reading first")
    assert ("bitcoin" in T) == (fy != 2023), fy
    v["words"] = {k: quote(p, x) for k, x in WORDS[fy].items()}
    if fy == 2023:
        v["words"]["crypto_what"] = "digital assets"
    v["no_dividend_quote"] = quote(p, NO_DIV)
    no_dividend.append({"published": day, "source": sid, "quote": NO_DIV})
    hy = [y for y in sorted(per) if int(y) >= 2020]
    assert all(per[y]["eps_diluted"] > 0 for y in hy) and [int(y) for y in hy] == list(range(2020, fy + 1))
    v.update(eps_normalized={y: per[y]["eps_diluted"] for y in hy}, revenue_usd_b={y: round(per[y]["revenue_m"] / 1000, 3) for y in hy},
             diluted_shares_m={y: per[y]["diluted_shares_m"] for y in hy},
             prev_fy_op_margin=round(g["op"][0] / g["rev"][0] * 100, 2), prev_fy_sales_growth=pct(g["rev"][1], g["rev"][0]),
             check_pretax_margin=round(g["pti"][0] / g["rev"][0] * 100, 2), tax_rate=round(g["tax"][0] / g["pti"][0], 4),
             groups=[[n, round(g[k][0] / 1000, 3), pct(g[k][1], g[k][0])] for n, k in (("Automotive", "auto"), ("Energy generation and storage", "energy"),
                                                                                    ("Services and other", "services"))],
             groups_basis=f"FY{fy} revenues (the 10-K's statement of operations)",
             normalization=f"GAAP diluted EPS of FY2020-FY{fy}; the years before FY2020 are losses per share, before the history (a loss has no P/E)",
             history_start_note="the history and the P/E window start with FY2020, the first year with income (the MU, NEM and MRNA rule)")
    if fy >= 2023:
        v["normalization"] += ("; FY2023 includes the one-time $5,927M release of a deferred tax valuation allowance, less than the $9,070M the year earned without it, so it stays "
                               "at GAAP (method r2's mirror test)")
    assert sum(g[k][0] for k in ("auto", "energy", "services")) == g["rev"][0]
    vintages.append(v)
    prev = v
quote(K[2023], "This included a one-time non-cash tax benefit of $5.93 billion for the release of valuation allowance on certain deferred tax assets.")
assert KS[2023]["net"][0] == 14997 and KS[2023]["tax"][0] == -5001

# ── the 10-Qs: year-to-date periods, and the statements the updates are checked against ────────────────────────────────────────────────
interims, QP, QS = [], {}, {}
for acc in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    m = re.search(r"For the quarterly period ended (\w+) (\d+), (\d{4})", " ".join(lines(p)[:60]))
    fy, q = int(m.group(3)), {"March": 1, "June": 2, "September": 3}[m.group(1)]
    QP[(fy, q)] = p
    n = 2 if q == 1 else 4
    s = stmt(p, n)
    g = QS[(fy, q)] = {k: row(p, lab, n, s, nth) for k, (lab, nth) in ROWS.items()}
    sid, day = source(acc, p, f"Tesla Q{q} {fy} 10-Q", "the consolidated statement of operations: total revenues and net income per share for the quarter and the year to date; "
                      "the capital expenditures the company expects")
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": g["eps"][0], "ytd_eps_diluted": g["eps"][-2],
                     "prior_ytd_eps_diluted": g["eps"][-1]})
interims.sort(key=lambda i: i["published"])

# ── the updates: figures ────────────────────────────────────────────────────────────────────────────────────────────────────────────
# transcribed from the slides (financial summary, operational summary, statement of operations); Q3 2022 to Q1 2023 also the revenue text and the outlook
IMG = {
    (2021, 4): dict(slides=("slide-d3xf3rmixic.jpg", "slide-l2yjg5me1hh.jpg", "slide-gglk22dtkeu.jpg"), rev=(17719, 10744), auto=(15967, 9314), auto_cost=(11085, 7070),
                    credits=(314, 401), energy=(688, 752), services=(1064, 678), opex=(2234, 1491), op=(2613, 575), pti=(2635, 379), tax=(292, 83), net=(2321, 270),
                    eps=(2.05, 0.24), eps_ng=2.54, shares=(1135, 1124), deliveries=(308650, 180667), production=305840, cash=17576),
    (2022, 1): dict(slides=("slide-uaw4imv3qiq.jpg", "slide-tl5b4d2flpu.jpg", "slide-xfubvxzwnbw.jpg"), rev=(18756, 10389), auto=(16861, 9002), auto_cost=(11322, 6617),
                    credits=(679, 518), energy=(616, 494), services=(1279, 893), opex=(1857, 1621), op=(3603, 594), pti=(3626, 533), tax=(346, 69), net=(3318, 438),
                    eps=(2.86, 0.39), eps_ng=3.22, shares=(1157, 1133), deliveries=(310048, 184877), production=305407, cash=17505),
    (2022, 2): dict(slides=("slide-vvkjgrfvste.jpg", "slide-vtpkvk1cihh.jpg", "slide-wcvhu2baw4g.jpg"), rev=(16934, 11958), auto=(14602, 10206), auto_cost=(10521, 7307),
                    credits=(344, 354), energy=(866, 801), services=(1466, 951), opex=(1770, 1572), op=(2464, 1312), pti=(2474, 1293), tax=(205, 115), net=(2259, 1142),
                    eps=(1.95, 1.02), eps_ng=2.27, shares=(1155, 1119), deliveries=(254695, 201304), production=258580, cash=18324),
    (2022, 3): dict(slides=("slide-ajb13eh5gsf.jpg", "slide-g0wjiuecmje.jpg", "slide-ex3fu2ycsiz.jpg", "slide-p1kij5k4y4g.jpg", "slide-rgobbzj442v.jpg"), rev=(21454, 13757),
                    auto=(18692, 12057), auto_cost=(13480, 8384), credits=(286, 279), energy=(1117, 806), services=(1645, 894), opex=(1694, 1656), op=(3688, 2004),
                    pti=(3636, 1882), tax=(305, 223), net=(3292, 1618), eps=(0.95, 0.48), eps_ng=1.05, shares=(3468, 3369), deliveries=(343830, 241391),
                    production=365923, cash=21107),
    (2022, 4): dict(slides=("slide-g0lictaep2w.jpg", "slide-v55xcuhkyap.jpg", "slide-4ml2ttp0deh.jpg", "slide-zbzgvhvb3ng.jpg", "slide-srqbnxnaosg.jpg"), rev=(24318, 17719),
                    auto=(21307, 15967), auto_cost=(15785, 11085), credits=(467, 314), energy=(1310, 688), services=(1701, 1064), opex=(1876, 2234), op=(3901, 2613),
                    pti=(3983, 2635), tax=(276, 292), net=(3687, 2321), eps=(1.07, 0.68), eps_ng=1.19, shares=(3471, 3406), deliveries=(405278, 308650),
                    production=439701, cash=22185),
    (2023, 1): dict(slides=("slide-rf0gtjemnga.jpg", "slide-jlqgg1zqzwk.jpg", "slide-nguguiarjdy.jpg", "slide-jbwvetud250.jpg", "slide-yuofp5e1gvf.jpg"), rev=(23329, 18756),
                    auto=(19963, 16861), auto_cost=(15755, 11322), credits=(521, 679), energy=(1529, 616), services=(1837, 1279), opex=(1847, 1857), op=(2664, 3603),
                    pti=(2800, 3626), tax=(261, 346), net=(2513, 3318), eps=(0.73, 0.95), eps_ng=0.85, shares=(3468, 3472), deliveries=(422875, 310048),
                    production=440808, cash=22402)}
# the Q4 updates' annual financial summaries printed as images: the year and the year before
IMG_Y = {2021: dict(slides=("slide-pf1omgq0axi.jpg",), auto=(47232, 27236), rev=(53823, 31536), op=(6523, 1994), net=(5519, 721), eps=(4.90, 0.64), eps_ng=6.78),
         2022: dict(slides=("slide-wvikf2frfwd.jpg",), auto=(71462, 47232), rev=(81462, 53823), op=(13656, 6523), net=(12556, 5519), eps=(3.62, 1.63), eps_ng=4.07)}
LAB = {"rev": "Total revenues", "auto": "Total automotive revenues", "auto_cost": "Total automotive cost of revenues", "credits": "Automotive regulatory credits",
       "energy": "Energy generation and storage", "services": "Services and other", "opex": "Total operating expenses", "op": "INCOME FROM OPERATIONS",
       "pti": "INCOME BEFORE INCOME TAXES", "tax": "(?:Provision for|Provision for \\(benefit from\\)|\\(Benefit from\\) provision for) income taxes",
       "net": "NET INCOME ATTRIBUTABLE TO COMMON STOCKHOLDERS", "eps": "Diluted", "shares": "Diluted"}
FIG, UP, ANNUAL = {}, {}, {}
for (fy, q), acc in UPD.items():
    p = UP[(fy, q)] = path(acc, "EX-99*.rows.txt")
    if (fy, q) in IMG:
        f = dict(IMG[(fy, q)])
        for s in f["slides"] + (IMG_Y[fy]["slides"] if q == 4 else ()):
            assert len(glob.glob(os.path.join(SP, "eightk", acc, f"GRAPHIC__{s}"))) == 1, (acc, s)
        if q == 4:
            ANNUAL[fy] = {**IMG_Y[fy], **{k: (sum(FIG[(fy, j)][k][0] for j in (1, 2, 3)) + f[k][0] if fy == 2022 else
                                            sum(x["raw"][{"energy": "energy_m", "services": "services_m", "pti": "pti_m"}[k]] for x in F["prints"] if x["fy"] == 2021) + f[k][0])
                                         for k in ("energy", "services", "pti")}}
    else:
        t = flat(p)
        s0 = t.index("REVENUES Automotive sales")
        f = {"slides": ()}
        for k, lab in LAB.items():
            v = five(p, lab, s0, 1 if k == "shares" else 0)
            f[k] = (v[4], v[0])
        f["eps_ng"] = five(p, r"EPS attributable to common stockholders, diluted \(non-GAAP\)", 0)[4]
        f["cash"] = five(p, r"Cash, cash equivalents and (?:short-term )?investments", 0)[4]
        d = five(p, "Total deliveries", 0)
        f["deliveries"], f["production"] = (int(d[4]), int(d[0])), int(five(p, "Total production", 0)[4])
        if q == 4:
            a0 = t.index(f"{fy - 4} {fy - 3} {fy - 2} {fy - 1} {fy} YoY Total automotive revenues")
            an = {k: five(p, lab, a0) for k, lab in (("auto", "Total automotive revenues"), ("rev", "Total revenues"), ("energy", "Energy generation and storage revenue"),
                                                     ("services", "Services and other revenue"), ("op", r"(?:\(Loss\) income|Income) from operations"),
                                                     ("net", r"Net (?:\(loss\) )?income attributable to common stockholders \(GAAP\)"),
                                                     ("eps", r"EPS attributable to common stockholders, diluted \(GAAP\)"),
                                                     ("eps_ng", r"EPS attributable to common stockholders, diluted \(non-GAAP\)"))}
            ANNUAL[fy] = {k: (v[4], v[3]) for k, v in an.items()}
            ANNUAL[fy]["eps_ng"] = an["eps_ng"][4]
            ANNUAL[fy]["pti"] = sum(five(p, LAB["pti"], s0)[1:])
    FIG[(fy, q)] = f

# every figure against the text filing of the same quarter: the 10-Q, or for Q4 the 10-K's year less the Q3 10-Q's nine months
N9_21 = path("0001564590-21-051307", "EX-99*.rows.txt") and path(next(r[3] for r in FILINGS.values() if r[2] == "10-Q" and r[0].startswith("2021-10")), "10-Q__*.rows.txt")
_s = stmt(N9_21, 4)
Q321 = {k: row(N9_21, lab, 4, _s, nth) for k, (lab, nth) in ROWS.items() if k != "credits"}
n_chk = 0
for (fy, q), f in FIG.items():
    for k in ROWS:
        if q < 4:
            assert (QS[(fy, q)][k][0], QS[(fy, q)][k][1]) == tuple(f[k]), (fy, q, k, QS[(fy, q)][k], f[k])
            n_chk += 2
        elif k not in ("eps", "shares") and not (fy == 2021 and k == "credits"):
            n9 = Q321[k] if fy == 2021 else QS[(fy, 3)][k]
            assert KS[fy][k][0] - n9[2] == f[k][0], (fy, q, k, KS[fy][k], n9, f[k])
            n_chk += 1
    assert f["auto"][0] + f["energy"][0] + f["services"][0] == f["rev"][0] and f["rev"][0] - f["op"][0] - f["opex"][0] > f["auto"][0] * 0
    if q < 4 or fy < 2025:
        bp = QP.get((fy, q)) or K[fy]
        bs = [i for i, x in enumerate(lines(bp)) if x == "Current assets"][0]
        c = [x for x in lines(bp)[bs:bs + 6] if re.match(r"(Cash and cash equivalents|Short-term (investments|marketable securities)) \|", x)]
        assert c, bp
        v = [num(x.split("|")[1]) for x in c]
        assert f["cash"] == (v[0] if (fy, q) in ((2021, 4), (2022, 1), (2022, 2)) else sum(v)), (fy, q, f["cash"], v)
        n_chk += 1
for fy, a in ANNUAL.items():
    g = KS[fy]
    for k in ("auto", "rev", "op", "net", "eps"):
        assert tuple(a[k]) == tuple(g[k][:2]), (fy, k, a[k], g[k])
    for k in ("energy", "services"):
        assert (a[k][0] if isinstance(a[k], tuple) else a[k]) == g[k][0], (fy, k, a[k], g[k])
    assert a["pti"] == g["pti"][0], (fy, a["pti"], g["pti"])
    n_chk += 13

# vehicles: the exact counts of the 10-Ks and 10-Qs that give them, the rounded ones from 2024
quote(K[2021], "In 2021, we produced 930,422 vehicles and delivered 936,222 vehicles.")
quote(K[2022], "In 2022, we produced 1,369,611 consumer vehicles and delivered 1,313,851 consumer vehicles")
quote(K[2023], "In 2023, we produced 1,845,985 consumer vehicles and delivered 1,808,581 consumer vehicles.")
D = {k: f["deliveries"][0] for k, f in FIG.items()}
P = {k: f["production"] for k, f in FIG.items()}
d21 = {x["q"]: x["raw"] for x in F["prints"] if x["fy"] == 2021}
assert D[(2021, 4)] == 936222 - sum(d21[q]["deliveries"] for q in (1, 2, 3)) and P[(2021, 4)] == 930422 - sum(d21[q]["production"] for q in (1, 2, 3))
assert sum(D[(2022, q)] for q in range(1, 5)) == 1313851 and sum(P[(2022, q)] for q in range(1, 5)) == 1369611
assert sum(D[(2023, q)] for q in range(1, 5)) == 1808581 and sum(P[(2023, q)] for q in range(1, 5)) == 1845985
for (fy, q) in [(y, j) for y in (2022, 2023, 2024, 2025) for j in (1, 2, 3)]:
    m = re.search(r"we (?:have )?produced (?:approximately )?([\d,]+) (?:consumer )?vehicles and delivered (?:approximately )?([\d,]+) (?:consumer )?vehicles", flat(QP[(fy, q)]))
    sm = [sum(X[(fy, j)] for j in range(1, q + 1)) for X in (P, D)]
    r = 1 if fy < 2024 else 1000
    assert [num(m.group(1)), num(m.group(2))] == [int(x / r + 0.5) * r for x in sm], (fy, q, m.group(0), sm)
for (fy, q), f in FIG.items():
    ago = D.get((fy - 1, q)) or (d21[q]["deliveries"] if fy == 2022 else 180667)
    assert f["deliveries"][1] == ago, (fy, q, f["deliveries"], ago)

# ── the updates: words ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
S_ = "slide"      # the text is in the slide's image: transcribed, no row to check
REVQ = {(2021, 4): "Total revenue grew 65% YoY in Q4 to $17.7B.", (2022, 1): "Total revenue grew 81% YoY in Q1 to $18.8B.", (2022, 2): "Total revenue grew 42% YoY in Q2 to $16.9B.",
        (2022, 3): (S_, "Total revenue grew 56% YoY in Q3 to $21.5B."), (2022, 4): (S_, "Total revenue grew 37% YoY in Q4 to $24.3B."),
        (2023, 1): (S_, "Total revenue grew 24% YoY in Q1 to $23.3B."), (2023, 2): "Total revenue grew 47% YoY in Q2 to $24.9B.",
        (2023, 3): "Total revenue grew 9% YoY in Q3 to $23.4B.", (2023, 4): "Total revenue grew 3% YoY in Q4 to $25.2B.", (2024, 1): "Total revenue declined 9% YoY in Q1 to $21.3B.",
        (2024, 2): "Total revenue increased 2% YoY in Q2 to $25.5B.", (2024, 3): "Total revenue increased 8% YoY in Q3 to $25.2B.",
        (2024, 4): "Total revenue increased 2% YoY in Q4 to $25.7B.", (2025, 1): "Total revenue decreased 9% YoY to $19.3B.", (2025, 2): "Total revenue decreased 12% YoY to $22.5B.",
        (2025, 3): "Total revenue increased 12% YoY to $28.1B.", (2025, 4): "Total quarterly revenue decreased 3% YoY to $24.9B.",
        (2026, 1): "Total quarterly revenue increased 16% YoY to $22.4B.", (2026, 2): "Total quarterly revenue increased 26% YoY to $28.2B.",
        (2026, 3): "Total quarterly revenue was roughly flat YoY at $28.0B."}
MIX = ", including unfavorable impact of mix"
S3XY = "reduced S3XY vehicle average selling price (ASP)"
ASP = {(2021, 4): None, (2022, 1): "increased average selling price (ASP)", (2022, 2): "increased average selling price (ASP)",
       (2022, 3): (S_, "increased ASP YoY; ASP declined sequentially as the prior quarter’s ASP was driven by limited Shanghai production in Q2"),
       (2022, 4): (S_, "increase in ASP YoY (excluding FX impact), including favorable impact of model and regional mix"), (2023, 1): (S_, "reduced ASP YoY (excluding FX impact)"),
       (2023, 2): "reduced ASP YoY (excluding FX impact)", (2023, 3): "reduced average selling price (ASP) YoY (excluding FX impact)",
       (2023, 4): "reduced vehicle average selling price (ASP) YoY (excl. FX impact)" + MIX, (2024, 1): "reduced vehicle average selling price (ASP) YoY (excl. FX impact)" + MIX,
       (2024, 2): S3XY, (2024, 3): S3XY, (2024, 4): S3XY, (2025, 1): "reduced vehicle average selling price (ASP)", (2025, 2): "reduced vehicle average selling price (ASP)",
       (2025, 3): None, (2025, 4): "higher vehicle average selling price (ASP)", (2026, 1): "higher vehicle average selling price (ASP)",
       (2026, 2): "lower vehicle average selling price (ASP)", (2026, 3): "lower vehicle average selling price (ASP)"}
CALL = {(2021, 4): "January 26, 2022", (2022, 1): "April 20, 2022", (2022, 2): "July 20, 2022", (2022, 3): "October 19, 2022", (2022, 4): "January 25, 2023", (2023, 1): "April 19, 2023",
        (2023, 2): "July 19, 2023", (2023, 3): "October 18, 2023", (2023, 4): "January 24, 2024", (2024, 1): "April 23, 2024", (2024, 2): "July 23, 2024", (2024, 3): "October 23, 2024",
        (2024, 4): "January 29, 2025", (2025, 1): "April 22, 2025", (2025, 2): "July 23, 2025", (2025, 3): "October 22, 2025", (2025, 4): "January 28, 2026", (2026, 1): "April 22, 2026",
        (2026, 2): "July 22, 2026", (2026, 3): "October 21, 2026"}
MULTI = "Over a multi-year horizon, we expect to achieve 50% average annual growth in vehicle deliveries."
AHEAD = "For 2023, we expect to remain ahead of the long-term 50% CAGR with around 1.8 million {} for the year."
WAVES = "In 2024, our vehicle volume growth rate may be notably lower than the growth rate achieved in 2023"
FULL = "We are focused on maximum capacity utilization at our factories."
OUT = {(2021, 4): MULTI, (2022, 1): MULTI, (2022, 2): MULTI, (2022, 3): (S_, MULTI),
       (2022, 4): (S_, "For 2023, we expect to remain ahead of the long-term 50% CAGR with around 1.8M cars for the year."), (2023, 1): (S_, AHEAD.format("cars")),
       (2023, 2): AHEAD.format("vehicles"), (2023, 3): AHEAD.format("vehicles"), (2023, 4): WAVES, (2024, 1): WAVES, (2024, 2): WAVES,
       (2024, 3): "Despite ongoing macroeconomic conditions, we expect to achieve slight growth in vehicle deliveries in 2024.",
       (2024, 4): "With the advancements in vehicle autonomy and the introduction of new products, we expect the vehicle business to return to growth in 2025.",
       (2025, 1): "We will revisit our 2025 guidance in our Q2 update.",
       (2025, 2): "While we are making prudent investments that will set up both our vehicle and energy businesses for growth, the actual results will depend on a variety of factors",
       (2025, 3): "While we are making prudent investments that will set up our vehicle, energy and other future businesses for growth, the actual results will depend on a variety of "
                  "factors", (2025, 4): FULL, (2026, 1): FULL, (2026, 2): FULL, (2026, 3): FULL}
WHY = {MULTI: "an average over years not named, in vehicles and not in revenue: no field", "2023": "a count of vehicles and a multi-year average, not revenue: no field",
       "words": "words on vehicle volume, no number: no field", (2025, 1): "the year's outlook is withdrawn until the next update, no number: no field"}
HARD = "over time, we expect our hardware-related profits to be accompanied {} an acceleration of {} profits"
MAR = {}
for k in UPD:
    if k in ((2022, 4), (2023, 1)):
        MAR[k] = (S_, "We continue to believe that our operating margin will remain " + ("the highest among volume OEMs." if k == (2022, 4) else "among the highest in the industry."))
    elif k <= (2022, 3):
        MAR[k] = HARD.format("with", "software-related") if k != (2022, 3) else (S_, HARD.format("with", "software-related"))
    else:
        MAR[k] = HARD.format("by", ("SI" if k == (2026, 3) else "AI") + ", software and fleet-based")
SBC = "adds back stock-based compensation"
NG = {**{k: SBC for k in UPD}, (2023, 4): "leaves out stock-based compensation and the release of the valuation allowance",
      **{k: "leaves out stock-based compensation and gains and losses on digital assets" for k in ((2025, 1), (2025, 2), (2025, 3), (2025, 4), (2026, 1))},
      **{k: "leaves out stock-based compensation, unrealized gains and losses on digital assets and on the SpaceX equity investment, and certain tax items" for k in ((2026, 2), (2026, 3))}}
for k in UPD:                    # the reconciliation's own lines, where the update prints them as text
    if k not in IMG:
        t = flat(UP[k])
        assert ("Release of valuation allowance on deferred tax assets" in t) == (k in ((2023, 4), (2024, 1), (2024, 2), (2024, 3), (2024, 4), (2025, 4))), k
        assert bool(re.search(r"Digital assets (unrealized )?\(?(gain|loss)\)? ?(\(?loss\)?|\(gain\))?, net of tax", t)) == (k >= (2025, 1)), k
        assert ("SpaceX equity investment unrealized" in t) == (k >= (2026, 2)), k


def said(p, x):
    """A quotation checked in the exhibit's text, or one transcribed from a slide's image."""
    if isinstance(x, tuple):
        return x[1]
    as_split = [x, x.replace("hardware-related", "hardware- related"), x.replace("long-term", "long -term")]    # a space the slide's line break leaves
    quote(p, next((y for y in as_split if norm(y) in flat(p)), x))
    return x


prints, guides, q4_actuals = [], [], []
ONE = {2021: (340.0, 27.0, "the update lists a $340M payroll tax on an option exercise; the 10-K's restructuring and other line is a $27M gain (bitcoin); its non-GAAP figure removes "
              "stock-based compensation alone, a recurring cost, so the year is GAAP"),
       2022: (176.0, 0.0, "restructuring and other $176M in the quarters' statements; its non-GAAP figure removes stock-based compensation alone, so the year is GAAP"),
       2023: (0.0, 5927.0, "the one-time release of a deferred tax valuation allowance, $5,927M, is less than the $9,070M of net income without it (GAAP is 1.65 times that figure, not more "
              "than double: the mirror test of method r2 is not met); no figure without the release alone is published (the non-GAAP $3.12 also removes stock-based "
              "compensation), so the year is GAAP"),
       2024: (684.0, 589.0, "restructuring and other $684M against a $589M gain on digital assets, both fractions of the year's income; GAAP"),
       2025: (562.0, 0.0, "restructuring and other $494M and a $68M loss on digital assets, fractions of the year's income; GAAP")}
quote(UP[(2021, 4)], "$340M payroll tax on 2012 CEO award option exercise")
quote(UP[(2023, 4)], "we did record a one-time non-cash tax benefit of $5.9B in Q4 for the release of valuation allowance on certain deferred tax assets")
quote(UP[(2023, 4)], "Release of valuation allowance on deferred tax assets — — — — (5,927)")
quote(UP[(2024, 4)], "Digital assets gain, net — — — — (589)")
quote(UP[(2025, 4)], "Digital assets loss (gain), net 101 204 — (589) 68")
assert [int(row(K[y], "Restructuring and other", 3, stmt(K[y], 3))[0]) for y in (2021, 2022, 2023, 2024, 2025)] == [-27, 176, 0, 684, 494]
for (fy, q), acc in UPD.items():
    p, f, a = UP[(fy, q)], FIG[(fy, q)], ANNUAL.get(fy) if q == 4 else None
    quarter = f"Q{q} {fy}"
    sl = f["slides"] + (IMG_Y[fy]["slides"] if q == 4 and fy in IMG_Y else ())
    sid, day = source(acc, p, f"Tesla {quarter}{f' and FY{fy}' if q == 4 else ''} update (8-K, exhibit 99.1)",
                      "the financial summary, the operational summary and the statement of operations" + (f" (printed as images: slides {', '.join(sl)})" if sl else "")
                      + "; the text on revenue and prices; the outlook")
    rtime = published(acc)[1]
    assert "(after the close)" in rtime
    r = {"rev_m": f["rev"][0], "rev_prior_m": f["rev"][1], "auto_m": f["auto"][0], "auto_prior_m": f["auto"][1], "auto_cost_m": f["auto_cost"][0],
         "auto_cost_prior_m": f["auto_cost"][1], "credits_m": f["credits"][0], "credits_prior_m": f["credits"][1], "energy_m": f["energy"][0],
         "energy_prior_m": f["energy"][1], "services_m": f["services"][0], "services_prior_m": f["services"][1], "opex_m": f["opex"][0], "opex_prior_m": f["opex"][1],
         "op_m": f["op"][0], "op_prior_m": f["op"][1], "pti_m": f["pti"][0], "eps_q": f["eps"][0], "eps_q_prior": f["eps"][1], "eps_non_gaap": f["eps_ng"],
         "dil_sh_m": f["shares"][0], "deliveries": f["deliveries"][0], "deliveries_prior": f["deliveries"][1], "production": f["production"], "cash_m": f["cash"]}
    agm = lambda k: (r[f"auto{k}_m"] - r[f"auto_cost{k}_m"]) / r[f"auto{k}_m"] * 100
    om = lambda k: r[f"op{k}_m"] / r[f"rev{k}_m"] * 100
    asp = ASP[(fy, q)]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": rtime + "; '" + quote(p, f"conference call beginning at 4:30 p.m. CT on {CALL[(fy, q)]}") + "'", "raw": r,
          "sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "deliveries_pct": pct(r["deliveries_prior"], r["deliveries"]),
          "auto_gm": round(agm(""), 2), "auto_gm_bp": round((agm("") - agm("_prior")) * 100, 1),
          "opex_gap_pp": round(round((r["opex_m"] / r["opex_prior_m"] - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
          "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1),
          "asp_quote": said(p, asp) if asp else "",
          "asp_text": f"on the average selling price the update lists '{said(p, asp)}'" if asp else "the update's list of revenue items names no average selling price",
          "revenue_quote": said(p, REVQ[(fy, q)]), "non_gaap_text": NG[(fy, q)],
          "cash_label": "Cash and cash equivalents" if (fy, q) <= (2022, 2) else "Cash, cash equivalents and marketable securities" if (fy, q) == (2022, 3)
          else "Cash, cash equivalents and short-term investments" if (fy, q) == (2026, 3) else "Cash, cash equivalents and investments",
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} update"}
    if (fy, q) == (2023, 4):
        pr["quarter_note"] = "the quarter's EPS includes 'a one-time non-cash tax benefit of $5.9B in Q4 for the release of valuation allowance on certain deferred tax assets'"
    if a:
        g = KS[fy]
        ch, be, why = ONE[fy]
        grp = [["Automotive", *g["auto"][:2]], ["Energy generation and storage", *g["energy"][:2]], ["Services and other", *g["services"][:2]]]   # equal to the update's (asserted above)
        tax = sum(x["tax"][0] for (y, _), x in FIG.items() if y == fy) if fy > 2021 else 69 + 115 + 223 + 292
        assert tax == g["tax"][0] or fy == 2024, (fy, tax)
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": a["eps"][0], "eps_non_gaap": a["eps_ng"], "revenue_m": a["rev"][0], "revenue_prior_m": a["rev"][1], "op_m": a["op"][0], "op_prior_m": a["op"][1],
            "pretax_m": a["pti"], "tax_m": g["tax"][0], "diluted_shares_m": g["shares"][0], "groups_m": grp,
            "one_off_test": {"fy": fy, "pretax_m": a["pti"], "net_m": a["net"][0], "listed_charges_m": ch, "listed_benefits_m": be, "loss": False,
                             "distorted": (ch > a["net"][0] if ch >= be else be > a["net"][0] - be), "kept": True, "note": why}}
        if fy == 2023:
            pr["fy_actual"]["normalization_note"] = "it includes the one-time $5,927M release of a deferred tax valuation allowance, less than the $9,070M the year earned without it"
        q4_actuals.append({"published": day, "source": sid, "fy": fy, "period": period(fy, a["eps"][0], a["rev"][0], g["shares"][0], eps_non_gaap=a["eps_ng"])})
    prints.append(pr)
    cur = fy + 1 if q == 4 else fy                       # the year the outlook speaks to: the year after a Q4 update
    o = OUT[(fy, q)]
    ot = said(p, o)
    why = WHY.get((fy, q)) or (WHY[MULTI] if ot == MULTI else WHY["2023"] if "1.8" in ot else WHY["words"])
    guides.append({"published": day, "source": sid, "fy": cur, "quote": ot, "field": False, "about": "deliveries", "why": why})
    guides.append({"published": day, "source": sid, "fy": cur, "quote": said(p, MAR[(fy, q)]), "field": False, "about": "margin", "why": "words only: no field"})
# diluted shares of the year: the Q4 updates give them in the reconciliation (as text from FY2023)
for fy in (2023, 2024, 2025):
    v = [five(UP[(fy, 4)], r"Shares used in EPS calculation, diluted \(GAAP and non-GAAP\)", 0, n)[4] for n in (0, 1)]
    assert v[1] == KS[fy]["shares"][0], (fy, v)

# ── capital spending: a component, display only (the 10-K of the year before, then the 10-Qs) ─────────────────────────────────────────
WHY_CAP = "capital spending is a component: display only"
_e = "we currently expect our capital expenditures to "
CAP = {("K", 2021): _e + "be between $5.00 to $7.00 billion in 2022 and each of the next two fiscal years", (2022, 1): _e + "be between $5.00 to $7.00 billion in 2022 and each of the next two fiscal years",
       (2022, 2): _e + "be between $6.00 to $8.00 billion in 2022 and each of the next two fiscal years", (2022, 3): _e + "be between $6.00 to $8.00 billion in 2022 and each of the next two fiscal years",
       ("K", 2022): _e + "be between $6.00 to $8.00 billion in 2023 and between $7.00 to $9.00 billion in each of the following two fiscal years",
       (2023, 1): _e + "be between $7.00 to $9.00 billion in 2023 and in each of the following two fiscal years", (2023, 2): _e + "be between $7.00 to $9.00 billion in 2023 and in each of the "
       "following two fiscal years", (2023, 3): _e + "exceed $9.00 billion in 2023 and be between $7.00 to $9.00 billion in each of the following two fiscal years",
       ("K", 2023): _e + "exceed $10.00 billion in 2024 and be between $8.00 to $10.00 billion in each of the following two fiscal years",
       (2024, 1): _e + "exceed $10.00 billion in 2024 and be between $8.00 to $10.00 billion in each of the following two fiscal years",
       (2024, 2): _e + "exceed $10.00 billion in 2024 and be between $8.00 to $10.00 billion in each of the following two fiscal years",
       (2024, 3): _e + "exceed $11.00 billion in 2024 and be between $8.00 to $10.00 billion in each of the following two fiscal years",
       ("K", 2024): _e + "exceed $11.00 billion in 2025 and in each of the following two fiscal years", (2025, 1): _e + "exceed $10.00 billion in 2025", (2025, 2): _e + "exceed $9.00 billion in 2025",
       (2025, 3): _e + "be approximately $9.00 billion in 2025", ("K", 2025): _e + "be in excess of $20 billion in 2026", (2026, 1): "We" + _e[2:] + "be in excess of $25 billion in 2026",
       (2026, 2): _e + "be in excess of $25 billion in 2026", (2026, 3): _e + "be in excess of $20 billion in 2026"}
CAP[("K", 2025)] = "We" + CAP[("K", 2025)][2:]
for k, x in CAP.items():
    p = K[k[1]] if k[0] == "K" else QP[k]
    acc = TENK[k[1]] if k[0] == "K" else next(a for a in TENQ if path(a, "10-Q__*.rows.txt") == p)
    guides.append({"published": published(acc)[0], "source": SID[acc], "fy": k[1] + 1 if k[0] == "K" else k[0], "quote": quote(p, x), "field": False, "about": "capex", "why": WHY_CAP})
guides.sort(key=lambda g: (g["published"], int(g["source"][2:])))

# ── the quarterly production and delivery releases ───────────────────────────────────────────────────────────────────────────────────
deliveries = []
for (fy, q), acc in DELIV.items():
    p = path(acc, "EX-99.1*.rows.txt")
    sid, day = source(acc, p, f"Tesla Q{q} {fy} vehicle production and deliveries (8-K, exhibit 99.1)", "the quarter's production and deliveries, a count before the update's")
    x = next(x for x in lines(p) if x.startswith("Total |"))
    CHECK.setdefault(p, []).append(x)
    v = [num(c) for c in x.split(" | ")[1:3]]
    assert day < next(pr["published"] for pr in prints if (pr["fy"], pr["q"]) == (fy, q)) and abs(v[1] / D[(fy, q)] - 1) < 0.005 and abs(v[0] / P[(fy, q)] - 1) < 0.005, (fy, q, v)
    old = (fy, q) == (2021, 4)          # the caution on the count's precision is last printed in this release
    if old:
        quote(p, "Final numbers could vary by up to 0.5% or more")
    deliveries.append({"published": day, "source": sid, "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "production": int(v[0]), "deliveries": int(v[1]),
                       "quote": quote(p, "Our delivery count should be viewed as slightly conservative" if old else
                                      "Our net income and cash flow results will be announced along with the rest of our financial performance"),
                       "note": "the company's early count of the quarter" + (" ('Final numbers could vary by up to 0.5% or more')" if old else "")})

# ── the split ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
ps = path(SPLIT, "EX-99*.rows.txt")
ss = source(SPLIT, ps, "Tesla 8-K of 2022-08-05 (exhibit 99.1, the three-for-one split)", "the three-for-one split in the form of a stock dividend: record, distribution and trading dates")
splits = [{"published": ss[1], "source": ss[0], "effective": "2022-08-25", "ratio": 3, "label": "three-for-one",
           "quote": quote(ps, "Trading will begin on a stock split-adjusted basis on August 25, 2022.")}]

# ── prices the filings print, against Yahoo ─────────────────────────────────────────────────────────────────────────────────────────
from build_acn import load_series  # noqa: E402
raw, chart = load_series("TSLA"), retro_tool.chart("TSLA")
n_px = 0
for y, a in ((2021, "0001564590-22-016871"), (2024, "0001104659-25-042659"), (2025, "0001104659-26-053166")):
    pa = path(a, "10-K_A__*.rows.txt")
    ld = max(d for d in raw if d[:4] == str(y))
    px = raw[ld][2] * retro_tool.split_factor(chart, ld)
    if f"${px:,.2f}" in flat(pa):
        quote(pa, f"${px:,.2f}")
        n_px += 1
print(f"prices: {n_px} of 3 10-K/As print the year's last close as Yahoo's series gives it with later splits undone")

# ── append ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for a in sorted(_accs, key=lambda a: int(SID[a][2:])):
    F["sources"][SID[a]] = SOURCES[SID[a]]
for k, new in (("history_vintages", vintages), ("q4_actuals", q4_actuals), ("interims", interims), ("splits", splits), ("no_dividend", no_dividend), ("prints", prints),
               ("guides", guides), ("deliveries", deliveries)):
    F[k] = F[k] + new
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_tsla_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: the 2008-2021 facts unchanged ({sha[:12]}); added {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 years, {len(interims)} interims, "
      f"{len(prints)} prints, {len(guides)} outlook statements, {len(deliveries)} delivery releases, {len(splits)} split; {n_chk} figures checked against the 10-Qs and 10-Ks; "
      f"checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
