#!/usr/bin/env python3
"""Extend retro/facts/DVN.json with 2022-2026 (filings that count from 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as the earlier generators: each raw figure is read from its own row by label (the row text is kept in the fact),
every rate, margin, change and one-off test is computed, every quotation is asserted present in its own filing word for word, and a verbatim
checklist is written. No filing after 2026-12-18 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1090012 <dir>
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 2022-01-01 --to 2026-12-22 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/dvn/gen_dvn_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/DVN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dvn_2022.json

--facts-in is the 2008-2021 sheet gen_dvn_2018.py writes; without it the sheet on disk is cut back to its facts of 2008-2021. Either way its
SHA-256 must be the committed 2008-2021 sheet's.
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "DVN.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2022-01-01", "2026-12-18", "2021-12-31"
OLD_SHA = "fcaf1c3bb2060f7e1a687dfb063d9566cf98deff14cdab9c831e1556fe759e66"
CIK = 1090012
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DVN")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals")
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK, TEXT, LAST_ROW = {}, {}, []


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


def rows_of(p, label, after=None):
    lines, i0 = text(p)[1], 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    return [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]


def row(p, label, n, after=None, nth=0):
    """The n figures (None: however many) of the nth row whose first cell matches `label` after the line matching `after` (percent changes dropped)."""
    hits = rows_of(p, label, after)
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert n is None or len(v) == n, (os.path.basename(p), x, v, n)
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
    sid = f"DV{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
NAME = "Devon Energy Corporation"

# ── the quarterly prints: the earnings releases (8-K exhibits 99.1, text, and 99.2, tables), each figure against the year-ago quarter as the
# release shows it: five quarters in a row, the year-ago quarter last (from Q4 2024 the Q4 releases put the full year before them) ──
PR = []
NEXT = {1: "Q2 print (early August)", 2: "Q3 print (early November)", 3: "Q4 and full-year print (mid-February)", 4: "Q1 print (early May)"}
OPS = r"^CONSOLIDATED STATEMENTS OF EARNINGS$"
PTL = r"(Earnings \(loss\)|Earnings|Loss)( from continuing operations)? before income taxes"
CONT = r"(Net earnings \(loss\)|Net earnings|Net loss) from continuing operations"
NETD = r"(Net earnings \(loss\)|Net earnings|Net loss) attributable to Devon"
CORE = r"Core earnings \(Non-GAAP\)"
qdays = lambda q, y: (dt.date(y + (q == 4), q % 4 * 3 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
ydays = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731
OILEQ = r"^(Total oil|Oil) equivalent \(MBoe/d\)"


def prt(acc, q, fy, note=""):
    p, quarter = path(acc, "EX-99.2__*.rows.txt"), f"Q{q} {fy}"
    sid = src(acc, f"Devon {quarter} results (8-K exhibits 99.1 and 99.2)", f"{quarter}: revenues, production, lease operating expenses, pre-tax earnings, "
              "diluted EPS, cash and debt; production guidance")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"(?:OKLAHOMA CITY|HOUSTON(?:, TX)?) ?[—–-] ?(\w+)\.? ?(\d+), (\d{4})", text(path(acc, "EX-99.1__*.rows.txt"))[0])
    assert m_, (acc, "release date")
    k0, full = len(LAST_ROW), (fy, q) in ((2024, 4), (2025, 4))
    n = 6 if full else 5
    hd = next(x for x in text(p)[1][next(i for i, x in enumerate(text(p)[1]) if re.search(OPS, x)):] if "Quarter" in x)
    want = (["Full Year"] if full else []) + [f"Quarter {(q - 1 - i) % 4 + 1}" for i in range(5)]
    assert re.findall(r"Full Year|Quarter \d", hd) == want, (quarter, hd)
    pick = lambda v: (v[n - 5], v[n - 1])  # noqa: E731
    v = row(p, "Total", None, after=OILEQ)
    assert len(v) in (5, 6) and (len(v) == n), (quarter, v)
    daily = pick(v)
    days = (qdays(q, fy), qdays(q, fy - 1))
    vol = [round(x * d / 1000, 4) for x, d in zip(daily, days)]
    rev = pick(row(p, "Total revenues", n, after=OPS))
    dv = pick(row(p, r"Oil, gas and NGL derivatives \(1\)", n, after=OPS))
    loe, pt = pick(row(p, "Lease operating expense", n, after=OPS)), pick(row(p, PTL, n, after=OPS))
    first = (fy, q) == (2021, 4)                  # the last release with a discontinued operation in a column
    cont = pick(row(p, CONT if first else NETD, n, after=OPS))
    e = pick(row(p, "Continuing operations", n, after=r"^Diluted net earnings \(loss\) per share:") if first else row(p, "Diluted net earnings per share", n, after=OPS))
    sh = pick(row(p, "Diluted", n, after="^Weighted average common shares outstanding"))
    for a, b, c in zip(cont, sh, e):              # the EPS belongs to the row it is read beside
        assert abs(a / b - c) < max(0.05, abs(c) * 0.02), (quarter, a, b, c)
    cash = row(p, "Cash and cash equivalents", None, after="^Reconciliation of cash, cash equivalents and restricted cash:")[0]
    dd = row(p, r"Total debt \(GAAP\)", None)[0]
    adj = row(p, CORE, None, nth=1 if full else 0)[-1]   # its last column: the quarter, per share (from Q4 2024 a Q4 release has the year's table first)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / vol[0], loe[1] / vol[1]
    eq, eq0 = e
    g = pct1(eq0, eq) if eq0 > 0 else round((eq - eq0) / abs(eq0) * 100 + 0.0, 1)
    PR.append({"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
               "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_mm": vol[0], "boe_prior_mm": vol[1],
                       "loe_m": loe[0], "loe_prior_m": loe[1], "deriv_m": dv[0], "deriv_prior_m": dv[1],
                       "boe_d": daily[0], "boe_d_prior": daily[1], "days": days[0], "days_prior": days[1]},
               "rows": LAST_ROW[k0:], "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(vol[1], vol[0]), "loe_boe": round(u, 2),
               "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
               "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g, "diluted_shares_m": sh[0],
               "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"total debt ${dd / 1e3:.3f}B",
               "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier, with oil and gas derivatives of {mil(dv[0])} vs {mil(dv[1])} in them" + note,
               "boe_note": f"production {vol[0]:.1f} MMBoe vs {vol[1]:.1f} ({daily[0]:g} vs {daily[1]:g} MBoe a day)",
               "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
               "eps_note": f"GAAP diluted EPS from continuing operations {usd(eq)} vs {usd(eq0)}", "next_print": NEXT[q],
               "adj_note": f"the company's figure without the items it says analysts exclude, {usd(adj)} per diluted share for the quarter"})
    return path(acc, "EX-99.1__*.rows.txt")


WPX = "; WPX is in the figures from the merger of January 7, 2021, and not in the year-ago quarter"
ACQ = "; the acquisitions in the Williston Basin (July 2022) and the Eagle Ford (end of September 2022) are in the figures from their closings"
GML = "; Grayson Mill is in the figures from its closing of September 27, 2024"
CTR = "; Coterra is in the figures from the merger of May 7, 2026, and not in the year-ago quarter"
P421 = prt("0001193125-22-043405", 4, 2021, WPX)
P122 = prt("0001193125-22-136770", 1, 2022)
P222 = prt("0001193125-22-208563", 2, 2022)
P322 = prt("0000950170-22-020850", 3, 2022, ACQ + ", the second at the end of this quarter")
P422 = prt("0001193125-23-039127", 4, 2022, ACQ + ", and not in the year-ago quarter")
P123 = prt("0001193125-23-138262", 1, 2023, ACQ + ", and not in the year-ago quarter")
P223 = prt("0001193125-23-200559", 2, 2023, ACQ + ", and not in the year-ago quarter")
P323 = prt("0001193125-23-272434", 3, 2023, ACQ + ", the second at the end of the year-ago quarter")
P423 = prt("0001193125-24-047938", 4, 2023)
P124 = prt("0001193125-24-127511", 1, 2024)
P224 = prt("0001193125-24-194945", 2, 2024)
P324 = prt("0001193125-24-251247", 3, 2024, GML + ", four days of the quarter")
P424 = prt("0001193125-25-028614", 4, 2024, GML + ", and not in the year-ago quarter")
P125 = prt("0001193125-25-113823", 1, 2025, GML + ", and not in the year-ago quarter")
P225 = prt("0001193125-25-173542", 2, 2025, GML + ", and not in the year-ago quarter")
P325 = prt("0001193125-25-267018", 3, 2025, GML + ", for four days of the year-ago quarter")
P425 = prt("0001193125-26-054657", 4, 2025)
P126 = prt("0001193125-26-206689", 1, 2026)
P226 = prt("0001193125-26-332824", 2, 2026, CTR)
P326 = prt("0001193125-26-449884", 3, 2026, CTR)
Q = {p["quarter"]: p for p in f["prints"] + PR}
f["prints"] += PR
# every Q4 release counts from the same day as its 10-K, which therefore supplies the full year on every date: no full-year actuals on the prints

# ── history vintages: the FY2021-FY2025 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
LEAD = "Devon is a leading independent energy company engaged primarily in the exploration, development and production of oil, natural gas and NGLs."
RISK = ("Our financial condition, results of operations and the value of our properties are highly dependent on the general supply and demand for oil, gas and NGLs, "
        "which impact the prices we ultimately realize on our sales of these commodities.")
CLIMATE = ("These and the other risks discussed above could result in additional costs, new restrictions on our operations and reputational harm to us, as well as reduce the "
           "actual and forecasted demand for our products.")
prev = f["history_vintages"][-1]
MARKS = prev["normalization"].split("; ")[1]
assert "typically excluded by securities analysts" in MARKS
EVT = "technological advances affecting energy consumption and production, including with respect to electric vehicles"
AIT = "including through artificial intelligence, process automation and data analytics"
CLD = "third-party cloud and IT service providers"
DISC = "successful efforts, EnLink, Canada and the Barnett Shale discontinued"


def tested(p, fy, gaap_row, core_row):
    """The AAPL FY2002 test and its AVGO mirror on every after-tax item the filing lists, fair value changes included (this sheet's reading of every year so
    far): reported earnings over the earnings without them; distorted under a half or over two. The second ratio leaves the fair value changes in (shown only)"""
    quote(p, gaap_row)
    quote(p, core_row)
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    i0, i1 = lines.index(gaap_row), lines.index(core_row)
    i1 = next(i for i in range(i0, len(lines)) if lines[i] == core_row)
    items = {x.split("|")[0].strip(): num(x.split("|")[3]) for x in lines[i0 + 1:i1] if x.count("|") == 4}
    a, b = (num(x.split("|")[3]) for x in (gaap_row, core_row))
    assert abs(a + sum(items.values()) - b) < 1.5, (fy, items)
    fv = items["Fair value changes in financial instruments"]
    r, r2 = a / b, a / (b - fv)
    assert 0.5 <= r <= 2 and 0.5 <= r2 <= 2, (fy, r, r2)
    print("one-off test", fy, "ratio", round(r, 3), "fair value changes left in", round(r2, 3), items)
    return {"year": fy, "earnings_m": a, "without_listed_items_m": b, "ratio": round(r, 3), "reading": "kept"}


def groups(p, first, y1, y0):
    a = "^The following table presents revenue from contracts with customers that are disaggregated"
    x = {t: row(p, lab, 3, after=a) for t, lab in (("Oil", "Oil"), ("Gas", "Gas"), ("Natural gas liquids", "NGL"))}
    d, mk = row(p, "Oil, gas and NGL derivatives", 3, after=first), row(p, "Marketing and midstream revenues", 3, after=first)
    return {**{t: (v[0], v[1]) for t, v in x.items()}, "Marketing, midstream and derivatives": (mk[0] + d[0], mk[1] + d[1])}


def vintage(acc, fy, ex_new, tests, ev, cloud, ai, ai_words, basis):
    global prev
    p, k, y2, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 2}-{fy}); the 'why' and the kind"), Q[f"Q4 {fy}"]
    assert sp(sid) == q4["published"], (fy, "the Q4 release and the 10-K count from the same day")
    yrs = [str(fy - i) for i in range(3)]
    ST = r"^Oil, gas and NGL sales \|[^|]+\|[^|]+\|[^|]+$"      # the statement's first row
    first = "^CONSOLIDATED STATEMENTS OF COMPREHENSIVE EARNINGS *$"
    rev = dict(zip(yrs, row(p, "Total revenues", 3)))
    eps = dict(zip(yrs, row(p, r"Diluted earnings \(loss\) from continuing operations per share" if fy <= 2022 else "Diluted net earnings per share", 3, after=ST)))
    if fy <= 2022:                                # participating securities in, as the earlier years' counts: total shares and the dilutive effect
        tot, dil = row(p, "Common shares outstanding - total", 3), row(p, "Dilutive effect of potential common shares issuable", 3)
        sh = {y: tot[0] + dil[0]}
        assert [tot[i] + dil[i] for i in range(1, 3)] == [prev["diluted_shares_m"][t] for t in yrs[1:]], (fy, tot, dil)
    else:                                         # from the FY2023 10-K the average is tabulated without them, for the three years of the note
        sh = dict(zip(yrs, row(p, "Average common shares outstanding - diluted", 3)))
    o = {}
    span = [str(t) for t in range(fy - 9, fy + 1)]
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for t in span:
            if t in new:
                o[name][t], o[was][t] = new[t], sid
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: x for t, x in prev["eps_excluded"].items() if int(t) >= fy - 9 and t not in eps}
    for t, (was, x) in ex_new.items():
        assert eps[t] == was, (fy, t, eps[t])
        ex[t] = x
    for t in ex:
        o["eps_normalized"].pop(t, None)
        o["eps_sources"].pop(t, None)
    assert set(o["eps_normalized"]) | set(ex) == set(span) and not set(o["eps_normalized"]) & set(ex), (fy, o["eps_normalized"], list(ex))
    assert all(v > 0 for v in o["eps_normalized"].values()) and set(o["revenue_usd_b"]) == set(o["diluted_shares_m"]) == set(span)
    assert {t for t in eps if t not in ex} == {str(t["year"]) for t in tests(p)}, (fy, "every kept year of the filing is tested")
    pt, tx = row(p, PTL, 3, after=ST), row(p, r"Income tax expense( \(benefit\))?", 3, after=ST)
    cf = row(p, "Net cash from operating activities( - continuing operations)?", 3, after=ST)[0]
    cx = -row(p, "Capital expenditures", 3, after=ST)[0]
    bd = row(p, "Total", 2, after=r"^Combined \(MBoe/d\)")
    vol = (round(bd[0] * ydays(fy) / 1000, 1), round(bd[-1] * ydays(fy - 1) / 1000, 1))
    lb = row(p, "LOE", 2, after="^Per Boe:")
    lo = row(p, "LOE", 2, after="^Production Expenses$")
    assert abs(lo[0] / (bd[0] * ydays(fy) / 1000) - lb[0]) < 0.015, (fy, lo, bd, lb)
    g = groups(p, first, y, y0)
    assert abs(sum(v[0] for v in g.values()) - rev[y]) < 1.5 and abs(sum(v[1] for v in g.values()) - rev[y0]) < 1.5, (fy, g)
    low = text(p)[0].lower()
    for w in ("cyclical", "commodity business", "e-commerce", "amazon", "retail", "television", "streaming", "broadcast", "crypto", "blockchain", "bitcoin",
              "generative", "large language", "chatgpt", "glp-1", "obesity", "weight loss", "weight-loss"):
        assert w not in low, (fy, w)
    assert (low.count("cloud"), low.count("electric vehicle"), low.count("artificial intelligence")) == (cloud, ev, ai), fy
    quote(p, EVT)
    quote(p, AIT)
    if cloud:
        quote(p, CLD)
    fed = " and in a federal procurement order" if ev == 2 else ""
    if fed:
        quote(p, "directing federal agencies to procure electric vehicles")
    lost = [Q[f"Q4 {t}"]["source"] for t in ex if f"Q4 {t}" in Q]
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    words = {"ECOMMERCE": f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'", "STREAMING": "nor 'television', 'broadcast' or 'streaming'",
             "EV": "and names electric vehicles only among the 'technological advances affecting energy consumption and production' that move prices" + fed,
             "CRYPTO": "nor does it contain 'crypto', 'blockchain' or 'bitcoin'", "GENAI": ai_words, "GLP1": "nor does it contain 'GLP-1', 'obesity' or 'weight loss'"}
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"],
          "margin_signal_name": "Pre-tax margin change", **o, "eps_excluded": dict(sorted(ex.items())),
          "eps_first_excluded": {}, "one_off_tests": tests(p), "published": sp(sid), "sources": list(dict.fromkeys(order)),
          "note_sources": list(dict.fromkeys(lost + [q4["source"]])), "fy_label": y2,
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{y2} earnings from continuing operations before income taxes {mil(pt[0])} / total revenues ${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{y2} income tax expense ${tx[0]:,.0f}M / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_boe": vol[0], "prev_fy_boe_pct": pct1(vol[1], vol[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": f"{k} 10-K",
          "cash_b": q4["cash_b"], "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{y2} revenues by product ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, LEAD)}' '{quote(p, RISK)}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so "
                                    "DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
          f"reports it; {MARKS}; {fy - 2}-{fy} from the {k} 10-K ({basis}), {fy - 9}-{fy - 3} from the earlier ones" + (" (2012 by the full cost method, as published)" if fy == 2021 else "")
          + "; each year was tested for one-offs on the items the latest filing lists for it",
          "cloud_words": f"the {k} 10-K does not contain the word 'cloud'" if not cloud else f"the {k} 10-K uses 'cloud' only in naming '{CLD}' among its vendors",
          "theme_words": words, "transition_quote": quote(p, CLIMATE), "gap_text": ""}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


AIW = f"and speaks of artificial intelligence only as a tool of its own operations ('{AIT}')"
G = {2021: ("Earnings attributable to Devon (GAAP) | 2,898 | 2,833 | 2,813 | 4.19", "Core earnings attributable to Devon (Non-GAAP) | 3,046 | 2,394 | 2,374 | 3.53"),
     2022: ("Earnings attributable to Devon (GAAP) | 7,775 | 6,037 | 6,015 | 9.12", "Core earnings attributable to Devon (Non-GAAP) | 7,054 | 5,498 | 5,476 | 8.31"),
     2023: ("Earnings attributable to Devon (GAAP) | 4,623 | 3,782 | 3,747 | 5.84", "Core earnings attributable to Devon (Non-GAAP) | 4,524 | 3,702 | 3,667 | 5.71"),
     2024: ("Earnings attributable to Devon (GAAP) | 3,712 | 2,942 | 2,891 | 4.56", "Core earnings attributable to Devon (Non-GAAP) | 3,919 | 3,105 | 3,054 | 4.82"),
     2025: ("Earnings attributable to Devon (GAAP) | 3,466 | 2,681 | 2,642 | 4.17", "Core earnings attributable to Devon (Non-GAAP) | 3,252 | 2,520 | 2,481 | 3.92")}
T = lambda *ys: lambda p: [tested(p, y, *G[y]) for y in ys]  # noqa: E731
L19, L20 = prev["eps_excluded"]["2019"], prev["eps_excluded"]["2020"]
K21, S21 = vintage("0001564590-22-005321", 2021, {"2019": (-0.21, L19), "2020": (-6.78, L20)}, T(2021), 2, 0, 1, AIW, DISC)
quote(K21, "Loss attributable to Devon (GAAP) | (109) | (79) | (81) | (0.21)")
quote(K21, "Core earnings attributable to Devon (Non-GAAP) | 570 | 443 | 441 | 1.08")
quote(K21, "Core loss attributable to Devon (Non-GAAP) | (34) | (56) | (65) | (0.18)")
K22, S22 = vintage("0000950170-23-002852", 2022, {"2020": (-6.78, L20)}, T(2022, 2021), 1, 1, 1, AIW, DISC)
quote(K22, "Core loss attributable to Devon (Non-GAAP) | (34) | (56) | (65) | (0.18)")
K23, S23 = vintage("0000950170-24-021781", 2023, {}, T(2023, 2022, 2021), 1, 1, 1, AIW, "successful efforts")
K24, S24 = vintage("0000950170-25-022844", 2024, {}, T(2024, 2023, 2022), 1, 1, 1, AIW, "successful efforts")
K25, S25 = vintage("0001193125-26-056485", 2025, {}, T(2025, 2024, 2023), 1, 1, 5,
                   f"and speaks of artificial intelligence only as a tool of its own operations ('{AIT}'), with its risks of cyberattacks and of poor use", "successful efforts")
quote(K25, "We increasingly use artificial intelligence (“AI”) and other emerging technologies to improve our business processes")

# ── the forecasts of oil, gas and NGL production (display only): the releases' own guidance tables ──
UNUSED = "a volume forecast, no input of method r2 (the XOM production rule)"
assert UNUSED == f["guides"][-1]["unused"]
for d in PR:
    p = path(f["sources"][d["source"]]["url"].split("/")[-1][:-4], "EX-99.2__*.rows.txt")
    nq = d["q"] % 4 + 1
    tail = text(p)[1][next(i for i, x in enumerate(text(p)[1]) if x.startswith("PRODUCTION GUIDANCE")):]
    hd = " ".join(tail[:2])
    full = "Full Year" in hd
    assert f"Quarter {nq}" in hd, (d["quarter"], hd)
    span = f" for the {['first', 'second', 'third', 'fourth'][nq - 1]} quarter" + (" and for the full year" if full else "")
    x = re.sub(r"\s+", " ", next(x for x in tail if re.match(OILEQ, x))).strip()
    assert len(x.split("|")) == (5 if full else 3), (d["quarter"], x)
    f["guides"].append({"fy": d["fy"] + (d["q"] == 4), "published": sp(d["source"]), "source": d["source"], "doc": f"{d['quarter']} release's guidance table, MBoe a day, low and high" + span,
                        "display": quote(p, x), "unused": UNUSED})
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records: the fixed quarterly rate; variable dividends are text ──
src_of = lambda quarter: Q[quarter]["source"]  # noqa: E731
E8 = "8-K__*.rows.txt"
FX = "; the rate counts the fixed dividend only: the variable one is set each quarter on the cash flow of the quarter before (the LYB rule)"


def rec(sid, q, note, cap):
    f["dividends"].append({"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap})


TQ2 = "0000950170-22-013790"
SQ2 = src(TQ2, "Devon Q2 2022 10-Q", "the fixed dividend; an acquisition completed")
Q222 = path(TQ2, "10-Q__*.rows.txt")
R16 = quote(P421, "the board approved an increase in the fixed dividend of 45 percent or $0.05 per share.")
R18 = quote(Q222, "again by 13%, to $0.18 per share, beginning in the third quarter of 2022.")
R20 = quote(P422, "the board approved an increase in the fixed dividend of 11 percent, or $0.02 per share.")
R22 = quote(P423, "increase the fixed dividend by 10 percent to $0.22 per share")
R24 = quote(P424, "raised the quarterly fixed dividend rate by 9 percent to $0.24 per share for the first quarter of 2025.")
R32 = quote(P226, "approved a 33 percent increase to the quarterly fixed dividend rate to $0.32 per share")
quote(path("0001193125-22-136770", "EX-99.2__*.rows.txt"), "Fixed quarterly dividend ($0.16/share) | (109)")
rec(src_of("Q4 2021"), 0.16, f"$0.16 a quarter, from $0.11: '{R16}'{FX}", "fixed dividend raised to $0.16 a quarter; '" + quote(P421, "Based on the fourth-quarter financial performance, Devon declared a "
    "record high fixed-plus-variable dividend payout of $1.00 per share.") + "'; '" + quote(P421, "the board has expanded the company’s share-repurchase authorization by 60 percent to $1.6 billion") + "'")
rec(src_of("Q1 2022"), 0.16, f"$0.16 a quarter: the fixed part of the $1.27 declared{FX}", "fixed dividend $0.16 a quarter; '" + quote(P122, "Devon declared a fixed-plus-variable dividend payout of $1.27 per share "
    "payable on Jun. 30, 2022.") + "'; '" + quote(P122, "As of the end of April, Devon repurchased 19.1 million shares at a total cost of $891 million.") + "'")
rec(src_of("Q2 2022"), 0.16, f"$0.16 a quarter: the last fixed rate stated; the release gives the $1.55 declared as one sum{FX}", "fixed dividend $0.16 a quarter; '" + quote(P222, "Devon declared a fixed-plus-variable "
    "dividend of $1.55 per share, an increase of 22 percent from the previous quarter.") + "'; '" + quote(P222, "As of the end of July, Devon repurchased 23.9 million shares, or 4 percent of its outstanding shares, at a total "
    "cost of $1.2 billion.") + "'")
rec(SQ2, 0.18, f"$0.18 a quarter: raised '{R18}'{FX}", "fixed dividend raised to $0.18 a quarter; '" + quote(Q222, "The dividend consists of an $0.18 per share fixed quarterly dividend and a $1.37 per share variable quarterly "
    "dividend") + "'; '" + quote(P222, "As of the end of July, Devon repurchased 23.9 million shares, or 4 percent of its outstanding shares, at a total cost of $1.2 billion.") + "'")
rec(src_of("Q3 2022"), 0.18, f"$0.18 a quarter: the fixed part of the $1.35 declared{FX}", "fixed dividend $0.18 a quarter; '" + quote(P322, "Devon declared a fixed-plus-variable dividend of $1.35 per share, an increase of 61 "
    "percent from the third quarter of 2021.") + "'; '" + quote(P322, "the company has repurchased 25.2 million shares since the commencement of the program, at a total cost of $1.3 billion.") + "'")
rec(src_of("Q4 2022"), 0.20, f"$0.20 a quarter, from $0.18: '{R20}'{FX}", "fixed dividend raised to $0.20 a quarter; '" + quote(P422, "Devon declared a fixed-plus-variable dividend of $0.89 per share.") + "'; '" + quote(P422,
    "the company has repurchased 26 million shares since the commencement of the program, at a total cost of $1.3 billion.") + "'")
rec(src_of("Q1 2023"), 0.20, f"$0.20 a quarter: the fixed part of the $0.72 declared{FX}", "fixed dividend $0.20 a quarter; '" + quote(P123, "Devon declared a fixed-plus-variable dividend of $0.72 per share.") + "'; '" + quote(P123,
    "the company has increased its share-repurchase authorization by 50 percent to $3.0 billion") + "'")
rec(src_of("Q2 2023"), 0.20, f"$0.20 a quarter: the fixed part of the $0.49 declared{FX}", "fixed dividend $0.20 a quarter; '" + quote(P223, "Devon declared a fixed-plus-variable dividend of $0.49 per share.") + "'; '" + quote(P223,
    "Since program inception in late 2021, the company has repurchased 39.6 million shares, at a total cost of $2.1 billion.") + "'")
rec(src_of("Q3 2023"), 0.20, f"$0.20 a quarter: the fixed part of the $0.77 declared{FX}", "fixed dividend $0.20 a quarter; '" + quote(P323, "Devon declared a fixed-plus-variable dividend of $0.77 per share, an increase of 57 "
    "percent from the second quarter of 2023.") + "'; '" + quote(P323, "Since commencement of the program, Devon has repurchased approximately 40 million shares, at a total cost of $2.1 billion.") + "'")
rec(src_of("Q4 2023"), 0.22, f"$0.22 a quarter: the board's approval to '{R22}'{FX}", "fixed dividend raised to $0.22 a quarter; '" + quote(P423, "Devon declared a fixed-plus-variable dividend of $0.44 per share") + "'; '" + quote(P423,
    "In the fourth quarter, Devon repurchased 5.2 million shares at a total cost of $234 million.") + "'")
rec(src_of("Q1 2024"), 0.22, "$0.22 a quarter: '" + quote(P124, "The dividend payout consists of the fixed dividend at $0.22 per share and a variable distribution of $0.13 per share.") + f"'{FX}",
    "fixed dividend $0.22 a quarter, with a variable $0.13; '" + quote(P124, "Since program inception in late 2021, the company has repurchased 49.5 million shares, at a total cost of $2.5 billion.") + "'")
rec(src_of("Q2 2024"), 0.22, "$0.22 a quarter: '" + quote(P224, "The dividend payout consists of the fixed dividend at $0.22 per share and a variable distribution of $0.22 per share.") + f"'{FX}",
    "fixed dividend $0.22 a quarter, with a variable $0.22; '" + quote(P224, "the company has increased its share-repurchase authorization by 67 percent to $5 billion.") + "'")
rec(src_of("Q3 2024"), 0.22, "$0.22 a quarter: '" + quote(P324, "Devon declared its fixed quarterly cash dividend of $0.22 per share") + "'", "fixed dividend $0.22 a quarter; '" + quote(P324,
    "Devon has elected not to declare a variable dividend in the current quarter.") + "'; '" + quote(P324, "Since program inception in late 2021, Devon has repurchased $3.0 billion of common stock.") + "'")
rec(src_of("Q4 2024"), 0.24, f"$0.24 a quarter: '{R24}'", "fixed dividend raised to $0.24 a quarter; '" + quote(P424,
    "Since the inception of the share repurchase program, the company has repurchased 69.0 million shares, at a total cost of $3.3 billion.") + "'")
for quarter, p, s in (("Q1 2025", P125, "77.5 million shares, at a total cost of $3.6 billion."), ("Q2 2025", P225, "85.4 million shares, at a total cost of $3.9 billion.")):
    rec(src_of(quarter), 0.24, "$0.24 a quarter: '" + quote(p, "Devon declared its fixed quarterly cash dividend of $0.24 per share") + "'", "fixed dividend $0.24 a quarter; '" + quote(p,
        "Since the inception of the share repurchase program, the company has repurchased " + s) + "'")
rec(src_of("Q3 2025"), 0.24, "$0.24 a quarter: '" + quote(P325, "Devon declared its fixed quarterly cash dividend of $0.24 per share") + "'", "fixed dividend $0.24 a quarter; '" + quote(P325,
    "During the third quarter, Devon repurchased 7.3 million of its shares for $250 million.") + "'")
rec(src_of("Q4 2025"), 0.24, "$0.24 a quarter: '" + quote(P425, "For the first quarter of 2026, a dividend of $0.24 per share is payable on Mar. 31, 2026") + "'; the planned $0.315 is no rate before the board declares it",
    "fixed dividend $0.24 a quarter; '" + quote(P425, "Devon plans to increase the quarterly dividend rate by 31 percent to $0.315 per share following merger close, subject to board approval.") + "'; '" + quote(P425,
    "In connection with the announcement of the merger with Coterra, the company suspended share repurchasing activity") + "'")
rec(src_of("Q1 2026"), 0.24, "$0.24 a quarter, the last one declared: '" + quote(P126, "Devon has not yet declared a quarterly dividend during the second quarter due to the pending merger with Coterra Energy.") + "'",
    "fixed dividend $0.24 a quarter; '" + quote(P126, "the company expects to declare a quarterly dividend for the second quarter of $0.315 per share.") + "'; '" + quote(P126, "During the first quarter, Devon repurchased shares "
    "for $69 million.") + "'")
rec(src_of("Q2 2026"), 0.32, f"$0.32 a quarter: the board '{R32}'", "fixed dividend raised to $0.32 a quarter; '" + quote(P226, "through its new $8.0 billion share repurchase program, approved by the board in conjunction with the "
    "merger close.") + "'; '" + quote(P226, "the company repurchased 4.3 million shares for $197 million") + "'")
rec(src_of("Q3 2026"), 0.32, "$0.32 a quarter: '" + quote(P326, "declared a fixed quarterly cash dividend of $0.32 per share for the fourth quarter") + "'", "fixed dividend $0.32 a quarter; '" + quote(P326,
    "During the third quarter, the company repurchased 8.9 million shares for $414 million") + "' of an $8.0 billion program")
f["dividends"].sort(key=lambda x: x["published"])

# ── acquisitions, asset sales, the merger and closings: text only, each from the first Devon filing read that states it ──


def deal(sid, status, t):
    f["deals"].append({"published": sp(sid), "source": sid, "status": status, "text": t})


X = lambda acc: path(acc, "EX-99.1__*.rows.txt")  # noqa: E731
AGM, AGC, ACO, AHS, AVO, ACC, ALS, AEF = ("0001193125-24-176302", "0001193125-24-232292", "0001193125-26-032720", "0001193125-26-140060", "0001193125-26-204738", "0001193125-26-211971",
                                          "0001193125-26-233515", "0001193125-26-417944")
SGM = src(AGM, "Devon 8-K: agreement to acquire Grayson Mill (Items 1.01 and 3.02)", "a pending acquisition, paid in cash and shares")
SGC = src(AGC, "Devon 8-K: resale of the shares issued for Grayson Mill (Item 8.01)", "a completed acquisition")
SCO = src(ACO, "Devon 8-K: merger agreement with Coterra Energy (Items 1.01 and 7.01)", "a pending merger")
SHS = src(AHS, "Devon 8-K: antitrust waiting period for the merger with Coterra expired (Item 8.01)", "a pending merger")
SVO = src(AVO, "Devon 8-K: stockholders approve the share issue for the merger with Coterra (Item 5.07)", "a pending merger")
SCC = src(ACC, "Devon 8-K: merger with Coterra Energy completed (Item 2.01)", "a completed merger, paid in shares")
SLS = src(ALS, "Devon 8-K: federal leases in the Delaware Basin acquired (Items 7.01 and 8.01)", "a completed acquisition")
SEF = src(AEF, "Devon 8-K: agreement to sell the Eagle Ford assets (Items 7.01 and 8.01)", "a pending sale")
COT = "the all-stock merger with Coterra Energy, 0.70 Devon shares for each Coterra share"
deal(src_of("Q2 2022"), "completed", "completed after the quarter: '" + quote(P222, "In June, Devon announced a bolt-on acquisition in the core of the basin, adding a contiguous position of 38,000 net acres directly offsetting and "
     "overlapping Devon’s existing leasehold.") + "' (the Williston Basin); '" + quote(P222, "With the acquisition now closed") + "'")
deal(SQ2, "completed", "completed after the quarter: '" + quote(Q222, "In July 2022, Devon completed its acquisition of producing properties and leasehold interests located in the Williston Basin for cash consideration of approximately "
     "$830 million, net of purchase price adjustments.") + "'")
deal(src_of("Q3 2022"), "completed", "completed: '" + quote(P322, "During the third quarter, the company closed on acquisitions in the Williston Basin and Eagle Ford for $2.5 billion.") + "' (RimRock on July 21, 2022, and '" +
     quote(P322, "At the end of September, Devon closed on its acquisition of Validus Energy.") + "')")
quote(P322, "closing the RimRock acquisition on July 21, 2022")
deal(SGM, "pending", "pending, in no figure or share count: Grayson Mill, in the Williston Basin, for '" + quote(path(AGM, E8), "$3,250,000,000.00 in cash") + "' and '" + quote(path(AGM, E8), "37,210,292 shares of common stock") +
     "'; '" + quote(path(AGM, E8), "expected to occur during the third quarter of 2024") + "'")
deal(src_of("Q2 2024"), "pending", "pending, in no figure or share count: Grayson Mill, in the Williston Basin, for $3.25 billion in cash and 37.2 million shares; '" + quote(P224, "with the addition of 307,000 net acres and approximately "
     "100,000 Boe per day.") + "'")
deal(SGC, "completed", "completed, in no figure or share count shown yet: the filing registers '" + quote(path(AGC, E8), "the shares of Common Stock issued to the Sellers (or their permitted transferees) upon consummation of the Grayson Mill "
     "Acquisition") + "', up to 37,338,223 shares, for resale")
quote(path(AGC, E8), "covering the resale of up to 37,338,223 shares of Common Stock")
deal(src_of("Q3 2024"), "completed", "completed: '" + quote(P324, "On Sept. 27, 2024, Devon closed its previously announced acquisition of Grayson Mill Energy.") + "', in the figures and the share count from that day")
deal(src_of("Q4 2024"), "pending", "pending: '" + quote(P424, "On Jan. 31, 2025, Devon and BPX, its partner in the Blackhawk Field in the Eagle Ford, agreed to dissolve the partnership within the play.") + "'; '" + quote(P424,
     "The transaction is expected to close on Apr. 1, 2025") + "'")
deal(src_of("Q1 2025"), "pending", "pending: '" + quote(P125, "On May 5, 2025, Devon agreed to sell its equity interest in the Matterhorn Pipeline for approximately $375 million.") + "'; completed: '" + quote(P125,
     "On Apr. 1, 2025, the company closed its previously announced Eagle Ford partnership dissolution.") + "'")
deal(src_of("Q2 2025"), "completed", "completed: '" + quote(P225, "During the second quarter, Devon divested its equity interest in the Matterhorn Pipeline for $372 million, resulting in a $307 million gain") + "'; '" + quote(P225,
     "On August 1, 2025, Devon acquired all outstanding noncontrolling interests in Cotton Draw Midstream (CDM) for $260 million") + "'")
deal(SCO, "pending", f"pending, in no figure or share count: {COT}; '" + quote(path(ACO, E8), "the Company’s existing stockholders and Coterra’s existing stockholders will own approximately 54% and 46%, respectively, of the combined "
     "company.") + "'")
quote(path(ACO, E8), "converted automatically into the right to receive 0.70 (the “Exchange Ratio”) shares of common stock")
deal(SHS, "pending", f"pending, in no figure or share count: {COT}; '" + quote(path(AHS, E8), "The closing of the Merger is expected to occur in the second quarter of 2026") + "'")
deal(SVO, "pending", f"pending, in no figure or share count: {COT}, its share issue approved by Devon's stockholders on May 4, 2026")
deal(src_of("Q1 2026"), "pending", f"pending, in no figure or share count: {COT}; '" + quote(P126, "the merger is expected to close on or around May 7, 2026.") + "'")
deal(SCC, "completed", f"completed on May 7, 2026, in no figure or share count shown yet: {COT}")
quote(X(ACC), "today announced the successful completion of their previously announced all-stock merger")
quote(path(ACC, E8), "was automatically converted into the right to receive 0.70 shares of common stock")
deal(SLS, "completed", "completed: '" + quote(path(ALS, E8), "On May 20, 2026, Devon completed the acquisition of 16,300 net undeveloped acres of Delaware Basin acreage in Lea and Eddy Counties, New Mexico, for approximately $2.6 "
     "billion") + f"'; and on May 7, 2026, in no figure or share count shown yet, {COT}")
deal(src_of("Q2 2026"), "completed", f"completed on May 7, 2026, in the figures and the share count from that day: {COT}; and federal leases in the Delaware Basin for $2.6 billion")
deal(SEF, "pending", "pending, the assets still in every figure shown: Devon '" + quote(path(AEF, E8), "agreed to sell certain oil and gas assets located in the Eagle Ford in South Texas to the Purchaser for $4.2 billion in cash") +
     "' (Crescent Energy); '" + quote(path(AEF, E8), "The transaction is expected to close in the fourth quarter of 2026 or early 2027") + "'")
deal(src_of("Q3 2026"), "pending", "pending, the assets still in every figure shown: '" + quote(P326, "agreed to sell the Eagle Ford assets for $4.2 billion in cash; closing expected in early 2027") + "'; '" + quote(P326,
     "Devon acquired a 25% interest in the Solitude Pipeline System") + "'")
f["deals"].sort(key=lambda x: x["published"])
# the FY2017 10-K is the last to tabulate quarterly prices: no later check of the price series against a filing

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_dvn_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "boe", p["raw"]["boe_d"], p["raw"]["boe_d_prior"], p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m",
          p["pretax_margin"], p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][60:85],
          p["raw"]["deriv_m"], p["raw"]["deriv_prior_m"])
for v in f["history_vintages"][15:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], list(v["eps_excluded"]), v["sources"], v["note_sources"])
for x in [x for k in ("dividends", "deals", "guides") for x in f[k] if x["published"] >= START]:
    print(x["published"], x["source"], x.get("quarterly", ""), x.get("fy", ""), (x.get("text") or x.get("display") or "")[:90])
