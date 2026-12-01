#!/usr/bin/env python3
"""Extend retro/facts/MRNA.json with 2022-2026 (retro/README.md, "MRNA 2022-2026"), from Moderna, Inc.'s own filings.

Reads the sheet gen_mrna.py wrote (the 2008-2021 set-up) and asserts every earlier fact unchanged (the FANG, TRGP and PYPL pattern), then
appends, from the filings accepted from 2022-01-01 to 2026-11-27 (and, for rule T only, the FY2019 and FY2020 10-Ks already in the sheet):
  - the FY2021-FY2025 10-K vintages (Item 6 reserved: three years from each statement of operations, the earlier years carried from the
    latest earlier vintage), with the model fields: the history from FY2021 (2016-2020 are losses: FY2020 takes the years before it, the
    MU and NEM rule), GAAP diluted EPS, loss years excluded (the MU and NEM loss rule), revenue, product sales and diluted shares;
  - each Q4 release's year until its 10-K (the CHTR q4_actuals encoding for the gate, and fy_actual on the print for the model);
  - the 20 earnings releases (Q4 2021 to Q3 2026) as prints, each figure read from its own statement of operations by label;
  - the revenue guides in numbers (fiscal-year ranges and points in dollars, on the line each names; one next-quarter range; one growth
    range) and the guide statements that give no field (contract totals, bounds, half-year figures), each with its reason;
  - rule T: the 2017-2021 annual changes the filings public on the first built date report (start-up years in: the CRM and META rule);
  - the 10-Ks' own words for durability, the dividend policy and the live themes (text only), and the balance-sheet events (text only).

    python3 -I retro/generators/mrna/gen_mrna_2226.py --filings <dir> [--checklist <dir>/checklist_mrna_2226.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mrna_2226.json

<dir> is the edgar.py folder of gen_mrna.py with the 2022-2026 filings added:
    edgar.py fetch 1682852 <dir> --from 2022-01-01 --to 2026-11-30 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    edgar.py fetch 1682852 <dir> --from 2018-12-01 --to 2021-03-05 --forms 10-K 424B4
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "MRNA.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-11-27"
CIK = 1682852
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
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


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def row(p, labels, start=0, cols=None, nth=0):
    """The nth row from line `start` whose first cell is one of `labels`, as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    k = 0
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels and len(cells) > 1:
            if k < nth:
                k += 1
                continue
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def header(p, text, start, span=8):
    assert text in lines(p)[start:start + span], (p, text, lines(p)[start:start + span])
    CHECK.setdefault(p, []).append(text)


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


# ── the earlier sheet, asserted unchanged at the end ───────────────────────────────────────────────────────────────────────────────
with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = {k: json.dumps(v, sort_keys=True) for k, v in facts.items()}
SOURCES = facts["sources"]
assert "MR22" not in SOURCES, "the sheet already holds the 2022-2026 facts: regenerate the 2008-2021 sheet first (gen_mrna.py)"
_n = [22]


def source(acc, p, title, supports):
    sid = f"MR{_n[0]}"
    _n[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid, day


ISSUER = "Moderna, Inc."
PS = ["Product sales", "Net product sales"]
OTHER = ["Other revenue", "Other revenue 2", "Other revenue1", "Other revenue 1"]
PTI = ["Income (loss) before income taxes", "Income before income taxes", "(Loss) income before income taxes", "Loss before income taxes",
       "Income (loss) before taxes"]
TAX = ["Provision for income taxes", "(Benefit from) provision for income taxes", "Provision for (benefit from) income taxes",
       "Provision for (benefit from) tax provision"]
NI = ["Net income (loss)", "Net income", "Net (loss) income", "Net loss"]
EPS = ["Diluted", "Basic and Diluted", "Basic and diluted"]

# ── rule T: the annual values the filings public on 2022-02-25 report (2016-2017 the FY2019 10-K's Item 6, 2018 the FY2020 10-K's
#    statement, 2019-2021 the FY2021 10-K's statement; each year from the latest filing that reports it) ─────────────────────────
K19 = path("0001682852-20-000006", "10-K__moderna10-k12312019.rows.txt")
K20 = path("0001682852-21-000006", "10-K__mrna-20201231.rows.txt")
K21 = path("0001682852-22-000012", "10-K__mrna-20211231.rows.txt")
s19 = next(i for i, x in enumerate(lines(K19)) if x == "Item 6. Selected Consolidated Financial Data"
           and "2019 | 2018 | 2017 | 2016" in lines(K19)[i:i + 12])
header(K19, "2019 | 2018 | 2017 | 2016", s19, 12)
y19 = dict(rev=row(K19, "Total revenue", s19, 4), rd=row(K19, "Research and development", s19, 4),
           sga=row(K19, "General and administrative", s19, 4),
           pti=row(K19, "Loss before (benefit from) provision for income taxes", s19, 4))
s20 = next(i for i, x in enumerate(lines(K20)) if x == "CONSOLIDATED STATEMENTS OF OPERATIONS" and i > lines(K20).index("Item 6. Reserved"))
header(K20, "2020 | 2019 | 2018", s20, 12)
y20 = dict(rev=row(K20, "Total revenue", s20, 3), ps=row(K20, "Product sales", s20, 3), rd=row(K20, "Research and development", s20, 3),
           sga=row(K20, "Selling, general and administrative", s20, 3),
           pti=row(K20, "Loss before provision for (benefit from) income taxes", s20, 3))


def stmt_start(p, hdr, after=0):
    """The statement of operations: the first header line HDR (its years) after line AFTER that is followed by a product sales row."""
    for i, x in enumerate(lines(p)):
        if i > after and x == hdr and any(lines(p)[j].split(" | ")[0] in PS for j in range(i, i + 6)) \
                and any(lines(p)[j].startswith("Total operating expenses |") for j in range(i, i + 16)):
            CHECK.setdefault(p, []).append(hdr)
            return i
    raise AssertionError((p, hdr))


s21 = stmt_start(K21, "2021 | 2020 | 2019", lines(K21).index("Item 6. [Reserved]"))
y21 = dict(rev=row(K21, "Total revenue", s21, 3), ps=row(K21, PS, s21, 3), rd=row(K21, "Research and development", s21, 3),
           sga=row(K21, "Selling, general and administrative", s21, 3), pti=row(K21, PTI, s21, 3))
ANNUAL = {}   # year: (source, revenue, product sales, R&D, SG&A or G&A, pre-tax income), in millions
for i, y in enumerate((2016, 2017)):
    j = 3 - i
    ANNUAL[y] = ("MR10", y19["rev"][j] / 1e3, 0.0, y19["rd"][j] / 1e3, y19["sga"][j] / 1e3, y19["pti"][j] / 1e3)
ANNUAL[2018] = ("MR12", y20["rev"][2] / 1e3, y20["ps"][2] / 1e3, y20["rd"][2] / 1e3, y20["sga"][2] / 1e3, y20["pti"][2] / 1e3)
for i, y in enumerate((2021, 2020, 2019)):
    ANNUAL[y] = ("K21", y21["rev"][i], y21["ps"][i], y21["rd"][i], y21["sga"][i], y21["pti"][i])


def rt_values():
    out = {k: {} for k in ("revenue", "other_revenue", "rd", "opex_gap", "pretax_margin")}
    for y in range(2017, 2022):
        _, r0, p0, d0, s0_, t0 = ANNUAL[y - 1]
        _, r1, p1, d1, s1_, t1 = ANNUAL[y]
        g = lambda a, b: round((b / a - 1) * 100, 2)
        out["revenue"][str(y)] = g(r0, r1)
        out["other_revenue"][str(y)] = g(r0 - p0, r1 - p1)
        out["rd"][str(y)] = g(d0, d1)
        out["opex_gap"][str(y)] = round(g(d0 + s0_, d1 + s1_) - g(r0, r1), 2)
        out["pretax_margin"][str(y)] = round((t1 / r1 - t0 / r0) * 1e4, 1)
    return out


def rule_t_thresholds(vals, unit, lower):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


RT_KEYS = {"revenue": (1, False, "total revenue growth"), "other_revenue": (1, False, "total revenue less product sales (grant, collaboration "
           "and other revenue) growth"), "rd": (1, True, "research and development expense growth (lower is better)"),
           "opex_gap": (1, True, "research and development plus selling, general and administrative (general and administrative to 2019) "
                        "expense growth less total revenue growth, in points (lower is better)"),
           "pretax_margin": (10, False, "the change in income (loss) before income taxes on total revenue, in basis points")}

# ── the 10-K vintages FY2021-FY2025 ──────────────────────────────────────────────────────────────────────────────────────────────
TENK = [("0001682852-22-000012", "10-K__mrna-20211231.rows.txt", 2021),
        ("0001682852-23-000011", "10-K__mrna-20221231.rows.txt", 2022),
        ("0001682852-24-000015", "10-K__mrna-20231231.rows.txt", 2023),
        ("0001682852-25-000022", "10-K__mrna-20241231.rows.txt", 2024),
        ("0001682852-26-000033", "10-K__mrna-20251231.rows.txt", 2025)]
WANT_EPS = {2019: -1.55, 2020: -1.96, 2021: 28.29, 2022: 20.12, 2023: -12.33, 2024: -9.28, 2025: -7.26}
AI_Q = {2021: "We believe that digital technologies, such as robotics, automation, artificial intelligence (AI) and cloud computing, are "
              "critical to operationalize our strategy, accelerate our pace of learning and execute at scale.",
        2022: "We believe that digital technologies, such as robotics, automation, artificial intelligence (AI) and cloud computing, are "
              "critical to operationalize our strategy, accelerate our pace of learning and execute at scale, and we have invested heavily "
              "in these technologies.",
        2023: "Leveraging over a decade of experience developing mRNA medicines, we have built a large library of data that, combined with "
              "our platform approach and cloud-native infrastructure, positions us well to scale a digital operating model using artificial "
              "intelligence (AI).",
        2024: "Leveraging over a decade of experience developing mRNA medicines, we have built a large library of data that, combined with "
              "our platform approach and cloud-native infrastructure, positions us well to scale a digital operating model using artificial "
              "intelligence (AI).",
        2025: "We plan to leverage our global production network, artificial intelligence (AI) and digital tools to improve cost efficiency."}
NO_DIV = "We have never declared or paid cash dividends on our common stock and do not expect to pay dividends on our common stock for the foreseeable future."
SEASON_Q = {2021: "As the COVID-19 pandemic evolves into an endemic phase, we anticipate greater seasonality for sales, with greater demand "
                  "in the fall/winter season in each hemisphere"}
prev_vintage = max(facts["history_vintages"], key=lambda v: v["published"])
assert prev_vintage["source"] == "MR12"
new_vintages, vint_by_fy = [], {}
q4_actuals = []
for acc, fname, fy in TENK:
    p = path(acc, fname)
    lines_ = lines(p)
    assert "Item 6. Reserved" in lines_ or "Item 6. [Reserved]" in lines_, (fy, "Item 6 should be reserved")
    after = lines_.index("Item 6. Reserved") if "Item 6. Reserved" in lines_ else lines_.index("Item 6. [Reserved]")
    yrs = (fy, fy - 1, fy - 2)
    s0 = stmt_start(p, " | ".join(str(y) for y in yrs), after)
    rev, ps = row(p, "Total revenue", s0, 3), row(p, PS, s0, 3)
    rd, sga = row(p, "Research and development", s0, 3), row(p, "Selling, general and administrative", s0, 3)
    pti, tax, ni = row(p, PTI, s0, 3), row(p, TAX, s0, 3), row(p, NI, s0, 3)
    eps = row(p, EPS, s0, 3)
    sh = row(p, EPS, s0, 3, nth=1) if fy < 2025 else row(p, "Basic and diluted", s0, 3, nth=1)
    assert [eps[i] for i in range(3)] == [WANT_EPS[y] for y in yrs], (fy, eps)
    sid, day = source(acc, p, f"Moderna FY{fy} 10-K", "the consolidated statements of operations (Item 6 is reserved): revenue lines, "
                      "operating expenses, income (loss) before income taxes, the provision, net income (loss), diluted earnings (loss) per "
                      "share and its weighted average shares; Item 5 (the dividend policy); Item 1 (the business and its digital words)")
    periods = {k: dict(v) for k, v in prev_vintage["periods"].items()}
    carried = dict(prev_vintage.get("carried_from", {}))
    for k in list(periods):
        if k not in carried and k.isdigit() and int(k) not in yrs:
            carried[k] = prev_vintage["source"]
    years = {}
    for i, y in enumerate(yrs):
        periods[str(y)] = {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev[i],
                           "net_income_m": ni[i], "eps_diluted": eps[i], "diluted_shares_m": sh[i], "eps_pro_forma": None}
        carried.pop(str(y), None)
        years[y] = dict(rev=rev[i], ps=ps[i], rd=rd[i], sga=sga[i], pti=pti[i], tax=tax[i], ni=ni[i], eps=eps[i], sh=sh[i], src=sid)
    # the model fields: the earlier years of the model history carried from the latest earlier vintage that holds them
    pv = vint_by_fy.get(fy - 1)
    model_years = {**(pv["_years"] if pv else {}), **years}
    model_years = {y: v for y, v in model_years.items() if 2021 <= y and y > fy - 10}
    kept = {str(y): v["eps"] for y, v in sorted(model_years.items()) if v["eps"] > 0}
    excl = {str(y): (f"a GAAP loss, $({-v['eps']:.2f}) diluted ({v['src']}, its statement of operations); no filing publishes "
                     "a figure excluding one-offs, and the company's own reported EPS is a loss")
            for y, v in sorted(model_years.items()) if v["eps"] <= 0}
    last_kept = max(int(y) for y in kept)
    lk = model_years[last_kept]
    last = model_years[fy]
    prev = model_years.get(fy - 1)
    grp = lambda a, b: None if b is None else round((a / b - 1) * 100, 1)
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}", "periods": dict(sorted(periods.items())),
         "carried_from": dict(sorted(carried.items())),
         "eps_basis": "GAAP diluted earnings (loss) per share (no filing prints a figure excluding one-offs)",
         "history_start": 2021,
         "history_start_note": ("2016-2020 are losses per share (2016 $(3.79) to 2020 $(1.96)), so FY2020 takes the years before it and the "
                                "history and the P/E window start with FY2021 (the MU FY2003 and NEM rule)"),
         "eps_normalized": kept, "eps_excluded": excl,
         "revenue_usd_b": {str(y): round(m["rev"] / 1000, 3) for y, m in sorted(model_years.items())},
         "product_usd_b": {str(y): round(m["ps"] / 1000, 3) for y, m in sorted(model_years.items())},
         "diluted_shares_m": {str(y): m["sh"] for y, m in sorted(model_years.items())},
         "prev_fy_pretax_margin": round(last["pti"] / last["rev"] * 100, 2),
         "prev_fy_sales_growth": grp(last["rev"], prev["rev"]) if prev else None,
         "check_year": last_kept, "check_pretax_margin": round(lk["pti"] / lk["rev"] * 100, 2),
         "tax_rate": round(lk["tax"] / lk["pti"], 4),
         "groups": [["Net product sales", round(last["ps"] / 1000, 3), grp(last["ps"], prev["ps"]) if prev else None],
                    ["Other revenue (grant, collaboration and other)", round((last["rev"] - last["ps"]) / 1000, 3),
                     grp(last["rev"] - last["ps"], prev["rev"] - prev["ps"]) if prev else None]],
         "groups_basis": f"FY{fy} revenues (net product sales and other revenue, the statement of operations' lines)",
         "normalization": ("GAAP diluted EPS from FY2021, each year from the latest filing that reports it; loss years excluded (a loss has "
                           "no P/E), each as the latest year and then a gap (the MU and NEM loss rule); 2016-2020 losses before the history"),
         "revenue_note": "total revenue from FY2021 (the history start), each year from the latest filing that reports it",
         "shares_note": "weighted average diluted shares, millions (a loss year's diluted count equals its basic count, as published)",
         "no_dividend_quote": quote(p, NO_DIV),
         "ai_quote": quote(p, AI_Q[fy]),
         "_years": model_years}
    if fy in SEASON_Q:
        v["season_quote"] = quote(p, SEASON_Q[fy])
    for w in ("cyclical",):
        assert not any(w in x.lower() for x in lines_), (fy, "a 10-K that says cyclical needs its reading first")
    for w in ("GLP-1", "cryptocurrenc", "electric vehicle", "e-commerce", "streaming"):
        assert not any(w.lower() in x.lower() for x in lines_), (fy, w, "a theme word needs its reading first")
    vint_by_fy[fy] = v
    new_vintages.append(v)
    prev_vintage = v

# ── the 20 earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────
RELEASES = [("0001193125-22-051058", 2021, 4), ("0001682852-22-000020", 2022, 1), ("0001682852-22-000040", 2022, 2),
            ("0001682852-22-000049", 2022, 3), ("0001682852-23-000008", 2022, 4), ("0001682852-23-000018", 2023, 1),
            ("0001682852-23-000025", 2023, 2), ("0001682852-23-000038", 2023, 3), ("0001682852-24-000010", 2023, 4),
            ("0001682852-24-000023", 2024, 1), ("0001682852-24-000043", 2024, 2), ("0001682852-24-000057", 2024, 3),
            ("0001682852-25-000006", 2024, 4), ("0001682852-25-000031", 2025, 1), ("0001682852-25-000041", 2025, 2),
            ("0001682852-25-000073", 2025, 3), ("0001682852-26-000015", 2025, 4), ("0001682852-26-000057", 2026, 1),
            ("0001682852-26-000147", 2026, 2), ("0001682852-26-000194", 2026, 3)]
QN = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
CASH_RE = re.compile(r"Cash, cash equivalents and investments (?:(?:as of|at) [A-Z][a-z]+ \d{1,2}, \d{4},?(?: and [A-Z][a-z]+ \d{1,2}, \d{4},?)? "
                     r"(?:were|was) (?:approximately )?\$([\d.]+) billion|were \$([\d.]+) billion as of)")
prints, release_src = [], {}
for acc, fy, q in RELEASES:
    p = path(acc, "EX-99*rows.txt")
    four = q != 1
    hdr = f"{fy} | {fy - 1} | {fy} | {fy - 1}" if four else f"{fy} | {fy - 1}"
    s0 = stmt_start(p, hdr)
    nc = 4 if four else 2
    rev, ps = row(p, "Total revenue", s0, nc), row(p, PS, s0, nc)
    rd, sga = row(p, "Research and development", s0, nc), row(p, "Selling, general and administrative", s0, nc)
    pti, tax, ni = row(p, PTI, s0, nc), row(p, TAX, s0, nc), row(p, NI, s0, nc)
    eps = row(p, EPS, s0, nc)
    sh = row(p, EPS, s0, nc, nth=1)
    m = [CASH_RE.search(x) for x in lines(p)]
    m = [x for x in m if x]
    assert m or (fy, q) in ((2023, 1), (2023, 2)), (acc, "no cash sentence")   # the Q1 and Q2 2023 releases state none
    if m:
        CHECK.setdefault(p, []).append(m[0].group(0))
    cash_b = float(m[0].group(1) or m[0].group(2)) if m else None
    call = [x for x in lines(p) if "conference call and webcast at 8:00 a.m. ET" in x]
    assert call, acc
    quarter = f"Q{q} {fy}"
    sid, day = source(acc, p, f"Moderna {quarter} release (8-K, exhibit 99.1)",
                      "the condensed consolidated statement of operations for the quarter" + (" and the year" if q == 4 else "")
                      + " and its year-ago columns; the cash position; the financial framework (the guide statements)")
    release_src[(fy, q)] = (sid, p)
    _, rtime = published(acc)
    assert "(before the open)" in rtime, (acc, rtime)
    r = {"rev_m": rev[0], "rev_prior_m": rev[1], "ps_m": ps[0], "ps_prior_m": ps[1], "rd_m": rd[0], "rd_prior_m": rd[1],
         "sga_m": sga[0], "sga_prior_m": sga[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
         "dil_sh_m": sh[0], "cash_b": cash_b}
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    mg = lambda x, y: x / y * 100
    opx, opx0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": rtime + "; " + call[0][:call[0].index("ET") + 2].replace("Moderna will host a live ", "a live "),
          "raw": r, "sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
          "product_pct": pct(r["ps_prior_m"], r["ps_m"]) if r["ps_prior_m"] else None,
          # a year-ago quarter with no other revenue (Q1 2024 printed product sales only): growth on zero is None (n/m, the F rule)
          "other_pct": (pct(r["rev_prior_m"] - r["ps_prior_m"], r["rev_m"] - r["ps_m"]) if r["rev_prior_m"] != r["ps_prior_m"] else None),
          "rd_pct": pct(r["rd_prior_m"], r["rd_m"]),
          "opex_gap_pp": round(round((opx / opx0 - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
          "pretax_margin": round(mg(r["pti_m"], r["rev_m"]), 2),
          "pretax_margin_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} release"}
    if q == 4:
        loss = eps[2] <= 0
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_m": rev[2], "product_m": ps[2], "pretax_m": pti[2], "tax_m": tax[2],
                           "net_income_m": ni[2], "diluted_shares_m": sh[2], "rd_m": rd[2], "sga_m": sga[2],
                           "revenue_usd_b": round(rev[2] / 1000, 4), "pretax_margin": round(pti[2] / rev[2] * 100, 2),
                           "sales_growth": pct(rev[3], rev[2]),
                           "one_off_test": {"fy": fy, "pretax_m": pti[2], "listed_charges_m": 0.0, "listed_benefits_m": 0.0,
                                            "eps_gaap": eps[2], "loss": loss, "distorted": False, "kept": not loss, "source": sid,
                                            "note": "the release lists no one-off item with a per-share or after-tax figure and prints no "
                                                    "adjusted EPS, so the year is GAAP; a loss is excluded"}}
        q4_actuals.append({"published": day, "source": sid, "fy": fy,
                           "period": {"issuer": ISSUER, "start": f"{fy}-01-01", "end": f"{fy}-12-31", "months": 12, "revenue_m": rev[2],
                                      "net_income_m": ni[2], "eps_diluted": eps[2], "diluted_shares_m": sh[2], "eps_pro_forma": None},
                           "quarter_eps_diluted": eps[0], "prior_quarter_eps_diluted": eps[1]})
    prints.append(pr)

# the 10-K vintages' published dates against the Q4 prints: each Q4 release precedes its 10-K or shares its day
for v in new_vintages:
    fy = int("20" + v["fy_label"][2:])
    assert next(p for p in prints if p["fy"] == fy and p["q"] == 4)["published"] <= v["published"]

# ── the guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
EXTRA = {}


def doc(acc, pattern, title):
    if acc in EXTRA:
        return EXTRA[acc]
    p = path(acc, pattern)
    sid, day = source(acc, p, title, "the outlook statements quoted in the guides")
    EXTRA[acc] = (sid, day, p)
    return EXTRA[acc]


def rel(fy, q):
    sid, p = release_src[(fy, q)]
    return sid, SOURCES[sid]["published"], p


guides = []


def guide(where, fy, quote_s, field, **kw):
    sid, day, p = where
    g = {"published": day, "source": sid, "fy": fy, "quote": quote(p, quote_s), "field": field, **kw}
    guides.append(g)
    return g


J22 = doc("0001682852-22-000007", "EX-99.1*rows.txt", "Moderna 8-K of 2022-01-10 (exhibit 99.1, J.P. Morgan Healthcare Conference update)")
guide(J22, 2021, "Product Sales: Product sales for 2021 were approximately $17.5 billion (unaudited).", True, kind="fy", basis="product_sales",
      usd_b=[17.5, 17.5], note="the year just ended before its Q4 release: a point guide (the UPS, LLY and OKE pre-announcement rule)")
guide(J22, 2022, "Moderna has signed 2022 APAs for product sales of approximately $18.5 billion", False,
      why="advance purchase agreements signed, a contract total, not a revenue expectation")
guide(rel(2021, 4), 2022, "Moderna has signed 2022 APAs for product sales of approximately $19 billion and approximately $3 billion in options "
      "(probabilized)", False,
      why="a contract total; the release's own forward-looking statement says the amounts 'should not be construed as expected 2022 revenue'",
      disclaimer=quote(rel(2021, 4)[2], "anticipated vaccine deliveries under advance purchase agreements and options in 2022 and the associated "
                       "dollar amounts to be received, which should not be construed as expected 2022 revenue"))
guide(rel(2022, 1), 2022, "Advanced Purchase Agreements (APAs): Moderna’s 2022 APAs for product sales are approximately $21 billion.", False,
      why="a contract total (read as the Q4 2021 release's APAs), not a revenue expectation")
guide(rel(2022, 2), 2022, "Moderna’s APAs for product sales for which we expect to make delivery in 2022 are approximately $21 billion.", False,
      why="a contract total (read as the Q4 2021 release's APAs), not a revenue expectation")
guide(rel(2022, 3), 2022, "Revenue from Moderna’s APAs for product sales for anticipated delivery in 2022 are expected to be $18-19 billion, "
      "reflecting deferrals of $2-$3 billion to 2023.", True, kind="fy", basis="product_sales", usd_b=[18.0, 19.0],
      note="the first statement of expected 2022 revenue (from the APAs, the only product sales)")
guide(rel(2022, 3), 2023, "Confirmed APAs, as well as previously deferred product sales, currently represent $4.5-$5.5 billion in anticipated "
      "product sales in 2023. The Company expects additional sales", False, why="contracted sales with additional sales expected: a floor")
J23 = doc("0001682852-23-000004", "EX-99.1*rows.txt", "Moderna 8-K of 2023-01-09 (exhibit 99.1, J.P. Morgan Healthcare Conference update)")
guide(J23, 2022, "2022 COVID-19 vaccine sales of approximately $18.4 billion (unaudited)", True, kind="fy", basis="product_sales",
      usd_b=[18.4, 18.4], note="the year just ended before its Q4 release: a point guide (the pre-announcement rule); COVID-19 vaccine "
      "sales were the year's product sales")
guide(J23, 2023, "Reiterating 2023 expected minimum COVID-19 vaccines sales of approximately $5.0 billion", False,
      why="'minimum': a one-sided bound, no field (the UNH, WM and AXP bound rule)")
guide(rel(2022, 4), 2023, "The Company has COVID vaccine sales of approximately $5 billion currently contracted for 2023 delivery", False,
      why="a contract total, with additional sales opportunities named: a floor")
guide(rel(2022, 4), 2023, "The Company expects product sales in the first half of 2023 of approximately $2.0 billion.", False,
      why="a half-year figure: neither a quarter nor the fiscal year (no figure is derived from it)")
guide(rel(2023, 1), 2023, "second quarter 2023 sales are expected to be between $0.2-$0.3 billion", True, kind="q", basis="product_sales",
      quarter="Q2 2023", q=2, usd_b=[0.2, 0.3], note="the next quarter's product sales, method r2's first BASE input, read against the "
      "same quarter a year earlier")
guide(rel(2023, 2), 2023, "The Company is expecting 2023 COVID-19 sales of $6 billion to $8 billion, dependent on U.S. vaccination rates.", True,
      kind="fy", basis="product_sales", usd_b=[6.0, 8.0])
O23 = doc("0001682852-23-000033", "8-K__*rows.txt", "Moderna 8-K of 2023-10-16 (Item 7.01)")
guide(O23, 2023, "Moderna remains comfortable that its guided wide range of $6 billion to $8 billion for anticipated revenues from sale of its "
      "COVID-19 vaccine for the full year 2023", False, why="words reaffirming the August range, which stands")
guide(rel(2023, 3), 2023, "The Company now expects product sales of at least $6 billion for 2023.", False,
      why="'at least': a one-sided bound, so the last numeric range ($6-8 billion) stands (the WM 2016 reading)")
guide(rel(2023, 3), 2024, "Moderna is projecting approximately $4 billion in sales in 2024", True, kind="fy", basis="product_sales",
      usd_b=[4.0, 4.0], note="a guide for the year after the current one: used only once FY2024 is the current year")
J24 = doc("0001682852-24-000004", "EX-99.1*rows.txt", "Moderna 8-K of 2024-01-08 (exhibit 99.1, J.P. Morgan Healthcare Conference update)")
guide(J24, 2023, "Company announces product sales for 2023 of approximately $6.7 billion (unaudited)", True, kind="fy", basis="product_sales",
      usd_b=[6.7, 6.7], note="the year just ended before its Q4 release: a point guide (the pre-announcement rule)")
guide(J24, 2024, "Company reiterates 2024 expected product sales of approximately $4 billion", True, kind="fy", basis="product_sales",
      usd_b=[4.0, 4.0])
guide(rel(2023, 4), 2024, "Revenue: The Company expects revenue of approximately $4 billion for 2024 from its respiratory franchise.", True,
      kind="fy", basis="revenue", usd_b=[4.0, 4.0])
guide(rel(2024, 1), 2024, "Revenue: The Company reaffirms its 2024 expected revenue of approximately $4 billion from its respiratory franchise",
      True, kind="fy", basis="revenue", usd_b=[4.0, 4.0])
guide(rel(2024, 1), 2024, "now expects approximately $0.3 billion in net sales in the first half of the year", False,
      why="a half-year figure (no figure is derived from it)")
guide(rel(2024, 2), 2024, "Net Sales: The Company revises its 2024 expected net product sales to $3.0 to $3.5 billion from its respiratory "
      "franchise.", True, kind="fy", basis="product_sales", usd_b=[3.0, 3.5])
guide(rel(2024, 2), 2024, "For the second half of the year, it expects a sales split of 40-50% in the third quarter", False,
      why="a share of the half-year, no quarter figure (none is derived)")
R24 = doc("0001682852-24-000049", "EX-99.1*rows.txt", "Moderna 8-K of 2024-09-12 (exhibit 99.1, R&D Day)")
guide(R24, 2025, "Revenue: The Company expects 2025 revenue of $2.5 billion to $3.5 billion.", True, kind="fy", basis="revenue",
      usd_b=[2.5, 3.5], note="a guide for the year after the current one: used only once FY2025 is the current year")
guide(R24, 2026, "For 2026-2028 the Company expects a compounded annual growth rate of more than 25% or more", False,
      why="'more than': a one-sided bound over three years, no field")
guide(rel(2024, 3), 2024, "Net Sales: The Company reiterates its 2024 expected net product sales of $3.0 to $3.5 billion from its respiratory "
      "franchise.", True, kind="fy", basis="product_sales", usd_b=[3.0, 3.5])
J25 = doc("0001682852-25-000002", "EX-99.1*rows.txt", "Moderna 8-K of 2025-01-13 (exhibit 99.1, J.P. Morgan Healthcare Conference update)")
guide(J25, 2024, "Achieved 2024 product sales of $3.0 to 3.1 billion (unaudited)", True, kind="fy", basis="product_sales", usd_b=[3.0, 3.1],
      note="the year just ended before its Q4 release: a guide (the pre-announcement rule)")
guide(J25, 2025, "Updates 2025 expected revenue range to $1.5 to 2.5 billion", True, kind="fy", basis="revenue", usd_b=[1.5, 2.5])
guide(rel(2024, 4), 2025, "Revenue: The Company reiterates 2025 expected revenue of $1.5 to $2.5 billion.", True, kind="fy", basis="revenue",
      usd_b=[1.5, 2.5])
guide(rel(2024, 4), 2025, "Moderna expects revenue of approximately $0.2 billion in the first half of the year", False,
      why="a half-year figure (no figure is derived from it)")
guide(rel(2025, 1), 2025, "Revenue: The Company reiterates 2025 expected revenue of $1.5 to $2.5 billion.", True, kind="fy", basis="revenue",
      usd_b=[1.5, 2.5])
guide(rel(2025, 2), 2025, "Revenue: The Company updated its 2025 projected revenue range to $1.5 to $2.2 billion", True, kind="fy",
      basis="revenue", usd_b=[1.5, 2.2])
guide(rel(2025, 3), 2025, "Revenue: The Company narrowed its 2025 projected revenue range from $1.5 to $2.2 billion to $1.6 to $2.0 billion", True,
      kind="fy", basis="revenue", usd_b=[1.6, 2.0])
A25 = doc("0001628280-25-053318", "EX-99*rows.txt", "Moderna 8-K of 2025-11-20 (exhibit 99, Analyst Day)")
guide(A25, 2026, "targeting up to 10% revenue growth in 2026", False, why="'up to': a one-sided bound, no field")
L26 = doc("0001682852-26-000003", "EX-99*rows.txt", "Moderna 8-K of 2026-01-05 (exhibit 99.1, letter to shareholders)")
guide(L26, 2025, "For 2025, we are aiming at a projected revenue range of $1.6 to $2.0 billion", True, kind="fy", basis="revenue",
      usd_b=[1.6, 2.0])
J26 = doc("0001682852-26-000007", "EX-99.1*rows.txt", "Moderna 8-K of 2026-01-12 (exhibit 99.1, J.P. Morgan Healthcare Conference update)")
guide(J26, 2025, "Expects 2025 revenue of approximately $1.9 billion (unaudited)", True, kind="fy", basis="revenue", usd_b=[1.9, 1.9],
      note="the year just ended before its Q4 release: a point guide (the pre-announcement rule)")
guide(J26, 2026, "Reiterates plan to deliver up to 10% revenue growth and GAAP operating expense reductions in 2026", False,
      why="'up to': a one-sided bound, no field")
for fq in ((2025, 4), (2026, 1), (2026, 2)):
    guide(rel(*fq), 2026, "Revenue: The Company is targeting up to 10% growth from 2025 revenue", False, why="'up to': a one-sided bound, no field")
guide(rel(2026, 3), 2026, "Revenue: The Company now expects total revenue growth of 15% to 25% in 2026", True, kind="fy", basis="revenue",
      growth_pct=[15.0, 25.0])
guides.sort(key=lambda g: (g["published"], g["source"]))

# ── balance-sheet and capital events (text only) ─────────────────────────────────────────────────────────────────────────────────
events = []


def event(where, kind, quote_s, note):
    sid, day, p = where
    events.append({"published": day, "source": sid, "kind": kind, "quote": quote(p, quote_s), "note": note})


event(rel(2021, 4), "buyback", "The Board of Directors has authorized a new share repurchase program for $3 billion to return excess capital "
      "to shareholders.", "text only: repurchases reach BASE through the diluted share count")
event(rel(2022, 2), "buyback", "The Board of Directors has authorized an additional share repurchase program for $3 billion in August 2022",
      "text only: repurchases reach BASE through the diluted share count")
T25 = doc("0001628280-25-053816", "8-K__*rows.txt", "Moderna 8-K of 2025-11-24 (Items 1.01 and 2.03, the credit agreement)")
event(T25, "debt", "The Credit Agreement provides for a $1,500,000,000 credit facility of which $600,000,000 will be funded as an initial term "
      "loan", "balance text only")
C26 = doc("0001193125-26-378505", "8-K__*rows.txt", "Moderna 8-K of 2026-09-01 (Items 1.01, 2.03 and 3.02, the convertible notes)")
event(C26, "debt", "completed its previously announced private offering (the “Offering”) of $3,000,000,000 aggregate principal amount of 0.00% "
      "Convertible Senior Notes due 2032", "balance text only; the notes' conversion shares enter no share count before they are issued")
events.sort(key=lambda e: e["published"])

# ── rule T ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
vals = rt_values()
rule_t = {}
for k, (unit, lower, what) in RT_KEYS.items():
    rule_t[k] = {"unit": unit, "lower_is_better": lower, "what": what, "values": vals[k], "thresholds": rule_t_thresholds(vals[k], unit, lower)}
annual = {str(y): {"source": (new_vintages[0]["source"] if s == "K21" else s),
                   "revenue_m": round(r_, 3), "product_m": round(p_, 3), "rd_m": round(d_, 3), "sga_m": round(g_, 3), "pretax_m": round(t_, 3)}
          for y, (s, r_, p_, d_, g_, t_) in sorted(ANNUAL.items())}

# ── assemble ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for v in new_vintages:
    v.pop("_years")
facts["history_vintages"] = facts["history_vintages"] + new_vintages
facts["q4_actuals"] = facts["q4_actuals"] + q4_actuals
facts["prints"] = prints
facts["guides"] = guides
facts["events"] = events
facts["rule_t"] = rule_t
facts["rule_t_years"] = {"years": annual, "note": ("2017-2021 changes, from the filings public on 2022-02-25 (the first built date): 2016-2017 "
                                                   "the FY2019 10-K's Item 6 (G&A), 2018 the FY2020 10-K's statement, 2019-2021 the FY2021 "
                                                   "10-K's statement (SG&A); start-up years in (the CRM and META rule), ASC 606 from 2019 "
                                                   "without restatement (a seam, as published)")}
facts["_doc_2226"] = ("Appended by retro/generators/mrna/gen_mrna_2226.py (retro/README.md, \"MRNA 2022-2026\"): the FY2021-FY2025 10-K "
                      "vintages with their model fields, the Q4 releases' years, 20 prints (Q4 2021 to Q3 2026), the revenue guides and the "
                      "guide statements that give no field, the balance-sheet events (text only) and rule T. Every earlier fact is unchanged "
                      "(asserted by the generator).")
for k, s in EARLIER.items():
    if k in ("sources", "history_vintages", "q4_actuals", "prints", "guides", "events"):
        continue
    assert json.dumps(facts[k], sort_keys=True) == s, (k, "an earlier fact changed")
e = json.loads(EARLIER["sources"])
assert all(facts["sources"][k] == v for k, v in e.items())
assert json.loads(EARLIER["history_vintages"]) == facts["history_vintages"][:len(json.loads(EARLIER["history_vintages"]))]
assert json.loads(EARLIER["q4_actuals"]) == facts["q4_actuals"][:len(json.loads(EARLIER["q4_actuals"]))]
assert all(json.loads(EARLIER[k]) == [] for k in ("prints", "guides", "events"))
with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_mrna_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: +{_n[0] - 22} sources, +{len(new_vintages)} vintages, +{len(q4_actuals)} Q4 years, {len(prints)} prints, {len(guides)} guide "
      f"statements ({sum(1 for g in guides if g['field'])} with a field), {len(events)} events; rule T "
      + ", ".join(f"{k} {tuple(v['thresholds'].values())}" for k, v in rule_t.items())
      + f"; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
