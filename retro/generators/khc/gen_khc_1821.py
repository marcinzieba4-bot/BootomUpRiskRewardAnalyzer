#!/usr/bin/env python3
"""Append KHC's 2018-2021 facts to retro/facts/KHC.json from the filings (retro/README.md, "KHC 2018-2021").

The discipline of gen_khc.py: each figure from its own row by label under an anchored heading, each quoted sentence asserted in its own
filing, every derived figure computed here, a verbatim checklist written. The sheet of 2008-2017 must be regenerated first (it is the
input), and every fact of it is asserted unchanged. Appended: sixteen prints (Q4 2017 to Q3 2021; the Q1 and Q2 2019 quarters came in one
release), six vintages (four 10-Ks and the two recast 8-Ks of 2018-03-27 and 2020-11-13), the dividend cut, the text notes, the theme readings. Run:

    python3 retro/tools/edgar.py index 1637459 <dir>
    python3 retro/tools/edgar.py fetch 1637459 <dir> --from 2015-04-01 --to 2021-12-31 \\
            --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A S-4 S-4/A 424B3 "NT 10-K" "NT 10-Q"
    python3 -I retro/generators/khc/gen_khc.py --filings <dir>
    python3 -I retro/generators/khc/gen_khc_1821.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_khc_1821.json
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote; outside the repository")
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "KHC.json"), help="the 2008-2017 sheet (or this script's own output)")
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "KHC.json"))
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT, FIRST = "2021-12-31", "2018-01-01"
CIK = 1637459
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}

# ── the 2008-2017 sheet: cut back to its own facts, so that a second run gives the same output ──
with open(A.sheet, encoding="utf-8") as fh:
    sheet = json.load(fh)
LISTS = ("history_vintages", "prints", "dividends", "theme_reads", "notes")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if x["published"] < FIRST]
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if v["published"] < FIRST}
sheet["adds_nothing"] = [x for x in sheet["adds_nothing"] if not x.startswith("2018-2021: ")]
BASE = json.loads(json.dumps(sheet))
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["adds_nothing"])) == (11, 4, 3, 9)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def values(x):
    """Every number of a row after its label: '(3.7 | )%' is -3.7, '—' is 0, '(0.7) pp' is -0.7; 'nm' and footnote marks are left out."""
    out = []
    for c in re.sub(r"\s*\|\s*\)", ")", x).split("|")[1:]:
        c = c.strip().replace("$", "").replace(",", "")
        if re.fullmatch(r"[—–-]\s*%?", c):
            out.append(0.0)
            continue
        m = re.fullmatch(r"(\()?(\d+(?:\.\d+)?)(\))?\s*(?:%|pp)?", c)
        if m:
            out.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
    return out


bare = lambda x: re.sub(r"(\([a-z]\))+$", "", x.split("|")[0].strip())   # a row's label without its footnote marks


def row(p, label, start=0, n=None, stop=None):
    """The first row of that label from START on: its numbers."""
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        if "|" in ls[i] and bare(ls[i]) == label:
            CHECK.setdefault(p, []).append(ls[i])
            v = values(ls[i])
            assert n is None or len(v) == n, (p, label, v)
            return v
    raise AssertionError((p, label, start))


def at(p, heading, start=0):
    ls = lines(p)
    return next(i for i in range(start, len(ls)) if ls[i] == heading)


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day (a filing before the open included)."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert FIRST <= day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
DATE = {}


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    sheet["sources"][sid] = {"published": day, "filed": filed, "title": title,
                             "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    DATE[sid] = day
    return p


REL = lambda q: f"Kraft Heinz {q} earnings release (8-K, exhibit 99.1)"
P = {}
for sid, acc, pat, title in (
        ("KHC12", "0001637459-18-000013", "EX-99.1__*", REL("Q4 and full-year 2017")),
        ("KHC13", "0001637459-18-000015", "10-K__*", "The Kraft Heinz Company FY2017 10-K"),
        ("KHC14", "0001637459-18-000062", "EX-99.1__*", "Kraft Heinz 8-K of 2018-03-27, exhibit 99.1: 2017 recast for the new segments and accounting standards"),
        ("KHC15", "0001637459-18-000097", "EX-99.1__*", REL("Q1 2018")),
        ("KHC16", "0001637459-18-000114", "EX-99.1__*", REL("Q2 2018")),
        ("KHC17", "0001637459-18-000120", "EX-99.1__*", REL("Q3 2018")),
        ("KHC18", "0001637459-18-000127", "EX-99.1__*", "Kraft Heinz 8-K of 2018-11-06, exhibit 99.1: agreement to sell the Canadian natural cheese business"),
        ("KHC19", "0001637459-19-000010", "EX-99.1__*", REL("Q4 and full-year 2018")),
        ("KHC20", "0001637459-19-000020", "8-K__*", "Kraft Heinz 8-K of 2019-02-28, Items 2.06 and 7.01: the FY2018 10-K will be late"),
        ("KHC21", "0001637459-19-000033", "8-K__*", "Kraft Heinz 8-K of 2019-05-06, Items 2.02 and 4.02: non-reliance on the 2016 and 2017 statements"),
        ("KHC22", "0001637459-19-000049", "10-K__*", "The Kraft Heinz Company FY2018 10-K"),
        ("KHC23", "0001637459-19-000065", "EX-99.1__*", "Kraft Heinz first-half 2019 release, with the Q1 and the Q2 2019 quarters (8-K, exhibit 99.1)"),
        ("KHC24", "0001637459-19-000111", "EX-99.1__*", REL("Q3 2019")),
        ("KHC25", "0001637459-20-000022", "EX-99.1__*", REL("Q4 and full-year 2019")),
        ("KHC26", "0001637459-20-000027", "10-K__*", "The Kraft Heinz Company FY2019 10-K"),
        ("KHC27", "0001637459-20-000052", "EX-99.1__*", "Kraft Heinz 8-K of 2020-04-06, exhibit 99.1: business update on COVID-19"),
        ("KHC28", "0001637459-20-000058", "EX-99.1__*", REL("Q1 2020")),
        ("KHC29", "0001637459-20-000126", "EX-99.1__*", REL("Q2 2020")),
        ("KHC30", "0001637459-20-000143", "EX-99.1__*", "Kraft Heinz 8-K of 2020-09-15, exhibit 99.1: agreement to sell the natural cheese business"),
        ("KHC31", "0001637459-20-000155", "EX-99.1__*", REL("Q3 2020")),
        ("KHC32", "0001637459-20-000168", "EX-99.1__*", "Kraft Heinz 8-K of 2020-11-13, exhibit 99.1: the FY2019 10-K's items recast for the new segments"),
        ("KHC33", "0001637459-21-000004", "EX-99.1__*", REL("Q4 and full-year 2020")),
        ("KHC34", "0001637459-21-000004", "EX-99.2__*", "Kraft Heinz 8-K of 2021-02-11, exhibit 99.2: agreement to sell the nuts business"),
        ("KHC35", "0001637459-21-000009", "10-K__*", "The Kraft Heinz Company FY2020 10-K"),
        ("KHC36", "0001637459-21-000043", "EX-99.1__*", REL("Q1 2021")),
        ("KHC37", "0001637459-21-000098", "EX-99.1__*", REL("Q2 2021")),
        ("KHC38", "0001637459-21-000099", "10-Q__*", "The Kraft Heinz Company 10-Q for Q2 2021"),
        ("KHC39", "0001637459-21-000113", "8-K__*", "Kraft Heinz 8-K of 2021-09-03, Item 8.01: settlement with the SEC"),
        ("KHC40", "0001637459-21-000124", "EX-99.1__*", REL("Q3 2021"))):
    P[sid] = source(sid, acc, pat, title)
assert list(DATE.values()) == sorted(DATE.values())

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = BASE["prints"][0]["guide"]["none_given"]
NI = "Net income/(loss) attributable to common shareholders"
YOY = "Year-over-year growth rates"


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "exfx_pct": round(r["stated_pct"] - r["fx_pp"], 1), "organic_pct": r["organic"], "price_pct": r["price"], "volume_pct": r["volume"],
            "gross_margin": round(m(r["gp_m"], r["ns_m"]), 2),
            "gross_margin_bp": round((m(r["gp_m"], r["ns_m"]) - m(r["gp_prior_m"], r["ns_prior_m"])) * 100, 1),
            "op_margin": round(m(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((m(r["oi_m"], r["ns_m"]) - m(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


def growth(p, sched):
    """The 'Kraft Heinz' total of a net sales reconciliation: stated growth, currency, (acquisitions and divestitures,) organic, price, volume/mix."""
    v = row(p, "Kraft Heinz", at(p, YOY, at(p, sched)))
    assert len(v) in (5, 6), (p, sched, v)
    return {"stated_pct": v[0], "fx_pp": v[1], "organic": v[-3], "price": v[-2], "volume": v[-1], "other_pp": round(sum(v[2:-3]), 1)}


def income(p, sched, col):
    """A statement of income's column COL and its year-ago column: a quarter (0) or a year (2)."""
    i = at(p, sched)
    oi = "Operating income" if any(x.startswith("Operating income |") for x in lines(p)[i:i + 25]) else "Operating income/(loss)"
    f = lambda lab: row(p, lab, i, stop=i + 45)[col:col + 2]
    return {"ns": f("Net sales"), "gp": f("Gross profit"), "oi": f(oi), "pti": f("Income/(loss) before income taxes"),
            "tax": f("Provision for/(benefit from) income taxes"), "ni": f(NI), "sh": f("Diluted shares outstanding"),
            "eps": f("Diluted earnings/(loss) per share")}


loss_words = lambda e: "; in a quarter with a loss they leave out the dilutive awards" if e < 0 else ""
WORDS = {   # the outlook of the coming quarter or the year in the releases' own words: shown, never a field (no net sales, EPS or margin figure)
    "Q1 2020": "low to mid-single-digit Organic Net Sales growth",
    "Q3 2020": "mid-single-digit Organic Net Sales(3) growth and high-single-digit Constant Currency Adjusted EBITDA(3) growth for the full year",
    "Q4 2020": "flat-to-positive growth in Organic Net Sales(2)",
    "Q1 2021": "a low-single-digit percentage decline in Organic Net Sales(2)",
    "Q2 2021": "a low-single-digit percentage decline in Organic Net Sales(2)",
    "Q3 2021": "Organic Net Sales(3) growth in 2021 to be flat compared to an exceptionally strong 2020 period"}
prints = {}
for q, sid, s_inc, s_gr, s_eps in (
        ("Q4 2017", "KHC12", 1, 2, 7), ("Q1 2018", "KHC15", 1, 2, 5), ("Q2 2018", "KHC16", 1, 2, 7), ("Q3 2018", "KHC17", 1, 2, 7),
        ("Q4 2018", "KHC19", 1, 2, 7), ("Q1 2019", "KHC23", 1, 3, 11), ("Q2 2019", "KHC23", 2, 4, 12), ("Q3 2019", "KHC24", 1, 2, 7),
        ("Q4 2019", "KHC25", 1, 2, 7), ("Q1 2020", "KHC28", 1, 2, 5), ("Q2 2020", "KHC29", 1, 2, 7), ("Q3 2020", "KHC31", 1, 2, 7),
        ("Q4 2020", "KHC33", 1, 2, 7), ("Q1 2021", "KHC36", 1, 2, 7), ("Q2 2021", "KHC37", 1, 2, 12), ("Q3 2021", "KHC40", 1, 2, 12)):
    p, qn, fy = P[sid], int(q[1]), int(q[3:])
    s = income(p, f"Schedule {s_inc}", 0)
    r = {"ns_m": s["ns"][0], "ns_prior_m": s["ns"][1], "gp_m": s["gp"][0], "gp_prior_m": s["gp"][1], "oi_m": s["oi"][0], "oi_prior_m": s["oi"][1],
         "ni_m": s["ni"][0], "eps_q": s["eps"][0], "eps_q_prior": s["eps"][1], "dil_sh_m": s["sh"][0], **growth(p, f"Schedule {s_gr}")}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.01, (q, r)
    assert abs(pct(r["ns_prior_m"], r["ns_m"]) - r["stated_pct"]) < 0.101, (q, r)
    assert abs(r["stated_pct"] - r["fx_pp"] - r["other_pp"] - r["organic"]) < 0.11 and abs(r["price"] + r["volume"] - r["organic"]) < 0.11, (q, r)
    i_e = at(p, f"Schedule {s_eps}")
    assert row(p, "Diluted EPS", i_e)[:2] == [r["eps_q"], r["eps_q_prior"]], q
    adj = row(p, "Adjusted EPS", i_e)
    pr = {"quarter": q, "fy": fy, "q": qn, "published": DATE[sid], "source": sid, "release": DATE[sid], "release_time": sheet["sources"][sid]["filed"],
          "raw": r, "eps_adjusted": adj[0], "eps_adjusted_prior": adj[1], **derived(r),
          "shares_note": "the quarter's average diluted shares, as the release prints them" + loss_words(r["eps_q"]),
          "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)",
          "guide": {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}}
    if q in WORDS:
        pr["guide"]["words"] = quote(p, WORDS[q])
    prints[q] = pr
quote(P["KHC23"], "KRAFT HEINZ REPORTS PRELIMINARY FINANCIAL RESULTS FOR")
q219, q119 = path("0001637459-19-000073", "10-Q__*.rows.txt"), path("0001637459-19-000072", "10-Q__*.rows.txt")
for q, p in (("Q1 2019", q119), ("Q2 2019", q219)):    # the 10-Qs of 2019-08-13 repeat the preliminary quarters
    r = prints[q]["raw"]
    for lab, k in (("Net sales", "ns"), ("Gross profit", "gp"), ("Operating income/(loss)", "oi")):
        assert row(p, lab)[:2] == [r[k + "_m"], r[k + "_prior_m"]], (q, lab)
    assert row(p, "Diluted earnings/(loss)")[:2] == [r["eps_q"], r["eps_q_prior"]], q

# ── the full years: one-off tests on each Q4 release, by the AAPL FY2002 test and its mirror ──
NAMES = {"Integration and restructuring expenses": "integration and restructuring expenses", "Merger costs": "merger costs", "Deal costs": "deal costs",
         "Unrealized losses/(gains) on commodity hedges": "unrealized losses and gains on commodity hedges", "Impairment losses": "impairment losses",
         "Losses/(gains) on sale of business": "sales of businesses", "Other losses/(gains) related to acquisitions and divestitures": "other deal items",
         "Nonmonetary currency devaluation": "nonmonetary currency devaluation", "Debt prepayment and extinguishment costs": "debt extinguishment costs",
         "Preferred dividend adjustment": "the preferred dividend's timing",
         "U.S. Tax Reform": "U.S. Tax Reform", "U.S. Tax Reform discrete income tax expense/(benefit)": "U.S. Tax Reform"}
RECUR = ("integration and restructuring expenses", "unrealized losses and gains on commodity hedges")


def year_test(p, sid, fy):
    i = at(p, "Schedule 8")
    e, adj = row(p, "Diluted EPS", i, 2), row(p, "Adjusted EPS", i, 2)
    items = {}
    for x in lines(p)[i:]:
        if x.startswith("Adjusted EPS |"):
            break
        if "|" in x and bare(x) in NAMES:
            items[NAMES[bare(x)]] = row(p, bare(x), i, 2)[0]
    assert abs(e[0] + sum(items.values()) - adj[0]) < 0.025, (fy, e, items, adj)
    ch, be = round(sum(v for v in items.values() if v > 0), 2), round(-sum(v for v in items.values() if v < 0), 2)
    core = round(e[0] + ch - be, 2)
    dist = e[0] <= 0 or e[0] < core / 2 or e[0] > 2 * round(e[0] - be, 2)
    only = not any(items.get(k) for k in RECUR)     # to the cent, the published figure removes no recurring item in this year
    return {"fy": fy, "eps_gaap": e[0], "listed_charges_ps": ch, "listed_benefits_ps": be, "core_ps": core, "eps_company": adj[0], "items_ps": items,
            "distorted": dist, "company_figure_only_one_offs": only, "kept": not dist or only, "source": sid}


T = {fy: year_test(P[sid], sid, fy) for fy, sid in ((2017, "KHC12"), (2018, "KHC19"), (2019, "KHC25"), (2020, "KHC33"))}
assert [(T[y]["distorted"], T[y]["kept"]) for y in T] == [(True, False), (True, False), (False, True), (True, True)], T
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
RECUR_TXT = "also removes integration and restructuring expenses, which recur, and commodity hedge marks"
note17 = lambda e: (f"distorted by a one-off benefit: of GAAP {usd(e)} the Q4 2017 release puts ${-T[2017]['items_ps']['U.S. Tax Reform']:.2f} a share down to U.S. Tax "
                         f"Reform, more than all the rest of the year; no figure without only the one-offs is published (Adjusted EPS "
                         f"${T[2017]['eps_company']:.2f} {RECUR_TXT})")
note18 = lambda e: (f"a loss per share, {usd(e)} GAAP, with impairment losses of ${T[2018]['items_ps']['impairment losses']:.2f} a share in the Q4 2018 release; "
                    f"no figure without only the one-offs is published (Adjusted EPS ${T[2018]['eps_company']:.2f} {RECUR_TXT})")
SEG4, SEG4B = (["United States", "Canada", x, "Rest of World"] for x in ("Europe", "EMEA"))
SEG3 = ["United States", "International", "Canada"]


def groups(p, labels, total, start=0):
    """The year's net sales by segment and the organic growth stated beside them: the first reconciliation from START whose sales add to TOTAL."""
    ls = lines(p)
    for yy in range(start, len(ls)):
        if ls[yy] != YOY or not ls[yy + 1].startswith(labels[0] + " |"):
            continue
        blk = [i for i in range(max(0, yy - 16), yy) if bare(ls[i]) == labels[0]][:1]
        if not blk:
            continue
        a = [row(p, g, blk[0], stop=yy)[0] for g in labels]
        if sum(a) == total:
            b = [row(p, g, yy, stop=yy + 8) for g in labels]
            assert all(len(x) in (5, 6) for x in b), (p, b)
            return [[g, x, y[-3]] for g, x, y in zip(labels, a, b)], row(p, "Kraft Heinz", yy, stop=yy + 8)[-3]
    raise AssertionError((p, labels, total))


SH17 = "whole-year counts of the combined company from 2016, as the filings print them"
SH18 = SH17 + "; the loss year 2018's leaves out the dilutive awards"
STARTS = "the history starts with 2016, after the losses per share of 2014 and 2015"
WHY_GAAP = ("the company's Adjusted EPS also removes integration and restructuring expenses and unrealized gains and losses on commodity hedges: "
            "recurring items, so GAAP stands")
AT20 = (f"${T[2020]['eps_company']:.2f} for 2020 is the company's figure, which in that year removes, to the cent, only one-offs (impairment losses, debt "
        f"extinguishment costs, a tax benefit, sales of businesses); GAAP is ${T[2020]['eps_gaap']:.2f}, under half of it, a distorted year")
for fy, sid, labels in ((2017, "KHC12", SEG4), (2018, "KHC19", SEG4B), (2019, "KHC25", SEG4B), (2020, "KHC33", SEG3)):
    p, t = P[sid], T[fy]
    y = income(p, "Schedule 1", 2)
    g, org = groups(p, labels, y["ns"][0], at(p, "Schedule 3"))
    assert org == growth(p, "Schedule 3")["organic"] and y["eps"][0] == t["eps_gaap"]
    out = not t["kept"]
    a = {"fy": fy, "eps": None if out else (t["eps_company"] if t["distorted"] else t["eps_gaap"]), "eps_gaap": t["eps_gaap"], "revenue_m": y["ns"][0],
         "net_income_m": y["ni"][0], "diluted_shares_m": y["sh"][0], "pretax_margin": round(y["pti"][0] / y["ns"][0] * 100, 2),
         "tax_rate": round(y["tax"][0] / y["pti"][0], 4), "one_off_test": t, "excluded": out, "sales_growth": org, "groups": g,
         "groups_basis": f"{fy} net sales by segment, organic growth as stated (Q4 {fy} release)",
         "revenue_note": "net sales from 2016, as the latest filing reports each year; a year out of the EPS history keeps its net sales",
         "shares_note": SH17 if fy == 2017 else SH18,
         "normalization": f"GAAP diluted EPS ({WHY_GAAP}); {STARTS}" + (f"; {AT20}" if fy == 2020 else ""),
         "note": (f"FY{fy % 100} is out of the EPS history" if out else f"FY{fy % 100} {usd(t['eps_gaap'])} GAAP" if not t["distorted"] else
                  f"FY{fy % 100} ${t['eps_company']:.2f}, the company's figure (GAAP {usd(t['eps_gaap'])})")}
    if out:
        a["excluded_note"] = note17(t["eps_gaap"]) if fy == 2017 else note18(t["eps_gaap"])
    prints[f"Q4 {fy}"]["fy_actual"] = a

# ── the vintages ─────────────────────────────────────────────────────────────
KHC, HOLD = "The Kraft Heinz Company", "H.J. Heinz Holding Corporation"
SPAN = {2014: ("2013-12-30", "2014-12-28"), 2015: ("2014-12-29", "2016-01-03"), 2016: ("2016-01-04", "2016-12-31"), 2017: ("2017-01-01", "2017-12-30"),
        2018: ("2017-12-31", "2018-12-29"), 2019: ("2018-12-30", "2019-12-28"), 2020: ("2019-12-29", "2020-12-26")}
Q = [("We manufacture and market food and beverage products, including condiments and sauces, cheese and dairy, meals, meats, refreshment "
      "beverages, coffee, and other grocery products"), "We operate in a highly competitive industry.",
     "success depends on our ability to correctly predict, identify, and interpret changes in consumer preferences and demand",
     ("Retail consolidation and increasing retailer power could materially and adversely affect our product sales, financial condition, and "
      "operating results.")]
TENK = {2017: ("KHC13", SEG4), 2018: ("KHC22", SEG4B), 2019: ("KHC26", SEG4B), 2020: ("KHC35", SEG3)}
EPSROW = "Diluted"
vint, prev = {}, BASE["history_vintages"][-1]
eps_at = {y: prev["eps_gaap"][str(y)] for y in (2014, 2015, 2016)}
rev_at, sh_at = {2016: prev["revenue_usd_b"]["2016"]}, {2016: prev["diluted_shares_m"]["2016"]}


def excl(e):
    d = {"2014": f"a loss per share, {usd(e[2014])} GAAP (Heinz alone)",
         "2015": f"a loss per share, {usd(e[2015])} GAAP (Heinz, with Kraft from 2015-07-02, after preferred dividends)", "2017": note17(e[2017])}
    return {**d, "2018": note18(e[2018])} if 2018 in e else d


def kept(e):
    k = {"2016": e[2016]}
    if 2019 in e:
        k["2019"] = e[2019]
    if 2020 in e:
        k["2020"] = T[2020]["eps_company"]
    return k


def statement(p):
    i = next(i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Income" and any(y.startswith("Net sales |") for y in lines(p)[i:i + 8]))
    ns, pti = row(p, "Net sales", i, 3), row(p, "Income/(loss) before income taxes", i, 3)
    return ns, pti, row(p, "Provision for/(benefit from) income taxes", i, 3), row(p, "Diluted earnings/(loss)", i, 3)


for fy, (sid, labels) in TENK.items():
    p = P[sid]
    i6 = [i for i, x in enumerate(lines(p)) if x == "Item 6. Selected Financial Data."][-1]
    ys = [fy - k for k in range(5)]
    rv, ep = row(p, "Net sales", i6), row(p, EPSROW, i6)
    ns, pti, tax, e3 = statement(p)
    assert rv[:3] == ns and ep[:3] == e3, (fy, rv, ns, ep, e3)
    for k, y in enumerate(ys if fy != 2017 else ys[:4]):
        eps_at[y] = ep[k]
        if y >= 2016:
            rev_at[y] = round(rv[k] / 1000, 4)
    dil = row(p, "Weighted average shares of common stock outstanding, including dilutive effect", n=3)
    for k, y in enumerate(ys[:3]):
        if y >= 2016:
            sh_at[y] = dil[k]
    chk = max(int(y) for y in kept(eps_at))         # the last year in the EPS history: display check only
    j = ys.index(chk)
    i_cf = next(i for i, x in enumerate(lines(p)) if bare(x) == "Net cash provided by/(used for) operating activities" and len(values(x)) == 3)
    fcf = round((row(p, "Net cash provided by/(used for) operating activities", i_cf, 3)[0] + row(p, "Capital expenditures", i_cf, 3)[0]) / 1000, 3)
    g, org = groups(p, labels, ns[0])
    tests = {**prev["one_off_tests"], **{str(y): T[y] for y in T if y <= fy}}
    n_eps = {str(y): e for y, e in sorted(eps_at.items())}
    v = {"published": DATE[sid], "source": sid, "kind": f"FY{fy} 10-K", "fy_label": f"FY{fy % 100}",
         "periods": {str(y): {"issuer": KHC if y > 2014 else HOLD, "start": SPAN[y][0], "end": SPAN[y][1], "months": 12, "revenue_m": rv[k],
                              "eps_diluted": ep[k]} for k, y in enumerate(ys if fy != 2017 else ys[:4])},
         "eps_normalized": kept(eps_at), "eps_gaap": n_eps, "eps_excluded": excl(eps_at), "one_off_tests": tests,
         "revenue_usd_b": {str(y): x for y, x in sorted(rev_at.items())}, "diluted_shares_m": {str(y): x for y, x in sorted(sh_at.items())},
         "prev_fy_pretax_margin": round(pti[j] / ns[j] * 100, 2), "check_year": chk, "tax_rate": round(tax[j] / pti[j], 4),
         "prev_fy_sales_growth": org, "fcf_b": fcf, "fcf_label": f"FY{fy % 100}", "groups": g,
         "groups_basis": f"{fy} net sales by segment, organic growth as stated (FY{fy} 10-K)",
         "revenue_note": prints[f"Q4 {fy}"]["fy_actual"]["revenue_note"], "shares_note": SH17 if fy == 2017 else SH18,
         "normalization": prints[f"Q4 {fy}"]["fy_actual"]["normalization"], "words_from": f"FY{fy} 10-K ({sid})", "why_quotes": [quote(p, x) for x in Q]}
    if fy == 2018:
        i = next(i for i, x in enumerate(lines(p)) if x.startswith("Diluted earnings/(loss) | 2.81"))
        assert row(p, "Diluted earnings/(loss)", i)[:3] == [2.81, -0.03, 2.78] and eps_at[2016] == 2.78 and eps_at[2017] == 8.91
        v["normalization"] += "; 2016 is $2.78 as this 10-K restates it ($2.81 before)"
        v["revenue_note"] += "; 2016 and 2017 as this 10-K restates and recasts them"
    vint[sid] = prev = v
    if fy == 2017:      # the recast of 2017 for the new segments and the 2018 accounting standards: a vintage of its own day
        r = P["KHC14"]
        i = at(r, "Consolidated Statement of Income")
        rn, re_ = row(r, "Net sales", i, 1)[0], row(r, "Diluted earnings/(loss)", i, 1)[0]
        assert re_ == ep[0] and row(r, "Income/(loss) before income taxes", i, 1)[0] == pti[0]
        i = at(r, "Year Ended December 30, 2017")
        gg = [[lab, row(r, lab, i)[0], {x[0]: x[2] for x in g}.get(lab) if lab in ("United States", "Canada") else None] for lab in SEG4B]
        assert sum(x[1] for x in gg) == rn
        rev_at[2017] = round(rn / 1000, 4)
        vint["KHC14"] = {**json.loads(json.dumps(v)), "published": DATE["KHC14"], "source": "KHC14", "kind": "8-K of 2018-03-27, 2017 recast",
                         "revenue_usd_b": {str(y): x for y, x in sorted(rev_at.items())}, "groups": gg, "also_sources": [sid],
                         "groups_basis": "2017 net sales by the segments of 2018, recast (8-K of 2018-03-27); the United States' and Canada's organic "
                                         "growth as the FY2017 10-K states it",
                         "revenue_note": v["revenue_note"] + "; 2017 as recast for the new revenue standard and customer incentives ($147 million less), "
                                         "2016 not recast"}
        vint["KHC14"]["periods"]["2017"]["revenue_m"] = rn
        quote(r, "had no impact on our consolidated net income or diluted earnings per share for any of the prior periods presented.")
        quote(r, "a decrease to net sales of $147 million")
    if fy == 2019:      # the FY2019 10-K's items recast for the segments of 2020
        r = P["KHC32"]
        i6 = next(i for i, x in enumerate(lines(r)) if x == "Consolidated Statements of Income" and any(y.startswith("Net sales |") for y in lines(r)[i:i + 8]))
        assert row(r, "Net sales", i6, 3) == ns and row(r, "Diluted earnings/(loss)", i6, 3) == e3
        gg, o2 = groups(r, SEG3, ns[0])
        assert o2 == org
        vint["KHC32"] = {**json.loads(json.dumps(v)), "published": DATE["KHC32"], "source": "KHC32", "kind": "8-K of 2020-11-13, FY2019 10-K recast",
                         "groups": gg, "also_sources": [sid], "groups_basis": "2019 net sales by the segments of 2020, organic growth as stated (8-K of 2020-11-13)"}
sheet["history_vintages"] += sorted(vint.values(), key=lambda v: v["published"])
sheet["prints"] += list(prints.values())
assert [v["fcf_b"] for v in vint.values()] and vint["KHC13"]["fcf_b"] == -0.69 and vint["KHC22"]["eps_gaap"]["2015"] == -0.38

# ── the dividend cut, the text notes, the theme readings ─────────────────────
sheet["dividends"].append(
    {"published": DATE["KHC22"], "source": "KHC22", "quarterly": 0.40, "annual": 1.60,
     "note": "declared 2019-02-21, again 2019-05-21; first stated in a filing by this 10-K",
     "quote": quote(P["KHC22"], "on February 21, 2019, our Board of Directors declared a cash dividend of $0.40 per share of common stock")})
quote(P["KHC13"], "on February 16, 2018, our Board of Directors declared a cash dividend of $0.625 per share of common stock")
for f in glob.glob(os.path.join(SP, "eightk", "*-19-*", "*.rows.txt")):   # no 8-K of 2019 before the 10-K states the new rate
    acc = os.path.basename(os.path.dirname(f))
    if not os.path.basename(f).startswith("XML") and FILINGS[acc][0] < "2019-06-07":
        assert not re.search(r"dividend[^.]{0,80}\$0\.40|\$0\.40[^.]{0,80}dividend", " ".join(lines(f))), f


def note(sid, kind, text, q, **kw):
    sheet["notes"].append({"published": DATE[sid], "source": sid, "kind": kind, "text": text, "quote": quote(P[sid], q), **kw})


note("KHC18", "sale", "an agreement to sell the Canadian natural cheese business, about $427 million of 2017 net sales",
     "contributed approximately $560 million CAD (approximately $427 million USD at current FX rates) to Kraft Heinz’s net sales in 2017")
note("KHC19", "investigation", "an SEC subpoena of October 2018 on procurement accounting and the company's own investigation",
     "The Company received a subpoena in October 2018 from the U.S. Securities and Exchange Commission")
note("KHC20", "late_filing", "the FY2018 10-K will not be filed on time", "it will not be filing by the prescribed due date its Annual Report on Form 10-K "
     "for the fiscal year ended December 29, 2018")
note("KHC21", "restatement", "the company says that its 2016 and 2017 statements should no longer be relied upon; it puts the effect on 2016's diluted EPS at "
     "$(0.01), a preliminary estimate, so the last published figures stand here until the 10-K", "should no longer be relied upon because of certain misstatements "
     "contained in those financial statements")
assert row(P["KHC21"], "2016 as Reported", at(P["KHC21"], "Diluted EPS as Previously Reported or Furnished(c) | Estimate of Misstatements (Unaudited) | "
                                              "Diluted EPS as Restated (Unaudited) | % Change"))[:3] == [2.81, -0.01, 2.80]
note("KHC27", "business_update", "the company expects Q1 2020 net sales growth of about 3%, on COVID-19 demand (a preliminary quarter, no field)",
     "Surging Demand Driving ~3% Expected Q1 Net Sales Growth, ~6% Organic Net Sales Growth")
note("KHC30", "sale", "an agreement to sell the natural cheese business, about $1.8 billion of a year's net sales",
     "contributed approximately $1.8 billion USD to Kraft Heinz’s net sales for the twelve months ended June 27, 2020")
note("KHC34", "sale", "an agreement to sell the nuts business, about $1.1 billion of 2020 net sales",
     "The business being sold contributed approximately $1.1 billion to Kraft Heinz’s net sales for fiscal year 2020")
note("KHC35", "sale", "agreements to sell the nuts and the natural cheese businesses are pending",
     "On February 10, 2021, we entered into a definitive agreement with Hormel Foods Corporation")
note("KHC38", "sale", "the sale of the nuts business closed in the second quarter of 2021; that of the natural cheese business is pending",
     "The Nuts Transaction closed in the second quarter of 2021.", replaces="KHC35")
quote(P["KHC38"], "primarily relating to the divestiture of certain of our cheese businesses")
note("KHC39", "investigation", "the SEC investigation is settled, with a civil penalty of $62 million", "has agreed to pay a civil penalty of $62 million")

RISK, EFFECT = (BASE["theme_reads"][-1][k] for k in ("risk_quote", "effect_quote"))
ABSENT = {"STREAMING": "streaming", "EV": "electric vehicle", "CRYPTO": "cryptocurrency"}
for fy, (sid, _) in TENK.items():
    p, doc, t = P[sid], f"FY{fy} 10-K", " ".join(lines(P[sid])).lower()
    out = "out of scope: a food and beverage manufacturer, and "
    add = lambda theme, reading, **kw: sheet["theme_reads"].append({"theme": theme, "published": DATE[sid], "source": sid, "doc": doc, "reading": reading, **kw})
    assert not re.search(r"streaming|electric vehicle|cryptocurr|bitcoin|greenhouse|cyclical", t), doc
    hits = [x for x in lines(p) if re.search(r"\bcloud\b", x, re.I)]
    assert bool(hits) == (fy > 2017) and all("hosted cloud computing" in x.lower() for x in hits), (doc, hits)
    add("CLOUD", out + (f"the {doc} names cloud computing only in its notes on accounting standards" if hits else f"the {doc} contains no word 'cloud'"))
    for th in ("STREAMING",) if fy == 2017 else ABSENT:
        add(th, out + f"the {doc} contains no word '{ABSENT[th]}'")
    assert t.count("climate change") == 2, doc
    add("ENERGY_TRANSITION", f"out of scope: the company holds no reserves and no refinery, and the {doc} names climate change only among the forces that move "
                             "raw material supply and prices")
    add("ECOMMERCE", "on the watch list in the 10-K's own words", risk_quote=quote(p, RISK), effect_quote=quote(p, EFFECT))

sheet["adds_nothing"] += ["2018-2021: " + x for x in (
    "8-K of 2018-02-15 (a conference presentation: multi-year aims, no figure for the year)",
    "8-Ks on debt, tender offers and credit agreements (2018-06-15, 2019-03-22, 2019-05-10, 2019-07-31, 2019-09-03, 2019-09-12, 2019-09-25, 2020-03-24, "
    "2020-05-05, 2020-05-18, 2020-10-13, 2021-02-22, 2021-04-12, 2021-06-07, 2021-11-18, 2021-11-19)",
    "8-Ks on directors, officers, votes and a blackout notice (2018-01-31 to 2021-05-12), the listing notices for the late 10-K and 10-Q (2019-03-15, "
    "2019-05-21) and the late-filing forms (2019-02-28, 2019-05-10, 2019-08-08)",
    "8-K of 2019-06-07 (the 10-K's filing, a new director and the new chief executive's pay)",
    "8-K of 2020-09-15 (the investor day: long-term growth targets and an outlook in words on organic net sales and EBITDA; no figure the method takes)",
    "8-K of 2021-09-08 (a conference presentation)",
    "the 10-Qs beyond their releases: the dividend rate repeated, small acquisitions agreed in 2021, impairments the releases state",
    "the restated 2017 and 2018 quarters in the FY2018 10-K: each print keeps the figures of its own release")]

# ── every earlier fact unchanged; order; write ──
for k in LISTS + ("adds_nothing",):
    assert sheet[k][:len(BASE[k])] == BASE[k], k
    if k != "adds_nothing":
        assert [x["published"] for x in sheet[k]] == sorted(x["published"] for x in sheet[k]), k
assert {k: sheet["sources"][k] for k in BASE["sources"]} == BASE["sources"]
assert all(sheet[k] == BASE[k] for k in BASE if k not in LISTS + ("adds_nothing", "sources"))
with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = os.path.join(SP, "checklist_khc_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
