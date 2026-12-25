#!/usr/bin/env python3
"""Extend retro/facts/APA.json with 2022-2026 (filings that count from 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_apa.py and its later parts: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist
is written. No filing accepted after 2026-12-18 is downloaded or cited. The registrant is APA Corporation (CIK 1841666); Apache Corporation's own
reports of these years (CIK 6769, to January 2025) repeat the subsidiary's figures and are not used. The downloads (outside the repository):

    python3 retro/tools/edgar.py index 1841666 <dir>/1841666
    python3 retro/tools/edgar.py fetch 1841666 <dir>/1841666 --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K

    python3 -I retro/generators/apa/gen_apa_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/APA.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_apa_2022.json

--facts-in is the 2008-2021 sheet gen_apa_2018.py writes; without it the sheet on disk is cut back to its facts of 2008-2021. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "APA.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2022-01-01", "2026-12-18", "2021-12-31"
OLD_SHA = "0b3d2fa648b3faabd99a7df771570a6dd4e760f7f8d31cabab0243796b54bade"
PARENT = 1841666
ROWS = {r[3]: (r, cik) for cik in (PARENT,) for r in json.load(open(os.path.join(SP, str(cik), "allrows.json")))}
chart = retro_tool.chart("APA")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"])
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
    hits = glob.glob(os.path.join(SP, "*", "*", acc, pat))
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


def figures(p, x, n, skip=1):
    x = re.sub(r"\s+", " ", x).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[skip:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (percent changes dropped)."""
    hits = rows_of(p, label, after)
    assert len(hits) > nth, (os.path.basename(p), label, after)
    return figures(p, hits[nth], n)


def total(p, n, after):
    """The first row without a label (its first cell is a figure) after the line matching `after`: a statement's total line."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    return figures(p, next(x for x in lines[i0:] if "|" in x and NUM.match(x.split("|")[0].strip())), n, 0)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc][0]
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
    sid = f"AP{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{ROWS[acc][1]}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
DAYS = lambda y, q: (dt.date(y + (q == 4), q * 3 % 12 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
YEAR = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (around the start of August)", 2: "Q3 print (around the start of November)", 3: "Q4 and full-year print (in February)",
        4: "Q1 print (around the start of May)"}
OPS, EXP = r"^REVENUES AND OTHER:", r"^(COSTS AND|OPERATING) EXPENSES:"
E = "EX-99.1__*.rows.txt"
PTX = r"NET INCOME( \(LOSS\))? BEFORE INCOME TAXES"
PER = r"^NET (INCOME|LOSS)( \(LOSS\))? PER COMMON SHARE"
WASH = r"^WEIGHTED.AVERAGE NUMBER OF COMMON"
# lines inside "revenues and other" that are not production revenues, in the statements' words
EXTRA = {"deriv": (r"Derivative instrument (gains?( \(loss(es)?\))?|loss(es)?)(, net)?", "derivative instrument gains or losses"),
         "divest": (r"(Gain|Loss)( \((loss|gain)\))? on divestitures?(, net)?", "gains or losses on divestitures"),
         "purch": (r"Purchased oil and gas sales", "sales of purchased oil and gas"),
         "gom": (r"(Loss|Losses|Gains? \(loss(es)?\)) on previously sold Gulf of (Mexico|America) properties", "gains or losses on previously sold Gulf of Mexico properties")}


def revenues(p, n):
    """The statement's revenues total: the last row without a label between the revenue and the expense headings."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.search(OPS, x))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.search(EXP, x))
    return figures(p, [x for x in L[i0:i1] if "|" in x and NUM.match(x.split("|")[0].strip())][-1], n, 0)


def inside(p, label):
    """Whether the first statement of operations holds a row `label` between its revenue and expense headings."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.search(OPS, x))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.search(EXP, x))
    return any(re.fullmatch(label, x.split("|")[0].strip()) for x in L[i0:i1] if "|" in x)


def volumes(p, q, after):
    """The company's total daily volume after a heading: the quarter, the year-ago quarter, the year, the year before (None where not given). From the
    Q3 2014 release the table also shows the quarter before and percent changes ("5%", "NM"), which are dropped."""
    x = re.sub(r"\s+", " ", rows_of(p, r"Total ?(\(\d\))?", after=after)[0]).strip()
    v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    assert len(v) == {True: {2: 2, 3: 3}, False: {4: 4, 5: 5}}[q == 1].get(len(v)), (p, x)
    return {2: lambda: (v[0], v[1], None, None), 3: lambda: (v[0], v[2], None, None), 4: lambda: tuple(v), 5: lambda: (v[0], v[2], v[3], v[4])}[len(v)]()


def debt_of(p, word):
    """The balance sheet's debt of one maturity: one line, or Apache's and Altus's own (to the Q4 2021 release)."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.fullmatch(r"Cash and cash equivalents", x.split("|")[0].strip()))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.match(r"Common shares outstanding", x))
    hits = [x for x in L[i0:i1] if "|" in x and re.fullmatch(rf"{word} [Dd]ebt ?(- ?(Apache ?\*?|Altus))?", x.split("|")[0].strip())]
    assert 1 <= len(hits) <= 2, (p, word, hits)
    return sum(figures(p, x, 2)[0] for x in hits)


def one_offs(p, fy, items, unreal, adjusted, unreal_label=r"Unrealized derivative instrument .*"):
    """The after-tax items of the release's full-year table (before tax, tax, after tax and per share, for two years), the first year's. The table must add up to the
    company's adjusted figure with the unrealized derivative line `unreal`; the sum of the one-offs without that line, which recurs, comes back with the income."""
    after = r"^For the Year ?Ended ?(December 31, \d{4})? ?\| ?For the Year ?Ended"
    inc = row(p, r"Net income( \(loss\))? attributable to common stock", 8, after=after)[2:4]
    got = 0.0
    for lab, v in items:
        x = row(p, lab, 8, after=after)[2]
        assert x == v, (fy, lab, x)
        got += x
    u = row(p, unreal_label, 8, after=after)[2]
    a = row(p, r"Adjusted Earnings \(Non-GAAP\)", 8, after=after)
    assert u == unreal and abs(inc[0] + got + u - a[2]) <= 1 and a[3] == adjusted, (fy, got, u, a)
    print(fy, "income", inc, "one-offs after tax", got, "without them", inc[0] + got, "reported / without", round(inc[0] / (inc[0] + got), 4), "| with the derivative line",
          round(inc[0] / a[2], 4))
    return inc[0], inc[1], got


def full_year(p, sid, fy, note):
    """A Q4 release ahead of its 10-K: its full-year figures (the third column of the statements), in the units of the 10-K vintages."""
    q4, k = f"Q4 {fy}", f"FY{fy % 100:02d}"
    rev, pt, loe = revenues(p, 4)[2:], row(p, PTX, 4, after=OPS)[2:], row(p, "Lease operating expenses", 4, after=OPS)[2:]
    tx = sum(row(p, rf"{w} income tax (provision|benefit)( \((benefit|provision)\))?", 4, after=OPS)[2] for w in ("Current", "Deferred"))
    boed = volumes(p, 4, r"^BOE per day")[2:]
    B = [round(boed[i] * YEAR(fy - i) / 1e6, 4) for i in range(2)]
    lb = [round(loe[i] / B[i], 2) for i in range(2)]
    cf, cx = row(p, "Net cash provided by operating activities", 4)[2], -row(p, "Additions to upstream oil and gas property", 4)[2]
    return {"fy": fy, "fy_label": k, "eps": row(p, "Diluted", 4, after=PER)[2], "revenue_usd_b": round(rev[0] / 1e3, 6), "diluted_shares_m": row(p, "Diluted", 4, after=WASH)[2],
            "margin": round(pt[0] / rev[0] * 100, 2), "margin_note": f"{k} income before income taxes {mil(pt[0])} / total revenues and other ${rev[0]:,.0f}M ({q4} release)",
            "tax_rate": round(tx / pt[0], 4), "tax_note": f"{k} provision for income taxes {mil(tx)} / pre-tax {mil(pt[0])} ({q4} release)", "sales_growth": pct1(rev[1], rev[0]),
            "boe": round(B[0], 1), "boe_pct": pct1(B[1], B[0]), "loe": lb[0], "loe_pct": pct1(lb[1], lb[0]), "cash_b": round(row(p, "Cash and cash equivalents", 2)[0] / 1e3, 3),
            "fcf_b": round((cf - cx) / 1e3, 3), "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to upstream oil and gas property ${cx:,.0f}M ({q4} release)", "note": note}


def prt(acc, q, fy, fy_note=None):
    p, quarter = path(acc, E), f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    sid = src(acc, f"APA Corporation {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax income, diluted EPS, cash and debt")
    day, when = sp(sid), f["sources"][sid]["filed"]
    m_ = re.search(r"H(?:ouston|OUSTON), (\w+)\.? (\d+), (\d{4}) ?[—–]", text(p)[0])
    assert m_ and int(m_[3]) == fy + (q == 4), (acc, "release date")
    assert "(In millions, except per share data)" in text(p)[0], (acc, "one unit")
    k0 = len(LAST_ROW)
    oil, gas, boed, ngl = (volumes(p, q, x) for x in (r"^OIL VOLUME", r"^NATURAL GAS VOLUME", r"^BOE per day", r"^NGL VOLUME"))
    rate = lambda i: round((oil[i] + ngl[i] + gas[i] / 6) / 1000, 3)      # thousand Boe a day, gas at 6,000 cubic feet a barrel
    assert all(abs(rate(i) * 1000 - boed[i]) < 3 for i in range(4 if q == 4 else 2)), (quarter, "the release's own total")
    rev = revenues(p, n)
    loe, pt = row(p, "Lease operating expenses", n, after=OPS), row(p, PTX, n, after=OPS)
    e, inc, sh = row(p, "Diluted", n, after=PER), row(p, r"NET (INCOME|LOSS)( \(LOSS\))? ATTRIBUTABLE TO COMMON STOCK", n, after=OPS), row(p, "Diluted", n, after=WASH)
    # the year-ago Q4 2020 figure in the Q4 2021 release also carries the effect of Altus's preferred units
    assert all(abs(inc[i] / sh[i] - e[i]) < (0.07 if (quarter, i) == ("Q4 2021", 1) else 0.045) for i in range(2)), (quarter, inc, sh, e)
    cash, debt, std = row(p, "Cash and cash equivalents", 2)[0], debt_of(p, "Long-term"), debt_of(p, "Current")
    ex = {k: row(p, rx, n, after=OPS) for k, (rx, _) in EXTRA.items() if inside(p, rx)}
    a = row(p, r"Adjusted [Ee]arnings \(Non-GAAP\)", 8)[3::4]
    assert rows_of(p, r"Unrealized derivative instrument .*"), quarter
    gom_name = "Gulf of America" if "previously sold Gulf of America" in text(p)[0] else "Gulf of Mexico"
    days, days0 = DAYS(fy, q), DAYS(fy - 1, q)
    b, b0 = round(rate(0) * days / 1000, 4), round(rate(1) * days0 / 1000, 4)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / b, loe[1] / b0
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    parts = [f"{EXTRA[k][1].replace('Gulf of Mexico', gom_name)} of {mil(v[0])} vs {mil(v[1])}" for k, v in ex.items()]
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_d": rate(0), "boe_d_prior": rate(1), "days": days,
                 "days_prior": days0, "boe_mm": b, "boe_prior_mm": b0, "loe_m": loe[0], "loe_prior_m": loe[1]}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(rate(1), rate(0)), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"long-term debt ${debt / 1e3:.3f}B and short-term debt ${std / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (", with " + (", ".join(parts[:-1]) + " and " if len(parts) > 1 else "") + parts[-1] + " in them" if parts else ""),
         "boe_note": f"production {rate(0):.1f} thousand Boe a day vs {rate(1):.1f} (the noncontrolling interest's share of Egypt included)",
         "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS {usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q],
         "adj_note": f"the company's 'adjusted earnings' of {usd(a[0])} a diluted share vs {usd(a[1])}, which leave out unrealized derivative results as well as one-offs"}
    if "gom" in ex:
        d["gom_text"] = f"the gains or losses on previously sold {gom_name} properties"
    for k, v in ex.items():
        d["raw"].update({f"{k}_m": v[0], f"{k}_prior_m": v[1]})
    if fy_note:
        d["fy_actual"] = full_year(p, sid, fy, fy_note)
    PR.append(d)
    return p, sid


# ── the notes on the kept years' one-offs, each from the year's own Q4 release (asserted below by one_offs) ──
LEFT = "the unrealized derivative line, which recurs, not counted"
N21 = ("2021: $973M of income after $464M of listed one-offs after tax (a loss on previously sold Gulf of Mexico properties $352M, asset impairments $192M, a loss on extinguishment of debt $82M and "
       "reorganization costs $15M, less tax adjustments $85M, gains on divestitures $53M and other items $39M), which is 68% of the year without them, so the year passes the AAPL FY2002 test "
       f"({LEFT}; Q4 2021 release)")
N22 = ("2022: $3,674M of income with $1,102M of listed net benefits after tax (gains on divestitures $1,055M, tax adjustments $226M and a gain on Kinetik shares $30M, less a loss on previously sold Gulf of "
       "Mexico properties $124M, a loss on extinguishment of debt $53M, asset impairments $20M, reorganization costs $18M and other items $(6)M), which is 1.43 times the year without them, so the year "
       f"passes the mirror test for benefits, whose line is twice ({LEFT}; Q4 2022 release)")
N23 = ("2023: $2,855M of income with $1,417M of listed net benefits after tax (valuation allowance and other tax adjustments $1,627M, a debt gain of $7M and gains on divestitures $6M, less a loss on "
       "previously sold Gulf of Mexico properties $167M, asset impairments $33M, a loss on Kinetik shares $10M, reorganization costs $10M and drilling contract termination charges $3M), which is 1.99 times "
       f"the year without them, so the year passes the mirror test for benefits, whose line is twice, by a very narrow margin ({LEFT}; Q4 2023 release)")
N24 = ("2024: $804M of income after $521M of listed one-offs after tax (asset impairments $606M, a loss on previously sold Gulf of America properties $213M, reorganization costs $138M, a loss on Kinetik "
       "shares $9M and a tax revaluation $5M, less gains on divestitures $226M and other tax adjustments $224M), which is 61% of the year without them, so the year passes the AAPL FY2002 test "
       f"({LEFT}; Q4 2024 release)")
N25 = ("2025: $1,434M of income with $140M of listed net benefits after tax (gains on divestitures $234M, a debt gain of $115M, a gain on previously sold Gulf of America properties $47M and an Egyptian "
       "adjustment of $6M, less tax revaluations $162M, reorganization costs $64M and asset impairments $36M), which is 1.11 times the year without them, so the year passes the mirror test for benefits "
       f"({LEFT}; Q4 2025 release)")

P421, S421 = prt("0001193125-22-047840", 4, 2021)
P122, S122 = prt("0001193125-22-141546", 1, 2022)
P222, S222 = prt("0001193125-22-211978", 2, 2022)
P322, S322 = prt("0001193125-22-276503", 3, 2022)
P422, S422 = prt("0001193125-23-045839", 4, 2022)
P123, S123 = prt("0001193125-23-135255", 1, 2023)
P223, S223 = prt("0001193125-23-202399", 2, 2023)
P323, S323 = prt("0001193125-23-269009", 3, 2023)
P423, S423 = prt("0001193125-24-042211", 4, 2023)
P124, S124 = prt("0001193125-24-128563", 1, 2024)
P224, S224 = prt("0001193125-24-190833", 2, 2024)
P324, S324 = prt("0001193125-24-252752", 3, 2024)
P424, S424 = prt("0001193125-25-038008", 4, 2024, "GAAP diluted EPS $2.27; " + N24)
P125, S125 = prt("0001673379-25-000013", 1, 2025)
P225, S225 = prt("0001841666-25-000012", 2, 2025)
P325, S325 = prt("0001841666-25-000028", 3, 2025)
P425, S425 = prt("0001841666-26-000012", 4, 2025)
P126, S126 = prt("0001841666-26-000027", 1, 2026)
P226, S226 = prt("0001841666-26-000050", 2, 2026)
P326, S326 = prt("0001841666-26-000063", 3, 2026)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR

# ── the one-off tests, each on the year's own Q4 release: the AAPL FY2002 test (income under half the year without its charges) and its mirror for benefits (over twice) ──
AI, TR, DV_ = "Asset and unproved leasehold impairments", r"Transaction, reorganization & separation costs", "Gain on divestitures, net"
NE = r"Noncontrolling interest & tax barrel impact on Egypt adjustments"
VA, VE = r"Valuation allowance and other tax adjustments( \*\*)?", "Valuation allowance and EPL revaluation"
GM, KN = r"(\(Gains\) losses|Loss) on previously sold Gulf of (Mexico|America) properties", r"Kinetik equity investment mark-to-market .*"
LX = r"(\(Gain\) ?/ ?[Ll]oss|Loss|Gain) on extinguishment of debt"
T21 = one_offs(P421, 2021, [(AI, 192), ("Noncontrolling interest impact on Altus impairments", -26), (NE, -12), (VA, -85), (LX, 82), (GM, 352), (TR, 15), (DV_, -53),
                            ("Drilling contract termination charges and other", -1)], 25, 3.90)
T22 = one_offs(P422, 2022, [(AI, 20), (NE, -1), (VA, -226), (LX, 53), (GM, 124), (KN, -30), (TR, 18), (DV_, -1055), ("Other", -5)], -12, 7.68)
T23 = one_offs(P423, 2023, [(AI, 33), (VA, -1627), (LX, -7), (GM, 167), (KN, 10), ("Drilling contract termination charges", 3), (TR, 10), (DV_, -6)], -40, 4.53)
T24 = one_offs(P424, 2024, [(AI, 606), (VE, 5), ("Other tax adjustments", -224), (GM, 213), (KN, 9), (TR, 138), (DV_, -226)], 6, 3.77)
T25 = one_offs(P425, 2025, [(AI, 36), (NE, -6), (VE, 162), (LX, -115), (GM, -47), (TR, 64), (DV_, -234)], 60, 3.77)
assert [t[1] for t in (T21, T22, T23, T24, T25)] == [2.59, 11.02, 9.25, 2.27, 3.99]
for (inc, _, o), want in zip((T21, T22, T23, T24, T25), (464, -1102, -1417, 521, -140)):
    assert o == want and 0.5 < inc / (inc + o) < 2                 # every year stands at GAAP
assert round(T23[0] / (T23[0] + T23[2]), 3) == 1.985

# ── history vintages: the FY2021-FY2025 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY20"
X = dict(prev["eps_excluded"])
_n = prev["normalization"]
T12, T12B = _n[_n.index("2012: the one-offs listed without Argentina"):_n.index("; 2012's $1.00 is the figure")], _n[_n.index("2012's $1.00 is the figure"):]
KSRC14 = next(s for s, x in f["sources"].items() if x["title"].startswith("Apache Corporation 8-K of 2014-07-17"))
S412 = next(p["source"] for p in f["prints"] if p["quarter"] == "Q4 2012")
KEPT = {2012: (T12 + "; " + T12B, [KSRC14, S412]), 2021: (N21, [S421]), 2022: (N22, [S422]), 2023: (N23, [S423]), 2024: (N24, [S424]), 2025: (N25, [S425])}
OLDQ4 = {y: next(p["source"] for p in f["prints"] if p["quarter"] == f"Q4 {y}") for y in range(2013, 2021)}
WHY1 = {2021: "APA Corporation (APA or the Company), is an independent energy company that explores for, develops, and produces natural gas, crude oil, and NGLs.",
        2022: "APA Corporation (APA or the Company), is an independent energy company that owns consolidated subsidiaries that explore for, develop, and produce natural gas, crude oil, and NGLs.",
        2024: "APA Corporation (APA or the Company), is an independent energy company that owns subsidiaries that explore for, develop, and produce crude oil, natural gas, and NGLs.",
        2025: "APA Corporation (APA or the Company) is an independent energy company that owns subsidiaries that explore for, develop, and produce crude oil, natural gas, and NGLs."}
WHY1[2023] = WHY1[2022]
WHY2 = ("The Company’s revenues, earnings, cash flow, capital investments and, ultimately, future rate of growth are highly dependent on the prices the Company receives for its crude oil, "
        "natural gas, and NGLs")
CL1 = ("Exposure has not been material to date, although a change in existing regulations could adversely affect the Company’s cash flows and results of operations.")
CL2 = {2021: "Any such legislation or regulatory programs could also increase the cost of consuming, and thereby reduce demand for, oil, natural gas, and NGLs."}
CL2[2022] = CL2[2021]
CL2[2023] = CL2[2024] = "These developments could adversely impact the demand for products powered by or manufactured with hydrocarbons"
CL2[2025] = "Further developments could adversely impact the demand for products powered by or manufactured with hydrocarbons"
SEGT = {"Oil": "Oil revenues", "Natural gas": "Natural gas revenues", "Natural gas liquids": "Natural gas liquids revenues"}


def last_of(p, label, after, nth):
    """The company total (last figure) of the nth row of a segment table whose number of columns changes with the segments."""
    x = rows_of(p, label, after)[nth]
    n = len([c for c in (c.strip() for c in re.sub(r"\s+", " ", x).split("|")[1:]) if NUM.match(c)])
    assert n in (5, 6), x
    return figures(p, x, n)[-1]


def vintage(acc, fy):
    global prev
    p = path(acc, "10-K__*.rows.txt")
    k, fl = f"FY{fy}", f"FY{fy % 100:02d}"
    doc, low = f"{k} 10-K", text(p)[0].lower()
    sid = src(acc, f"APA Corporation {doc}", f"history vintage {k} ({fy - 9}-{fy}); the dividend; the 'why'")
    assert not re.search(r"cyclical|commodity business", low), k
    quote(p, "SELECTED FINANCIAL DATA Omitted.")                    # the statements' three years (the ACN FY21 rule)
    yr3 = [str(fy - i) for i in range(3)]
    eps = dict(zip(yr3, row(p, "Diluted", 3, after=PER)))
    rev3, sh3 = revenues(p, 3), row(p, "Diluted", 3, after=WASH)
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in zip(yr3, rev3)}, "revenue_sources"),
                           ("diluted_shares_m", dict(zip(yr3, sh3)), "shares_sources")):
        o[name], o[was] = {}, {}
        for t in map(str, range(fy - 9, fy + 1)):
            if t in new:
                o[name][t], o[was][t] = new[t], sid
                assert t not in prev[name] or prev[name][t] == new[t], (doc, name, t, "a restated year")
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: why for t, why in X.items() if fy - 9 <= int(t) <= fy}
    for t in ex:
        if t in eps:
            assert usd(o["eps_normalized"].pop(t)) in ex[t], (doc, t)
            o["eps_sources"].pop(t)
    assert all(v > 0 for v in o["eps_normalized"].values()) and set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (doc, o["eps_normalized"])
    pt = row(p, PTX, 3, after=OPS)[0]
    tx = sum(row(p, rf"{w} income tax (provision|benefit)( \((benefit|provision)\))?", 3, after=OPS)[0] for w in ("Current", "Deferred"))
    cf = row(p, "NET CASH PROVIDED BY OPERATING ACTIVITIES", 3)[0]
    GPT = r"Additions to Altus gathering, processing, and transmission \(GPT\) facilities"
    gpt = bool(rows_of(p, GPT))
    assert gpt == (fy == 2021), k
    cx = -(row(p, "Additions to (upstream )?oil and gas property", 3)[0] + (row(p, GPT, 3)[0] if gpt else 0))
    ca = row(p, r"CASH AND CASH EQUIVALENTS AT END OF PERIOD", 3)[0]
    OPSEG = r"^Oil, natural gas, and natural gas liquids production revenues"
    g = {lab: tuple(last_of(p, x, OPS, i) for i in range(2)) for lab, x in SEGT.items()}           # the segment note's totals, a table a year
    prod = row(p, r"Oil, natural gas, and natural gas liquids production revenues(\(1\))?", 3, after=OPS)[:2]
    assert [sum(v[i] for v in g.values()) for i in range(2)] == prod, (k, g, prod)
    g["Other revenues"] = tuple(round(rev3[i] - prod[i], 3) for i in range(2))
    boe = re.sub(r"\s+", " ", rows_of(p, r"Total", after=r"^BOE per day")[0]).strip()              # Item 7's table: percent changes between the years
    CHECK.setdefault(p, []).append(boe)
    bd = [v for v in (num(c.strip()) for c in boe.split("|")[1:] if NUM.match(c.strip())) if v > 1000]
    assert len(bd) == 3, (k, boe)
    B = [round(bd[i] * YEAR(fy - i) / 1e6, 4) for i in range(2)]
    loe3 = row(p, r"Lease operating expenses(\(1\))?", 3, after=OPS)
    lb = [round(loe3[i] / B[i], 2) for i in range(2)]
    r_ = Q[f"Q4 {fy}"]["rows"]
    assert any(f" | {rev3[0]:,.0f} | " in x and NUM.match(x.split("|")[0].strip()) for x in r_), (k, "the 10-K repeats the revenues its release printed")
    a = Q[f"Q4 {fy}"].get("fy_actual")
    if a:                                                          # and the full year its release gave
        assert (a["eps"], a["revenue_usd_b"], a["diluted_shares_m"], a["margin"], a["boe"], a["loe"]) == \
            (eps[str(fy)], o["revenue_usd_b"][str(fy)], sh3[0], round(pt / rev3[0] * 100, 2), round(B[0], 1), lb[0]), k
    kept = [int(t) for t in o["eps_normalized"]]
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    notes = [s for y in range(fy - 9, fy + 1) for s in ([OLDQ4[y]] if str(y) in ex else KEPT[y][1])]
    basis = ("; Argentina and Australia, sold in 2014 and 2015, are out of 2012 (discontinued operations), which is on the successful efforts method, adopted in the second quarter of 2016"
             if 2012 in kept else "")
    assert "cloud" not in low and "retail" not in low and "e-commerce" not in low, k
    amz = low.count("amazon")
    assert amz == (fy == 2023), (k, amz)
    if amz:
        quote(p, "the villages of Drietabbetje and Asidonhopo in the Surinamese Amazon")
    ev = low.count("electric vehicle")
    assert ev == {2021: 1, 2022: 2, 2023: 2, 2024: 3, 2025: 3}[fy], (k, ev)
    quote(p, "electric vehicle mandates")
    if fy > 2021:
        quote(p, "lower-emission products and services, including electric vehicles")
    for w in ("television", "broadcast", "streaming", "electric car", "crypto", "bitcoin", "blockchain", "generative", "artificial intelligence", "glp-1", "obesity", "weight loss"):
        assert w not in low, (k, w)
    vv = {"company": "APA Corporation", "exchange": "Nasdaq", "business_line": prev["business_line"], "margin_signal_name": prev["margin_signal_name"], **o, "eps_excluded": ex,
          "eps_first_excluded": {}, "published": sp(sid), "sources": list(dict.fromkeys(order)), "note_sources": list(dict.fromkeys(notes)), "fy_label": fl, "pe_window_start": None,
          "prev_fy_margin": round(pt / rev3[0] * 100, 2), "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / total revenues and other ${rev3[0]:,.0f}M ({doc})",
          "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
          "prev_fy_sales_growth": pct1(rev3[1], rev3[0]), "prev_fy_boe": round(B[0], 1), "prev_fy_boe_pct": pct1(B[1], B[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": doc, "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to oil and gas property{' and to gathering, processing and transmission facilities' if gpt else ''} ${cx:,.0f}M ({doc})",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0]) if v[1] > 0 else round((v[0] - v[1]) / abs(v[1]) * 100 + 0.0, 1)] for lab, v in g.items()],
          "groups_basis": f"{fl} revenues by product ({doc})", "kind": "DURABLE",
          "why": f"'{quote(p, WHY1[fy])}' '{quote(p, WHY2)}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS, each year from the latest filing that reports it so" + basis + "; the releases' 'adjusted earnings' leave out unrealized derivative results, so for no "
          "kept year do they exclude only one-offs and GAAP stands (the PEP core-earnings rule); the kept years' one-offs: " + "; ".join(KEPT[y][0] for y in kept),
          "cloud_words": f"the {k} 10-K does not contain the word 'cloud'",
          "theme_words": {"ECOMMERCE": (f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'" if not amz else
                                        f"the {k} 10-K contains neither 'retail' nor 'e-commerce' and uses 'Amazon' only for the region in Suriname"),
                          "STREAMING": "nor does it contain 'television', 'broadcast' or 'streaming'",
                          "EV": "it names electric vehicles only among the climate measures and lower-emission products that could reduce demand for its output (read under ENERGY_TRANSITION)",
                          "CRYPTO": "it does not contain 'crypto', 'bitcoin' or 'blockchain'",
                          "GENAI": "nor does it contain 'generative' or 'artificial intelligence'", "GLP1": "nor does it contain 'GLP-1', 'obesity' or 'weight loss'"},
          "transition_quote": quote(p, CL1) + "' and, of climate measures and lower-emission products, '" + quote(p, CL2[fy])}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K21, S21 = vintage("0001784031-22-000009", 2021)
K22, S22 = vintage("0001784031-23-000007", 2022)
K23, S23 = vintage("0001784031-24-000003", 2023)
K24, S24 = vintage("0002040266-25-000007", 2024)
K25, S25 = vintage("0001841666-26-000015", 2025)
E5 = {"2021": 2.59, "2022": 11.02, "2023": 9.25, "2024": 2.27, "2025": 3.99}
assert [v["eps_normalized"] for v in f["history_vintages"][-5:]] == [{"2012": 1.0, "2021": 2.59}] + [{t: v for t, v in E5.items() if int(t) <= y} for y in range(2022, 2026)]

# ── the filings behind the deals and the dividend records ──
TQ, K8 = "10-Q__*.rows.txt", "8-K__*.rows.txt"
ACC = {"ALT": ("0001193125-22-050093", K8, "APA Corporation 8-K of 2022-02-23 on Altus Midstream stock awards", "Altus Midstream no longer controlled"),
       "Q322": ("0001784031-22-000028", TQ, "APA Corporation Q3 2022 10-Q", "the dividend and repurchases"),
       "CPE": ("0001193125-24-002515", E, "APA Corporation to acquire Callon Petroleum Company (8-K exhibit 99.1)", "a pending acquisition"),
       "CPX": ("0001193125-24-083563", E, "APA Corporation completes acquisition of Callon Petroleum Company (8-K exhibit 99.1)", "a completed acquisition"),
       "Q124": ("0001784031-24-000008", TQ, "APA Corporation Q1 2024 10-Q", "the shares issued for Callon; the Kinetik shares sold"),
       "Q324": ("0002040266-24-000003", TQ, "APA Corporation Q3 2024 10-Q", "a pending sale; the end of North Sea production"),
       "Q125": ("0002040266-25-000012", TQ, "APA Corporation Q1 2025 10-Q", "a pending sale"),
       "Q226": ("0001841666-26-000053", TQ, "APA Corporation Q2 2026 10-Q", "a pending acquisition; repurchases"),
       "Q326": ("0001841666-26-000071", TQ, "APA Corporation Q3 2026 10-Q", "a pending acquisition; the dividend and repurchases")}
SD = {k: src(a, t, s) for k, (a, _, t, s) in ACC.items()}
XQ = lambda k, s: quote(path(ACC[k][0], ACC[k][1]), s)  # noqa: E731

# ── the outlooks in numbers (display only) ──
VOL, CAP = "a volume, no input of method r2 (the XOM production rule)", "a capital budget, no input of method r2"
assert {VOL, CAP} == {g["unused"] for g in f["guides"]}


def outlook(sid, p, doc, fy, s, unused=CAP):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": unused})


outlook(S421, P421, "Q4 2021 release", 2022, "Budgeting 2022 upstream capital investment of $1.6 billion, of which $200 million is dedicated to exploration and appraisal activities, primarily in Suriname")
outlook(S122, P122, "Q1 2022 release", 2022, "APA is raising capital investment guidance for the full year by approximately 8%, to $1.725 billion")
outlook(S322, P322, "Q3 2022 release", 2022, "The company expects fourth-quarter adjusted production to be in the range of 328,000 to 332,000 BOE per day", VOL)
outlook(S422, P422, "Q4 2022 release", 2023, "In 2023, APA plans to invest $2.0 to $2.1 billion in upstream oil and gas capital")
outlook(S123, P123, "Q1 2023 release", 2023, "APA is lowering full-year upstream capital investment guidance to $1.9- to $2.0 billion")
outlook(S223, P223, "Q2 2023 release", 2023, "APA is reducing full-year upstream capital investment guidance to $1.9 billion.")
outlook(S423, P423, "Q4 2023 release", 2024, "In 2024, APA plans to invest $1.9 to $2.0 billion in upstream oil and gas capital.")
outlook(S124, P124, "Q1 2024 release", 2024, "In 2024, APA plans to invest $2.7 billion in upstream oil and gas capital.")
outlook(S324, P324, "Q3 2024 release", 2025, "In 2025, as a result of a softer oil price outlook, APA plans to reduce capital to $2.5 to $2.6 billion")
outlook(S424, P424, "Q4 2024 release", 2025, "In 2025, APA plans to invest $2.5 to $2.6 billion in upstream oil and gas capital.")
outlook(S125, P125, "Q1 2025 release", 2025, "For 2025, APA is maintaining its full-year U.S. oil production guidance range of 125,000 to 127,000 barrels per day.", VOL)
outlook(S425, P425, "Q4 2025 release", 2026, "APA plans to invest $2.1 billion in total upstream capital, a 10% reduction versus 2025")
outlook(S126, P126, "Q1 2026 release", 2026, "the company is raising its U.S. oil production outlook to 122,000 barrels per day", VOL)
outlook(S226, P226, "Q2 2026 release", 2026, "APA is raising its U.S. oil production outlook to 123,000 barrels of oil per day", VOL)
outlook(S326, P326, "Q3 2026 release", 2026, "an increase in full-year U.S. oil production to 124,000 barrels per day, above the company’s initial guidance of 120,000 to 122,000 barrels per day", VOL)
outlook(S326, P326, "Q3 2026 release", 2027, "APA’s preliminary budget for 2027 upstream capital investment is $2.5 billion.")
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
rec = lambda sid, rate, note, cap: {"published": sp(sid), "source": sid, "quarterly": rate, "note": note, "capital": cap}  # noqa: E731
for (qn, p_) in ((q_, path(ROWS_ACC, E)) for q_, ROWS_ACC in ((x["quarter"], f["sources"][x["source"]]["url"].split("/")[-1][:-4]) for x in PR)):
    v_ = row(p_, "DIVIDENDS DECLARED PER COMMON SHARE", 2 if qn.startswith("Q1") else 4)[0]
    assert v_ == (0.125 if qn in ("Q4 2021", "Q1 2022", "Q2 2022") else 0.25), (qn, v_)
f["dividends"] += [
    rec(S21, .125, "$0.125 a quarter: '" + quote(K21, "in the fourth quarter of 2021, approved a further increase to its quarterly dividend to $0.125 per share.") + "'", "dividend $0.125 a quarter; '"
        + quote(K21, "In the fourth quarter of 2021, the Company repurchased 31.2 million shares at an average price of $27.14 per share, and as of December 31, 2021, the Company had remaining "
                     "authorization to repurchase 48.8 million shares.") + "'"),
    rec(S322, .25, "$0.25 a quarter: '" + quote(P322, "Announced a doubling of the quarterly dividend to an annualized rate of $1.00 per share") + "' (Q3 2022 release)", "dividend doubled to $0.25 a "
        "quarter; repurchases: '" + XQ("Q322", "The Company repurchased 2.1 million shares at an average price of $40.40 per share in October 2022, and as of October 31, 2022, the Company had "
                                               "remaining authorization to repurchase up to 62.7 million shares.") + "' (Q3 2022 10-Q)"),
    rec(S22, .25, "$0.25 a quarter: '" + quote(K22, "During the third quarter of 2022, the Company’s Board of Directors approved a further increase to its quarterly dividend to $0.25 per share.") + "'",
        "dividend $0.25 a quarter; '" + quote(K22, "The Company also repurchased 36.2 million shares of its common stock for $1.4 billion during 2022.") + "'"),
    rec(S23, .25, "$0.25 a quarter: '" + quote(K23, "During the third quarter of 2022, the Company’s Board of Directors approved an increase to its quarterly dividend from $0.125 per share to $0.25 per "
        "share.") + "'", "dividend $0.25 a quarter; '" + quote(K23, "The Company repurchased 8.7 million shares of its common stock for $329 million and paid $308 million in dividends to APA common "
        "stockholders during 2023.") + "'"),
    rec(S24, .25, "$0.25 a quarter: '" + quote(K24, "The Company pays a quarterly dividend of $0.25 per share on its common stock.") + "'", "dividend $0.25 a quarter; '" + quote(K24, "The Company "
        "repurchased 9.2 million shares of its common stock for $246 million and paid $353 million in dividends to APA common stockholders during 2024.") + "'"),
    rec(S25, .25, "$0.25 a quarter: '" + quote(K25, "The Company paid a quarterly dividend of $0.25 per share on its common stock during 2025.") + "'", "dividend $0.25 a quarter; '" + quote(K25, "The "
        "Company repurchased 12.9 million shares of its common stock for $280 million and paid $360 million in dividends to APA common stockholders during 2025.") + "'"),
    rec(SD["Q326"], .25, "$0.25 a quarter: '" + XQ("Q326", "The Company pays a quarterly dividend of $0.25 per share on its common stock.") + "' (Q3 2026 10-Q)", "dividend $0.25 a quarter; '"
        + XQ("Q326", "The Company repurchased approximately 4.5 million shares at an average price of $47.32 per share in October 2026, and as of October 31, 2026, the Company had remaining "
                     "authorization to repurchase up to 44.0 million shares.") + "'")]
assert sp(SD["Q322"]) == sp(S322)

# ── deals: text only, each from the first APA filing read that states it ──
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
new = [
    deal(S421, "pending", "a sale and a combination, pending: '" + quote(P421, "The company also recently signed an agreement to sell $805 million of mineral rights in the Delaware Basin, which is expected to "
         "close by the end of February.") + "' '" + quote(P421, "The previously announced business combination between Altus Midstream and BCP Raptor Holdco LP, the parent company of EagleClaw "
         "Midstream, is on schedule to close by the end of February") + "'"),
    deal(SD["ALT"], "completed", "a combination, completed: '" + XQ("ALT", "Altus is no longer a controlled subsidiary of the Company and Mr. Bretches is no longer an officer of Altus as of the Closing")
         + "' (the closing of Altus Midstream's business combination with BCP; the figures reported so far consolidate Altus)"),
    deal(S122, "completed", "sales and a combination, completed: '" + quote(P122, "Received approximately $1 billion in proceeds from previously announced sales of Delaware Basin minerals package and Kinetik "
         "common stock.") + "' '" + quote(P122, "the completion of the Altus Midstream transaction and its resulting deconsolidation") + "' (Kinetik is Altus Midstream's name since the combination)"),
    deal(S222, "completed", "an acquisition, completed: properties in the Texas Delaware Basin; '" + quote(P222, "The purchase price was $505 million, and the transaction closed on July 29 for a total cost of "
         "$555 million, after including post-effective date adjustments to date.") + "'"),
    deal(SD["CPE"], "pending", "an acquisition, pending: '" + XQ("CPE", "APA Corporation to Acquire Callon Petroleum Company in All-Stock Transaction") + "' '" + XQ("CPE", "each share of Callon common stock "
         "will be exchanged for a fixed ratio of 1.0425 shares of APA common stock.") + "' No reported figure holds Callon yet"),
    deal(SD["CPX"], "completed", "an acquisition, completed, its shares issued: '" + XQ("CPX", "its acquisition of Callon Petroleum Company (NYSE: CPE) has been completed.") + "' '" + XQ("CPX", "each share of "
         "Callon common stock was converted into the right to receive 1.0425 shares of APA common stock") + "' No reported figure holds Callon yet"),
    deal(SD["Q124"], "completed", "an acquisition and the sale of a stake, completed: '" + XQ("Q124", "On April 1, 2024, APA completed its acquisition of Callon Petroleum Company (Callon) in an all-stock "
         "transaction valued at approximately $4.5 billion, inclusive of Callon’s debt (the Callon acquisition).") + "' '" + XQ("Q124", "On March 18, 2024, the Company sold its remaining Kinetik Shares for "
         "cash proceeds of $428 million.") + "' The first quarter's figures hold nothing of Callon"),
    deal(S224, "completed", "sales, completed: '" + quote(P224, "Closed non-core asset sales of approximately $660 million in net proceeds, consisting of approximately 13,000 BOE per day in first-quarter 2024")
         + "' Callon is in the quarter's figures"),
    deal(S324, "pending", "a sale, pending, and a project: '" + quote(P324, "Streamlined Permian footprint with announcement of $950 million, non-core divestiture package") + "' '" + quote(P324, "Announced "
         "final investment decision (FID) on 220,000 barrels per day oil development project in Suriname") + "'"),
    deal(SD["Q324"], "pending", "a sale, pending, and a planned end of production: '" + XQ("Q324", "On September 10, 2024, APA announced it entered into an agreement to sell non-core producing properties in the "
         "Permian Basin to an undisclosed buyer for cash proceeds of $950 million, prior to customary closing adjustments.") + "' '" + XQ("Q324", "it will cease production at its facilities in the North Sea "
         "prior to 2030.") + "'"),
    deal(S424, "completed", "sales, completed: '" + quote(P424, "Transformed Permian portfolio through the acquisition of Callon Petroleum Company and the sale of conventional Central Basin Platform assets")
         + "'"),
    deal(S24, "completed", "a sale, completed: '" + quote(K24, "On December 31, 2024, APA completed the sale of non-core producing properties in the Permian Basin that had a carrying value of $1.1 billion and "
         "associated asset retirement obligation of $224 million for total cash proceeds of $869 million after closing adjustments.") + "'"),
    deal(S125, "pending", "a sale, pending: '" + quote(P125, "APA entered into an agreement to sell its New Mexico Permian assets to Permian Resources Corporation (NYSE: PR) for $608 million, prior to customary "
         "closing adjustments.") + "'"),
    deal(S225, "completed", "a sale, completed: '" + quote(P225, "the New Mexico asset sale that closed in mid-June") + "'"),
    deal(SD["Q226"], "pending", "an acquisition, pending: '" + XQ("Q226", "During the second quarter of 2026, the Company entered into an agreement to acquire Savant Alaska, LLC for approximately $70 million in "
         "upfront consideration, plus contingent payments tied to future development of the Company’s Alaska position.") + "'"),
    deal(SD["Q326"], "pending", "an acquisition, pending: '" + XQ("Q326", "The Company expects to close its acquisition of Savant Alaska, LLC during the fourth quarter of 2026, for approximately $70 million in "
         "upfront consideration, plus contingent payments tied to future development of the Company’s Alaska position.") + "'")]
XQ("Q125", "In May 2025, the Company entered into an agreement to sell certain non-core assets and leasehold in the Permian Basin, reflecting a full exit from New Mexico")
f["deals"] += sorted(new, key=lambda x: x["published"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_apa_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][8:30], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["rev_note"][28:], p["adj_note"][35:70])
for v in f["history_vintages"][-5:]:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], v["sources"], v["note_sources"])
print(Q["Q4 2024"]["fy_actual"])
for x in f["dividends"][-7:] + f["deals"][-16:] + f["guides"][-16:]:
    print(x["published"], x["source"], x.get("quarterly", ""), (x.get("text") or x.get("display") or "")[:90])
