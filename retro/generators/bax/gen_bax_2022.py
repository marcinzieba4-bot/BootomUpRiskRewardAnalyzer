#!/usr/bin/env python3
"""Extend retro/facts/BAX.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is unchanged.

Same discipline as gen_bax_2018.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing;
the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Downloads (outside the repo):

    python3 retro/tools/edgar.py index 10456 <dir>
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A "NT 10-K" "NT 10-Q"

    python3 -I retro/generators/bax/gen_bax_2022.py <dir> [--check]    # -> retro/facts/BAX.json, <dir>/checklist_bax_2022.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_bax_2022.json

The script loads the sheet on disk, drops everything published after 2021-12-31 and requires the rest to be the sheet of gen_bax_2018.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "BAX 2022-2026".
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
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, CIK = "2021-12-31", "2026-12-18", 10456
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BAX")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
OUT = os.path.join(REPO, "retro", "facts", "BAX.json")
BASE_SHA = "f43a174ae6e9ecbf024235bc917373efeffd2c9fe8a42ef7a8edeeffa8dc365a"      # the 2008-2021 sheet of gen_bax_2018.py, without its _doc
NEW = ("sold",)                                            # the list this range adds to the sheet


# ── the 2008-2021 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    for k in NEW:
        b.pop(k, None)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "distributions", "separation", "notices"):
        b[k] = [x for x in b[k] if x["published"] <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, ("the 2008-2021 facts differ from gen_bax_2018.py's sheet", digest(BASE))


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat + "*.rows.txt"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:200])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    return 0.0 if t in ("—", "–", "") else (-float(t[1:]) if t.startswith("(") else float(t)) + 0.0


NUMCELL = re.compile(r"\(?\$?\s*\(?[\d,]*\.?\d+\s*\)?|\$?\s*—")
PCTCELL = re.compile(r"\(?\d+\)?%\)?|—%")


def row(p, label, start=0, want=None, least=2):
    """The first row at or after line `start` whose first cell matches `label` and whose amounts pass `want`: (amounts, whole percentages,
    the row's text, its line). Footnote marks and N/M cells are dropped."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cs = [c.strip() for c in lines[k].split("|")]
        if len(cs) > 1 and re.fullmatch(label, cs[0]):
            amt = [num(c) for c in cs[1:] if NUMCELL.fullmatch(c)]
            pc = [num(c) for c in cs[1:] if PCTCELL.fullmatch(c)]
            if len(amt) >= least and (not want or want(amt)):
                CHECK.setdefault(p, []).append(lines[k].strip())
                return amt, pc, re.sub(r"\s+", " ", lines[k].strip()), k
    raise AssertionError((p, label, start))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert START < day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Baxter International Inc. {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
pub_of = lambda sid: (SOURCES.get(sid) or BASE["sources"][sid])["published"]
GONE = BASE["distributions"][0]["name"]
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
YEARS = (2021, 2022, 2023, 2024, 2025)
TK = {2021: "0001628280-22-003432", 2022: "0001628280-23-002864", 2023: "0001628280-24-003932", 2024: "0001628280-25-007201", 2025: "0001628280-26-007733"}
SID = {y: f"BX{y - 1909}" for y in YEARS}                  # BX112-BX116
D = {}
for y in YEARS:
    D[y] = path(TK[y], "10-K__")
    src(SID[y], TK[y], f"FY{y} 10-K", f"history vintage fiscal {y}: net sales, cost, shares, EPS from continuing operations, sales by business, cash flows, dividend" +
        {2023: "; fiscal 2021 and 2022 without BioPharma Solutions", 2024: "; fiscal 2022 and 2023 without Kidney Care"}.get(y, ""))
REL = {"Q4 FY21": "0001628280-22-002932", "Q1 FY22": "0001628280-22-010921", "Q2 FY22": "0001628280-22-019638", "Q3 FY22": "0001628280-22-027148",
       "Q4 FY22": "0001628280-23-002862", "Q1 FY23": "0001628280-23-013356", "Q2 FY23": "0001628280-23-025823", "Q3 FY23": "0001628280-23-036194",
       "Q4 FY23": "0001628280-24-003784", "Q1 FY24": "0001628280-24-019783", "Q2 FY24": "0001628280-24-034963", "Q3 FY24": "0001628280-24-046501",
       "Q4 FY24": "0001628280-25-006558", "Q1 FY25": "0001628280-25-021320", "Q2 FY25": "0001628280-25-036835", "Q3 FY25": "0001628280-25-047311",
       "Q4 FY25": "0001628280-26-007474", "Q1 FY26": "0001628280-26-028582", "Q2 FY26": "0001628280-26-050795", "Q3 FY26": "0000010456-26-000004"}
QS, RS, RP = list(REL), {}, {}
for i, (q, acc) in enumerate(REL.items(), 117):            # BX117-BX136
    RP[q] = path(acc, "EX-99")
    RS[q] = src(f"BX{i}", acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99.1", f"{q} print: net sales, cost, growth excluding currency, diluted EPS; the guides it gives" +
                ("; the quarterly dividend rate (Item 8.01)" if q == "Q4 FY25" else ""))
TQ = {"Q1 FY22": "0001628280-22-010922", "Q2 FY22": "0001628280-22-019640", "Q3 FY22": "0001628280-22-027149", "Q1 FY23": "0001628280-23-013357",
      "Q2 FY23": "0001628280-23-025825", "Q3 FY23": "0001628280-23-036195", "Q1 FY24": "0001628280-24-019786", "Q2 FY24": "0001628280-24-034965",
      "Q3 FY24": "0001628280-24-047221", "Q1 FY25": "0001628280-25-022727", "Q2 FY25": "0001628280-25-037877", "Q3 FY25": "0001628280-25-048897",
      "Q1 FY26": "0001628280-26-028962", "Q2 FY26": "0001628280-26-051118", "Q3 FY26": "0001628280-26-068278"}
QP = {q: path(acc, "10-Q__") for q, acc in TQ.items()}
src("BX137", TQ["Q2 FY22"], "10-Q of Q2 FY22", "the quarterly dividend rate")
src("BX138", TQ["Q2 FY25"], "10-Q of Q2 FY25", "the hold on the Novum IQ large volume pump")
EIGHT = {"BX139": ("0001628280-23-000551", "8-K (Items 5.02 and 7.01): plan to spin off the kidney businesses, exhibit 99.1", "the plan and the review of BioPharma Solutions"),
         "BX140": ("0001193125-23-138972", "8-K (Items 1.01, 5.02, 7.01): agreement to sell BioPharma Solutions, exhibit 99.1", "the agreement and its price"),
         "BX141": ("0001628280-23-033402", "8-K (Items 2.01 and 7.01): BioPharma Solutions sold", "completion and price"),
         "BX142": ("0001628280-24-008346", "8-K (Item 7.01): a sale of Kidney Care considered", "the talks"),
         "BX143": ("0001193125-24-199409", "8-K (Items 1.01, 5.02, 7.01): agreement to sell Kidney Care, exhibit 99.1", "the agreement and its price"),
         "BX144": ("0001628280-24-041545", "8-K (Item 7.01): the North Cove plant after a hurricane, exhibit 99.1", "the plant's closure"),
         "BX145": ("0001628280-25-003388", "8-K (Items 2.01 and 5.02): Kidney Care sold", "completion"),
         "BX146": ("0001628280-25-004275", "8-K/A (Items 7.01 and 9.01): Kidney Care sold, price and pro forma statements", "the price; the pro forma statements are not used"),
         "BX147": ("0001628280-26-048158", "8-K (Item 7.01): fiscal 2025 recast for two segments, exhibit 99.1", "fiscal 2025 net sales by division")}
for sid, (acc, title, why) in EIGHT.items():
    src(sid, acc, title, why)
E8 = lambda sid, pat="8-K": path(EIGHT[sid][0], pat)
BPS, KIDNEY = "BioPharma Solutions", "Kidney Care"

# ── the 10-Ks' three-year statements of income ───────────────────────────────────────────────────────────────────────────────
IS = {}


def statement(p, years):
    """Net sales, cost, pre-tax income, tax, income from continuing operations and diluted EPS and shares of the three-year statement."""
    c, _, _, kc = row(p, "Cost of sales", 0, lambda a: len(a) == 3)
    s, _, _, ks = row(p, "Net sales", kc - 1)
    assert ks == kc - 1, p
    pt = row(p, r"Income (\(loss\) )?(from continuing operations )?before income taxes", kc)[0]
    tx = row(p, r"Income tax (\(benefit\) expense|expense \(benefit\)|expense)", kc)[0]
    inc = row(p, r"(Income \(loss\) from continuing operations|Net income( \(loss\))?)", kc)[0]
    e = row(p, "Diluted", kc)[0]                           # the first: continuing operations, where the statement splits them
    sh = row(p, "Diluted", kc, lambda a: a[0] > 250)[0]
    return {y: {"sales": s[k], "cost": c[k], "sh": sh[k], "pretax": pt[k], "tax": tx[k], "inc": inc[k], "eps": e[k]} for k, y in enumerate(years)}


for y in YEARS:
    IS[y] = statement(D[y], [y - k for k in range(3)])
b20 = BASE["history_vintages"][-1]
assert all((IS[2021][y]["eps"], round(IS[2021][y]["sales"] / 1000, 4)) == (b20["eps_reported"][str(y)], b20["revenue_usd_b"][str(y)]) for y in (2019, 2020))
assert all(IS[2022][y] == IS[2021][y] for y in (2020, 2021)) and all(IS[2025][y] == IS[2024][y] for y in (2023, 2024))
EPS = {(v, y): IS[v][y]["eps"] for v in IS for y in IS[v]}
assert (EPS[2021, 2021], EPS[2023, 2021], EPS[2022, 2022], EPS[2023, 2022], EPS[2024, 2022]) == (2.53, 2.01, -4.83, -5.29, -6.18)
assert (EPS[2023, 2023], EPS[2024, 2023], EPS[2024, 2024], EPS[2025, 2025]) == (-0.15, 0.36, -0.64, -1.75)

# ── the one-off tests (the AAPL FY2002 test and its mirror), on each year's own Q4 release and on each restatement, amortization kept in ──


def special(q, y, second=False):
    """The year's table of special items: (reported, amortization, adjusted), after tax, from continuing operations, $M, and the three per share."""
    p = RP[q]
    ks = [k for k, l in enumerate(text(p)[1]) if re.search(rf"results for the (year|twelve months) ended December 31, {y} included special items", l)]
    k = ks[0]
    head = next(l for l in text(p)[1][k:] if l.startswith("Gross Margin |")).split(" | ")
    cont = any("Continuing Operations" in h for h in head)
    j = next(i for i, h in enumerate(h.strip() for h in head) if (h in ("Income (Loss) From Continuing Operations", "Income From Continuing Operations") if cont else h in ("Net Income", "Net Income (Loss)"))) + 1
    e = next(i for i, h in enumerate(h.strip() for h in head) if h.startswith("Diluted Earnings Per Share")) + 1
    out = []
    for lab in ("Reported", r"Intangible asset amortization\d?", "Adjusted"):
        m = next(l for l in text(p)[1][k:] if re.fullmatch(lab, l.split("|")[0].strip()))
        CHECK.setdefault(p, []).append(m.strip())
        c = [x.strip() for x in m.split("|")]
        out.append((num(c[j]), num(c[e])))
    return out


T1 = {}
for q, y in (("Q4 FY21", 2021), ("Q4 FY22", 2022), ("Q4 FY23", 2023), ("Q4 FY24", 2024), ("Q4 FY24", 2023), ("Q4 FY25", 2025)):
    (r_, re_), (a_, ae), (j_, je) = special(q, y)
    T1[q, y] = {"inc": r_, "eps": re_, "amort": a_, "adj": j_, "adj_eps": je, "one": j_ - a_ - r_}
ONE = {k: v["one"] for k, v in T1.items()}
t = T1["Q4 FY21", 2021]
assert t["eps"] == 2.53 and 0 < t["one"] < t["inc"] / 2      # FY2021 stays: about $318M of one-offs after tax against $1,295M of income
assert T1["Q4 FY22", 2022]["inc"] == -2421 and T1["Q4 FY23", 2023]["inc"] == -69 and T1["Q4 FY24", 2024]["inc"] == -326 and T1["Q4 FY25", 2025]["inc"] == -900
t = T1["Q4 FY24", 2023]                                      # FY2023 restated to a profit without Kidney Care: the test again
assert (t["inc"], t["amort"], t["adj"], t["one"]) == (181, 447, 863, 235) and t["one"] > t["inc"] and t["eps"] == EPS[2024, 2023] == 0.36
LOSS = "FY{} excluded as a loss with no usable figure: {} a share holds {}, and the company's {} without special items also leaves out the amortization of intangible assets ({})"
GW22 = "$2.8 billion of goodwill impairments"
ex22 = lambda e, sid: LOSS.format(22, usd(e), GW22, "$3.50" if e == -4.83 else "adjusted figure", sid)
EX = {   # the vintage's year: the reasons for each year out
    2022: {2022: ex22(-4.83, SID[2022])},
    2023: {2022: ex22(-5.29, SID[2023]), 2023: LOSS.format(23, "$(0.15)", "$407 million after tax of business optimization charges and $201 million of long-lived asset impairments", "$2.60", SID[2023])},
    2024: {2022: ex22(-6.18, SID[2024]),
           2023: f"FY23 excluded as distorted: without Kidney Care its listed one-off charges, $235 million after tax ({RS['Q4 FY24']}), exceed its $181 million of income from continuing operations "
                 f"($0.36 a share), and no filing prints the year excluding only them ({SID[2024]})",
           2024: LOSS.format(24, "$(0.64)", "a goodwill impairment of $425 million", "$1.89", SID[2024])}}
EX[2025] = {2022: EX[2024][2022], 2023: EX[2024][2023].replace(SID[2024], SID[2025]), 2024: LOSS.format(24, "$(0.64)", "a goodwill impairment of $425 million", "$1.89", SID[2025]),
            2025: LOSS.format(25, "$(1.75)", "a goodwill impairment of $485 million and $513 million of tax items", "$2.27", SID[2025])}
for q, y, labs in (("Q4 FY23", 2023, {"Business optimization items1": 407, "Long-lived asset impairments5": 201}), ("Q4 FY24", 2024, {"Goodwill impairments7": 425}),
                   ("Q4 FY25", 2025, {"Goodwill impairments10": 485, "Tax matters14": 513})):
    p = RP[q]
    k = next(i for i, l in enumerate(text(p)[1]) if re.search(rf"results for the (year|twelve months) ended December 31, {y} included special items", l))
    for lab, v in labs.items():
        assert v in row(p, lab, k)[0], (q, lab)
assert [T1[q, y]["adj_eps"] for q, y in (("Q4 FY22", 2022), ("Q4 FY23", 2023), ("Q4 FY24", 2024), ("Q4 FY25", 2025))] == [3.50, 2.60, 1.89, 2.27]
EX13, EX16 = b20["eps_excluded"]["2013"], b20["eps_excluded"]["2016"]

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
AD = r"ADJUSTED DILUTED EPS.*"
MON = {m[:3].lower(): m for m in ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")}
line = lambda p, name, k=0, want=None: row(p, rf"{re.escape(name).replace('and', '(?:and|&)')} ?[\d¹²³⁴⁵⁶⁷⁸]{{0,2}}", k, want)
UNITS21 = ["Renal Care", "Medication Delivery", "Pharmaceuticals", "Clinical Nutrition", "Advanced Surgery", "Acute Therapies", BPS, "Patient Support Systems", "Front Line Care", "Surgical Solutions", "Other"]
UNITS23 = ["Infusion Therapies and Technologies", "Advanced Surgery", "Care and Connectivity Solutions", "Front Line Care", "Injectables and Anesthesia", "Drug Compounding", "Chronic Therapies", "Acute Therapies", "Other"]
UNITS24 = ["Infusion Therapies & Technologies", "Advanced Surgery", "Care and Connectivity Solutions", "Front Line Care", "Injectables and Anesthesia", "Drug Compounding", "Other"]
UNITS = {2021: UNITS21, 2022: UNITS21, 2023: UNITS23, 2024: UNITS24, 2025: UNITS24}
WORDS = {   # the quarter's own largest items, each asserted in its release
    "Q4 FY21": ("with 19 days of Hillrom and the costs of buying it", "19 days of contribution from Hillrom"),
    "Q3 FY22": ("with $3.0 billion of goodwill and intangible asset impairments before tax in it, most of it on Hillrom", "This includes special items totaling $3.4 billion after tax."),
    "Q2 FY23": ("without BioPharma Solutions; special items of $476 million after tax are in it", "These results include special items totaling $476 million after tax"),
    "Q2 FY24": ("with a goodwill impairment of the Chronic Therapies business in it", "the impact of a goodwill impairment charge for the Chronic Therapies business within the company’s Kidney Care segment"),
    "Q3 FY24": ("without Kidney Care, now a discontinued operation", "the Kidney Care business is now reported in discontinued operations"),
    "Q4 FY24": ("with a goodwill impairment of the Front Line Care business in it", "the impact of a Front Line Care goodwill impairment charge"),
    "Q4 FY25": ("with a goodwill impairment of $485 million and a tax valuation allowance of $330 million in it",
                "which includes a goodwill impairment charge of $485 million related to the Front Line Care reporting unit and a valuation allowance on the realizability of U.S. deferred tax assets of $330 million"),
    "Q3 FY26": ("with a gain of $195 million after tax on notes bought back in it", "Gain on debt extinguishment7 |")}
OPER = "operational: excluding currency, sales to the buyer of Kidney Care under the supply agreement and the exit from intravenous solutions in China"
ORG = "organic: excluding currency, sales to the buyer of Kidney Care under the supply agreement, and purchases and sales of businesses"
basis_of = lambda q: OPER if q in ("Q1 FY25", "Q2 FY25", "Q3 FY25", "Q4 FY25") else ORG if q[5:] == "26" else None
quote(RP["Q1 FY25"], "Operational sales growth is a non-GAAP measure that excludes the impact of the Kidney Care MSA not reflected in its reportable segments, reflects the exit of IV solutions in China")
quote(RP["Q1 FY26"], "Organic sales growth is a non-GAAP measure that excludes the impact of the Kidney Care MSA not reflected in reportable segments, impacts associated with business acquisitions or divestitures, and is calculated on a constant currency basis")


def derive(p):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    a, b = r["eps_q_prior"], r["eps_q"]
    g = None if a is None or b is None or a == 0 else pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # against a loss: over its absolute value (the CAT rule)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"], bio_pct=None, bio_cc_pct=None,
             gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=b, eps_q_prior=a, eps_pct=g, diluted_shares_m=r["dil_sh_m"])


def groups_of(p, names, total, col=0, start=0):
    """Net sales by business: the columns `col` and `col` + 1 of each named row, adding to net sales."""
    out = []
    for nm in names:
        v = line(p, nm, start, lambda a: len(a) >= col + 2 and (nm != "Other" or a[col] < 500))[0]
        out.append([nm, round(v[col] / 1000, 4), pct1(v[col + 1], v[col]) if v[col + 1] > 0 else None])
    assert abs(sum(g[1] for g in out) - total / 1000) < 0.0015, (p, out, total)
    return out


PRINTS = []
for q, acc in REL.items():
    p, sid, qn, fy = RP[q], RS[q], int(q[1]), 2000 + int(q[5:])
    day, when = pub(acc)
    assert "before the open" in when, (q, when)
    m = re.search(r"DEERFIELD, Ill\., ([A-Za-z]+)\.? (\d{1,2}), (\d{4})", text(p)[0])
    call = re.search(r"(\d:\d\d [ap]\.m\.) (C[SD]T)", text(p)[0])
    released = f"{MON[m.group(1)[:3].lower()]} {m.group(2)}, {m.group(3)}"
    assert dt.datetime.strptime(released, "%B %d, %Y").date().isoformat() == day, (q, released, day)
    s, _, rs, k = row(p, "NET SALES")
    c, _, rc, _ = row(p, "COST OF SALES", k)
    rep, _, rrep, _ = row(p, "Diluted", k, lambda a: a[0] < 20)                # the first: continuing operations, where the release splits them
    sh, _, rsh, _ = row(p, "Diluted", k, lambda a: a[0] > 250)
    e, _, reps, ke = row(p, AD, k)
    split = "from continuing operations" in text(p)[1][ke].lower()
    tb, tpc, rtot, _ = row(p, r"Total (Baxter|- Continuing Operations)", k, lambda a: a[:2] == s[:2])
    assert ke < k + 55 and len(tpc) >= 2 and abs(tpc[0] - pct1(s[1], s[0])) <= 0.55, (q, tb, s, tpc)
    head = " ".join(text(p)[1][ke:])
    assert ("@ Operational Sales Growth" in head, "@ Organic Sales Growth" in head) == (basis_of(q) == OPER, basis_of(q) == ORG), q
    assert re.search(r"(?i)intangible asset amortization", text(p)[0]), q       # the company's figure still leaves amortization out
    note = "diluted EPS from continuing operations as reported" + (f", {WORDS[q][0]}" if q in WORDS else "") + ("; the year-ago quarter was a loss" if rep[1] < 0 else "")
    if q in WORDS:
        quote(p, WORDS[q][1])
    if basis_of(q):
        note += f"; the growth at constant rates is {basis_of(q)}"
    note += f"; the release's adjusted ${e[0]:.2f} also leaves out the amortization of intangible assets"
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released} before the open (webcast {call.group(1)} {call.group(2)})",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "cc_pct": tpc[1], "bio_m": None, "bio_prior_m": None, "bio_cc_pct": None,
                  "eps_q": rep[0], "eps_q_prior": rep[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0], "adj_eps": e[0], "adj_eps_prior": e[1]},
          "rows": [rs, rc, rtot, rrep, reps, rsh], "next_print": f"{nxt(q)} print", "note": note}
    if qn == 4:
        s2, _, r2, k2 = row(p, "NET SALES", k + 1, lambda a: a[0] > 9000)
        c2, _, r3, _ = row(p, "COST OF SALES", k2)
        pt, _, rpt, _ = row(p, r"(INCOME|LOSS|INCOME \(LOSS\)) (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", k2)
        tx, _, rtx, _ = row(p, r"INCOME TAX (\(BENEFIT\) )?EXPENSE( \(BENEFIT\))?", k2)
        g2, _, rg2, _ = row(p, "Diluted", k2, lambda a: a[0] < 20)
        d2, _, rd2, _ = row(p, "Diluted", k2, lambda a: a[0] > 250)
        e2, _, re2, k3 = row(p, AD, k2)
        assert k3 < k2 + 55, q
        x = IS[fy][fy]
        assert (s2[0], c2[0], d2[0], pt[0], tx[0], g2[0]) == (x["sales"], x["cost"], x["sh"], x["pretax"], x["tax"], x["eps"]), (q, "the release and the 10-K differ")
        a = {"fy": fy, "fy_label": F(fy), "eps_normalized": g2[0], "revenue_usd_b": round(s2[0] / 1000, 4), "diluted_shares_m": d2[0],
             "gross_margin": margin(c2[0], s2[0]), "pretax_margin": round(pt[0] / s2[0] * 100, 2),
             "pretax_margin_note": f"{F(fy)} pre-tax income{'' if pt[0] > 0 else ' (a loss)'} from continuing operations on net sales, as reported (one-off items in)",
             "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{F(fy)} income tax expense on pre-tax income",
             "sales_growth": pct1(s2[1], s2[0]), "cc_growth": tpc[3],
             "groups": groups_of(p, UNITS[fy], s2[0], 2, ke),
             "groups_basis": f"FY{fy} net sales by business", "without": GONE, "rows": [r2, r3, rpt, rtx, rd2, re2, rg2]}
        if g2[0] > 0:
            a["normalization_note"] = f"{F(fy)} ${g2[0]:.2f} from continuing operations as reported in the {q} release, because its adjusted ${e2[0]:.2f} also leaves out amortization"
        else:
            a["excluded"] = EX[fy][fy].replace(SID[fy], sid)
            a["normalization_note"] = a["excluded"]
        if q == "Q4 FY24":                                 # the year before without Kidney Care, on the release's own basis; its EPS fails the one-off test
            assert s2[1] == IS[2024][2023]["sales"] and g2[1] == 0.36
            a["restates"] = {"2023": {"revenue_usd_b": round(s2[1] / 1000, 4), "note": f"FY23 net sales without Kidney Care, as the {q} release restates them ({sid}); its restated $0.36 a share stays out, "
                                      f"because the release lists $235 million of one-off charges after tax against $181 million of income"}}
        assert abs(tpc[2] - pct1(s2[1], s2[0])) <= 0.55, q
        pr["fy_actual"] = a
    derive(pr)
    PRINTS.append(pr)
# every 10-Q agrees with its release on net sales, cost and EPS
for pr in PRINTS:
    if pr["q"] < 4:
        p, r = QP[pr["quarter"]], pr["raw"]
        s, _, _, k = row(p, "Net sales")
        c, e = row(p, "Cost of sales", k)[0], row(p, "Diluted", k, lambda a: a[0] < 20)[0]
        assert (s[:2], c[:2], e[:2]) == ([r["rev_m"], r["rev_prior_m"]], [r["cost_m"], r["cost_prior_m"]], [r["eps_reported"], r["eps_reported_prior"]]), (pr["quarter"], s, c, e, r)
# each year-ago column is that quarter's own release, except where a business has become a discontinued operation
ALLP, DIFF = BASE["prints"] + PRINTS, {}
for i, p in enumerate(ALLP):
    if p in PRINTS:
        r, o = p["raw"], ALLP[i - 4]["raw"]
        d = [k for k, a, b in (("sales", "rev_prior_m", "rev_m"), ("cost", "cost_prior_m", "cost_m"), ("eps", "eps_reported_prior", "eps_reported")) if r[a] != o[b]]
        if d:
            DIFF[p["quarter"]] = d
ALL3 = ["sales", "cost", "eps"]
assert DIFF == {q: ALL3 for q in ("Q2 FY23", "Q3 FY23", "Q4 FY23", "Q1 FY24", "Q3 FY24", "Q4 FY24", "Q1 FY25", "Q2 FY25")}, DIFF

# ── the guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
SPL = "GAAP diluted EPS, the year's special items in"
CCQ = lambda a, b: f"The company expects sales growth of {a} on a reported basis, {b} on a constant currency basis"
G = {   # release: (year, GAAP EPS range and its row, the adjusted range and its sentence, the year's sales range excluding currency and its sentence, the next quarter's)
    "Q4 FY21": (2022, (2.91, 3.01), "Earnings per Diluted Share - U.S. GAAP | $0.46 - $0.49 | $2.91 - $3.01",
                (4.25, 4.35), "adjusted earnings, before special items, of $4.25 to $4.35 per diluted share",
                (26, 27), "Baxter expects sales growth of 24% to 25% on a reported basis, 26% to 27% on a constant currency basis and approximately 4% on an operational basis.",
                (27, 28), "The company expects sales growth of 24% to 25% on a reported basis, 27% to 28% on a constant currency basis and low single digit revenue growth on an operational basis."),
    "Q1 FY22": (2022, (2.35, 2.43), "Earnings per Diluted Share - U.S. GAAP | $0.48 - $0.51 | $2.35 - $2.43",
                (4.12, 4.20), "adjusted earnings, before special items, of $4.12 to $4.20 per diluted share",
                (25, 26), "The company expects sales growth of 23% to 24% on a reported basis, 25% to 26% on a constant currency basis and approximately 3% on an operational basis.",
                (29, 30), "The company expects sales growth of approximately 26% on a reported basis, 29% to 30% on a constant currency basis and approximately 4% on an operational basis."),
    "Q2 FY22": (2022, (1.82, 1.92), "Earnings per Diluted Share - U.S. GAAP | $0.46 - $0.50 | $1.82 - $1.92",
                (3.60, 3.70), "adjusted earnings, before special items, of $3.60 to $3.70 per diluted share", None, None, None, None),
    "Q3 FY22": (2022, None, None,
                (3.53, 3.60), "adjusted earnings, before special items, of $3.53 to $3.60 per diluted share",
                (23, 23), "The company expects sales growth of 17% to 18% on a reported basis, approximately 23% on a constant currency basis and low single digits on an operational basis.", None, None),
    "Q4 FY22": (2023, (1.43, 1.63), "Earnings per Diluted Share - U.S. GAAP | $0.14 - $0.18 | $1.43 - $1.63",
                (2.75, 2.95), "adjusted earnings, before special items, of $2.75 to $2.95 per diluted share",
                (0, 1), "Baxter expects sales growth of 1% to 2% on a reported basis and flat to 1% on a constant currency basis.",
                (-1, -1), "The company expects sales to decline approximately 3% on a reported basis and 1% on a constant currency basis."),
    "Q1 FY23": (2023, (1.16, 1.31), "Earnings per Diluted Share - U.S. GAAP | $0.18 - $0.20 | $1.16 - $1.31",
                (2.85, 3.00), "adjusted earnings, before special items, of $2.85 to $3.00 per diluted share",
                (1, 1), "company expects sales growth of 1% to 2% on a reported basis and approximately 1% on a constant currency basis.",
                (2, 3), "The company expects sales growth of approximately 1% to 2% on a reported basis and 2% to 3% on a constant currency basis."),
    "Q2 FY23": (2023, None, None,
                (2.54, 2.62), "adjusted earnings from continuing operations of $2.54 to $2.62 per diluted share",
                (2, 2), "Baxter expects full-year 2023 sales growth from continuing operations of 1% to 2% on a reported basis and approximately 2% on a constant currency basis.",
                (1, 1), "The company expects third-quarter sales growth from continuing operations of approximately 2% on a reported basis and 1% on a constant currency basis."),
    "Q3 FY23": (2023, None, None,
                (2.57, 2.60), "The company expects adjusted earnings from continuing operations, before special items, of $2.57 to $2.60 per share.",
                (2, 2), "The company expects sales growth from continuing operations of 1% to 2% on a reported basis and approximately 2% on a constant currency basis.",
                (1, 1), "Baxter expects sales growth from continuing operations of 1% to 2% on a reported basis and approximately 1% on a constant currency basis."),
    "Q4 FY23": (2024, None, None,
                (2.85, 2.95), "The company expects adjusted earnings, before special items, of $2.85 to $2.95 per diluted share.",
                (2, 2), "Baxter expects sales growth of approximately 2% on both a reported and constant currency basis.",
                (1, 2), "The company expects sales growth of approximately 1% on a reported basis and 1% to 2% on a constant currency basis."),
    "Q1 FY24": (2024, None, None,
                (2.88, 2.98), "The company expects adjusted earnings, before special items, of $2.88 to $2.98 per diluted share.",
                (2, 3), "Baxter now expects sales growth of approximately 2% on a reported basis and 2% to 3% on a constant currency basis.",
                (2, 3), "The company expects sales growth of approximately 1% on a reported basis and 2% to 3% on a constant currency basis."),
    "Q2 FY24": (2024, None, None,
                (2.93, 3.01), "The company expects adjusted earnings, before special items, of $2.93 to $3.01 per diluted share.",
                (3, 3), "Baxter now expects sales growth of approximately 3% on both a reported and constant currency basis.",
                (4, 5), "The company expects sales growth of 3% to 4% on a reported basis and 4% to 5% on a constant currency basis."),
    "Q3 FY24": (2024, None, None,
                (2.90, 2.94), "The company expects total company adjusted earnings, before special items, of $2.90 to $2.94 per diluted share.",
                (2, 2), "Baxter now expects total company sales growth of 1% to 2% on a reported basis and approximately 2% on a constant currency basis.", None, None),
    "Q4 FY24": (2025, None, None,
                (2.45, 2.55), "expects adjusted earnings from continuing operations, before special items, of $2.45 to $2.55 per diluted share.",
                (4, 5), "Baxter expects sales growth of 4% to 5%.",
                (4, 4), "The company expects sales growth from continuing operations of 3% to 4% on a reported basis and approximately 4% on an operational basis."),
    "Q1 FY25": (2025, None, None,
                (2.47, 2.55), "The company now expects adjusted earnings from continuing operations, before special items, of $2.47 to $2.55 per diluted share",
                (4, 5), "On an operational basis, Baxter expects sales growth of 4% to 5%.",
                (1, 2), "The company expects sales growth from continuing operations of 4% to 5% on a reported basis and 1% to 2% on an operational basis."),
    "Q2 FY25": (2025, None, None,
                (2.42, 2.52), "The company now expects adjusted earnings from continuing operations, before special items, of $2.42 to $2.52 per diluted share.",
                (3, 4), "On an operational basis, Baxter expects sales growth of 3% to 4%.",
                (3, 4), "The company expects sales growth from continuing operations of 6% to 7% on a reported basis and 3% to 4% on an operational basis."),
    "Q3 FY25": (2025, None, None,
                (2.35, 2.40), "The company now expects adjusted earnings from continuing operations, before special items, of $2.35 to $2.40 per diluted share.",
                (1, 2), "On an operational basis, Baxter now expects sales growth of 1% to 2%.",
                (-2, -2), "The company expects sales growth from continuing operations of approximately 2% on a reported basis and a decline of approximately 2% on an operational basis."),
    "Q4 FY25": (2026, None, None, (1.85, 2.05), "Adjusted earnings from continuing operations per diluted share: $1.85 to $2.05",
                (0, 0), "Organic sales growth from continuing operations: approximately flat", None, None),
    "Q1 FY26": (2026, None, None, (1.85, 2.05), "Adjusted diluted EPS | $1.85 - $2.05",
                (0, 0), "Organic sales growth from continuing operations: approximately flat", None, None),
    "Q2 FY26": (2026, None, None, (1.95, 2.15), "Adjusted diluted EPS | $1.95 - $2.15",
                (2, 3), "Organic sales growth from continuing operations: 2% to 3% (previously approximately flat)", None, None),
    "Q3 FY26": (2026, None, None, (2.05, 2.15), "Adjusted diluted EPS | $2.05 - $2.15",
                (3, 4), "Organic sales growth from continuing operations: 3% to 4% (previously 2% to 3%)", None, None)}
ADJONLY = "the release gives only a range without special items and amortization, and no GAAP range"
RECQ = {q: "Baxter has not provided reconciliations of forward-looking adjusted EPS guidance to " + ("GAAP EPS guidance" if q == "Q2 FY23" else "forward-looking GAAP EPS guidance") for q in QS[6:]}
RECQ["Q3 FY24"] = "forward-looking adjusted EPS guidance to forward-looking GAAP EPS guidance for the fourth quarter and full year 2024 because the company is unable to predict with reasonable certainty the impact"
UNUSED = {"Q3 FY22": ("the release's GAAP range is a loss, $(4.52) to $(4.45), with goodwill and intangible asset impairments of about $5.98 a share in it, and a guided loss has no P/E",
                      "Baxter now expects U.S. GAAP earnings (loss) of ($4.52) to ($4.45) per diluted share"),
          "Q2 FY23": (ADJONLY + ", so the range of April 2023, with BioPharma Solutions in it, no longer stands", RECQ["Q2 FY23"])}
UNUSED.update({q: (ADJONLY, RECQ[q]) for q in QS[7:]})
quote(RP["Q3 FY22"], "Estimated goodwill and intangible asset impairments | $0.00 | $5.98")
NOQ = "the release gives no sales range for the next quarter"
QUNUSED = {   # no sales range excluding currency for the next quarter in numbers: the company's words
    "Q2 FY22": ("the release gives the growth excluding currency of the next quarter and of the year in words only ('mid-20s')",
                "The company expects high-teens sales growth on a reported basis, mid-20s sales growth on a constant currency basis and low single-digit sales growth on an operational basis."),
    "Q3 FY22": ("the release gives the next quarter's growth excluding currency in words only ('mid-teens')",
                "The company expects sales growth of mid-to-high single digits on a reported basis, mid-teens on a constant currency basis and approximately flat on an operational basis."),
    "Q3 FY24": ("the release gives the next quarter's growth excluding currency in words only ('decline low single digits')",
                "The company expects sales to decline low single digits on both a reported basis and constant currency basis.")}
QUNUSED.update({q: (NOQ, G[q][6]) for q in QS[16:]})
quote(RP["Q4 FY24"], "On an operational basis,4 Baxter expects sales growth of 4% to 5%.")
GUIDES = []
for q in QS:
    fy, er, eq, ar, aq, yr, yq, qr, qq = G[q]
    p = RP[q]
    g = {"fy": fy, "published": pub_of(RS[q]), "source": RS[q], "doc": f"{q} release"}
    if er:
        g.update(eps_guide=list(er), eps_guide_note=SPL, eps_quote=quote(p, eq))
        assert all(f"${x:.2f}" in eq for x in er), q
        am = row(p, "Estimated intangible asset amortization", 0)[0][-1]       # the range itself against the one-off test
        assert 0 < sum(ar) / 2 - am - sum(er) / 2 < sum(er) / 2, (q, am)
    else:
        g["eps_unused"], g["eps_quote"] = UNUSED[q][0], quote(p, UNUSED[q][1])
        if q != "Q3 FY22":
            assert not re.search(r"U\.S\. GAAP earnings (\(loss\) )?of|per Diluted Share - U\.S\. GAAP", text(p)[0]), q
    g.update(eps_guide_amort=list(ar), eps_amort_quote=quote(p, aq))
    assert all(f"${x:.2f}" in aq for x in ar), q
    if yr:
        g.update(rev_guide_cc=list(yr), rev_quote=quote(p, yq))
        assert all(re.search(rf"\b{abs(x)}%", yq) if x else re.search(r"\bflat\b", yq) for x in yr), q
    if qr:
        g.update(q_guide_cc=list(qr), q_period=nxt(q), q_quote=quote(p, qq))
        assert all(re.search(rf"\b{abs(x)}%", qq) for x in qr) and (min(qr) >= 0 or "decline" in qq), q
    else:
        g["q_unused"], g["q_quote"] = QUNUSED[q][0], quote(p, QUNUSED[q][1])
    if q[5:] in ("25", "26") or q == "Q4 FY24":
        g["basis_note"] = ORG if fy == 2026 else OPER
    GUIDES.append(g)
for q in QS[16:]:                                          # from the Q4 FY25 release on, no quarter is guided
    assert not re.search(r"(?i)for (the )?(first|second|third|fourth)[- ]quarter 202\d: ", text(RP[q])[0]), q

# ── notices: company statements that change no field; 'deal' stays in its latest stage, the others until the next 10-K ───────
N = lambda sid, topic, txt, p, s: {"published": pub_of(sid), "source": sid, "topic": topic, "text": txt, "quote": quote(p, s)}
NOTICES = [
    N(RS["Q4 FY21"], "deal", "Hillrom, bought on 2021-12-13, is in the prints from that day and in the guides", RP["Q4 FY21"],
      "Fourth quarter and full year 2021 results reflect 19 days of contribution from Hillrom Holdings, Inc. (Hillrom) subsequent to Baxter’s acquisition of the company on Dec. 13, 2021."),
    N("BX139", "deal", "Baxter plans to separate its kidney businesses and reviews the BioPharma Solutions business; both are in every figure and guide here", E8("BX139", "EX-99.1"),
      "Planning to spin off the Renal Care and Acute Therapies global business units into an independent, publicly traded company in the next 12-18 months"),
    N("BX140", "deal", "An agreement of 2023-05-08 to sell the BioPharma Solutions business", E8("BX140", "EX-99.1"),
      "Baxter will receive $4.25 billion in cash, subject to certain closing adjustments, with net after-tax proceeds currently estimated to be approximately $3.4 billion."),
    N("BX141", "deal", "The BioPharma Solutions business was sold for cash on 2023-09-29", E8("BX141"), "for an aggregate purchase price of $4.25 billion in cash, subject to certain adjustments"),
    N("BX142", "deal", "Baxter considers a sale of its Kidney Care business in place of the planned spin-off", E8("BX142"),
      "No final decision on the separation structure has been made and Baxter continues to make progress on the previously announced proposed spinoff of the Kidney Care business."),
    N("BX143", "deal", "An agreement of 2024-08-12 to sell the Kidney Care business for $3.8 billion", E8("BX143", "EX-99.1"),
      "The transaction is expected to close in late 2024 or early 2025, subject to receipt of customary regulatory approvals and satisfaction of other closing conditions."),
    N("BX144", "hurricane", "The release of 2024-09-29 on the plant that makes intravenous solutions in North Carolina, after a hurricane", E8("BX144", "EX-99.1"),
      "Baxter’s North Cove site was affected by flooding due to the storm and is currently closed for production."),
    N("BX145", "deal", "The Kidney Care business was sold for cash on 2025-01-31", E8("BX145"), "completed the previously announced sale of all issued and outstanding equity interests of Vantive Health LLC"),
    N("BX146", "deal", "The Kidney Care business was sold for cash on 2025-01-31", E8("BX146"),
      "the Company received approximately $3.71 billion in cash with the net after tax proceeds currently estimated to be approximately $3.4 billion"),
    N("BX138", "pump", "The Q2 FY25 10-Q on the Novum IQ large volume infusion pump", QP["Q2 FY25"],
      "we elected to temporarily stop distributing Novum LVP in the U.S. and Canada, except in the case of medical necessity")]
# businesses sold for cash: no Yahoo factor and no distribution; an anchor year whose EPS still holds one says so from the filing that reports the sale
SOLD = [{"published": pub_of("BX141"), "source": "BX141", "effective": "2023-09-29", "name": BPS}, {"published": pub_of("BX145"), "source": "BX145", "effective": "2025-01-31", "name": KIDNEY}]

# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────
W0 = ("Baxter International Inc., through its subsidiaries, provides a broad portfolio of essential healthcare products, including acute and chronic dialysis therapies; sterile intravenous (IV) solutions; "
      "infusion systems and devices; parenteral nutrition therapies; inhaled anesthetics; generic injectable pharmaceuticals; surgical hemostat and sealant products, advanced surgical equipment; smart bed "
      "systems; patient monitoring and diagnostic technologies; and respiratory health devices.")
WHY = {2021: W0, 2022: W0, 2023: W0, 2024: W0.replace("acute and chronic dialysis therapies; ", "")}
WHY[2025] = WHY[2024].replace("through its", "through our").replace("sealant products,", "sealant products;")
RISK = {y: "If reimbursement or other payment for our current or future products is reduced or modified in the United States or in foreign countries" for y in YEARS}
RISK[2025] = RISK[2024].replace("United States", "U.S.")
BUY = {2021: ("in 2021 we repurchased 7.3 million shares through cash repurchases", "7.3 million shares repurchased in 2021"),
       2022: ("in 2022 we repurchased 0.5 million shares through cash repurchases", "0.5 million shares repurchased in 2022"),
       2023: ("We did not repurchase any shares under this authority in 2023", "no shares repurchased in 2023"),
       2024: ("We did not repurchase any shares under this authority in 2024", "no shares repurchased in 2024"),
       2025: ("We did not repurchase any shares under this authority in 2025", "no shares repurchased in 2025")}
DIVV = {y: (v, f"Our Board of Directors declared a quarterly dividend of ${v} per share in November of {y}") for y, v in ((2021, "0.28"), (2022, "0.29"), (2023, "0.29"), (2024, "0.17"), (2025, "0.01"))}
CLOUDQ = {2021: "The continuing evolution of technology we use, including cloud-based computing, and reliance on third parties creates additional opportunities",
          2022: "The continuing evolution of technology we use, including cloud-based computing and data hosting, and reliance on third parties creates additional opportunities",
          2023: "The continuing evolution of technology we use, including cloud-based computing and data hosting as well as artificial intelligence",
          2024: "The continuing evolution of technology we use, including cloud-based computing and data hosting as well as AI",
          2025: "The continuing evolution of technology we use, including cloud-based computing, open-source software, data hosting, AI"}
CLIMQ = {y: "Climate change, or legal, regulatory or market measures to address climate change, could adversely affect our business, results of operations" for y in YEARS}
CLIMQ[2025] = "The effects of climate change, including legal, regulatory, or market measures related to climate change and other sustainability topics, could adversely affect our business"
CAPQ = {2021: "and capital expenditures of $743 million", 2022: "and capital expenditures of $679 million", 2023: "In 2023, cash used for investing activities from continuing operations included capital expenditures of $692 million",
        2024: "In 2024, cash used for investing activities from continuing operations included capital expenditures of $446 million", 2025: "In 2025, cash used in investing activities from continuing operations included capital expenditures of $513 million"}
AIQ = {2023: "utilize and generate data analytics and potentially artificial intelligence", 2024: "Incorporating artificial intelligence, machine learning and other emerging technologies into our products, services and operations",
       2025: "We are exposed to risks associated with incorporating AI, machine learning and other emerging technologies into our products, services and operations."}
AINOTE = {2021: "it does not name artificial intelligence", 2022: "it does not name artificial intelligence", 2023: "it names artificial intelligence only as something its own products and systems may use",
          2024: "it names artificial intelligence only as something its own products and operations use", 2025: "it names artificial intelligence only as something its own products and operations use"}
KIDNEYQ = "new developments such as pharmaceuticals that reduce the progression of chronic kidney disease into ESRD or reduce its incidence (including through weight loss), as well as innovations in technology and care delivery models, could materially adversely affect the demand for and future pricing and sale of our products and services"
LINE_ = ("Dialysis products and therapies, intravenous solutions, infusion systems, parenteral nutrition, injectable drugs, inhaled anesthetics, surgical products, smart beds, patient monitoring and respiratory devices")
LINE = {y: LINE_ if y < 2024 else LINE_.replace("Dialysis products and therapies, intravenous", "Intravenous") for y in YEARS}
THEMES = lambda y: {
    "CLOUD": f"the FY{y} 10-K names cloud-based computing as a risk to the security of its data, not as a rival to its products",
    "ECOMMERCE": "it has no word on electronic commerce", "STREAMING": "none on streaming",
    "ENERGY_TRANSITION": "it names climate change only as a risk to its own operations and costs", "EV": "it does not name electric vehicles", "CRYPTO": "nor cryptocurrency",
    "GENAI": AINOTE[y]}
E = {int(y): (e, b20["eps_sources"][y]) for y, e in b20["eps_normalized"].items()}
rev, rep, shs = ({int(y): x for y, x in b20[k].items()} for k in ("revenue_usd_b", "eps_reported", "diluted_shares_m"))
shs_pub = {int(y): d for y, d in b20["shares_published"].items()}
VINT = []
for fy in YEARS:
    yrs = range(fy - 9, fy + 1)
    for y, x in IS[fy].items():
        rep[y], rev[y], shs[y], shs_pub[y] = x["eps"], round(x["sales"] / 1000, 4), x["sh"], pub_of(SID[fy])
        E[y] = (x["eps"], SID[fy])
    out = {y: t for y, t in {2013: EX13, 2016: EX16, **EX.get(fy, {})}.items() if y in yrs}
    use = [y for y in yrs if y not in out]
    assert all(E[y][0] > 0 for y in use) and use[-1] == 2021, (fy, use)
    cur, prev, p = IS[fy][fy], IS[fy][fy - 1], D[fy]
    if fy == 2025:                                         # its 10-K prints the other sales in a table by country: the release's table instead, which agrees with it
        groups = next(x for x in PRINTS if x["quarter"] == "Q4 FY25")["fy_actual"]["groups"]
        for nm, v, _ in groups[:-1]:
            assert round(line(p, nm, 0, lambda a: len(a) >= 2 and a[0] > 1000)[0][0] / 1000, 4) == v, nm
        row(p, "Other", 0, lambda a: a[:6] == [246, 135, 381, 34, 33, 67])
    else:
        names = UNITS[fy]
        k0 = 0
        if fy >= 2023:
            row(p, r"Other1?", 0, lambda a: len(a) == 9 and a[2] == groups_of(RP[f"Q4 FY{fy % 100}"], ["Other"], next(x for x in PRINTS if x["quarter"] == f"Q4 FY{fy % 100}")["fy_actual"]["groups"][-1][1] * 1000, 2,
                next(j for j, l in enumerate(text(RP[f"Q4 FY{fy % 100}"])[1]) if l.startswith("Sales by Operating Segment")))[0][1] * 1000)
            groups = next(x for x in PRINTS if x["quarter"] == f"Q4 FY{fy % 100}")["fy_actual"]["groups"]
            for nm, v, _ in groups[:-1]:
                assert round(line(p, nm, 0, lambda a: len(a) >= 2 and a[0] > 700)[0][0] / 1000, 4) == v, nm
        else:
            groups = groups_of(p, names, cur["sales"], 0, k0)
            assert groups == next(x for x in PRINTS if x["quarter"] == f"Q4 FY{fy % 100}")["fy_actual"]["groups"], fy
    tb, tpc, _, _ = row(p, "Total net sales", 0, lambda a: a[:2] == [cur["sales"], prev["sales"]])
    assert abs(tpc[0] - pct1(prev["sales"], cur["sales"])) <= 0.55 and len(tpc) in (2, 4), (fy, tb, tpc)
    cc = tpc[1] if len(tpc) == 2 else tpc[2]
    assert cc == next(x for x in PRINTS if x["quarter"] == f"Q4 FY{fy % 100}")["fy_actual"]["cc_growth"], fy
    for s in (WHY[fy], RISK[fy], BUY[fy][0], DIVV[fy][1], CLOUDQ[fy], CLIMQ[fy], CAPQ[fy]) + ((AIQ[fy],) if fy in AIQ else ()):
        quote(p, s)
    low_ = text(p)[0].lower()
    assert "cyclical" not in low_ and not re.search(r"\be-?commerce|electronic commerce|online (sales|retail|channel)|streaming|oil and gas|fossil|\bcoal\b|electric vehicle|crypto|bitcoin|blockchain", low_), fy
    assert ("artificial intelligence" in low_) == (fy >= 2023) and not re.search(r"glp-?1|semaglutide|obesity", low_) and ("weight loss" in low_) == (fy == 2023), fy
    ocf = row(p, r"Cash flows from (\(used in\) )?operations – continuing operations", 0, lambda a: len(a) == 3)[0][0]
    cap = float(re.search(r"\$(\d+) million", CAPQ[fy]).group(1))
    assert cap == -row(p, "Capital expenditures", 0, lambda a: len(a) == 3 and a[0] < 0)[0][0] or fy == 2023 or fy == 2024, fy
    txt = "diluted EPS from continuing operations. As reported: " + ", ".join(f"{F(y)} ${E[y][0]:.2f} ({E[y][1]})" for y in use)
    txt += f"; from 2014 the company's adjusted figure also leaves out the amortization of intangible assets, so it is not used. Every year is without {GONE}, as the 10-Ks give them"
    if fy == 2023:
        txt += f". FY21 and FY22 are without {BPS}, as the FY2023 10-K restates them (FY21 $2.01 for $2.53); FY20 and earlier hold it"
    if fy >= 2024:
        txt += f". FY22 and later are without {KIDNEY}, as the FY2024 10-K restates them; FY21 holds {KIDNEY} but not {BPS}, FY20 and earlier hold both"
    if yrs[0] <= 2018:
        txt += (". The FY2019 10-K restates FY15 to FY18 for misstated foreign exchange gains and other items" + (
            "; FY14 and earlier are as last reported" if yrs[0] <= 2014 else ""))
    txt += "".join(f". {t}" for t in out.values()) + ". As reported in every year: " + ", ".join(f"{F(y)} {usd(rep[y])}" for y in yrs)
    ids = {SID[z] for z in YEARS if z <= fy} | {E[y][1] for y in use} | {x for t in out.values() for x in re.findall(r"BX\d+", t)}
    ids = {x for x in ids if x in txt or x == SID[fy]}
    v = {
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(ids, key=lambda s: int(s[2:])),
        "company": "Baxter International Inc.", "exchange": "NYSE", "business_line": LINE[fy],
        "eps_normalized": {str(y): E[y][0] for y in use}, "eps_reported": {str(y): rep[y] for y in yrs},
        "eps_published": {str(y): pub_of(E[y][1]) for y in use}, "eps_sources": {str(y): E[y][1] for y in use},
        "revenue_usd_b": {str(y): rev[y] for y in yrs},
        "diluted_shares_m": {str(y): shs[y] for y in yrs}, "shares_published": {str(y): shs_pub[y] for y in yrs},
        "normalization": txt,
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of sales, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income{'' if cur['pretax'] > 0 else ' (a loss)'} before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} income tax expense on income before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": cc,
        "prev_fy_cc_note": f"{F(fy)} net sales growth {'on the operational basis' if fy == 2025 else 'at constant currency rates'}, as the 10-K prints it ({SID[fy]})",
        "dividend_annual": round(float(DIVV[fy][0]) * 4, 4), "dividend_note": f"four times the quarterly rate: '{DIVV[fy][1]}' ({SID[fy]})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUY[fy][1], "groups": groups, "groups_basis": f"FY{fy} net sales by business" + (", Hillrom's three lines from 2021-12-13" if fy in (2021, 2022) else ""),
        "why": f"'{WHY[fy].rstrip('.')}' ({SID[fy]}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None, "theme_notes": THEMES(fy), "eps_excluded": {str(y): t for y, t in out.items()}, "without": GONE,
        "anchor_without": [] if fy < 2023 else [BPS]}      # businesses sold later that the EPS of the last usable year (fiscal 2021) already leaves out
    if fy == 2023:
        v["glp1_acknowledged"] = {"doc": "FY2023 10-K", "quote": quote(p, KIDNEYQ)}
    else:
        v["glp1_note"] = f"the FY{fy} 10-K names no such drug" + (" and no fall in demand from weight loss" if fy < 2023 else ", and the dialysis business is a discontinued operation in it")
    VINT.append(v)
assert "weight loss" not in text(D[2022])[0]

# ── dividends declared between 10-Ks: the first filing that states each rate ─────────────────────────────────────────────────
D29 = "Cash dividends declared per share for the three and six months ended June 30, 2022 were $0.29 and $0.57."
D01 = "Effective February 11, 2026, the Company's Board of Directors declared a quarterly cash dividend of $0.01 per share of common stock."
DIVS = [{"published": pub_of("BX137"), "source": "BX137", "quarterly": 0.29, "quote": quote(QP["Q2 FY22"], D29), "note": "the quarterly rate, as the 10-Q states it"},
        {"published": pub_of(RS["Q4 FY25"]), "source": RS["Q4 FY25"], "quarterly": 0.01, "quote": quote(path(REL["Q4 FY25"], "8-K"), D01), "note": "the quarterly rate, as the 8-K states it (Item 8.01)"}]
allfiles = {r[3]: glob.glob(os.path.join(SP, "*", r[3], "*.rows.txt")) for r in ROWS.values() if START < r[1][:10] <= CUT}
for rate, first in (("0.29", TQ["Q2 FY22"]), ("0.17", TK[2024]), ("0.01", REL["Q4 FY25"])):       # no earlier filing downloaded states the new rate as a dividend
    lo = {"0.29": "2022-01-01", "0.17": "2024-06-01", "0.01": "2025-06-01"}[rate]
    for acc, fs in allfiles.items():
        if lo <= ROWS[acc][1][:10] and ROWS[acc][1] < ROWS[first][1]:
            for f in fs:
                assert not re.search(rf"(?i)dividend[^.|]{{0,120}}\${re.escape(rate)} per share|dividends? declared[^|]{{0,120}}\${re.escape(rate)}\b", text(f)[0]), (rate, f)

# ── a recast 8-K, a vintage of its own day: fiscal 2025 for two segments ─────────────────────────────────────────────────────
v = copy.deepcopy(VINT[-1])
p = E8("BX147", "EX-99")
v.update(published=pub_of("BX147"), source="BX147", sources=v["sources"] + ["BX147"], groups_basis="FY2025 net sales by division, as recast (BX147)",
         groups=[[nm, round(a[2] / 1000, 4), pct1(a[5], a[2]) if len(a) > 5 and a[5] > 0 else None] for nm in
                 ("Infusion Therapies & Platforms", "Advanced Surgery", "Care & Connectivity Solutions", "Front Line Care", "Other") for a in [line(p, nm, 0, lambda a: len(a) >= 3)[0]]])
assert abs(sum(g[1] for g in v["groups"]) - IS[2025][2025]["sales"] / 1000) < 0.0015
VINT.append(v)
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)

facts = {"_doc": "Baxter International Inc. (NYSE: BAX, CIK 10456): dated facts for the 2008-2026 retrospective, generated by retro/generators/bax/gen_bax.py, "
                 "gen_bax_2010.py, gen_bax_2014.py, gen_bax_2018.py and gen_bax_2022.py from the company's own filings; every value carries its source and the source's publication date "
                 "(EDGAR acceptance time). Read by retro/build_bax.py.", **copy.deepcopy(BASE)}
facts["sources"].update(dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))))
for k, x in (("history_vintages", VINT), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVS), ("notices", NOTICES)):
    facts[k] = facts[k] + sorted(x, key=lambda y: y["published"])
facts.update(sold=SOLD)
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
with open(os.path.join(SP, "checklist_bax_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for v in VINT:
    print({k: v.get(k) for k in ("fy_label", "published", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "groups", "prev_fy_gross_margin", "prev_fy_sales_growth", "prev_fy_cc_growth", "tax_rate", "fcf_b", "dividend_annual", "sources")})
for p in PRINTS:
    print({k: p.get(k) for k in ("quarter", "published", "sales_pct", "cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release")})
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if k != "rows"})
