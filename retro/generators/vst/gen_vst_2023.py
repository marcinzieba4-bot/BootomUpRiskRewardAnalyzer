#!/usr/bin/env python3
"""Extend retro/facts/VST.json with 2020-2023 (retro/README.md, "VST 2020-2023"), from Vistra's own filings.

Reads the sheet gen_vst.py wrote (the 2008-2019 gate set-up) and asserts every earlier fact unchanged (the FANG, TRGP, PYPL and MRNA
pattern), then appends, from the filings accepted from 2019-11-05 to 2023-12-31 (and, for rule T only, the FY2018 10-K already in the
sheet):
  - the FY2019-FY2022 10-K vintages (each filed the morning of its Q4 release), with the gate's periods (the statement years) and the
    model fields: the history from FY2019 (FY2017 and FY2018 are losses: FY2018 takes the years before it, the MU, NEM, DOW and MRNA
    rule), GAAP diluted EPS (Vistra publishes no per-share figure excluding one-offs; its non-GAAP measures are Adjusted EBITDA and free
    cash flow), loss years excluded (FY2021, FY2022: the MU and NEM loss rule), operating revenues, diluted shares, the one-off tests;
  - the 17 prints (Q3 2019 to Q3 2023): each earnings release's statements and Adjusted EBITDA summary, read by label, with the
    same-morning 10-Q (or 10-K) for EPS, diluted shares and the preferred dividends (the releases print none: the TRGP rule); the Q4
    prints' statement lines (and the Q4 2022 Adjusted EBITDA lines, which its release prints for the year only) are the year less the
    Q3 release's nine months on both sides (the EIX and WMB rule); Q1 2021 had no earnings release (an investor update replaced it), so
    its 10-Q is the print (the VMC rule);
  - the GAAP earnings guides: every guidance release reconciles the year's Ongoing Operations Adjusted EBITDA range to a consolidated
    net income range, read as a GAAP earnings guide (the KMI, TRGP, VMC and OKE rule; `ni_guides`) over the diluted shares of the
    latest print public on its date, less four times that print's quarterly cumulative preferred dividends (the TRGP 2018-2021 rule);
    the Q4 2020 release's words ("not able to reaffirm or adjust its 2021 guidance") give no field and keep the last numeric range
    (`guide_words`);
  - the declared quarterly dividends, the repurchase authorizations, the preferred stock and the pending Energy Harbor acquisition
    (text only), the July 2020 name change;
  - rule T: the 2018-2019 annual changes the filings public on the first built date report (the Successor's years only, so two values:
    the bounds rule; the FY2018 10-K for 2018 against 2017, the FY2019 10-K for 2019 against 2018);
  - the 10-Ks' own words for durability and the live themes (text only).

    python3 -I retro/generators/vst/gen_vst_2023.py --filings <dir> [--checklist <dir>/checklist_vst_2023.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vst_2023.json

<dir> is the edgar.py folder of gen_vst.py with these added:
    edgar.py fetch 1692819 <dir> --from 2019-10-01 --to 2024-01-05 --forms 8-K 10-Q 10-K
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
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "VST.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2023-12-31"
CIK = 1692819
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
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "–", "0"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def nums(cells):
    """The numeric cells of a row (a release's '$(1,209)' and '$ | 107)' forms included), or None if any cell is not a number."""
    out = []
    for c in cells:
        if not c.strip():
            continue
        try:
            out.append(num(c))
        except ValueError:
            return None
    return out


def row(p, pattern, start=0, cols=None, nth=0, stop=None):
    """The nth row from line `start` whose first cell matches the regex `pattern` (full match) and whose other cells are all
    numbers; the row goes on the checklist. Returns (values, line index)."""
    k = 0
    for i, x in enumerate(lines(p)[start:stop], start):
        cells = [c.strip() for c in x.split("|")]
        if len(cells) > 1 and re.fullmatch(pattern, cells[0]):
            vals = nums(cells[1:])
            if not vals:
                continue
            if k < nth:
                k += 1
                continue
            assert cols is None or len(vals) == cols, (p, pattern, vals)
            CHECK.setdefault(p, []).append(x)
            return vals, i
    raise AssertionError((p, pattern, start))


def line_at(p, exact, start=0):
    for i, x in enumerate(lines(p)[start:], start):
        if x == exact:
            CHECK.setdefault(p, []).append(x)
            return i
    raise AssertionError((p, exact, start))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT or acc in ("0001692819-19-000005",), acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
OLD = copy.deepcopy(facts)
OLD_HASH = hashlib.sha256(json.dumps(OLD, sort_keys=True).encode()).hexdigest()
SOURCES = facts["sources"]
assert "VS23" not in SOURCES, "the 2020-2023 facts are already in the sheet: regenerate from gen_vst.py's output first"
NEXT = [23]


def source(acc, p, title, supports):
    sid = f"VS{NEXT[0]}"
    NEXT[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid


def tenkp(acc):
    return path(acc, "10-K__*.rows.txt")


def tenqp(acc):
    return path(acc, "10-Q__*.rows.txt")


def relp(acc):
    return path(acc, "EX-99.1__*.rows.txt")


# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {2019: "0001692819-20-000005", 2020: "0001692819-21-000004", 2021: "0001692819-22-000005", 2022: "0001692819-23-000005"}
K18 = "0001692819-19-000005"           # the FY2018 10-K (VS16): rule T's 2017-2018 segment Adjusted EBITDA only
PRINTS = [  # quarter, release (None: no earnings release), 10-Q or 10-K
    ("Q3 2019", "0001193125-19-283984", "0001692819-19-000018"),
    ("Q4 2019", "0001193125-20-054048", K[2019]),
    ("Q1 2020", "0001193125-20-133017", "0001692819-20-000010"),
    ("Q2 2020", "0001193125-20-209814", "0001692819-20-000015"),
    ("Q3 2020", "0001193125-20-285108", "0001692819-20-000019"),
    ("Q4 2020", "0001193125-21-058302", K[2020]),
    ("Q1 2021", None, "0001692819-21-000007"),
    ("Q2 2021", "0001193125-21-236916", "0001692819-21-000011"),
    ("Q3 2021", "0001193125-21-320861", "0001692819-21-000015"),
    ("Q4 2021", "0001193125-22-053117", K[2021]),
    ("Q1 2022", "0001193125-22-142900", "0001692819-22-000011"),
    ("Q2 2022", "0001193125-22-213037", "0001692819-22-000017"),
    ("Q3 2022", "0001193125-22-277411", "0001692819-22-000024"),
    ("Q4 2022", "0001193125-23-055104", K[2022]),
    ("Q1 2023", "0001193125-23-138876", "0001628280-23-016662"),
    ("Q2 2023", "0001193125-23-206766", "0001628280-23-028436"),
    ("Q3 2023", "0001193125-23-271904", "0001628280-23-037205"),
]
REV = r"Operating revenues(?: \(Note \d+\))?"
OI = r"Operating (?:income|loss|income \(loss\))"
PTI = r"(?:Net income \(loss\) before income taxes|Income \(loss\) before income taxes|Income before income taxes|Loss before income taxes)"
ONGO = r"Ongoing [Oo]perations Adjusted EBITDA\d?"
RET = r"Retail\d?"


def name_on(day):
    return "Vistra Corp." if day >= "2020-07-02" else "Vistra Energy Corp."


def preferred(p, st, stop, cols):
    """The cumulative preferred dividends of each column: the statement's row where it prints one, else the EPS note's Series A and
    Series B rows summed (the FY2021 10-K's statement prints none), else none (before the October 2021 issue)."""
    try:
        v, _ = row(p, "Cumulative dividends attributable to preferred stock", st, cols=cols, stop=stop)
        return v
    except AssertionError:
        pass
    try:
        a, _ = row(p, "Less cumulative dividends attributable to Series A Preferred Stock", stop, cols=cols)
        b, _ = row(p, "Less cumulative dividends attributable to Series B Preferred Stock", stop, cols=cols)
        return [x + y for x, y in zip(a, b)]
    except AssertionError:
        return [0.0] * cols


# ── the 10-K vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
KSRC, KYEARS = {}, {}
for fy, acc in K.items():
    p = tenkp(acc)
    day, _ = published(acc)
    KSRC[fy] = source(acc, p, f"{name_on(day).replace(' Corp.', '')} FY{fy} 10-K",
                      "the statements of consolidated income (operating revenues, operating income, income before income taxes, income "
                      "tax, net income attributable to the company, the preferred dividends, diluted shares and diluted EPS), the segment "
                      "note's operating revenues, Item 1A and Item 1 (the business's own words: the mines, climate change, emerging "
                      "technologies), Item 5 (the dividend)")
    # the statement of consolidated income: the first table with the 'Weighted average shares' block
    i = line_at(p, "Weighted average shares of common stock outstanding:")
    st = max(j for j in range(i) if lines(p)[j].startswith("Operating revenues") and len(nums(lines(p)[j].split("|")[1:]) or []) == 3)
    rev, _ = row(p, REV, st, cols=3)
    oi, _ = row(p, OI, st, cols=3)
    pti, _ = row(p, PTI, st, cols=3)
    tax, _ = row(p, r"Income tax .*", st, cols=3)
    nia, _ = row(p, r"Net (?:income|loss|income \(loss\)) attributable to Vistra(?: Energy)?", st, cols=3)
    dil, _ = row(p, "Diluted", i, cols=3)
    eps, _ = row(p, "Diluted", i, cols=3, nth=1)
    pref = preferred(p, st, i, 3)
    # the segment note's operating revenues: Retail and the rest (generation, corporate and eliminations)
    j = line_at(p, "Operating revenues (a):")
    segs = {}
    for y in (fy, fy - 1, fy - 2):
        v, _ = row(p, f"December 31, {y}", j, stop=j + 4)
        segs[y] = (v[0], v[-1])
    KYEARS[fy] = {y: {"revenue_m": rev[n], "oi_m": oi[n], "pretax_m": pti[n], "tax_m": -tax[n], "ni_attrib_m": nia[n],
                      "pref_m": -pref[n], "diluted_shares_m": round(dil[n] / 1e6, 6), "eps_diluted": eps[n],
                      "retail_rev_m": segs[y][0]}
                  for n, y in enumerate((fy, fy - 1, fy - 2))}
    for y, v in KYEARS[fy].items():
        assert v["revenue_m"] == segs[y][1], (fy, y, "the segment note's total differs from the statement")
        assert abs(round((v["ni_attrib_m"] - v["pref_m"]) / v["diluted_shares_m"], 2) - v["eps_diluted"]) <= 0.02, (fy, y)

# the earlier years the later 10-Ks carry keep their first statement (no restatement): asserted
for fy in (2020, 2021, 2022):
    for y in (fy - 1, fy - 2):
        if y in KYEARS[fy - 1]:
            a, b = KYEARS[fy][y], KYEARS[fy - 1][y]
            for k in ("revenue_m", "pretax_m", "eps_diluted", "diluted_shares_m"):
                assert a[k] == b[k], (fy, y, k, a[k], b[k], "a restated year needs its encoding first")

# the one-off tests (the AAPL FY2002 test and its mirror) on the items each Q4 release's consolidated Adjusted EBITDA reconciliation
# lists as one-offs (plant retirements, transition and merger, impairments, a disposal loss, COVID-19, Winter Storm Uri), against the
# year's income before income taxes; the recurring lines (unrealized hedging results, the Tax Receivable Agreement, non-cash
# compensation, fresh start and purchase accounting, other) are left out
ONE_OFF = ["Generation plant retirement expenses", "Transition and merger expenses", "Impairment of long-lived assets",
           "Loss on disposal of investment in NELP", "COVID-19-related expenses(?: \\(c\\))?", "Winter Storm Uri(?: impacts)?(?: \\(.\\))?",
           "Impairment of long-lived and other assets"]
TESTS = {}
for fy, rel in ((2019, "0001193125-20-054048"), (2020, "0001193125-21-058302"), (2021, "0001193125-22-053117"),
                (2022, "0001193125-23-055104")):
    p = relp(rel)
    t = [i for i, x in enumerate(lines(p)) if re.fullmatch(r"FOR THE YEAR ENDED DECEMBER 31, " + str(fy) + r"1?", x)]
    assert t, (fy, "the year's reconciliation")
    s = t[0]
    e = next(i for i in range(s, len(lines(p))) if lines(p)[i].startswith("Adjusted EBITDA |"))
    items, lines_used = 0.0, []
    for pat in ONE_OFF:
        try:
            v, _ = row(p, pat, s, stop=e)
        except AssertionError:
            continue
        items += v[-1]
        lines_used.append(lines(p)[[i for i in range(s, e) if re.fullmatch(pat, lines(p)[i].split("|")[0].strip())][0]].split("|")[0].strip())
    pti = KYEARS[fy][fy]["pretax_m"]
    loss = KYEARS[fy][fy]["eps_diluted"] <= 0
    distorted = (not loss) and items > pti
    TESTS[fy] = {"pretax_m": pti, "listed_charges_m": items, "listed_benefits_m": 0.0, "loss": loss, "distorted": distorted,
                 "kept": not loss and not distorted, "source": None,
                 "lines": "; ".join(lines_used) + " (pre-tax, the Q4 release's consolidated Adjusted EBITDA reconciliation for the year)"}

# ── rule T (the Successor's 2017-2019, from the FY2018 and FY2019 10-Ks) ──────────────────────────────────────────────────────────


def seg_ebitda(p, title):
    """Retail, Ongoing Operations (consolidated less Asset Closure) Adjusted EBITDA from the segment table under `title`."""
    def ebitda_row(j):      # the table's own 'Adjusted EBITDA' row: one value per header column, before the table ends
        n = len(lines(p)[j + 1].split("|"))
        for x in lines(p)[j + 2:j + 30]:
            if x.startswith("Table of Contents") or x == "Successor":
                return None
            c = [y.strip() for y in x.split("|")]
            if c[0] == "Adjusted EBITDA" and len(c) == n + 1:
                return x
        return None
    i = next(j for j, x in enumerate(lines(p)) if x == title and lines(p)[j + 1].startswith("Retail |")
             and "Asset Closure" in lines(p)[j + 1] and ebitda_row(j))
    CHECK.setdefault(p, []).append(title)
    hdr = [c.strip() for c in lines(p)[i + 1].split("|")]
    assert hdr[0] == "Retail" and "Asset Closure" in hdr, hdr
    CHECK.setdefault(p, []).append(lines(p)[i + 1])
    v, _ = row(p, "Adjusted EBITDA", lines(p).index(ebitda_row(i), i), cols=len(hdr))
    return v[0], v[-1] - v[hdr.index("Asset Closure")]


p18, p19 = tenkp(K18), tenkp(K[2019])
r17, o17 = seg_ebitda(p18, "Year Ended December 31, 2017")
r18a, o18a = seg_ebitda(p18, "Year Ended December 31, 2018")
r19, o19 = seg_ebitda(p19, "Year Ended December 31, 2019")
r18b, o18b = seg_ebitda(p19, "Year Ended December 31, 2018")
Y19 = KYEARS[2019]
g = lambda a, b: round((b / a - 1) * 100, 2)
om = lambda y: Y19[y]["oi_m"] / Y19[y]["revenue_m"] * 100
pm = lambda y: Y19[y]["pretax_m"] / Y19[y]["revenue_m"] * 100
RT_VALUES = {
    "retail": {"2018": g(r17, r18a), "2019": g(r18b, r19)},
    "generation": {"2018": g(o17 - r17, o18a - r18a), "2019": g(o18b - r18b, o19 - r19)},
    "revenue": {"2018": g(Y19[2017]["revenue_m"], Y19[2018]["revenue_m"]), "2019": g(Y19[2018]["revenue_m"], Y19[2019]["revenue_m"])},
    "op_margin": {"2018": round((om(2018) - om(2017)) * 100, 1), "2019": round((om(2019) - om(2018)) * 100, 1)},
    "pretax_margin": {"2018": round((pm(2018) - pm(2017)) * 100, 1), "2019": round((pm(2019) - pm(2018)) * 100, 1)},
}
RT_UNITS = {"retail": 1, "generation": 1, "revenue": 1, "op_margin": 10, "pretax_margin": 10}


def rule_t(vals, unit):
    import math
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = v[0], v[-1]
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


RT_BASIS = {
    "retail": (f"the Retail segment's Adjusted EBITDA: 2018 against 2017 from the FY2018 10-K's segment tables (${r18a:,.0f}M against "
               f"${r17:,.0f}M), 2019 against 2018 from the FY2019 10-K's (${r19:,.0f}M against ${r18b:,.0f}M)"),
    "generation": (f"Ongoing Operations Adjusted EBITDA (consolidated less the Asset Closure segment) less Retail, i.e. the generation "
                   f"segments with Corporate and Other: 2018 against 2017 from the FY2018 10-K (${o18a - r18a:,.0f}M against "
                   f"${o17 - r17:,.0f}M; the Dynegy merger of 2018-04-09 in as published), 2019 against 2018 from the FY2019 10-K "
                   f"(${o19 - r19:,.0f}M against ${o18b - r18b:,.0f}M, 2018 recast for the four MISO plants)"),
    "revenue": "operating revenues, the FY2019 10-K's statements of consolidated income (2017-2019; the Dynegy merger in as published)",
    "op_margin": "operating income on operating revenues, the FY2019 10-K's statements (2017-2019)",
    "pretax_margin": "income (loss) before income taxes on operating revenues, the FY2019 10-K's statements (2017-2019)",
}
RULE_T = {k: {"unit": RT_UNITS[k], "lower_is_better": False, "values": RT_VALUES[k], "thresholds": rule_t(RT_VALUES[k], RT_UNITS[k]),
              "source": ("VS16 and " + KSRC[2019]) if k in ("retail", "generation") else KSRC[2019], "basis": RT_BASIS[k]}
          for k in RT_VALUES}
RULE_T_YEARS = {str(y): {"revenue_m": Y19[y]["revenue_m"], "oi_m": Y19[y]["oi_m"], "pretax_m": Y19[y]["pretax_m"]} for y in (2017, 2018, 2019)}
RULE_T_SEG = {"2017": {"retail_m": r17, "ongoing_m": o17, "source": "VS16"}, "2018 (FY2018 10-K)": {"retail_m": r18a, "ongoing_m": o18a, "source": "VS16"},
              "2018 (FY2019 10-K)": {"retail_m": r18b, "ongoing_m": o18b, "source": KSRC[2019]},
              "2019": {"retail_m": r19, "ongoing_m": o19, "source": KSRC[2019]}}

# ── the 10-Ks' own words (durability and the live themes; text only) ──────────────────────────────────────────────────────────────


def sentence(p, start, must=None):
    """The sentence of the filing that starts with `start` (to its first period followed by a space or the line's end)."""
    for x in lines(p):
        k = x.find(start)
        if k >= 0:
            s = x[k:]
            m = re.search(r"\.(\s|$)", s)
            s = s[:m.start() + 1] if m else s
            if must is None or must in s:
                return quote(p, s)
    raise AssertionError((p, start))


WORDS = {}
for fy, acc in K.items():
    p = tenkp(acc)
    w = {"countercyclical_quote": sentence(p, "Our wholesale and retail businesses are to some extent countercyclical in nature"),
         "mines_quote": sentence(p, "We currently own and operate, or are in the process of reclaiming,"),
         "climate_quote": sentence(p, "GHG emissions from the combustion of fossil fuels, primarily by our coal"),
         "ev_quote": sentence(p, "Some of these emerging technologies are shale gas production")
         if any("Some of these emerging technologies are shale gas production" in x for x in lines(p))
         else sentence(p, "These emerging technologies include shale gas production") if any(
             "These emerging technologies include shale gas production" in x for x in lines(p)) else None,
         "cloud_quote": sentence(p, "The ASU requires a customer in a cloud hosting arrangement")}
    if w["ev_quote"] is None:
        k = [x for x in lines(p) if "broad consumer adoption of electric vehicles" in x][0]
        s = k[:k.find("broad consumer adoption of electric vehicles")]
        s = k[s.rfind(". ") + 2 if ". " in s else 0:]
        w["ev_quote"] = quote(p, s[:s.find(".", s.find("electric vehicles")) + 1])
    if any("cryptocurrency mining" in x for x in lines(p)):
        w["crypto_quote"] = sentence(p, "Additionally, large-scale cryptocurrency mining is becoming increasingly prevalent")
    for k, word in (("ai", "artificial intelligence"), ("ecommerce", "e-commerce"), ("streaming", "streaming"), ("offshore", "offshore"),
                    ("glp1", "GLP-1"), ("generative", "generative")):
        assert not any(word.lower() in x.lower() for x in lines(p)), (fy, word, "a theme word the reading has not considered")
    WORDS[fy] = w

# ── the prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
PSRC, prints = {}, []
nine = {}            # the Q3 releases' nine-month statement columns, for the Q4 prints: fy -> {line: (cur, prior)}
nine_e = {}          # the Q3 releases' nine-month Adjusted EBITDA columns
for qtr, rel, filing in PRINTS:
    q, fy = int(qtr[1]), int(qtr[3:])
    fp = tenkp(filing) if q == 4 else tenqp(filing)
    if rel:
        rp = relp(rel)
        day, rtime = published(rel)
        title = f"{name_on(day).replace(' Corp.', '')} {qtr} release (8-K of {day}, exhibit 99.1)"
        rid = source(rel, rp, title, "the condensed statements of consolidated income, the summary of financial results (Ongoing Operations "
                     "and Retail Adjusted EBITDA), the liquidity paragraph (cash), the dividend, the guidance and its net income "
                     "reconciliation")
    else:
        rp, day, rtime, rid = None, None, None, None
    if q == 4:
        fid = KSRC[fy]
    else:
        fday, ftime = published(filing)
        fid = source(filing, fp, f"{name_on(fday).replace(' Corp.', '')} {qtr} 10-Q",
                     "the condensed statements of consolidated income (diluted shares, diluted EPS, the preferred dividends)"
                     + ("; the statements, the segment Adjusted EBITDA reconciliation and the balance sheet (cash): Q1 2021 had no earnings "
                        "release" if rel is None else ""))
        if rel is None:
            day, rtime = fday, ftime
    raw = {}
    if q in (1, 2, 3):
        src = rp if rel else fp
        i = 0
        if rel is None:     # the 10-Q's statement of operations: the first one
            i = max(j for j in range(line_at(fp, "Weighted average shares of common stock outstanding:")) if lines(fp)[j].startswith("Operating revenues"))
        rev, i_rev = row(src, REV, i)
        oi, _ = row(src, OI, i_rev)
        pti, _ = row(src, PTI, i_rev)
        ncol = 2 if q == 1 else 4
        assert len(rev) == len(oi) == len(pti) == ncol, (qtr, rev, oi, pti)
        raw.update(rev_m=rev[0], rev_prior_m=rev[1], oi_m=oi[0], oi_prior_m=oi[1], pti_m=pti[0], pti_prior_m=pti[1])
        if q == 3:
            nine[fy] = {"rev": (rev[2], rev[3]), "oi": (oi[2], oi[3]), "pti": (pti[2], pti[3])}
        if rel:
            o, i_o = row(rp, ONGO)
            r_, _ = row(rp, RET, i_o)
            assert len(o) >= 2 and len(r_) >= 2, (qtr, o, r_)
            raw.update(ongoing_m=o[0], ongoing_prior_m=o[1], retail_m=r_[0], retail_prior_m=r_[1])
            if q == 3 and len(o) == 4 and len(r_) == 4:
                nine_e[fy] = {"ongoing": (o[2], o[3]), "retail": (r_[2], r_[3])}
        else:               # Q1 2021: the 10-Q's segment Adjusted EBITDA reconciliations (consolidated less Asset Closure)
            cur = line_at(fp, f"Three Months Ended March 31, {fy}", 1270)
            pri = line_at(fp, f"Three Months Ended March 31, {fy - 1}", cur + 2)
            vals = []
            for t in (cur, pri):
                hdr = [c.strip() for c in lines(fp)[t + 1].split("|")]
                CHECK.setdefault(fp, []).append(lines(fp)[t + 1])
                v, _ = row(fp, "Adjusted EBITDA", t + 2, cols=len(hdr))
                vals.append((v[0], v[-1] - v[hdr.index("Asset Closure")]))
            raw.update(retail_m=vals[0][0], retail_prior_m=vals[1][0], ongoing_m=vals[0][1], ongoing_prior_m=vals[1][1])
        # EPS, diluted shares and the preferred dividends from the same-morning 10-Q
        w = line_at(fp, "Weighted average shares of common stock outstanding:")
        dil, _ = row(fp, "Diluted", w)
        eps, _ = row(fp, "Diluted", w, nth=1)
        raw.update(eps_q=eps[0], eps_q_prior=eps[1], dil_sh_m=round(dil[0] / 1e6, 6))
        st = max(j for j in range(w) if lines(fp)[j].startswith("Operating revenues"))
        pr = preferred(fp, st, w, len(eps))
        raw["pref_q_m"] = -pr[0] + 0.0
        if q == 3:
            raw["pref_ytd_m"] = -pr[2] + 0.0
    else:                   # Q4: the year less the Q3 release's nine months, on both sides
        Y = KYEARS[fy]
        n9 = nine[fy]
        rev, _ = row(rp, REV, 0)
        oi, _ = row(rp, OI, 0)
        pti, _ = row(rp, PTI, 0)
        assert (rev[0], rev[1]) == (Y[fy]["revenue_m"], Y[fy - 1]["revenue_m"]) and (pti[0], pti[1]) == (Y[fy]["pretax_m"], Y[fy - 1]["pretax_m"]), qtr
        raw.update(rev_m=rev[0] - n9["rev"][0], rev_prior_m=rev[1] - n9["rev"][1], oi_m=oi[0] - n9["oi"][0], oi_prior_m=oi[1] - n9["oi"][1],
                   pti_m=pti[0] - n9["pti"][0], pti_prior_m=pti[1] - n9["pti"][1],
                   year_m={"rev": rev[:2], "oi": oi[:2], "pti": pti[:2]}, nine_m={k: list(v) for k, v in n9.items()})
        o, i_o = row(rp, ONGO)
        r_, _ = row(rp, RET, i_o)
        if fy == 2022:      # the Q4 2022 release's summary gives the years only: the year less the Q3 release's nine months
            assert len(o) == 2 and len(r_) == 2, (qtr, o, r_)
            e9 = nine_e[fy]
            raw.update(ongoing_m=o[0] - e9["ongoing"][0], ongoing_prior_m=o[1] - e9["ongoing"][1],
                       retail_m=r_[0] - e9["retail"][0], retail_prior_m=r_[1] - e9["retail"][1],
                       ebitda_year_m={"ongoing": o, "retail": r_}, ebitda_nine_m={k: list(v) for k, v in e9.items()})
        else:
            raw.update(ongoing_m=o[0], ongoing_prior_m=o[1], retail_m=r_[0], retail_prior_m=r_[1])
        raw.update(eps_q=None, eps_q_prior=None, dil_sh_m=Y[fy]["diluted_shares_m"])
        q3pref = [x for x in prints if x["quarter"] == f"Q3 {fy}"][0]["raw"].get("pref_ytd_m", 0.0)
        raw["pref_q_m"] = round(Y[fy]["pref_m"] - q3pref, 1) + 0.0
    # cash: the release's liquidity paragraph (the 10-Q's balance sheet for Q1 2021)
    if rel:
        c = [m for x in lines(rp) for m in re.findall(r"cash and cash equivalents of \$([\d,]+) million", x)]
        assert c, qtr
        s = [x for x in lines(rp) if f"cash and cash equivalents of ${c[0]} million" in x][0]
        k = s.find("total available liquidity")
        quote(rp, s[max(0, s.rfind("As of", 0, k)):s.find(f"${c[0]} million") + len(f"${c[0]} million")])
        raw["cash_m"] = float(c[0].replace(",", ""))
    else:
        v, _ = row(fp, r"Cash and cash equivalents", 0)
        raw["cash_m"] = v[0]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, r: x / r * 100
    p = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": rid or fid, "filing_source": fid,
         "release": day, "release_time": rtime, "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"])}
    # Adjusted EBITDA growth: on the year-ago quarter's absolute value where it is negative (the CAT rule for a year-ago loss)
    gr = lambda a, b: round(round((b - a) / abs(a) * 100, 2), 1) if a else None
    p["retail_pct"] = gr(raw["retail_prior_m"], raw["retail_m"])
    p["gen_pct"] = gr(raw["ongoing_prior_m"] - raw["retail_prior_m"], raw["ongoing_m"] - raw["retail_m"])
    p["op_margin"] = round(m(raw["oi_m"], raw["rev_m"]), 2)
    p["op_margin_bp"] = round((m(raw["oi_m"], raw["rev_m"]) - m(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1)
    p["pretax_margin"] = round(m(raw["pti_m"], raw["rev_m"]), 2)
    p["pretax_margin_bp"] = round((m(raw["pti_m"], raw["rev_m"]) - m(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1)
    if q == 4:
        p["figures_note"] = (f"the release's statements give the years only, so the quarter's revenue, operating income and income before "
                             f"income taxes are the year less the Q3 {fy} release's nine months on both sides"
                             + ("; so are its Ongoing Operations and Retail Adjusted EBITDA (the summary gives the years only)"
                                if fy == 2022 else "") + f"; diluted shares are the year's ({fid}); no quarterly EPS is published")
    if rel is None:
        p["figures_note"] = ("no earnings release: the investor update of 2021-04-26 replaced it, so the 10-Q (filed before the open) is the "
                             "print, its statements and its segment Adjusted EBITDA reconciliations (Ongoing Operations: consolidated "
                             "less Asset Closure) read by label")
    nq, ny = (q % 4 + 1, fy + (1 if q == 4 else 0))
    p["next_print"] = f"the Q{nq} {ny} results"
    prints.append(p)

# ── the GAAP earnings guides (the guidance net income reconciliations) ────────────────────────────────────────────────────────────
GUIDE_RELS = [  # accession, the year, the reconciliation's title line (the consolidated net income's low and high are its last two)
    ("0001193125-19-283984", 2020, "NON-GAAP RECONCILIATIONS - 2020 GUIDANCE"),
    ("0001193125-20-054048", 2020, "NON-GAAP RECONCILIATIONS - 2020 GUIDANCE"),
    ("0001193125-20-133017", 2020, "NON-GAAP RECONCILIATIONS - 2020 GUIDANCE1"),
    ("0001193125-20-209814", 2020, "NON-GAAP RECONCILIATIONS - 2020 GUIDANCE1"),
    ("0001193125-20-257269", 2020, "NON-GAAP RECONCILIATIONS – CURRENT 2020 GUIDANCE1"),
    ("0001193125-20-257269", 2021, "NON-GAAP RECONCILIATIONS – 2021 GUIDANCE1"),
    ("0001193125-20-285108", 2020, "NON-GAAP RECONCILIATIONS - 2020 GUIDANCE1"),
    ("0001193125-20-285108", 2021, "NON-GAAP RECONCILIATIONS - 2021 GUIDANCE1"),
    ("0001193125-21-130268", 2021, "NON-GAAP RECONCILIATIONS – REISSUED 2021 GUIDANCE1"),
    ("0001193125-21-236916", 2021, "NON-GAAP RECONCILIATIONS – 2021 GUIDANCE1"),
    ("0001193125-21-320861", 2021, "NON-GAAP RECONCILIATIONS - 2021 GUIDANCE1"),
    ("0001193125-21-320861", 2022, "NON-GAAP RECONCILIATIONS - 2022 GUIDANCE1"),
    ("0001193125-22-053117", 2022, "NON-GAAP RECONCILIATIONS - 2022 GUIDANCE1"),
    ("0001193125-22-142900", 2022, "NON-GAAP RECONCILIATIONS - 2022 GUIDANCE1"),
    ("0001193125-22-213037", 2022, "NON-GAAP RECONCILIATIONS - 2022 GUIDANCE1"),
    ("0001193125-22-277411", 2022, "NARROWED 2022 GUIDANCE"),
    ("0001193125-22-277411", 2023, "2023 GUIDANCE"),
    ("0001193125-23-055104", 2023, "2023 GUIDANCE"),
    ("0001193125-23-138876", 2023, "2023 GUIDANCE1"),
    ("0001193125-23-206766", 2023, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2023 GUIDANCE"),
    ("0001193125-23-271904", 2023, "VISTRA CORP – Non-GAAP Reconciliations 2023 Guidance1"),
]
rel_src = {s["accession"]: k for k, s in SOURCES.items()}
ni_guides = []
for acc, gfy, title in GUIDE_RELS:
    rp = relp(acc)
    day, _ = published(acc)
    if acc not in rel_src:
        sid = source(acc, rp, f"{name_on(day).replace(' Corp.', '')} 8-K of {day} (Item 7.01, exhibit 99.1)",
                     "the guidance update and its net income reconciliation")
        rel_src[acc] = sid
    t = line_at(rp, title)
    hdr = lines(rp)[t + 2] if lines(rp)[t + 1].startswith("(Unaudited)") else lines(rp)[t + 1]
    assert "Consolidated" in hdr.replace(" ", "") or "VistraConsolidated" in hdr.replace(" ", ""), (acc, hdr)
    v, i = row(rp, r"Net (?:I|i)ncome(?: \(loss\))?", t, cols=6, stop=t + 6)
    CHECK.setdefault(rp, []).append(hdr)
    # the latest print public on the guide's date: its diluted shares and quarterly preferred dividends
    pub = [x for x in prints if x["published"] <= day]
    lp = pub[-1]
    lo, hi = v[4], v[5]
    ni_guides.append({"fy": gfy, "published": day, "source": rel_src[acc], "title": title, "kind": "ni_range", "ni_m": [lo, hi],
                      "row": lines(rp)[i], "shares_print": lp["quarter"], "shares_m": lp["raw"]["dil_sh_m"],
                      "pref_q_m": lp["raw"]["pref_q_m"],
                      "shares_note": (f"the {lp['quarter']} {'10-K year' if lp['q'] == 4 else '10-Q quarter'}'s diluted weighted average "
                                      f"shares, {lp['raw']['dil_sh_m']:.1f}M ({lp['filing_source']})"),
                      "loss": (lo + hi) / 2 - 4 * lp["raw"]["pref_q_m"] <= 0})
g20 = relp("0001193125-21-058302")
guide_words = [{"fy": 2021, "published": published("0001193125-21-058302")[0], "source": [k for k, s in SOURCES.items()
                if s["accession"] == "0001193125-21-058302"][0],
                "quote": quote(g20, "As a result of Winter Storm Uri hitting Texas last week, Vistra is not able to reaffirm or adjust its 2021 "
                               "guidance as Vistra does not yet have enough information to provide an exact estimate of the one-time "
                               "financial impact of this unprecedented winter storm."),
                "why": ("words, not a withdrawal and not a number: the last numeric range (the Q3 2020 release's) stands (a guide "
                        "restated in words keeps the last numeric range); the estimated one-time adverse impact (~$900 million to "
                        "$1,300 million) is stated for Adjusted EBITDA, not net income, so it gives no field")}]

# ── dividends (the declared quarterly rate, from the release that first states it) ───────────────────────────────────────────────
DIVS = [("0001193125-20-054048", 0.135, "initial quarterly dividend of $0.135 per share to be paid on March 31, 2020 to shareholders of record as of March 17, 2020"),
        ("0001193125-21-058302", 0.15, "Announced first quarter 2021 dividend of $0.15 per share to be paid on March 31, 2021 to shareholders of record as of March 17, 2021"),
        ("0001193125-22-053117", 0.17, "Announced first quarter 2022 dividend of $0.17 per share to be paid on March 31, 2022, to shareholders of record as of March 22, 2022"),
        ("0001193125-22-142900", 0.177, "Announced second quarter 2022 dividend of $0.177 per share of common stock to be paid on June 30, 2022, to shareholders of record as of June 22, 2022"),
        ("0001193125-22-213037", 0.184, "Declared third quarter 2022 dividend of $0.184 per share of common stock"),
        ("0001193125-22-277411", 0.193, "Declared fourth quarter 2022 dividend of $0.193 per share of common stock"),
        ("0001193125-23-055104", 0.1975, "Declared first quarter 2023 dividend of $0.1975 per share of common stock to be paid on March 31, 2023"),
        ("0001193125-23-138876", 0.204, "Declared second quarter 2023 dividend of $0.204 per share of common stock to be paid on June 30, 2023"),
        ("0001193125-23-206766", 0.206, "Declared third quarter 2023 dividend of $0.2060 per share of common stock"),
        ("0001193125-23-271904", 0.213, "a fourth quarter 2023 dividend of $0.213 per share of common stock declared")]
dividends = [{"published": published(a)[0], "source": rel_src[a], "per_share_q": d, "quote": quote(relp(a), s)} for a, d, s in DIVS]

# ── events (text only) ──────────────────────────────────────────────────────────────────────────────────────────────────────────
EV = [("0001193125-20-257269", "buyback",
       "As depicted in the table above, in September 2020 Vistra’s board of directors authorized a $1.5 billion share repurchase program."),
      ("0001193125-21-300068", "buyback_preferred",
       "(NYSE: VST) (the “Company” or “Vistra”) today announced a new $2 billion share repurchase program and the pricing of a private offering (the “Offering”) of 1,000,000 shares of its 8% Series A Fixed-Rate Reset Cumulative Redeemable Perpetual Preferred Stock"),
      ("0001193125-21-355560", "preferred", None),
      ("0001193125-22-213037", "buyback",
       "Accordingly, the board of directors has authorized an incremental $1.25"),
      ("0001193125-23-062837", "pending_acquisition", None),
      ("0001193125-23-138876", "buyback",
       "Continued to execute on the $4.25 billion share repurchase program, repurchasing ~$2.7 billion from Nov. 2, 2021 through May 4, 2023, representing a repurchase of ~23% of the shares outstanding.")]
events = []
for acc, kind, s in EV:
    day, _ = published(acc)
    if acc not in rel_src:
        files = sorted(glob.glob(os.path.join(SP, "eightk", acc, "EX-99.*.rows.txt")))
        rel_src[acc] = source(acc, files[-1] if kind == "preferred" else files[0],
                              f"{name_on(day).replace(' Corp.', '')} 8-K of {day} (exhibit 99.{2 if kind == 'preferred' else 1})",
                              "the announcement (text only)")
    sid = rel_src[acc]
    pth = path(acc, "EX-99.2__*.rows.txt") if kind == "preferred" else path(acc, "EX-99.1__*.rows.txt")
    if kind == "preferred":
        s = quote(pth, "Vistra Corp. (NYSE: VST) today announced the pricing of an upsized private offering of 1,000,000 shares of its 7.0% "
                       "Series B Fixed-Rate Reset Cumulative Redeemable Green Perpetual Preferred Stock")
    elif kind == "pending_acquisition":
        s = quote(pth, "Transaction will combine Energy Harbor’s nuclear and retail businesses with Vistra’s nuclear and retail businesses and Vistra Zero renewables and storage projects under a newly formed subsidiary holding company, referred to generally as “Vistra Vision.”")
    else:
        s = quote(pth, s)
    events.append({"published": day, "source": sid, "kind": kind, "quote": s,
                   "note": {"buyback": "a repurchase authorization: text only (repurchases reach BASE through the diluted share count)",
                            "buyback_preferred": "a repurchase authorization and the Series A preferred stock: text only (the preferred "
                                                 "dividends reach the earnings guides through the quarterly reports' cumulative preferred dividends)",
                            "preferred": "the Series B (green) preferred stock: text only (as above)",
                            "pending_acquisition": "a pending acquisition: text until it closes (not in any figure of the range)"}[kind]})

nm = path("0001193125-20-182350", "8-K__*.rows.txt")
nday, _ = published("0001193125-20-182350")
name_src = source("0001193125-20-182350", nm, f"Vistra Energy 8-K of {nday} (Item 5.03)", "the name change (effective 2020-07-02)")
company_names_new = [{"published": nday, "effective": "2020-07-02", "source": name_src, "company": "Vistra Corp.",
                      "quote": quote(nm, "to change the legal name of the Company from “Vistra Energy Corp.” to “Vistra Corp.” effective as of July 2, 2020")}]

# ── the vintages with their model fields ────────────────────────────────────────────────────────────────────────────────────────
vintages = []
EPS_BASIS = ("GAAP diluted net income (loss) per weighted average share of common stock outstanding{pref}; Vistra publishes no per-share figure excluding one-offs (its non-GAAP measures are Adjusted EBITDA, "
             "Net Income from Ongoing Operations, which leaves out the Asset Closure segment's own results, and free cash flow)")
for fy in (2019, 2020, 2021, 2022):
    yrs = {}
    for f in range(2019, fy + 1):
        src_fy = max(k for k in KYEARS if f in KYEARS[k] and k <= fy)
        yrs[f] = dict(KYEARS[src_fy][f], from_vintage=src_fy)
    per = {}
    for y in (fy, fy - 1, fy - 2):
        v = KYEARS[fy][y]
        per[str(y)] = {"issuer": "Vistra Energy Corp.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": v["revenue_m"],
                       "net_income_m": v["ni_attrib_m"], "eps_diluted": v["eps_diluted"], "diluted_shares_m": v["diluted_shares_m"],
                       "eps_pro_forma": None}
    norm_ = {str(y): yrs[y]["eps_diluted"] for y in yrs if TESTS[y]["kept"]}
    excl = {}
    for y in yrs:
        if not TESTS[y]["kept"]:
            excl[str(y)] = (f"a GAAP loss, $({-yrs[y]['eps_diluted']:.2f}) diluted ({KSRC[yrs[y]['from_vintage']]}, its statement of "
                            "consolidated income); Vistra publishes no per-share figure excluding one-offs, and the reported EPS is a loss")
    last = max(int(y) for y in norm_)
    L_ = yrs[last]
    rv = {str(y): round(yrs[y]["revenue_m"] / 1000, 3) for y in yrs}
    v = {"published": SOURCES[KSRC[fy]]["published"], "source": KSRC[fy], "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": per, "history_start": 2019,
         "eps_basis": EPS_BASIS.format(pref=" (after the cumulative preferred dividends, from the 2021 statement)" if fy >= 2021 else ""),
         "history_start_note": ("FY2017 ($(0.59)) and FY2018 ($(0.11)) are losses with no figure excluding one-offs, so FY2018 takes the years "
                                "before it and the history starts with FY2019 (the MU FY2003, NEM, DOW and MRNA rule); the Successor's "
                                "2016 period is not a year and the Predecessor's periods are another issuer's"),
         "eps_normalized": norm_, "eps_excluded": excl,
         "one_off_tests": {str(y): dict(TESTS[y], source=[k for k, s in SOURCES.items() if s["accession"] == {2019: "0001193125-20-054048",
                           2020: "0001193125-21-058302", 2021: "0001193125-22-053117", 2022: "0001193125-23-055104"}[y]][0]) for y in yrs},
         "revenue_usd_b": rv, "diluted_shares_m": {str(y): yrs[y]["diluted_shares_m"] for y in yrs},
         "prev_fy_pretax_margin": round(yrs[fy]["pretax_m"] / yrs[fy]["revenue_m"] * 100, 2),
         "check_year": last, "check_pretax_margin": round(L_["pretax_m"] / L_["revenue_m"] * 100, 2),
         "tax_rate": round(L_["tax_m"] / L_["pretax_m"], 4),
         "groups": [["Retail", round(yrs[fy]["retail_rev_m"] / 1000, 3),
                     round((yrs[fy]["retail_rev_m"] / yrs[fy - 1]["retail_rev_m"] - 1) * 100, 1) if fy - 1 in yrs else
                     round((KYEARS[fy][fy]["retail_rev_m"] / KYEARS[fy][fy - 1]["retail_rev_m"] - 1) * 100, 1)],
                    ["Generation, corporate and eliminations", round((yrs[fy]["revenue_m"] - yrs[fy]["retail_rev_m"]) / 1000, 3),
                     round(((KYEARS[fy][fy]["revenue_m"] - KYEARS[fy][fy]["retail_rev_m"]) / (KYEARS[fy][fy - 1]["revenue_m"]
                            - KYEARS[fy][fy - 1]["retail_rev_m"]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy} operating revenues by segment (the {KSRC[fy]} segment note: Retail, and the generation segments, Corporate "
                          "and Other and the eliminations together)"),
         "normalization": "GAAP diluted EPS (" + EPS_BASIS.split("; ", 1)[1] + ")",
         "revenue_note": f"operating revenues from FY2019 (each year from the latest 10-K that reports it, the {KSRC[fy]} vintage)",
         "shares_note": "diluted weighted average shares (each year's statement of consolidated income)",
         "years": {str(y): yrs[y] for y in yrs}}
    v.update(WORDS[fy])
    vintages.append(v)

# ── assemble; the earlier facts must be unchanged ──────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = OLD["history_vintages"] + vintages
facts["prints"] = prints
facts["ni_guides"] = ni_guides
facts["guide_words"] = guide_words
facts["guides"] = []
facts["dividends"] = dividends
facts["events"] = events
facts["company_names"] = OLD["company_names"] + company_names_new
facts["rule_t"] = RULE_T
facts["rule_t_years"] = {"statements": RULE_T_YEARS, "segments": RULE_T_SEG}
facts["listing_date"] = OLD["series_start"]
facts["_doc_2023"] = ("Extended by retro/generators/vst/gen_vst_2023.py with 2020-2023 (retro/README.md, \"VST 2020-2023\"): the FY2019-FY2022 "
                      "10-K vintages with the model fields, the 17 prints from Q3 2019 (each release with its same-morning 10-Q or 10-K; "
                      "Q1 2021 the 10-Q alone), the GAAP earnings guides (each guidance reconciliation's consolidated net income), the "
                      "declared dividends, the text-only events and rule T on the Successor's 2017-2019; every earlier fact unchanged.")
for k in OLD:
    if k not in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "sources"):
        assert facts[k] == OLD[k], k
for k, s in OLD["sources"].items():
    assert SOURCES[k] == s, k
assert facts["history_vintages"][:len(OLD["history_vintages"])] == OLD["history_vintages"]
assert OLD["prints"] == [] and OLD["guides"] == [] and OLD["dividends"] == [] and OLD["events"] == []

with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vst_2023.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: {len(SOURCES)} sources, {len(vintages)} new vintages, {len(prints)} prints, {len(ni_guides)} earnings guides, "
      f"{len(dividends)} dividends, {len(events)} events; earlier facts unchanged (sha256 {OLD_HASH[:12]} of the old sheet); "
      f"checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
print("rule T:", {k: (v["values"], v["thresholds"]) for k, v in RULE_T.items()})
