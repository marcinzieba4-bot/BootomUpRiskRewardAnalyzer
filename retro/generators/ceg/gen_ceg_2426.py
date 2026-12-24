#!/usr/bin/env python3
"""Append Constellation Energy Corporation's 2024-2026 filings to retro/facts/CEG.json (retro/README.md, "CEG 2024-2026").

Reads the 2008-2023 sheet (regenerate it first with gen_ceg.py), asserts every earlier fact unchanged (the FANG, TRGP, PYPL and MRNA
pattern), and appends what method r2 needs once a date passes the gate: the FY2023-FY2025 10-K vintages with their model fields (each
10-K reserves Item 6, so three statement years each; FY2022 a loss, excluded as the history's first year), the earnings releases from
Q3 2023 to Q3 2026 as prints (the Q3 2023 release only as the print before the first one in scope), the adjusted operating earnings
guides (display only: they exclude the unrealized fair value adjustments and the decommissioning-related activities, which recur), the
dividends, rule T's annual values (the FY2021-FY2023 10-Ks) and each vintage's reading of the live themes. Every raw figure is read from
its own row by label (the row is kept and checked), every quoted sentence is asserted present in its own filing, and a verbatim
checklist is written. Only filings accepted on or before 2026-12-11 are read. Run (the downloads, CIK 1868275):

    edgar.py fetch 1868275 <dir> --from 2023-11-07 --to 2026-12-15 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/ceg/gen_ceg.py --filings <dir>             # the 2008-2023 sheet first
    python3 -I retro/generators/ceg/gen_ceg_2426.py --filings <dir> [--checklist <dir>/checklist_ceg_2426.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ceg_2426.json
"""
import argparse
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/CEG.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_ceg_2426.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-11"
CIK = 1868275
FACTS = A.out or os.path.join(REPO, "retro", "facts", "CEG.json")
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
ZW = "​"
FOOT = re.compile(r"^\(?[a-z]\)?(,\s*\(?[a-z]\)?)*(\s*\([a-z]\))*,?$")


def norm(s):
    return re.sub(r"\s+", " ", s.replace(ZW, " ")).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def raw_lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = fh.read().split("\n")
    return TEXT[p]


def cells(x):
    return [c.strip() for c in x.split("|") if c.replace(ZW, "").strip()]


def quote(p, s):
    assert norm(s) in norm(" ".join(raw_lines(p))), (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-"):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def find(p, exact, after=0):
    for i, x in enumerate(raw_lines(p)):
        if i >= after and norm(" | ".join(cells(x))) == exact:
            CHECK.setdefault(p, []).append(x)
            return i
    raise AssertionError((p, exact))


def row(p, labels, start=0, cols=None, nth=0):
    """The nth row from line `start` whose first cell is one of `labels`, as numbers (footnote markers dropped)."""
    labels = [labels] if isinstance(labels, str) else labels
    k = 0
    for x in raw_lines(p)[start:]:
        cs = cells(x)
        if cs and norm(cs[0]) in labels:
            if k < nth:
                k += 1
                continue
            vals = [num(c) for c in cs[1:] if not FOOT.match(c.strip())]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})", when


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


with open(FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
# the 2008-2023 sheet, asserted unchanged (its sources, vintages, Q4 actuals, interims, listings, name and history)
BASE_KEYS = {"sources": 14, "history_vintages": 5, "q4_actuals": 1, "interims": 6, "listings": 5, "company_names": 1,
             "corporate_history": 3, "amendments": 2}
for k, n in BASE_KEYS.items():
    assert len(F[k]) >= n, k
if len(F["history_vintages"]) > 5:          # a re-run: start from the 2008-2023 sheet again
    sys.exit("run gen_ceg.py first: this script appends to the 2008-2023 sheet")
BASE_SHEET_SHA256 = "a260a42740bf17e8b655b556595ba1238dbdaa57a06208efa44a9d99053b22a5"
BASE_HASH = hashlib.sha256(json.dumps({k: F[k] for k in BASE_KEYS}, sort_keys=True).encode()).hexdigest()
assert BASE_HASH == BASE_SHEET_SHA256, ("the 2008-2023 sheet changed", BASE_HASH)
assert not F["prints"] and not F["guides"] and not F["dividends"] and not F["events"] and not F["splits"]

SRC = dict(F["sources"])


def add_source(sid, acc, p, title, supports):
    day, filed, _ = published(acc)
    assert sid not in SRC, sid
    SRC[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


# ── the 10-K vintages (FY2023-FY2025): three statement years each (Item 6 reserved) ─────────────────────────────────────────────
TENK = {2023: "0001868275-24-000014", 2024: "0001868275-25-000023", 2025: "0001868275-26-000032"}
TENK_ID = {2023: "CE16", 2024: "CE21", 2025: "CE26"}
# rule T's earlier 10-Ks (already in the sheet: CE6 the FY2021 10-K, CE11 the FY2022 10-K)
RT_TENK = {2021: ("0001868275-22-000020", "CE6"), 2022: ("0001868275-23-000014", "CE11")}


def tenk_file(acc):
    return path(acc, "10-K__*.rows.txt")


def statements(acc, fy):
    """The registrant's (Constellation Energy Corporation's) consolidated statement of operations: three years."""
    p = tenk_file(acc)
    L = raw_lines(p)
    hdr = [i for i, x in enumerate(L) if norm(x) == "Constellation Energy Corporation and Subsidiary Companies"
           and any(norm(y).startswith("Consolidated Statements of Operations") for y in L[i + 1:i + 3])][0]
    CHECK.setdefault(p, []).append(L[hdr])
    years = [fy, fy - 1, fy - 2]
    find(p, f"(In millions, except per share data) | {fy} | {fy - 1} | {fy - 2}", hdr)
    try:
        rev = row(p, "Total operating revenues", hdr, 3)
    except AssertionError:
        rev = row(p, "Operating revenues", hdr + 3, 3)
    om = row(p, "Operating and maintenance", hdr, 3)
    try:
        om_aff = row(p, "Operating and maintenance from affiliates", hdr, 3)
        assert raw_lines(p).index([x for x in raw_lines(p)[hdr:] if cells(x) and cells(x)[0] == "Operating and maintenance from affiliates"][0]) < hdr + 30
    except (AssertionError, IndexError):
        om_aff = [0.0, 0.0, 0.0]
    opi = row(p, ["Operating income (loss)", "Operating income", "Operating (loss) income"], hdr, 3)
    pti = row(p, ["Income (loss) before income taxes", "Income before income taxes", "(Loss) income before income taxes"], hdr, 3)
    tax = row(p, ["Income tax (benefit) expense", "Income taxes"], hdr, 3)
    ni = row(p, "Net income (loss) attributable to common shareholders", hdr, 3)
    sh = row(p, "Diluted", hdr, 3, nth=0)
    eps = row(p, "Diluted", hdr, 3, nth=1)
    out = {}
    for k, y in enumerate(years):
        out[y] = {"revenue_m": rev[k], "om_m": om[k] + (om_aff[k] or 0.0), "opinc_m": opi[k], "pretax_m": pti[k], "tax_m": tax[k],
                  "net_income_m": ni[k], "diluted_shares_m": sh[k], "eps_diluted": eps[k]}
    return p, out


def nuclear(acc, fy):
    p = tenk_file(acc)
    try:
        i = find(p, f"Supply Source (GWhs) | {fy} | {fy - 1} | Variance | % Change")
    except AssertionError:
        i = find(p, f"(GWhs) | {fy} | {fy - 1} | Change | % Change")
    v = row(p, "Total Nuclear Generation", i)
    return p, v[0], v[1]


def regions(acc, fy):
    p = tenk_file(acc)
    i = find(p, f"For the year ended December 31, {fy} compared to {fy - 1}, Operating revenues were as follows:")
    out = []
    for lab in ("Mid-Atlantic", "Midwest", "New York", "ERCOT", "Other Power Regions", "Other"):
        v = row(p, lab, i)
        out.append([lab, round(v[0] / 1000, 3), round((v[0] / v[1] - 1) * 100, 1) if v[1] else None])
    tot = row(p, "Total Operating revenues", i)
    mtm = row(p, ["Mark-to-market gains (losses)", "Mark-to-market gains", "Unrealized gains (losses)(a)"], i)
    return out, tot[0], mtm[0]


# rule T's annual figures: each year from the latest 10-K that reports it (2019 from the FY2021 10-K's statement, the predecessor's as
# that 10-K presents it; 2020 from the FY2022 10-K; 2021-2023 from the FY2023 10-K), the nuclear output change as each 10-K states it
RT_YEARS, RT_GEN = {}, {}
p21 = tenk_file(RT_TENK[2021][0])
h21 = find(p21, "(In millions) | 2021 | 2020 | 2019")
RT_YEARS[2019] = {"revenue_m": row(p21, "Total operating revenues", h21, 3)[2],
                  "om_m": row(p21, "Operating and maintenance", h21, 3)[2] + row(p21, "Operating and maintenance from affiliates", h21, 3)[2],
                  "opinc_m": row(p21, "Operating (loss) income", h21, 3)[2],
                  "pretax_m": row(p21, "Income before income taxes", h21, 3)[2], "source": "CE6"}
p22 = tenk_file(RT_TENK[2022][0])
h22 = find(p22, "(In millions, except per share data) | 2022 | 2021 | 2020")
RT_YEARS[2020] = {"revenue_m": row(p22, "Total operating revenues", h22, 3)[2],
                  "om_m": row(p22, "Operating and maintenance", h22, 3)[2] + row(p22, "Operating and maintenance from affiliates", h22, 3)[2],
                  "opinc_m": row(p22, "Operating income (loss)", h22, 3)[2],
                  "pretax_m": row(p22, "(Loss) income before income taxes", h22, 3)[2], "source": "CE11"}
for y, (acc, sid) in {2021: RT_TENK[2021], 2022: RT_TENK[2022], 2023: (TENK[2023], "CE16")}.items():
    p = tenk_file(acc)
    i = find(p, f"Supply Source (GWhs) | {y} | {y - 1} | Variance | % Change")
    g = row(p, "Total Nuclear Generation", i)
    RT_GEN[y] = {"gwh": g[0], "gwh_prior": g[1], "source": sid}
_, st23 = statements(TENK[2023], 2023)
for y in (2021, 2022, 2023):
    RT_YEARS[y] = {k: st23[y][k] for k in ("revenue_m", "om_m", "opinc_m", "pretax_m")} | {"source": "CE16"}
assert RT_YEARS[2020]["revenue_m"] == 17603 and RT_YEARS[2019]["revenue_m"] == 18924, RT_YEARS


def rt_value(k, y):
    a, b = RT_YEARS[y - 1], RT_YEARS[y]
    if k == "gen":
        return round((RT_GEN[y]["gwh"] / RT_GEN[y]["gwh_prior"] - 1) * 100, 2)
    if k == "revenue":
        return round((b["revenue_m"] / a["revenue_m"] - 1) * 100, 2)
    if k == "om":
        return round((b["om_m"] / a["om_m"] - 1) * 100, 2)
    if k == "opmargin":
        return round((b["opinc_m"] / b["revenue_m"] - a["opinc_m"] / a["revenue_m"]) * 1e4, 1)
    return round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)


RT_KEYS = {"gen": (0.1, False), "revenue": (1, False), "om": (1, True), "opmargin": (10, False), "ptmargin": (10, False)}


def rule_t_thresholds(vals, unit, lower):
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: round(math.floor(x / unit + 0.5) * unit, 1) if unit < 1 else math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


RULE_T = {}
for k, (unit, lower) in RT_KEYS.items():
    yrs = sorted(RT_GEN) if k == "gen" else [y for y in sorted(RT_YEARS) if y - 1 in RT_YEARS]
    vals = {str(y): rt_value(k, y) for y in yrs}
    RULE_T[k] = {"unit": unit, "lower_is_better": lower, "values": vals, "thresholds": rule_t_thresholds(list(vals.values()), unit, lower)}
RULE_T["gen"]["note"] = ("the nuclear fleet's output change as each 10-K states it (Total Nuclear Generation, the year against the year before, "
                         "GWh): 2021 the FY2021 10-K, 2022 the FY2022 10-K, 2023 the FY2023 10-K; rounded to a tenth of a percent, as a "
                         "whole-percent rounding would put all four thresholds at 0 (decided here)")
RULE_T["revenue"]["note"] = "total operating revenues, each year from the latest 10-K that reports it (2019 the FY2021 10-K, 2020 the FY2022 10-K, 2021-2023 the FY2023 10-K)"
RULE_T["om"]["note"] = "operating and maintenance expense, affiliates' included where a statement prints them apart (2019-2022), lower is better"
RULE_T["opmargin"]["note"] = "operating income (loss) on total operating revenues, the change in basis points"
RULE_T["ptmargin"]["note"] = "income (loss) before income taxes on total operating revenues, the change in basis points"
RULE_T_YEARS = {"years": {str(y): v for y, v in sorted(RT_YEARS.items())}, "nuclear_gwh": {str(y): v for y, v in sorted(RT_GEN.items())},
                "note": "rule T's raw annual figures, from the filings public on 2024-02-28 (the first built date); the builder re-derives "
                        "every value and threshold from them"}

# ── vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
THEMES = {
    2023: {"OFFSHORE": "no FY2023 10-K sentence names offshore delivery of IT services; the theme is scoped to IT services",
           "CLOUD": "the 10-K's one cloud sentence is an accounting policy ('{cloud}')",
           "ECOMMERCE": "the 10-K contains no e-commerce or online retail words; the theme is scoped to physical retail",
           "STREAMING": "the 10-K contains no streaming words; the theme is scoped to pay-TV bundles",
           "ENERGY_TRANSITION": ("Constellation holds no oil, gas or coal reserves and no refinery (its generation is nuclear, hydro, wind, "
                                 "solar and natural gas and oil fired plants), so the scope (reserves and refining) does not name it (the SO "
                                 "2022, TRGP and ETR reading); the 10-K's climate words are a physical risk to its plants: '{climate}'"),
           "EV": "the 10-K names electric vehicles only in its glossary (no sentence on a shift from internal combustion engines)",
           "CRYPTO": "the 10-K contains no crypto, blockchain or digital-asset words",
           "GENAI": "the 10-K names AI only as a tool of cyber threat actors: '{ai}' (text only)",
           "GLP1": "the 10-K contains no weight-loss drug words; the theme is scoped to snacks, beverages and devices"},
}
THEMES[2024] = dict(THEMES[2023], GENAI=("the 10-K names AI as a source of demand for Constellation's own output (data centers), not a "
                                         "substitute for it: '{ai}' (text only; the NVDA, AVGO and ETR reading of AI as one's own market)"))
THEMES[2025] = dict(THEMES[2023], GENAI=("the 10-K names generative AI as Constellation's own tool: '{ai}' (text only)"),
                    CLOUD="the 10-K's cloud words are its own IT hosting ('{cloud}') and an accounting policy")
TQ = {
    2023: {"cloud": "Similar costs incurred for cloud-based solutions treated as service arrangements are capitalized in Other current assets and Deferred debits and other assets in the Consolidated Balance Sheets.",
           "climate": "We periodically perform analyses to better understand how climate change could affect our facilities and operations.",
           "ai": "For example, as Artificial Intelligence (AI) continues to evolve, threat actors could use AI to develop malicious code and sophisticated phishing attempts."},
    2024: {"cloud": "Similar costs incurred for cloud-based solutions treated as service arrangements are capitalized in Other current assets and Deferred debits and other assets in the Consolidated Balance Sheets.",
           "climate": "We periodically perform analyses to better understand how climate change could affect our facilities and operations.",
           "ai": "Significant planned investments from hyperscalers such as Microsoft, Google, and Amazon in artificial intelligence (AI) technology and infrastructure are further contributing to unprecedented demand for reliable, around-the-clock energy in the U.S and abroad."},
    2025: {"cloud": "we also host infrastructure with major cloud service providers and utilize enterprise business systems.",
           "climate": "Regulation of GHGs from Power Plants under the Clean Air Act.",
           "ai": "Our implementation of generative AI to improve business and operational performance has led to the introduction of enhanced technologies that pose distinct governance and security risk management challenges."},
}
DIV_SENT = {2023: "The 2024 quarterly dividend will be $0.3525 per share.",
            2024: "The 2025 quarterly dividend will be $0.3878 per share.",
            2025: "The 2026 quarterly dividend will be $0.4265 per share."}
BUSINESS = {2023: ("We are the nation’s largest producer of carbon-free energy and a leading supplier of energy products and services to "
                   "businesses, homes, community aggregations and public sector customers across the continental United States"),
            2024: ("We are the nation’s largest producer of reliable, emissions-free energy and a leading energy supplier to businesses, homes "
                   "and public sector customers nationwide"),
            2025: ("We are the nation’s largest producer of clean and reliable energy and following the Calpine merger we are the largest "
                   "private-sector power producer in the world")}

vintages = []
first_rev = None
for fy in (2023, 2024, 2025):
    acc, sid = TENK[fy], TENK_ID[fy]
    p, st = statements(acc, fy)
    day = add_source(sid, acc, p, f"Constellation Energy Corporation FY{fy} 10-K",
                     f"the consolidated statement of operations ({fy - 2}-{fy}: total operating revenues, operating and maintenance, operating "
                     "income, income before income taxes, income taxes, net income attributable to common shareholders, diluted shares and "
                     "diluted EPS), Item 5's dividend, the MD&A's nuclear output and operating revenues by region, the balance sheet's cash, "
                     "and the words read for the live themes; Item 6 reserved")
    quote(p, "RESERVED")
    _, gwh, gwh_prior = nuclear(acc, fy)
    groups, tot, mtm = regions(acc, fy)
    assert tot == st[fy]["revenue_m"], (fy, tot, st[fy]["revenue_m"])
    cash = row(p, "Cash and cash equivalents", [i for i, x in enumerate(raw_lines(p)) if norm(x).startswith("Consolidated Balance Sheets")][0])[0]
    div = quote(p, DIV_SENT[fy])
    q = {k: quote(p, s) for k, s in TQ[fy].items()}
    reads = {k: v.format(**q) for k, v in THEMES[fy].items()}
    periods = {}
    for y in (fy - 2, fy - 1, fy):
        s = st[y]
        periods[str(y)] = {"issuer": "Constellation Energy Corporation" if y >= 2022 else
                           "Exelon Generation Company, LLC (Generation), as the information statement and the FY2021 10-K present it",
                           "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": s["revenue_m"],
                           "net_income_m": s["net_income_m"], "net_income_basis": "attributable to common shareholders",
                           "eps_diluted": s["eps_diluted"], "diluted_shares_m": s["diluted_shares_m"], "eps_pro_forma": None}
    prev = vintages[-1] if vintages else None
    carried = {} if prev is None else {y: v for y, v in prev["periods"].items() if y not in periods and int(y) >= 2022}
    allp = {**carried, **periods}
    eps_norm = {y: v["eps_diluted"] for y, v in allp.items() if int(y) >= 2023 and v["eps_diluted"] is not None and v["eps_diluted"] > 0}
    assert all(allp[y]["eps_diluted"] > 0 for y in allp if int(y) >= 2023), "a loss after 2022 needs its encoding first"
    excl = {"2022": ("a GAAP loss, $(0.49) diluted (the FY2022 10-K, CE11), with no figure excluding only one-offs, the first year with a "
                     "per-share figure: excluded with the years before it (2019-2021 print no per-share figure), so the history and the P/E "
                     "window start with FY2023 (the MU FY2003, NEM and MRNA rule)")}
    rev_b = {y: round(v["revenue_m"] / 1000, 3) for y, v in allp.items() if int(y) >= 2023}
    sh = {y: v["diluted_shares_m"] for y, v in allp.items() if int(y) >= 2023}
    s = st[fy]
    tests = {}
    vintages.append({
        "published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}", "periods": allp,
        "carried_from": {y: prev["source"] for y in carried} if carried else {},
        "company": "Constellation Energy Corporation", "exchange": "Nasdaq",
        "business_line": "competitive power generation (the nation's largest nuclear fleet, hydro, wind, solar and natural gas) and energy supply",
        "business_quote": quote(p, BUSINESS[fy]),
        "eps_normalized": eps_norm, "eps_excluded": excl,
        "revenue_usd_b": rev_b, "diluted_shares_m": sh,
        "normalization": ("EPS: GAAP diluted EPS (attributable to common shareholders), each year from the latest 10-K that reports it: no "
                          "filing publishes a figure excluding only one-offs (the adjusted operating earnings also remove the unrealized fair "
                          "value adjustments and the decommissioning-related activities, which recur: the NEE hedge and decommissioning-fund "
                          "marks rule); each kept year faces the AAPL FY2002 test and its mirror on the items its Q4 release lists as one-offs"),
        "shares_note": "the statements' weighted-average diluted shares (millions)",
        "prev_fy_margin": round(s["opinc_m"] / s["revenue_m"] * 100, 2),
        "prev_fy_margin_note": f"FY{fy % 100:02d} operating income ${s['opinc_m']:,.0f}M on total operating revenues ${s['revenue_m']:,.0f}M ({sid})",
        "check_pretax_margin": round(s["pretax_m"] / s["revenue_m"] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${s['pretax_m']:,.0f}M on ${s['revenue_m']:,.0f}M ({sid})",
        "tax_rate": round(s["tax_m"] / s["pretax_m"], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes ${s['tax_m']:,.0f}M on income before income taxes ${s['pretax_m']:,.0f}M ({sid})",
        "prev_fy_sales_growth": round((s["revenue_m"] / st[fy - 1]["revenue_m"] - 1) * 100, 1),
        "prev_fy_gen_pct": round((gwh / gwh_prior - 1) * 100, 1), "prev_fy_gwh": gwh,
        "cash_b": round(cash / 1000, 3),
        "groups": groups,
        "groups_basis": (f"FY{fy} operating revenues by reportable segment (electric revenues by region) and Other, as the 10-K's results of operations "
                         f"tabulate them; mark-to-market gains (losses) of ${mtm:,.0f}M left out of the split"),
        "dividend_annual": round(float(re.search(r"\$([0-9.]+)", div).group(1)) * 4, 4),
        "dividend_note": f"4 x the quarterly dividend the {sid} states: '{div}'",
        "why": (("the FY2023 10-K does not call" if fy == 2023 else f"no FY2023-FY{fy} 10-K calls") + " the business cyclical (the word does not occur), so the kind is DURABLE (label only; the LLY rule); "
                f"the {sid}'s own description: '{BUSINESS[fy]}'"),
        "theme_reads": reads,
        "margin_signal_name": "Operating margin change",
    })
    if fy == 2023:
        first_rev = st

# ── the prints: each release's statement of operations (the quarter and its year-ago column), diluted EPS and shares, nuclear output ──
REL = [("Q3 2023", 2023, 3, "0001868275-23-000078", "CE14"), ("Q4 2023", 2023, 4, "0001868275-24-000010", "CE15"),
       ("Q1 2024", 2024, 1, "0001868275-24-000023", "CE17"), ("Q2 2024", 2024, 2, "0001868275-24-000051", "CE18"),
       ("Q3 2024", 2024, 3, "0001868275-24-000066", "CE19"), ("Q4 2024", 2024, 4, "0001868275-25-000020", "CE20"),
       ("Q1 2025", 2025, 1, "0001868275-25-000040", "CE22"), ("Q2 2025", 2025, 2, "0001868275-25-000070", "CE23"),
       ("Q3 2025", 2025, 3, "0001868275-25-000089", "CE24"), ("Q4 2025", 2025, 4, "0001868275-26-000029", "CE25"),
       ("Q1 2026", 2026, 1, "0001868275-26-000063", "CE27"), ("Q2 2026", 2026, 2, "0001868275-26-000097", "CE28"),
       ("Q3 2026", 2026, 3, "0001868275-26-000116", "CE29")]
NEXT = {1: "Q2 {y} print (August)", 2: "Q3 {y} print (November)", 3: "Q4 {y} print (February)", 4: "Q1 {y1} print (May)"}
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
prints = []
for quarter, fy, q, acc, sid in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    if sid not in SRC:
        add_source(sid, acc, p, f"Constellation Energy Corporation {quarter} release (8-K, exhibit 99.1)",
                   "the consolidated statements of operations (the quarter and the year-ago quarter), the GAAP reconciliation table's diluted "
                   "EPS and shares, and the statistics' total nuclear generation" + ("; the full year and the reconciliation's listed items"
                                                                                    if q == 4 else ""))
    day, filed, when = published(acc)
    assert SRC[sid]["published"] == day
    i0 = [i for i, x in enumerate(raw_lines(p)) if norm(x) == "Consolidated Statements of Operations"][0]
    CHECK.setdefault(p, []).append(raw_lines(p)[i0])
    rv = row(p, "Operating revenues", i0)
    rv0 = row(p, "Operating revenues", i0, nth=1)
    om, om0 = row(p, "Operating and maintenance", i0), row(p, "Operating and maintenance", i0, nth=1)
    OPL = ["Operating income (loss)", "Operating income", "Operating (loss) income"]
    oi, oi0 = row(p, OPL, i0), row(p, OPL, i0, nth=1)
    PTL = ["Income (loss) before income taxes", "Income before income taxes", "(Loss) income before income taxes"]
    pt, pt0 = row(p, PTL, i0), row(p, PTL, i0, nth=1)
    GT = [i for i, x in enumerate(raw_lines(p)) if norm(x) == "GAAP Consolidated Statements of Operations and"]
    j = GT[0]
    eps = row(p, "Diluted", j, 2)
    shr = row(p, "Diluted", j, 2, nth=1)
    g = row(p, "Total Nuclear Generation", [i for i, x in enumerate(raw_lines(p)) if norm(x) == "Statistics"][0])
    raw = {"rev_m": rv[0], "rev_prior_m": rv0[0], "om_m": om[0], "om_prior_m": om0[0], "opinc_m": oi[0], "opinc_prior_m": oi0[0],
           "pti_m": pt[0], "pti_prior_m": pt0[0], "gwh": g[0], "gwh_prior": g[1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_m": shr[0]}
    m, m0 = raw["opinc_m"] / raw["rev_m"] * 100, raw["opinc_prior_m"] / raw["rev_prior_m"] * 100
    t, t0 = raw["pti_m"] / raw["rev_m"] * 100, raw["pti_prior_m"] / raw["rev_prior_m"] * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day, "source": sid,
          "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"]),
          "gen_pct": pct(raw["gwh_prior"], raw["gwh"]), "om_pct": pct(raw["om_prior_m"], raw["om_m"]),
          "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "pretax_margin": round(t, 2), "pretax_margin_bp": round((t - t0) * 100, 1),
          "next_print": NEXT[q].format(y=fy, y1=fy + 1)}
    if q == 4:
        yi = [i for i, x in enumerate(raw_lines(p)) if norm(x).startswith("Twelve Months Ended December 31")][0]
        fyv = {"rev": rv[1], "om": om[1], "oi": oi[1], "pt": pt[1]}
        tax = row(p, "Income tax (benefit) expense", i0)[1]
        jy = GT[1]
        find(p, "Twelve Months Ended December 31, %d | Twelve Months Ended December 31, %d" % (fy, fy - 1), jy)
        eps_y, sh_y = row(p, "Diluted", jy, 2)[0], row(p, "Diluted", jy, 2, nth=1)[0]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": eps_y, "revenue_m": fyv["rev"],
                           "revenue_usd_b": round(fyv["rev"] / 1000, 3), "diluted_shares_m": sh_y,
                           "margin": round(fyv["oi"] / fyv["rev"] * 100, 2), "check_pretax_margin": round(fyv["pt"] / fyv["rev"] * 100, 2),
                           "tax_rate": round(tax / fyv["pt"], 4), "gwh": g[2], "gwh_prior": g[3], "gen_pct": pct(g[3], g[2]),
                           "pretax_m": fyv["pt"], "tax_m": tax}
    prints.append(pr)

# the one-off tests: the listed items of each Q4 release (FY2023: the Adjusted EBITDA reconciliation, before tax, the only table the
# release prints; FY2024-FY2025: the adjusted operating earnings reconciliation, after tax). Recurring (left out): the unrealized fair
# value adjustments and the decommissioning-related activities (marks, the NEE rule), the pension and OPEB non-service credits (a
# recurring cost component) and the noncontrolling interests' share; every other line is a listed one-off.
RECURRING = ("Unrealized", "Decommissioning-Related", "Pension & OPEB", "Noncontrolling Interests", "Income Tax (Benefit) Expense",
             "Depreciation and Amortization", "Interest Expense, Net")
ONE_OFF_LINES = {2023: ["Asset Impairments", "Plant Retirements and Divestitures", "Separation Costs", "Acquisition Related Costs",
                        "ERP System Implementation Costs", "Change in Environmental Liabilities", "Prior Merger Commitment"],
                 2024: ["Plant Retirements and Divestitures", "Separation Costs", "ERP System Implementation Costs",
                        "Change in Environmental Liabilities", "Income Tax-Related Adjustments", "Acquisition-Related Costs",
                        "Asset Impairments"],
                 2025: ["Plant Retirements and Divestitures", "Acquisition-Related Costs", "Change in Environmental Liabilities",
                        "Separation Costs", "ERP System Implementation Costs", "Income Tax-Related Adjustments"]}
for pr in prints:
    if pr["q"] != 4:
        continue
    fy = pr["fy"]
    p = path(FILINGS and REL[[r[0] for r in REL].index(pr["quarter"])][3], "EX-99.1__*.rows.txt")
    L = raw_lines(p)
    if fy == 2023:
        start = [i for i, x in enumerate(L) if norm(x) == "(in millions) | 2023 | 2022 | 2023 | 2022"][0]
        CHECK.setdefault(p, []).append(L[start])
        base_label, col, basis = "GAAP Net Income (Loss) Attributable to Common Shareholders", 2, "before tax (the Adjusted EBITDA reconciliation)"
    else:
        start = [i for i, x in enumerate(L) if norm(x).startswith("Twelve Months Ended December 31")][0]
        CHECK.setdefault(p, []).append(L[start])
        base_label, col, basis = "GAAP Net Income (Loss) Attributable to Common Shareholders", 0, "after tax (the adjusted operating earnings reconciliation)"
    items = []
    for x in L[start:start + 30]:
        cs = cells(x)
        if not cs:
            continue
        lab = re.sub(r"\s*\(net of taxes[^)]*\)", "", norm(cs[0]))
        lab = re.sub(r"\([a-z]\)$", "", lab).strip()
        if lab.lower().startswith("(in millions") or re.fullmatch(r"[0-9 |]+", lab) or len(cs) < 3:
            continue
        if lab.startswith("Adjusted"):
            break
        vals = [num(c) for c in cs[1:]]
        if lab.startswith(base_label) or lab.startswith("GAAP Net Income"):
            ni = vals[col]
            CHECK.setdefault(p, []).append(x)
            continue
        if any(lab.startswith(r) for r in RECURRING):
            continue
        assert any(lab.startswith(o) for o in ONE_OFF_LINES[fy]), (fy, lab)
        v = vals[col]
        CHECK.setdefault(p, []).append(x)
        items.append([lab, v or 0.0])
    charges = sum(v for _, v in items if v > 0)     # an add-back to GAAP income is a charge
    benefits = -sum(v for _, v in items if v < 0)
    net = charges - benefits
    without = ni + net
    distorted = (ni < without / 2) if net > 0 else (ni > 2 * without)
    pr["fy_actual"]["one_off_test"] = {"basis": basis, "items": items, "listed_charges_m": charges, "listed_benefits_m": benefits,
                                       "net_income_m": ni, "income_without_m": without, "loss": pr["fy_actual"]["eps_gaap"] <= 0,
                                       "distorted": distorted, "kept": not distorted and pr["fy_actual"]["eps_gaap"] > 0}
    assert pr["fy_actual"]["one_off_test"]["kept"], (fy, "a distorted or loss year needs its encoding first", pr["fy_actual"]["one_off_test"])
    v = [v for v in vintages if v["fy_label"] == pr["fy_actual"]["fy_label"]][0]
    v["one_off_test"] = pr["fy_actual"]["one_off_test"]
    v["normalization"] += (f"; FY{fy % 100:02d} ${v['eps_normalized'][str(fy)]:.2f} kept: its listed one-offs ({basis}) net "
                           f"${net:,.0f}M against net income attributable to common shareholders of ${ni:,.0f}M ({pr['source']})")
# a vintage carries the earlier vintages' tests of the years it holds
for i, v in enumerate(vintages):
    v["one_off_tests"] = {x["fy_label"]: x["one_off_test"] for x in vintages[:i + 1]}
    if i:
        v["normalization"] = vintages[0]["normalization"].split("; FY23")[0] + "".join(
            "; " + x["normalization"].split("; ")[-1] for x in vintages[:i + 1])

# ── the guides: adjusted operating earnings per share (display only) ──────────────────────────────────────────────────────────────
GUIDES = [
    (2024, "0001868275-24-000010", "EX-99.2__*.rows.txt", "CE15b", "Q4 2023 release's investor update (exhibit 99.2)", 7.23, 8.03,
     "Constellation initiated guidance for 2024 Adjusted (Non-GAAP) Operating Earnings of $7.23 to $8.03 per share."),
    (2024, "0001868275-24-000023", "EX-99.1__*.rows.txt", "CE17", "Q1 2024 release", 7.23, 8.03,
     "Affirming full-year 2024 Adjusted (non-GAAP) Operating Earnings guidance range of $7.23 - $8.03 per share"),
    (2024, "0001868275-24-000051", "EX-99.1__*.rows.txt", "CE18", "Q2 2024 release", 7.60, 8.40,
     "Raising full-year 2024 Adjusted (non-GAAP) Operating Earnings guidance range to $7.60-$8.40 per share"),
    (2024, "0001868275-24-000066", "EX-99.1__*.rows.txt", "CE19", "Q3 2024 release", 8.00, 8.40,
     "Raising midpoint and narrowing full-year 2024 Adjusted (non-GAAP) Operating Earnings guidance range to $8.00 – $8.40 per share"),
    (2025, "0001868275-25-000006", "EX-99.2__*.rows.txt", "CE20a", "8-K of 2025-01-10 (Item 7.01, the Calpine acquisition presentation)", 8.90, 9.60,
     "Initiating Constellation Standalone 2025 Adjusted Operating Earnings* Guidance of $8.90 - $9.60"),
    (2025, "0001868275-25-000020", "EX-99.1__*.rows.txt", "CE20", "Q4 2024 release", 8.90, 9.60,
     "Affirming full-year 2025 Adjusted (non-GAAP) Operating Earnings guidance range of $8.90 - $9.60 per share"),
    (2025, "0001868275-25-000089", "EX-99.1__*.rows.txt", "CE24", "Q3 2025 release", 9.05, 9.45,
     "Narrowing full-year 2025 Adjusted (non-GAAP) Operating Earnings guidance range to $9.05 – $9.45 per share"),
    (2026, "0001868275-26-000045", "EX-99.1__*.rows.txt", "CE25a", "8-K of 2026-03-31 (Item 7.01, the 2026 business and earnings outlook)", 11.00, 12.00,
     "Initiating 2026 Adjusted Operating Earnings* Guidance of $11.00 - $12.00"),
    (2026, "0001868275-26-000063", "EX-99.1__*.rows.txt", "CE27", "Q1 2026 release", 11.00, 12.00,
     "Affirming full year 2026 Adjusted Operating Earnings guidance of $11.00 - $12.00 per share"),
    (2026, "0001868275-26-000097", "EX-99.1__*.rows.txt", "CE28", "Q2 2026 release", 11.50, 12.50,
     "Raising full-year Adjusted (non-GAAP) Operating Earnings guidance range to $11.50 – $12.50 per share"),
    (2026, "0001868275-26-000116", "EX-99.1__*.rows.txt", "CE29", "Q3 2026 release", 12.50, 12.80,
     "Raising midpoint and narrowing full-year Adjusted (non-GAAP) Operating Earnings guidance range to $12.50 - $12.80 per share"),
]
UNUSED = ("the company's Adjusted (non-GAAP) Operating Earnings exclude the unrealized impacts of fair value adjustments and the "
          "decommissioning-related activities (the nuclear decommissioning trusts' gains and losses and the ARO accretion and remeasurement), "
          "marks and costs that recur, as well as listed one-offs: no field (the NEE hedge and decommissioning-fund marks rule, the PEP 2008 "
          "core rule), so the last full year's GAAP EPS stands (the rollover rule)")
GUIDE_EXCL = "Unrealized impacts of fair value adjustments"
guides = []
for fy, acc, pat, sid, doc, lo, hi, s in GUIDES:
    p = path(acc, pat)
    if sid not in SRC:
        add_source(sid, acc, p, f"Constellation Energy Corporation {doc}",
                   f"the FY{fy} Adjusted (non-GAAP) Operating Earnings guidance per share (display only)")
    day, _, when = published(acc)
    assert when == "before the open", (acc, when)
    guides.append({"fy": fy, "published": day, "source": sid, "doc": f"Constellation {doc}", "eps_lo": lo, "eps_hi": hi,
                   "display": f"'{quote(p, s)}'", "basis": "Adjusted (non-GAAP) Operating Earnings per share",
                   "unused": UNUSED})
p = path("0001868275-24-000010", "EX-99.2__*.rows.txt")
quote(p, "Unrealized impacts of fair value adjustments")
quote(p, "Decommissioning-related activities")
words = [(2024, "0001868275-25-000006", "8-K of 2025-01-10", "2024 Adjusted Operating Earnings* Expected to Exceed Top End of Guidance Range")]
for fy, acc, doc, s in words:
    p = path(acc, "EX-99.2__*.rows.txt")
    for g in guides:
        if g["fy"] == fy and g["source"] == "CE19":
            g["words_later"] = {"published": published(acc)[0], "source": "CE20a", "quote": quote(p, s),
                                "note": "words: the last numeric range stands"}

# ── dividends: the quarterly rate each filing first states as declared ─────────────────────────────────────────────────────────────
DIVS = [("0001868275-24-000010", "EX-99.2__*.rows.txt", "CE15b",
         "Our Board of Directors has declared a quarterly dividend of $0.3525 per share on our common stock."),
        ("0001868275-25-000020", "EX-99.1__*.rows.txt", "CE20",
         "Our Board of Directors has declared a quarterly dividend of $0.3878 per share on our common stock."),
        ("0001868275-26-000029", "EX-99.1__*.rows.txt", "CE25",
         "Our Board of Directors has declared a quarterly dividend of $0.4265 per share on our common stock.")]
dividends = []
for acc, pat, sid, s in DIVS:
    p = path(acc, pat)
    dividends.append({"published": published(acc)[0], "source": sid,
                      "quarterly": float(re.search(r"\$([0-9.]+)", s).group(1)), "note": f"'{quote(p, s)}' ({sid})"})

# ── events: the Calpine merger (pending text until the close; then in the figures as published) ──────────────────────────────────
EVS = [("0001868275-25-000011", "8-K__*.rows.txt", "CE20b", "acquisition_agreed",
        "8-K of 2025-01-13 (Items 1.01, 3.02: the Calpine merger agreement)"),
       ("0001104659-26-001780", "EX-99.1__*.rows.txt", "CE26a", "acquisition_closed",
        "8-K of 2026-01-07 (Items 1.01, 2.01, 2.03, 3.02, 5.02, 7.01: the completion of the Calpine acquisition)")]
EV_Q = {"CE20b": "On January 10, 2025, Constellation Energy Corporation (Nasdaq: CEG) (“Constellation”), entered into an Agreement and Plan of Merger (the “Merger Agreement”), by and among Calpine Corporation",
        "CE26a": "Constellation (Nasdaq: CEG) today announced it has completed its acquisition of Calpine Corporation from Energy Capital Partners (ECP)"}
events = []
for acc, pat, sid, kind, title in EVS:
    p = path(acc, pat)
    add_source(sid, acc, p, f"Constellation Energy Corporation {title}", "text only: the Calpine acquisition")
    txt = norm(" ".join(raw_lines(p)))
    k = txt.find(EV_Q[sid][:40])
    assert k >= 0, (sid, EV_Q[sid][:40])
    s = EV_Q[sid]
    events.append({"published": published(acc)[0], "source": sid, "kind": kind, "quote": quote(p, s),
                   "note": ("pending: text only until it closes (a pending deal is text)" if kind == "acquisition_agreed" else
                            "Calpine in the figures as published from the first release that includes it (pro forma figures unused)")})

# ── write ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
F["sources"] = SRC
F["history_vintages"] = F["history_vintages"] + vintages
F["prints"] = prints
F["guides"] = guides
F["dividends"] = dividends
F["events"] = events
F["rule_t"] = RULE_T
F["rule_t_years"] = RULE_T_YEARS
F["model_from"] = "2024-01-01"
F["_doc"] = F["_doc"] + (" From 2024 (retro/README.md, \"CEG 2024-2026\"; appended by retro/generators/ceg/gen_ceg_2426.py, every earlier fact "
                         "unchanged): the FY2023-FY2025 10-K vintages with their model fields, the earnings releases from Q3 2023 to Q3 2026 as "
                         "prints, the adjusted operating earnings guides (display only), the dividends, rule T's annual values and the Calpine "
                         "events (text); the FY2023 10-K's positive year lets the dates from the Q4 2023 release pass the gate.")
with open(FACTS, "w", encoding="utf-8") as fh:
    json.dump(F, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ceg_2426.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{FACTS}: {len(vintages)} vintages, {len(prints)} prints, {len(guides)} guides, {len(dividends)} dividends, {len(events)} events; "
      f"{sum(len(set(v)) for v in CHECK.values())} strings -> {ck}")
print(json.dumps({k: (v["values"], v["thresholds"]) for k, v in RULE_T.items()}))
