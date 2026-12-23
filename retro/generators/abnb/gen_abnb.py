#!/usr/bin/env python3
"""Generate retro/facts/ABNB.json (Airbnb, Inc., CIK 1559720, Nasdaq: ABNB) for the whole history, 2020-12-10 to 2026-12-18, from the filings.

The discipline of the other generators (retro/README.md, "ABNB"): each figure from its own row or run of figures by label, each quoted
sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never
typed, and a verbatim checklist written. The sheet holds: the IPO prospectus, the FY2020 and FY2021 10-Ks and the two Q4 letters that
print their losses first (no date can be built on them); the sixteen shareholder letters from Q4 2022, the first of which prints the first
full year of positive earnings per share; the FY2022-FY2025 10-Ks; the repurchase programs; the text notes; the filings' own words for the
durability and theme calls; and the rule-T values of the filings public on the first buildable date. The letters are laid-out pages whose
converted text runs the figures of a chart or table together, so their figures are read as runs after a label, and every quarter's
revenue, cost of revenue, operating income, diluted earnings per share and diluted shares are asserted against that quarter's 10-Q. Run:

    python3 retro/tools/edgar.py index 1559720 <dir>
    python3 retro/tools/edgar.py fetch 1559720 <dir> --from 2020-11-01 --to 2026-12-22 --forms 8-K 8-K/A 10-Q 10-K S-1 424B4
    python3 -I retro/generators/abnb/gen_abnb.py --filings <dir> [--out retro/facts/ABNB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_abnb.json

A later range appends with its own gen_abnb_<range>.py, asserting this sheet's facts unchanged.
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ABNB.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_abnb.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 1559720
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


def flat(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in flat(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace("$", "").replace(",", "")
    if c in ("—", "–", "-"):
        return 0.0
    m = re.fullmatch(r"(\()?\s*(\d+(?:\.\d+)?)\s*(\))?", c)
    return None if not m else -float(m.group(2)) if m.group(1) else float(m.group(2))


def values(x):
    return [v for v in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", x).split("|")[1:]) if v is not None]


def row(p, label, n, nth=0, after=None):
    """The nth row of that label holding exactly n figures (10-K and 10-Q tables), after a heading where one is given."""
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith(after)) if after else 0
    hits = [x for x in ls[i0:] if re.sub(r"\s*\(\d\)$", "", x.split("|")[0].strip()) == label and len(values(x)) == n]
    assert len(hits) > nth, (p, label, n, len(hits))
    CHECK.setdefault(p, []).append(hits[nth])
    return values(hits[nth])


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert FILINGS[acc][0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
SOURCES, ACCS = {}, set()


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    ACCS.add(acc)
    return p, day


# ── the letters: figures read as runs after a label ──────────────────────────
FIG = r"(?:\$\s?)?\(?(?:\$\s?)?[\d,]+(?:\.\d+)?\)?"


def slice_after(p, start, label, count):
    """The raw slice '<label> <count figures>' at the first place after START where the label is followed by at least COUNT figures."""
    t = flat(p)
    for m in re.compile(re.escape(label) + r"(?:[ |]+(?:" + FIG + r"|[—–]))+").finditer(t, start):
        body = m.group(0)[len(label):]
        v = [num(x) for x in re.findall(FIG + r"|[—–]", body.replace("$ ", "$").replace("|", " "))]
        if len(v) >= count:
            CHECK.setdefault(p, []).append(m.group(0))
            return v[:count] if count > 1 else v
    raise AssertionError((p, label, count))


def statement(p, n):
    """The letter's statement of operations: n columns (the quarter and the year-ago quarter, then the year or the year to date)."""
    t = flat(p)
    j = [m.start() for m in re.finditer("Statements of Operations", t) if "Cost of revenue" in t[m.start():m.start() + 600]][-1]
    get = lambda *labs: next(v for v in (_try(p, j, lab, n) for lab in labs) if v)
    return {"rev": get("Revenue"), "cor": get("Cost of revenue"), "oi": get("Income from operations", "Income (loss) from operations", "Loss from operations"),
            "pti": get("Income before income taxes", "Income (loss) before income taxes"),
            "tax": get("Provision for income taxes", "Provision for (benefit from) income taxes"),
            "ni": get("Net income", "Net income (loss)"), "eps": _nth(p, j, "Diluted", n, 0), "sh": _nth(p, j, "Diluted", n, 1)}


def _try(p, j, lab, n):
    t = flat(p)
    try:
        v = slice_after(p, j, lab, n)
    except AssertionError:
        return None
    return v if t.find(lab, j) - j < 3000 else None


def _nth(p, j, lab, n, k):
    t = flat(p)
    at = [m.start() for m in re.finditer(lab + r"[ |$(]+\d", t[j:])]
    return slice_after(p, j + at[k], lab, n)


def run_of(p, start, unit, least=5):
    """The first run of at least LEAST figures of one unit after START: nights ('132.6M') or average daily rates ('$172.88')."""
    pat = {"nights": r"(?:\d+\.\d ?\|? ?M ?\|? ?)", "adr": r"(?:\$? ?\|? ?\d{2,3}\.\d\d ?\|? ?)", "money": r"(?:\$? ?\|? ?\(?\$?[\d,]+\)? ?\|? ?M ?\|? ?)"}[unit]
    m = re.compile("(?:" + pat + "){" + str(least) + ",}").search(flat(p), start)
    raw = m.group(0).strip(" |")
    CHECK.setdefault(p, []).append(raw)
    return [float(x.replace(",", "")) for x in re.findall(r"[\d,]+(?:\.\d+)?", raw)], m.end()


def summary(p):
    """The letter's Quarterly Summary: the last figure of each run is the quarter, the fifth from the end the year-ago quarter."""
    i = flat(p).index("Quarterly Summary")
    n, e = run_of(p, i, "nights")
    a, _ = run_of(p, e, "adr")
    return {"nights_m": n[-1], "nights_prior_m": n[-5], "adr": a[-1], "adr_prior": a[-5]}


def cash(p):
    """Cash, cash equivalents and short-term investments from the letter's balance sheet; trailing free cash flow from its Quarterly Summary."""
    t = flat(p)
    b = [m.start() for m in re.finditer("Consolidated Balance Sheets", t)][-1]
    c = slice_after(p, b, "Cash and cash equivalents", 2)
    s = next(v for v in (_try(p, b, lab, 2) for lab in ("Short-term investments", "Marketable securities")) if v)
    i = t.index("Quarterly Summary")
    v, e = run_of(p, t.index("TTM Net cash provided", i), "money", 3)      # the trailing operating cash flow, then the trailing free cash flow
    w, _ = run_of(p, e, "money", 3)
    assert 0 <= v[-1] - w[-1] < 130 and len(v) == len(w), (p, v, w)
    return {"cash_m": c[1] + s[1], "ttm_fcf_m": w[-1]}


# ── the filings ──────────────────────────────────────────────────────────────
pros, d_pros = source("AB1", "0001193125-20-315318", "424B4__*", "Airbnb, Inc. 424B4, prospectus of the initial public offering")
r420, d_r420 = source("AB2", "0001193125-21-056952", "EX-99.1__*", "Airbnb Q4 2020 shareholder letter (8-K, exhibit 99.1)")
k20, d_k20 = source("AB3", "0001559720-21-000010", "10-K__*", "Airbnb, Inc. FY2020 10-K")
r421, d_r421 = source("AB4", "0001193125-22-043371", "EX-99.1__*", "Airbnb Q4 2021 shareholder letter (8-K, exhibit 99.1)")
k21, d_k21 = source("AB5", "0001559720-22-000006", "10-K__*", "Airbnb, Inc. FY2021 10-K")
r322, d_r322 = source("AB6", "0001193125-22-274904", "EX-99.1__*", "Airbnb Q3 2022 shareholder letter (8-K, exhibit 99.1)")
LETTERS = [("Q4 2022", "0001193125-23-039008", "K"), ("Q1 2023", "0001193125-23-139392", "0001559720-23-000010"),
           ("Q2 2023", "0001193125-23-202832", "0001559720-23-000015"), ("Q3 2023", "0001193125-23-268164", "0001559720-23-000020"),
           ("8-K", "0001193125-23-272535", "Airbnb 8-K of 2023-11-07, Item 8.01: Italian withholding tax"),
           ("8-K", "0001193125-23-293738", "Airbnb 8-K of 2023-12-13, Item 8.01: settlement with the Italian Revenue Agency"),
           ("Q4 2023", "0001193125-24-033706", "K"), ("Q1 2024", "0001193125-24-134183", "0001559720-24-000017"),
           ("Q2 2024", "0001193125-24-194849", "0001559720-24-000024"), ("Q3 2024", "0001193125-24-253103", "0001559720-24-000032"),
           ("Q4 2024", "0001193125-25-026054", "K"), ("Q1 2025", "0001193125-25-109934", "0001559720-25-000017"),
           ("Q2 2025", "0001193125-25-174438", "0001559720-25-000025"), ("Q3 2025", "0001193125-25-269432", "0001559720-25-000030"),
           ("Q4 2025", "0001193125-26-048670", "K"),
           ("8-K", "0001193125-26-108514", "Airbnb 8-K of 2026-03-16: senior notes offering"),
           ("Q1 2026", "0001193125-26-211816", "0001559720-26-000014"), ("Q2 2026", "0001193125-26-337928", "0001559720-26-000027"),
           ("Q3 2026", "0001193125-26-449727", "0001559720-26-000032")]
TENK = {"2022": "0001559720-23-000003", "2023": "0001559720-24-000006", "2024": "0001559720-25-000010", "2025": "0001559720-26-000004"}
P, D, SID, TENQ, K, DK = {}, {}, {}, {}, {}, {}
sid = 7
for q, acc, tail in LETTERS:
    SID[acc if q == "8-K" else q] = f"AB{sid}"
    if q == "8-K":
        P[acc], D[acc] = source(f"AB{sid}", acc, "8-K__*", tail)
    else:
        P[q], D[q] = source(f"AB{sid}", acc, "EX-99.1__*", f"Airbnb {q} shareholder letter (8-K, exhibit 99.1)")
    sid += 1
    if tail == "K":
        y = q[-4:]
        K[y], DK[y] = source(f"AB{sid}", TENK[y], "10-K__*", f"Airbnb, Inc. FY{y} 10-K")
        SID["K" + y] = f"AB{sid}"
        sid += 1
    elif q != "8-K":
        TENQ[q] = path(tail, "10-Q__*.rows.txt")
        ACCS.add(tail)
assert [s["published"] for s in SOURCES.values()] == sorted(s["published"] for s in SOURCES.values())

# ── the losses before the first positive year ────────────────────────────────
th = lambda v: [round(x / 1000, 3) for x in v]     # thousands of dollars, as those filings print them, in millions
pl = {"rev": th(row(pros, "Revenue", 7)), "cor": th(row(pros, "Cost of revenue", 7)), "oi": th(row(pros, "Income (loss) from operations", 7)),
      "eps": row(pros, "Net loss per share attributable to Class A and Class B common stockholders, basic and diluted", 7),
      "nights": row(pros, "Nights and Experiences Booked", 7), "gbv": row(pros, "Gross Booking Value", 7)}   # 2015-2019, then nine months of 2019 and 2020
eps20 = slice_after(r420, 0, "Net loss per share attributable to Class A and Class B common stockholders, basic and diluted", 4)[3]
j21 = flat(r421).index("Net income (loss) per share attributable to Class A and Class B common stockholders")
eps21 = _nth(r421, j21, "Diluted", 4, 0)
assert eps21[2] == eps20 and eps21[3] < 0 and eps20 < 0 and all(e < 0 for e in pl["eps"]), (eps20, eps21, pl["eps"])
eps21 = eps21[3]
k20r = {"rev": th(row(k20, "Revenue", 3)), "cor": th(row(k20, "Cost of revenue", 3)), "oi": th(row(k20, "Income (loss) from operations", 3)),
        "nights": row(k20, "Nights and Experiences Booked", 5), "gbv": row(k20, "Gross Booking Value", 5)}      # 2018-2020; the metrics 2016-2020
k21r = {"rev": th(row(k21, "Revenue", 3)), "cor": th(row(k21, "Cost of revenue", 3)), "oi": th(row(k21, "Income (loss) from operations", 3)),
        "nights": row(k21, "Nights and Experiences Booked", 3), "gbv": row(k21, "Gross Booking Value", 3)}      # 2019-2021
assert row(K["2022"], "Diluted", 3) == [eps20, eps21, 2.79]
assert pl["rev"][3:5] == k20r["rev"][:2] and k20r["rev"][1:] == k21r["rev"][:2] and pl["nights"][1:5] == k20r["nights"][:4]
quarter_losses = [{"fy": 2020, "eps": eps20, "published": d_r420, "source": "AB2"}, {"fy": 2021, "eps": eps21, "published": d_r421, "source": "AB4"}]

# ── the letters' guides ──────────────────────────────────────────────────────
# (the revenue sentence; the stated growth; the growth without currency effects, or the currency effect in points, where the letter gives one
# in numbers; the words on currency otherwise; the words on the year's Adjusted EBITDA margin, and on the year's revenue growth in 2026)
GUIDES = {
    "Q4 2022": ("We expect revenue of $1.75 billion to $1.82 billion in Q1 2023. This represents year-over-year growth of between 16% and 21% and on an "
                "ex-FX basis between 18% and 23%.", (16, 21), (18, 23), None, None,
                "For the full year 2023, we expect to maintain the strong Adjusted EBITDA margin we delivered in 2022", None),
    "Q1 2023": ("We expect to deliver revenue of $2.35 billion to $2.45 billion in Q2 2023. This represents year-over-year growth of between 12% and 16%.",
                (12, 16), None, None, None, "We continue to anticipate a full year Adjusted EBITDA margin that is broadly in-line with full-year 2022.", None),
    "Q2 2023": ("For Q3 2023, we expect to deliver revenue of $3.3 billion to $3.4 billion, which represents year-over-year growth of between 14% and 18%, "
                "and a few points lower excluding the impact of FX.", (14, 18), None, None, "a few points lower excluding the impact of FX",
                "For the full-year 2023, we expect an Adjusted EBITDA margin that is modestly higher than the full-year 2022.", None),
    "Q3 2023": ("For Q4 2023, we expect to deliver revenue of $2.13 billion to $2.17 billion. This represents year-over-year growth of between 12% and 14%, "
                "which is relatively stable growth compared to Q3 2023 excluding the impact of FX.", (12, 14), None, None,
                "relatively stable growth compared to Q3 2023 excluding the impact of FX",
                "we expect an Adjusted EBITDA margin for full-year 2023 that is approximately 150 bps higher than full-year 2022.", None),
    "Q4 2023": ("For Q1 2024, we expect to deliver revenue of $2.03 billion to $2.07 billion, which represents year-over-year growth of between 12% and 14%.",
                (12, 14), None, None, None, "For the full-year 2024, we expect to maintain an Adjusted EBITDA Margin of at least 35%", None),
    "Q1 2024": ("For Q2 2024, we expect to deliver revenue of $2.68 billion to $2.74 billion, which represents year-over-year growth of between 8% and 10%.",
                (8, 10), None, None, "a significant sequential headwind primarily due to the timing of the Easter holiday, the inclusion of Leap Day in Q1 2024, "
                "and the impact of FX rate changes", "we expect to grow Adjusted EBITDA on a nominal basis and to deliver an Adjusted EBITDA Margin of at least 35%", None),
    "Q2 2024": ("In Q3 2024, we expect to deliver revenue of $3.67 billion to $3.73 billion, representing year-over-year growth of 8% to 10%, inclusive of a "
                "modest foreign exchange headwind.", (8, 10), None, None, "inclusive of a modest foreign exchange headwind",
                "we expect to grow Adjusted EBITDA on a nominal basis and to deliver an Adjusted EBITDA Margin of at least 35%", None),
    "Q3 2024": ("For Q4 2024, we expect to deliver revenue of $2.39 billion to $2.44 billion, representing year-over-year growth of 8% to 10%, inclusive of a "
                "modest foreign exchange tailwind.", (8, 10), None, None, "inclusive of a modest foreign exchange tailwind",
                "For the full-year 2024, we now expect to deliver an Adjusted EBITDA Margin of approximately 35.5%.", None),
    "Q4 2024": ("For Q1 2025, we expect to deliver revenue of $2.23 billion to $2.27 billion, representing year-over-year growth of 4% to 6%, or 7% to 9% "
                "excluding the impact of FX.", (4, 6), (7, 9), None, None, "we expect to deliver a full-year Adjusted EBITDA Margin of at least 34.5%", None),
    "Q1 2025": ("In Q2 2025, we expect to generate revenue of $2.99 billion to $3.05 billion, representing year-over-year growth of 9% to 11%.", (9, 11),
                None, None, None, "we expect to deliver a full-year Adjusted EBITDA Margin of at least 34.5%", None),
    "Q2 2025": ("In Q3 2025, we expect to generate revenue of $4.02 billion to $4.10 billion, representing year-over-year growth of 8% to 10%, inclusive of "
                "minimal foreign exchange impact after factoring in our hedging program.", (8, 10), None, None, "inclusive of minimal foreign exchange impact",
                "we expect to deliver a full-year Adjusted EBITDA Margin of at least 34.5%", None),
    "Q3 2025": ("In Q4 2025, we expect to generate revenue of $2.66 billion to $2.72 billion, representing year-over-year growth of 7% to 10%, inclusive of a "
                "small foreign exchange tailwind after factoring in our hedging program.", (7, 10), None, None, "inclusive of a small foreign exchange tailwind",
                "For the full-year 2025, we now expect to deliver an Adjusted EBITDA Margin of approximately 35%.", None),
    "Q4 2025": ("We expect to generate revenue of $2.59 billion to $2.63 billion, representing year-over-year growth of 14% to 16%, inclusive of an "
                "approximate three point foreign exchange tailwind after factoring in our hedging program.", (14, 16), None, 3, None,
                "For 2026, we expect our Adjusted EBITDA Margin to be stable year-over-year",
                "we expect year-over-year revenue growth to accelerate to at least low double digits"),
    "Q1 2026": ("We expect to generate revenue of $3.54 billion to $3.60 billion, representing year-over-year growth of 14% to 16%, inclusive of an "
                "approximate 3% FX tailwind after factoring in our hedging program.", (14, 16), None, 3, None,
                "For 2026, we now expect our Adjusted EBITDA Margin to be at least 35%.", "now expect year-over-year revenue growth to accelerate to low to mid teens"),
    "Q2 2026": ("We expect to generate revenue of $4.69 billion to $4.77 billion, representing year-over-year growth of 15% to 17%, inclusive of an "
                "approximate three percentage point FX tailwind after factoring in our hedging program.", (15, 17), None, 3, None,
                "For 2026, we now expect to deliver a full-year Adjusted EBITDA Margin of at least 35.5%", "we now expect year-over-year revenue growth to improve to at least mid teens"),
    "Q3 2026": ("We expect to generate revenue of $3.22 billion to $3.28 billion, representing year-over-year growth of 16% to 18%, inclusive of an "
                "approximate two percentage point FX tailwind after factoring in our hedging program.", (16, 18), None, 2, None,
                "For full-year 2026, we now expect Adjusted EBITDA Margin to increase to approximately 36%",
                "we now expect year-over-year revenue growth in the high teens")}
WORDS = {2: "two", 3: "three"}


def guide(q):
    rev_q, stated, exfx, pts, fx_words, margin_q, year_q = GUIDES[q]
    p, qn, y = P[q], int(q[1]), int(q[-4:])
    quote(p, rev_q)
    quote(p, margin_q)
    lo, hi = (float(x) for x in re.search(r"\$([\d.]+) billion to \$([\d.]+) billion", rev_q).groups())
    g = [tuple(int(x) for x in m) for m in re.findall(r"(\d+)% (?:and|to) (\d+)%", rev_q)]
    assert g[0] == stated and (exfx is None or g[1] == exfx), (q, g)
    if pts:
        assert re.search(rf"approximate ({pts}%|{WORDS[pts]}) ?(percentage )?(point )?(foreign exchange|FX) tailwind", rev_q), q
    if fx_words:
        quote(p, fx_words)
    if year_q:
        quote(p, year_q)
    used = list(exfx) if exfx else [stated[0] - (pts or 0), stated[1] - (pts or 0)]
    nxt = f"Q{qn % 4 + 1} {y + (qn == 4)}"
    i = flat(p).index(rev_q)
    assert nxt in flat(p)[max(0, i - 160):i + len(rev_q)], (q, nxt)
    return {"fy": y + (qn == 4), "eps": None, "none_given": "no letter, 10-Q or 10-K guides earnings per share or a GAAP margin in numbers",
            "period": nxt, "revenue_usd_b": [lo, hi], "growth_stated": list(stated), "growth_ex_fx": list(exfx) if exfx else None, "fx_points": pts,
            "growth": used, "fx_words": fx_words, "quote": rev_q, "margin_quote": margin_q, "year_quote": year_q}


# ── the prints ───────────────────────────────────────────────────────────────
def derived(r):
    m = lambda a, b: a / b * 100
    gm = lambda s: 100 - m(r["cor" + s + "_m"], r["rev" + s + "_m"])
    om = lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"])
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]), "nights_pct": pct(r["nights_prior_m"], r["nights_m"]),
            "adr_pct": pct(r["adr_prior"], r["adr"]), "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


prints, FY = [], {}
for q, acc, tail in LETTERS:
    if q == "8-K":
        continue
    p, qn, y = P[q], int(q[1]), int(q[-4:])
    s = statement(p, 4 if qn > 1 else 2)
    cur = {k: v[1] for k, v in s.items()}
    pri = {k: v[0] for k, v in s.items()}
    why = "the quarter's average diluted shares, as the letter prints them"
    if qn < 4:      # the quarter against its 10-Q; the Q2 2026 letter's converted text scrambles the order of the per-share columns
        t = TENQ[q]
        tq = lambda *labs: next(v[:2] for v in (_rows(t, lab, 4 if qn > 1 else 2) for lab in labs) if v)

        def _rows(t, lab, n):
            try:
                return row(t, lab, n)
            except AssertionError:
                return None
        qv = {"rev": tq("Revenue"), "cor": tq("Cost of revenue"), "oi": tq("Income from operations", "Income (loss) from operations", "Loss from operations"),
              "ni": tq("Net income", "Net income (loss)"), "eps": tq("Diluted")}
        qv["sh"] = [v for v in (values(x) for x in lines(t) if x.split("|")[0].strip() == "Diluted") if v and v[0] > 100][0][:2]
        for k, v in qv.items():
            if q == "Q2 2026" and k in ("eps", "sh"):
                assert sorted(s[k]) == sorted(row(t, "Diluted", 4) if k == "eps" else [w for w in (values(x) for x in lines(t) if x.startswith("Diluted |")) if w[0] > 100][0]), q
                cur[k], pri[k] = v[1], v[0]
                why = "the quarter's average diluted shares, as the 10-Q of the same day prints them"
            assert [pri[k], cur[k]] == v, (q, k, pri[k], cur[k], v)
    r = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "cor_m": cur["cor"], "cor_prior_m": pri["cor"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"],
         "ni_m": cur["ni"], "eps_q": cur["eps"], "eps_q_prior": pri["eps"], "dil_sh_m": cur["sh"], **summary(p), **cash(p)}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.012, (q, r)      # to the cent and the convertible notes' interest
    d = derived(r)
    n_yy, r_yy = round(d["nights_pct"]), round(d["revenue_pct"])
    assert re.search(rf"{n_yy}%", flat(p)) and re.search(rf"{r_yy}% ?Y/Y|{r_yy}% year-over-year|of {r_yy}%|increased {r_yy}%|{r_yy}% (compared|from|higher)", flat(p)), (q, d)
    nq = f"Q{qn % 4 + 1} {y + (qn == 4)}"
    prints.append({"quarter": q, "fy": y, "q": qn, "published": D[q], "source": SID[q], "release": D[q], "release_time": SOURCES[SID[q]]["filed"],
                   "raw": r, **d, "shares_note": why, "next_print": f"{nq} results (the release date was not yet public)", "guide": guide(q),
                   "nights_name": "Nights and Seats Booked" if "Nights and Seats Booked" in flat(p) else "Nights and Experiences Booked"})
    if qn == 4:
        FY[str(y)] = {k: v[3] for k, v in s.items()}
        FY[str(y - 1) + " prior"] = {k: v[2] for k, v in s.items()}
for a, b in zip(prints, prints[3:]):         # the stated growth is the dollar range on the year-ago quarter, to the rounding of both
    lo, hi = (pct(a["raw"]["rev_m"], x * 1000) for x in b["guide"]["revenue_usd_b"])
    assert abs(lo - b["guide"]["growth_stated"][0]) < 1.01 and abs(hi - b["guide"]["growth_stated"][1]) < 1.01, (b["quarter"], lo, hi)
s3 = summary(r322)
prints[0]["prior_quarter"] = {"quarter": "Q3 2022", "source": "AB6", "nights_pct": pct(s3["nights_prior_m"], s3["nights_m"])}
for a, b in zip(prints, prints[1:]):        # each letter's year-ago figures are the ones first published, where the sheet holds both
    c = next((x for x in prints if (x["fy"], x["q"]) == (b["fy"] - 1, b["q"])), None)
    if c:
        assert (c["raw"]["rev_m"], c["raw"]["nights_m"], c["raw"]["oi_m"]) == (b["raw"]["rev_prior_m"], b["raw"]["nights_prior_m"], b["raw"]["oi_prior_m"]), b["quarter"]

# ── each full year and its one-off test (the AAPL FY2002 test and its mirror) ─
# items the letters and 10-Ks list as one-off, with their amounts in USD millions; tax effects are not published, so charges stand pre-tax
quote(P["Q3 2023"], "net income included a $2.8 billion one-time, non-cash income tax benefit driven by the release of a valuation allowance")
va23 = quote(K["2023"], "the release of a portion of our valuation allowance on deferred tax assets of $2.9 billion")
nr23 = quote(P["Q4 2023"], "net loss included non-recurring tax withholding expenses and lodging tax reserves of approximately $1 billion.")
adj23 = quote(P["Q4 2023"], "Excluding these expenses and after applying our anticipated long-term effective tax rate of 21%, our Adjusted Net Income was $489 million")
va25 = quote(P["Q4 2025"], "inclusive of the recording of a one-time $213 million valuation allowance against our CAMT credits, partially offset by a one-time "
                           "release of a $60 million uncertain tax position relating to prior years")
r22 = re.search(r"Restructuring charges(?: \(1\))?[ |]+1[ |]+-[ |]+113[ |]+89", flat(P["Q4 2022"])).group(0)
CHECK[P["Q4 2022"]].append(r22)
ITEMS = {"2022": ({"restructuring charges": 89.0}, {}), "2024": ({}, {}),
         "2023": ({"non-recurring tax withholding expenses and lodging tax reserves": 1000.0}, {"release of the valuation allowance": 2800.0}),
         "2025": ({"valuation allowance against CAMT credits": 213.0}, {"release of an uncertain tax position": 60.0})}
Q423 = "Q4 2023"
assert re.search(r"Adjusted Net Income", flat(P[Q423])) and not re.search(r"Adjusted (Net Income|EPS)[^.]{0,40}per (diluted )?share", flat(P[Q423]))


def one_off(y):
    ch, be = ITEMS[y]
    ni, sh = FY[y]["ni"], FY[y]["sh"]
    c, b = sum(ch.values()), sum(be.values())
    benefits_out = b > 0 and b > ni - b             # the mirror: listed one-off benefits larger than the year's income without them
    charges_out = c > 0 and ni < (ni + c) / 2       # the AAPL FY2002 test: reported income under half the income without the listed charges
    return {"fy": int(y), "eps_gaap": FY[y]["eps"], "net_income_m": ni, "listed_charges_m": ch, "listed_benefits_m": be,
            "income_without_benefits_m": ni - b, "income_without_items_m": ni + c - b, "ratio_net": round(ni / (ni + c - b), 2),
            "distorted": benefits_out or charges_out, "kept": not (benefits_out or charges_out), "source": SID[f"Q4 {y}"]}


TESTS = {y: one_off(y) for y in ITEMS}
assert [y for y in sorted(TESTS) if not TESTS[y]["kept"]] == ["2023"], TESTS
loss = lambda e: f"$({-e:.2f})"
EXCL23 = (f"GAAP ${FY['2023']['eps']:.2f} holds a $2.8 billion one-time tax benefit from the release of a valuation allowance, more than the "
          f"${(FY['2023']['ni'] - 2800) / 1000:.1f} billion of net income without it (the mirror test); the company's Adjusted Net Income has no per-share figure")
NORM = "GAAP diluted EPS; no company figure per share excludes one-offs, and the company's other measure, Adjusted EBITDA, also removes stock-based compensation"
START = "the history starts with 2022, after the losses per share of every year to 2021"
for pr in prints:
    if pr["q"] != 4:
        continue
    y = str(pr["fy"])
    f, t = FY[y], TESTS[y]
    pr["fy_actual"] = {
        "fy": pr["fy"], "eps": f["eps"] if t["kept"] else None, "eps_gaap": f["eps"], "revenue_m": f["rev"], "net_income_m": f["ni"], "diluted_shares_m": f["sh"],
        "pretax_margin": round(f["pti"] / f["rev"] * 100, 2), "tax_rate": round(f["tax"] / f["pti"], 4), "one_off_test": t, "excluded": not t["kept"],
        "revenue_growth": pct(FY[str(int(y) - 1) + " prior"]["rev"], f["rev"]),
        "revenue_note": "revenue from 2022: the history starts after the loss of 2021",
        "shares_note": "average diluted shares from 2022" + (": one count, no net buyback" if y == "2022" else ""),
        "normalization": f"{NORM}; {START}",
        "note": f"GAAP diluted EPS ${f['eps']:.2f}" + (", the first full year of positive earnings per share" if y == "2022" else "" if t["kept"] else ", excluded")}
    if not t["kept"]:
        pr["fy_actual"]["excluded_note"] = EXCL23

# ── the vintages ─────────────────────────────────────────────────────────────
REG = (("North America", "North America"), ("EMEA", "Europe, the Middle East, and Africa"), ("Latin America", "Latin America"), ("Asia Pacific", "Asia Pacific"))


def groups(p, y):
    """The year's revenue by region and its growth on the year before, from the 10-K's own table (its MD&A's until the FY2023 10-K)."""
    out = []
    ls = lines(p)
    tot = next(v for v in (values(x) for x in ls if x.startswith("Revenue |")) if v)
    for name, alt in REG:
        cand = [x for x in ls if x.split("|")[0].strip() in (name, alt)]
        rows3 = [x for x in cand if len(values(x)) == 3 and "%" not in x]
        if rows3:
            v, raw = values(rows3[0])[1:], rows3[0]
        else:
            raw = [x for x in cand if x.count("%") >= 1][2]         # the third table of regions: nights, gross booking value, revenue
            v = [float(z.replace(",", "")) for z in re.findall(r"([\d,]+(?:\.\d+)?) \|", raw + " |") if "%" not in z][:3]
            v = [v[0], [float(c.replace(",", "")) for c in (c.strip() for c in raw.split("|")[1:]) if re.fullmatch(r"[\d,]+(\.\d+)?", c)][-1]]
        CHECK.setdefault(p, []).append(raw)
        out.append([name, v[1], pct(v[0], v[1])])
    return out


g21 = groups(k21, 2021)
assert abs(sum(x[1] for x in g21) - k21r["rev"][2]) < 1, g21
G = {y: groups(K[y], int(y)) for y in K}
for y in G:
    assert abs(sum(x[1] for x in G[y]) - FY[y]["rev"]) <= 1.01, (y, G[y])
Q_BUS = {"2021": "We are a community based on connection and belonging", "2022": "We are a community based on connection and belonging",
         "2023": "We are a community based on connection and belonging", "2024": "We operate a global marketplace, where hosts offer guests stays and experiences on our platform.",
         "2025": "We operate a global marketplace connecting guests with stays, experiences, and services"}
Q_COMP = "The business and industry in which we participate are highly competitive, and we may be unable to compete successfully with our current or future competitors."
Q_DEP = "Our financial performance is dependent on the strength of the travel and hospitality industries"
Q_SEAS = {"2021": "Our business is seasonal, reflecting typical travel behavior patterns over the course of the calendar year."}
Q_SEAS.update({y: Q_SEAS["2021"] for y in ("2022", "2023", "2024")}, **{"2025": "Our business is seasonal, reflecting typical global travel patterns."})
words = lambda y, p, s: dict(words_from=f"FY{y} 10-K ({s})", why_quotes=[quote(p, x) for x in (Q_BUS[y], Q_DEP, Q_SEAS[y], Q_COMP)])
per = lambda y, e, rev: {"issuer": "Airbnb, Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev, "eps_diluted": e}
LOSS = lambda ys: {y: f"a loss per share, {loss(e)} GAAP" for y, e in ys.items()}
early = {"2020": eps20, "2021": eps21}
blank = {"eps_normalized": {}, "one_off_tests": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "revenue_note": "", "shares_note": "", "normalization": ""}
vint = [
    {"published": d_pros, "source": "AB1", "kind": "IPO prospectus", "fy_label": "FY19",
     "periods": {str(y): per(y, pl["eps"][i], pl["rev"][i]) for i, y in enumerate(range(2015, 2020))},
     "eps_gaap": {str(y): pl["eps"][i] for i, y in enumerate(range(2015, 2020))}, "eps_excluded": LOSS({str(y): pl["eps"][i] for i, y in enumerate(range(2015, 2020))}), **blank},
    {"published": d_k20, "source": "AB3", "kind": "FY2020 10-K", "fy_label": "FY20",
     "periods": {str(y): per(y, e, k20r["rev"][i]) for i, (y, e) in enumerate(((2018, pl["eps"][3]), (2019, pl["eps"][4]), (2020, eps20)))},
     "eps_gaap": {"2020": eps20}, "eps_excluded": LOSS({"2020": eps20}), **blank},
    {"published": d_k21, "source": "AB5", "kind": "FY2021 10-K", "fy_label": "FY21",
     "periods": {str(y): per(y, e, k21r["rev"][i]) for i, (y, e) in enumerate(((2019, pl["eps"][4]), (2020, eps20), (2021, eps21)))},
     "eps_gaap": early, "eps_excluded": LOSS(early), **blank, "groups": g21, "groups_basis": "2021 revenue by region (FY2021 10-K)", **words("2021", k21, "AB5")}]
for y in ("2022", "2023", "2024", "2025"):
    p = K[y]
    years = [str(int(y) - 2 + i) for i in range(3)]
    e3, r3, s3_ = row(p, "Diluted", 3), row(p, "Revenue", 3), [v for v in (values(x) for x in lines(p) if x.startswith("Diluted |")) if v[0] > 100][0]
    f = FY[y]
    assert (e3[2], r3[2], s3_[2]) == (f["eps"], f["rev"], f["sh"]), (y, e3, r3, s3_)
    for i, x in enumerate(years[:2]):       # no 10-K restates an earlier year
        want = eps20 if x == "2020" else eps21 if x == "2021" else FY[x]["eps"]
        assert e3[i] == want and (x < "2022" or (r3[i], s3_[i]) == (FY[x]["rev"], FY[x]["sh"])), (y, x, e3, r3)
    hist = [str(z) for z in range(2022, int(y) + 1)]
    a = next(q["fy_actual"] for q in prints if q["q"] == 4 and str(q["fy"]) == y)
    lastk = [z for z in hist if TESTS[z]["kept"]][-1]
    ak = next(q["fy_actual"] for q in prints if q["q"] == 4 and str(q["fy"]) == lastk)
    exc = {**(LOSS(early)), **{z: EXCL23 for z in hist if not TESTS[z]["kept"]}}
    vint.append({"published": DK[y], "source": SID["K" + y], "kind": f"FY{y} 10-K", "fy_label": f"FY{y[2:]}",
                 "periods": {z: per(int(z), e3[i], r3[i]) for i, z in enumerate(years)},
                 "eps_normalized": {z: FY[z]["eps"] for z in hist if TESTS[z]["kept"]}, "eps_gaap": {**early, **{z: FY[z]["eps"] for z in hist}}, "eps_excluded": exc,
                 "one_off_tests": {z: TESTS[z] for z in hist}, "revenue_usd_b": {z: round(FY[z]["rev"] / 1000, 4) for z in hist},
                 "diluted_shares_m": {z: FY[z]["sh"] for z in hist}, "prev_fy_pretax_margin": ak["pretax_margin"], "check_year": int(lastk), "tax_rate": ak["tax_rate"],
                 "prev_fy_revenue_growth": a["revenue_growth"], "groups": G[y], "groups_basis": f"{y} revenue by region (FY{y} 10-K)",
                 **{k: a[k] for k in ("revenue_note", "shares_note", "normalization")}, **words(y, p, SID["K" + y])})
for a, b in zip(vint[3:], vint[4:]):       # the region growth rows sit on the same totals as the year before's 10-K
    assert abs(sum(x[1] / (1 + x[2] / 100) for x in b["groups"]) - sum(x[1] for x in a["groups"])) < 12, b["source"]

# ── no dividend, repurchase programs, text notes ─────────────────────────────
ND = "We intend to retain any future earnings and do not anticipate declaring or paying any cash dividends in the foreseeable future."
no_dividend = [{"published": d, "source": s, "quote": quote(p, ND)} for p, d, s in [(k21, d_k21, "AB5")] + [(K[y], DK[y], SID["K" + y]) for y in K]]
prog = lambda q, text, s: {"published": D[q], "source": SID[q], "text": text, "quote": quote(P[q], s)}
buyback_programs = [
    prog("Q4 2022", "a repurchase program of up to $2 billion of Class A stock",
         "our Board of Directors approved a share repurchase program with authorization to purchase up to $2 billion of our Class A common stock"),
    prog("Q1 2023", "a repurchase authorization of up to $2.5 billion of Class A stock",
         "We are announcing today that our Board of Directors approved a new share repurchase authorization of up to $2.5 billion of our Class A common stock."),
    prog("Q4 2023", "a repurchase program of up to $6 billion of Class A stock", "we’re announcing a new share repurchase program with authorization to purchase up to $6 "
         "billion of our Class A common stock."),
    prog("Q2 2025", "a repurchase program of up to an additional $6 billion of Class A stock",
         "we’re announcing a new share repurchase program with authorization to purchase up to an additional $6 billion of our Class A common stock."),
    prog("Q3 2026", "a repurchase program of up to an additional $12 billion of Class A stock",
         "we’re announcing a new share repurchase program with authorization to purchase up to an additional $12 billion of our Class A common stock.")]
I1, I2, N1 = "0001193125-23-272535", "0001193125-23-293738", "0001193125-26-108514"
notes = [
    {"published": D[I1], "source": SID[I1], "kind": "tax_matter", "text": "an Italian tax audit proposes to assess Airbnb's Irish subsidiary 779 million euros of host income tax not withheld",
     "quote": quote(P[I1], "recommending to the Italian tax authorities a formal tax assessment of 779 million Euros on Airbnb’s Irish subsidiary")},
    {"published": D[I2], "source": SID[I2], "kind": "tax_matter", "replaces": SID[I1],
     "text": "Airbnb's Irish subsidiary settles the Italian withholding tax claim for 2017-2021 for 576 million euros",
     "quote": quote(P[I2], "signed an agreement with the Italian Revenue Agency in settlement of the Audited Periods for an aggregate payment of 576 million euros.")},
    {"published": D[N1], "source": SID[N1], "kind": "debt", "text": "$2.5 billion of senior notes are sold in March 2026",
     "quote": quote(P[N1], "relating to the public offering (the “Offering”) by the Company of $2.5 billion aggregate principal amount of senior notes")}]

# ── the live themes, read on each 10-K ───────────────────────────────────────
theme_reads = []
Q_CR = "Our future success will also depend on our ability to adapt to emerging technologies such as tokenization, cryptocurrencies"
Q_CL = "We rely primarily on Amazon Web Services in the United States and abroad to host and deliver our platform."
Q_AI_C = "internet search engines, such as Google and those powered by AI, including its travel search products"
Q_AI_R = {"2024": "If consumers become less reliant on search engines for travel searches and instead incorporate AI and machine learning and other channels, we may not be "
                  "able to optimize for searches on these emerging channels and may risk losing traffic to competitors.",
          "2025": "If consumers become less reliant on search engines for travel searches and instead use AI apps and other channels, we may not be able to optimize for "
                  "searches on these emerging channels and may risk losing traffic to competitors."}
for y, p, d, s in [("2021", k21, d_k21, "AB5")] + [(y, K[y], DK[y], SID["K" + y]) for y in K]:
    doc, t = f"FY{y} 10-K", flat(p)
    low = t.lower()
    assert not re.search(r"cyclical|streaming|\bglp|obesity|electric vehicle", low), (y, "a theme or durability word to read first")
    out = "out of scope: a marketplace for stays and experiences, and "
    add = lambda theme, reading, **kw: theme_reads.append({"theme": theme, "published": d, "source": s, "doc": doc, "reading": reading, **kw})
    quote(p, Q_CL)
    add("CLOUD", out + f"the {doc} names cloud computing as a service that it buys")
    add("ECOMMERCE", out + f"the {doc} names e-commerce only among the subjects of the laws that apply to it")
    add("STREAMING", out + f"the {doc} contains no word 'streaming'")
    add("ENERGY_TRANSITION", f"out of scope: the company holds no reserves and no refinery, and the {doc} names climate change as a risk to travel and to destinations")
    add("EV", out + f"the {doc} contains no words 'electric vehicle'")
    if "cryptocurrenc" in low:
        quote(p, Q_CR)
    add("CRYPTO", f"out of scope: not a payments network, and the {doc} " + ("names cryptocurrencies only among the technologies it may have to adapt to" if "cryptocurrenc" in low
                                                                          else "contains no word 'cryptocurrency'"))
    if y in Q_AI_R:
        add("GENAI", "on the watch list in the 10-K's own words", risk_quote=quote(p, Q_AI_C), effect_quote=quote(p, Q_AI_R[y]))
    else:
        assert not re.search(r"powered by AI|reliant on search engines", t), y
        if y == "2023":
            quote(p, "Failure to offer or deploy new AI technologies as effectively as our competitors could adversely affect our business.")
        add("GENAI", f"out of scope: the {doc} names artificial intelligence as a technology that Airbnb uses" + (
            " and that competitors may deploy better" if y == "2023" else "") + ", not as a substitute for its marketplace")
    add("GLP1", out + f"the {doc} contains no word on weight-loss drugs")
assert not re.search(r"streaming", flat(k21).lower())

# ── rule T over the years the filings public on the first buildable date report ─
def rt(vals, unit, unit_name, src):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": False, "values": vals, "source": src,
            "thresholds": {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


L22 = flat(P["Q4 2022"])
m = re.search(r"Nights and Experiences Booked[ |]+73\.4M[ |]+88\.2 ?M[ |]+([\d.]+)M[ |]+([\d.]+)M Gross Booking Value[ |]+\$11\.3B[ |]+\$13\.5B[ |]+\$([\d.]+)B[ |]+\$([\d.]+)B", L22)
CHECK[P["Q4 2022"]].append(m.group(0))
n21, n22, b21, b22 = (float(x) for x in m.groups())
assert n21 == k21r["nights"][2] and abs(b21 * 1000 - k21r["gbv"][2]) < 50
ann = {}        # each year from the latest filing public on 2023-02-16 that reports it: nights (m), gross booking value (USD m), revenue, cost, operating income
for i, y in enumerate(range(2015, 2018)):
    ann[y] = (pl["nights"][i], pl["gbv"][i], pl["rev"][i], pl["cor"][i], pl["oi"][i])
ann[2018] = tuple(k20r[k][{"nights": 2, "gbv": 2}.get(k, 0)] for k in ("nights", "gbv", "rev", "cor", "oi"))
for i, y in enumerate(range(2019, 2022)):
    ann[y] = tuple(k21r[k][i] for k in ("nights", "gbv", "rev", "cor", "oi"))
prior21 = FY["2021 prior"]
ann22 = (n22, b22 * 1000, FY["2022"]["rev"], FY["2022"]["cor"], FY["2022"]["oi"])
assert abs(prior21["rev"] - ann[2021][2]) < 1 and abs(prior21["oi"] - ann[2021][4]) < 1
ann[2022] = ann22
yrs = range(2016, 2023)
gmar, omar = (lambda x: 1 - x[3] / x[2]), (lambda x: x[4] / x[2])
SRC = "AB1 (2015-2017), AB3 (2018), AB5 (2019-2021), AB7 (2022)"
rule_t = {
    "nights": rt({str(y): pct(ann[y - 1][0], ann[y][0]) for y in yrs}, 1, "%", SRC),
    "adr": rt({str(y): pct(ann[y - 1][1] / ann[y - 1][0], ann[y][1] / ann[y][0]) for y in yrs}, 1, "%", SRC),
    "revenue": rt({str(y): pct(ann[y - 1][2], ann[y][2]) for y in yrs}, 1, "%", SRC),
    "gross_margin": rt({str(y): round((gmar(ann[y]) - gmar(ann[y - 1])) * 10000, 1) for y in yrs}, 10, "bp", SRC),
    "op_margin": rt({str(y): round((omar(ann[y]) - omar(ann[y - 1])) * 10000, 1) for y in yrs}, 10, "bp", SRC)}

listing = {"first_trading_day": "2020-12-10", "exchange": "Nasdaq", "symbol": "ABNB", "source": "AB3", "published": d_k20,
           "quote": quote(k20, "Our Class A common stock has been listed on the Nasdaq Global Select Market under the symbol “ABNB” since December 10, 2020.")}
adds_nothing = [
    "S-1 of 2020-11-16 and its amendments (superseded by the prospectus of 2020-12-11)",
    "8-Ks of 2020-12-14 (the charter and by-laws after the offering), 2021-03-08 (0% convertible senior notes due 2026) and the quarterly letters of Q1 2021 to Q2 2022: "
    "quarters only, before the first positive year (Q3 2022's nights growth is the first print's comparison)",
    "the 10-Qs beyond their letters: each repeats the quarter (asserted for the fifteen quarters from Q1 2023 that have one: twelve 10-Qs)",
    "8-Ks on directors, officers and votes (2021-06-25, 2021-12-15, 2022-06-07, 2023-04-17, 2023-06-07, 2023-09-11, 2023-12-08, 2024-06-07, 2025-06-06, 2025-11-21, 2026-06-11)",
    "8-K of 2023-11-14 (a prospectus supplement for the resale of 877,062 shares)"]
adds_nothing[2] = f"the 10-Qs beyond their letters: each repeats the quarter (asserted for the {len(TENQ)} quarters from Q1 2023 that have one)"
sheet = {
    "_doc": "Dated fact sheet for ABNB (Airbnb, Inc.), generated by retro/generators/abnb/gen_abnb.py from the filings; every value carries its source and "
            "publication date. Rules and calls: retro/README.md, \"ABNB\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "ABNB", "company": "Airbnb, Inc.", "price_basis": "Yahoo's close as traded (no split or distribution of shares recorded)",
    "series_start": "2020-12-10", "listing": listing, "sources": SOURCES, "q4_losses": quarter_losses, "history_vintages": vint, "restatements": [], "prints": prints,
    "guide_words": [], "guides": [], "dividends": [], "no_dividend": no_dividend, "buyback_programs": buyback_programs, "events": [], "splits": [],
    "distributions": [], "company_names": [], "theme_reads": theme_reads, "notes": notes, "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "ABNB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_abnb.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
