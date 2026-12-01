#!/usr/bin/env python3
"""Extend retro/facts/HON.json with 2014-2017 (filings accepted 2013-12-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_hon.py and gen_hon_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quoted sentence
is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 773840 <dir>
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/hon/gen_hon_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/HON.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hon_1417.json

--facts-in is the 2008-2013 sheet gen_hon_1013.py writes (default: retro/facts/HON.json, which must then hold 2008-2013 only).
What the batch reads and decides is in retro/README.md, "HON 2014-2017".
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 773840
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HON")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YAHOO = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): (v["numerator"], v["denominator"])
         for v in chart.get("events", {}).get("splits", {}).values()}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "HON.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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
    return norm(s)


def num(t):
    t = t.replace(",", "").replace("$", "").replace("~", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?(?=[\d.])(\d[\d,]*)?(\.\d+)?\)?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose label matches `label` (a regex on the first cell), at or after the first line matching `anchor` (and then
    `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c not in ("~$", "~", "$", "~ $")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has_row(p, label, anchor):
    try:
        ls = lines(p)
        i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
        return any(re.fullmatch(label, ls[k].split("|")[0].strip()) for k in range(i, min(i + 40, len(ls))))
    except StopIteration:
        return False


def pub(acc):
    """The date a filing counts from: EDGAR's UTC acceptance time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in f["sources"], sid
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
fe = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the filings ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K13, K14, K15, K16 = "0000930413-14-000634", "0000930413-15-000621", "0000930413-16-005457", "0000930413-17-000391"
D = {"F2013": path(K13, "10-K__*.rows.txt"), "F2014": path(K14, "10-K__*.rows.txt"), "F2015": path(K15, "10-K__*.rows.txt"),
     "F2016": path(K16, "10-K__*.rows.txt")}
F2013 = src("HN49", K13, "Honeywell International FY2013 10-K", "history vintage FY2013; the 'why'")
F2014 = src("HN50", K14, "Honeywell International FY2014 10-K", "history vintage FY2014; the 'why'")
F2015 = src("HN51", K15, "Honeywell International FY2015 10-K", "history vintage FY2015; the 'why'")
F2016 = src("HN52", K16, "Honeywell International FY2016 10-K", "history vintage FY2016; the 'why'")
SID = {"F2013": F2013, "F2014": F2014, "F2015": F2015, "F2016": F2016}
# the builder's theme readings: no 10-K of the range uses the words e-commerce or online; FY2013-FY2014 never say cloud, FY2015-FY2016
# once (a cybersecurity risk factor's 'cloud providers'); each states its climate-change reading in one sentence
for _k in D:
    _t = joined(D[_k]).lower()
    assert "e-commerce" not in _t and "ecommerce" not in _t and " online" not in _t, _k
    assert _t.count("cloud") == (0 if _k in ("F2013", "F2014") else 1), (_k, _t.count("cloud"))
    assert "streaming" not in _t, _k

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
I6 = r"^Item 6\.( \|)? Selected Financial Data$"
SEGNOTE = r"^Note \d+\.?\s*[—.-]*\s*Segment Financial Data"
RECON = r"(?i)^A reconciliation of segment profit to"
STMT = r"(?i)^Consolidated Statement of Operations$"
CFS = r"(?i)^Consolidated Statement of Cash Flows$"
QNOTE = r"^Note \d+\.?\s*[—.-]*\s*Unaudited Quarterly Financial Information"
EPSNOTE = r"^Note \d+\.?\s*[—.-]*\s*Earnings (\(Loss\) )?Per Share"


def stmt(fk, label, n=3):
    return row(D[fk], label, STMT, n=n)


SEGS = {"F2013": ("Aerospace", "Automation and Control Solutions", "Performance Materials and Technologies", "Transportation Systems"),
        "F2014": ("Aerospace", "Automation and Control Solutions", "Performance Materials and Technologies"),
        "F2015": ("Aerospace", "Automation and Control Solutions", "Performance Materials and Technologies"),
        "F2016": ("Aerospace", "Home and Building Technologies", "Performance Materials and Technologies",
                  "Safety and Productivity Solutions")}


def seg_sales(fk):
    """Each segment's net sales, the last two years, from the segment note: the segment's 'Total' row under its product and service
    lines (or a plain row)."""
    p, ls = D[fk], lines(D[fk])
    i0 = next(k for k in range(len(ls)) if re.search(SEGNOTE, ls[k]))
    out = []
    for lab in SEGS[fk]:
        k = next(k for k in range(i0, len(ls)) if ls[k].split("|")[0].strip() == lab)
        cells = [c.strip() for c in ls[k].split("|")]
        if len(cells) == 1 or all(not c for c in cells[1:]):          # the label alone: its 'Total' row follows
            k = next(j for j in range(k + 1, k + 6) if ls[j].startswith("Total |"))
            cells = [c.strip() for c in ls[k].split("|")]
        v = [num(c) for c in cells[1:] if c]
        assert len(v) == 3, (fk, lab, ls[k])
        CHECK.setdefault(p, []).append(ls[k])
        out.append([lab, round(v[0] / 1000, 3), round((v[0] / v[1] - 1) * 100 + 0.0, 1)])
    return out


def seg_profit(fk):
    v, t = row(D[fk], r"Segment [Pp]rofit", RECON, n=3)
    return v


def eps_note_shares(fk):
    v, t = row(D[fk], r"Total (weighted )?average (number of common |diluted )?shares( outstanding)?", EPSNOTE, r"^Assuming Dilution", n=3)
    return [x / 1e6 if x > 1e5 else x for x in v]


def item6(fk):
    """Item 6: net sales and diluted EPS from continuing operations (the only operations from 2012), five years."""
    rv, tr = row(D[fk], r"Net sales", I6, n=5)
    if fk == "F2016":
        ep, te = row(D[fk], r"Assuming dilution", I6, r"^Earnings from continuing operations:$", n=5)
    else:
        ep, te = row(D[fk], r"Income from continuing operations", I6, r"^Assuming dilution:?$", n=5)
    return ep, rv


LEAD = {
    "F2013": "Honeywell International Inc. (Honeywell) is a diversified technology and manufacturing company, serving customers worldwide "
             "with aerospace products and services, control, sensing and security technologies for buildings, homes and industry, "
             "turbochargers, automotive products, specialty chemicals, electronic and advanced materials, process technology for "
             "refining and petrochemicals, and energy efficient products and solutions for homes, business and transportation.",
    "F2014": "Honeywell International Inc. (Honeywell or the Company) is a diversified technology and manufacturing company, serving "
             "customers worldwide with aerospace products and services, turbochargers, control, sensing and security technologies for "
             "buildings, homes and industry, specialty chemicals, electronic and advanced materials, process technology for refining "
             "and petrochemicals, and energy efficient products and solutions for homes, business and transportation.",
    "F2016": "As a diversified technology and manufacturing company, we are uniquely positioned to blend physical products with software "
             "to serve customers worldwide with aerospace products and services, turbochargers, energy efficient products and solutions "
             "for homes, businesses and transportation, specialty chemicals, electronic and advanced materials, process technology for "
             "refining and petrochemicals, and productivity, sensing, safety and security technologies for buildings, homes and "
             "industries.",
}
LEAD["F2015"] = LEAD["F2014"]
CYC = {"F2013": "The operating results of our Aerospace segment, which generated 31 percent of our consolidated revenues in 2013, are "
                "directly tied to cyclical industry and economic conditions",
       "F2014": "Aerospace—Operating results of our business units within Aerospace are directly tied to cyclical industry and economic "
                "conditions",
       "F2015": "Aerospace—Operating results of Aerospace are directly tied to cyclical industry and economic conditions",
       "F2016": "Aerospace—Operating results of Aerospace are directly tied to cyclical industry and economic conditions"}
CLIMATE = ("We do not believe that existing or pending climate change legislation, regulation, or international treaties or accords are "
           "reasonably likely to have a material effect in the foreseeable future on the Company’s business or markets that it serves, "
           "nor on its results of operations, capital expenditures or financial position.")
CLOUD = ("directed at the Company, its products, its customers and/or its third party service providers including cloud providers")


def why(fk, y):
    lead, cyc = quote(D[fk], LEAD[fk]), quote(D[fk], CYC[fk])
    return (f"'{lead}' '{cyc}' (the FY{y} 10-K's own words: the Aerospace results are 'directly tied to cyclical industry and economic "
            "conditions', so CYCLICAL, the CAT, CB and NEM rule; the kind changes the class label only)")


def divq(fk, y):
    v, t = row(D[fk], r"Dividends paid( per share)?", QNOTE, n=5)
    q = v[3]
    return q, (f"${q:g} a quarter (FY{y} 10-K, quarterly financial information, 'Dividends paid' each quarter of {y}: '{t}'; a rate "
               "counts from the first filing that states it)")


def vintage(fk, fy, eps, eps_src, rev, rev_src, sh, sh_src, normalization, first_excl):
    rv = stmt(fk, r"Net sales")[0]
    sp = seg_profit(fk)
    pti = stmt(fk, r"Income (from continuing operations )?before taxes")[0]
    tax = stmt(fk, r"Tax expense( \(benefit\))?")[0]
    cfo = row(D[fk], r"Net cash provided by operating activities", CFS, n=3)[0]
    cx = row(D[fk], r"Expenditures for property, plant and equipment", CFS, n=3)[0]
    rp = row(D[fk], r"Repurchases of common stock", CFS, n=3)[0]
    dq, dnote = divq(fk, fy)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    v = {
        "published": f["sources"][SID[fk]]["published"],
        "sources": sorted({SID[fk]} | set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()), key=lambda s: -int(s[2:])),
        "company": "Honeywell International Inc.", "exchange": "NYSE", "symbol": "HON",
        "business_line": "; ".join(s.lower() for s in SEGS[fk]),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps},
        "eps_normalized": {str(y): v for y, v in sorted(eps.items())}, "eps_sources": {str(y): s for y, s in sorted(eps_src.items())},
        "eps_excluded": {}, "eps_first_excluded": first_excl,
        "revenue_usd_b": {str(y): round(v / 1000, 6) for y, v in sorted(rev.items())},
        "revenue_sources": {str(y): s for y, s in sorted(rev_src.items())},
        "diluted_shares_m": {str(y): round(v, 3) for y, v in sorted(sh.items())},
        "shares_sources": {str(y): s for y, s in sorted(sh_src.items())},
        "shares_note": "diluted average shares, millions (each 10-K's earnings per share note, total average shares assuming dilution)",
        "normalization": normalization, "pe_window_start": "2009-01-01",
        "prev_fy_op_margin": m(sp[0], rv[0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} total segment profit ${sp[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K), the "
                                   "segment margin, Honeywell's own measure"),
        "check_pretax_margin": m(pti[0], rv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before taxes ${pti[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} tax expense ${tax[0]:,.0f}M / income before taxes ${pti[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": round((rv[0] / rv[1] - 1) * 100 + 0.0, 1),
        "dividend_annual": round(dq * 4, 4), "dividend_note": dnote,
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less expenditures for property, plant and equipment ${-cx[0]:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"repurchases of common stock ${-rp[0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": seg_sales(fk), "groups_basis": f"FY{fy % 100:02d} segment net sales (FY{fy} 10-K segment note)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "CYCLICAL", "kind_text": "A diversified industrial whose Aerospace segment is tied to cyclical conditions",
        "why": why(fk, fy),
        # (HON 2014-2017) the theme readings' own words, text only: the climate-change sentence (ENERGY_TRANSITION, live 2015-12-12) and,
        # in the FY2015 and FY2016 10-Ks, the one sentence that uses the word cloud (a cybersecurity risk factor)
        "climate_words": quote(D[fk], CLIMATE if fk != "F2016" else CLIMATE.replace(
            "capital expenditures or financial position.", "capital expenditures, earnings, competitive position or financial standing.")),
    }
    if fk in ("F2015", "F2016"):
        v["cloud_words"] = quote(D[fk], CLOUD)
    return v


OLDV = old["history_vintages"]
FIRST = copy.deepcopy(OLDV[-1]["eps_first_excluded"])               # 2008 (distorted), 2002 and 2001, as the 2010-2013 sheet states them
assert sorted(FIRST) == ["2001", "2002", "2008"], sorted(FIRST)
P12 = OLDV[-1]                                                      # the FY2012 vintage: 2009 and earlier carried from it

# the company's EPS excluding the pension MTM adjustment (and, for 2016, the debt refinancing charge), from the Q4 releases (read
# below); 2009-2012 as the earlier vintages hold them, each stays in every later vintage (the UNH FY2007-FY2008 and CAT 2013 rule)
CO = {int(y): (v, P12["eps_sources"][y], None) for y, v in P12["eps_normalized"].items()}


def norm_text(fy, gaap):
    """The vintage's normalization note: only the years it holds."""
    bits = "; ".join(f"FY{y % 100:02d} ${CO[y][0]:.2f} (GAAP {fe(gaap[y])}, {CO[y][1]})" for y in sorted(CO) if y <= fy)
    tail = ("; FY16's figure also excludes the 2016 debt refinancing charge ('" + DEBT_Q + "'), a one-off the company lists beside the "
            "MTM adjustment (the ACN rule)") if fy >= 2016 else ""
    return ("from 2009, the company's diluted EPS excluding the pension mark-to-market adjustment, from the Q4 release that first prints "
            "each year, in every later vintage (the CAT 2014-2017 rule: the adjustment is a one-off, as the company's own measure and "
            "guides exclude it; the ACN rule), on the company's basis, net income attributable to Honeywell: " + bits + tail +
            "; FY2011's includes the Consumer Products Group's discontinued operations, as the company's measure did")


# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the release shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
RST = r"Consolidated Statement of Operations"
SEG = r"^(Honeywell International Inc\. )?Segment Data"
EPSREC = r"(?i)^(\(B\) )?Below is a reconciliation of (E|e)arnings per share to (E|e)arnings per share, excluding"
CO_LABEL = (r"Earnings per share of common stock [-–—] assuming dilution, excluding (mark-to-market pension expense|pension mark-to-market "
            r"expense and debt refinancing expense)")
PR = []
REALIGN = None                       # the ACS realignment sentence (Q2 2016 release), quoted in each print that sums its successors


def prt(sid, acc, quarter, fy, q, release):
    global REALIGN
    p = path(acc, "EX-99*.rows.txt")
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} results (8-K exhibit 99)",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"{quarter}: net sales, the Aerospace and Automation and Control Solutions segments' net sales "
                                     "(SUCCESSORS), total segment profit, income before taxes, diluted EPS and diluted shares, against "
                                     "the year-ago quarter; the outlook"}
    rv, t_rv = row(p, r"Net sales", RST)
    pti, t_pt = row(p, r"Income (\(loss\) )?(from continuing operations )?before taxes", RST)
    ep, t_e = row(p, r"Earnings per share of common stock [-–—] assuming dilution( \(B\))?", RST)
    sh, t_s = row(p, r"(Weighted average number of shares outstanding ?[-–—] )?assuming dilution", RST,
                  r"^Weighted average number of shares outstanding ?[-–—]")
    ae, t_a = row(p, r"Aerospace", SEG)
    rows = {}
    if has_row(p, r"Automation and Control Solutions", SEG):
        ac, t_c = row(p, r"Automation and Control Solutions", SEG)
        acs_note = f"Automation and Control Solutions {{now}} vs {{prior}}"
    else:   # (HON 2014-2017) from Q3 2016 the release reports ACS as the two segments it was realigned into: their sum
        hb, t_h = row(p, r"Home and Building Technologies", SEG)
        sps, t_x = row(p, r"Safety and Productivity Solutions", SEG)
        ac = [a + b for a, b in zip(hb, sps)]
        t_c = f"{t_h} + {t_x}"
        rows.update(hbt=t_h, sps=t_x)
        acs_note = ("Home and Building Technologies plus Safety and Productivity Solutions {now} vs {prior} (the realigned Automation and "
                    "Control Solutions: '" + REALIGN + "')")
    f["sources"][sid]["supports"] = f["sources"][sid]["supports"].replace(" (SUCCESSORS)", "" if "hbt" not in rows else
                                                                          " (as the two segments it was realigned into, Home and "
                                                                          "Building Technologies and Safety and Productivity Solutions)")
    sp, t_p = row(p, r"Total [Ss]egment [Pp]rofit", SEG)
    tot, t_t = row(p, r"Total", SEG)
    assert tot[:2] == rv[:2], (quarter, "segment total against net sales")
    cash, t_k = row(p, r"Cash and cash equivalents", r"Consolidated Balance Sheet")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "aero_m": ae[0], "aero_prior_m": ae[1], "acs_m": ac[0], "acs_prior_m": ac[1],
                 "sp_m": sp[0], "sp_prior_m": sp[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": ep[0], "eps_q_prior": ep[1],
                 "dil_sh_m": sh[0]},
         "rows": {"net_sales": t_rv, "pretax": t_pt, "eps": t_e, "shares": t_s, "aerospace": t_a, "acs": t_c, "segment_profit": t_p,
                  "segment_total": t_t, "cash": t_k, **rows}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "aero_pct": g1(r["aero_prior_m"], r["aero_m"]), "acs_pct": g1(r["acs_prior_m"], r["acs_m"]),
              "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"net sales {fm(r['rev_m'])} vs {fm(r['rev_prior_m'])} a year earlier",
              "seg_note": (f"Aerospace {fm(r['aero_m'])} vs {fm(r['aero_prior_m'])}, "
                           + acs_note.format(now=fm(r["acs_m"]), prior=fm(r["acs_prior_m"]))),
              "margin_note": (f"total segment profit {fm(r['sp_m'])} vs {fm(r['sp_prior_m'])}, income before taxes {fm(r['pti_m'])} vs "
                              f"{fm(r['pti_prior_m'])}"),
              "eps_note": f"diluted {fe(r['eps_q'])} vs {fe(r['eps_q_prior'])}",
              "cash_note": f"cash and cash equivalents {fm(cash[0])} at the quarter's end",
              "next_print": NEXT[q], "source_title": f["sources"][sid]["title"]})
    if q == 4:                         # the Q4 release's twelve-month columns: the full year, until the 10-K (the UNH and CB builders)
        assert len(rv) == 4
        tax, _ = row(p, r"Tax expense( \(benefit\))?", RST)
        x, tx = row(p, CO_LABEL, EPSREC)
        g, tg = row(p, r"Earnings per share of common stock [-–—] assuming dilution", EPSREC)
        assert len(x) == 4 and len(g) == 4 and g[2] == ep[2], (quarter, x, g)
        CO[fy] = (x[2], sid, tx)
        assert CO[fy - 1][0] == x[3], (quarter, "a restated prior-year company figure", CO[fy - 1], x[3])
        what = ("the pension mark-to-market adjustment and the debt refinancing charge" if "debt refinancing" in tx
                else "the pension mark-to-market adjustment")
        note = (f"FY{fy % 100:02d} ${x[2]:.2f}, the company's diluted EPS excluding {what} ('{tx}'; GAAP {fe(g[2])}), from the "
                f"{quarter} release's twelve months, until the 10-K")
        d["fy_actual_gaap_eps"] = g[2]
        d["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": x[2], "revenue_usd_b": round(rv[2] / 1000, 6),
            "diluted_shares_m": sh[2], "op_margin": mg(sp[2], rv[2]),
            "op_margin_note": f"FY{fy % 100:02d} total segment profit {fm(sp[2])} / net sales {fm(rv[2])} ({quarter} release), the segment margin",
            "pretax_margin": mg(pti[2], rv[2]),
            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {fm(pti[2])} / net sales {fm(rv[2])} ({quarter} release)",
            "tax_rate": round(tax[2] / pti[2], 4),
            "tax_note": f"FY{fy % 100:02d} tax expense {fm(tax[2])} / income before taxes {fm(pti[2])}",
            "sales_growth": round((rv[2] / rv[3] - 1) * 100 + 0.0, 1),
            "normalization_note": note}
    PR.append(d)
    return p


RL = {}
for sid, acc, qq, fy, q, rel in (
        ("HN53", "0000930413-14-000294", "Q4 2013", 2013, 4, "Jan 24"), ("HN54", "0000930413-14-001827", "Q1 2014", 2014, 1, "Apr 17"),
        ("HN55", "0000930413-14-003253", "Q2 2014", 2014, 2, "Jul 18"), ("HN56", "0000930413-14-004351", "Q3 2014", 2014, 3, "Oct 17"),
        ("HN57", "0000930413-15-000193", "Q4 2014", 2014, 4, "Jan 23"), ("HN58", "0000930413-15-001797", "Q1 2015", 2015, 1, "Apr 17"),
        ("HN59", "0000930413-15-003077", "Q2 2015", 2015, 2, "Jul 17"), ("HN60", "0000930413-15-004006", "Q3 2015", 2015, 3, "Oct 16"),
        ("HN61", "0000930413-16-005153", "Q4 2015", 2015, 4, "Jan 29"), ("HN62", "0000930413-16-006535", "Q1 2016", 2016, 1, "Apr 22"),
        ("HN63", "0000930413-16-007663", "Q2 2016", 2016, 2, "Jul 22"), ("HN64", "0000930413-16-008528", "Q3 2016", 2016, 3, "Oct 21"),
        ("HN65", "0000930413-17-000213", "Q4 2016", 2016, 4, "Jan 27"), ("HN66", "0000930413-17-001642", "Q1 2017", 2017, 1, "Apr 21"),
        ("HN67", "0000930413-17-002529", "Q2 2017", 2017, 2, "Jul 21"), ("HN68", "0000930413-17-003584", "Q3 2017", 2017, 3, "Oct 20")):
    if qq == "Q3 2016":                # the realignment, as the Q2 2016 release announces it
        REALIGN = quote(RL["Q2 2016"], "Honeywell also announced today that it is realigning its ACS business segment into two new "
                                       "segments: Home and Building Technologies (HBT) and Safety and Productivity Solutions (SPS).")
    RL[qq] = prt(sid, acc, qq, fy, q, rel)
assert [CO[y][0] for y in (2013, 2014, 2015, 2016)] == [4.97, 5.56, 6.10, 6.60], CO
DEBT_Q = quote(RL["Q4 2016"], "Earnings per share of common stock - assuming dilution, excluding pension mark-to-market expense and "
                              "debt refinancing expense | 1.74 | 1.58 | 6.60 | 6.10")
quote(path("0000930413-16-008408", "EX-99.2*.rows.txt"), "the impact of a potential fourth-quarter debt refinancing that would lower "
      "interest expense in 2017 and beyond, but result in a fourth-quarter pre-tax charge of approximately $140 million")

# ── the four 10-K vintages: EPS the company's figures (2009 on), net sales from Item 6 (five years) and earlier years from the latest
# earlier vintage, diluted shares from the earnings per share note (three years) and earlier years likewise ──
V = []
GAAP = {}
prev = P12
for fk, fy, gaap_expect in (("F2013", 2013, [4.92, 3.69, 2.35, 2.49, 1.98]), ("F2014", 2014, [5.33, 4.92, 3.69, 2.35, 2.49]),
                            ("F2015", 2015, [6.04, 5.33, 4.92, 3.69, 2.35]), ("F2016", 2016, [6.20, 6.04, 5.33, 4.92, 3.69])):
    ep, rv = item6(fk)
    assert ep == gaap_expect, (fk, ep)
    GAAP.update({fy - i: ep[i] for i in range(5)})
    GAAP.setdefault(2009, 1.98)
    sh = eps_note_shares(fk)
    years = list(range(2009, fy + 1))
    rev = {y: prev["revenue_usd_b"][str(y)] * 1000 for y in years if y <= fy - 5}
    rev.update({fy - i: rv[i] for i in range(5)})
    rev_src = {y: prev["revenue_sources"][str(y)] for y in years if y <= fy - 5}
    rev_src.update({fy - i: SID[fk] for i in range(5)})
    shs = {y: prev["diluted_shares_m"][str(y)] for y in years if y <= fy - 3}
    shs.update({fy - i: sh[i] for i in range(3)})
    sh_src = {y: prev["shares_sources"][str(y)] for y in years if y <= fy - 3}
    sh_src.update({fy - i: SID[fk] for i in range(3)})
    for y in years:                    # an overlapping year must agree with the earlier vintage (no restatement in the range)
        if str(y) in prev["revenue_usd_b"]:
            assert abs(rev[y] / 1000 - prev["revenue_usd_b"][str(y)]) < 1e-6, (fk, y, "net sales restated")
        if str(y) in prev["diluted_shares_m"]:
            assert abs(shs[y] - prev["diluted_shares_m"][str(y)]) < 0.05, (fk, y, "shares restated", shs[y], prev["diluted_shares_m"][str(y)])
    v = vintage(fk, fy, {y: CO[y][0] for y in years}, {y: CO[y][1] for y in years}, rev, rev_src, shs, sh_src,
                norm_text(fy, GAAP), FIRST)
    V.append(v)
    prev = v
for v in V:
    assert min(v["eps_normalized"]) == "2009" and all(x > 0 for x in v["eps_normalized"].values())
# each Q4 release's full year agrees with the 10-K that follows it (net sales; shares within 0.6M; GAAP EPS)
for q, v in (("Q4 2013", V[0]), ("Q4 2014", V[1]), ("Q4 2015", V[2]), ("Q4 2016", V[3])):
    a = next(x for x in PR if x["quarter"] == q)
    y = str(a["fy_actual"]["fy"])
    assert a["fy_actual"]["revenue_usd_b"] == v["revenue_usd_b"][y], q
    assert abs(a["fy_actual"]["diluted_shares_m"] - v["diluted_shares_m"][y]) < 0.6, (q, a["fy_actual"]["diluted_shares_m"])
    assert a["fy_actual"]["eps_normalized"] == v["eps_normalized"][y], q
    assert a["fy_actual_gaap_eps"] == GAAP[int(y)], q
    assert a["published"] < v["published"], q

# ── guides: the fiscal-year EPS range (or point), net sales in dollars and the segment margin range, from the releases' guidance
# tables, and the EPS ranges two 8-Ks and three releases state in words with numbers ──
GD = []


def acc_of(sid):
    return next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))


def table_guide(sid, doc, fy, eps_note):
    p = path(acc_of(sid), "EX-99*.rows.txt")
    ls = lines(p)
    i0 = next(k for k in range(len(ls)) if len(ls[k]) < 60 and re.search(r"(?i)full[- ]year guidance$", ls[k].strip()))
    tab = {}
    for k in range(i0 + 1, i0 + 14):
        cells = [c.strip() for c in ls[k].split("|")]
        key = "eps" if cells[0].startswith("Earnings Per Share") else {"Sales": "sales", "Segment Margin": "segm"}.get(cells[0])
        if key and len(cells) > 2:
            tab.setdefault(key, (cells, ls[k]))
    cur = lambda cells, ok: [c for c in cells[1:] if ok(c)][-1]          # the current (revised) column: the last value cell
    rng = lambda s: [float(x) for x in re.findall(r"\d+\.\d+", s.replace("$", ""))]
    pt = lambda v: v * 2 if len(v) == 1 else v                              # '~$6.10', '~18.8%': a point
    ep_cells, ep_line = tab["eps"]
    sl_cells, sl_line = tab["sales"]
    sm_cells, sm_line = tab["segm"]
    ep_g = pt(rng(cur(ep_cells, lambda c: "$" in c)))
    rv_g = pt(rng(cur(sl_cells, lambda c: "$" in c)))
    segm = pt(rng(cur(sm_cells, lambda c: "%" in c and "bps" not in c.lower())))
    assert len(ep_g) == len(rv_g) == len(segm) == 2, (sid, ep_cells, sl_cells, sm_cells)
    for x in (ep_line, sl_line, sm_line):
        quote(p, x)
    fn = next((l for l in ls[i0:i0 + 16] if re.search(r"(?i)Proforma, V% (/ bps |/ BPS )?Exclude", l)), None)
    note = eps_note + (f" ('{quote(p, fn)}')" if fn else "")
    GD.append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": norm(ep_line),
               "eps_guide": ep_g, "eps_guide_note": note, "rev_guide_usd_b": rv_g,
               "note": "sales: '" + norm(sl_line) + "'; segment margin: '" + norm(sm_line) + "'", "seg_margin_guide": segm})


def text_guide(sid, doc, fy, s, eps, eps_note, note, pat="EX-99*.rows.txt"):
    p = path(acc_of(sid), pat)
    GD.append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": quote(p, s),
               "eps_guide": eps, "eps_guide_note": eps_note, "rev_guide_usd_b": None, "note": note})


MTM = "the company's range excluding any pension mark-to-market adjustment (its only basis)"
table_guide("HN53", "Q4 2013 release", 2014, MTM)
table_guide("HN54", "Q1 2014 release", 2014, MTM)
table_guide("HN55", "Q2 2014 release", 2014, MTM)
table_guide("HN56", "Q3 2014 release", 2014, MTM)
table_guide("HN57", "Q4 2014 release", 2015, MTM)
table_guide("HN58", "Q1 2015 release", 2015, MTM)
table_guide("HN59", "Q2 2015 release", 2015, MTM)
table_guide("HN60", "Q3 2015 release", 2015, MTM)
table_guide("HN61", "Q4 2015 release", 2016, MTM)
table_guide("HN62", "Q1 2016 release", 2016, MTM)
table_guide("HN63", "Q2 2016 release", 2016, MTM)
# the 8-K of 2016-10-06 (after the close): the FY2016 EPS range, excluding the pension MTM adjustment and the contemplated fourth-quarter
# debt refinancing charge; no fiscal-year sales or segment margin in numbers (quarter guides only), so those fields stay the Q2 2016 guide's
G8K16 = "0000930413-16-008408"
src("HN69", G8K16, "Honeywell 8-K (Item 2.02): updated financial guidance for the new reporting segments (exhibit 99.2)",
    "the FY2016 EPS range ($6.60-6.64, excluding any pension mark-to-market adjustment and the contemplated fourth-quarter debt "
    "refinancing charge); the realigned segments' recast history (exhibit 99.1, not read by any model)")
text_guide("HN69", "8-K of 2016-10-06", 2016, "Full-year EPS guidance, excluding those same items, is updated to $6.60-6.64, up 8-9 "
           "percent year-over-year.", [6.60, 6.64],
           "the company's range excluding any pension mark-to-market adjustment and the contemplated fourth-quarter debt refinancing "
           "charge ('" + quote(path(G8K16, "EX-99.2*.rows.txt"), "a fourth-quarter pre-tax charge of approximately $140 million") +
           "'), a one-off announced with the guide (the ACN rule)",
           "no fiscal-year sales or segment margin in numbers in the 8-K (third- and fourth-quarter guides only: no field, the UPS "
           "quarter rule), so the Q2 2016 guide's stand", pat="EX-99.2*.rows.txt")
# the Item 7.01 8-K of 2016-10-13 (after the close): an investor briefing whose slide states the current FY2016 guidance in numbers, the
# EPS range of 2016-10-06 and a sales level, '~$39.5B Current Sales Guidance' (slides filed on an 8-K are filings: the MU rule)
G7 = "0000930413-16-008463"
src("HN76", G7, "Honeywell 8-K (Item 7.01): investor briefing slides of October 13, 2016 (exhibit 99.1)",
    "the current FY2016 guidance restated on a slide: EPS $6.60-6.64 (excluding any pension mark-to-market adjustment and contemplated "
    "debt refinancing charges) and sales of about $39.5B")
p7 = path(G7, "EX-99.1*.rows.txt")
GD.append({"fy": 2016, "published": f["sources"]["HN76"]["published"], "source": "HN76", "doc": "8-K of 2016-10-13",
           "quote": quote(p7, "~$39.5B Current Sales Guidance Represents Midpoint Of Reported Sales Growth Guidance"),
           "eps_guide": [6.60, 6.64],
           "eps_guide_note": ("the 8-K of 2016-10-06's range as the slide restates it ('" + quote(p7, "$ 6.60 - $ 6.70 $ 6.60 - $ 6.64 July "
                              "Current EPS Guidance") + "'; '" + quote(p7, "EPS , V% Excludes Any Pension Mark - to - Market Adjustment And "
                              "Contemplated Debt Refinancing Charges") + "')"),
           "rev_guide_usd_b": [39.5, 39.5],
           "note": "a sales level, about $39.5B, the midpoint of the reported sales growth guidance; no segment margin in numbers"})
table_guide("HN64", "Q3 2016 release", 2016, "the company's range excluding any pension mark-to-market adjustment and the contemplated "
            "fourth-quarter debt refinancing ('" + quote(RL["Q3 2016"], "5 Excludes Impact From Contemplated Q4 Debt Refinancing") + "')")
GD[-1]["note"] += "; sales in billions, as the row's units are the table's"
text_guide("HN65", "Q4 2016 release", 2017, "We are reaffirming our 2017 earnings guidance today.", None, None,
           "a 2017 outlook in words only (the release states no 2017 range or level in numbers, and no other filing by its date "
           "states one; the December outlook call was not filed): no field, so FY16's EPS and the latest quarter's sales growth stand")
REC17 = ("EPS, excluding pension mark-to-market expense and debt refinancing expense | {} | 6.60")
text_guide("HN66", "Q1 2017 release", 2017, "We now anticipate that 2017 earnings per share will be $6.90 to $7.10, up 7 percent to 10 "
           "percent, excluding divestitures, any pension mark-to-market adjustments, and 2016 debt refinancing charges.", [6.90, 7.10],
           "the company's range excluding any pension mark-to-market adjustment ('" + quote(RL["Q1 2017"], REC17.format("$6.90 - $7.10"))
           + "': the same basis as FY16's $6.60; the divestitures change only the growth rate's base)",
           "no 2017 sales or segment margin in numbers in the release: no field")
table_guide("HN67", "Q2 2017 release", 2017, "the company's range excluding any pension mark-to-market adjustment, on FY16's basis (the "
            "row's 'Ex-Divestitures' names the growth rate's base)")
G8K17 = "0000930413-17-003540"
src("HN70", G8K17, "Honeywell 8-K (Items 2.02, 8.01): planned portfolio changes and a third-quarter preview (exhibit 99.1)",
    "the FY2017 EPS range raised to $7.05-7.10, excluding any pension mark-to-market adjustment (the third-quarter preview is no print)")
text_guide("HN70", "8-K of 2017-10-10", 2017, "The Company also raised the low-end of its full-year 2017 earnings per share guidance by 5 "
           "cents to a new range of $7.05 - $7.10, excluding any pension mark-to-market adjustment.", [7.05, 7.10], MTM,
           "the third-quarter preview ('" + quote(path(G8K17, "EX-99.1*.rows.txt"), "Company Previews Anticipated Strong Third-Quarter "
           "Results; Raises Low-End of Full-Year Guidance") + "') is no print (the WM, LYB and UNH rule)", pat="EX-99.1*.rows.txt")
text_guide("HN68", "Q3 2017 release", 2017, "Honeywell also reaffirmed its full-year earnings-per-share guidance of $7.05 to $7.10, up "
           "nine to 10 percent year-over-year, excluding divestitures, any pension mark-to-market adjustments, and 2016 debt refinancing "
           "charges.", [7.05, 7.10],
           "the company's range excluding any pension mark-to-market adjustment ('" + quote(RL["Q3 2017"], REC17.format("$7.05 - $7.10"))
           + "')", "no 2017 sales or segment margin in numbers in the release: the Q2 2017 guide's stand")
for g in GD:
    g.setdefault("note", None)

# ── the AdvanSix spin-off: a distribution (Yahoo books it as a 10000:9947 split on 2016-10-03) ──
DIST = "0000930413-16-008120"
src("HN71", DIST, "Honeywell 8-K (Item 8.01): spin-off dividend of AdvanSix shares declared (exhibit 99.1)",
    "the distribution of one AdvanSix share for every 25 Honeywell shares, effective October 1, 2016; AdvanSix trading regular-way "
    "from October 3")
pd = path(DIST, "EX-99.1*.rows.txt")
q1 = quote(pd, "Honeywell (NYSE: HON) today announced that its board of directors has declared a pro rata dividend of AdvanSix common "
               "stock to be made effective at 11:59 p.m. EDT on October 1, 2016, to Honeywell’s shareowners of record as of 5:00 p.m. "
               "EDT on September 16, 2016, the record date.")
q2 = quote(pd, "Each Honeywell shareowner of record will receive a distribution of one share of AdvanSix common stock for every 25 shares "
               "of common stock, par value $1.00 per share, of Honeywell, that it holds on the record date.")
q3 = quote(pd, "On Monday, October 3 AdvanSix common stock will begin regular-way trading on the NYSE under the symbol, “ASIX.”")
assert YAHOO["2016-10-03"] == (10000, 9947), YAHOO.get("2016-10-03")
f["distributions"] = [{
    "effective": "2016-10-03", "yahoo_factor": 1.0053, "yahoo_ratio": [10000, 9947],
    "published": "2016-10-03",         # the record as a whole (the 8-K's terms and Yahoo's booking) is complete on the first ex-day

    "source": "HN71", "kind": "spin-off",
    "note": (f"the spin-off of AdvanSix Inc. (NYSE: ASIX), the former Resins and Chemicals business: '{q1}' '{q2}' '{q3}' (8-K of "
             "2016-09-07, HN71); Yahoo books it as a 10000:9947 split on 2016-10-03, the first day the stock traded without AdvanSix; it is "
             "not a split, so from that date its factor is undone for the days before it and prices stay as traded (the SO, CMCSA, SPGI "
             "and OKE 'distributions' rule; the window's earlier days with AdvanSix, the SO Mirant reading); per-share facts are not "
             f"restated, and the history keeps AdvanSix's results as published (the releases show it in Performance Materials and "
             "Technologies until the spin-off; no filing presents it as discontinued operations)")}]

# ── dividends: each quarterly rate from the first filing that states it in numbers (the Q1 10-Qs) ──
DV = []
for sid, acc, quarter, qv in (("HN72", "0000930413-14-001831", "Q1 2014", 0.45), ("HN73", "0000930413-15-001806", "Q1 2015", 0.5175),
                              ("HN74", "0000930413-16-006542", "Q1 2016", 0.595), ("HN75", "0000930413-17-001646", "Q1 2017", 0.665)):
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} 10-Q",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"the quarterly dividend rate, ${qv:g} a share ('Cash dividends per share of common stock')"}
    v_, t = row(path(acc, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock", RST)
    assert v_[0] == qv, (quarter, v_)
    DV.append({"published": day, "quarterly": qv, "source": sid,
               "note": f"${qv:g} a quarter, ${qv * 4:g} a year: '{t}' (the {quarter} 10-Q's statement of operations, {day})"})

# ── assemble: the 2008-2013 facts unchanged, the new ones appended ──
for k in ("prints", "guides", "dividends", "history_vintages"):
    assert all(x["published"] <= "2013-12-31" for x in old[k])
assert old["distributions"] == []
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + GD
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("and gen_hon_1013.py (2010-2013)", "gen_hon_1013.py (2010-2013) and gen_hon_1417.py (2014-2017)")
assert "gen_hon_1417.py" in f["_doc"]
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
for k in old:
    if k not in ("sources", "prints", "guides", "dividends", "history_vintages", "_doc", "distributions"):
        assert f[k] == old[k], k
for k, s in old["sources"].items():
    assert f["sources"][k] == s, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "HON.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hon_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(GD)} guides, +{len(DV)} dividends, +1 distribution; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-40:], p["sales_pct"], p["aero_pct"], p["acs_pct"], p["segm_bp"], p["ptm_bp"],
          p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"],
          v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["groups"])
for g in GD:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide"))
