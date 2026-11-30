#!/usr/bin/env python3
"""Extend retro/facts/WM.json with 2022-2026 (filings accepted 2021-12-01 to 2026-11-27), asserting that every earlier fact is unchanged.

Same discipline as gen_wm.py, gen_wm_1013.py, gen_wm_1417.py and gen_wm_1821.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 823768 <dir>
    python3 retro/tools/edgar.py fetch 823768 <dir> --from 2021-12-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/wm/gen_wm_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/WM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wm_2226.json

--facts-in is the 2008-2021 sheet gen_wm.py to gen_wm_1821.py write (default: retro/facts/WM.json, which must then hold 2008-2021
only). What the batch reads and decides is in retro/README.md, "WM 2022-2026".
"""
import argparse
import copy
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
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
CIK = 823768
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WM.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()
ZW = "​"          # the 10-Ks' tables carry zero-width spaces in empty cells: dropped when a row is parsed


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)).replace(ZW, " "))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")
MARK = re.compile(r"^\([a-z]\)$")


def cells_of(line):
    """A row's cells: zero-width spaces and empty cells dropped, footnote marks ('(b)') skipped, and a negative percentage split over
    two cells ('(9.8 | )%') joined."""
    cs = [c.replace(ZW, "").strip() for c in line.split("|")]
    out = cs[:1]
    for c in cs[1:]:
        if not c or MARK.match(c):
            continue
        if c in (")%", ")") and out and out[-1].startswith("(") and not out[-1].endswith(")"):
            out[-1] += ")"
            continue
        out.append(c)
    return out


def row(p, label, anchor=None, after=None, n=None, nth=0):
    """The nth row (from 0) of a converted HTML filing whose first cell matches `label`, at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0].replace(ZW, "").strip()) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:]):
            vals = [num(c) for c in cells[1:]]
            if n is None or len(vals) == n:
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
                seen += 1
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
url = lambda acc: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt"


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"]
    SOURCES[sid] = {"published": day, "filed": when, "title": title, "url": url(acc), "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
half_up1 = lambda x: math.floor(round(x * 10, 9) + 0.5) / 10

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2021": "0001104659-22-010614", "Q1 2022": "0001104659-22-049993", "Q2 2022": "0001104659-22-082965",
       "Q3 2022": "0001104659-22-111345", "Q4 2022": "0001104659-23-008880", "Q1 2023": "0001104659-23-050476",
       "Q2 2023": "0001104659-23-083891", "Q3 2023": "0001104659-23-111131", "Q4 2023": "0001104659-24-015422",
       "Q1 2024": "0001104659-24-051322", "Q2 2024": "0001104659-24-082358", "Q3 2024": "0001104659-24-111884",
       "Q4 2024": "0001104659-25-007338", "Q1 2025": "0001104659-25-040282", "Q2 2025": "0001104659-25-071187",
       "Q3 2025": "0001104659-25-102615", "Q4 2025": "0001104659-26-007476", "Q1 2026": "0001104659-26-050425",
       "Q2 2026": "0001104659-26-087575", "Q3 2026": "0001104659-26-119188"}
TENK = {"F2021": "0001558370-22-001179", "F2022": "0001558370-23-000964", "F2023": "0001558370-24-001049",
        "F2024": "0001558370-25-001132", "F2025": "0001104659-26-012049"}
TENKA_2021 = "0001558370-22-004593"       # the 10-K/A of 2022-03-29: Item 9A only, no figure the models read (no vintage)
R = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
D = {k: path(a, "10-K__*.rows.txt") for k, a in TENK.items()}
quote(path(TENKA_2021, "10-K_A__*.rows.txt"), "is being filed solely to revise Part II, Item 9A “Controls and Procedures” in response to a "
      "comment received from the staff of the Securities and Exchange Commission’s Division of Corporation Finance.")
# the source ids, in order of publication (WM82 on; WM1-WM81 are the 2008-2021 sheet's)
SID = {}
n = 82
for key, acc in sorted(list(REL.items()) + list(TENK.items()), key=lambda kv: ROWS[kv[1]][1]):
    SID[key] = f"WM{n}"
    n += 1
for k in TENK:
    fy = int(k[1:])
    src(SID[k], TENK[k], f"Waste Management FY{fy} 10-K", f"history vintage FY{fy} (Item 6 '[Reserved]': operating revenues and diluted "
        f"EPS for {fy - 2}-{fy} from the statements of operations; the earnings per share note: diluted shares; the statements: margins, "
        "tax rate, cash flows; MD&A: revenues by line of business or segment); the 'why'; the dividend the Board expects")
SOO = r"(?i)^CONSOLIDATED STATEMENTS OF OPERATIONS$"

# ── the 10-K vintages: Item 6 is '[Reserved]' in every 10-K of the range, so each takes its three statement years of operating
# revenues and GAAP diluted EPS (the FY2020 encoding), and the EPS note's three years of diluted shares ──
ITEM6 = {}
for k in TENK:
    fy = int(k[1:])
    quote(D[k], "Item 6. [Reserved]")
    rv, _ = row(D[k], r"(Total )?[Oo]perating revenues", SOO, n=3)
    ep, _ = row(D[k], r"Diluted earnings per common share", SOO, n=3)
    sh, _ = row(D[k], r"(Weighted average )?[Dd]iluted common shares outstanding", r"^Weighted average basic common shares outstanding \|",
                n=3)
    yrs = range(fy, fy - 3, -1)
    ITEM6[fy] = {"rev": dict(zip(yrs, rv)), "eps": dict(zip(yrs, ep)), "sh": dict(zip(yrs, sh))}
assert ITEM6[2021]["eps"] == {2021: 4.29, 2020: 3.52, 2019: 3.91}, ITEM6[2021]["eps"]
assert ITEM6[2025]["eps"] == {2025: 6.70, 2024: 6.81, 2023: 5.66}, ITEM6[2025]["eps"]
# every year the 2008-2021 vintages hold agrees with the later 10-Ks, and each later 10-K repeats the earlier years as first reported
# (no restatement of revenues, GAAP EPS or shares in 2022-2026)
v20 = old["history_vintages"][-1]
for fy in ITEM6:
    for y, r in ITEM6[fy]["rev"].items():
        if str(y) in v20["revenue_usd_b"]:
            assert round(r / 1000, 6) == v20["revenue_usd_b"][str(y)], (fy, y, r)
        if y in ITEM6.get(fy - 1, {}).get("rev", {}):
            assert r == ITEM6[fy - 1]["rev"][y] and ITEM6[fy]["eps"][y] == ITEM6[fy - 1]["eps"][y], (fy, y)
    for y, s_ in ITEM6[fy]["sh"].items():
        if str(y) in v20["diluted_shares_m"]:
            assert s_ == v20["diluted_shares_m"][str(y)], (fy, y, s_)
        if y in ITEM6.get(fy - 1, {}).get("sh", {}):
            assert s_ == ITEM6[fy - 1]["sh"][y], (fy, y)
    for y, e in ITEM6[fy]["eps"].items():
        if y <= 2020:
            assert e == {2018: 4.45, 2019: 3.91, 2020: 3.52}[y], (fy, y, e)

# ── the company's full-year EPS excluding only one-offs ('As adjusted amounts' of each Q4 release's reconciliation; the ACN rule, as
# for FY2006-FY2020): FY2021-FY2025. Every adjustment is a listed item (the PEP 2008 core rule): debt extinguishment, the Advanced Disposal
# integration costs and the ERP system implementation costs (both read as before: an acquisition's and a project's one-off), the
# divestitures, asset impairments and other line, the 2023-2024 collective bargaining agreement costs (one negotiation's costs, read as
# a listed one-off, decided here) and the Stericycle transaction and integration costs (the acquisition's, like Advanced Disposal's).
# No reconciliation of the range removes amortization or any other recurring cost (asserted on all 20 releases) ──
ADJ = {}
ADJ_ROWS = {}
for fy, want, gaap in ((2021, 4.84, 4.29), (2022, 5.59, 5.39), (2023, 6.19, 5.66), (2024, 7.23, 6.81), (2025, 7.50, 6.70)):
    q = f"Q4 {fy}"
    anc = rf"^Year Ended December 31, {fy}$"
    a, ta = row(R[q], r"As adjusted amounts", anc)
    g, tg = row(R[q], r"As reported amounts", anc)
    assert (a[-1], g[-1]) == (want, gaap) and g[-1] == ITEM6[fy]["eps"][fy], (q, a, g)
    ADJ[fy], ADJ_ROWS[fy] = a[-1], [ta, tg]
ADJ_ITEMS = {2021: [r"Loss and other costs associated with extinguishment of debt", r"Advanced Disposal integration-related costs",
                    r"Enterprise resource planning system implementation-related costs",
                    r"\(Gain\) loss from divestitures, asset impairments and other, net"],
             2022: [r"Enterprise resource planning system implementation-related costs", r"Advanced Disposal integration-related costs",
                    r"\(Gain\) loss from divestitures, asset impairments and other, net"],
             2023: [r"Collective bargaining agreement costs", r"\(Gain\) loss from asset impairments and other, net"],
             2024: [r"Stericycle transaction and integration costs", r"Loss on early extinguishment of debt",
                    r"Collective bargaining agreement costs", r"\(Gain\) loss from asset impairments and other, net"],
             2025: [r"Stericycle transaction and integration costs", r"\(Gain\) loss from asset impairments and other, net"]}
for fy, labs in ADJ_ITEMS.items():
    p = R[f"Q4 {fy}"]
    ls = lines(p)
    i = next(k for k, l in enumerate(ls) if re.match(rf"^Year Ended December 31, {fy}$", l))
    j = next(k for k in range(i, len(ls)) if ls[k].startswith("As adjusted amounts"))
    got = [cells_of(l)[0] for l in ls[i:j] if "|" in l and not l.startswith(("As reported", "Income from", "Operations"))
           and re.match(r"^[A-Z(]", l)]
    got = [re.sub(r"\s*\([a-z]\)$", "", x) for x in got]
    assert len(got) == len(labs) and all(re.fullmatch(lb, g_) for lb, g_ in zip(labs, got)), (fy, got)
    for l in ls[i:j]:
        CHECK.setdefault(p, []).append(l) if "|" in l and l.split("|")[0].strip() in got else None
for q, p in R.items():            # no reconciliation of the range adjusts amortization or another standing cost
    ls = lines(p)
    for i, l in enumerate(ls):
        if l.startswith("As reported amounts"):
            j = next(k for k in range(i, len(ls)) if ls[k].startswith("As adjusted amounts"))
            assert not [x for x in ls[i:j] if re.search(r"(?i)amortization|intangible|mark-to-market", x)], (q, "a recurring adjustment")
ADJ_TEXT = {2021: "FY2021 $4.84, GAAP $4.29, without the loss and other costs associated with extinguishment of debt, Advanced Disposal "
                  "integration-related costs, enterprise resource planning system implementation-related costs and the gain or loss from "
                  "divestitures, asset impairments and other, the Q4 2021 release",
            2022: "FY2022 $5.59, GAAP $5.39, without enterprise resource planning system implementation-related costs, Advanced Disposal "
                  "integration-related costs and the loss from divestitures, asset impairments and other, the Q4 2022 release",
            2023: "FY2023 $6.19, GAAP $5.66, without collective bargaining agreement costs (one negotiation's, read as a listed one-off) and "
                  "the loss from asset impairments and other (a goodwill impairment of a plastic film recycling business and impairments of "
                  "investments in waste diversion technology businesses), the Q4 2023 release",
            2024: "FY2024 $7.23, GAAP $6.81, without the Stericycle transaction and integration costs, the loss on early extinguishment of "
                  "debt, collective bargaining agreement costs and the loss from asset impairments and other, the Q4 2024 release",
            2025: "FY2025 $7.50, GAAP $6.70, without the Stericycle transaction and integration costs and the loss from asset impairments and "
                  "other (the suspended plastic film recycling business, an accelerated landfill closure, a goodwill impairment), the Q4 2025 "
                  "release"}
# the earlier years' texts, as the FY2020 vintage states them, one per year
_inner = re.search(r"from the Q4 2018 release 'As adjusted amounts': (.*?); the ACN rule\)", v20["normalization"]).group(1)
OLD_TEXT = dict((int(t[2:6]), t) for t in re.split(r"; (?=FY20\d\d \$)", _inner))
assert sorted(OLD_TEXT) == list(range(2011, 2021)), sorted(OLD_TEXT)


def normalization(last, first):
    texts = {**OLD_TEXT, **ADJ_TEXT}
    adj = "; ".join(texts[y] for y in sorted(texts) if first <= y <= last)
    return ("diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding "
            "only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted', from the Q4 2013 "
            "release 'Adjusted net income and diluted EPS', from the Q4 2018 release 'As adjusted amounts': " + adj + "; the ACN rule)"
            "; the ten fiscal years to the latest one; every 10-K from FY2021 reserves Item 6, so each vintage's three latest years "
            "from its statements of operations, earlier years from the latest earlier vintage")


def vintage_stats(k):
    rv, _ = row(D[k], r"(Total )?[Oo]perating revenues", SOO, n=3)
    oi, _ = row(D[k], r"Income from operations", SOO, n=3)
    pti, _ = row(D[k], r"Income before income taxes", SOO, n=3)
    tax, _ = row(D[k], r"(Provision for income taxes|Income tax expense( \(benefit\))?)", SOO, n=3)
    cfa = r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    cfo, _ = row(D[k], r"Net cash provided by operating activities", cfa, n=3)
    cx, _ = row(D[k], r"Capital expenditures", cfa, n=3)
    rp, _ = row(D[k], r"Common stock repurchases?( program)?", cfa, n=3)
    assert rv[0] == ITEM6[int(k[1:])]["rev"][int(k[1:])], k
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "cfo": cfo, "capex": [abs(x) for x in cx], "repurchase": [abs(x) for x in rp]}


def groups(k):
    """FY2021-FY2022: gross revenues by line of business (MD&A's table of 'The mix of operating revenues from our major lines of
    business'; intercompany eliminations left out), the last year and the one before. From the FY2023 10-K the table is by reportable
    segment with gross, intercompany and net columns for each year: the segments' net operating revenues (they sum to the total), the
    last year against the year before; a segment with no prior year (Healthcare Solutions in 2024) has no change."""
    ls = lines(D[k])
    fy = int(k[1:])
    i = next(j for j, l in enumerate(ls) if "The mix of operating revenues from our major lines of business" in l)
    if fy <= 2022:
        i = next(j for j in range(i, len(ls)) if re.match(r"^Total [Cc]ollection \|", ls[j]))
        out = []
        for l in ls[i:]:
            cells = cells_of(l)
            cells[0] = re.sub(r" \([a-z]\)$", "", cells[0])
            if cells[0] in ("Intercompany", "Total"):
                break
            v = [num(c) for c in cells[1:]]
            assert len(v) == 3, l
            CHECK.setdefault(D[k], []).append(l)
            out.append(["Collection" if cells[0].lower() == "total collection" else cells[0], round(v[0] / 1000, 3), pct1(v[1], v[0])])
        assert [g[0] for g in out] == ["Collection", "Landfill", "Transfer", "Recycling", "Other"], (k, out)
        return out, f"FY{fy % 100:02d} gross revenues by line of business (FY{fy} 10-K, MD&A; intercompany eliminations left out)"
    seg = r"^(Total Collection and Disposal|Recycling Processing and Sales|(WM )?Renewable Energy|(WM )?Healthcare Solutions|Corporate and Other)"

    def block(y, nxt):
        a = next(j for j in range(i, len(ls)) if re.match(rf"^{y} \|", ls[j]))
        b = next((j for j in range(a + 1, len(ls)) if re.match(rf"^{nxt} \|", ls[j])), len(ls))
        res, tot = {}, None
        for l in ls[a:b]:
            cells = cells_of(l)
            name = re.sub(r"\s*\([a-z]\)(\([a-z]\))?$", "", cells[0])
            if re.match(seg, name) or name == "Total":
                v = [num(c) for c in cells[1:]]
                assert len(v) == 3, l
                net = v[2] if v[1] < 0 else v[0]          # FY2023: gross, (intercompany), net; from FY2024: net, intercompany, gross
                assert abs(abs(v[1]) + net - (v[0] if v[1] < 0 else v[2])) < 0.5, l
                CHECK.setdefault(D[k], []).append(l)
                if name == "Total":
                    tot = net
                    break
                res[re.sub(r"^WM ", "", name.replace("Total ", ""))] = net
        assert tot is not None and abs(sum(res.values()) - tot) < 0.5, (k, y, res, tot)
        return res, tot

    cur, tot = block(fy, fy - 1)
    prv, _ = block(fy - 1, fy - 2)
    assert tot == ITEM6[fy]["rev"][fy], (k, tot)
    out = [[nm, round(v / 1000, 3), pct1(prv[nm], v) if prv.get(nm) else None] for nm, v in cur.items()]
    return out, (f"FY{fy % 100:02d} net operating revenues by reportable segment (FY{fy} 10-K, MD&A; the segments sum to the total)")


LEAD = {"F2021": "We are North America’s leading provider of comprehensive waste management environmental services"}
for k in ("F2022", "F2023", "F2024", "F2025"):
    LEAD[k] = "We are North America’s leading provider of comprehensive environmental solutions"
WEAK = ("A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which negatively "
        "impacts the ability to grow through new business or service upgrades, and may result in customer turnover and reduction in "
        "customers’ waste service needs.")
# ENERGY_TRANSITION (live 2015-12-12, scoped to oil, gas and coal reserves and refining): out of scope since the FY2018 10-K (the holder of
# no reserves, the TRGP and OKE reading). The FY2021 and FY2022 10-Ks describe disposal services for customers engaged in oil and gas
# exploration and production: a customer exposure, not reserves, quoted (text only); no 10-K of the range says Waste Management holds oil
# and gas producing properties (asserted)
OG_CUST = {"F2021": "Our EES business provides specialized environmental management and disposal services for fluids used and wastes "
                    "generated by customers engaged in oil and gas exploration and production, and these disposal services include use of "
                    "underground injection wells.",
           "F2022": "Our Sustainability and Environmental Services business provides specialized environmental management and disposal "
                    "services for fluids used and wastes generated by customers engaged in oil and gas exploration and production, and these "
                    "disposal services include use of underground injection wells."}
GHG = {"F2021": ("The impact of climate change, and the adoption of climate change legislation or regulations restricting emissions of "
                 "greenhouse gases, could increase our costs to operate.")}
for k in ("F2022", "F2023", "F2024", "F2025"):
    GHG[k] = ("The impact of climate change, and the adoption of climate change legislation or regulations restricting emissions of GHGs, "
              "could increase our costs to operate.")
# the 10-Ks' own words on a live theme's subject (text only): cloud computing (its own systems; CLOUD is scoped to on-premise hardware
# and data centers), e-commerce (packaging demand for recycled materials; ECOMMERCE is scoped to physical retail), electric vehicles (its
# own fleet and the EPA standards; EV is scoped to ICE powertrains, auto parts suppliers and fuel retail) and, new, artificial
# intelligence (its own adoption and a cybersecurity risk; GENAI, live 2022-11-30, is scoped to software seats, IT services and BPO
# hours, professional information, search, education content and mobility). No 10-K names GLP-1 drugs, obesity, cryptocurrency or
# streaming (asserted)
CLOUD_W = {"F2021": "Additionally, our implementation of the ERP/HCM system involves greater utilization of third-party “cloud” computing "
                    "services in connection with our business operations.",
           "F2022": "These systems increase our utilization of, and dependance on, third-party “cloud” computing services in connection "
                    "with our business operations.",
           "F2023": "These systems increase our utilization of, and dependance on, third-party “cloud” computing services in connection "
                    "with our business operations.",
           "F2024": "Systems that increase our utilization of, and dependency on, third-party cloud computing services, and digital "
                    "platforms to accommodate work-from-home arrangements, also increase various technology risks",
           "F2025": "Systems that increase our utilization of, and dependency on, third-party cloud computing services and digital platforms "
                    "also increase various technology risks"}
ECOM_W = {"F2021": "Demand for recycled materials strengthened in the back-half of 2020 and continued in 2021, outpacing supply, driven by "
                   "the growth in e-commerce, businesses re-opening, and manufacturers committing to use more recycled content in their "
                   "packaging.",
          "F2022": "Demand for recycled materials strengthened through 2021 and into early 2022, primarily driven by the growth in "
                   "e-commerce, businesses re-opening, and manufacturers committing to use more recycled content in their packaging."}
EV_HD = ("Although current options for heavy-duty electric vehicles lack sufficient range and proven experience for our operations, we are "
         "proactively engaging in pilots of electric powered heavy-duty vehicles and anticipate that we could redirect future planned "
         "capital investments in our fleet toward these assets when the vehicles prove economically and operationally viable.")
EV_W = {"F2021": EV_HD, "F2022": EV_HD, "F2023": EV_HD,
        "F2024": "For example, in April 2024, the EPA established new GHG emissions standards applicable to heavy-duty vehicles that rely on "
                 "increased deployment of electric vehicles to meet declining emissions targets.",
        "F2025": "For example, in April 2024, the EPA established new GHG emissions standards applicable to heavy-duty vehicles that rely on "
                 "increased deployment of electric vehicles to meet declining emissions targets; however, the current administration has "
                 "signaled its intent to withdraw these regulations."}
AI_W = {"F2022": "Certain new technologies, such as use of autonomous vehicles, remote-controlled equipment, virtual reality, automation and "
                 "artificial intelligence, present new and significant cybersecurity safety risks that must be analyzed and addressed "
                 "before implementation.",
        "F2023": "AI could disrupt certain aspects of our business and evolve use of technology in ways that are not yet known.",
        "F2024": "Artificial intelligence could disrupt certain aspects of our business and change use of technology in ways that are not yet "
                 "known.",
        "F2025": "Artificial intelligence could disrupt certain aspects of our business and change use of technology in ways that are not yet "
                 "known."}
STERI = {"F2024": "On November 4, 2024, we completed our acquisition of all outstanding shares of Stericycle, Inc.",
         "F2025": "The acquisition provides a complementary business platform in medical waste, a sector with attractive near- and "
                  "long-term growth dynamics, and in secure information destruction services to further our leading suite of comprehensive "
                  "waste and environmental solutions."}


def why(k):
    lo = joined(D[k]).lower()
    assert "cyclical" not in lo, (k, "a 10-K that calls the business cyclical")   # DURABLE (the MU rule)
    for w in ("amazon", "streaming", "cord-cutting", "crypto", "bitcoin", "blockchain", "digital asset", "glp-1", "obesity",
              "semaglutide", "weight loss", "generative"):
        assert w not in lo, (k, w, "a 10-K that names a live theme's subject: decide its reading first")
    assert "interests in oil and gas" not in lo and "oil and gas producing propert" not in lo, (k, "oil and gas interests held")
    if k not in OG_CUST:
        assert "exploration and production" not in lo, k
    if k not in ECOM_W:
        assert "e-commerce" not in lo, k
    if k not in AI_W:
        assert "artificial intelligence" not in lo, k
    q = [quote(D[k], LEAD[k]), quote(D[k], WEAK)]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{k[1:]} 10-K's own words; no WM 10-K of FY2006-FY{k[1:]} calls the business "
                                            "cyclical, so DURABLE, the MU rule)")


DIV10K = {"F2021": ("In December 2021, we announced that our Board of Directors expects to increase the quarterly dividend from $0.575 "
                    "to $0.65 per share for dividends declared in 2022, which is a 13.0% increase from the quarterly dividends we "
                    "declared in 2021.", 0.65),
          "F2022": ("In December 2022, we announced that our Board of Directors expects to increase the quarterly dividend from $0.65 "
                    "to $0.70 per share for dividends declared in 2023, which is a 7.7% increase from the quarterly dividends we "
                    "declared in 2022.", 0.70),
          "F2023": ("In December 2023, we announced that our Board of Directors expects to increase the quarterly dividend from $0.70 "
                    "to $0.75 per share for dividends declared in 2024, which is a 7.1% increase from the quarterly dividends we "
                    "declared in 2023.", 0.75),
          "F2024": ("In December 2024, we announced that our Board of Directors expects to increase the quarterly dividend from $0.75 "
                    "to $0.825 per share for dividends declared in 2025, which is a 10% increase from the quarterly dividends we "
                    "declared in 2024.", 0.825),
          "F2025": ("In December 2025, we announced that our Board of Directors expects to increase the quarterly dividend from $0.825 "
                    "to $0.945 per share for dividends declared in 2026, which is a 14.5% increase from the quarterly dividends we "
                    "declared in 2025.", 0.945)}
BL_STERI = ("solid waste collection, transfer, landfill disposal and recycling, in the United States and Canada, and from 2024-11-04 the "
            "acquired Stericycle's regulated medical waste and secure information destruction services (Healthcare Solutions)")

V = []
eps, eps_src = dict((int(y), v) for y, v in v20["eps_normalized"].items()), dict((int(y), s) for y, s in v20["eps_sources"].items())
rev, rev_src = dict((int(y), v) for y, v in v20["revenue_usd_b"].items()), dict((int(y), s) for y, s in v20["revenue_sources"].items())
sh, sh_src = dict((int(y), v) for y, v in v20["diluted_shares_m"].items()), dict((int(y), s) for y, s in v20["shares_sources"].items())
for k in TENK:
    fy = int(k[1:])
    for y, r in ITEM6[fy]["rev"].items():
        rev[y], rev_src[y] = round(r / 1000, 6), SID[k]
    for y, s_ in ITEM6[fy]["sh"].items():
        sh[y], sh_src[y] = s_, SID[k]
    for y in ADJ:                                         # the company's figures in every vintage that holds the year
        if y <= fy:
            eps[y], eps_src[y] = ADJ[y], SID[f"Q4 {y}"]
    keep = lambda d: {str(y): d[y] for y in sorted(d) if fy - 10 < y <= fy}        # the ten fiscal years to the latest one
    first = min(int(y) for y in keep(eps))
    st = vintage_stats(k)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    dq, dqq = DIV10K[k]
    srcs = {SID[k]} | set(keep(eps_src).values()) | set(keep(rev_src).values()) | set(keep(sh_src).values())
    grp, grp_basis = groups(k)
    rec = {
        "published": SOURCES[SID[k]]["published"], "sources": sorted(srcs, key=lambda s: -int(s[2:])),
        "company": "Waste Management, Inc.", "exchange": "NYSE", "symbol": "WM",
        "business_line": v20["business_line"] if fy < 2024 else BL_STERI,
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep(eps)},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src),
        "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": keep(rev), "revenue_sources": keep(rev_src),
        "diluted_shares_m": keep(sh), "shares_sources": keep(sh_src),
        "shares_note": v20["shares_note"],
        "normalization": normalization(fy, first),
        "pe_window_start": v20["pe_window_start"],
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} income from operations ${st['oi'][0]:,.0f}M / operating revenues "
                                   f"${st['rev'][0]:,.0f}M (FY{fy} 10-K), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.0f}M / operating revenues ${st['rev'][0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense ${st['tax'][0]:,.0f}M / income before income taxes ${st['pti'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "dividend_annual": round(dqq * 4, 2),
        "dividend_note": f"${dqq:.4g} a quarter, ${dqq * 4:.2f} a year: '" + quote(D[k], dq) + f"' (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.0f}M less capital expenditures ${st['capex'][0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"common stock repurchases ${st['repurchase'][0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": grp, "groups_basis": grp_basis,
        "margin_signal_name": v20["margin_signal_name"],
        "kind": "DURABLE", "kind_text": v20["kind_text"],
        "why": why(k),
        "ghg_quote": quote(D[k], GHG[k]),
        "cloud_words": quote(D[k], CLOUD_W[k]),
        "ev_quote": quote(D[k], EV_W[k]),
    }
    if k in OG_CUST:
        rec["og_customers_quote"] = quote(D[k], OG_CUST[k])
    if k in ECOM_W:
        rec["ecommerce_words"] = quote(D[k], ECOM_W[k])
    if k in AI_W:
        rec["ai_words"] = quote(D[k], AI_W[k])
    if k in STERI:
        rec["acquisition_note"] = f"Stericycle (acquired 2024-11-04): '" + quote(D[k], STERI[k]) + f"' (FY{fy} 10-K)"
    V.append(rec)
assert V[-1]["eps_normalized"] == {"2016": 2.91, "2017": 3.22, "2018": 4.2, "2019": 4.4, "2020": 4.03, "2021": 4.84, "2022": 5.59,
                                   "2023": 6.19, "2024": 7.23, "2025": 7.5}, V[-1]["eps_normalized"]
assert V[0]["eps_normalized"]["2012"] == 2.08 and "2011" not in V[0]["eps_normalized"]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (after the year end)",
        4: "Q1 print (late April)"}
SOO_R = r"(?i)^(Condensed )?Consolidated Statements of Operations$"
BASE_NOTE = "adjusted to exclude the impacts of divestitures"     # the revenue table's footnote: the total company base


def rt(p, label, anchor):
    """A revenue-table row after `anchor`: its cells after the label (a split negative percentage joined), and the row's text."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) >= 2:
            CHECK.setdefault(p, []).append(ls[k])
            return cells[1:], ls[k]
    raise AssertionError((os.path.basename(p), label, anchor))


def prt(quarter, fy, q, release):
    acc, p, sid = REL[quarter], R[quarter], SID[quarter]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Waste Management {quarter} results (8-K exhibit 99.1)", "url": url(acc),
                    "supports": f"{quarter}: operating revenues, income from operations, income before income taxes, diluted EPS, diluted "
                                "shares, the collection and disposal yield and the volume change"}
    # the releases moved after the close from Q1 2023 (the AVGO, CRM, SCHW and NEM rule: they count from the next trading day)
    assert ("before the open" in when) == (quarter in ("Q4 2021", "Q1 2022", "Q2 2022", "Q3 2022", "Q4 2022")), (quarter, when)
    rv, t_rv = row(p, r"Operating revenues", SOO_R)
    oi, t_oi = row(p, r"Income( \(loss\))? from operations", SOO_R)
    pti, t_pt = row(p, r"Income( \(loss\))? before income taxes", SOO_R)
    eps, t_e = row(p, r"Diluted earnings( \(loss\))? per common share", SOO_R)
    shr, t_s = row(p, r"(Weighted average )?[Dd]iluted common shares outstanding", SOO_R)
    if any(re.search(r"(?i)Balance Sheets$", l) for l in lines(p)):
        cash, t_c = row(p, r"Cash and cash equivalents", r"(?i)Balance Sheets$")
        cash_lab = "cash and cash equivalents"
    else:                           # the Q4 2024 release prints no balance sheet: the cash flow statement's end-of-period balance
        cash, t_c = row(p, r"Cash, cash equivalents and restricted cash and cash equivalents at end of period", r"(?i)Statements of Cash Flows")
        cash_lab = "cash, cash equivalents and restricted cash and cash equivalents (the release prints no balance sheet)"
    assert len(rv) == (2 if q == 1 else 4) and len(eps) == len(rv) and len(shr) == len(rv), (quarter, rv, eps, shr)
    # the 'Internal Revenue Growth' table: the total company base is the year-ago revenues 'adjusted to exclude the impacts of
    # divestitures' (the footnote, asserted), so every print carries that base ('yield_base_m', as from Q2 2018)
    anchor = r"^Internal Revenue Growth$"
    c_cd, t_y = rt(p, r"(?i)Collection and disposal", anchor)
    c_v, t_v = rt(p, r"Volume\s*(\([a-z]\))?", anchor)
    c_d, t_d = rt(p, r"Divestitures", anchor)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when}
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    camt, crel = num(c_cd[0]), num(c_cd[1])
    vamt, vol = num(c_v[0]), num(c_v[1])
    dv = num(c_d[0])
    assert BASE_NOTE in joined(p), (quarter, "the release states its total company base")
    base = rv[1] + dv
    assert half_up1(vamt / base * 100) == vol or abs(vamt / base * 100 - vol) < 0.06, (quarter, vamt, vol, base)
    yld = half_up1(camt / base * 100)
    raw = {"yield_pct": yld, "vol_pct": vol, "cd_yield_m": camt, "cd_yield_related_pct": crel}
    if base != rv[1]:
        raw.update(yield_base_m=base, divested_m=-dv)
    d["raw"] = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": shr[0], **raw}
    d["rows"] = {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "cash": t_c, "yield": t_y,
                 "volume": t_v}
    if "yield_base_m" in raw:
        d["rows"]["divestitures"] = t_d
    r = d["raw"]
    ynote = (f"internal revenue growth from yield on collection and disposal {yld:+.1f}% of total company revenues (the line's "
             f"${camt:,.0f}M over the year-ago quarter's ${rv[1]:,.0f}M"
             + (f" less the ${-dv:,.0f}M of divested businesses' revenues, the base of the release's total company column"
                if base != rv[1] else "")
             + f"; the release prints it as {crel:.1f}% of the related business revenues, its headline)")
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "yield_pct": yld, "vol_pct": vol,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"operating revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "yield_note": ynote,
              "vol_note": (f"internal revenue growth from volume {vol:+.1f}% (the revenue table, total company"
                           + (", on the year-ago revenues less divestitures" if base != rv[1] else "") + ")"),
              "margin_note": f"income from operations ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M",
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP)",
              "cash_note": f"{cash_lab} ${cash[0]:,.0f}M at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    return d


for quarter, rel in (("Q4 2021", "Feb 2"), ("Q1 2022", "Apr 26"), ("Q2 2022", "Jul 27"), ("Q3 2022", "Oct 26"), ("Q4 2022", "Feb 1"),
                     ("Q1 2023", "Apr 26"), ("Q2 2023", "Jul 25"), ("Q3 2023", "Oct 24"), ("Q4 2023", "Feb 12"), ("Q1 2024", "Apr 24"),
                     ("Q2 2024", "Jul 24"), ("Q3 2024", "Oct 28"), ("Q4 2024", "Jan 29"), ("Q1 2025", "Apr 28"), ("Q2 2025", "Jul 28"),
                     ("Q3 2025", "Oct 27"), ("Q4 2025", "Jan 28"), ("Q1 2026", "Apr 28"), ("Q2 2026", "Jul 28"), ("Q3 2026", "Oct 27")):
    qn, y = int(quarter[1]), int(quarter[3:])
    prt(quarter, y, qn, rel)
# the volume line's scope, as the releases state it: from Q4 2021 the renewable energy revenue changes are split between yield ('Fuel
# surcharges and other') and volume (before, all in collection and disposal volume), and from Q4 2025 Healthcare Solutions' internal growth
# is a row of its own, outside the volume row (a seam in the volume signal, as published; the collection and disposal yield is unchanged)
VOL_SEAM = {"Q4 2021": quote(R["Q4 2021"], "Beginning in the fourth quarter of 2021, changes in the Company’s renewable energy revenue are "
                             "reflected as components of the changes in revenue attributable to yield (included in “Fuel & Other”) and "
                             "volume.")}
for q in ("Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"):
    c_h, t_h = rt(R[q], r"Healthcare Solutions\s*(\([a-z]\))?", r"^Internal Revenue Growth$")
    VOL_SEAM[q] = t_h
for q in REL:
    if q not in VOL_SEAM:
        assert not re.search(r"(?m)^Healthcare Solutions", "\n".join(lines(R[q])[next(i for i, l in enumerate(lines(R[q]))
                                                                                       if l == "Internal Revenue Growth"):][:20])), q
pq = next(x for x in PR if x["quarter"] == "Q4 2021")
pq["vol_note"] += ("; from this release the renewable energy revenue changes are split between yield and volume: '"
                   + VOL_SEAM["Q4 2021"] + "'")
for x in PR:
    if x["quarter"] in VOL_SEAM and x["quarter"] != "Q4 2021":
        x["vol_note"] += "; Healthcare Solutions' internal growth is a row of its own, outside the volume row"
# each print's year-ago quarter agrees with the print the sheet already holds for that quarter (no recast of a print in 2022-2026)
allp = {p["quarter"]: p for p in old["prints"] + PR}
for p in PR:
    ya = allp.get(f"Q{p['q']} {p['fy'] - 1}")
    assert ya, p["quarter"]
    assert (ya["raw"]["rev_m"], ya["raw"]["eps_q"], ya["raw"]["oi_m"]) == (p["raw"]["rev_prior_m"], p["raw"]["eps_q_prior"],
                                                                          p["raw"]["oi_prior_m"]), (p["quarter"], "recast")

# a Q4 print's full year (the release's annual statements and its adjusted EPS) extends the history until the 10-K (the ACN rollover
# rule): the FY2021, FY2022, FY2024 and FY2025 10-Ks follow the first weekly date after their Q4 release
def fy_actual(quarter, fy):
    p = R[quarter]
    sel = lambda lab: (lambda v: (v[0][2:], v[1]))(row(p, lab, SOO_R, n=4))
    rv, t1 = sel(r"Operating revenues")
    oi, t2 = sel(r"Income( \(loss\))? from operations")
    pti, t3 = sel(r"Income( \(loss\))? before income taxes")
    tax, t4 = sel(r"Income tax expense( \(benefit\))?")
    shr, t5 = sel(r"Weighted average diluted common shares outstanding")
    cfa = r"(?i)Statements of Cash Flows"
    cfo, t6 = row(p, r"Net cash provided by operating activities", cfa, n=2)
    cx, t7 = row(p, r"Capital expenditures", cfa, n=2)
    rp, t8 = row(p, r"Common stock repurchases?( program)?", cfa, n=2)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp = next(x for x in PR if x["quarter"] == quarter)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": ADJ[fy], "eps_gaap": ITEM6[fy]["eps"][fy], "revenue_usd_b": round(rv[0] / 1000, 6),
        "diluted_shares_m": shr[0], "margin": m(oi[0], rv[0]),
        "margin_note": f"FY{fy % 100:02d} income from operations ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "pretax_margin": m(pti[0], rv[0]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.0f}M / income before income taxes ${pti[0]:,.0f}M (the {quarter} release)",
        "sales_growth": pct1(rv[1], rv[0]), "fcf_b": round((cfo[0] - abs(cx[0])) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${abs(cx[0]):,.0f}M (the {quarter} release)",
        "cash_return_text": f"common stock repurchases ${abs(rp[0]):,.0f}M in {fy} (the {quarter} release's statement of cash flows)",
        "rows": [t1, t2, t3, t4, t5, t6, t7, t8] + ADJ_ROWS[fy],
        "note": (f"the {quarter} release's full year, used until the year's 10-K is public; EPS the company's adjusted ${ADJ[fy]:.2f} "
                 f"(GAAP ${ITEM6[fy]['eps'][fy]:.2f})")}
    assert rv[0] == ITEM6[fy]["rev"][fy] and shr[0] == ITEM6[fy]["sh"][fy], (quarter, rv, shr)
    tk = SOURCES[SID[f"F{fy}"]]["published"]
    assert pp["published"] <= tk, (quarter, tk)
    return [d for d in TDAYS if pp["published"] < d < tk]


GAP = {fy: fy_actual(f"Q4 {fy}", fy) for fy in (2021, 2022, 2023, 2024, 2025)}
print("trading days between each Q4 print and its 10-K:", {k: (v[0], v[-1], len(v)) if v else () for k, v in GAP.items()})

# ── EPS guides: none. No release or other 8-K of the range gives a full-year EPS figure, range or growth rate (asserted: every 'per
# diluted share' and 'EPS' in the releases is a reported figure, the ITC benefit of Q1 2024 or the non-GAAP measures paragraph), so the
# last full year's adjusted EPS stands on every date (the rollover rule, as for FY2020-FY2021) ──
EG = []
for q, p in R.items():
    t = joined(p)
    for s_ in re.findall(r"[^.]*(?:per diluted share|\bEPS\b)[^.]*", t):
        ok = ("Diluted EPS" in s_ or "To supplement its financial information" in s_ or (q == "Q1 2024" and "per diluted share benefit"
                                                                                           in s_) or s_.strip().isdigit())
        assert ok or not re.search(r"(?i)expect|guidance|outlook|project|anticipat", s_), (q, s_[:200])

# ── revenue guides: each outlook's total company revenue for the year, read as the forward revenue growth for BASE (method r2's revenue
# guide, as from the Q2 2020 release; 'rev_growth_guide'): a growth range or a figure stated alone (a point, the WM 2014-2017 point-guide
# rule: 'approximately 10%', 'about 6%'), and from the 2025 outlook a dollar range or figure read as growth on the last full year's
# operating revenues ('rev_guide_usd_b' with 'rev_base_usd_b', the UNH, LLY, HON and MMM rule; the builder re-derives it). Words that
# confirm a range ('on a path to comfortably achieve', 'at the high end of the guidance range') keep it. Acquisitions are in as each
# outlook states them (the 2022 raise excludes acquisitions not yet made; the 2025 range includes Stericycle, closed 2024-11-04). The
# adjusted operating EBITDA margin ranges are a measure the models do not use (display only, the TRGP rule, as in 2020), and the core
# price, yield and volume ranges stay components (the MSFT segment rule) ──
RG = []
REV_FY = lambda fy: ITEM6.get(fy, {}).get("rev", {}).get(fy) or next(x["fy_actual"]["revenue_usd_b"] * 1000 for x in PR
                                                                       if x.get("fy_actual", {}).get("fy") == fy)


def rguide(fy, quarter, s, lo, hi, note, usd=None):
    qt = quote(R[quarter], s)
    g = {"fy": fy, "published": SOURCES[SID[quarter]]["published"], "source": SID[quarter], "doc": f"{quarter} release",
         "rev_growth_guide": [lo, hi], "quote": qt, "note": note}
    if usd:
        base = REV_FY(fy - 1)
        g["rev_guide_usd_b"] = list(usd)
        g["rev_base_usd_b"] = round(base / 1000, 3)
        g["rev_growth_guide"] = [round((usd[0] / g["rev_base_usd_b"] - 1) * 100, 2), round((usd[1] / g["rev_base_usd_b"] - 1) * 100, 2)]
    RG.append(g)


rguide(2022, "Q4 2021", "Total Company revenue growth is expected to be 5.8% to 6.2%", 5.8, 6.2,
       "total company revenue growth on FY2021")
rguide(2022, "Q2 2022", "Total Company revenue growth in 2022 is expected to be approximately 10%, an increase of 400 basis points from the "
       "midpoint of prior guidance.", 10.0, 10.0, "raised, a figure stated alone (a point); '" + quote(
           R["Q2 2022"], "The Company’s revenue and operating EBITDA guidance provided above exclude incremental contributions from "
           "acquisitions.") + "'")
rguide(2023, "Q4 2022", "Total Company revenue is expected to grow between 4% and 5.5%", 4.0, 5.5, "total company revenue growth on FY2022")
rguide(2023, "Q2 2023", "Total Company revenue growth is expected to be between 3.25% and 4.25%, which is lower than prior expectations by "
       "100 basis points at the midpoint.", 3.25, 4.25, "lowered")
rguide(2024, "Q4 2023", "Total Company revenue is expected to grow between 6% and 7%.", 6.0, 7.0, "total company revenue growth on FY2023")
rguide(2024, "Q1 2024", "Revenue | 5% - 5.75% Growth from Prior Year | 6% - 7% Growth from Prior Year", 5.0, 5.75,
       "lowered: the 'Current Expectations' column of the release's 'UPDATED 2024 OUTLOOK' table")
rguide(2024, "Q3 2024", "The Company expects full year revenue growth to be about 6%, which is above the high end of prior guidance of 5.75%.",
       6.0, 6.0, "raised, a figure stated alone (a point)")
rguide(2025, "Q4 2024", "Revenue | $25,550 - $25,800 | Growth of 16.4%, including 5.7% organic growth and 10.7% acquisition growth", None,
       None, "a dollar range read as growth on FY2024's operating revenues (the release states 16.4% at the midpoint), Stericycle in as "
       "published", usd=(25.550, 25.800))
rguide(2025, "Q2 2025", "Total Company revenue is now expected to be between $25.275 and $25.475 billion.", None, None,
       "lowered, a dollar range read as growth on FY2024's operating revenues", usd=(25.275, 25.475))
rguide(2025, "Q3 2025", "Total Company revenue is now expected to be approximately $25.275 billion, which is at the low end of the Company’s "
       "prior guidance range.", None, None, "lowered, a figure stated alone (a point) read as growth on FY2024's operating revenues",
       usd=(25.275, 25.275))
rguide(2026, "Q4 2025", "Revenue | $26,425 - $26,625 | Growth of 5.2%", None, None,
       "a dollar range read as growth on FY2025's operating revenues (the release states 5.2% at the midpoint)", usd=(26.425, 26.625))
rguide(2026, "Q2 2026", "Revenue is now expected to be between $26.275 and $26.475 billion dollars, reflecting a reduction of approximately "
       "0.6% compared to the prior outlook", None, None, "lowered, a dollar range read as growth on FY2025's operating revenues",
       usd=(26.275, 26.475))
for g in RG:                       # the releases' own midpoint growth where they state it agrees with the derived range
    if g["doc"].startswith("Q4 2024"):
        assert round(sum(g["rev_growth_guide"]) / 2, 1) == 16.4, g
    if g["doc"].startswith("Q4 2025"):
        assert round(sum(g["rev_growth_guide"]) / 2, 1) == 5.2, g

# guide words and display-only outlooks, quoted in their print's guide text (text only; words keep the last numeric range)
WORDS = {"Q4 2021": ("Adjusted operating EBITDA is expected to be in the range of $5.325 to $5.425 billion for the full year.",
                     "a measure the models do not use; no EPS guide for 2022: FY21's EPS stands"),
         "Q1 2022": ("our first quarter results put us on a path to comfortably achieve our full-year guidance",
                     "words: the Q4 2021 revenue range stands"),
         "Q3 2022": ("Our operational performance puts us on track to achieve the higher full-year outlook we provided last quarter",
                     "words: the Q2 2022 revenue figure stands"),
         "Q4 2022": ("We expect operational efficiencies and management of discretionary costs, combined with our revenue growth, to deliver "
                     "40-80 basis points of adjusted operating EBITDA margin expansion in 2023", "an operating EBITDA margin, a measure the "
                     "models do not use (display only, the TRGP rule): no guided margin step; no EPS guide for 2023: FY22's EPS stands"),
         "Q1 2023": ("keeping us on track to achieve the full-year guidance provided at the end of January",
                     "words: the Q4 2022 revenue range stands"),
         "Q3 2023": ("giving us confidence in our ability to deliver on the guidance we communicated in July",
                     "words: the Q2 2023 revenue range stands"),
         "Q4 2023": ("Adjusted operating EBITDA margin is expected to be in the range of 29.0% and 29.4%, expanding 30 basis points at the "
                     "midpoint of the range.", "a measure the models do not use: no guided margin step; no EPS guide for 2024"),
         "Q2 2024": ("we are confident that we are on track to meet or exceed the midpoint of our full-year financial outlook that we "
                     "provided in April", "words: the Q1 2024 revenue range stands; the release's supplemental Stericycle presentation "
                     "(exhibit 99.2) gives the pending acquisition's own long-term outlook, which adds nothing (a pending deal)"),
         "Q4 2024": ("Adjusted operating EBITDA margin(a) | 29.2%-29.7% | WM Legacy Business expected to achieve 30.7% and WM Healthcare "
                     "Solutions expected to achieve 17.6%", "a measure the models do not use: no guided margin step; no EPS guide for "
                     "2025"),
         "Q1 2025": ("give us confidence we are on pace to achieve our 2025 outlook", "words: the Q4 2024 revenue range stands"),
         "Q4 2025": ("Adjusted operating EBITDA margin(a) | 30.8%-31.0% | Expansion of 30 basis points on a comparable basis",
                     "a measure the models do not use: no guided margin step; no EPS guide for 2026"),
         "Q1 2026": ("The Company Reaffirms its Full-Year Financial Outlook", "words: the Q4 2025 revenue range stands"),
         "Q3 2026": ("The Company expects to achieve its full-year financial guidance, with revenue expected to be at the high end of the "
                     "guidance range of $26.275 to $26.475 billion", "words: the Q2 2026 revenue range stands")}
for q, (s_, why_) in WORDS.items():
    pp = next(x for x in PR if x["quarter"] == q)
    pp["guide_words_note"] = f"the {q} release: '" + quote(R[q], s_) + f"' ({why_})"

# ── dividends: the quarterly rate each Q4 release first states (the December announcements the 10-Ks mention were not filed) ──
DV = []
for q, a in (("Q4 2021", 2.60), ("Q4 2022", 2.80), ("Q4 2023", 3.00), ("Q4 2024", 3.30), ("Q4 2025", 3.78)):
    prev = {"Q4 2021": 0.30, "Q4 2022": 0.20, "Q4 2023": 0.20, "Q4 2024": 0.30, "Q4 2025": 0.48}[q]
    s_ = f"The Board of Directors has indicated its intention to increase the annual dividend by ${prev:.2f} per share to ${a:.2f}"
    qd = round(a / 4, 4)
    DV.append({"published": SOURCES[SID[q]]["published"], "quarterly": qd, "source": SID[q],
               "note": f"${qd:.4g} a quarter, ${a:.2f} a year: '" + quote(R[q], s_) + f"' (the {q} release)"})

# ── other 8-Ks: no print, no field. The Stericycle merger agreement and release (8-K and 8-K/A of 2024-06-05), its financing and
# exchange offer 8-Ks, the closing (2024-11-04), the sustainability investor event (2023-04-05) and the 2025 Investor Day (2025-06-24;
# their slides are images with no text layer, not read), the notes offerings, credit facilities, officers, by-laws and votes add no figure
# the models read; the Investor Day's 2027 estimates are mid-term (the LLY mid-term floor rule) and the Q4 2025 release says they are
# not reissued or affirmed ──
quote(path("0001104659-24-068410", "EX-99.1__*.rows.txt"), "Both WM and Stericycle remain confident in the strength of their businesses and "
      "expect to achieve previously announced full-year guidance, excluding the impacts of any transaction-related costs")
quote(path("0001104659-24-113690", "EX-99.1__*.rows.txt"), "Beginning on November 4, 2024, Stericycle stock will no longer be traded on "
      "the NASDAQ.")
quote(R["Q4 2025"], "The Investor Day estimates spoke only as of the date issued and are not reissued or affirmed.")

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides", "dividends", "guides"):
    assert all(x["published"] <= "2021-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["guides"] = old["guides"] + RG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_wm_1417.py (2014-2017) and gen_wm_1821.py (2018-2021)",
                                "gen_wm_1417.py (2014-2017), gen_wm_1821.py (2018-2021) and gen_wm_2226.py (2022-2026)")
assert "gen_wm_2226.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in old:
    if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "guides", "_doc"):
        assert f[k] == old[k], k
for k in ("history_vintages", "prints", "eps_guides", "dividends", "guides"):
    assert f[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wm_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(RG)} revenue guides, +{len(DV)} dividends, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["yield_pct"], p["raw"]["cd_yield_related_pct"], p["vol_pct"], p["opm_bp"],
          p["ptm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["dividend_annual"], v["groups"])
for g in EG + RG:
    print(g["fy"], g["published"], g["doc"], g.get("eps_guide") or g.get("rev_growth_guide"), g.get("rev_guide_usd_b"))
