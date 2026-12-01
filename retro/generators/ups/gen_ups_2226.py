#!/usr/bin/env python3
"""Extend retro/facts/UPS.json with 2022-2026 (filings accepted 2021-12-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_ups.py, gen_ups_1013.py, gen_ups_1417.py and gen_ups_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change
is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are
read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1090727 <dir>
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2021-12-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ups/gen_ups_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/UPS.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ups_2226.json

--facts-in is the 2008-2021 sheet gen_ups_1821.py writes (default: retro/facts/UPS.json, which must then hold 2008-2021 only).
What the batch reads and decides is in retro/README.md, "UPS 2022-2026".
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
START, CUT = "2022-01-01", "2026-11-27"
CIK = 1090727
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("UPS")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
assert not chart.get("events", {}).get("splits"), "Yahoo's UPS series records a split or distribution: encode it first"
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "UPS.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").rstrip("%").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")
FN = r"( ?\(\d\)(,? \(\d\))*)?"      # a footnote marker after a label: ' (1)', ' (1), (2)', ' (1) (2)', '(2)'


def row(p, label, anchor=None, after=None, n=None, until=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`) and before the next line matching `until`, whose other cells are numbers; returns (numbers,
    the row's text). A change column the converter splits ('(13.7 | )%') is joined for parsing only; 'N/A', 'NA' and 'N/M' cells are
    dropped. The row's own text goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    end = next((k for k in range(i + 1, len(ls)) if until and re.search(until, ls[k])), len(ls))
    for k in range(i, end):
        cells = [c.strip() for c in ls[k].replace(" | )%", ")%").split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c not in ("N/A", "NA", "N/M")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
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
NEXT_ID = [max(int(k[2:]) for k in old["sources"]) + 1]
assert NEXT_ID[0] == 93, NEXT_ID


def src(acc, title, supports):
    sid = f"UP{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)


# ── the five 10-Ks of the range (history vintages; Item 6 is '[Reserved]' in each, so three years from the statements) and the
# release accessions ──
K = {2021: "0001090727-22-000007", 2022: "0001090727-23-000006", 2023: "0001090727-24-000008", 2024: "0001090727-25-000019",
     2025: "0001628280-26-008432"}
DK = {y: path(a, "10-K__*.rows.txt") for y, a in K.items()}
REL = {"Q4 2021": "0001090727-22-000004", "Q1 2022": "0001090727-22-000019", "Q2 2022": "0001193125-22-201511",
       "Q3 2022": "0001090727-22-000044", "Q4 2022": "0001090727-23-000003", "Q1 2023": "0001090727-23-000021",
       "Q2 2023": "0001090727-23-000035", "Q3 2023": "0001090727-23-000050", "Q4 2023": "0001090727-24-000004",
       "Q1 2024": "0001090727-24-000024", "Q2 2024": "0001090727-24-000041", "Q3 2024": "0001090727-24-000057",
       "Q4 2024": "0001090727-25-000004", "Q1 2025": "0001090727-25-000046", "Q2 2025": "0001090727-25-000061",
       "Q3 2025": "0001628280-25-046550", "Q4 2025": "0001628280-26-003510", "Q1 2026": "0001628280-26-027717",
       "Q2 2026": "0001628280-26-049912", "Q3 2026": "0001628280-26-067381"}
D1 = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
for y in K:      # Item 6 is reserved in every 10-K of the range (asserted)
    assert any(re.fullmatch(r"Item 6\. \[Reserved\]", l) for l in lines(DK[y])), y


def tables(q):
    """The exhibit that holds the quarter's 'Selected Financial Data' table: the financial schedules filed as exhibit 99.2 (Q4 2021 to
    Q2 2026). The Q3 2026 8-K files the release alone (its schedules were posted on the website, not filed): None."""
    qa = rf"^Selected Financial( Data)? [—–-] {QN[int(q[1])]} Quarter$"
    hits = [c for c in sorted(glob.glob(os.path.join(SP, "*", REL[q], "EX-99.*.rows.txt"))) if any(re.search(qa, l) for l in lines(c))]
    assert len(hits) <= 1, (q, hits)
    return (hits[0], qa) if hits else (None, qa)


def release_date(q):
    """The release's own dateline ('ATLANTA – February 1, 2022 – UPS ...')."""
    m = re.search(r"ATLANTA\s*[-–—]\s*([A-Z][a-z]+ \d{1,2}, \d{4})\s*[-–—]", joined(D1[q]))
    assert m, q
    return m.group(1)


SK = {}
SQ = {}


def prt_src(q):
    p, _ = tables(q)
    if p is None:
        return src(REL[q], f"UPS {q} results (8-K exhibit 99.1, the press release of {release_date(q)}; its financial schedules were "
                           "posted on the company's website, not filed)",
                   f"{q}: revenue (the segment revenues the release prints, summed), U.S. Domestic Package average daily volume (the cost "
                   "per piece reconciliation), International Package operating profit, operating profit, income before income taxes and "
                   "diluted EPS (the release's non-GAAP adjusted reconciliations)")
    return src(REL[q], f"UPS {q} results (8-K exhibits 99.1 and 99.2, the press release of {release_date(q)} and its financial schedules)",
               f"{q}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, operating profit, "
               "income before income taxes, diluted EPS and diluted shares (the adjusted income data rows where the quarter's table prints "
               "them)")


# ── the quarterly prints: the financial schedules' own tables, each figure against the year-ago quarter as the release shows it; the
# adjusted income data rows where the quarter's table prints them (the ACN rule). Titles: 'As Adjusted Income Data (1):', 'As Adjusted
# Statement of Income Data (1):' (Q4 2022), 'Non-GAAP Adjusted Income Data (1):' (from Q3 2024) ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January or early February)",
        4: "Q1 print (late April)"}
ADJ = r"(?i)^(Non-GAAP )?(As )?adjusted (Statement of )?income data"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


def prt(q):
    """One print: the first 'Selected Financial Data - <n> Quarter' table and the first 'Average Daily Package Volume' table after it."""
    sid = prt_src(q)
    SQ[q] = sid
    p, qa = tables(q)
    day, when = pub(REL[q])
    qq, fy = int(q[1]), int(q[3:])
    nxt = r"^Selected (Financial|Operating) Data"
    ls = lines(p)
    i0 = next(k for k, l in enumerate(ls) if re.search(qa, l))
    i1 = next(k for k in range(i0 + 1, len(ls)) if re.search(nxt, ls[k]))
    a0 = re.escape(ls[i0]) + "$"

    def r(label, after=None):
        return row(p, label, a0, after, until=nxt)

    rv, t_rv = r(r"Total revenue")
    intl, t_i = r(r"International Package( \(\d\))?", r"(?i)^Operating profit")
    oi, t_oi = r(r"Total operating profit( \(loss\))?")
    pti, t_pt = r(r"Income( \(loss\))? before income taxes")
    eps, t_e = r(r"Diluted earnings( \(loss\))? per share")
    sh, t_s = r(r"Diluted", r"(?i)^Weighted[- ]average shares outstanding")
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", a0, r"^Average Daily Package Volume")
    assert i0 < ls.index(t_a), q
    rows = {"revenue": t_rv, "intl": t_i, "operating_profit": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "adv": t_a}
    adj = {}
    assert any(re.search(ADJ, ls[k]) for k in range(i0, i1)), (q, "every quarter of the range prints adjusted rows")
    intl_a, t_ia = r(r"International Package" + FN, ADJ)
    oi_a, t_oa = r(r"Total operating profit" + FN, ADJ)
    pti_a, t_pa = r(r"Income before income taxes" + FN, ADJ)
    eps_a, t_ea = r(r"Diluted earnings per share" + FN, ADJ)
    rows.update(intl_adjusted=t_ia, operating_profit_adjusted=t_oa, pretax_adjusted=t_pa, eps_adjusted=t_ea)
    if intl_a[:2] != intl[:2]:
        adj["intl"] = f" as adjusted (reported {fm(intl[0])} vs {fm(intl[1])})"
    adj["margin"] = f" as adjusted (reported {fm(oi[0])} and {fm(pti[0])}; a year earlier {fm(oi[1])} and {fm(pti[1])})"
    adj["eps"] = f" as adjusted (reported {f2(eps[0])} vs {f2(eps[1])})"
    intl, oi, pti, eps = intl_a, oi_a, pti_a, eps_a
    d = {"quarter": q, "fy": fy, "q": qq, "published": day, "source": sid, "release": release_date(q), "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "adv_k": adv[0], "adv_prior_k": adv[1], "intl_m": intl[0], "intl_prior_m": intl[1],
                 "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
                 "dil_sh_m": sh[0]},
         "rows": rows, "_adj": adj}
    return d, p


def prt_release_only(q, prev):
    """(UPS 2022-2026) A print whose 8-K files the release alone (Q3 2026): the release's own tables. Revenue is the sum of the
    three segment revenues it prints (its headline 'consolidated revenue of $22.9 billion', growth 6.7%, asserted); the U.S. Domestic
    Package average daily volume is the cost per piece reconciliation's; International Package operating profit, operating profit,
    income before income taxes and diluted EPS are its non-GAAP adjusted reconciliations' (GAAP beside them in the notes). The release
    prints no share count: the previous print's diluted shares stand (display only: the engine's EPS checks), named in the note."""
    sid = prt_src(q)
    SQ[q] = sid
    p = D1[q]
    day, when = pub(REL[q])
    qq, fy = int(q[1]), int(q[3:])
    ls = lines(p)
    seg = []
    for name in (r"^U\.S\. Domestic Segment$", r"^International Segment$", r"^Supply Chain Solutions1?$"):
        i = next(k for k, l in enumerate(ls) if re.search(name, l))
        t = next(ls[k] for k in range(i, i + 4) if ls[k].startswith("Revenue | $"))
        m = re.fullmatch(r"Revenue \| \$([\d,]+) M \| \$([\d,]+) M", t)
        assert m, (q, t)
        CHECK.setdefault(p, []).append(t)
        seg.append((num(m.group(1)), num(m.group(2)), t))
    rv = [sum(s[0] for s in seg), sum(s[1] for s in seg)]
    assert pct1(rv[1], rv[0]) == 6.7 and round(rv[0] / 1000, 1) == 22.9, (q, rv)
    quote(p, f"today announced third-quarter {fy} consolidated revenue of $22.9 billion.")
    def first2(label):
        """The first row after 'Three Months Ended' whose first cell is `label`: its first two numbers (the quarter and the year-ago
        quarter; a reconciliation row carries a second measure after them, e.g. '... | Operating Margin (GAAP) | 7.6% | 8.4%')."""
        i = next(k for k, l in enumerate(ls) if l == "Three Months Ended")
        t = next(ls[k] for k in range(i, len(ls)) if ls[k].split(" | ")[0] == label)
        c = [x.strip() for x in t.split("|")]
        assert NUMCELL.match(c[1]) and NUMCELL.match(c[2]), (q, t)
        CHECK.setdefault(p, []).append(t)
        return [num(c[1]), num(c[2])], c, t
    oi_g, _, t_og = first2("Operating Profit (GAAP)")
    oi_a, _, t_oa = first2("Non-GAAP Adjusted Operating Profit")
    pt_g, _, t_pg = first2("Income Before Income Taxes (GAAP)")
    pt_a, _, t_pa = first2("Non-GAAP Adjusted Income Before Income Taxes")
    _, cg, t_ng = first2("Net Income (GAAP)")
    _, ca, t_na = first2("Non-GAAP Adjusted Net Income")
    # 'Net Income (GAAP) | 1,163 | 1,311 | Diluted Earnings Per Share (GAAP) | 1.37 | 1.55': the EPS is the row's second pair
    assert cg[3] == "Diluted Earnings Per Share (GAAP)" and ca[3] == "Non-GAAP Adjusted Diluted Earnings Per Share", q
    eg, ea = [num(x) for x in cg[4:6]], [num(x) for x in ca[4:6]]
    ia = next(k for k, l in enumerate(ls) if l.startswith("International Package | Operating Expenses"))
    intl_g, t_ig = row(p, r"GAAP", re.escape(ls[ia]) + "$")
    intl_a, t_iaa = row(p, r"Non-GAAP Adjusted Measure", re.escape(ls[ia]) + "$")
    intl = intl_a[3:5]
    adv, t_a = row(p, r"Average Daily U\.S\. Domestic Package Volume \(in thousands\)", r"^Three Months Ended", r"U\.S\. Domestic Cost Per Piece")
    rows = {"revenue": " / ".join(s[2] for s in seg), "intl": t_ig, "operating_profit": t_og, "pretax": t_pg, "eps": t_ng, "adv": t_a,
            "intl_adjusted": t_iaa, "operating_profit_adjusted": t_oa, "pretax_adjusted": t_pa, "eps_adjusted": t_na}
    adj = {"margin": f" as adjusted (reported {fm(oi_g[0])} and {fm(pt_g[0])}; a year earlier {fm(oi_g[1])} and {fm(pt_g[1])})",
           "eps": f" as adjusted (reported {f2(eg[0])} vs {f2(eg[1])})"}
    if intl_g[3:5] != intl:
        adj["intl"] = f" as adjusted (reported {fm(intl_g[3])} vs {fm(intl_g[4])})"
    sh = prev["diluted_shares_m"]
    d = {"quarter": q, "fy": fy, "q": qq, "published": day, "source": sid, "release": release_date(q), "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "adv_k": adv[0], "adv_prior_k": adv[1], "intl_m": intl[0], "intl_prior_m": intl[1],
                 "oi_m": oi_a[0], "oi_prior_m": oi_a[1], "pti_m": pt_a[0], "pti_prior_m": pt_a[1], "eps_q": ea[0], "eps_q_prior": ea[1],
                 "dil_sh_m": sh},
         "rows": rows, "_adj": adj,
         "shares_note": (f"the release prints no share count (its financial schedules were posted on the website, not filed): the "
                         f"{prev['quarter']} print's {sh:,.0f}M diluted shares ({prev['source']}) stand, display only")}
    return d, p


def finish(d):
    r = d["raw"]
    mg = lambda x, rv: round(x / rv * 100 + 0.0, 2)
    adj = d.pop("_adj")
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct1(r["rev_prior_m"], r["rev_m"]),
              "adv_pct": pct1(r["adv_prior_k"], r["adv_k"]), "intl_pct": g1(r["intl_prior_m"], r["intl_m"]),
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenue ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "adv_note": f"U.S. Domestic Package average daily volume {r['adv_k']:,.0f}K vs {r['adv_prior_k']:,.0f}K",
              "intl_note": f"International Package operating profit {fm(r['intl_m'])} vs {fm(r['intl_prior_m'])}" + adj.get("intl", ""),
              "margin_note": (f"operating profit {fm(r['oi_m'])}, income before income taxes {fm(r['pti_m'])}" + adj.get("margin", "")),
              "eps_note": f"diluted {f2(r['eps_q'])} vs {f2(r['eps_q_prior'])}" + adj.get("eps", ""),
              "next_print": NEXT[d["q"]], "source_title": SOURCES[d["source"]]["title"]})
    PR.append(d)


def ytd_adjusted(p):
    """A Q4 release's year: total revenue, diluted shares and the adjusted income data rows of its 'Year to Date' table."""
    ya = r"^Selected Financial Data [—–-] Year to Date$"
    ls = lines(p)
    i0 = next(k for k, l in enumerate(ls) if re.search(ya, l))
    a = re.escape(ls[i0]) + "$"
    nxt = r"^Selected (Financial|Operating) Data"
    rv, _ = row(p, r"Total revenue", a, until=nxt)
    sh, _ = row(p, r"Diluted", a, r"(?i)^Weighted[- ]average shares outstanding", until=nxt)
    aop, _ = row(p, r"Total operating profit" + FN, a, ADJ, until=nxt)
    apt, _ = row(p, r"Income before income taxes" + FN, a, ADJ, until=nxt)
    ani, _ = row(p, r"Net income" + FN, a, ADJ, until=nxt)
    aeps, _ = row(p, r"Diluted earnings per share" + FN, a, ADJ, until=nxt)
    geps, _ = row(p, r"Diluted earnings( \(loss\))? per share", a, until=nxt)
    return {"rev": rv, "sh": sh, "aop": aop, "apt": apt, "ani": ani, "aeps": aeps, "geps": geps}


def fy_actual(d, p, fy, note):
    """A Q4 release's full year, which extends the history from the release until the 10-K vintage (the NEM 2022-2026 encoding)."""
    y = ytd_adjusted(p)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    rv, sh, aop, apt, ani, aeps = (y[k] for k in ("rev", "sh", "aop", "apt", "ani", "aeps"))
    lab = f"FY{fy % 100:02d}"
    d["fy_actual"] = {"fy": fy, "fy_label": lab, "eps": aeps[0], "revenue_usd_b": round(rv[0] / 1000, 3),
                      "diluted_shares_m": float(sh[0]), "sales_growth": pct1(rv[1], rv[0]),
                      "margin": m(aop[0], rv[0]),
                      "margin_note": (f"{lab} operating profit ${aop[0]:,.0f}M excluding the listed items / revenue ${rv[0]:,.0f}M "
                                      f"({d['source']}, the Q4 {fy} release)"),
                      "pretax_margin": m(apt[0], rv[0]),
                      "pretax_note": (f"{lab} income before income taxes ${apt[0]:,.0f}M excluding the listed items / revenue "
                                      f"${rv[0]:,.0f}M ({d['source']})"),
                      "tax_rate": round(1 - ani[0] / apt[0], 4),
                      "tax_note": (f"{lab} 1 - net income ${ani[0]:,.0f}M / income before income taxes ${apt[0]:,.0f}M, both "
                                   f"excluding the listed items ({d['source']})"),
                      "note": note}
    return y


# ── history: EPS each year from the latest filing that reports it, at the company's diluted EPS excluding the items it lists where a
# filing prints it (the ACN rule) ──
V20 = old["history_vintages"][-1]                     # the FY2020 vintage (2008-2021 sheet)
assert V20["published"] == "2021-02-23" and V20["eps_normalized"]["2020"] == 8.23
EPS = {int(k): v for k, v in V20["eps_normalized"].items()}
EPS_SRC = {int(k): v for k, v in V20["eps_sources"].items()}
REV = {int(k): round(v * 1000) for k, v in V20["revenue_usd_b"].items()}
REV_SRC = {int(k): v for k, v in V20["revenue_sources"].items()}
SH = {int(k): v for k, v in V20["diluted_shares_m"].items()}
SH_SRC = {int(k): v for k, v in V20["shares_sources"].items()}
assert [EPS[y] for y in range(2011, 2021)] == [4.35, 4.53, 4.57, 4.75, 5.43, 5.75, 6.00, 7.24, 7.53, 8.23]
RESTATED_REV = {}

CF = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$"
IS = r"^STATEMENTS OF CONSOLIDATED INCOME$"
EPSN = r"^The following table sets forth the computation of basic and diluted earnings per share"
DIS = r"^Disaggregation of Revenue$|^Segment information for the years ended"
# the overview's first sentence (Item 1)
LEAD = {y: ("United Parcel Service, Inc. (“UPS”), founded in 1907, is the world’s premier package delivery company and a leading provider "
            "of global supply chain management solutions.") for y in (2021,)}
LEAD.update({y: ("United Parcel Service, Inc. (\"UPS\"), founded in 1907, is the world’s premier package delivery company and a leading "
                 "provider of global supply chain management solutions.") for y in (2022, 2023)})
LEAD[2024] = "United Parcel Service, Inc. (\"UPS\"), founded in 1907, is a global package delivery and logistics provider."
LEAD[2025] = "UPS, founded in 1907, is a global package delivery and logistics provider."
# the risk factor on economic conditions: FY2021-FY2022 keep 'subject to cyclicality' (CYCLICAL, the CB rule); from FY2023 the sentence
# reads 'subject to national and international economic factors' and no FY2023-FY2025 10-K uses the word cyclical (asserted): DURABLE,
# the OKE and MMM rule (the kind changes the class label only)
RISK = {y: ("Changes in general economic conditions, in the U.S. and internationally, may adversely affect us.",
            "Our operations are subject to cyclicality affecting national and international economies in general, as well as the local "
            "economic environments in which we operate.") for y in (2021, 2022)}
RISK.update({y: ("Changes in general economic conditions, in the U.S. and internationally, may adversely affect us.",
                 "Our operations are subject to national and international economic factors, as well as the local economic environments "
                 "in which we operate.") for y in (2023, 2024)})
RISK[2025] = ("Changes or continued uncertainty in general economic conditions, in the U.S. and internationally, may adversely affect us.",
              "Our operations are subject to national and international economic factors, as well as the local economic environments in "
              "which we operate.")
KIND = {2021: "CYCLICAL", 2022: "CYCLICAL", 2023: "DURABLE", 2024: "DURABLE", 2025: "DURABLE"}
for y in K:
    assert ("cyclical" in joined(DK[y]).lower()) == (KIND[y] == "CYCLICAL"), (y, "the kind follows the 10-K's own words")
# ECOMMERCE (live 2015-01-01): each 10-K's e-commerce words, its volume source (text only, the 2014-2017 reading, frozen)
ECOM = {2021: ("These services are driven by the continued growth of e-commerce that has increased our customers’ need for efficient and "
               "reliable returns, and are designed to promote efficiency and a friction-free consumer experience."),
        2022: ("These services are driven by the continued growth of e-commerce that has increased our customers' need for efficient and "
               "reliable returns, and are designed to promote efficiency and a friction-free consumer experience."),
        2023: ("These services are driven by the continued growth of e-commerce that has increased our customers' need for efficient and "
               "reliable returns, and are designed to promote efficiency and a friction-free consumer experience."),
        2024: ("The increase occurred across multiple industries including retail, professional services and healthcare, and was led by "
               "our addition of e-commerce customers and more SMBs leveraging our Digital Access Program."),
        2025: ("These services have been driven by e-commerce growth and are designed to promote efficiency and a friction-free consumer "
               "experience.")}
ECOM_COMP = {2021: ("large transportation and e-commerce companies that have made and continue to make significant investments in their "
                    "own logistics capabilities"),
             2022: ("large transportation and e-commerce companies that have made and continue to make significant investments in their "
                    "own logistics capabilities"),
             2023: "large transportation and e-commerce companies that continue to make significant investments in their own logistics capabilities",
             2024: ("large transportation companies, e-commerce companies and other retailers that continue to make significant investments "
                    "in their own technology and logistics capabilities"),
             2025: ("large transportation companies, e-commerce companies and other retailers that continue to make significant investments "
                    "in their own technology and logistics capabilities")}
# EV (live 2020-01-01): the FY2024-FY2025 10-Ks name battery electric vehicles only among the low emission energy solutions UPS needs;
# the FY2021-FY2023 10-Ks name none (text only)
EVQ = {y: ("This includes the development and availability of reliable, affordable and low emission energy solutions, including sustainable "
           "aviation fuel and alternative fuel and battery electric vehicles.") for y in (2024, 2025)}
EV_LEAD = "the 10-K names electric vehicles only among the low emission energy solutions its own operations need"
# GENAI (live 2022-11-30): the FY2023-FY2024 10-Ks' one AI sentence is a cybersecurity risk; the FY2025 10-K's are UPS's own use of AI
# (text only); the FY2021-FY2022 10-Ks name none
AIQ = {2023: "In addition, the rapid evolution and increased adoption of artificial intelligence technologies may intensify our cybersecurity risks.",
       2024: "In addition, the rapid evolution and increased adoption of artificial intelligence technologies may intensify our cybersecurity risks.",
       2025: ("In addition, we are increasing our utilization of artificial intelligence (\"AI\") to optimize our operations, improve the "
              "customer experience and support decision-making.")}
BUSINESS_LINE = "U.S. and international package delivery; Supply Chain Solutions (forwarding, logistics and other)"


def why(y):
    """The 10-K's own words: its overview sentence and the risk factor on general economic conditions (CYCLICAL while it names the
    cyclicality of UPS's operations, the CB rule; DURABLE once no 10-K word says cyclical, the OKE and MMM rule)."""
    p = DK[y]
    head, cyc = (quote(p, x) for x in RISK[y])
    q = [quote(p, LEAD[y]), head, cyc]
    tail = ("its risk factors name the cyclicality of its business, so CYCLICAL, the CB rule" if KIND[y] == "CYCLICAL" else
            "its risk factor on economic conditions no longer names cyclicality and no sentence of the 10-K uses the word cyclical, so "
            "DURABLE, the OKE and MMM rule")
    return " ".join(f"'{x}'" for x in q) + f" (the FY{y} 10-K's own words: {tail})"


NORM_HEAD = ("diluted EPS, each year from the latest filing that reports it, at the company's diluted EPS excluding non-recurring items "
             "where a filing prints it (the ACN rule)")
assert V20["normalization"].startswith(NORM_HEAD + ": ")
OLD_CL = re.split(r"; (?=\d{4} \$)", V20["normalization"][len(NORM_HEAD) + 2:])
CL = {int(c[:4]): c.split(" ('")[0] for c in OLD_CL}
assert sorted(CL) == list(range(2011, 2021)) and CL[2020].endswith("from the Q4 2020 release"), CL.get(2020)


def norm_text(y, extra):
    """The normalization of the FY`y` vintage: a clause for each of the ten fiscal years to `y`."""
    yrs = list(range(y - 9, y + 1))
    parts = [CL[k] for k in sorted(CL) if k in yrs] + [extra[k] for k in sorted(extra) if k in yrs]
    return NORM_HEAD + ": " + "; ".join(parts)


def stmt(y):
    """Revenue, GAAP diluted EPS (the statement of consolidated income) and diluted shares (the EPS note's denominator), three years."""
    p = DK[y]
    rv, _ = row(p, r"Revenue", IS, n=3)
    eps, _ = row(p, r"Diluted Earnings Per Share", IS, n=3)
    sh, _ = row(p, r"Denominator for diluted earnings per share", EPSN, n=3)
    return rv, eps, sh


def segments(y):
    """The segment revenue of the revenue disaggregation (FY2021: the segment note), current and prior year."""
    p = DK[y]
    out = []
    for n, lab in (("U.S. Domestic Package", r"U\.S\. Domestic Package"), ("International Package", r"International Package"),
                   ("Supply Chain Solutions", r"Supply Chain Solutions|SCS")):
        v, _ = row(p, lab, DIS, n=3)
        out.append((n, v[0], v[1]))
    tot, _ = row(p, r"Consolidated revenue", DIS, n=3)
    assert sum(x[1] for x in out) == tot[0], (y, out, tot)
    return out


def vintage(y, sources, adj, adj_src, div_q, div_quote, extra):
    """A 10-K vintage: the ten fiscal years to the latest one. `adj` gives the latest year's operating profit, income before income
    taxes and net income excluding the listed items, from `adj_src`."""
    lab = f"FY{y % 100:02d}"
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    rv = REV[y]
    aop, apt, ani = adj
    gop, _ = row(DK[y], r"Operating Profit", IS, n=3)
    gpt, _ = row(DK[y], r"Income Before Income Taxes", IS, n=3)
    keep = lambda d: {str(k): v for k, v in sorted(d.items()) if y - 10 < k <= y}
    cfo, _ = row(DK[y], r"Net cash from operating activities", CF, n=3)
    cx, _ = row(DK[y], r"Capital expenditures", CF, n=3)
    rp, _ = row(DK[y], r"Purchases of common stock", CF, n=3)
    segs = segments(y)
    prim = sources[0]
    pool = {x for k, x in [*EPS_SRC.items(), *REV_SRC.items(), *SH_SRC.items()] if y - 10 < k <= y} | set(sources[1:])
    low = joined(DK[y]).lower()
    v = {
        "published": SOURCES[SK[y]]["published"],
        "sources": list(dict.fromkeys([prim] + sorted(pool - {prim}, key=lambda x: -int(x[2:])))),
        "company": "United Parcel Service, Inc.", "exchange": "NYSE", "symbol": "UPS",
        "business_line": BUSINESS_LINE,
        "fy_label": lab, "fiscal_year_ends": {str(k): f"{k}-12-31" for k in EPS if y - 10 < k <= y},
        "eps_normalized": keep(EPS), "eps_sources": keep(EPS_SRC), "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": {k: round(x / 1000, 3) for k, x in keep(REV).items()}, "revenue_sources": keep(REV_SRC),
        "diluted_shares_m": {k: float(x) for k, x in keep(SH).items()}, "shares_sources": keep(SH_SRC),
        "shares_note": ("diluted weighted-average shares outstanding, class A and class B together, millions (each 10-K's Item 6 to "
                        "FY2020; from FY2021, Item 6 being reserved, the EPS note's denominator for diluted earnings per share)"),
        "normalization": norm_text(y, extra),
        "pe_window_start": V20["pe_window_start"],
        "prev_fy_op_margin": m(aop, rv),
        "prev_fy_op_margin_note": (f"{lab} operating profit ${aop:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; GAAP "
                                   f"${gop[0]:,.0f}M, {m(gop[0], rv):.2f}%)"),
        "check_pretax_margin": m(apt, rv),
        "check_pretax_note": (f"{lab} income before income taxes ${apt:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; "
                              f"GAAP ${gpt[0]:,.0f}M)"),
        "tax_rate": round(1 - ani / apt, 4),
        "tax_note": f"{lab} 1 - net income ${ani:,.0f}M / income before income taxes ${apt:,.0f}M, both excluding the listed items ({adj_src})",
        "prev_fy_sales_growth": pct1(REV[y - 1], rv),
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"${div_q:.2f} a quarter, ${div_q * 4:.2f} a year: '{div_quote}' (FY{y} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash from operating activities ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M (FY{y} 10-K)",
        "cash_return_text": f"purchases of common stock ${-rp[0]:,.0f}M in {y} (FY{y} 10-K's statement of cash flows)",
        "groups": [[n, round(c / 1000, 3), pct1(pv, c)] for n, c, pv in segs],
        "groups_basis": f"{lab} segment revenue (FY{y} 10-K, " + ("the segment note)" if y == 2021 else "the revenue disaggregation)"),
        "margin_signal_name": V20["margin_signal_name"], "kind": KIND[y], "kind_text": V20["kind_text"], "why": why(y),
        "ecommerce_quote": quote(DK[y], ECOM[y]),
        "ecommerce_competitor_quote": quote(DK[y], ECOM_COMP[y]),
        "ev_quote": quote(DK[y], EVQ[y]) if y in EVQ else None,
        "theme_absent": [w for w in ("electric vehicle", "crypto", "blockchain", "artificial intelligence", "glp-1") if w not in low],
        # (UPS 2022-2026) the EV sentence's reading and the 10-K's AI words (GENAI, live 2022-11-30; text only)
        "ev_lead": EV_LEAD if y in EVQ else None,
        "ai_quote": quote(DK[y], AIQ[y]) if y in AIQ else None,
    }
    assert ("electric vehicle" in v["theme_absent"]) == (y not in EVQ), y
    assert ("artificial intelligence" in v["theme_absent"]) == (y not in AIQ), y
    assert {"crypto", "blockchain", "glp-1"} <= set(v["theme_absent"]), y
    assert "ozempic" not in low and "wegovy" not in low and "zepbound" not in low, y
    assert len(v["eps_normalized"]) == 10 and set(v["eps_normalized"]) == set(v["revenue_usd_b"]) == set(v["diluted_shares_m"]), y
    return v


def take_statements(y):
    """Revenue and diluted shares of the three years the FY`y` 10-K's statements print (the latest filing that reports them); a
    figure the 10-K restates is recorded; GAAP EPS returned for the asserts."""
    rv, eps, sh = stmt(y)
    for i, yr in enumerate((y, y - 1, y - 2)):
        if yr in REV and REV[yr] != rv[i]:
            RESTATED_REV[(yr, y)] = (REV[yr], rv[i])
        REV[yr], REV_SRC[yr] = rv[i], SK[y]
        assert SH.get(yr, sh[i]) == sh[i], (y, yr, "diluted shares restated")
        SH[yr], SH_SRC[yr] = sh[i], SK[y]
    return eps


V = []
EXTRA = {}
GAAP = {2021: 14.68, 2022: 13.20, 2023: 7.80, 2024: 6.75, 2025: 6.56}     # GAAP diluted EPS, the Q4 release and the 10-K alike


def year(y, q4, why_items, eps_adj, src_quote):
    """A year's figure from its Q4 release (the company's adjusted diluted EPS), with the clause the normalization carries."""
    d, p = prt(q4)
    Y = fy_actual(d, p, y, f"the company's adjusted diluted EPS ${eps_adj:.2f} excluding {why_items} (GAAP ${GAAP[y]:.2f}), until the 10-K")
    assert Y["aeps"][0] == eps_adj and Y["geps"][0] == GAAP[y], (y, Y["aeps"], Y["geps"])
    assert Y["aeps"][1] == EPS[y - 1], (y, "the release restates the year before", Y["aeps"][1], EPS[y - 1])
    x = quote(p, src_quote)
    finish(d)
    EPS[y], EPS_SRC[y] = eps_adj, SQ[q4]
    EXTRA[y] = f"{y} ${eps_adj:.2f} without {why_items} (GAAP ${GAAP[y]:.2f}), from the {q4} release ('{x}')"
    return Y


def tenk(y, div_q, div_quote, adj, adj_src, extra_sources, adj_quote):
    SK[y] = src(K[y], f"UPS FY{y} 10-K", f"history vintage FY{y} (the statements: {y - 2}-{y} revenue, GAAP EPS and diluted shares; "
                "Item 6 is reserved); the 'why'; the e-commerce, competition, electric vehicle and AI words")
    eps = take_statements(y)
    assert eps[0] == GAAP[y], (y, eps)
    quote(DK[y], adj_quote)        # the 10-K's MD&A states the company's adjusted figure too (the release is its first filing)
    ex = {k: (v if k == y else v.split(" ('")[0]) for k, v in EXTRA.items()}
    V.append(vintage(y, [SK[y]] + extra_sources, adj, adj_src, div_q, quote(DK[y], div_quote), ex))


def q3s(y):
    for q in (f"Q1 {y}", f"Q2 {y}", f"Q3 {y}"):
        d, p = prt(q)
        finish(d)


# ── Q4 2021 (2022-02-01) and the FY2021 10-K ──
Y21 = year(2021, "Q4 2021", "the $3.272 billion mark-to-market gain and $334 million of transformation and other costs (net of the $112 million "
           "gain on the UPS Freight divestiture)", 12.13,
           "(2) Transformation & other of $334 million reflects a gain on the divestiture of UPS Freight of $112 million, net of a "
           "previously-recognized valuation allowance of $66 million, other employee benefits costs of $206 million and other costs of $174 million.")
tenk(2021, 1.52, "On January 31, 2022, our Board declared a dividend of $1.52 per share, which is payable on March 10, 2022 to shareowners of "
     "record on February 22, 2022.", (Y21["aop"][0], Y21["apt"][0], Y21["ani"][0]), "the Q4 2021 release", [SQ["Q4 2021"]],
     "Adjusted diluted earnings per share was $12.13 after adjusting for the after-tax impacts of:")
q3s(2022)
Y22 = year(2022, "Q4 2022", "the $1.061 billion net mark-to-market gain, the $505 million one-time incentive compensation design charge, the "
           "$76 million MD-11 aircraft residual value charge and $178 million of transformation and other costs", 12.94,
           "(2) One-time non-cash expense related to stock-based awards that were accelerated to fully vest at December 31, 2022 in "
           "connection with a change in incentive compensation program design.")
tenk(2022, 1.62, "On January 25, 2023, our Board declared a dividend of $1.62 per share, which is payable on March 10, 2023 to shareowners of "
     "record on February 21, 2023.", (Y22["aop"][0], Y22["apt"][0], Y22["ani"][0]), "the Q4 2022 release", [SQ["Q4 2022"]],
     "Adjusted diluted earnings per share was $12.94 after adjusting for the after-tax impacts of:")
q3s(2023)
Y23 = year(2023, "Q4 2023", "the $359 million mark-to-market loss, the $61 million one-time compensation payment, $236 million of goodwill and "
           "asset impairment charges and $435 million of transformation and other costs", 8.78,
           "(3) Reflects impairment charges of $125 and $111 million in respect of goodwill and an indefinite-lived intangible asset, respectively.")
tenk(2023, 1.63, "On January 25, 2024, our Board declared a dividend of $1.63 per share, which is payable on March 8, 2024 to shareowners of "
     "record on February 20, 2024.", (Y23["aop"][0], Y23["apt"][0], Y23["ani"][0]), "the Q4 2023 release", [SQ["Q4 2023"]],
     "Adjusted diluted earnings per share were $8.78 after adjusting for the after-tax impacts of:")
q3s(2024)
Y24 = year(2024, "Q4 2024", "the transformation strategy costs, the gain on the Coyote Logistics divestiture, the international regulatory "
           "payment and expense, the impairment charges, the multiemployer pension plan withdrawal and the mark-to-market loss (after tax "
           "$245 million, $(152) million, $94 and $45 million, $81 million, $14 million and $506 million)", 7.72,
           "(1) Represents a pre-tax gain of $156 million on the divestiture of our Coyote Logistics business within Supply Chain Solutions "
           "during 2024.")
tenk(2024, 1.64, "On February 5, 2025, our Board declared a dividend of $1.64 per share, which is payable on March 6, 2025 to shareowners of "
     "record on February 18, 2025.", (Y24["aop"][0], Y24["apt"][0], Y24["ani"][0]), "the Q4 2024 release", [SQ["Q4 2024"]],
     "Non-GAAP adjusted diluted earnings per share were $7.72 for the year after adjusting for the after-tax impacts of:")
q3s(2025)
Y25 = year(2025, "Q4 2025", "the transformation strategy costs, the impairment charges (the MD-11 fleet's retirement and an equity investment "
           "write-down), the net loss on a divestiture and the reversal of an income tax valuation allowance (after tax $452 million, $156 "
           "million, $15 million and $(109) million); the $330 million sale-leaseback gain stays in, as published", 7.16,
           "(1) Reflects pre-tax impairment charges of $182 million related to the retirement of the MD-11 aircraft fleet and $19 million for "
           "the write-down of an equity investment in 2025.")
quote(D1["Q3 2025"], "Additionally in the third quarter, UPS entered into a sale-leaseback transaction related to five properties, which "
      "resulted in a $330 million pre-tax gain on sale within Supply Chain Solutions, and which contributed $0.30 to diluted earnings per share.")
tenk(2025, 1.64, "On January 27, 2026, the Board approved a $1.64 per share dividend, which is payable on March 5, 2026 to shareowners of "
     "record on February 17, 2026.", (Y25["aop"][0], Y25["apt"][0], Y25["ani"][0]), "the Q4 2025 release", [SQ["Q4 2025"]],
     "Non-GAAP adjusted diluted earnings per share in 2025 were $7.16 after adjusting for the after-tax impacts of:")
for q in ("Q1 2026", "Q2 2026"):
    d, p = prt(q)
    finish(d)
d, p = prt_release_only("Q3 2026", PR[-1])
finish(d)

for v in V:
    for k, s in v["eps_sources"].items():
        sp = SOURCES.get(s, old["sources"].get(s))
        assert sp["published"] <= v["published"], (v["published"], k, s)
# a weekly date falls between each Q4 print and its 10-K, so each Q4 print carries its full year (fy_actual)
for q, y in (("Q4 2021", 2021), ("Q4 2022", 2022), ("Q4 2023", 2023), ("Q4 2024", 2024), ("Q4 2025", 2025)):
    pq = next(x for x in PR if x["quarter"] == q)
    assert pq["published"] < SOURCES[SK[y]]["published"] and pq.get("fy_actual"), q
assert not RESTATED_REV, RESTATED_REV          # no 10-K of the range restates a year's revenue (asserted)
# each print's year-ago revenue and adjusted EPS against the earlier print (as each release shows it: recasts are kept and listed)
ALL = old["prints"] + PR
YAGO = []
for p in PR:
    e = next((x for x in ALL if x["fy"] == p["fy"] - 1 and x["q"] == p["q"]), None)
    if e and (e["raw"]["rev_m"] != p["raw"]["rev_prior_m"] or e["eps_q"] != p["eps_q_prior"] or e["raw"]["adv_k"] != p["raw"]["adv_prior_k"]
              or e["raw"]["intl_m"] != p["raw"]["intl_prior_m"] or e["raw"]["oi_m"] != p["raw"]["oi_prior_m"]
              or e["raw"]["pti_m"] != p["raw"]["pti_prior_m"]):
        YAGO.append((p["quarter"], {k: (e["raw"][k], p["raw"][k.replace("_m", "_prior_m").replace("_k", "_prior_k")])
                                    for k in ("rev_m", "adv_k", "intl_m", "oi_m", "pti_m")
                                    if e["raw"][k] != p["raw"][k.replace("_m", "_prior_m").replace("_k", "_prior_k")]},
                     (e["eps_q"], p["eps_q_prior"])))

# ── guides. From 2022 UPS guides the fiscal year's consolidated revenue in dollars and its adjusted operating margin (from FY2026 also
# adjusted operating profit and, from the Q2 2026 release, adjusted diluted EPS); 'The company provides guidance on an adjusted
# (non-GAAP) basis ...' heads each outlook. Revenue in dollars is read as growth on the last full year (the UNH, LLY, HON and MMM
# 'rev_guide_usd_b' rule); an operating margin in numbers is method r2's guided step (the UPS 2018-2021 encoding; a range's midpoint;
# derived from guided adjusted operating profit over guided revenue where no margin is stated, the UNH 2008 rule); EPS is a point
# (lo == hi, the UPS 2014-2017 'point'). A statement that no full-year guidance is given ends the year's earlier guides ('withdrawn',
# the UPS 2018-2021 encoding, now ending revenue and margin guides too) ──
EG, RG, MG = [], [], []
usd = lambda s: float(s.replace(",", ""))


def doc_of(q):
    return f"{q} release"


def g_base(fy, q, s):
    acc = REL[q]
    day, _ = pub(acc)
    qt = quote(D1[q], s)
    return {"fy": fy, "published": day, "source": SQ[q], "doc": doc_of(q), "quote": qt}


def rguide(fy, q, s, lo, hi=None):
    g = g_base(fy, q, s)
    hi = lo if hi is None else hi
    for x in {lo, hi}:
        assert f"${x:.1f} billion" in g["quote"] or f"${x:g} billion" in g["quote"] or f"${x:.1f}B" in g["quote"], (q, x)
    g["rev_guide_usd_b"] = [lo, hi]
    RG.append(g)


def mguide(fy, q, s, pct=None, rng=None, op_b=None, rev_b=None):
    g = g_base(fy, q, s)
    if pct is not None:
        assert f"{pct:.1f}%" in g["quote"], (q, pct)
        g["op_margin_pct"] = pct
    elif rng is not None:
        assert all(f"{x:.1f}%" in g["quote"] for x in rng), (q, rng)
        g["op_margin_range"] = list(rng)
    else:
        assert f"${op_b:g} billion" in g["quote"] and f"${rev_b:.1f} billion" in g["quote"], (q, op_b, rev_b)
        g["op_profit_b"], g["revenue_b"] = op_b, rev_b
    MG.append(g)


def eguide(fy, q, s, point=None, withdrawn=False):
    g = g_base(fy, q, s)
    if withdrawn:
        g["withdrawn"] = True
    else:
        assert f"${point:.2f}" in g["quote"], (q, point)
        g["eps_guide"], g["point"] = [point, point], True
    EG.append(g)


# FY2022
S = "For the full year 2022, the company expects consolidated revenue of about $102 billion, an adjusted operating margin of approximately 13.7% and adjusted return on invested capital to be above 30%."
rguide(2022, "Q4 2021", S, 102.0)
mguide(2022, "Q4 2021", S, pct=13.7)
for q in ("Q1 2022", "Q2 2022"):
    rguide(2022, q, "Consolidated revenue of about $102 billion", 102.0)
    mguide(2022, q, "Consolidated adjusted operating margin of approximately 13.7%", pct=13.7)
S = ("For the full year 2022, the company reaffirms its consolidated financial targets of revenue of around $102 billion, an adjusted "
     "operating margin of about 13.7% and adjusted return on invested capital above 30%.")
rguide(2022, "Q3 2022", S, 102.0)
mguide(2022, "Q3 2022", S, pct=13.7)
# FY2023
S = "For the full year 2023, UPS expects revenue to be between $97.0 billion and $99.4 billion and consolidated adjusted operating margin of between 12.8% and 13.6%."
rguide(2023, "Q4 2022", S, 97.0, 99.4)
mguide(2023, "Q4 2022", S, rng=(12.8, 13.6))
rguide(2023, "Q1 2023", "Consolidated revenue of around $97.0 billion", 97.0)
mguide(2023, "Q1 2023", "Consolidated adjusted operating margin of around 12.8%", pct=12.8)
S = "UPS now expects full-year 2023 consolidated revenue to be about $93 billion and an adjusted operating margin of around 11.8%."
rguide(2023, "Q2 2023", S, 93.0)
mguide(2023, "Q2 2023", S, pct=11.8)
S = ("UPS now expects full-year 2023 consolidated revenue to be between $91.3 billion and $92.3 billion and a consolidated adjusted "
     "operating margin of between 10.8% and 11.3%.")
rguide(2023, "Q3 2023", S, 91.3, 92.3)
mguide(2023, "Q3 2023", S, rng=(10.8, 11.3))
# FY2024
S = ("For the full year 2024, UPS expects revenue to range from approximately $92.0 billion to $94.5 billion and consolidated adjusted "
     "operating margin to range from approximately 10.0% to 10.6%.")
rguide(2024, "Q4 2023", S, 92.0, 94.5)
mguide(2024, "Q4 2023", S, rng=(10.0, 10.6))
rguide(2024, "Q1 2024", "Consolidated revenue to range from approximately $92.0 billion to $94.5 billion", 92.0, 94.5)
mguide(2024, "Q1 2024", "Consolidated adjusted operating margin to range from approximately 10.0% to 10.6%", rng=(10.0, 10.6))
# the Q2 2024 targets exclude the then pending Coyote disposition and an announced acquisition: used (the OKE pending-deal rule: a guide
# that assumes no pending deal stands)
quote(D1["Q2 2024"], "**Excludes the impacts of pending disposition of Coyote and announced acquisition.")
rguide(2024, "Q2 2024", "Consolidated revenue expected to be approximately $93.0 billion", 93.0)
mguide(2024, "Q2 2024", "Consolidated adjusted operating margin expected to be approximately 9.4%", pct=9.4)
rguide(2024, "Q3 2024", "Consolidated revenue expected to be approximately $91.1 billion", 91.1)
mguide(2024, "Q3 2024", "Lifts consolidated non-GAAP adjusted operating margin expectation to approximately 9.6%", pct=9.6)
# FY2025: the Q4 2024 margin states no basis; the outlook it heads is 'on a non-GAAP adjusted basis', read as adjusted (the UPS 2021
# Q2 reading); the Q1 2025 release gives no update (words, display only); the Q2 2025 release gives no revenue or operating profit
# guidance for the year, read as ending the Q4 2024 guide (decided here); the Q3 2025 release guides the fourth quarter only (display)
S = "For the full year 2025, on a consolidated basis, UPS expects revenue to be approximately $89.0 billion and operating margin to be approximately 10.8%."
rguide(2025, "Q4 2024", S, 89.0)
mguide(2025, "Q4 2024", S, pct=10.8)
quote(D1["Q4 2024"], "The company provides certain guidance on a non-GAAP adjusted basis because it is not possible to predict or provide a "
      "reconciliation reflecting the impact of various potential future events, including the impact of pension adjustments, certain "
      "strategic initiatives or other unanticipated events, which would be included in reported (GAAP) results and could be material.")
eguide(2025, "Q2 2025", "Given the current macro-economic uncertainty, the company is not providing revenue or operating profit guidance, but "
       "confirms the following for the full year 2025:", withdrawn=True)
# FY2026
S = ("For the full year 2026, on a consolidated basis, UPS expects revenue to be approximately $89.7 billion and non-GAAP adjusted operating "
     "margin to be approximately 9.6%.")
rguide(2026, "Q4 2025", S, 89.7)
mguide(2026, "Q4 2025", S, pct=9.6)
S = ("For the full year 2026, the company reaffirms its consolidated financial targets of revenue of approximately $89.7 billion and "
     "non-GAAP adjusted operating margin of approximately 9.6%.")
rguide(2026, "Q1 2026", S, 89.7)
mguide(2026, "Q1 2026", S, pct=9.6)
S = ("For the full year 2026, the company is raising its guidance for consolidated revenue to approximately $91.2 billion, consolidated "
     "non-GAAP adjusted operating profit to approximately $8.65 billion, and non-GAAP adjusted diluted EPS to approximately $7.22.")
rguide(2026, "Q2 2026", S, 91.2)
mguide(2026, "Q2 2026", S, op_b=8.65, rev_b=91.2)
eguide(2026, "Q2 2026", S, point=7.22)
S = ("For the full year 2026, the company now expects consolidated revenue of approximately $92.6 billion, non-GAAP adjusted operating profit "
     "of approximately $8.75 billion, non-GAAP adjusted diluted EPS of approximately $7.28, and non-GAAP adjusted free cash flow of "
     "approximately $6.1B.")
rguide(2026, "Q3 2026", S, 92.6)
mguide(2026, "Q3 2026", S, op_b=8.75, rev_b=92.6)
eguide(2026, "Q3 2026", S, point=7.28)
for L in (EG, RG, MG):
    L.sort(key=lambda g: (g["published"], g["fy"]))
# each guide's year is the year after the latest one its date's history holds (the current year): the Q4 release's guide is for the
# year after the print's own
for g in EG + RG + MG:
    q = next(q for q, s in SQ.items() if s == g["source"])
    assert g["fy"] == int(q[3:]) + (1 if q[1] == "4" else 0), (q, g["fy"])

# display only: quarter guides, outlooks in words, the CFO-change 8-K's affirmation
S8K = src("0001090727-24-000031", "UPS 8-K of 2024-05-06 (Items 5.02, 5.07 and 7.01: the CFO's departure, press release of May 6, 2024)",
          "display only: an affirmation of the full-year guidance in words, no figure")
Q_ONLY = [quote(D1["Q1 2025"], "Given the current macro-economic uncertainty, the company is not providing any updates to its previously "
                "issued consolidated full-year outlook."),
          quote(D1["Q3 2025"], "For the fourth-quarter of 2025, on a consolidated basis, UPS expects revenue to be approximately $24.0 "
                "billion and non-GAAP adjusted operating margin of approximately 11.0% - 11.5%."),
          quote(D1["Q3 2026"], "For the fourth quarter of 2026, on a consolidated basis, UPS expects revenue to be approximately $25.7 "
                "billion and non-GAAP adjusted operating profit of approximately $3.3 billion."),
          quote(path("0001090727-24-000031", "EX-99.1__*.rows.txt"), "We affirm our full year guidance as previously shared in the last "
                "earnings call.")]

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides", "margin_guides", "guides"):
    assert all(x["published"] <= "2021-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["guides"] = old["guides"] + RG
f["margin_guides"] = old["margin_guides"] + MG
f["quarter_guides_display"] = old["quarter_guides_display"] + Q_ONLY
f["_doc"] = old["_doc"].replace("gen_ups_1417.py (2014-2017) and gen_ups_1821.py (2018-2021)",
                                "gen_ups_1417.py (2014-2017), gen_ups_1821.py (2018-2021) and gen_ups_2226.py (2022-2026)")
assert "gen_ups_2226.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in ("rule_t", "listings", "company_names", "events", "dividends", "price_basis"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "UPS.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ups_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(RG)} revenue guides, +{len(MG)} margin guides, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["adv_pct"], p["intl_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"], "fy_actual" if p.get("fy_actual") else "")
for v in V:
    print(v["published"], v["kind"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["dividend_annual"], v["groups"])
for q, dd, e in YAGO:
    print("year-ago differs:", q, dd, e)
for g in EG + RG + MG:
    print(g["fy"], g["published"], g["doc"], {k: g[k] for k in g if k not in ("fy", "published", "source", "doc", "quote")})
