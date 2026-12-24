#!/usr/bin/env python3
"""Append KHC's 2022-2026 facts to retro/facts/KHC.json from the filings (retro/README.md, "KHC 2022-2026").

The discipline of gen_khc.py and gen_khc_1821.py: each figure from its own row by label under an anchored heading, each quoted sentence
asserted in its own filing, every derived figure computed here, a verbatim checklist written. The sheet to 2021 is the input, and every
fact of it is asserted unchanged. Appended: twenty prints (Q4 2021 to Q3 2026), seven vintages (five 10-Ks and the two segment recasts of
2024-04-17 and 2026-10-07), the organic net sales guides in numbers (from the Q4 2022 release), the repurchase program, the move of the
listing to the New York Stock Exchange, the text notes and the theme readings. Run:

    python3 retro/tools/edgar.py index 1637459 <dir>
    python3 retro/tools/edgar.py fetch 1637459 <dir> --from 2015-04-01 --to 2026-12-31 \\
            --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A S-4 S-4/A 424B3 "NT 10-K" "NT 10-Q"
    python3 -I retro/generators/khc/gen_khc.py --filings <dir>
    python3 -I retro/generators/khc/gen_khc_1821.py --filings <dir>
    python3 -I retro/generators/khc/gen_khc_2226.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_khc_2226.json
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
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "KHC.json"), help="the sheet to 2021 (or this script's own output)")
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "KHC.json"))
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT, FIRST = "2026-12-18", "2022-01-01"
CIK = 1637459
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}

# ── the sheet to 2021: cut back to its own facts, so that a second run gives the same output ──
with open(A.sheet, encoding="utf-8") as fh:
    sheet = json.load(fh)
LISTS = ("history_vintages", "prints", "dividends", "theme_reads", "notes", "buyback_programs", "exchanges")
for k in LISTS:
    sheet[k] = [x for x in sheet.get(k, []) if x["published"] < FIRST]
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if v["published"] < FIRST}
sheet["adds_nothing"] = [x for x in sheet["adds_nothing"] if not x.startswith("2022-2026: ")]
BASE = json.loads(json.dumps(sheet))
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["adds_nothing"])) == (40, 20, 9, 17)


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


def broken(p, s):
    """A sentence that a page break may split (a line with the page number alone): both parts are asserted, on adjoining lines."""
    if norm(s) in norm(" ".join(lines(p))):
        return quote(p, s)
    i = next(i for i, x in enumerate(lines(p)) if re.fullmatch(r"\d+", x) and s in norm(lines(p)[i - 1] + " " + lines(p)[i + 1]))
    k = next(k for k in range(len(s) - 1, 0, -1) if lines(p)[i - 1].endswith(s[:k].strip()))
    CHECK.setdefault(p, []).extend([s[:k].strip(), s[k:].strip()])
    return s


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


bare = lambda x: re.sub(r"(\([a-z0-9]\))+$", "", x.split("|")[0].strip())   # a row's label without its footnote marks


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
        ("KHC41", "0001637459-22-000015", "EX-99.1__*", REL("Q4 and full-year 2021")),
        ("KHC42", "0001637459-22-000018", "10-K__*", "The Kraft Heinz Company FY2021 10-K"),
        ("KHC43", "0001637459-22-000056", "EX-99.1__*", REL("Q1 2022")),
        ("KHC44", "0001637459-22-000156", "EX-99.1__*", REL("Q2 2022")),
        ("KHC45", "0001637459-22-000186", "EX-99.1__*", REL("Q3 2022")),
        ("KHC46", "0001637459-23-000005", "EX-99.1__*", REL("Q4 and full-year 2022")),
        ("KHC47", "0001637459-23-000009", "10-K__*", "The Kraft Heinz Company FY2022 10-K"),
        ("KHC48", "0001637459-23-000045", "EX-99.1__*", REL("Q1 2023")),
        ("KHC49", "0001637459-23-000110", "EX-99.1__*", REL("Q2 2023")),
        ("KHC50", "0001193125-23-211537", "EX-99.1__*", "Kraft Heinz 8-K of 2023-08-14, exhibit 99.1: the next chief executive"),
        ("KHC51", "0001637459-23-000141", "EX-99.1__*", REL("Q3 2023")),
        ("KHC52", "0001193125-23-282971", "8-K__*", "Kraft Heinz 8-K of 2023-11-27, Item 8.01: share repurchase program"),
        ("KHC53", "0001637459-24-000013", "EX-99.1__*", REL("Q4 and full-year 2023")),
        ("KHC54", "0001637459-24-000018", "10-K__*", "The Kraft Heinz Company FY2023 10-K"),
        ("KHC55", "0001637459-24-000061", "EX-99.1__*", "Kraft Heinz 8-K of 2024-04-17, exhibit 99.1: 2021 to 2023 recast for the segments of 2024"),
        ("KHC56", "0001637459-24-000066", "EX-99.1__*", REL("Q1 2024")),
        ("KHC57", "0001637459-24-000125", "EX-99.1__*", REL("Q2 2024")),
        ("KHC58", "0001637459-24-000138", "EX-99.1__*", REL("Q3 2024")),
        ("KHC59", "0001637459-25-000006", "EX-99.1__*", REL("Q4 and full-year 2024")),
        ("KHC60", "0001637459-25-000011", "10-K__*", "The Kraft Heinz Company FY2024 10-K"),
        ("KHC61", "0001637459-25-000059", "EX-99.1__*", REL("Q1 2025")),
        ("KHC62", "0001637459-25-000149", "EX-99.1__*", REL("Q2 2025")),
        ("KHC63", "0000950142-25-002336", "EX-99.1__*", "Kraft Heinz 8-K of 2025-09-02, exhibit 99.1: plan to separate into two companies"),
        ("KHC64", "0001637459-25-000164", "EX-99.1__*", REL("Q3 2025")),
        ("KHC65", "0001193125-25-319938", "EX-99.1__*", "Kraft Heinz 8-K of 2025-12-16, exhibit 99.1: a new chief executive"),
        ("KHC66", "0001104659-26-005094", "8-K__*", "Kraft Heinz 8-K of 2026-01-20, Item 8.01: Berkshire Hathaway's shares registered for resale"),
        ("KHC67", "0001637459-26-000006", "EX-99.1__*", REL("Q4 and full-year 2025")),
        ("KHC68", "0001637459-26-000009", "10-K__*", "The Kraft Heinz Company FY2025 10-K"),
        ("KHC69", "0001637459-26-000020", "EX-99.1__*", REL("Q1 2026")),
        ("KHC70", "0001637459-26-000052", "EX-99.1__*", REL("Q2 2026")),
        ("KHC71", "0001637459-26-000057", "8-K__*", "Kraft Heinz 8-K of 2026-08-26, Item 3.01: the common stock moves to the New York Stock Exchange"),
        ("KHC72", "0001637459-26-000069", "EX-99.1__*", "Kraft Heinz 8-K of 2026-10-07, exhibit 99.1: 2023 to 2026 recast for the segments of 2026"),
        ("KHC73", "0001637459-26-000078", "EX-99.1__*", REL("Q3 2026"))):
    P[sid] = source(sid, acc, pat, title)
assert list(DATE.values()) == sorted(DATE.values())

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = BASE["prints"][0]["guide"]["none_given"]
KEEP_NUM = "the release guides organic net sales and Adjusted figures only: no GAAP earnings per share, no GAAP margin, no net sales as reported"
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
    """The 'Kraft Heinz' total of a net sales reconciliation: stated growth, currency, (acquisitions and divestitures, 53rd week,) organic, price, volume/mix."""
    v = row(p, "Kraft Heinz", at(p, YOY, at(p, sched)))
    assert len(v) in (5, 6, 7), (p, sched, v)
    return {"stated_pct": v[0], "fx_pp": v[1], "organic": v[-3], "price": v[-2], "volume": v[-1], "other_pp": round(sum(v[2:-3]), 1)}


def income(p, sched, col):
    """A statement of income's column COL and its year-ago column: a quarter (0) or a year (2)."""
    i = at(p, sched)
    f = lambda lab: row(p, lab, i, stop=i + 45)[col:col + 2]
    return {"ns": f("Net sales"), "gp": f("Gross profit"), "oi": f("Operating income/(loss)"), "pti": f("Income/(loss) before income taxes"),
            "tax": f("Provision for/(benefit from) income taxes"), "ni": f(NI), "sh": f("Diluted shares outstanding"),
            "eps": f("Diluted earnings/(loss) per share")}


loss_words = lambda e: "; in a quarter with a loss they leave out the dilutive awards" if e < 0 else ""
WORDS = {   # the outlook in words of the 2022 releases: shown, never a field
    "Q4 2021": "a low-single-digit percentage increase in 2022 Organic Net Sales(4)",
    "Q1 2022": "raising expectations for 2022 Organic Net Sales(2) to a mid-single-digit percentage increase",
    "Q2 2022": "raising expectations for 2022 Organic Net Sales(2) to a high-single-digit percentage increase",
    "Q3 2022": "reaffirms 2022 Organic Net Sales(2) growth of a high-single-digit percentage increase"}
# the year's organic net sales range and Adjusted EPS range (shown only) of each release from Q4 2022, with the sentences they come from
GUIDES = {
    "Q4 2022": ((4, 6), "2023 Organic Net Sales(1)(2) growth of 4 to 6 percent versus 2022", (2.67, 2.75), "is expected to be $2.67 to $2.75"),
    "Q1 2023": ((4, 6), "2023 Organic Net Sales(2) growth of 4 to 6 percent versus 2022", (2.83, 2.91), "in the range of $2.83 to $2.91"),
    "Q2 2023": ((4, 6), "Organic Net Sales(2) growth of 4 to 6 percent versus the prior year", (2.83, 2.91), "in the range of $2.83 to $2.91"),
    "Q3 2023": ((4, 4), "Organic Net Sales(2) growth of 4 to 6 percent versus the prior year, closer to the lower end of the range at approximately 4%",
                (2.91, 2.99), "in the range of $2.91 to $2.99"),
    "Q4 2023": ((0, 2), "Organic Net Sales(2) growth of 0 to 2 percent versus the prior year", (3.01, 3.07), "in the range of $3.01 to $3.07"),
    "Q1 2024": ((0, 2), "Organic Net Sales growth of 0 to 2 percent versus the prior year", (3.01, 3.07), "in the range of $3.01 to $3.07"),
    "Q2 2024": ((-2, 0), "Organic Net Sales(2) to be down 2 percent to flat versus the prior year", (3.01, 3.07), "in the range of $3.01 to $3.07"),
    "Q3 2024": ((-2, 0), "Organic Net Sales(2) to be at the low end of the previous guidance range of down 2 percent to flat versus the prior year",
                (3.01, 3.07), "in the range of $3.01 to $3.07"),
    "Q4 2024": ((-2.5, 0), "Organic Net Sales(1)(2) flat to down 2.5 percent versus the prior year", (2.63, 2.74), "in the range of $2.63 to $2.74"),
    "Q1 2025": ((-3.5, -1.5), "Organic Net Sales(1)(2) down 1.5 to down 3.5 percent versus the prior year", (2.51, 2.67), "in the range of $2.51 to $2.67"),
    "Q2 2025": ((-3.5, -1.5), "Organic Net Sales(1)(2) down 1.5 to down 3.5 percent versus the prior year", (2.51, 2.67), "in the range of $2.51 to $2.67"),
    "Q3 2025": ((-3.5, -3.0), "Organic Net Sales(1)(2) down 3.0 to down 3.5 percent versus the prior year", (2.50, 2.57), "in the range of $2.50 to $2.57"),
    "Q4 2025": ((-3.5, -1.5), "Organic Net Sales(1)(2) down 1.5 percent to down 3.5 percent versus the prior year", (1.98, 2.10), "in the range of $1.98 to $2.10"),
    "Q1 2026": ((-3.5, -1.5), "Organic Net Sales(1)(2) down 1.5 percent to down 3.5 percent versus the prior year", (1.98, 2.10), "in the range of $1.98 to $2.10"),
    "Q2 2026": ((-2.0, -0.5), "Organic Net Sales(1)(2) down 0.5 percent to down 2.0 percent versus the prior year", (2.03, 2.09), "in the range of $2.03 to $2.09"),
    "Q3 2026": ((-1.25, -0.5), "Organic Net Sales(1)(2) down 0.5 percent to down 1.25 percent versus the prior year", (2.07, 2.13), "in the range of $2.07 to $2.13")}
WEEKS = {"Q4 2022": "including a positive 7.1 percentage point impact from a 53rd week",
         "Q4 2023": "including a negative 6.1 percentage point impact from a 53rd week in the prior year period"}
REPORTS = (("Q4 2021", "KHC41"), ("Q1 2022", "KHC43"), ("Q2 2022", "KHC44"), ("Q3 2022", "KHC45"), ("Q4 2022", "KHC46"), ("Q1 2023", "KHC48"),
           ("Q2 2023", "KHC49"), ("Q3 2023", "KHC51"), ("Q4 2023", "KHC53"), ("Q1 2024", "KHC56"), ("Q2 2024", "KHC57"), ("Q3 2024", "KHC58"),
           ("Q4 2024", "KHC59"), ("Q1 2025", "KHC61"), ("Q2 2025", "KHC62"), ("Q3 2025", "KHC64"), ("Q4 2025", "KHC67"), ("Q1 2026", "KHC69"),
           ("Q2 2026", "KHC70"), ("Q3 2026", "KHC73"))
prints = {}
for q, sid in REPORTS:
    p, qn, fy = P[sid], int(q[1]), int(q[3:])
    s = income(p, "Schedule 1", 0)
    r = {"ns_m": s["ns"][0], "ns_prior_m": s["ns"][1], "gp_m": s["gp"][0], "gp_prior_m": s["gp"][1], "oi_m": s["oi"][0], "oi_prior_m": s["oi"][1],
         "ni_m": s["ni"][0], "eps_q": s["eps"][0], "eps_q_prior": s["eps"][1], "dil_sh_m": s["sh"][0], **growth(p, "Schedule 2")}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.01, (q, r)
    assert abs(pct(r["ns_prior_m"], r["ns_m"]) - r["stated_pct"]) < 0.101, (q, r)
    assert abs(r["stated_pct"] - r["fx_pp"] - r["other_pp"] - r["organic"]) < 0.16 and abs(r["price"] + r["volume"] - r["organic"]) < 0.11, (q, r)
    assert row(p, "Diluted EPS")[:2] == [r["eps_q"], r["eps_q_prior"]], q
    adj = row(p, "Adjusted EPS")
    pr = {"quarter": q, "fy": fy, "q": qn, "published": DATE[sid], "source": sid, "release": DATE[sid], "release_time": sheet["sources"][sid]["filed"],
          "raw": r, "eps_adjusted": adj[0], "eps_adjusted_prior": adj[1], **derived(r),
          "shares_note": "the quarter's average diluted shares, as the release prints them" + loss_words(r["eps_q"]),
          "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (the release date was not yet public)",
          "guide": {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP_NUM if q in GUIDES else KEEP}}
    if q in WORDS:
        pr["guide"]["words"] = quote(p, WORDS[q])
    if q in GUIDES:
        (lo, hi), txt, (alo, ahi), atxt = GUIDES[q]
        nums = [float(x) for x in re.findall(r"(?<![(\d])\d+(?:\.\d+)?(?![)\d])", re.sub(r"\(\d\)|versus.*?(?=,|$)|^20\d\d", "", txt))]
        assert {abs(lo), abs(hi)} - {0.0} <= set(nums) and (0 not in (lo, hi) or 0.0 in nums or "flat" in txt), (q, nums)
        assert ("down" in txt) == (lo < 0) and lo <= hi and f"${alo:.2f} to ${ahi:.2f}" in atxt, q
        pr["guide"].update(organic=[lo, hi], organic_quote=quote(p, txt), eps_adjusted=[alo, ahi], eps_adjusted_quote=quote(p, atxt))
    if q in WEEKS:
        pr["weeks_note"] = quote(p, WEEKS[q])
    prints[q] = pr

# ── the full years: one-off tests on each Q4 release, as in 2018-2021 (the AAPL FY2002 test and its mirror) ──
NAMES = {"Restructuring activities": "restructuring activities", "Deal costs": "deal costs", "Deal Costs": "deal costs", "Separation costs": "separation costs",
         "Unrealized losses/(gains) on commodity hedges": "unrealized losses and gains on commodity hedges", "Impairment losses": "impairment losses",
         "Certain non-ordinary course legal and regulatory matters": "legal and regulatory matters", "Losses/(gains) on sale of business": "sales of businesses",
         "Other losses/(gains) related to acquisitions and divestitures": "other deal items", "Nonmonetary currency devaluation": "nonmonetary currency devaluation",
         "Debt prepayment and extinguishment costs": "debt extinguishment costs", "Debt prepayment and extinguishment (benefit)/costs": "debt extinguishment costs",
         "Certain significant discrete income tax items": "discrete income tax items"}
RECUR = ("restructuring activities", "unrealized losses and gains on commodity hedges")


def year_test(p, sid, fy):
    """FY2021's reconciliation is per share, a column a year; from FY2022 each year has a table whose last column is per share."""
    if fy == 2021:
        i, first, last, pick = at(p, "Schedule 13"), "Diluted EPS", "Adjusted EPS", 0
        assert lines(p)[i + 2] == "For the Year Ended"
    else:
        i, first, last, pick = at(p, "Schedule 9"), "GAAP Results", "Adjusted Non-GAAP Results", -1
        assert lines(p)[i + 2] == "For the Year Ended" and lines(p)[i + 3].endswith(f", {fy}"), (fy, lines(p)[i:i + 4])
    e, adj, items = row(p, first, i)[pick], row(p, last, i)[pick], {}
    for x in lines(p)[at(p, next(y for y in lines(p)[i:] if y.startswith(first + " |")), i) + 1:]:
        if x.startswith(last + " |"):
            break
        if "|" in x:
            assert bare(x) in NAMES, (fy, x)
            items[NAMES[bare(x)]] = row(p, bare(x), i)[pick]
    assert abs(e + sum(items.values()) - adj) < 0.025, (fy, e, items, adj)
    ch, be = round(sum(v for v in items.values() if v > 0), 2), round(-sum(v for v in items.values() if v < 0), 2)
    core = round(e + ch - be, 2)
    dist = e <= 0 or e < core / 2 or e > 2 * round(e - be, 2)
    only = not any(items.get(k) for k in RECUR)     # to the cent, the published figure removes no recurring item in this year
    return {"fy": fy, "eps_gaap": e, "listed_charges_ps": ch, "listed_benefits_ps": be, "core_ps": core, "eps_company": adj, "items_ps": items,
            "distorted": dist, "company_figure_only_one_offs": only, "kept": not dist or only, "source": sid}


T = {fy: year_test(P[sid], sid, fy) for fy, sid in ((2021, "KHC41"), (2022, "KHC46"), (2023, "KHC53"), (2024, "KHC59"), (2025, "KHC67"))}
assert [(T[y]["distorted"], T[y]["kept"]) for y in T] == [(True, False), (False, True), (False, True), (True, False), (True, False)], T
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
RECUR_TXT = "also removes restructuring, which recurs, and commodity hedge marks"
_it = lambda y, k: abs(T[y]["items_ps"][k])
EXCL = {
    2021: f"distorted by one-off charges: GAAP {usd(T[2021]['eps_gaap'])} is under half of the {usd(T[2021]['core_ps'])} without the items the Q4 2021 release lists "
          f"(impairment losses ${_it(2021, 'impairment losses'):.2f} a share, debt extinguishment ${_it(2021, 'debt extinguishment costs'):.2f}); no figure without only the "
          f"one-offs is published (Adjusted EPS {usd(T[2021]['eps_company'])} {RECUR_TXT})",
    2024: f"distorted by a one-off benefit: of GAAP {usd(T[2024]['eps_gaap'])} the Q4 2024 release puts ${_it(2024, 'discrete income tax items'):.2f} a share down to discrete "
          f"income tax items, more than all the rest of the year, which holds impairment losses of ${_it(2024, 'impairment losses'):.2f}; no figure without only the one-offs "
          f"is published (Adjusted EPS {usd(T[2024]['eps_company'])} {RECUR_TXT})",
    2025: f"a loss per share, {usd(T[2025]['eps_gaap'])} GAAP, with impairment losses of ${_it(2025, 'impairment losses'):.2f} a share in the Q4 2025 release; no figure "
          f"without only the one-offs is published (Adjusted EPS {usd(T[2025]['eps_company'])} {RECUR_TXT})"}
SEG = {2021: ["United States", "International", "Canada"], 2022: ["North America", "International"], 2023: ["North America", "International"],
       2024: ["North America", "International Developed Markets", "Emerging Markets"], 2025: ["North America", "International Developed Markets", "Emerging Markets"]}


def groups(p, labels, total, start=0, organic=-3):
    """The year's net sales by segment and the organic growth stated beside them: the first reconciliation from START whose sales add to TOTAL."""
    ls = lines(p)
    for yy in range(start, len(ls)):
        if ls[yy] != YOY or not ls[yy + 1].startswith(labels[0] + " |"):
            continue
        head = [i for i in range(max(0, yy - 16), yy) if ls[i].startswith("Net Sales | Currency")][-1:]
        blk = [i for i in range(head[0] if head else yy, yy) if bare(ls[i]) == labels[0]][:1]
        if not blk:
            continue
        a = [row(p, g, blk[0], stop=yy)[0] for g in labels]
        if sum(a) == total:
            b = [row(p, g, yy, stop=yy + 8) for g in labels]
            return [[g, x, y[organic]] for g, x, y in zip(labels, a, b)], row(p, "Kraft Heinz", yy, stop=yy + 8)[organic]
    raise AssertionError((p, labels, total))


prev = BASE["history_vintages"][-1]
SH = prev["shares_note"]
SH25 = SH.replace("the loss year 2018's leaves out", "the loss years 2018's and 2025's leave out")
assert SH25 != SH
NORM, REVN = prev["normalization"], prev["revenue_note"]
for fy, sid in ((y, T[y]["source"]) for y in T):
    p, t = P[sid], T[fy]
    y = income(p, "Schedule 1", 2)
    g, org = groups(p, SEG[fy], y["ns"][0], at(p, "Schedule 3"))
    assert org == growth(p, "Schedule 3")["organic"] and y["eps"][0] == t["eps_gaap"]
    out = not t["kept"]
    a = {"fy": fy, "eps": None if out else t["eps_gaap"], "eps_gaap": t["eps_gaap"], "revenue_m": y["ns"][0], "net_income_m": y["ni"][0],
         "diluted_shares_m": y["sh"][0], "pretax_margin": round(y["pti"][0] / y["ns"][0] * 100, 2), "tax_rate": round(y["tax"][0] / y["pti"][0], 4),
         "one_off_test": t, "excluded": out, "sales_growth": org, "groups": g,
         "groups_basis": f"{fy} net sales by segment, organic growth as stated (Q4 {fy} release)", "revenue_note": REVN,
         "shares_note": SH25 if fy == 2025 else SH, "normalization": NORM,
         "note": f"FY{fy % 100} is out of the EPS history" if out else f"FY{fy % 100} {usd(t['eps_gaap'])} GAAP"}
    if out:
        a["excluded_note"] = EXCL[fy]
    prints[f"Q4 {fy}"]["fy_actual"] = a

# ── the vintages: from the FY2021 10-K Item 6 is reserved, so each supplies its statement of income's three years ──
KHC = "The Kraft Heinz Company"
SPAN = {2019: ("2018-12-30", "2019-12-28"), 2020: ("2019-12-29", "2020-12-26"), 2021: ("2020-12-27", "2021-12-25"), 2022: ("2021-12-26", "2022-12-31"),
        2023: ("2023-01-01", "2023-12-30"), 2024: ("2023-12-31", "2024-12-28"), 2025: ("2024-12-29", "2025-12-27")}
Q = list(prev["why_quotes"])
Q24 = ["We manufacture and market food and beverage products around the world through our eight consumer-driven product platforms"] + Q[1:]
TENK = {2021: "KHC42", 2022: "KHC47", 2023: "KHC54", 2024: "KHC60", 2025: "KHC68"}
vint = {}
eps_at = {int(y): e for y, e in prev["eps_gaap"].items()}
rev_at, sh_at = ({int(y): x for y, x in prev[k].items()} for k in ("revenue_usd_b", "diluted_shares_m"))
kept_at, excl_at = dict(prev["eps_normalized"]), dict(prev["eps_excluded"])


def statement(p):
    i = next(i for i, x in enumerate(lines(p)) if x == "Consolidated Statements of Income" and any(y.startswith("Net sales |") for y in lines(p)[i:i + 8]))
    ns, pti = row(p, "Net sales", i, 3), row(p, "Income/(loss) before income taxes", i, 3)
    return ns, pti, row(p, "Provision for/(benefit from) income taxes", i, 3), row(p, "Diluted earnings/(loss)", i, 3)


for fy, sid in TENK.items():
    p = P[sid]
    quote(p, "Item 6. [Reserved].")
    ns, pti, tax, e3 = statement(p)
    ys = [fy, fy - 1, fy - 2]
    dil = row(p, "Weighted average shares of common stock outstanding, including dilutive effect", n=3)
    for k, y in enumerate(ys):
        assert y == fy or (eps_at[y], rev_at[y], sh_at[y]) == (e3[k], round(ns[k] / 1000, 4), dil[k]), (fy, y, "a restated year needs its words")
        eps_at[y], rev_at[y], sh_at[y] = e3[k], round(ns[k] / 1000, 4), dil[k]
    if T[fy]["kept"]:
        kept_at[str(fy)] = e3[0]
    else:
        excl_at[str(fy)] = EXCL[fy]
    assert e3[0] == T[fy]["eps_gaap"]
    chk = max(int(y) for y in kept_at)         # the last year in the EPS history: display check only
    j = ys.index(chk)
    i_cf = next(i for i, x in enumerate(lines(p)) if bare(x) == "Net cash provided by/(used for) operating activities" and len(values(x)) == 3)
    fcf = round((row(p, "Net cash provided by/(used for) operating activities", i_cf, 3)[0] + row(p, "Capital expenditures", i_cf, 3)[0]) / 1000, 3)
    g, org = groups(p, SEG[fy], ns[0])
    assert g == prints[f"Q4 {fy}"]["fy_actual"]["groups"], (fy, g)
    ten = lambda d: {str(y): x for y, x in sorted((int(a), b) for a, b in d.items())}
    v = {"published": DATE[sid], "source": sid, "kind": f"FY{fy} 10-K", "fy_label": f"FY{fy % 100}",
         "periods": {str(y): {"issuer": KHC, "start": SPAN[y][0], "end": SPAN[y][1], "months": 12, "revenue_m": ns[k], "eps_diluted": e3[k]}
                     for k, y in enumerate(ys)},
         "eps_normalized": ten(kept_at), "eps_gaap": ten(eps_at), "eps_excluded": ten(excl_at),
         "one_off_tests": {**prev["one_off_tests"], str(fy): T[fy]},
         "revenue_usd_b": ten(rev_at), "diluted_shares_m": ten(sh_at),
         "prev_fy_pretax_margin": round(pti[j] / ns[j] * 100, 2), "check_year": chk, "tax_rate": round(tax[j] / pti[j], 4),
         "prev_fy_sales_growth": org, "fcf_b": fcf, "fcf_label": f"FY{fy % 100}", "groups": g,
         "groups_basis": f"{fy} net sales by segment, organic growth as stated (FY{fy} 10-K)", "revenue_note": REVN,
         "shares_note": SH25 if fy == 2025 else SH, "normalization": NORM, "words_from": f"FY{fy} 10-K ({sid})",
         "why_quotes": [quote(p, x) for x in (Q24 if fy >= 2024 else Q)]}
    vint[sid] = prev = v
    if fy == 2023:      # 2023 by the segments of 2024: a vintage of its own day, no consolidated figure changed
        r = P["KHC55"]
        gg, o2 = groups(r, SEG[2024], ns[0], organic=-1)
        assert o2 == org
        quote(r, "These changes had no impact on our condensed consolidated financial statements for any of the periods presented")
        vint["KHC55"] = {**json.loads(json.dumps(v)), "published": DATE["KHC55"], "source": "KHC55", "kind": "8-K of 2024-04-17, 2023 recast", "groups": gg,
                         "also_sources": [sid], "groups_basis": "2023 net sales by the segments of 2024, organic growth as stated (8-K of 2024-04-17)"}
    if fy == 2025:      # 2025 by the segments of 2026
        r, gg = P["KHC72"], []
        i = at(r, "2025 Compared to 2024 | 2024 Compared to 2023")
        for lab in ("North America", "Europe and Pacific Developed Markets", "Emerging Markets"):
            h = at(r, lab, i)
            n4, o4 = row(r, "Net sales", h, 4, stop=h + 2), row(r, "Organic Net Sales", h, 4, stop=h + 3)
            gg.append([lab, n4[0], pct(o4[1], o4[0])])
        assert sum(x[1] for x in gg) == ns[0] and gg[0][1:] == g[0][1:]     # North America is unchanged, and its derived growth is the stated one
        quote(r, "These changes had no impact on our condensed consolidated financial statements for any of the periods presented")
        vint["KHC72"] = {**json.loads(json.dumps(v)), "published": DATE["KHC72"], "source": "KHC72", "kind": "8-K of 2026-10-07, 2025 recast", "groups": gg,
                         "also_sources": [sid], "groups_basis": "2025 net sales by the segments of 2026, organic growth from the stated organic net sales "
                                                                "(8-K of 2026-10-07)"}
sheet["history_vintages"] += sorted(vint.values(), key=lambda v: v["published"])
sheet["prints"] += list(prints.values())

# ── the dividend unchanged, the repurchase program, the exchange ─────────────
for f in glob.glob(os.path.join(SP, "ten[kq]", "*-2[2-6]-*", "10-[KQ]__*.rows.txt")):     # every rate a report of 2022-2026 states is $0.40 a quarter
    rates = set(re.findall(r"declared a cash dividend of \$(\d\.\d+) per share", " ".join(lines(f))))
    assert rates <= {"0.40"}, (f, rates)
sheet["buyback_programs"].append(
    {"published": DATE["KHC52"], "source": "KHC52", "text": "a repurchase program of up to $3 billion through December 26, 2026",
     "quote": quote(P["KHC52"], "authorizing the Company to repurchase up to $3 billion of the Company’s outstanding shares of common stock through December 26, 2026")})
sheet["exchanges"].append(
    {"published": DATE["KHC71"], "source": "KHC71", "effective": "2026-09-14", "short": "NYSE", "name": "New York Stock Exchange",
     "quote": quote(P["KHC71"], "trading will begin on the NYSE at market open on September 14, 2026")})


def note(sid, kind, text, q, **kw):
    sheet["notes"].append({"published": DATE[sid], "source": sid, "kind": kind, "text": text, "quote": quote(P[sid], q), **kw})


note("KHC41", "sale", "the sale of the natural cheese business closed in November 2021",
     "In November 2021, the Company closed a transaction with an affiliate of Groupe Lactalis that included the sale of certain assets in the Company’s global "
     "cheese businesses", replaces="KHC38")
note("KHC42", "sale", "the sale of the natural cheese business closed on 2021-11-29", "The Cheese Transaction closed on November 29, 2021")
note("KHC50", "chief_executive", "Carlos Abrams-Rivera is named to follow Miguel Patricio as chief executive from January 1, 2024",
     "has appointed Carlos Abrams-Rivera as Chief Executive Officer and a member of the Board, effective January 1, 2024")
note("KHC62", "strategic_review", "the company is evaluating potential strategic transactions",
     "Kraft Heinz has been evaluating potential strategic transactions to unlock long-term shareholder value")
note("KHC63", "separation", "a plan of 2025-09-02 to separate the company into two listed companies through a tax-free spin-off",
     "approved a plan to separate the Company into two independent, publicly traded companies through a tax-free spin-off", replaces="KHC62")
note("KHC65", "chief_executive", "Steve Cahillane is named chief executive from January 1, 2026, in place of Carlos Abrams-Rivera",
     "it has named Steve Cahillane as Chief Executive Officer of the Company, effective January 1, 2026")
note("KHC66", "resale", "the shares held by Berkshire Hathaway, up to 325,442,152, are registered for a potential resale",
     "solely to register the potential resale by the Selling Stockholder of up to an aggregate of 325,442,152 shares")
note("KHC68", "separation", "work on the separation into two listed companies is paused",
     "On February 11, 2026, we announced that the Board has decided to pause work related to the Separation.")
quote(P["KHC67"], "it is prudent to pause work related to the separation")
note("KHC71", "listing", "the common stock's listing is to move from Nasdaq to the New York Stock Exchange, where trading begins on September 14, 2026",
     "transfer the listing to the New York Stock Exchange (the “NYSE”)", until="2026-09-14")

# ── the theme readings ───────────────────────────────────────────────────────
RISK, EFFECT = (BASE["theme_reads"][-1][k] for k in ("risk_quote", "effect_quote"))
ABSENT = {"STREAMING": "streaming", "EV": "electric vehicle", "CRYPTO": "cryptocurrency"}
WL = "changing consumption patterns, such as those potentially associated with weight-loss drugs"
WL2 = "If we do not offer products that appeal to consumers, our sales and market share will decrease"
for fy, sid in TENK.items():
    p, doc, t = P[sid], f"FY{fy} 10-K", " ".join(lines(P[sid])).lower()
    out = "out of scope: a food and beverage manufacturer, and "
    add = lambda theme, reading, **kw: sheet["theme_reads"].append({"theme": theme, "published": DATE[sid], "source": sid, "doc": doc, "reading": reading, **kw})
    assert not re.search(r"streaming|electric vehicle|cryptocurr|bitcoin|cyclical|glp-1|generative", t), doc
    hits = [x for x in lines(p) if re.search(r"\bcloud\b", x, re.I)]
    assert hits and all("hosted cloud computing" in x.lower() for x in hits), (doc, hits)
    add("CLOUD", out + f"the {doc} names cloud computing only in its notes on accounting")
    for th in ABSENT:
        add(th, out + f"the {doc} contains no word '{ABSENT[th]}'")
    assert "climate change" in t and "greenhouse gas emissions" in t
    add("ENERGY_TRANSITION", f"out of scope: the company holds no reserves and no refinery, and the {doc} names climate change as a risk to raw materials, energy "
                             "and compliance costs")
    ai = [x for x in lines(p) if "artificial intelligence" in x.lower()]
    assert len(ai) == (1 if fy < 2023 else 2) and all(re.search("hiring process|interpreting consumer preferences|cybersecurity", x) for x in ai), (doc, ai)
    add("GENAI", out + (f"the {doc} names artificial intelligence only in its hiring process" if fy < 2023 else
                        f"the {doc} names artificial intelligence as a tool for reading consumer preferences and as a cybersecurity risk, not as a substitute for food"))
    if "weight-loss" in t:
        add("GLP1", "on the watch list in the 10-K's own words", risk_quote=quote(p, WL), effect_quote=quote(p, WL2))
    else:
        assert not re.search(r"weight loss|appetite|obesity drug", t), doc
        add("GLP1", f"off the watch list: the {doc} names no weight-loss drug")
    add("ECOMMERCE", "on the watch list in the 10-K's own words", risk_quote=quote(p, RISK), effect_quote=broken(p, EFFECT))
assert [r["published"] for r in sheet["theme_reads"] if r["theme"] == "GLP1" and r.get("risk_quote")] == [DATE["KHC60"], DATE["KHC68"]]
for f in glob.glob(os.path.join(SP, "tenq", "*-2[2-6]-*", "10-Q__*.rows.txt")):
    assert not re.search(r"glp-1|weight.loss|generative", " ".join(lines(f)), re.I), f

sheet["adds_nothing"] += ["2022-2026: " + x for x in (
    "8-Ks on conference presentations with long-term targets, not a guide for the year in force (2022-02-22, 2022-09-07, 2023-02-21, 2024-02-21; that of "
    "2022-09-07 affirms the 2022 outlook)",
    "8-Ks on debt, tender offers, redemptions and credit agreements (2022-07-08, 2023-05-10, 2023-07-21, 2024-03-01, 2024-09-27, 2025-02-25, 2025-07-08, "
    "2026-05-07, 2026-05-12, 2026-05-21, 2026-06-08)",
    "8-Ks on directors, officers other than the chief executive, votes and by-laws (2022-01-21 to 2026-12-15)",
    "8-K of 2023-06-20 (a fact sheet for investors)",
    "8-K of 2026-11-12 (the investor day: milestones to 2029 and 'initial contours' for 2027, organic net sales 'relatively flat'; the 2027 guide itself is to come with "
    "the Q4 2026 release)",
    "the 10-Qs beyond their releases: the dividend rate repeated, small acquisitions and sales, impairments the releases state")]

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
ck = os.path.join(SP, "checklist_khc_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints; {ck}: "
      f"{sum(len(set(v)) for v in CHECK.values())} strings")
for fy, t in T.items():
    print(fy, {k: t[k] for k in ("eps_gaap", "listed_charges_ps", "listed_benefits_ps", "core_ps", "eps_company", "distorted", "kept")})
