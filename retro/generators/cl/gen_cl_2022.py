#!/usr/bin/env python3
"""Extend retro/facts/CL.json with 2022-2026 (filings accepted 2022-01-28 to 2026-10-30), asserting that every earlier fact is unchanged.
Same discipline as gen_cl_2018.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own filing.
Only filings accepted on or before 2026-12-18 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 21665 <dir>
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/cl/gen_cl_2022.py --filings <dir> --facts-in <the 2008-2021 sheet> [--out retro/facts/CL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cl_2022.json

--facts-in is the 2008-2021 sheet gen_cl_2018.py writes (default: retro/facts/CL.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "CL 2022-2026".
"""
import argparse
import copy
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
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 21665
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "CL.json"), encoding="utf-8"))
f = copy.deepcopy(old)
assert max(p["published"] for p in old["prints"]) == "2021-10-29" and len(old["history_vintages"]) == 18, "--facts-in must be the 2008-2021 sheet"
FY20 = old["history_vintages"][-1]


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE|FN|F\d)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| (?:\)%?|%\))", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\$?\(?[+-]?[\d,]+(\.\d+)? ?%?\)? ?%?$|^[—–-] ?%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
        i0 = i if a == anchor else i0
    stop = r"Table \d+$" if anchor and anchor.startswith("^Table ") else None
    seen = 0
    for k in range(i, len(lines)):
        if stop and lines[k] != lines[i0] and re.match(stop, lines[k]):        # never past the anchored table
            break
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z"):
        when = f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
        day = r[0]
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources, in the order they were filed ──
SID, PUB, F = {}, {}, {}


def add(key, acc, pat, title, supports):
    sid = f"CL{101 + len(SID)}"
    assert sid not in old["sources"] and f"CL{100 + len(SID)}" in {**old["sources"], **SOURCES}
    src(sid, acc, title, supports)
    SID[key], PUB[key], F[key] = sid, SOURCES[sid]["published"], path(acc, pat)


def release(q, acc, extra="", pat="EX-99__*.rows.txt"):
    add(q, acc, pat, f"Colgate-Palmolive {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the income statement, the figures excluding the items the company lists, the components of the sales change, the "
        f"outlook{extra}")


def annual(y, acc):
    add(y, acc, "10-K__*.rows.txt", f"Colgate-Palmolive Company FY{y} 10-K", f"history vintage FY{y} ({y - 9}-{y})")


def quarterly(q, acc):
    add(q + " 10-Q", acc, "10-Q__*.rows.txt", f"Colgate-Palmolive {q} 10-Q", "the common stock dividend rate")


R24, R26 = "0000021665-24-000042", "0000021665-26-000010"
release("Q4 2021", "0001157523-22-000117")
annual(2021, "0000021665-22-000003")
release("Q1 2022", "0001157523-22-000509")
quarterly("Q1 2022", "0000021665-22-000010")
release("Q2 2022", "0001157523-22-000958")
release("Q3 2022", "0001157523-22-001421")
release("Q4 2022", "0001157523-23-000106")
annual(2022, "0000021665-23-000007")
release("Q1 2023", "0001157523-23-000642")
quarterly("Q1 2023", "0000021665-23-000016")
release("Q2 2023", "0001157523-23-001178")
release("Q3 2023", "0001157523-23-001562")
release("Q4 2023", "0001157523-24-000119")
annual(2023, "0000021665-24-000003")
release("Q1 2024", "0000021665-24-000014")
quarterly("Q1 2024", "0000021665-24-000015")
release("Q2 2024", "0000021665-24-000029")
release("Q3 2024", R24, "; exhibit 99.2: the segments recast from the third quarter of 2024", "EX-99.1__*.rows.txt")
release("Q4 2024", "0000021665-25-000005")
annual(2024, "0000021665-25-000008")
release("Q1 2025", "0000021665-25-000019")
quarterly("Q1 2025", "0000021665-25-000020")
release("Q2 2025", "0000021665-25-000040")
release("Q3 2025", "0000021665-25-000052")
release("Q4 2025", "0000021665-26-000003")
annual(2025, "0000021665-26-000006")
add("recast 2026", R26, "EX-99__*.rows.txt", "Colgate-Palmolive recast segment information (8-K Item 8.01, exhibit 99)",
    "2025 and 2024 net sales by operating segment, recast from the first quarter of 2026")
release("Q1 2026", "0000021665-26-000022")
quarterly("Q1 2026", "0000021665-26-000023")
release("Q2 2026", "0000021665-26-000041")
release("Q3 2026", "0000021665-26-000047")
assert [PUB[k] for k in PUB] == sorted(PUB.values())
QTRS = [k for k in SID if isinstance(k, str) and re.fullmatch(r"Q\d \d{4}", k)]
assert len(QTRS) == 20

# ── the income statement as reported (table 1: the quarter; table 2: the year), and the figures excluding the listed items ──
NI = r"Net income( \(loss\))? attributable to Colgate-Palmolive Company"


def reported(q, table):
    """This year and last year as reported."""
    p, tab, out, rows_ = F[q], rf"^Table {table}$", {}, []
    for k, rx in (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("gp", r"Gross profit"), ("oi", r"Operating profit( \(loss\))?(\*|\(\d\))?"),
                  ("pt", r"Income( \(loss\))? before income taxes"), ("tx", r"Provision for income taxes"), ("ni", NI), ("eps", r"Diluted( ?\(\d\))?")):
        out[k], t = row(p, rx, tab, n=2)
        rows_.append(t)
    out["sh"], t = row(p, r"Diluted( ?\(\d\))?", tab, after=r"^Average common shares outstanding", n=2)
    rows_.append(t)
    gm, _ = row(p, r"Gross profit margin", tab)
    om, _ = row(p, r"Operating profit margin", tab)
    for j in (0, 1):
        assert abs(out["rev"][j] - out["cogs"][j] - out["gp"][j]) < 1.01, (q, j)
        assert abs(out["gp"][j] / out["rev"][j] * 100 - gm[j]) < 0.0751 and abs(out["oi"][j] / out["rev"][j] * 100 - om[j]) < 0.0751, (q, j)
        assert abs(out["ni"][j] / out["sh"][j] - out["eps"][j]) < 0.0125, (q, j)
    return out, rows_


# where each release prints the reconciliation of its listed items: q -> (table of the quarter, table of the year)
XT = {q: (6 if q[:2] == "Q1" else 8, 9 if q[:2] == "Q4" else None) for q in QTRS}
NOITEMS = []


def table(p, k):
    """The lines of Table k (its continuation included)."""
    lines = text(p)[2]
    i = next(n for n, x in enumerate(lines) if x == f"Table {k}")
    j = next((n for n in range(i, len(lines)) if re.match(r"Table \d+", lines[n]) and lines[n] != f"Table {k}"), len(lines))
    return lines[i:j]


# each listed item: the label of its row -> the words of the notes
ITEM = {"Goodwill and indefinite-lived intangible impairment charges": "goodwill and indefinite-lived intangible impairment charges",
        "Goodwill and intangible assets impairment charges": "goodwill and intangible assets impairment charges",
        "Loss on early extinguishment of debt": "the loss on early extinguishment of debt",
        "Value-added tax matter in Brazil": "the benefit from a value-added tax matter in Brazil",
        "Global Growth and Efficiency Program": "the benefit resulting from the Global Growth and Efficiency Program",
        "Subsidiary and operating structure initiatives": "the benefit from subsidiary and operating structure initiatives",
        "Acquisition-related costs": "acquisition-related costs", "2022 Global Productivity Initiative": "the 2022 Global Productivity Initiative",
        "Gain on the sale of land in Asia Pacific": "the gain on the sale of land in Asia Pacific", "ERISA litigation matter": "the charge for an ERISA litigation matter",
        "Product recall costs": "product recall costs", "Foreign tax matter": "the charge for a foreign tax matter",
        "Strategic Growth and Productivity Program": "the Strategic Growth and Productivity Program"}
RP = "The restructuring program charges relate to the Strategic Growth and Productivity Program in 2025 and the 2022 Global Productivity Initiative in 2024."
SIGN = {"the benefit": -1, "the gain": -1}                 # a benefit or a gain is taken out of the pre-tax income, a charge put back


def listed(words):
    return "nothing (the release lists no item)" if not words else words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def excluding(q, k, s):
    """(cost of sales, operating profit, diluted EPS) x (this year, last year), excluding the items the release lists, and the items of each year.
    A measure or a year without any item has no reconciliation: its GAAP figure is the company's, and the release's own Base Business figures
    must say so."""
    p, tab, rows_, tl = F[q], rf"^Table {k}$", [], table(F[q], k)
    if any(x.startswith("Gross profit, non-GAAP") for x in tl):
        g, t = row(p, r"Gross profit, non-GAAP", tab, n=2)
        g0, _ = row(p, r"Gross profit, GAAP", tab, n=2)
        assert g0 == s["gp"][:2], (q, g0)
        rows_.append(t)
    else:
        assert not any(x.startswith("Gross profit") for x in tl), q
        g = s["gp"][:2]
        if k == XT[q][0]:                              # the headline gives one figure for both bases
            ln = next(x for x in text(p)[2] if re.match(r"•?GAAP Gross profit margin and Base Business Gross profit margin\*", x))
            m_ = re.search(r"(?:both )?(in|de)creased (\d+) basis points to ([\d.]+)%", ln)
            quote(p, ln[:m_.end()])
            assert abs(g[0] / s["rev"][0] * 100 - float(m_.group(3))) < 0.0501, q
            bp = round(g[0] / s["rev"][0] * 100 + 1e-9, 1) - round(g[1] / s["rev"][1] * 100 + 1e-9, 1)
            assert abs(bp * 100 - (1 if m_.group(1) == "in" else -1) * float(m_.group(2))) < 0.01, (q, bp)
        NOITEMS.append((q, k, "gross profit"))
    o, t_ = row(p, r"Operating profit( \(loss\))?, non-GAAP", tab)
    o0, _ = row(p, r"Operating profit( \(loss\))? ?, GAAP", tab)
    assert o0[:2] == s["oi"][:2], (q, o0)
    rows_.append(t_)
    e, items = [], []
    for y in (0, 1):                               # each year's statement is found by its own pre-tax income as reported
        at = [n for n, x in enumerate(tl) if x.startswith("As Reported GAAP |") and num(cells(x)[1]) == s["pt"][y]]
        if not at:
            assert o[y] == o0[y] and g[y] == s["gp"][y], (q, y)
            e.append(s["eps"][y])
            items.append([])
            NOITEMS.append((q, k, f"EPS, year {-y}"))
            continue
        assert len(at) == 1, (q, y, at)
        v0 = [num(c) for c in cells(tl[at[0]])[1:]]
        end = next(n for n in range(at[0], len(tl)) if tl[n].startswith("Non-GAAP |"))
        v = [num(c) for c in cells(tl[end])[1:]]
        assert len(v) == len(v0) and s["ni"][y] in v0 and v0[-1] == s["eps"][y], (q, v0)
        CHECK.setdefault(p, []).append(tl[end])
        got, pt = [], v0[0]
        for x in tl[at[0] + 1:end]:
            lab = re.sub(r" ?\(\d\)$", "", cells(x)[0])
            pt += num(cells(x)[1])
            CHECK[p].append(x)
            if lab == "Restructuring programs":
                quote(p, RP)
                yr = int(q[3:]) - y
                got.append({2025: ITEM["Strategic Growth and Productivity Program"], 2024: ITEM["2022 Global Productivity Initiative"]}[yr])
            else:
                got.append(ITEM[lab])
                sg = SIGN.get(" ".join(got[-1].split()[:2]), 1)
                assert num(cells(x)[1]) * sg >= 0 and num(cells(x)[-1]) * sg >= 0, (q, x)
        assert abs(pt - v[0]) < 1.01, (q, y, pt, v[0])
        e.append(v[-1])
        items.append(got)
        rows_.append(tl[end])
    v, _ = row(p, r"Base Business EPS \(diluted\)", nth=2 if q[:2] == "Q4" and k == XT[q][0] else 1)      # the summary's own two figures
    assert v[:2] == e, (q, v, e)
    return {"cogs": [round(s["rev"][j] - g[j], 1) for j in (0, 1)], "oi": o[:2], "eps": e, "items": items}, rows_


# the components of the sales change (the Total Company row). No release names a divestment, so 'volume' is the volume as reported; a release
# without an acquisition in the volume may print one volume column only
COLS = ("reported", "organic", "volume_reported", "organic_volume", "volume", "price", "fx")
FIVE = {("Q4 2024", 6), ("Q4 2024", 7), ("Q1 2025", 5), ("Q3 2026", 6)}
HEAD6 = "Region As Reported Sales Change Volume Volume Incentives Exchange"


def components(q, year=False):
    k = (5 if q[:2] == "Q1" else 6) + (1 if year else 0)
    five = (q, k) in FIVE
    v, t = row(F[q], r"Total Company( \(\d\))*(\(\d\))*", rf"^Table {k}$", n=5 if five else 6)
    tl = table(F[q], k)
    hd = next(i for i, x in enumerate(tl) if x.startswith("Region |"))
    h1, h2 = " ".join(cells(tl[hd - 1])), " ".join(cells(re.sub(r" ?\(\d\)", "", tl[hd])))
    if five:
        assert h1 == "Change Organic Trade Foreign" and h2 == "Region As Reported Sales Change Volume Incentives Exchange", (q, h1, h2)
        v = v[:2] + [v[2]] * 3 + v[3:]
    else:
        assert (h1, h2) in (("Change Organic As Reported Organic Trade Foreign", HEAD6), ("COMPONENTS OF SALES CHANGE", "Region Sales Change As Reported "
                            "Organic Sales Change As Reported Volume Organic Volume Pricing Coupons Consumer & Trade Incentives Foreign Exchange")), (q, h1, h2)
        v = v[:4] + [v[2]] + v[4:]
    notes = " ".join(tl[hd + 1:])
    assert not re.search(r"divest|sale of|exit", notes, re.I), q
    if v[2] != v[3]:                               # an acquisition stands between the two volumes, and the note names it
        assert re.search(r"The impact of the (previously disclosed )?acquisitions? of (the Prime100 )?pet food business(es)? on as reported volume was", notes), (q, notes)
    c = dict(zip(COLS, v))
    dec = int(q[3:]) >= 2024                       # one decimal from the Q1 2024 release, whose tables "may not sum due to rounding"
    if dec:
        assert "able may not sum due to rounding" in " ".join(tl), q
        CHECK[F[q]].append("Table may not sum due to rounding.")
    assert abs(c["organic_volume"] + c["price"] - c["organic"]) < (0.11 if dec else 0.01), (q, c)
    assert abs(c["volume_reported"] + c["price"] + c["fx"] - c["reported"]) < (0.31 if dec else 1.01), (q, c)
    return c, t


mg = lambda a_, b_: round(a_ / b_ * 100, 2)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
NOEX = "the release prints no volume excluding divested businesses, and its notes name no divestment, so the volume as reported stands"
PRINTS, ITEMS = [], {}
for q in QTRS:
    p, sid = F[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    s_, rows_ = reported(q, 1)
    ex, rx_ = excluding(q, XT[q][0], s_)
    c, ct = components(q)
    hl = re.findall(r"Net sales (?:in|de)creased [\d.]+%[,;] Organic sales\* (?:in|de)creased [\d.]+%|Net sales and Organic sales\* both increased [\d.]+%", text(p)[0])
    assert hl, q
    words = quote(p, hl[-1])                       # in a Q4 release the year's line comes first
    assert float(words.split()[-1][:-1]) * (-1 if "decreased" in words.split("Organic")[1] else 1) == c["organic"], (q, words, c)
    assert float(re.search(r"creased ([\d.]+)%", words).group(1)) * (-1 if "decreased" in words.split("Organic")[0] else 1) == c["reported"], (q, words, c)
    raw = {"rev_m": s_["rev"][0], "rev_prior_m": s_["rev"][1], "ex_rev_m": s_["rev"][0], "ex_rev_prior_m": s_["rev"][1],
           "ex_cogs_m": ex["cogs"][0], "ex_cogs_prior_m": ex["cogs"][1], "ex_oi_m": ex["oi"][0], "ex_oi_prior_m": ex["oi"][1],
           "eps_q": ex["eps"][0], "eps_q_prior": ex["eps"][1], "eps_gaap": s_["eps"][0], "eps_gaap_prior": s_["eps"][1],
           "dil_sh_m": s_["sh"][0], "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"],
           "ex_divest_pct": None, "organic_stated": c["organic"], "organic_volume_pct": c["organic_volume"], "volume_reported_pct": c["volume_reported"]}
    assert c["organic_volume"] <= c["volume"], q
    assert abs(pct1(raw["rev_prior_m"], raw["rev_m"]) - c["reported"]) < (0.11 if fy >= 2024 else 0.51), (q, c)
    g, g0 = mg(raw["ex_rev_m"] - raw["ex_cogs_m"], raw["ex_rev_m"]), mg(raw["ex_rev_prior_m"] - raw["ex_cogs_prior_m"], raw["ex_rev_prior_m"])
    m, m0 = mg(raw["ex_oi_m"], raw["ex_rev_m"]), mg(raw["ex_oi_prior_m"], raw["ex_rev_prior_m"])
    ITEMS[q] = ex["items"]
    rep_ = f"diluted EPS {usd(raw['eps_gaap'])} as reported ({usd(raw['eps_gaap_prior'])} a year ago)"
    rnd = round(c["organic_volume"] + c["price"], 1) != c["organic"]
    note = (f"organic sales growth is the release's own organic figure" + (" (its table does not sum exactly, as the release says, for rounding)" if rnd else "") +
            f"; {rep_}; the figures without items leave out {listed(ex['items'][0])}; the year-ago quarter's leave out {listed(ex['items'][1])}; {NOEX}; "
            f"the release: '{words}'")
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q], "raw": raw,
          "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct1(raw["rev_prior_m"], raw["rev_m"]), "organic_pct": c["organic"],
          "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"], "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
          "gross_margin": g, "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"],
          "eps_pct": pct1(raw["eps_q_prior"], raw["eps_q"]), "diluted_shares_m": raw["dil_sh_m"], "rows": rows_ + rx_ + [ct],
          "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print", "note": note, "organic_volume_pct": c["organic_volume"]}
    assert "before the open" in pr["release_time"] and dt.date.fromisoformat(PUB[q]).weekday() == 4, q        # every one a Friday
    PRINTS.append(pr)
P = {p_["quarter"]: p_ for p_ in PRINTS}
SEAM = []
for q in QTRS:                                   # each year-ago figure is the one its own release printed
    y0 = f"{q[:3]}{int(q[3:]) - 1}"
    prior = P.get(y0) or next(x for x in old["prints"] if x["quarter"] == y0)
    for key in ("eps_q", "op_margin", "gross_margin"):
        d = P[q]["eps_q_prior"] - prior[key] if key == "eps_q" else P[q][key] - P[q][key + "_bp"] / 100 - prior[key]
        if abs(d) > (0.0001 if key == "eps_q" else 0.031):
            SEAM.append((q, key, round(d, 3)))
assert not SEAM, SEAM

# ── a Q4 print's full-year actuals ──
EPS = {}
for y in range(2021, 2026):
    q = f"Q4 {y}"
    sid = SID[q]
    s_, rows_ = reported(q, 2)
    ex, rx_ = excluding(q, XT[q][1], s_)
    c, ct = components(q, year=True)
    e, gaap, lab = ex["eps"][0], s_["eps"][0], f"FY{y % 100:02d}"
    EPS[y] = (e, sid, f"the {q} release's ${e:.2f} excluding {listed(ex['items'][0])} (GAAP ${gaap:.2f})")
    assert ex["eps"][1] == (EPS[y - 1][0] if y > 2021 else FY20["eps_normalized"]["2020"]), y           # each Q4 release prints the year before as its own release did
    assert 0.5 < gaap / e < 2 and gaap > 0, y    # the AAPL FY2002 test and its mirror; no loss year
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": lab, "eps_normalized": e, "revenue_usd_b": round(s_["rev"][0] / 1000, 4), "diluted_shares_m": s_["sh"][0],
        "op_margin": mg(ex["oi"][0], s_["rev"][0]), "pretax_margin": mg(s_["pt"][0], s_["rev"][0]),
        "pretax_margin_note": f"{lab} income before income taxes on net sales, as reported ({sid})",
        "tax_rate": round(s_["tx"][0] / s_["pt"][0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "sales_growth": pct1(s_["rev"][1], s_["rev"][0]), "organic_growth": c["organic"], "normalization_note": f"{lab} {EPS[y][2]}",
        "rows": rows_ + rx_ + [ct]}
assert [EPS[y][0] for y in EPS] == [3.21, 2.97, 3.23, 3.60, 3.69], EPS

# ── the history vintages ──
WHO = {y: "is a caring, innovative growth company reimagining a healthier future for all people, their pets and our planet." for y in range(2021, 2025)}
WHO[2025] = "is a caring, innovative growth company united behind our purpose to reimagine a healthier future for all people, their pets and our planet."
V0 = "We face vigorous competition worldwide, including from strong local competitors "
RISK = {y: V0 + "and from other large, multinational companies, some of which have greater resources than we do." for y in (2021, 2022, 2023)}
RISK[2024] = V0 + "(including private label competition) and from other large, multinational companies, some of which have greater resources than we do."
RISK[2025] = V0 + "(including private label competition) and from other companies, some of which have greater resources than we do."
COMP = {2021: "Our products are sold in a highly competitive global marketplace which has experienced increased retail trade concentration, the rapid growth of eCommerce, the "
              "integration of traditional and digital operations at key retailers and the growing presence of large-format retailers, discounters and eCommerce retailers."}
COMP[2022] = COMP[2023] = COMP[2024] = COMP[2021].replace("rapid growth", "substantial growth")
COMP[2025] = ("Our products are sold in a highly competitive global omni-channel marketplace that is increasingly defined by the integration of traditional and digital retail "
              "operations and evolving consumer purchasing behaviors and preferences, as consumers continue to shop online and increasingly through social commerce and with the "
              "assistance of AI.")
RAWM = {y: f"Raw and packaging material commodities, such as {x}, pulp, tallow, corn, poultry and soybeans, are subject to market price variations."
        for y, x in zip(range(2021, 2026), ["essential oils, resins, tropical oils"] * 2 + ["resins, essential oils, tropical oils"] * 3)}
B0 = "the Board authorized the repurchase of shares of the Company’s common stock having an aggregate purchase price of up to $5 billion under a new share repurchase program (the “"
B1 = "”), which replaced a previously authorized share repurchase program."
BUY = {2021: f"On June 18, 2018, {B0}2018 Program{B1}", 2025: f"On March 20, 2025, {B0}2025 Program{B1}"}
BUY[2022] = BUY[2023] = BUY[2024] = f"On March 10, 2022, {B0}2022 Program{B1}"
ECOM = {y: f"The {w} growth in eCommerce and the emergence of alternative retail channels have created and may continue to create pricing pressures and/or adversely affect our "
           "relationships with our key retailers." for y, w in zip(range(2021, 2025), ["rapid"] + ["substantial"] * 3)}
ECOM[2025] = "the substantial growth in eCommerce and the use of AI have encouraged the entry of new competitors, some of which sell products direct-to-consumer."
CLIM = "Climate change and other sustainability matters could have an adverse impact on our business and results of operations."
CLIM2 = {2021: "the predicted effects of climate change may exacerbate challenges regarding the availability and quality of water and other ingredients.",
         2022: "the predicted effects of climate change may exacerbate challenges regarding the availability and quality of water and the cost, quality and availability of raw and "
               "packaging materials, pose physical risks to our facilities and those of our key suppliers, disrupt our global supply chain or impact demand for our products."}
CLIM2[2023] = CLIM2[2024] = CLIM2[2022].replace("predicted effects", "predicted physical effects")
CLIM2[2025] = ("the predicted physical effects of climate change may pose physical risks to our facilities and those of our key suppliers, disrupt our global supply chain, impact "
               "demand for our products or exacerbate challenges regarding the cost, quality and availability of raw and packaging materials and the availability and quality of water.")
CLOUD = "including cloud-based service providers"
NCLOUD = {2021: 1, 2022: 1, 2023: 2, 2024: 2, 2025: 6}
CLOUDX = {2021: "", 2022: "", 2023: " and in the name of an advisory board its security officer sits on", 2024: " and in the name of an advisory board its security officer sits on",
          2025: ", in the name of an advisory board its security officer sits on and for its own move ('transitioning its enterprise IT infrastructure to the cloud')"}
CRYPT = "Crypto Assets (Subtopic 350-60)"
AIW = {2023: "Our ability to launch new products, including our ability to deliver effective and efficient marketing campaigns, is also impacted by our ability to successfully adopt new "
             "technologies, such as artificial intelligence, including generative artificial intelligence.",
       2024: "Our ability to launch new products, including our ability to deliver effective and efficient marketing campaigns, is also impacted by our ability to successfully adopt new "
             "technologies, such as artificial intelligence, including machine learning and generative artificial intelligence.",
       2025: "Our ability to launch new products, including our ability to deliver effective and efficient marketing campaigns, is also impacted by our ability to successfully adopt and "
             "effectively leverage AI, including machine learning and generative AI, and other existing and emerging technologies."}
DIVQ = {2021: 0.45, 2022: 0.47, 2023: 0.48, 2024: 0.50, 2025: 0.52}
DIVW = {y: f"In the first quarter of {y}, the Company increased the quarterly common stock dividend to ${DIVQ[y]:.2f} per share from ${{:.2f}} per share"
           f"{' previously' if y == 2025 else ''}, effective in the second quarter of {y}.".format(DIVQ.get(y - 1, 0.44)) for y in DIVQ}
SEGN = [x[0] for x in FY20["groups"]]
assert SEGN == ["North America", "Latin America", "Europe", "Asia Pacific", "Africa/Eurasia", "Pet Nutrition"]
# 2011-2020: the notes of the FY2020 vintage, year by year
OLDNOTE = dict((x[:4], x[5:]) for x in re.split(r"; (?=FY\d\d )", FY20["normalization"].split("prints one: ")[1]))
assert sorted(OLDNOTE) == [f"FY{k:02d}" for k in range(11, 21)]
COMPANY = {2000 + int(k[2:]): (FY20["eps_normalized"]["20" + k[2:]], FY20["eps_sources"]["20" + k[2:]], n) for k, n in OLDNOTE.items()}
COMPANY.update(EPS)
SRCPUB = {k: s["published"] for k, s in {**old["sources"], **SOURCES}.items()}
SH, SHSID = {int(k): x for k, x in FY20["diluted_shares_m"].items()}, {}
for k, d_ in FY20["shares_published"].items():     # the 10-K each earlier share count came from, by its date
    SHSID[int(k)] = next(s for s, x in old["sources"].items() if x["published"] == d_ and "10-K" in x["title"])
REV = dict(FY20["revenue_usd_b"])
SEGA = r"^The Company operates in two product segments: Oral, Personal and Home Care; and Pet Nutrition\.$"
VINT = []
for y in EPS:
    p, sid = F[y], SID[y]
    yrs = range(y - 9, y + 1)
    three = lambda rx, a_: row(p, rx, a_, n=3)[0]
    IS = r"^Consolidated Statements of Income$"
    assert "Historical Financial Summary" not in text(p)[0], y      # the ten-year summary ended with the FY2020 10-K: three years here, earlier ones carried
    tot, eg = three(r"Net sales", IS), three(r"Earnings per common share, diluted", IS)
    for j in range(3):                             # no seam: sales and reported EPS agree with the earlier vintages and releases
        k = y - j
        assert abs(REV.setdefault(str(k), round(tot[j] / 1000, 4)) * 1000 - tot[j]) < 0.51, (y, k)
        gaap = re.search(r"\(GAAP \$([\d.]+)\)", COMPANY[k][2])
        assert eg[j] == float(gaap.group(1)), (y, k, eg[j])
    v, _ = row(p, r"Diluted EPS", n=9)
    for j in range(3):
        assert abs(v[3 * j] / v[3 * j + 1] - v[3 * j + 2]) < 0.0061 and v[3 * j + 2] == eg[j], (y, j)
        if y - j in SH:
            assert abs(SH[y - j] - v[3 * j + 1]) < 0.21, (y, j, SH[y - j], v[3 * j + 1])
        SH[y - j], SHSID[y - j] = v[3 * j + 1], sid
    srcs = {k: COMPANY[k][1] for k in yrs}
    pt, tx = three(r"Income before income taxes", IS), three(r"Provision for income taxes", IS)
    oc, cp = three(r"Net cash provided by operations", IS), three(r"Capital expenditures", IS)
    dvt = quote(p, DIVW[y])
    dvn = f"${DIVQ[y]:.2f} a quarter, the rate since the second quarter of {y} ({sid})"
    gr = []
    for name in SEGN:                              # from FY2024 one table a year, with each segment's costs beside its sales
        kw = dict(anchor=SEGA, after=r"^Oral, Personal and Home Care$")
        if y < 2024:
            v, _ = row(p, re.escape(name) + r"(\(\d\))?", n=3, **kw)
        else:
            v = [row(p, re.escape(name) + r"(\(\d\))?", n=5, nth=k, **kw)[0][0] for k in (1, 2)]
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - tot[0] / 1000) < 0.0011, (y, gr)
    fa = P[f"Q4 {y}"]["fy_actual"]
    assert fa["diluted_shares_m"] == SH[y], (y, fa["diluted_shares_m"], SH[y])
    full = text(p)[0]
    low = full[full.index("Item 1.") if "Item 1." in full else 0:].lower()
    assert "cyclical" not in low and "commodity business" not in low, y
    assert not re.search(r"stream(ing|ed)\b.{0,40}(video|service|media|content)|television|\bnetflix\b", low), y
    assert not re.search(r"electric vehicle|battery-electric|blockchain|bitcoin|cryptocurrenc|digital currenc|\bevs?\b", low), y
    assert not re.search(r"glp-?1|semaglutide|obesity|weight[- ]loss|wegovy|ozempic", low), y
    n_cloud, n_ai = len(re.findall(r"\bcloud\b", low)), len(re.findall(r"artificial intelligence|\bai\b", low))
    who, risk, comp, rawm, ecom = quote(p, WHO[y]), quote(p, RISK[y]), quote(p, COMP[y]), quote(p, RAWM[y]), quote(p, ECOM[y])
    quote(p, CLOUD)
    assert n_cloud == NCLOUD[y], (y, n_cloud)
    if y == 2025:
        quote(p, "transitioning its enterprise IT infrastructure to the cloud")
    cloud = f"the FY{y} 10-K uses the word cloud only for providers of its information systems ('{CLOUD}')" + CLOUDX[y]
    quote(p, CLIM)
    energy = (f"Colgate owns no oil, gas or coal reserves and refines nothing; the FY{y} 10-K's risk factor '{CLIM.rstrip('.')}' " +
              ("speaks of weather, rules and reputation" if y == 2021 else "speaks of weather, supply, rules, reputation and, in one clause, demand") +
              f" ('{quote(p, CLIM2[y]).rstrip('.')}'), not of reserves or fuels losing their market")
    if y in (2023, 2024):
        quote(p, CRYPT)
        assert low.count("crypto") == low.count("crypto assets"), y
        crypt = f"Colgate moves no money for others, and the FY{y} 10-K has the word crypto only for an accounting standard ('{CRYPT}')"
    else:
        assert "crypto" not in low, y
        crypt = f"Colgate moves no money for others, and the FY{y} 10-K has no word on crypto-assets, blockchain or digital currency"
    if y < 2023:
        assert not n_ai, (y, n_ai)
        genai = f"no software takes the place of toothpaste, soap or pet food, and the FY{y} 10-K has no word on artificial intelligence"
    else:
        genai = (f"no software takes the place of toothpaste, soap or pet food; the FY{y} 10-K names generative AI as a tool that Colgate has to adopt well "
                 f"('{quote(p, AIW[y]).rstrip('.')}'), not as a substitute for its products")
    notes = [f"FY{k % 100:02d} {COMPANY[k][2]}" for k in yrs]
    shs = {k: SHSID[k] for k in yrs}
    lab = f"FY{y % 100:02d}"
    VINT.append({
        "published": PUB[y], "sources": [sid] + sorted({x for x in list(srcs.values()) + list(shs.values()) if x != sid}, key=lambda s: int(s[2:])),
        "company": "Colgate-Palmolive Company", "exchange": "NYSE", "business_line": FY20["business_line"],
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
        "eps_normalized": {str(k): COMPANY[k][0] for k in yrs}, "eps_published": {str(k): SRCPUB[srcs[k]] for k in yrs},
        "eps_sources": {str(k): srcs[k] for k in yrs},
        "normalization": "diluted EPS as reported, at the company's figure excluding one-off items where a release prints one: " + "; ".join(notes),
        "revenue_usd_b": {str(k): REV[str(k)] for k in yrs},
        "diluted_shares_m": {str(k): SH[k] for k in yrs}, "shares_published": {str(k): SRCPUB[shs[k]] for k in yrs},
        "fy_label": lab, "prev_fy_op_margin": fa["op_margin"],
        "prev_fy_op_margin_note": f"{lab} operating profit excluding the items above on net sales ({SID[f'Q4 {y}']})",
        "prev_fy_pretax_margin": mg(pt[0], tot[0]), "prev_fy_pretax_margin_note": f"{lab} income before income taxes on net sales, as reported",
        "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{lab} provision for income taxes on income before income taxes",
        "prev_fy_sales_growth": pct1(tot[1], tot[0]), "prev_fy_organic_growth": fa["organic_growth"],
        "dividend_annual": round(DIVQ[y] * 4, 2), "dividend_note": dvn,
        "dividend_row": dvt, "groups": gr, "groups_basis": f"{y} net sales by operating segment, as reported",
        "why": f"the FY{y} 10-K: Colgate '{who.rstrip('.')}'; '{comp.rstrip('.')}'; its risk factors: '{risk.rstrip('.')}' and '{rawm.rstrip('.')}'; "
               f"the 10-K does not contain the word cyclical",
        "cloud_note": cloud,
        "theme_reads": {
            "ECOMMERCE": f"Colgate makes the goods and sells them through retailers, so online stores are a channel, not a substitute for its business; the FY{y} "
                         f"10-K's risk factor on sales channels: '{ecom.rstrip('.')}'",
            "STREAMING": f"the FY{y} 10-K has no word on streaming or television networks",
            "ENERGY_TRANSITION": energy,
            "EV": f"Colgate makes no vehicles, parts or fuels, and the FY{y} 10-K has no word on electric vehicles",
            "CRYPTO": crypt, "GENAI": genai,
            "GLP1": f"Colgate sells no snacks, beverages or medical devices, and the FY{y} 10-K has no word on GLP-1 or obesity drugs"},
        "ocf_b": round(oc[0] / 1000, 4), "capex_b": round(-cp[0] / 1000, 4), "fcf_b": round((oc[0] + cp[0]) / 1000, 4), "fcf_label": lab,
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
    assert VINT[-1]["prev_fy_pretax_margin"] == fa["pretax_margin"] and VINT[-1]["tax_rate"] == fa["tax_rate"], y

# two recasts of the segments, each a vintage of its own from its day (as in 2013 and 2016; only the segment lines move). 'annual_published'
# keeps the 10-K's date for the dividends announced after it
quote(path(R24, "8-K__*.rows.txt"), "the segment change and supplemental disclosures discussed above have no impact on the Company’s historical consolidated financial "
                                    "position, results of operations or cash flows.")
quote(path(R26, "8-K__*.rows.txt"), "the segment change and supplemental disclosures discussed above have no impact on the Company’s historical consolidated results of "
                                    "operations, financial position or cash flows.")
E24, E26 = path(R24, "EX-99.2__*.rows.txt"), F["recast 2026"]
g24, g26 = [], []
for name in SEGN:
    v, _ = row(E24, re.escape(name) + r"(\(\d\))?", r"^Years Ended December 31,", after=r"^Net Sales$", n=3)
    g24.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
for name in ["North America", "Latin America", "Europe, Middle East & Africa", "Asia Pacific", "Pet Nutrition"]:
    v = [row(E26, re.escape(name) + r"(\(\d\))?", r"^Year Ended December 31,", n=5, nth=k)[0][0] for k in (1, 2)]
    g26.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
assert abs(sum(x[1] for x in g24) - REV["2023"]) < 0.0011 and abs(sum(x[1] for x in g26) - REV["2025"]) < 0.0011, (g24, g26)
for y, key, g_, basis in ((2023, "Q3 2024", g24, "2023 net sales by operating segment, recast from the third quarter of 2024 (the skin health business in Europe moved to North America)"),
                          (2025, "recast 2026", g26, "2025 net sales by operating segment, recast from the first quarter of 2026 (Europe, Africa/Eurasia and the skin health business "
                                                     "combined as Europe, Middle East and Africa)")):
    i = next(i for i, v in enumerate(VINT) if v["fy_label"] == f"FY{y % 100}")
    v_ = copy.deepcopy(VINT[i])
    v_.update(published=PUB[key], annual_published=PUB[y], sources=[SID[key]] + v_["sources"], groups=g_, groups_basis=basis)
    VINT.insert(i + 1, v_)
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT) and len(VINT) == 7

# ── dividends: the rate from the first filing that states it, each year's first-quarter 10-Q ──
DIVS = []
for y, rate, was in ((2022, 0.47, 0.45), (2023, 0.48, 0.47), (2024, 0.50, 0.48), (2025, 0.52, 0.50), (2026, 0.53, 0.52)):
    k = f"Q1 {y} 10-Q"
    w = (f"In the first quarter of {y}, the Company increased the quarterly common stock dividend to ${rate:.2f} per share from ${was:.2f} per share previously, effective in the "
         f"second quarter of {y}.")
    DIVS.append({"published": PUB[k], "source": SID[k], "quarterly": rate, "note": f"the {k}", "quote": quote(F[k], w)[:-1]})

# ── guides: each release's own four lines of outlook: net sales, organic sales, and the Base Business line with the gross margin (a component)
# and the year's EPS, in words or as a growth range on the last full year's EPS ──
G = []


def guide(q, organic=None, sales=None, growth=None):
    p = F[q]
    fy = int(q[3:]) + (1 if q[:2] == "Q4" else 0)
    L = [x.lstrip("•").strip() for x in text(p)[2]]
    one = lambda rx: next(x for x in L if re.match(rx, x) and "for full year" not in x).rstrip(".")      # the outlook, not the headline
    ow = one(r"The Company [^.]*?organic sales growth")
    if ". This includes" in ow:
        ow = ow.split(". This includes")[0]
    sw = one(r"The Company [^.]*?net sales")
    ew = one(r"On a non-GAAP \(Base Business\) basis, the Company")
    gm = re.search(r"the Company [^,]*?gross profit margin(?: expansion| and advertising(?: investment)? to be roughly flat as a percentage of net sales| to be [^,(]*?(?= and |\(|,)| to be roughly in line with year-to-date gross profit margin of 60\.1%)?", ew).group(0).strip()
    g = {"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "eps_words": quote(p, ew), "gm_words": quote(p, gm)}
    if growth:
        lo, hi = growth
        a_, b_ = (lo, hi) if lo > 0 else (-hi, -lo)
        assert re.search(rf"\b{a_}% to {b_}% earnings[- ]per[- ]share (growth|decline)|\b{a_}% to {b_}%(?= \(versus)", ew) and ("decline reflecting" in ew) == (lo < 0), ew
        base = EPS[fy - 1][0]
        g.update(eps_growth=[lo, hi], growth_base=base, eps_guide=[round(base * (1 + x / 100), 4) for x in (lo, hi)])
    for key, rng, w in (("organic", organic, ow), ("sales", sales, sw)):
        g[key + "_words"] = quote(p, w)
        w_ = w.split("(versus")[0]
        if rng:
            assert re.search(rf"\b{rng[0]}% to {rng[1]}%", w_), (q, key, w)
            g[key + "_guide"] = list(rng)
        else:
            assert not re.search(r"\d% to \d", w_), (q, key, w)
    G.append(g)


for a_ in (("Q4 2021", (3, 5), (1, 4)), ("Q1 2022", (4, 6), (1, 4)), ("Q2 2022", (5, 7), (1, 4)), ("Q3 2022", (6, 7), (1, 4), (-8, -7)),
           ("Q4 2022", (3, 5), (2, 5)), ("Q1 2023", (4, 6), (3, 6)), ("Q2 2023", (5, 7), (5, 8)), ("Q3 2023", (7, 8), (6, 8)),
           ("Q4 2023", (3, 5), (1, 4)), ("Q1 2024", (5, 7), (2, 5)), ("Q2 2024", (6, 8), (2, 5), (8, 11)), ("Q3 2024", (7, 8), (3, 5), (10, 11)),
           ("Q4 2024", (3, 5)), ("Q1 2025", (2, 4)), ("Q2 2025", (2, 4)), ("Q3 2025", (1, 2)),
           ("Q4 2025", (1, 4), (2, 6)), ("Q1 2026", (1, 4), (2, 6)), ("Q2 2026", (1, 4), (2, 6)), ("Q3 2026", None, (4, 5), (5, 7))):
    guide(*a_)
assert [g["doc"][:7] for g in G] == QTRS

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("for the 2008-2021 retrospective", "for the 2008-2026 retrospective").replace(
    "gen_cl_2014.py (2014-2017) and gen_cl_2018.py (2018-2021)", "gen_cl_2014.py (2014-2017), gen_cl_2018.py (2018-2021) and gen_cl_2022.py (2022-2026)")
assert f["_doc"].count("2026") == 2
for k, x in old.items():
    if isinstance(x, list):
        assert f[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(f[k][i] == x[i] for i in x), k
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "CL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_cl_2022.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} org {x['organic_pct']:+.1f} vol {x['volume_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/"
          f"{x['eps_q_prior']:.2f} om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) sh "
          f"{x['diluted_shares_m']} items {ITEMS[x['quarter']][0]}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} eps {list(v['eps_normalized'].values())} om {v['prev_fy_op_margin']} org {v['prev_fy_organic_growth']} "
          f"groups {v['groups']}")
for g in G:
    print(" ", g["doc"], g["fy"], g.get("organic_guide"), g.get("sales_guide"), g.get("eps_growth"), "|", g["gm_words"], "|", g["organic_words"][:150])
