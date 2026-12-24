#!/usr/bin/env python3
"""Extend retro/facts/FCX.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_fcx_2018.py: each raw figure is read from its own row by label (the row text is kept in the fact),
every rate, margin and change is computed, every quote is asserted present in its own filing word for word, and a verbatim checklist is
written. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 831259 <dir>
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fcx/gen_fcx_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/FCX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fcx_2022.json

--facts-in is the 2008-2021 sheet gen_fcx_2018.py writes; without it the sheet on disk is cut back to its facts of 2008-2021. Either way
its SHA-256 must be the committed 2008-2021 sheet's.

Two exhibits (the 8-Ks of 2024-07-02 and 2025-09-09) carry their text layer in a scrambled font code: every letter is replaced by another
character, one for one, and a double l or r is often one character. scrambled() finds the one place in the exhibit where a sentence read from the
page image fits such a one-for-one code, and refuses it otherwise; the sentences found are written beside the exhibit for the checklist.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import html
import itertools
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
START, CUT, OLD_END = "2022-01-01", "2026-12-18", "2021-12-31"
OLD_SHA = "af8e1938300df5ec2044fa7e9e1255f00d42ae95eb2d6c977dbc6e6b5a5f6d01"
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
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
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
GM = "the gap is the price of metals and the gold and molybdenum volumes"
TOTAL = r"Adjusted net income attributable to common stock"


def items(p, net, rows, total):
    """The year's after-tax items of the release's adjusted net income table: each row asserted, and counted."""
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
    own = [x.split("|")[0].strip() for x in tab if x.split("|")[0].strip() and not re.match(r"^(20\d\d|Pre-tax|Net .*attributable to common stock|Total net |\(?\d|" + TOTAL + ")", x)]
    assert sorted(own) == sorted(rows), (sorted(own), rows)                                  # every listed row is counted
    got = [after_tax(r) for r in rows]
    assert abs(sum(got) - total) <= 1.01, (sum(got), total)                                  # the table's own total, to its rounding
    assert after_tax("Net income attributable to common stock") == net
    return got, net


def prt(acc, q, fy, n, one_off=None):
    """n: figures per row (2 for a first quarter, 4 with the year to date or the year); one_off: the year's net income, listed items and their total."""
    p, quarter = path(acc, "EX-99.1__*991.rows.txt"), f"Q{q} {fy}"
    sid = src(acc, f"Freeport-McMoRan {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, copper and gold sold, unit net cash costs, "
              "pre-tax income, diluted EPS, cash and debt; the year's sales outlook")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"PHOENIX, AZ, (\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    rev = row(p, "Revenues[a-c,]*", n)
    e = row(p, r"Diluted net .*per share of common stock[a-d,]*", n)
    pt = row(p, PTX, n, after=INCST)
    cu = row(p, SAL, n, after=[SOD, r"^Copper \(millions of recoverable pounds\)"])
    au = row(p, SAL, n, after=[SOD, r"^Gold \(thousands of recoverable ounces\)"])
    uc = row(p, r"Unit net cash costs per pound[a-c,]*", n, after=SOD)
    sh = row(p, r"Diluted weighted-average common shares outstanding", n)
    cash = row(p, "Cash and cash equivalents", 2, after=r"BALANCE SHEETS")
    idle = re.search(r"Excludes idle facility.*?\.(?= )", text(p)[0])           # from Q3 2025 the unit cost leaves out the stopped mine's idle costs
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
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier",
         "cu_note": f"copper sold from the mines {cu[0]:,.0f}M pounds vs {cu[1]:,.0f}M" +
                    f", gold {au[0]:,.0f}K ounces vs {au[1]:,.0f}K",
         "cost_note": f"consolidated unit net cash cost ${uc[0]:.2f} a pound of copper vs ${uc[1]:.2f}" +
                      (f" (the release: '{quote(p, idle.group(0))}')" if idle else ""),
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(e[0])} vs {usd(e[1])}" +
                     (" (no growth rate over $0.00: n/m)" if g is None else ""), "next_print": NEXT[q], "gap_text": GM}
    d["adj_note"] = "the company says '" + quote(p, re.search(ADJ, text(p)[0]).group(0)) + "' for the quarter"
    if q == 4:                               # the full year, ahead of the 10-K
        tx = row(p, TAX, 4, after=INCST)
        cf, cx = row(p, "Operating cash flows[a-z]?", 4), row(p, "Capital expenditures[a-z]?", 4)
        d["rows"] = LAST_ROW[k0:]
        d["fy_actual"] = full_year(p, quarter, fy, e, rev, sh, pt, tx, cu, uc, cf, cx, d["cash_b"], one_off, f"{quarter} release")
    PR.append(d)
    return p, d


def full_year(p, quarter, fy, e, rev, sh, pt, tx, cu, uc, cf, cx, cash_b, one_off, doc):
    y2 = f"FY{fy % 100:02d}"
    got, net = items(p, *one_off)
    without = net - sum(got)             # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
    assert e[2] > 0 and 0.5 < net / without < 2, (quarter, net, without)
    note = (f"GAAP diluted EPS from continuing operations {usd(e[2])}; the after-tax items the release lists net to {money(sum(got))} "
            f"against ${net:,.0f}M of net income attributable to common stock, far from the AAPL FY2002 test and its mirror")
    a = {"fy": fy, "fy_label": y2, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
         "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{y2} income from continuing operations before income taxes and equity in "
         f"affiliates {money(pt[2])} / revenues ${rev[2]:,.0f}M ({doc})", "tax_rate": round(-tx[2] / pt[2], 4),
         "tax_note": f"{y2} income taxes {money(-tx[2])} / pre-tax {money(pt[2])} ({doc})", "sales_growth": pct1(rev[3], rev[2]),
         "cu_mlb": cu[2], "cu_pct": pct1(cu[3], cu[2]), "cost": round(uc[2] * 100, 1), "cost_chg": round((uc[2] - uc[3]) * 100, 1),
         "cost_basis": "both years as the release shows them", "cash_b": cash_b, "fcf_b": round((cf[2] - cx[2]) / 1000, 3),
         "fcf_note": f"operating cash flow {money(cf[2])} less capital expenditures ${cx[2]:,.0f}M ({quarter} release)", "note": note}
    return a




def guide(fy, sid, doc, p, s):
    f_ = {"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "display": quote(p, s), "unused": UNUSED}
    GUIDES.append(f_)


def outlook(p, d):
    """The release's one sentence with the year's consolidated sales, cut at its own full stop."""
    m = re.search(r"Consolidated sales for the year (\d{4}) are expected to approximate .*?\.(?= )", text(p)[0]) or \
        re.search(r"Consolidated sales are expected to approximate [^•▪]*? for the year (\d{4}), including .*?\.(?= )", text(p)[0])
    assert int(m.group(1)) == d["fy"] + (d["q"] == 4), (d["quarter"], m.group(0))
    guide(int(m.group(1)), d["source"], f"{d['quarter']} release", p, m.group(0))


def scrambled(acc, pat, sentences):
    """The text file of the sentences found in an exhibit whose text layer is scrambled (see the docstring); one place each, one code each."""
    raw = open(path(acc, pat), encoding="utf-8", errors="replace").read()
    raw = re.sub(r"<!--.*?-->|<[^>]+>", "", raw, flags=re.S)
    raw = re.sub(r"&(?:#(\d+)|\w+);", lambda m: chr(int(m.group(1))) if m.group(1) else html.unescape(m.group(0)), raw)
    for s in sentences:
        parts = re.split(r"(ll|rr)", s)              # each double letter as two characters or as one
        forms = {"".join(c) for c in itertools.product(*[(x, x[0]) if x in ("ll", "rr") else (x,) for x in parts])}
        assert min(map(len, forms)) >= 60, s         # long enough that only the sentence itself can fit
        hits = 0
        for w in forms:
            for i in range(len(raw) - len(w) + 1):
                to, back = {}, {}
                hits += all(to.setdefault(x, y) == y and back.setdefault(y, x) == x for x, y in zip(raw[i:i + len(w)], w))
        assert hits == 1, (acc, hits, s)
    out = os.path.join(os.path.dirname(path(acc, pat)), "SCRAMBLED__sentences.rows.txt")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(sentences) + "\n")
    return out


# ── the twenty releases of Q4 2021 to Q3 2026; the Q4 releases with their listed items and the table's own total ──
ENV = "Net adjustments to environmental obligations and related litigation reserves"
INV, SALE, DEBT = "Metals inventory adjustments", "Net gain on sales of assets", "Net gain on early extinguishment of debt"
ONE = {
    2021: (4306, ["PT-FI ARO adjustment", "PT-FI net charges", "Cerro Verde labor agreement", INV, "COVID-19 related costs", "Revised operating plans",
                  "Other net credits (charges)", ENV, SALE, "Net loss on early extinguishment of debt", "Net income tax creditsg"], -331),
    2022: (3468, [INV, ENV, "PT-FI ARO adjustment", "PT-FI net credits (charges)", DEBT, SALE, "Cerro Verde labor agreement", "Other net (charges) credits",
                  "Net tax creditsf"], -74),
    2023: (1848, ["ARO adjustments, net", ENV, "Asset impairments", "PT-FI net (charges) credits", "Cerro Verde contested tax rulings", DEBT, SALE,
                  "Other net charges", "Net tax credits"], -373),
    2024: (1889, ["PT-FI net (charges) credits", "Oil and gas net chargesd", "Inventory adjustments", "PT-FI smelter fire costs, net of insurancee",
                  "Cerro Verde new CLAs", ENV, "PT-FI historical tax mattersh", "U.S. income tax examsi", "Cerro Verde historical tax mattersj", DEBT,
                  "Other net (charges) credits", "Net tax credits"], -257),
    2025: (2204, ["Production and delivery costs", "DD&A", "PTFI fixed asset impairment/write-offb", "PTFI smelter fire repair costs, net of insurance",
                  "PTFI adjustments to ARO", "Oil and gas net chargesc", "Inventory adjustments", ENV.replace("related ", ""), SALE,
                  "Cerro Verde new collective labor agreements (CLA)", "Cerro Verde historical tax mattersd", "PTFI historical tax mattersf",
                  "U.S. historical tax mattersg", "Other net chargese"], -354)}
REL = {(4, 2021): "22-000004", (1, 2022): "22-000023", (2, 2022): "22-000039", (3, 2022): "22-000047", (4, 2022): "23-000004", (1, 2023): "23-000016",
       (2, 2023): "23-000029", (3, 2023): "23-000034", (4, 2023): "24-000002", (1, 2024): "24-000013", (2, 2024): "24-000028", (3, 2024): "24-000036",
       (4, 2024): "25-000002", (1, 2025): "25-000014", (2, 2025): "25-000028", (3, 2025): "25-000048", (4, 2025): "26-000006", (1, 2026): "26-000021",
       (2, 2026): "26-000033", (3, 2026): "26-000045"}
PATHS = {}


def dividend(p, d):
    """Each release's own sentence on the dividend its Board declared (base and variable in one rate), and on the share repurchase program."""
    m = re.search(r"On \w+ \d+, 20\d\d, (?:FCX|FCX[’']s Board) declared (?:cash )?dividends totaling \$0\.15 per share .*?of record as of \w+ \d+, 20\d\d\.", text(p)[0])
    assert m and m.group(0).count("$0.075 per share") == 2, d["quarter"]
    ends = re.finditer(r"\$[\d.]+ billion (?:is|remains) available under (?:its|FCX's) (?:\$5\.0 billion )?share repurchase program\.", text(p)[0])
    e_ = next(ends, None)
    if e_ and (d["q"], d["fy"]) not in BUY:               # the sentence that ends there, from its last bullet or full stop
        t_ = text(p)[0]
        b = t_[max(m_.end() for m_ in re.finditer(r"[•▪]|\. ", t_[:e_.start()])):e_.end()].strip()
    else:
        b = re.search(BUY[(d["q"], d["fy"])], text(p)[0]).group(0)
    f["dividends"].append({"published": d["published"], "source": d["source"], "quarterly": 0.15, "note": "$0.60 a year, base and variable as declared: '" +
                           quote(p, m.group(0)) + "'", "capital": "dividend $0.60 a year as last declared, half of it variable; '" + quote(p, b) + "'"})


BUY = {(4, 2021): r"In November 2021, FCX's Board of Directors \(Board\) approved a new share repurchase program .*? in common stock dividends\.",
       (1, 2022): r"Through April 20, 2022, FCX has acquired .*? during 2022\.",
       (2, 2022): r"Through July 20, 2022, FCX has acquired .*? during 2022\.",
       (2, 2024): r"In July 2024, FCX acquired 1\.2 million shares .*? average cost per share\)\.",
       (3, 2024): r"As previously reported, FCX acquired 1\.2 million shares .*? average cost per share\)\.",
       (1, 2025): r"During first quarter and through April 23, 2025, FCX purchased .*? average cost per share\)\.",
       (2, 2025): r"As of July 22, 2025, FCX had 1\.4 billion shares .*? share repurchase program\.",
       (3, 2025): r"No share repurchases were made during third-quarter 2025\.",
       (1, 2026): r"During first-quarter 2026, FCX purchased 1\.7 million shares of its common stock for a total cost of \$93 million .*? average cost per share\)\.",
       (2, 2026): r"As of July 22, 2026, FCX has 1\.4 billion shares .*? share repurchase program\.",
       (3, 2026): r"During the first nine months of 2026, FCX returned \$955 million to shareholders, .*? in share repurchases\."}
for (q_, y_), a_ in REL.items():
    p_, d_ = prt("0000831259-" + a_, q_, y_, 2 if q_ == 1 else 4, ONE[y_] if q_ == 4 else None)
    outlook(p_, d_)
    dividend(p_, d_)
    PATHS[f"Q{q_} {y_}"] = p_
Q4 = {d["fy"]: d for d in PR if d["q"] == 4}

# ── the 8-Ks that revise a sales outlook in numbers: display only, like the outlooks ──
S7 = src("0000831259-23-000009", "Freeport-McMoRan 8-K: PT Freeport Indonesia operations disrupted (exhibit 99.1)", "first-quarter 2023 sales below the outlook")
guide(2023, S7, "8-K of 2023-02-13", path("0000831259-23-000009", "EX-99.1__*.rows.txt"),
      "As a result of the disruption, FCX expects its first-quarter 2023 sales to be lower than the guidance provided on January 25, 2023, of 900 million "
      "pounds of copper and 300 thousand ounces of gold.")
LIC = "PT-FI received approval from the Indonesian government to export copper concentrates and anode slimes through December 2024"
Q224 = ("FCX currently expects its consolidated sales for second-quarter 2024 to be approximately 5% below April 2024 guidance of 975 million pounds of copper and "
        "approximately 30% below April 2024 guidance of 500 thousand ounces of gold.")
G24 = "2024 gold sales are expected to approximate 1.8 million ounces compared with previous estimates approaching 2.0 million ounces."
SM24 = src("0000831259-24-000026", "Freeport-McMoRan 8-K: the new Indonesian smelter, the export licence and second-quarter 2024 sales (exhibit 99.1)",
           "second-quarter 2024 sales and the year's gold below the outlook; the export licence renewed")
X24 = scrambled("0000831259-24-000026", "EX-99.1__*.htm", [Q224, G24, LIC])
quote(X24, Q224), quote(X24, G24)
GUIDES.append({"fy": 2024, "published": f["sources"][SM24]["published"], "source": SM24, "doc": "8-K of 2024-07-02", "display": Q224 + "' and '" + G24, "unused": UNUSED})
S7 = src("0000831259-25-000011", "Freeport-McMoRan 8-K: first-quarter 2025 operational update (exhibit 99.1)", "first-quarter 2025 gold sales below the outlook, copper in line")
P325 = path("0000831259-25-000011", "EX-99.1__*.rows.txt")
guide(2025, S7, "8-K of 2025-03-31", P325, "FCX currently expects its consolidated copper sales for first-quarter 2025 to be in line with its January 2025 guidance of 850 million "
      "pounds and its gold sales for first quarter 2025 to be approximately 100 thousand ounces below its January 2025 guidance of 225 thousand ounces.")
S924 = src("0000831259-25-000042", "Freeport-McMoRan 8-K: the Grasberg Block Cave incident, third-quarter sales and future production (exhibit 99.1)",
           "third-quarter 2025 sales below the outlook; the potential effect on 2026 production")
P924 = path("0000831259-25-000042", "EX-99.1__*.rows.txt")
guide(2025, S924, "8-K of 2025-09-24", P924, "For the third quarter of 2025, FCX’s consolidated sales are expected to be approximately 4% lower for copper and approximately 6% lower "
      "for gold than July 2025 estimates.")
S7 = src("0000831259-26-000043", "Freeport-McMoRan 8-K: third-quarter 2026 operational update (exhibit 99.1)", "third-quarter 2026 gold sales below the outlook, copper in line")
guide(2026, S7, "8-K of 2026-10-02", path("0000831259-26-000043", "EX-99.1__*.rows.txt"),
      "FCX expects its consolidated copper sales for third-quarter 2026 to approximate its July 2026 estimate of 750 million pounds. FCX expects consolidated gold sales "
      "for third-quarter 2026 to approximate 100 thousand ounces, which is below its July 2026 estimate reflecting the impact of deferred gold sales.")

# ── history vintages: the FY2021-FY2025 10-Ks, ten fiscal years each ──
prev = f["history_vintages"][-1]
NOWORDS = ("e-commerce", "ecommerce", "amazon", "streaming", "crypto", "bitcoin", "blockchain", "glp-1", "obesity", "semaglutide")    # in none of these 10-Ks (asserted)
OPS = "e operate large, long-lived, geographically diverse assets with significant proven and probable mineral reserves of copper, gold and molybdenum."
CYC = "The metals markets are cyclical, and {}our ability to maintain our competitive position over the long term is based on our ability"
RISK = "Extended material declines in the market prices of such commodities could adversely affect our financial condition"
LEFT = "Following several sales transactions, FM O&G’s remaining operating areas primarily include offshore California and the Gulf of Mexico"
EVQ = "times the amount of copper in terms of weight compared to vehicles of similar size with an internal combustion engine"         # FY2021: a page break splits the sentence
NEED = "among the demands for its product, which method r2 has no factor for"
AI = {     # each 10-K's own words on artificial intelligence
    2021: None, 2022: None,
    2023: "those that are increasingly using artificial intelligence (AI) and quantum computing",
    2024: "continued urbanization in developing countries, data centers and artificial intelligence developments and growing connectivity globally",
    2025: "data centers and artificial intelligence (AI) growth, increased defense spending and growing connectivity globally"}
GAPS = {2014, 2015, 2016, 2019}


def vintage(acc, fy):
    global prev
    p, k = path(acc, "10-K__*.rows.txt"), f"FY{fy}"
    doc, n = f"{k} 10-K", 3                                       # no selected data: the three years of its statements (the ACN FY21 rule)
    sid = src(acc, f"{NAME} {doc}", f"history vintage {k} ({fy - n + 1}-{fy}); the 'why' and the kind")
    yrs = [str(fy - i) for i in range(n)]
    st = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)$"
    rev = dict(zip(yrs, row(p, "Revenues", n, after=st)))
    if fy == 2021:                                                # the last year with a discontinued operation's lines
        eps = dict(zip(yrs, row(p, "Continuing operations", n, after=[st, r"^Diluted net .*per share attributable to common stock(holders)?:"])))
        sh = dict(zip(yrs, row(p, "Diluted", n, after=st)))
    else:
        eps, sh = (dict(zip(yrs, row(p, "Diluted", n, after=st, nth=i))) for i in (0, 1))
    gone = {str(y) for y in GAPS if fy - 9 <= y <= fy}
    assert {y for y, e in eps.items() if e < 0} == {y for y in gone if y in eps}, (fy, eps)
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {y: round(x / 1e3, 6) for y, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for y in range(fy - 9, fy + 1):
            y = str(y)
            if name == "eps_normalized" and y in gone:
                continue
            o[name][y], o[was][y] = (new[y], sid) if y in new else (prev[name][y], prev[was][y])
    a = Q4[fy]["fy_actual"]                                       # the 10-K's year equals the Q4 release's
    assert (eps[str(fy)], rev[str(fy)], sh[str(fy)]) == (a["eps"], round(a["revenue_usd_b"] * 1e3, 3), a["diluted_shares_m"]), fy
    pt, tx = row(p, PTX, 3, after=st), row(p, TAX, 3, after=st)
    cf = row(p, "Net cash provided by operating activities", 3, after=st)
    cx, ca = row(p, "Capital expenditures", 2), row(p, "Cash and cash equivalents", 2)
    assert (round((cf[0] - cx[0]) / 1e3, 3), round(-tx[0] / pt[0], 4)) == (a["fcf_b"], a["tax_rate"]), fy
    cu = row(p, "Sales, excluding purchases", 5, after=r"^Copper \(millions of recoverable pounds\)")
    g3 = lambda lab: row(p, lab, 3, after=r"revenues attributable to the products it sold")
    raw = [("Copper concentrate", g3("Concentrate")), ("Copper cathode", g3("Cathode")), ("Rod and other refined copper products", g3("Rod and other refined copper products")),
           ("Purchased copper", g3("Purchased coppera")), ("Gold", g3("Gold")), ("Molybdenum", g3("Molybdenum"))]
    rest = [g3(x) for x in ("Otherb|Silver and other", r"Treatment charges[a-d]?", r"Royalty expense[a-d]", r"(PT-?FI export|Export) duties[a-e]?", r"Embedded derivatives[a-f]")]
    raw.append(("Other, less charges, duties", [sum(x) for x in zip(*rest)]))
    groups = [[name, round(g[0] / 1e3, 6), pct1(g[1], g[0]) if g[1] > 0 else round((g[0] - g[1]) / abs(g[1]) * 100, 1)]      # the last line can be
              for name, g in raw]                                                                                             # negative: over its absolute value
    assert abs(sum(g[1] for g in groups) - rev[str(fy)] / 1e3) < 0.0015, (fy, groups)     # the parts sum to revenues
    y2, first, low = f"FY{fy % 100:02d}", fy - 9, text(p)[0].lower()
    assert not [x for x in NOWORDS if x in low] and "offshore" in low, fy
    assert ("cloud" in low) == (fy >= 2024) and ("artificial intelligence" in low) == (fy >= 2023) and "generative" not in low, fy
    NOT = "the 10-K does not contain the word"
    cloud = "the 10-K uses the word only of '" + quote(p, "Cloud computing arrangements") + "', an asset line" if fy >= 2024 else NOT
    ai = {2021: f"{NOT}s 'artificial intelligence'", 2022: f"{NOT}s 'artificial intelligence'",
          2023: f"the 10-K names it as a tool of cyber attackers, '{quote(p, AI[2023])}', and as one it may use itself; its product is a metal" if fy == 2023 else ""}.get(fy)
    ai = ai or f"its product is a metal; the 10-K names '{quote(p, AI[fy])}' {NEED}"
    e4 = "electric vehicles, which consume up to four"
    ev = f"{quote(p, e4)}' '{quote(p, EVQ)}" if fy == 2021 else quote(p, f"{e4} {EVQ}")
    reads = {"OFFSHORE": "out of scope, an IT services theme (the 10-K's 'offshore' is oil and gas property)",
             "CLOUD": f"out of scope, an IT theme ({cloud})", "ECOMMERCE": f"out of scope, a retail theme ({NOT})",
             "STREAMING": f"out of scope, a television theme ({NOT})",
             "ENERGY_TRANSITION": f"out of scope, the oil and gas properties substantially all sold: '{quote(p, LEFT)}'",
             "EV": f"out of scope, no ICE powertrain, auto parts or fuel retail business; the 10-K names '{ev}' {NEED}",
             "CRYPTO": f"out of scope, a payments and banking theme ({NOT})", "GENAI": f"out of scope, a software, services and content theme ({ai})",
             "GLP1": "out of scope, a food, beverage and medical device theme (the 10-K does not mention obesity drugs)"}
    exc = {y: prev["eps_excluded"][y] for y in sorted(gone)}      # each loss year keeps the figure and the reason of the last filing that tabulated it
    if fy == 2021:
        assert eps["2019"] == -0.17 and "2019" in exc
    order = [sid]
    for m_ in ("eps_sources", "revenue_sources"):
        order += [s for s in dict.fromkeys(o[m_][y] for y in sorted(o[m_], reverse=True)) if s not in order]
    ex = sorted(gone)
    q4s = [next(x["source"] for x in f["prints"] if x["quarter"] == f"Q4 {y}") for y in ex]
    lead = ("W" if fy < 2024 else "Headquartered in Phoenix, Arizona, w") + OPS
    risk = RISK + ("." if fy == 2021 else " and operating plans.")
    cyc = CYC.format("" if fy == 2021 else "we believe ") + ("" if fy == 2023 else " to acquire and develop quality deposits")     # FY2023: a page break
    vv = {"company": NAME, "exchange": "NYSE", "business_line": "copper, gold and molybdenum mining", "eps_excluded": exc,
          "eps_first_excluded": {}, "margin_signal_name": "Pre-tax margin change", **o, "published": f["sources"][sid]["published"], "sources": order,
          "fy_label": y2, "note_sources": q4s,
          "normalization": f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: {fy - n + 1}-{fy} from the {doc}, "
          f"{first}-{fy - n} from the earlier filings; {', '.join(ex[:-1])} and {ex[-1]} excluded (losses); "
          + ("2013 with the oil and gas acquisitions from 2013-06-01; " if first <= 2013 else "") +
          "no year kept has listed after-tax items near the AAPL FY2002 test or its mirror (each year tested on its own Q4 release)",
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[str(fy)] * 100, 2),
          "prev_fy_margin_note": f"{y2} income before income taxes and equity in affiliated companies’ net "
                                 f"earnings {money(pt[0])} / revenues ${rev[str(fy)]:,.0f}M ({doc})",
          "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"{y2} provision for income taxes {money(-tx[0])} / pre-tax {money(pt[0])} ({doc})",
          "prev_fy_sales_growth": pct1(rev[str(fy - 1)], rev[str(fy)]), "prev_fy_cu_mlb": cu[0], "prev_fy_cu_pct": pct1(cu[1], cu[0]),
          "prev_fy_cost": a["cost"], "prev_fy_cost_chg": a["cost_chg"], "franchise_source": f"{doc}; the unit cost from the Q4 {fy} release",
          "cash_b": round(ca[0] / 1e3, 3), "fcf_b": round((cf[0] - cx[0]) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf[0]:,.0f}M less capital expenditures ${cx[0]:,.0f}M ({doc})", "groups": groups,
          "groups_basis": f"{y2} revenues by product ({doc}, copper and gold gross of treatment charges, royalties and export duties, which are netted in the last "
                          "line with the embedded derivatives)", "kind": "CYCLICAL",
          "why": f"'{quote(p, lead)}' '{quote(p, cyc)}' '{quote(p, risk)}' (the {k} 10-K's own words; it calls its own markets cyclical, so CYCLICAL, "
                 "the CB rule)", "theme_reads": reads}
    f["history_vintages"].append(vv)
    prev = vv


for y_, a_ in ((2021, "22-000009"), (2022, "23-000013"), (2023, "24-000011"), (2024, "25-000006"), (2025, "26-000012")):
    vintage("0000831259-" + a_, y_)


# ── what happened at the mines and between the owners: text only, each from the filing that makes it public ──
def deal(sid, p, status, label, s, note):
    f["deals"].append({"published": f["sources"][sid]["published"], "source": sid, "status": status, "label": label, "text": f"{status}, {note}: '{quote(p, s)}'"})


def ek(acc, title, supports, pat="EX-99.1__*.rows.txt"):
    return src(acc, "Freeport-McMoRan 8-K: " + title, "text only: " + supports), path(acc, pat)


rel = lambda q: (next(d["source"] for d in PR if d["quarter"] == q), PATHS[q])
TXT, EXP, GBC = "no input", "Indonesian export licence", "Grasberg Block Cave incident"
deal(*rel("Q4 2022"), "in force", "PT Freeport Indonesia economic interest", "Under the terms of agreements entered into in 2018, FCX’s economic interest in PT-FI approximated 81% through "
     "2022, and beginning January 1, 2023, FCX's economic interest in PT-FI is 48.76%.", "in the figures as reported from the first quarter of 2023")
deal(*rel("Q1 2023"), "extended", EXP, "In March 2023, PT-FI received an extension of its export license through June 10, 2023.", TXT)
deal(*rel("Q2 2023"), "awaited", EXP, "Further delays in obtaining PT-FI's export license could impact FCX's production and sales volumes and financial results.", TXT)
deal(*ek("0001193125-23-210875", "a cybersecurity incident (exhibit 99.1)", "a cybersecurity incident under investigation"), "reported", "cybersecurity incident",
     "To date, there has been limited impact on production.", TXT)
deal(*rel("Q3 2023"), "granted", EXP, "On July 24, 2023, PT-FI was granted an export license for copper concentrates through May 2024 for 1.7 million metric tons of copper concentrate.", TXT)
deal(SM24, X24, "granted", EXP, LIC, TXT)
deal(*rel("Q3 2024"), "reported", "Indonesian smelter fire", "Smelter operations have been temporarily suspended pending remediation activities.", TXT)
deal(*rel("Q4 2024"), "awaited", EXP, "Based on discussions to-date with the Indonesia government, PT-FI expects to re-commence exports of copper concentrate during first-quarter 2025, and "
     "pursuant to current regulations, would be required to pay a 7.5% export duty on copper concentrate exports during 2025.", TXT)
deal(next(g["source"] for g in GUIDES if g["doc"] == "8-K of 2025-03-31"), P325, "granted", EXP, "Following receipt of regulatory approvals on March 17, 2025, PTFI resumed concentrate export "
     "shipments from Indonesia which were temporarily restricted after December 2024.", TXT)
S909 = src("0000831259-25-000034", "Freeport-McMoRan 8-K: an incident at the Grasberg Block Cave underground mine (exhibit 99.1)", "text only: mining in the Grasberg minerals district suspended")
STOP = "Mining operations in the Grasberg minerals district have been temporarily suspended to prioritize the safe evacuation of the seven contractor workers."
deal(S909, scrambled("0000831259-25-000034", "EX-99.1__*.htm", [STOP]), "reported", GBC, STOP, TXT)
deal(*ek("0000831259-25-000039", "the search at the Grasberg Block Cave mine (exhibit 99.1)", "mining still suspended"), "reported", GBC, "PTFI will complete a thorough investigation and "
     "evaluate the incident’s impacts on future plans, including revisions to near-term production forecasts.", TXT)
deal(S924, P924, "reported", GBC, "Under this phased restart and ramp-up scenario, which is subject to a number of factors and could change, PTFI production in 2026 could potentially be "
     "approximately 35% lower than pre-incident estimates (previous production estimates for 2026 approximated 1.7 billion pounds of copper and 1.6 million ounces of gold).", TXT)
deal(*ek("0000831259-25-000046", "the search at the Grasberg Block Cave mine ended (exhibit 99.1)", "seven deaths; no update to the production assessment"), "reported", GBC,
     "On October 5, 2025, PT Freeport Indonesia (PTFI) located the five missing team members who regrettably were found deceased.", TXT)
deal(*rel("Q3 2025"), "reported", GBC, "As a result of the incident and impact on operations, PTFI has notified certain commercial counterparties of a force majeure under its contracts.", TXT)
deal(*ek("0000831259-25-000052", "restart plans for the Grasberg minerals district (exhibit 99.1)", "the restart plan and 2026-2029 production"), "restart planned", GBC,
     "Under the phased restart and ramp-up plans, FCX expects PTFI’s production of copper and gold from the Grasberg minerals district in 2026 to be similar to estimated 2025 volumes, "
     "approximating 1.0 billion pounds of copper and 0.9 million ounces of gold.", TXT)
deal(*ek("0000831259-26-000014", "a memorandum of understanding on PT Freeport Indonesia's operating rights (exhibit 99.1)", "the operating rights to be extended, a 12% interest to be transferred in 2041"),
     "memorandum of understanding", "PT Freeport Indonesia operating rights", "FCX will maintain its current ownership interest in PTFI of 48.76% through 2041 and hold approximately 37% "
     "beginning in 2042.", "in no figure")
deal(*rel("Q1 2026"), "ramp-up delayed", GBC, "Current sales estimates for the year 2026 are lower than January 2026 estimates of 3.4 billion pounds of copper and 0.8 million ounces of gold, "
     "primarily reflecting a projected delay in achieving full ramp-up of the Grasberg Block Cave underground mine pending modifications to ore loading infrastructure.", TXT)
deal(*rel("Q2 2026"), "ramp-up", GBC, "PTFI’s overall production rates are expected to approximate 65% in the second half of 2026, 80% by mid-2027 and approach full capacity by the end of 2027.", TXT)
deal(*rel("Q3 2026"), "ramp-up", GBC, "PTFI continues to expect to reach 80% of capacity in mid-2027 and approach full capacity by year-end 2027.", TXT)
deal(*ek("0000831259-26-000048", "the expansion of the Bagdad mine approved (exhibit 99.1)", "a $4.5 billion expansion"), "approved", "Bagdad expansion", "its Board of Directors approved a "
     "$4.5 billion expansion and modernization program for its wholly owned Bagdad copper and molybdenum operation in northwest Arizona.", "in no figure")

for k_ in ("dividends", "deals"):
    f[k_].sort(key=lambda x: x["published"])
f["prints"] += PR
f["guides"] += sorted(GUIDES, key=lambda g: g["published"])
f["_doc"] = old["_doc"]
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_fcx_2022.json"), "w"), ensure_ascii=False, indent=1)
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
