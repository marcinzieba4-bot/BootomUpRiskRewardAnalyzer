#!/usr/bin/env python3
"""Extend retro/facts/FCX.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fcx_2014.py: each raw figure is read from its own row by label (the row text is kept in the fact),
every rate, margin and change is computed, every quote is asserted present in its own filing word for word, and a verbatim checklist is
written. No filing accepted after 2021-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 831259 <dir>
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fcx/gen_fcx_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/FCX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fcx_2018.json

--facts-in is the 2008-2017 sheet gen_fcx_2014.py writes; without it the sheet on disk is cut back to its facts of 2008-2017. Either way
its SHA-256 must be the committed 2008-2017 sheet's.
"""
import argparse
import copy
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FCX.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2018-01-01", "2021-12-31", "2017-12-31"
OLD_SHA = "c1599da53d6e8a2f38f8f46bf88d8e8e85bf4ae2edbc19257d100da5936789f8"
CIK = 831259
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FCX")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals"):
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if int(k[2:6]) <= 2016}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")
LAST_ROW = []


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (each in turn, if a list; footnote letters dropped)."""
    lines, i0 = text(p)[1], 0
    for a in [after] if isinstance(after, str) else after or []:
        i0 = next(i for i in range(i0, len(lines)) if re.search(a, lines[i])) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


def src(acc, title, supports):
    sid = f"FC{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
NAME = "Freeport-McMoRan Inc."
money = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
UNUSED = "a volume outlook, no input of method r2 (the XOM production rule)"
SAL = r"Sales(, excluding purchases)?[a-z]?"
INCST = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
SOD = r"^SUMMARY OPERATING DATA"
PTX = r".*before income taxes and equity in affiliated companies[’'] net .*(earnings|losses).*"
TAX = r".*(Provision for|[Bb]enefit from).* income taxes[a-z]?"
ADJ = (r"adjusted net (?:income|loss) attributable to common stock totaled \$[\d.]+ (?:million|billion)(?:,| or|, or)? \(?\$[\d.]+ per share\)?")
G17 = "the gap is the price of metals, the gold volumes and the oil and gas properties sold in 2016, still in the year-ago revenue"
GM = "the gap is the price of metals and the gold and molybdenum volumes"
NOTK = "without Tenke Fungurume in both years"
TOTAL = r"Adjusted net income attributable to common stock"


def items(p, net, rows, disc, total):
    """The year's after-tax items of the release's adjusted net income table: each row asserted; continuing operations only."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.match(r"(?i)^adjusted net (income|\(loss\) income|income \(loss\))\s*$", x.strip()))
    i0 = next(i for i in range(i0, len(lines)) if re.match(r"^\s*Years Ended December 31,", lines[i]))
    i1 = next(i for i in range(i0, len(lines)) if re.match("^" + TOTAL, lines[i].strip()))
    tab = [re.sub(r"\s+", " ", x).strip() for x in lines[i0:i1 + 1] if "|" in x]

    def after_tax(label):
        x = [x for x in tab if x.split("|")[0].strip() == label]
        assert len(x) == 1, (label, x)
        CHECK.setdefault(p, []).append(x[0])
        v = [c.strip() for c in x[0].split("|")[1:]]
        v = [c for c in v if NUM.match(c) or c == "N/A"]
        return num(v[1])
    own = [x.split("|")[0].strip() for x in tab if x.split("|")[0].strip() and not re.match(r"^(20\d\d|Pre-tax|Net .*attributable to common stock|\(?\d|" + TOTAL + ")", x)]
    assert set(own) == set(rows) | {disc} or set(own) == set(rows), (sorted(own), rows)      # every listed row is counted
    got = [after_tax(r) for r in rows]
    d = after_tax(disc) if disc in own else 0.0
    assert abs(sum(got) + d - total) <= 1.01, (sum(got), d, total)                           # the table's own total, to its rounding
    return got, net - d


def prt(acc, q, fy, n, gap=GM, rn=None, cn=None, one_off=None, loss=None):
    """n: figures per row (2 for a first quarter, 4 with the year to date or the year); rn, cn: notes on the revenue and copper basis."""
    p, quarter = path(acc, "EX-99.1__*991.rows.txt"), f"Q{q} {fy}"
    sid = src(acc, f"Freeport-McMoRan {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, copper and gold sold, unit net cash costs, "
              "pre-tax income, diluted EPS, cash and debt; the year's sales outlook")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"PHOENIX, AZ, (\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    rev = row(p, "Revenues[a-c,]*", n)
    e = row(p, "Continuing operations", n, after=r"^Diluted net .*per share of common stock:") if fy < 2020 else \
        row(p, r"Diluted net .*per share of common stock", n)
    pt = row(p, PTX, n, after=INCST)
    cu = row(p, SAL, n, after=[SOD, r"^Copper \(millions of recoverable pounds\)"])
    au = row(p, SAL, n, after=[SOD, r"^Gold \(thousands of recoverable ounces\)"])
    uc = row(p, r"Unit net cash costs per pound[a-z]?", n, after=SOD)
    sh = row(p, r"Diluted weighted-average common shares outstanding", n)
    cash = row(p, "Cash and cash equivalents", 2, after=r"BALANCE SHEETS")
    dm = re.search(r"consolidated debt totaled \$[\d.]+ billion", text(p)[0])
    debt = quote(p, dm.group(0)) if dm else f"total debt ${row(p, 'Total debt, including current portion', 2, nth=1)[0]:,.0f}M"
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    uc0, uc1 = round(uc[1] * 100, 1), round(uc[0] * 100, 1)
    g = None if e[1] == 0 else pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "cu_mlb": cu[0], "cu_prior_mlb": cu[1],
                 "cost_c": uc1, "cost_prior_c": uc0}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "cu_pct": pct1(cu[1], cu[0]), "cost_chg": round(uc1 - uc0 + 0.0, 1),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3), "debt_note": debt,
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (f" ({rn})" if rn else ""),
         "cu_note": f"copper sold from the mines {cu[0]:,.0f}M pounds vs {cu[1]:,.0f}M" + (f" ({cn})" if cn else "") +
                    f", gold {au[0]:,.0f}K ounces vs {au[1]:,.0f}K",
         "cost_note": f"consolidated unit net cash cost ${uc[0]:.2f} a pound of copper vs ${uc[1]:.2f}",
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(e[0])} vs {usd(e[1])}" +
                     (" (no growth rate over $0.00: n/m)" if g is None else ""), "next_print": NEXT[q], "gap_text": gap}
    d["adj_note"] = "the company says '" + quote(p, re.search(ADJ, text(p)[0]).group(0)) + "' for the quarter"
    if q == 4:                               # the full year, ahead of the 10-K
        tx = row(p, TAX, 4, after=INCST)
        cf, cx = row(p, "Operating cash flows[a-z]?", 4), row(p, "Capital expenditures[a-z]?", 4)
        d["rows"] = LAST_ROW[k0:]
        d["fy_actual"] = full_year(p, quarter, fy, e, rev, sh, pt, tx, cu, uc, cf, cx, d["cash_b"], one_off, loss, cn, f"{quarter} release")
    PR.append(d)
    return p, d


def full_year(p, quarter, fy, e, rev, sh, pt, tx, cu, uc, cf, cx, cash_b, one_off, loss, cn, doc):
    y2 = f"FY{fy % 100:02d}"
    if loss:
        assert e[2] < 0, quarter
        note = f"GAAP diluted EPS from continuing operations {usd(e[2])}, a loss: excluded"
    else:
        got, net = items(p, *one_off)
        without = net - sum(got)         # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
        assert 0.5 < net / without < 2, (quarter, net, without)
        note = (f"GAAP diluted EPS from continuing operations {usd(e[2])}; the after-tax items the release lists net to ${sum(got):+,.0f}M "
                f"against ${net:,.0f}M of net income from continuing operations attributable to common stock, far from the AAPL FY2002 test and its mirror")
    a = {"fy": fy, "fy_label": y2, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
         "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{y2} income from continuing operations before income taxes and equity in "
         f"affiliates {money(pt[2])} / revenues ${rev[2]:,.0f}M ({doc})", "tax_rate": round(-tx[2] / pt[2], 4),
         "tax_note": f"{y2} income taxes {money(-tx[2])} / pre-tax {money(pt[2])} ({doc})", "sales_growth": pct1(rev[3], rev[2]),
         "cu_mlb": cu[2], "cu_pct": pct1(cu[3], cu[2]), "cost": round(uc[2] * 100, 1), "cost_chg": round((uc[2] - uc[3]) * 100, 1),
         "cost_basis": cn or "both years as the release shows them", "cash_b": cash_b, "fcf_b": round((cf[2] - cx[2]) / 1000, 3),
         "fcf_note": f"operating cash flow {money(cf[2])} less capital expenditures ${cx[2]:,.0f}M ({quarter} release)", "note": note}
    if loss:
        a["eps_excluded"] = loss(p, e[2], f"{quarter} release")
    return a


def guide(fy, sid, doc, p, s):
    f_ = {"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "display": quote(p, s), "unused": UNUSED}
    GUIDES.append(f_)


def outlook(p, d, pat=None):
    """The release's one sentence with the year's consolidated sales, cut at its own full stop."""
    m = re.search(pat or r"Consolidated sales for the year (\d{4})(?:, which reflects a transition year,)? are expected to approximate .*?\.(?= )", text(p)[0])
    y = int(m.group(1)) if m.lastindex else int(re.search(r"for the year (\d{4})", m.group(0)).group(1))
    assert y == d["fy"] + (d["q"] == 4), (d["quarter"], m.group(0))
    guide(y, d["source"], f"{d['quarter']} release", p, m.group(0))


# what a loss year's reason says: each speaks for its own release or 10-K and earlier ones only (FY2014-FY2016: gen_fcx_2014.py's words)
def loss14(e, doc):
    return (f"a loss: {usd(e)} a diluted share in the {doc}, after impairments of oil and gas properties and goodwill; the Q4 2014 release's "
            "'adjusted net income' ($1.96 a share) also removes items it lists in both years (marks on derivative contracts, environmental obligations, "
            "debt extinguishment), so no figure excludes only the one-offs")


def loss15(e, doc):
    return (f"a loss: {usd(e)} a diluted share in the {doc}, after impairments of oil and gas properties; the company's adjusted figure in the "
            "Q4 2015 release is itself a loss ($(0.08) a share)")


def loss16(e, doc):
    return (f"a loss: {usd(e)} a diluted share from continuing operations in the {doc}, after impairments of oil and gas properties and "
            "drillship settlements; the Q4 2016 release's 'Adjusted net income' also removes items it lists in both years (marks on derivative "
            "contracts, inventory adjustments, environmental obligations), so no figure excludes only the one-offs")


def loss19(p, e, doc):
    return (f"a loss: {usd(e)} a diluted share from continuing operations in the {doc}, after charges at PT Freeport Indonesia (historical tax audits "
            "above all) and inventory write-downs; the Q4 2019 release's 'Adjusted net income' ($0.02 a share) also removes items it lists in both years "
            "(inventory adjustments, environmental obligations, asset sales, tax credits), so no figure excludes only the one-offs")


ENV, SALE = "Net adjustments to environmental obligations and related litigation reserves", "Net gain on sales of assets"
P417, q417 = prt("0000831259-18-000002", 4, 2017, 4, G17, NOTK, NOTK, (1817, [
    "Cerro Verde royalty disputef", "PT-FI net charges for workforce reductions", "Metals inventory adjustments and other net mining charges",
    "Oil and gas inventory adjustments, asset impairment and other net charges", "Oil and gas drillship settlements/idle rig credits (costs)",
    "Impairment of oil and gas properties", "Net noncash mark-to-market losses on oil derivative contracts", ENV, SALE,
    "Net gain on early extinguishment and exchanges of debt", "Net tax creditsd", "Gain on redemption of redeemable noncontrolling interest"],
    "Gain (loss) on discontinued operations", 113))
quote(P417, "Excludes the results of the Tenke Fungurume (Tenke) mine, which was sold in November 2016")
quote(P417, "U.S. tax reform | — | N/A | 393 | e | — | N/A | —")
outlook(P417, q417)
for a_, q_, n_ in (("0000831259-18-000014", 1, 2), ("0000831259-18-000028", 2, 4), ("0000831259-18-000034", 3, 4)):
    outlook(*prt(a_, q_, 2018, n_))
IT18 = ["Cerro Verde royalty disputeb", "Cerro Verde labor agreement", "PT-FI net charges", "Other net charges",
        "PT-FI charges for workforce reductions", ENV, SALE, "Net gain on early extinguishment of debt", "Interest on tax refunds", "Net tax creditsg"]
P418, q418 = prt("0000831259-19-000002", 4, 2018, 4, GM, None, None, (2257, IT18, "(Loss) gain on discontinued operations", 48))
outlook(P418, q418)


def corrected(acc, base, net, total):
    """The 8-K/A that revises the Q4 2018 release's statements for a deferred tax adjustment: the release's print with the revised
    EPS, tax and full year; the operating figures stay the release's. It replaces the release's print from its own date on."""
    p, b = path(acc, "EX-99.1__*.rows.txt"), path(acc, "8-K_A__*.rows.txt")
    sid = src(acc, "Freeport-McMoRan 8-K/A revising the Q4 2018 results' statements (exhibit 99.1)", "Q4 2018 and FY2018: diluted EPS and income taxes as revised")
    d = copy.deepcopy(base)
    k0 = len(LAST_ROW)
    e = row(p, "Continuing operations", 4, after=r"^Diluted net .*per share attributable to common stock:")
    rev, pt, tx = row(p, "Revenues[a-c,]*", 4), row(p, PTX, 4, after=INCST), row(p, TAX, 4, after=INCST)
    a = d["fy_actual"]
    assert (rev[0], pt[0], rev[1], pt[1]) == tuple(base["raw"][k] for k in ("rev_m", "pretax_m", "rev_prior_m", "pretax_prior_m"))
    assert (round(rev[2] / 1000, 6), round(pt[2] / rev[2] * 100, 2)) == (a["revenue_usd_b"], a["margin"])          # nothing else moves
    got, cont = items(p, net, IT18, "(Loss) gain on discontinued operations", total)
    assert 0.5 < cont / (cont - sum(got)) < 2
    why = quote(b, "The adjustment to PT-FI's deferred tax liability increased fourth-quarter net income by $345 million and resulted in net income "
                   "attributable to common stock totaling $485 million ($0.33 per share) in fourth-quarter 2018 and $2.6 billion ($1.78 per share) for the year 2018.")
    d.update(published=f["sources"][sid]["published"], release="Feb 7", release_time=f["sources"][sid]["filed"], source=sid, corrects=base["source"],
             rows=base["rows"] + LAST_ROW[k0:], eps_q=e[0], eps_q_prior=e[1], eps_pct=pct1(e[1], e[0]),
             eps_note=f"GAAP diluted EPS from continuing operations {usd(e[0])} vs {usd(e[1])}, as revised by the 8-K/A of 2019-02-07 "
                      f"({usd(base['eps_q'])} in the release): '{why}'")
    a.update(eps=e[2], tax_rate=round(-tx[2] / pt[2], 4), tax_note=f"FY18 income taxes {money(-tx[2])} / pre-tax {money(pt[2])} (8-K/A of 2019-02-07)",
             note=f"GAAP diluted EPS from continuing operations {usd(e[2])} as revised by the 8-K/A of 2019-02-07 ({usd(base['fy_actual']['eps'])} in the "
                  f"release); the after-tax items it lists net to ${sum(got):+,.0f}M against ${cont:,.0f}M of net income from continuing "
                  "operations attributable to common stock, far from the AAPL FY2002 test and its mirror")
    PR.append(d)
    return p, d


_, q418r = corrected("0000831259-19-000004", q418, 2602, 401)
outlook(*prt("0000831259-19-000015", 1, 2019, 2))
P219, q219 = prt("0000831259-19-000030", 2, 2019, 4)
S7 = src("0000831259-19-000028", "Freeport-McMoRan 8-K: PT Freeport Indonesia operations and revised second-quarter 2019 estimates (exhibit 99.1)",
         "the FY2019 sales outlook affirmed, second-quarter gold sales cut")
guide(2019, S7, "8-K of 2019-07-01", path("0000831259-19-000028", "EX-99.1__*.rows.txt"),
      "Sales of gold for second-quarter 2019 are expected to approximate 190 thousand ounces, below the April 2019 estimate of 265 thousand ounces because "
      "of mine sequencing changes in the Grasberg open pit which delayed access to high-grade material. FCX currently expects consolidated sales for the "
      "year 2019 to be in-line with the April 2019 estimates of 3.3 billion pounds of copper and 0.8 million ounces of gold.")
outlook(P219, q219)
P319, q319 = prt("0000831259-19-000037", 3, 2019, 4)
outlook(P319, q319, r"consolidated sales expected to approximate 3\.3 billion pounds .*?\.(?= )")
P419, q419 = prt("0000831259-20-000002", 4, 2019, 4, GM, None, None, None, loss19)
quote(P419, "Metals inventory adjustments | (179) | (144) | (0.10) | (4) | (4) | —")                  # listed in both years
quote(P419, "Adjusted net income attributable to common stock | N/A | 36 | 0.02 | N/A | 2,223 | 1.54")
outlook(P419, q419)
P120, q120 = prt("0000831259-20-000018", 1, 2020, 2)
guide(2020, q120["source"], "Q1 2020 release's table: first-quarter 2020 actual, remainder of 2020, total 2020 in April, total 2020 as of January, change", P120,
      "Copper (billions of recoverable pounds) | 0.7 | 2.4 | 3.1 | 3.5 | (11)%")
for a_, q_ in (("0000831259-20-000030", 2), ("0000831259-20-000038", 3)):
    outlook(*prt(a_, q_, 2020, 4))
P420, q420 = prt("0000831259-21-000004", 4, 2020, 4, GM, None, None, (599, [
    "PT-FI charges", "COVID-19 related costs", "Revised operating plans", "Metals inventory adjustments", "Other net charges", ENV, SALE,
    "Net loss on early extinguishment of debt", "Net tax creditsi"], "Gain on discontinued operations", -191))
assert q420["eps_pct"] is None
outlook(P420, q420)
P121, q121 = prt("0000831259-21-000015", 1, 2021, 2)
outlook(P121, q121)
for a_, q_ in (("0000831259-21-000023", 2), ("0000831259-21-000033", 3)):
    P21, q21 = prt(a_, q_, 2021, 4)
    outlook(P21, q21)

# ── history vintages: the FY2017-FY2020 10-Ks, ten fiscal years each ──
NOWORDS = ("e-commerce", "ecommerce", "amazon", "streaming", "cloud", "crypto", "bitcoin", "blockchain")      # words none of these 10-Ks contains (asserted)
prev = f["history_vintages"][-1]
Q4 = {2017: q417, 2018: q418r, 2019: q419, 2020: q420}
BIG = "We operate large, long-lived geographically diverse assets with significant proven and probable reserves of copper, gold and molybdenum, and we are "
CYC = ("The metals markets are cyclical, and our ability to maintain our competitive position over the long term is based on our ability to acquire and "
       "develop quality deposits")
RISK = ("Extended declines in the market prices of copper, gold and, to a lesser extent, molybdenum could adversely affect our earnings, cash flows and asset "
        "values and, if sustained, may adversely affect our ability to repay debt.")
LEFT = "plugging and abandonment obligations related to our remaining oil and gas properties"
OTHER = "Primarily includes revenues associated with cobalt and silver."
T10 = {     # each 10-K's own sentences: lead, price risk, what is left of oil and gas
    2017: (BIG + "the world’s largest publicly traded copper producer.", RISK,
           ["during 2016 and 2017, we completed the sales of substantially all of our oil and gas properties"]),
    2018: (BIG + "the world’s largest publicly traded copper producer.", RISK,
           ["during the three years ended December 31, 2018, we completed the sales of substantially all of our oil and gas properties."]),
    2019: (BIG + "one of the world’s largest publicly traded copper producers.", RISK, [OTHER, LEFT]),
    2020: ("We operate large, long-lived, geographically diverse assets with significant proven and probable reserves of copper, gold and molybdenum.",
           RISK.replace("molybdenum could", "molybdenum, could"), [OTHER, LEFT])}
EVQ = ("electric vehicles, which consume up to four times the amount of copper in terms of weight compared to vehicles of similar size with an internal "
       "combustion engine")


def vintage(acc, fy):
    global prev
    p, k = path(acc, "10-K__*.rows.txt"), f"FY{fy}"
    doc = f"{k} 10-K"
    n = 3 if fy == 2020 else 5               # the FY2020 10-K has no selected data: the years of its statements (the ACN FY21 rule)
    sid = src(acc, f"{NAME} {doc}", f"history vintage {k} ({fy - n + 1}-{fy}); the 'why' and the kind")
    yrs = [str(fy - i) for i in range(n)]
    SEL = r"^SELECTED FINANCIAL AND OPERATING DATA$"
    st = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)$"
    assert (fy == 2020) == (not any(re.search(SEL, x) for x in text(p)[1])), fy
    af = [st] if fy == 2020 else [SEL]
    rev = dict(zip(yrs, row(p, "Revenues", n, after=af)))
    eps = dict(zip(yrs, row(p, "Continuing operations", n, after=af + [r"^Diluted net .*per share attributable to common stock(holders)?:"])))
    sh = dict(zip(yrs, row(p, "Diluted( weighted-average common shares outstanding)?", n, after=af)))
    gone = {str(y) for y in (2014, 2015, 2016, 2019) if fy - 9 <= y <= fy}
    assert {y for y, e in eps.items() if e < 0} == {y for y in gone if y in eps}, (fy, eps)
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {y: round(x / 1e3, 6) for y, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for y in range(fy - 9, fy + 1):
            y = str(y)
            if name == "eps_normalized" and y in gone:
                continue
            if y in new:
                o[name][y], o[was][y] = new[y], sid
            elif y in prev[name]:
                o[name][y], o[was][y] = prev[name][y], prev[was][y]
    exy = gone | ({"2008"} if fy == 2017 else set())
    assert set(o["eps_normalized"]) == {str(y) for y in range(fy - 9, fy + 1)} - exy, fy
    assert set(o["revenue_usd_b"]) == set(o["diluted_shares_m"]) == {str(y) for y in range(fy - 9, fy + 1)}, fy
    a = Q4[fy]["fy_actual"]                  # the 10-K's year equals the Q4 release's (FY2018: as the 8-K/A revised it)
    assert (eps[str(fy)], rev[str(fy)], sh[str(fy)]) == (a["eps"], round(a["revenue_usd_b"] * 1e3, 3), a["diluted_shares_m"]), fy
    pt = row(p, PTX, 3, after=st)
    tx = row(p, TAX, 3, after=st)
    if fy == 2020:
        cf = row(p, "Net cash provided by operating activities", 3, after=st)
        cx, ca = row(p, "Capital expenditures", 2), row(p, "Cash and cash equivalents", 2)
    else:
        cf, cx, ca = (row(p, x, 5, after=SEL) for x in ("Operating cash flows[a-z]?", "Capital expenditures", "Cash and cash equivalents"))
    assert (round((cf[0] - cx[0]) / 1e3, 3), round(-tx[0] / pt[0], 4)) == (a["fcf_b"], a["tax_rate"]), fy
    cu = row(p, "Sales, excluding purchases", 5, after=r"^Copper \(millions of recoverable pounds\)")
    PROD = r"revenues attributable to the products it (produced|sold)"
    g3 = lambda lab: row(p, lab, 3, after=PROD)
    if fy == 2017:
        raw = [(lab.rstrip("a"), g3(lab)) for lab in ("Copper in concentratea", "Copper cathode", "Rod, and other refined copper products", "Gold", "Molybdenum",
                                                      "Oil", "Other")]
        basis = "net of treatment and refining charges"
    else:                                    # from the FY2018 10-K: gross lines and adjustments; the adjustments go with the small 'Other' line
        raw = [("Copper concentrate", g3("Concentrate")), ("Copper cathode", g3("Cathode")), ("Rod and other refined copper products", g3("Rod,? and other refined copper products")),
               ("Purchased copper", g3("Purchased coppera")), ("Gold", g3("Gold")), ("Molybdenum", g3("Molybdenum"))]
        rest = [g3(x) for x in ("Otherb", "Treatment charges", "Royalty expensec", "Export dutiesd", "Embedded derivativese")]
        raw.append(("Other, less charges, duties", [sum(x) for x in zip(*rest)]))
        basis = "copper and gold gross of treatment charges, royalties and export duties, which are netted in the last line with the embedded derivatives"
    groups = [[name, round(g[0] / 1e3, 6), pct1(g[1], g[0])] for name, g in raw]
    assert abs(sum(g[1] for g in groups) - rev[str(fy)] / 1e3) < 0.0015, (fy, groups)     # the parts sum to revenues
    y2, first = f"FY{fy % 100:02d}", fy - 9
    low = text(p)[0].lower()
    assert not [x for x in NOWORDS if x in low] and "offshore" in low, fy
    lead, risk, oil = T10[fy]
    reads = {"OFFSHORE": "out of scope, an IT services theme (the 10-K's 'offshore' is oil and gas property)",
             "CLOUD": "out of scope, an IT theme (the 10-K does not contain the word)", "ECOMMERCE": "out of scope, a retail theme (the 10-K does not contain the word)",
             "STREAMING": "out of scope, a television theme (the 10-K does not contain the word)",
             "ENERGY_TRANSITION": "out of scope, the oil and gas properties substantially all sold: " + "; ".join(f"'{quote(p, s)}'" for s in oil),
             "EV": f"out of scope, no ICE powertrain, auto parts or fuel retail business; the 10-K names '{quote(p, EVQ)}' among the areas that will require "
                   "additional copper, a demand for its product, which method r2 has no factor for",
             "CRYPTO": "out of scope, a payments and banking theme (the 10-K does not contain the word)"}
    exc = {"2008": f["history_vintages"][6]["eps_excluded"]["2008"]} if fy == 2017 else {}
    for y, fn in ((2014, loss14), (2015, loss15), (2016, loss16)):
        if fy - 9 <= y:
            v_ = eps.get(str(y))             # a year the 10-K no longer tabulates keeps the last figure and filing that did
            was = prev["eps_excluded"][str(y)]
            exc[str(y)] = fn(v_, doc) + (" (from continuing operations)" if y < 2016 else "") + "; a gap in the history, its own days leave the P/E window" \
                if v_ is not None else was
    if fy >= 2019:
        exc["2019"] = loss19(p, eps["2019"], doc) + ("" if fy == 2019 else "; a gap in the history, its own days leave the P/E window")
    order = [sid]
    for m_ in ("eps_sources", "revenue_sources"):
        order += [s for s in dict.fromkeys(o[m_][y] for y in sorted(o[m_], reverse=True)) if s not in order]
    ex = sorted(exy)
    q4s = [next(x["source"] for x in f["prints"] if x["quarter"] == f"Q4 {y}") for y in (2014, 2015, 2016)] + ([q419["source"]] if fy >= 2019 else [])
    vv = {"company": NAME, "exchange": "NYSE", "business_line": "copper, gold and molybdenum mining", "eps_excluded": exc,
          "eps_first_excluded": {}, "margin_signal_name": "Pre-tax margin change", **o, "published": f["sources"][sid]["published"], "sources": order,
          "fy_label": y2, "note_sources": (["FC19"] if fy == 2017 else []) + q4s,
          "normalization": f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: {fy - n + 1}-{fy} from the {doc} "
          f"(without Tenke Fungurume, a discontinued operation), {first}-{fy - n} from the earlier filings; {', '.join(ex[:-1])} and {ex[-1]} excluded (losses); "
          "2013 with the oil and gas acquisitions from 2013-06-01; no year kept has listed after-tax items near the AAPL FY2002 test or its mirror (each year from "
          "2009 tested on its own Q4 release)", "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[str(fy)] * 100, 2),
          "prev_fy_margin_note": f"{y2} income from continuing operations before income taxes and equity in affiliated companies’ net "
                                 f"earnings {money(pt[0])} / revenues ${rev[str(fy)]:,.0f}M ({doc})",
          "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"{y2} provision for income taxes {money(-tx[0])} / pre-tax {money(pt[0])} ({doc})",
          "prev_fy_sales_growth": pct1(rev[str(fy - 1)], rev[str(fy)]), "prev_fy_cu_mlb": cu[0], "prev_fy_cu_pct": pct1(cu[1], cu[0]),
          "prev_fy_cost": a["cost"], "prev_fy_cost_chg": a["cost_chg"],
          "franchise_source": f"{doc}; the unit cost from the Q4 {fy} release" + (", both without Tenke Fungurume" if fy == 2017 else ""),
          "cash_b": round(ca[0] / 1e3, 3), "fcf_b": round((cf[0] - cx[0]) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf[0]:,.0f}M less capital expenditures ${cx[0]:,.0f}M ({doc})", "groups": groups,
          "groups_basis": f"{y2} revenues by product ({doc}, {basis})", "kind": "CYCLICAL",
          "why": f"'{quote(p, lead)}' '{quote(p, CYC)}' '{quote(p, risk)}' (the {k} 10-K's own words; it calls its own markets cyclical, so CYCLICAL, "
                 "the CB rule)", "cloud_words": f"the {k} 10-K does not contain the word 'cloud'", "theme_reads": reads}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid, vv


K17, S17, _ = vintage("0000831259-18-000008", 2017)
vintage("0000831259-19-000009", 2018)
vintage("0000831259-20-000004", 2019)
vintage("0000831259-21-000009", 2020)

# ── the dividend and the disposals: each from the filing that makes it public ──
s_ = lambda quarter: next(p["source"] for p in PR if p["quarter"] == quarter)
sp = lambda s: f["sources"][s]["published"]


def ek(acc, title, supports, doc="EX-99.1"):
    return src(acc, "Freeport-McMoRan 8-K: " + title, supports), path(acc, doc + "__*.rows.txt")


def div(sid, quarterly, note, capital):
    f["dividends"].append({"published": sp(sid), "source": sid, "quarterly": quarterly, "note": note, "capital": capital})


SD, B = ek("0000831259-18-000005", "the common stock dividend reinstated (exhibit 99.1)", "the dividend reinstated at $0.05 a quarter")
div(SD, 0.05, "$0.20 a year: '" + quote(B, "its Board of Directors has reinstated a cash dividend on its common stock. The Board intends to declare a quarterly "
    "dividend of $0.05 per share, with the initial quarterly dividend expected to be paid on May 1, 2018.") + "'",
    "dividend reinstated at $0.20 a year after its suspension of December 2015")
SD, B = ek("0000831259-20-000012", "the dividend suspended, operating plans under review (exhibit 99.1)", "the dividend suspended")
div(SD, 0.0, "suspended: '" + quote(B, "its Board of Directors will suspend the quarterly cash dividend of $0.05 per share previously planned for May 1, 2020.") + "'",
    "dividend suspended; operating plans under review: '" + quote(B, "Revised operating plans may result in temporary reductions in copper and molybdenum production at "
    "operations in the Americas that are challenged by low commodity prices.") + "'")
div(q120["source"], 0.0, "suspended since 2020-03-23", "dividend suspended; '" + quote(P120, "the Board does not expect to declare common stock dividends during 2020.") + "'")
div(s_("Q3 2020"), 0.0, "suspended since 2020-03-23", "dividend suspended; '" + quote(path("0000831259-20-000038", "EX-99.1__*991.rows.txt"),
    "management expects to recommend to the Board of Directors (Board) the resumption of common stock dividends during 2021") + "'")
SD, B = ek("0000831259-21-000006", "the dividend reinstated, a performance-based payout policy (exhibit 99.2)", "the dividend reinstated at $0.075 a quarter", "EX-99.2")
PAY = "up to 50% of available cash flows generated after planned capital spending and distributions to noncontrolling interests would be"
div(SD, 0.075, "$0.30 a year: '" + quote(B, "its Board of Directors has reinstated a cash dividend on its common stock at an annual rate of $0.30 per share.") + "'",
    "dividend reinstated at $0.30 a year; a payout framework for later, no rate yet: '" + quote(B, PAY) + "' allocated to shareholder returns")
quote(path("0000831259-21-000006", "EX-99.2__*.rows.txt"), "The Board intends to declare a quarterly dividend of $0.075 per share")
div(s_("Q3 2021"), 0.075, "$0.30 a year, the base dividend", "dividend $0.30 a year; '" + quote(P21, "FCX has achieved its targeted net debt level of $3 billion to $4 billion") + "'")
TQ = src("0000831259-21-000038", "Freeport-McMoRan Q3 2021 10-Q", "the share repurchase program and the variable dividend for 2022, approved 2021-11-01")
B = path("0000831259-21-000038", "10-Q__*.rows.txt")
div(TQ, 0.075, "$0.30 a year, the base dividend; the variable dividend approved for 2022 is not yet a declared rate",
    "dividend $0.30 a year; '" + quote(B, "on November 1, 2021, the Board approved (i) a new share repurchase program authorizing repurchases of up to $3.0 billion of our "
    "common stock and (ii) a variable cash dividend on common stock for 2022 at an annual rate of $0.30 per share.") + "'")


def deal(acc, title, status, label, s, note, doc="EX-99.1"):
    sid, b = ek(acc, title, "text only: " + note, doc)
    f["deals"].append({"published": sp(sid), "source": sid, "status": status, "label": label, "text": f"{status}, {note}: '{quote(b, s)}'"})


PEND, DONE, PTFI = "in no figure", "in the figures as published", "PT Freeport Indonesia ownership"
deal("0000831259-18-000024", "Heads of Agreement on the ownership of PT Freeport Indonesia (exhibit 99.1)", "non-binding agreement", PTFI, "Following completion of the "
     "transaction, Inalum's share ownership will approximate 51 percent of PT-FI (subject to an agreement between shareholders to replicate the Joint Venture economics), and "
     "FCX's ownership will approximate 49 percent.", PEND)
deal("0000831259-18-000032", "Divestment Agreement for PT Freeport Indonesia (exhibit 99.1)", "pending", PTFI, "Following completion of the transactions, PT-FI will have an "
     "expanded asset base to include the Rio Tinto interests and Inalum's share ownership will be 51.2 percent of PT-FI (subject to a dividend assignment mechanism to replicate "
     "the Joint Venture economics), and FCX's ownership will be 48.8 percent.", PEND)
deal("0000831259-18-000038", "the PT Freeport Indonesia transaction completed (exhibit 99.1)", "completed", PTFI, "PT Inalum and the provincial/regional government’s share "
     "ownership of PT-FI approximates 51.2 percent of PT-FI and FCX's share ownership approximates 48.8 percent.", DONE + " (PT-FI stays consolidated)")
quote(path("0000831259-21-000004", "EX-99.1__*991.rows.txt"), "PT-FI's results are consolidated in FCX's financial statements.")
deal("0000831259-19-000024", "agreement to sell the Kokkola cobalt refinery (exhibit 99.1)", "pending", "disposal", "an agreement to sell its cobalt refinery in Kokkola, Finland and "
     "related cobalt cathode precursor business to Umicore for total consideration of approximately $150 million, plus working capital at the time of close.", PEND)
deal("0000831259-19-000043", "the Kokkola cobalt refinery sold (exhibit 99.1)", "completed", "disposal", "has completed the previously announced sale of its cobalt refinery in "
     "Kokkola, Finland and related cobalt cathode precursor business to Umicore for total cash consideration of approximately $200 million", DONE)
deal("0000831259-20-000042", "the Kisanfu project sold (exhibit 99.1)", "completed", "disposal", "has completed a sale of its interests in the Kisanfu undeveloped project to a wholly "
     "owned subsidiary of China Molybdenum Co., Ltd. (CMOC) for $550 million.", DONE)
deal("0000831259-21-000025", "agreement to sell the specialty cobalt business (item 8.01)", "pending", "disposal", "entered into an agreement to sell its specialty cobalt business "
     "based in Kokkola, Finland (“Freeport Cobalt”) to Jervois Mining Limited (“Jervois”).", PEND, "8-K")
deal("0000831259-21-000031", "the specialty cobalt business sold (item 8.01)", "completed", "disposal", "completed the previously announced sale of its specialty cobalt business "
     "based in Kokkola, Finland (“Freeport Cobalt”) to Jervois Global Limited (“Jervois”) for $208 million", DONE, "8-K")

# ── the price series against the FY2017 10-K's own NYSE table, the last one (Yahoo's prices x1) ──
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def price_check(p, y):
    worst = 0
    for name, (a, b) in QM.items():
        v = row(p, f"{name} Quarter", 4, after=r"NYSE composite tape")
        for yy, (hi, lo) in ((y, v[:2]), (y - 1, v[2:])):
            ds = [d for d in TDAYS if d[:4] == str(yy) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


f["price_check_pct"]["FY2017 10-K, 2016-2017"] = price_check(K17, 2017)
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])
for k_ in ("dividends", "deals"):
    f[k_].sort(key=lambda x: x["published"])
f["prints"] += PR
f["guides"] += sorted(GUIDES, key=lambda g: g["published"])
f["_doc"] = old["_doc"]
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_fcx_2018.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["release"], p["published"], p["sales_b"], p["sales_pct"], "cu", p["cu_pct"], "cost", p["raw"]["cost_c"], p["cost_chg"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], "|", p["adj_note"])
    if p.get("fy_actual"):
        print("    ", {k: v for k, v in p["fy_actual"].items() if "_note" not in k})
for v in [v for v in f["history_vintages"] if v["published"] > OLD_END]:
    print(v["published"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_cu_mlb"], v["prev_fy_cu_pct"], v["prev_fy_cost"], v["prev_fy_cost_chg"], list(v["eps_excluded"]))
