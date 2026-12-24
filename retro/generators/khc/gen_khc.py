#!/usr/bin/env python3
"""Generate retro/facts/KHC.json (The Kraft Heinz Company, CIK 1637459, Nasdaq: KHC) for the range to 2017-12-29 from the filings.

The discipline of the other generators (retro/README.md, "KHC"): each figure from its own row by label under an anchored heading, each
quoted sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here,
never typed, and a verbatim checklist written. The stock lists on 2015-07-06, after H.J. Heinz Holding and Kraft Foods Group merged on
2015-07-02. The sheet holds: the merger prospectus and the FY2015 10-K (losses per share only, so no date can be built on them); the four
earnings releases of February to November 2017, the first of which prints the first full year of positive earnings per share (2016); the
FY2016 10-K; the dividends the 10-Qs state; the cash-flow restatement notice; the filings' own words for the durability and theme calls;
and the rule-T values of the filings public on the first buildable date (2017-02-17). Run:

    python3 retro/tools/edgar.py index 1637459 <dir>
    python3 retro/tools/edgar.py fetch 1637459 <dir> --from 2015-04-01 --to 2018-01-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A S-4 S-4/A 424B3
    python3 -I retro/generators/khc/gen_khc.py --filings <dir> [--out retro/facts/KHC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_khc.json

Later ranges (2018-2021 on) append with their own gen_khc_<range>.py, asserting this sheet's facts unchanged: the lists are ordered by
date and every key the builder reads is already present (empty where unused).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/KHC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_khc.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2017-12-29"
CIK = 1637459
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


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
    body = re.sub(r"\s*\|\s*\)", ")", x)
    out = []
    for c in body.split("|")[1:]:
        c = c.strip().replace("$", "").replace(",", "")
        if c in ("—", "–", "-"):
            out.append(0.0)
            continue
        m = re.fullmatch(r"(\()?(\d+(?:\.\d+)?)(\))?\s*(?:%|pp)?", c)
        if m:
            out.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
    return out


def rowline(p, label, after=None, start=None):
    ls = lines(p)
    i0 = start if start is not None else 0
    if after:
        i0 = next(i for i, x in enumerate(ls) if x == after)
    for i in range(i0, len(ls)):
        if ls[i].split("|")[0].strip() == label:
            CHECK.setdefault(p, []).append(ls[i])
            return ls[i]
    raise AssertionError((p, label, after))


def row(p, label, after=None, n=None, start=None):
    v = values(rowline(p, label, after, start))
    assert n is None or len(v) == n, (p, label, v)
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
SOURCES = {}


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    return p, day


# ── the filings ──────────────────────────────────────────────────────────────
pros, d_pros = source("KHC1", "0001193125-15-210617", "424B3__*", "H.J. Heinz Holding Corporation 424B3, merger prospectus of 2015-06-02")
k15, d_k15 = source("KHC2", "0001637459-16-000100", "10-K__*", "The Kraft Heinz Company FY2015 10-K")
q216, d_q216 = source("KHC3", "0001637459-16-000179", "10-Q__*", "The Kraft Heinz Company 10-Q for Q2 2016")
r316, d_r316 = source("KHC4", "0001637459-16-000204", "EX-99.1__*", "Kraft Heinz Q3 2016 earnings release (8-K, exhibit 99.1)")
r416, d_r416 = source("KHC5", "0001637459-17-000005", "EX-99.1__*", "Kraft Heinz Q4 and full-year 2016 earnings release (8-K, exhibit 99.1)")
k16, d_k16 = source("KHC6", "0001637459-17-000007", "10-K__*", "The Kraft Heinz Company FY2016 10-K")
r117, d_r117 = source("KHC7", "0001637459-17-000077", "EX-99.1__*", "Kraft Heinz Q1 2017 earnings release (8-K, exhibit 99.1)")
r217, d_r217 = source("KHC8", "0001637459-17-000099", "EX-99.1__*", "Kraft Heinz Q2 2017 earnings release (8-K, exhibit 99.1)")
q217, d_q217 = source("KHC9", "0001637459-17-000101", "10-Q__*", "The Kraft Heinz Company 10-Q for Q2 2017")
r317, d_r317 = source("KHC10", "0001637459-17-000110", "EX-99.1__*", "Kraft Heinz Q3 2017 earnings release (8-K, exhibit 99.1)")
r402, d_r402 = source("KHC11", "0001193125-17-334467", "8-K__*", "Kraft Heinz 8-K of 2017-11-06, Item 4.02: cash flow statements to be restated")
assert list(SOURCES.values()) == sorted(SOURCES.values(), key=lambda s: s["published"])

# ── the losses before the first positive year ────────────────────────────────
HEINZ = "SELECTED HISTORICAL CONSOLIDATED FINANCIAL DATA OF HEINZ"
i_h = [i for i, x in enumerate(lines(pros)) if x == HEINZ][-1]
pros_eps = row(pros, "Diluted", start=i_h, n=9)     # two quarters, FY2014, the 2013 periods, then H. J. Heinz Company's fiscal years
pros_rev = row(pros, "Sales(1)", start=i_h, n=9)
pros_pf = row(pros, "Diluted", start=next(i for i in range(i_h, 10**6) if lines(pros)[i].startswith("(Loss)/earnings per share applicable to common")))
IT6 = "Selected Financial Data:"
k_eps = row(k16, "Diluted", IT6, 7)                  # 2016, 2015, 2014, the 2013 successor and predecessor periods, fiscal 2013 and 2012
k_rev = row(k16, "Net sales(b)(d)", IT6, 7)
STMT = "Consolidated Statements of Income"


def statement(p, label, n=3):
    """A 10-K's own statement of income: the first row of that label with three annual figures after the pro forma tables."""
    i0 = next(i for i, x in enumerate(lines(p)) if x.startswith("The Kraft Heinz Company") and "Consolidated Statements of Income" in " ".join(lines(p)[i:i + 3])
              and any(y.startswith("Net sales |") for y in lines(p)[i:i + 14]))
    return row(p, label, start=i0)


k16s = {lab: statement(k16, lab) for lab in ("Net sales", "Gross profit", "Operating income", "Income/(loss) before income taxes",
                                             "Provision for/(benefit from) income taxes")}
k15s = {lab: statement(k15, lab) for lab in ("Net sales", "Gross profit")}
k15s["Operating income"] = statement(k15, "Operating income/(loss)")
Y3 = ("2016", "2015", "2014")
assert k16s["Net sales"] == k_rev[:3] and all(k15s[x][:2] == k16s[x][1:3] for x in k15s), (k16s, k15s)
eps15, eps14 = k_eps[1], k_eps[2]
assert row(k15, "Diluted", "Item 6. Selected Financial Data.")[:2] == [eps15, eps14]
assert eps15 < 0 and eps14 < 0 and k_eps[3] < 0

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = "no release, 10-Q or 10-K guides revenue, earnings or a margin in numbers"


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "exfx_pct": round(r["stated_pct"] - r["fx_pp"], 1), "organic_pct": r["organic"], "price_pct": r["price"], "volume_pct": r["volume"],
            "gross_margin": round(m(r["gp_m"], r["ns_m"]), 2),
            "gross_margin_bp": round((m(r["gp_m"], r["ns_m"]) - m(r["gp_prior_m"], r["ns_prior_m"])) * 100, 1),
            "op_margin": round(m(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((m(r["oi_m"], r["ns_m"]) - m(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


def growth_row(p, schedule):
    """The 'Kraft Heinz' total of the net sales reconciliation: stated growth, currency, (divestitures, 53rd week,) organic, price, volume/mix."""
    v = row(p, "Kraft Heinz", schedule)
    assert len(v) in (5, 6, 7), (p, v)
    return {"stated_pct": v[0], "fx_pp": v[1], "organic": v[-3], "price": v[-2], "volume": v[-1], "other_pp": round(sum(v[2:-3]), 1)}


def quarter_raw(p):
    s = lambda lab: row(p, lab, "Schedule 1")
    ns, gp, oi, ni = s("Net sales"), s("Gross profit"), s("Operating income"), s("Net income/(loss) attributable to common shareholders")
    sh, eps = s("Diluted shares outstanding"), s("Diluted earnings/(loss) per share")
    r = {"ns_m": ns[0], "ns_prior_m": ns[1], "gp_m": gp[0], "gp_prior_m": gp[1], "oi_m": oi[0], "oi_prior_m": oi[1], "ni_m": ni[0],
         "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.01, (p, r)
    return r


prints = []
for q, fy, qn, p, day, sid, sched, weeks in (
        ("Q4 2016", 2016, 4, r416, d_r416, "KHC5", "Schedule 3", "13 weeks against 14"), ("Q1 2017", 2017, 1, r117, d_r117, "KHC7", "Schedule 2", None),
        ("Q2 2017", 2017, 2, r217, d_r217, "KHC8", "Schedule 2", None), ("Q3 2017", 2017, 3, r317, d_r317, "KHC10", "Schedule 2", None)):
    r = {**quarter_raw(p), **growth_row(p, sched)}
    assert abs(pct(r["ns_prior_m"], r["ns_m"]) - r["stated_pct"]) < 0.051, (q, r)
    assert abs(r["stated_pct"] - r["fx_pp"] - r["other_pp"] - r["organic"]) < 0.11 and abs(r["price"] + r["volume"] - r["organic"]) < 0.11, (q, r)
    i_a = next(i for i, x in enumerate(lines(p)) if x.startswith("Adjusted EPS |"))
    adj = row(p, "Adjusted EPS", start=i_a)
    nq = f"Q{qn % 4 + 1} {fy + (qn == 4)}"
    pr = {"quarter": q, "fy": fy, "q": qn, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + "; the call at 5:00 p.m. Eastern Time that day", "raw": r, "eps_adjusted": adj[0],
          "eps_adjusted_prior": adj[1], **derived(r), "shares_note": "the quarter's average diluted shares, as the release prints them",
          "next_print": f"{nq} results (the release date was not yet public)",
          "guide": {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}}
    if weeks:
        pr["weeks_note"] = quote(p, "including a negative 4.6 percentage point impact from a 53rd week of shipments in 2015")
    prints.append(pr)
quote(r416, "The call begins today at 5:00 p.m. Eastern Time.")
g3 = growth_row(r316, "Schedule 3")
prints[0]["prior_quarter"] = {"quarter": "Q3 2016", "source": "KHC4", "volume_pct": g3["volume"], "organic_pct": g3["organic"]}

# ── the year 2016 in the Q4 2016 release ─────────────────────────────────────
s4 = lambda lab: row(r416, lab, "Schedule 1", 4)
ns, gp, oi, pti, tax = (s4(x) for x in ("Net sales", "Gross profit", "Operating income", "Income/(loss) before income taxes",
                                         "Provision for/(benefit from) income taxes"))
ni, sh, eps = s4("Net income/(loss) attributable to common shareholders"), s4("Diluted shares outstanding"), s4("Diluted earnings/(loss) per share")
assert eps[2] == k_eps[0] and eps[3] == eps15 and ns[2] == k_rev[0] and pti[2] == k16s["Income/(loss) before income taxes"][0]
S8 = "Schedule 8"
pf15 = row(r416, "Pro forma diluted EPS(a)", S8, 4)
adjusted = row(r416, "Adjusted EPS", S8, 4)
item = lambda lab: row(r416, lab, S8, 4)[2]
ITEMS = {"integration and restructuring expenses": item("Integration and restructuring expenses(b)(c)"), "merger costs": item("Merger costs(b)(d)"),
         "unrealized gains on commodity hedges": item("Unrealized losses/(gains) on commodity hedges(b)(e)"),
         "impairment losses": item("Impairment losses(b)(e)"), "nonmonetary currency devaluation": item("Nonmonetary currency devaluation(b)(f)"),
         "the preferred dividend's timing": item("Preferred dividend adjustment(g)")}
assert abs(eps[2] + sum(ITEMS.values()) - adjusted[2]) < 0.011, ITEMS
charges, benefits = round(sum(v for v in ITEMS.values() if v > 0), 2), round(-sum(v for v in ITEMS.values() if v < 0), 2)
core = round(eps[2] + charges - benefits, 2)
distorted = eps[2] < core / 2 or eps[2] > 2 * core
test16 = {"fy": 2016, "eps_gaap": eps[2], "listed_charges_ps": charges, "listed_benefits_ps": benefits, "core_ps": core, "items_ps": ITEMS,
          "distorted": distorted, "kept": not distorted, "source": "KHC5"}
assert test16["kept"]
def_adj = quote(r416, "unrealized losses/(gains) on commodity hedges, impairment losses, losses/(gains) on the sale of a business")
restr = quote(k16, "totaling $1.0 billion in 2016, $1.0 billion in 2015, and $637 million in 2014.")
WHY_GAAP = ("the company's Adjusted EPS also removes integration and restructuring expenses, booked in each of 2014, 2015 and 2016, and unrealized "
            "gains and losses on commodity hedges, a timing basis: recurring items, so GAAP stands")
G_LABELS = ("United States", "Canada", "Europe", "Rest of World")


def seg_groups(p, after):
    """The year's net sales by segment with the organic growth stated beside it, from the reconciliation table."""
    ls = lines(p)
    i0 = after(ls)
    yy = next(i for i in range(i0, i0 + 40) if ls[i].startswith("Year-over-year growth rates"))
    lab = lambda x: re.sub(r"\([a-z,]+\)$", "", x.split("|")[0].strip())
    out = []
    for g in G_LABELS:
        a = next(x for x in ls[i0:yy] if lab(x) == g)
        b = next(x for x in ls[yy:yy + 12] if lab(x) == g)
        CHECK.setdefault(p, []).extend([a, b])
        out.append([g, values(a)[0], values(b)[-3]])
    return out


g_rel = seg_groups(r416, lambda ls: ls.index("Schedule 4"))
g_k16 = seg_groups(k16, lambda ls: next(i for i, x in enumerate(ls) if x.startswith("Pro Forma Net Sales(a) |") and ls[i + 1] == "2016 (52 weeks)"))
assert g_rel == g_k16 and sum(x[1] for x in g_rel) == ns[2], (g_rel, g_k16)
year16 = growth_row(r416, "Schedule 4")
prints[0]["fy_actual"] = {
    "fy": 2016, "eps": eps[2], "eps_gaap": eps[2], "revenue_m": ns[2], "net_income_m": ni[2], "diluted_shares_m": sh[2],
    "pretax_margin": round(pti[2] / ns[2] * 100, 2), "tax_rate": round(tax[2] / pti[2], 4), "one_off_test": test16, "excluded": False,
    "sales_growth": year16["organic"], "groups": g_rel, "groups_basis": "2016 net sales by segment, organic growth as stated (Q4 2016 release)",
    "revenue_note": "net sales from 2016: the history starts after the loss of 2015",
    "shares_note": "2016 is the first count of the combined company for a whole year; 2015's average covers half a year of it: one count, no net buyback",
    "normalization": f"GAAP diluted EPS of 2016 (Adjusted EPS ${adjusted[2]:.2f} shown only: {WHY_GAAP}); the history starts with 2016, after the "
                     f"losses per share of 2014 and 2015",
    "note": f"GAAP diluted EPS ${eps[2]:.2f}, the first full year of positive earnings per share"}

# ── the vintages ─────────────────────────────────────────────────────────────
per = lambda start, end, months, rev, e, who, **kw: {"issuer": who, "start": start, "end": end, "months": months, "revenue_m": rev, "eps_diluted": e, **kw}
HOLD, KHC, HNZ = "H.J. Heinz Holding Corporation", "The Kraft Heinz Company", "H. J. Heinz Company (predecessor, its own shares, bought out on 2013-06-07)"
Q_COMP = "We operate in a highly competitive industry."
Q_CONS = "Our financial success depends on our ability to correctly predict, identify, and interpret changes in consumer preferences and demand"
Q_RETAIL = ("Retail consolidation and increasing retailer power could materially and adversely affect our product sales, financial condition, and "
            "operating results.")
Q_BUS = ("We manufacture and market food and beverage products, including condiments and sauces, cheese and dairy, meals, meats, refreshment "
         "beverages, coffee, and other grocery products, throughout the world")
for p in (k15, k16):
    t = " ".join(lines(p)).lower()
    assert not re.search(r"\bcloud\b|streaming|cyclical|greenhouse", t), p
assert "e-commerce" not in " ".join(lines(k15)).lower()


def fcf(p):
    i0 = next(i for i, x in enumerate(lines(p)) if x.startswith("Net cash provided by/(used for) operating activities |") and len(values(x)) in (3, 5))
    o = row(p, "Net cash provided by/(used for) operating activities", start=i0)[0]
    return round((o + row(p, "Capital expenditures", start=i0)[0]) / 1000, 3)


loss = lambda e: f"$({-e:.2f})"
EXCL = {"2014": f"a loss per share, {loss(eps14)} GAAP (Heinz alone)",
        "2015": f"a loss per share, {loss(eps15)} GAAP (Heinz, with Kraft from 2015-07-02, after preferred dividends)"}
words15 = dict(words_from="FY2015 10-K (KHC2)", why_quotes=[quote(k15, x) for x in (Q_BUS, Q_COMP, Q_CONS, Q_RETAIL)])
words16 = dict(words_from="FY2016 10-K (KHC6)", why_quotes=[quote(k16, x) for x in (Q_BUS, Q_COMP, Q_CONS, Q_RETAIL)])
fy13 = {"2013 successor period": per("2013-02-08", "2013-12-29", 11, k_rev[3], k_eps[3], HOLD),
        "2013 predecessor period": per("2013-04-29", "2013-06-07", 1, k_rev[4], k_eps[4], HNZ),
        "fiscal 2013": per("2012-04-30", "2013-04-28", 12, k_rev[5], k_eps[5], HNZ, predecessor=True),
        "fiscal 2012": per("2011-04-28", "2012-04-29", 12, k_rev[6], k_eps[6], HNZ, predecessor=True)}
vint = [
    {"published": d_pros, "source": "KHC1", "kind": "merger prospectus", "fy_label": "FY14",
     "periods": {"2014": per("2013-12-30", "2014-12-28", 12, pros_rev[2], pros_eps[2], HOLD, eps_pro_forma=pros_pf[-1])},
     "eps_normalized": {}, "eps_gaap": {"2014": pros_eps[2]}, "eps_excluded": {"2014": f"a loss per share, {loss(pros_eps[2])}"}},
    {"published": d_k15, "source": "KHC2", "kind": "FY2015 10-K", "fy_label": "FY15",
     "periods": {"2015": per("2014-12-29", "2016-01-03", 12, k15s["Net sales"][0], eps15, KHC, eps_pro_forma=pf15[3], eps_adjusted_pro_forma=adjusted[3]),
                 "2014": per("2013-12-30", "2014-12-28", 12, k15s["Net sales"][1], eps14, HOLD), **fy13},
     "eps_normalized": {}, "eps_gaap": {"2014": eps14, "2015": eps15}, "eps_excluded": EXCL, "one_off_tests": {},
     "revenue_usd_b": {}, "diluted_shares_m": {}, "revenue_note": "", "shares_note": "", "normalization": "",
     "fcf_b": fcf(k15), "fcf_label": "FY15", **words15},
    {"published": d_k16, "source": "KHC6", "kind": "FY2016 10-K", "fy_label": "FY16",
     "periods": {"2016": per("2016-01-04", "2016-12-31", 12, k_rev[0], k_eps[0], KHC),
                 "2015": per("2014-12-29", "2016-01-03", 12, k_rev[1], eps15, KHC), "2014": per("2013-12-30", "2014-12-28", 12, k_rev[2], eps14, HOLD), **fy13},
     "eps_normalized": {"2016": k_eps[0]}, "eps_gaap": {"2014": eps14, "2015": eps15, "2016": k_eps[0]}, "eps_excluded": EXCL,
     "one_off_tests": {"2016": test16}, "revenue_usd_b": {"2016": round(k_rev[0] / 1000, 4)}, "diluted_shares_m": {"2016": sh[2]},
     "prev_fy_pretax_margin": round(k16s["Income/(loss) before income taxes"][0] / k_rev[0] * 100, 2), "check_year": 2016,
     "tax_rate": round(k16s["Provision for/(benefit from) income taxes"][0] / k16s["Income/(loss) before income taxes"][0], 4),
     "prev_fy_sales_growth": year16["organic"],
     "fcf_b": fcf(k16), "fcf_label": "FY16", "groups": g_k16, "groups_basis": "2016 net sales by segment, organic growth as stated (FY2016 10-K)",
     **{k: prints[0]["fy_actual"][k] for k in ("revenue_note", "shares_note", "normalization")}, **words16}]
assert abs(row(k16, "Kraft Heinz", "Year-over-year growth rates")[-3] - year16["organic"]) < 1e-9

# ── dividends, the withdrawn proposal, the cash-flow restatement, theme readings ─
dividends = [
    {"published": d_q216, "source": "KHC3", "quarterly": 0.60, "annual": 2.40, "note": "declared 2016-08-04",
     "quote": quote(q216, "on August 4, 2016, our Board of Directors declared a cash dividend of $0.60 per share of common stock")},
    {"published": d_q217, "source": "KHC9", "quarterly": 0.625, "annual": 2.50, "note": "declared 2017-08-03",
     "quote": quote(q217, "on August 3, 2017, our Board of Directors declared a cash dividend of $0.625 per share of common stock")}]
quote(k16, "The present annualized dividend rate is $2.40 per share of common stock.")
u = next(x for x in lines(k16) if x.startswith("On February 17, 2017, we disclosed that we approached Unilever"))
CHECK[k16].append(u)
notes = [
    {"published": d_k16, "source": "KHC6", "kind": "proposal", "text": "a proposal to combine with Unilever, disclosed on 2017-02-17, was withdrawn",
     "quote": quote(k16, "On February 17, 2017, we disclosed that we approached Unilever plc / Unilever N.V. (“Unilever”) with a comprehensive proposal")},
    {"published": d_r402, "source": "KHC11", "kind": "cash_flow",
     "text": "the Q1 and Q2 2017 cash flow statements are restated (receipts on sold receivables move from operating to investing), so FY16's "
             "free cash flow above is on the old basis; earnings and net sales do not change",
     "quote": quote(r402, "do not impact any other components of our consolidated financial statements, including, without limitation, cash and cash "
                          "equivalents, net income, net sales or any other financial data")}]
assert re.search(r"withdr[ae]w", u), u
Q_EC = ("technology-based systems, which give consumers the ability to shop through e-commerce websites and mobile commerce applications, are also "
        "significantly altering the retail landscape in many of our markets.")
Q_EC2 = ("If we are unable to adjust to developments in these changing landscapes, we may be disadvantaged in key channels and with certain "
         "consumers, which could materially and adversely affect our product sales, financial condition, and operating results.")
theme_reads = []
for doc, p, d, sid in (("FY2015 10-K", k15, d_k15, "KHC2"), ("FY2016 10-K", k16, d_k16, "KHC6")):
    out = f"out of scope: a food and beverage manufacturer, and the {doc} contains no word "
    theme_reads += [{"theme": "CLOUD", "published": d, "source": sid, "doc": doc, "reading": out + "'cloud'"},
                    {"theme": "STREAMING", "published": d, "source": sid, "doc": doc, "reading": out + "'streaming'"},
                    {"theme": "ENERGY_TRANSITION", "published": d, "source": sid, "doc": doc,
                     "reading": f"out of scope: the company holds no reserves and no refinery, and the {doc} names climate change only among the "
                                "forces that move raw material supply and prices"},
                    {"theme": "ECOMMERCE", "published": d, "source": sid, "doc": doc,
                     "reading": f"the {doc} contains no word 'e-commerce'; its risk is retail consolidation"} if doc == "FY2015 10-K" else
                    {"theme": "ECOMMERCE", "published": d, "source": sid, "doc": doc, "reading": "on the watch list in the 10-K's own words",
                     "risk_quote": quote(k16, Q_EC), "effect_quote": quote(k16, Q_EC2)}]

# ── rule T over the years the filings public on the first buildable date report (the FY2015 10-K and the Q4 2016 release) ──
def rt(vals, unit, unit_name, src):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": False, "values": vals, "source": src,
            "thresholds": {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


s15 = quote(k15, "Excluding these impacts, Pro Forma Organic Net Sales(1) declined 1.6% as unfavorable volume/mix (2.6 pp) was partially offset by "
                 "higher net pricing (1.0 pp).")
m15 = re.search(r"declined ([\d.]+)% as unfavorable volume/mix \(([\d.]+) pp\) was partially offset by higher net pricing \(([\d.]+) pp\)", s15)
org15, vol15, price15 = -float(m15[1]), -float(m15[2]), float(m15[3])
gm = {"2016": gp[2] / ns[2], **{y: k15s["Gross profit"][i] / k15s["Net sales"][i] for i, y in enumerate(("2015", "2014"))}}
om = {"2016": oi[2] / ns[2], **{y: k15s["Operating income"][i] / k15s["Net sales"][i] for i, y in enumerate(("2015", "2014"))}}
step = lambda m: {y: round((m[y] - m[str(int(y) - 1)]) * 10000, 1) for y in ("2015", "2016")}
SRC2 = "KHC2 (2015), KHC5 (2016)"
rule_t = {"volume": rt({"2015": vol15, "2016": year16["volume"]}, 1, "%", SRC2), "price": rt({"2015": price15, "2016": year16["price"]}, 1, "%", SRC2),
          "organic": rt({"2015": org15, "2016": year16["organic"]}, 1, "%", SRC2), "gross_margin": rt(step(gm), 10, "bp", SRC2),
          "op_margin": rt(step(om), 10, "bp", SRC2)}

listing = {"first_trading_day": "2015-07-06", "exchange": "Nasdaq", "symbol": "KHC", "source": "KHC2", "published": d_k15,
           "quote": quote(k15, "July 6, 2015 (the first day our common stock began trading on NASDAQ)"),
           "merger_quote": quote(k15, "We completed the 2015 Merger on July 2, 2015.")}
adds_nothing = [
    "S-4 of 2015-04-10 and its amendments (superseded by the prospectus of 2015-06-02)",
    "8-Ks of 2015-06-18 to 2015-07-09 (the preferred and warrant exercises, the closing, the debt guarantees, directors)",
    "8-Ks of 2015-08-10: the Q2 2015 releases of Heinz and of Kraft (quarters), and Kraft Foods Group's recast FY2014 statements (another listing's shares)",
    "8-Ks of 2015-11-04 and 2015-11-05 (pro forma statements; the Q3 2015 release) and the 2015 10-Qs: quarters only",
    "8-K of 2016-02-25 (the Q4 2015 release): the year's loss per share, which the FY2015 10-K repeats",
    "the 2016 releases for Q1 to Q3 and their 10-Qs: quarters and nine months, no full year (Q3's volume/mix is the first print's comparison)",
    "8-Ks on debt and exchange offers (2016-05-06, 2016-05-25, 2016-07-07, 2016-07-19, 2016-08-19, 2017-08-10), the redemption notice (2016-06-07)",
    "8-Ks on directors, officers, votes, by-laws and the fiscal year-end (2016-02-12, 2016-04-26, 2016-10-21, 2016-12-09, 2017-04-21, 2017-09-08, "
    "2017-10-27, 2017-11-22, 2017-12-11)",
    "10-Q/As of 2017-11-07 for Q1 and Q2 2017 (the cash flow statements the 8-K announces) and the Q1 and Q3 2017 10-Qs beyond their releases"]
sheet = {
    "_doc": "Dated fact sheet for KHC (The Kraft Heinz Company), generated by retro/generators/khc/gen_khc.py from the filings; every value carries "
            "its source and publication date. Rules and calls: retro/README.md, \"KHC\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "KHC", "company": "The Kraft Heinz Company",
    "price_basis": "Yahoo's close as traded (no split or distribution of shares recorded)", "series_start": "2015-07-06", "listing": listing,
    "sources": SOURCES, "history_vintages": vint, "restatements": [], "prints": prints, "guide_words": [], "guides": [], "dividends": dividends,
    "buyback_programs": [], "events": [], "splits": [], "distributions": [], "company_names": [], "theme_reads": theme_reads, "notes": notes,
    "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "KHC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_khc.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
