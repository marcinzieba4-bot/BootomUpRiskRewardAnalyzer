#!/usr/bin/env python3
"""Extend retro/facts/HON.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_hon.py, gen_hon_1013.py and gen_hon_1417.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quoted sentence is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 773840 <dir>
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/hon/gen_hon_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/HON.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hon_1821.json

--facts-in is the 2008-2017 sheet gen_hon_1417.py writes (default: retro/facts/HON.json, which must then hold 2008-2017 only).
What the batch reads and decides is in retro/README.md, "HON 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 773840
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HON")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YAHOO = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): (v["numerator"], v["denominator"])
         for v in chart.get("events", {}).get("splits", {}).values()}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "HON.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
SKIP = ("~$", "~", "$", "~ $", "(B)")        # (B): the Q4 2017 and Q4 2018 share rows' antidilution footnote mark


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose label matches `label` (a regex on the first cell), at or after the first line matching `anchor` (and then
    `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c not in SKIP]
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
K17, K18, K19, K20 = "0000930413-18-000292", "0000930413-19-000366", "0000773840-20-000009", "0000773840-21-000015"
D = {"F2017": path(K17, "10-K__*.rows.txt"), "F2018": path(K18, "10-K__*.rows.txt"), "F2019": path(K19, "10-K__*.rows.txt"),
     "F2020": path(K20, "10-K__*.rows.txt")}
F2017 = src("HN77", K17, "Honeywell International FY2017 10-K", "history vintage FY2017; the 'why'")
F2018 = src("HN78", K18, "Honeywell International FY2018 10-K", "history vintage FY2018; the 'why'")
F2019 = src("HN79", K19, "Honeywell International FY2019 10-K", "history vintage FY2019; the 'why'")
F2020 = src("HN80", K20, "Honeywell International FY2020 10-K", "history vintage FY2020; the 'why'")
SID = {"F2017": F2017, "F2018": F2018, "F2019": F2019, "F2020": F2020}
# the builder's theme readings, from each 10-K's own words (counts asserted): e-commerce never; online once, in FY2020 (warehouse
# automation demand); cloud in cybersecurity and IT risk factors and, from FY2018, a Safety offering; streaming, electric vehicles,
# electrification (FY2017's Transportation Systems risk factor aside), crypto and blockchain never
WORDS = ("e-commerce", "online", "cloud", "streaming", "electric vehicle", "electrification", "crypto", "blockchain", "cyclical")
COUNTS = {"F2017": (0, 0, 2, 0, 0, 1, 0, 0, 1), "F2018": (0, 0, 3, 0, 0, 0, 0, 0, 1), "F2019": (0, 0, 3, 0, 0, 0, 0, 0, 0),
          "F2020": (0, 1, 4, 0, 0, 0, 0, 0, 0)}
for _k in D:
    _t = joined(D[_k]).lower()
    got = tuple(len(re.findall(r"\b" + re.escape(w) if w == "online" else re.escape(w), _t)) for w in WORDS)
    assert got == COUNTS[_k], (_k, got)

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
I6 = r"^(Item 6\.( \|)? Selected Financial Data|SELECTED FINANCIAL DATA)$"
SEGNOTE = r"(?i)^Note \d+\.?\s*[—.-]*\s*Segment Financial Data"
RECON = r"(?i)^A reconciliation of segment profit to"
STMT = r"(?i)^Consolidated Statement of Operations$"
CFS = r"(?i)^Consolidated Statement of Cash Flows$"
QNOTE = r"(?i)^Note \d+\.?\s*[—.-]*\s*Unaudited Quarterly Financial Information"
EPSNOTE = r"(?i)^Note \d+\.?\s*[—.-]*\s*Earnings (\(Loss\) )?Per Share"


def stmt(fk, label, n=3):
    return row(D[fk], label, STMT, n=n)


SEGS = {"F2017": ("Aerospace", "Home and Building Technologies", "Performance Materials and Technologies", "Safety and Productivity Solutions")}
SEGS.update({k: ("Aerospace", "Honeywell Building Technologies", "Performance Materials and Technologies", "Safety and Productivity Solutions")
             for k in ("F2018", "F2019", "F2020")})


def seg_sales(fk):
    """Each segment's net sales, the last two years, from the segment note: the segment's 'Total' row under its product and service
    lines."""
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
    """Item 6: net sales and diluted EPS (from continuing operations, the only operations), five years."""
    rv, tr = row(D[fk], r"Net sales", I6, n=5)
    ep, te = row(D[fk], r"Assuming dilution", I6, r"^Earnings from (continuing )?operations:$", n=5)
    return ep, rv


LEAD = ("As a diversified technology and manufacturing company, we are uniquely positioned to blend physical products with software to "
        "serve customers worldwide with aerospace products and services, {mid}specialty chemicals, electronic and advanced materials, "
        "process technology for refining and petrochemicals, and productivity, sensing, safety and security technologies for {end}.")
LEADS = {"F2017": LEAD.format(mid="turbochargers, energy efficient products and solutions for homes, businesses and transportation, ",
                              end="buildings, homes and industries")}
LEADS.update({k: LEAD.format(mid="energy efficient products and solutions for businesses, ", end="buildings and industries")
              for k in ("F2018", "F2019", "F2020")})
CYC = {"F2017": "Aerospace—Operating results of Aerospace are directly tied to cyclical industry and economic conditions",
       "F2018": "Aerospace—Operating results of Aerospace are directly tied to cyclical industry and economic conditions"}
UNIQUE = ("Each of our businesses is subject to unique industry and economic conditions that may adversely affect the markets and "
          "operating conditions of our customers, which in turn can affect demand for our products and services and our results of "
          "operations.")
AERO_NEW = {"F2019": "Aerospace—Our Aerospace business is impacted by customer buying patterns of aftermarket parts, supplier stability, "
                     "factory transitions and global supply chain capacity constraints that may lead to shortages of crucial components.",
            "F2020": "Aerospace—Our Aerospace business is impacted by customer buying patterns of aftermarket parts, supplier stability, "
                     "factory transitions and global supply chain capacity constraints that may lead to shortages of crucial components."}
CLIMATE = {
    "F2017": ("We do not believe that existing or pending climate change legislation, regulation, or international treaties or accords are "
              "reasonably likely to have a material effect in the foreseeable future on the Company’s business or markets that it serves, "
              "nor on its results of operations, capital expenditures, earnings, competitive position or financial standing."),
    "F2019": ("We do not believe that Federal, State and local provisions regulating the discharge of materials into the environment, or "
              "otherwise relating to the protection of the environment, or any existing or pending climate change legislation, regulation, "
              "or international treaties or accords are reasonably likely to have a material effect in the foreseeable future on the "
              "Company’s business."),
    "F2020": ("We do not believe that Federal, State and local provisions regulating the discharge of materials into the environment, or "
              "otherwise relating to the protection of the environment, or any existing or pending climate change legislation, regulation, "
              "or international treaties or accords are reasonably likely to have a material effect in the foreseeable future on the "
              "Company’s business and we will continue to monitor emerging developments in this area.")}
CLIMATE["F2018"] = CLIMATE["F2017"]
CLOUD_RISK = "directed at the Company, its products, its customers and/or its third party service providers, including cloud providers"
CLOUD_IT = "including disruptions at our cloud computing, server, systems and other third party IT service providers"
CLOUD_SPS = "gas detection technology; and cloud-based notification and emergency messaging"
ONLINE = ("The global pandemic has created significant increased demand for our respiratory PPE and additional demand for online shopping "
          "services, bolstering demand for our warehouse automation services.")


def why(fk, y):
    lead = quote(D[fk], LEADS[fk])
    if fk in CYC:
        cyc = quote(D[fk], CYC[fk])
        return (f"'{lead}' '{cyc}' (the FY{y} 10-K's own words: the Aerospace results are 'directly tied to cyclical industry and "
                "economic conditions', so CYCLICAL, the CAT, CB and NEM rule; the kind changes the class label only)")
    un, ae = quote(D[fk], UNIQUE), quote(D[fk], AERO_NEW[fk])
    return (f"'{lead}' (the FY{y} 10-K's own words); its risk factors no longer call any business cyclical: '{un}' '{ae}' (the word "
            "cyclical is not in the 10-K, asserted), so DURABLE, by the same rule that read CYCLICAL from the 10-K's own word while it "
            "stood (the CAT, CB and NEM rule; the NEM 2018-2021 change, the other way); the kind changes the class label only")


def divq(fk, y):
    v, t = row(D[fk], r"(Cash dividends|Dividends paid) per (common )?share( of common stock)?", QNOTE, n=5)
    q = v[3]
    return q, (f"${q:g} a quarter (FY{y} 10-K, quarterly financial information, the dividend each quarter of {y}: '{t}'; a rate "
               "counts from the first filing that states it)")


def cloud_text(fk):
    bits = [f"a cybersecurity risk ('{quote(D[fk], CLOUD_RISK)}')", f"an IT risk ('{quote(D[fk], CLOUD_IT)}')"]
    if fk != "F2017":
        bits.append(f"a Safety and Productivity Solutions offering ('{quote(D[fk], CLOUD_SPS)}'), Honeywell's own product on the cloud")
    n = COUNTS[fk][2]
    return (f"the 10-K uses the word cloud {n} times" + (" (two of them the same offering, in Item 1 and the segment note)" if n == 4 else "")
            + ": " + "; ".join(bits) + " (text only)")


def vintage(fk, fy, eps, eps_src, rev, rev_src, sh, sh_src, normalization, first_excl, pe_start):
    rv = stmt(fk, r"Net sales")[0]
    sp = seg_profit(fk)
    pti = stmt(fk, r"Income (from continuing operations )?before taxes")[0]
    tax = stmt(fk, r"Tax expense( \(benefit\))?")[0]
    cfo = row(D[fk], r"Net cash provided by( \(used for\))? operating activities", CFS, n=3)[0]
    cx = row(D[fk], r"Expenditures for property, plant and equipment", CFS, n=3)[0]
    rp = row(D[fk], r"Repurchases of common stock", CFS, n=3)[0]
    dq, dnote = divq(fk, fy)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    durable = fk not in CYC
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
        "normalization": normalization, "pe_window_start": pe_start,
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
        "kind": "DURABLE" if durable else "CYCLICAL",
        "kind_text": ("A diversified industrial whose 10-K calls no business cyclical" if durable
                      else "A diversified industrial whose Aerospace segment is tied to cyclical conditions"),
        "why": why(fk, fy),
        "climate_words": quote(D[fk], CLIMATE[fk]),
        # (HON 2018-2021) the theme readings' own words, text only: the uses of the word cloud, of the word online (FY2020) and the
        # counts of the theme words the builder names (EV and CRYPTO go live in 2020)
        "cloud_text": cloud_text(fk),
        "theme_words": dict(zip(WORDS, COUNTS[fk])),
    }
    if fk == "F2020":
        v["online_words"] = quote(D[fk], ONLINE)
    return v


OLDV = old["history_vintages"]
FIRST = copy.deepcopy(OLDV[-1]["eps_first_excluded"])               # 2008 (distorted), 2002 and 2001, as the 2010-2017 sheet states them
assert sorted(FIRST) == ["2001", "2002", "2008"], sorted(FIRST)
P16 = OLDV[-1]                                                      # the FY2016 vintage: 2009-2016 carried from it

# the company's EPS excluding one-offs (the pension MTM adjustment, and the items each Q4 release lists), from the Q4 releases (read
# below); 2009-2016 as the earlier vintages hold them, each stays in every later vintage (the UNH FY2007-FY2008 and CAT 2013 rule)
CO = {int(y): (v, P16["eps_sources"][y], None) for y, v in P16["eps_normalized"].items()}


def norm_text(fy, gaap, years):
    """The vintage's normalization note: only the years it holds."""
    bits = "; ".join(f"FY{y % 100:02d} ${CO[y][0]:.2f} (GAAP {fe(gaap[y])}, {CO[y][1]})" for y in years)
    tail = ""
    if 2016 in years:
        tail += ("; FY16's figure also excludes the 2016 debt refinancing charge, a one-off the company listed beside the MTM adjustment "
                 "(the ACN rule)")
    if 2017 in years:
        tail += ("; FY17's also excludes the separation costs of the announced spin-offs and the provisional charge for the Tax Cuts "
                 "and Jobs Act of 2017 ('" + TAX17 + "')")
    if 2018 in years:
        tail += "; FY18's also excludes the separation costs and the 2018 adjustments to the 2017 tax legislation charge (benefits)"
    if 2019 in years:
        tail += "; FY19's also excludes the 2019 adjustments to that charge"
    if 2020 in years:
        tail += ("; FY20's also excludes a separation-related tax benefit and the Garrett-related charges ('" + GAR20 + "'), one-offs "
                 "the release lists")
    if 2011 in years:
        tail += "; FY2011's includes the Consumer Products Group's discontinued operations, as the company's measure did"
    return ("from 2009, the company's diluted EPS excluding the pension mark-to-market adjustment and the one-off items each Q4 release "
            "lists, from the Q4 release that first prints each year, in every later vintage (the CAT 2014-2017 rule: the adjustment is "
            "a one-off, as the company's own measure and guides exclude it; the ACN rule), on the company's basis, net income "
            "attributable to Honeywell: " + bits + tail)


# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the release shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
RST = r"^Consolidated Statement of Operations"
SEG = r"^(Honeywell International Inc\. )?Segment Data"
PR = []
OLDP = {p["quarter"]: p for p in old["prints"]}
REALIGN = re.search(r"'(Honeywell also announced today that it is realigning its ACS business segment[^']*)'",
                    OLDP["Q3 2017"]["seg_note"]).group(1)
SPINS = None                         # the Q4 2018 release's words on the two spin-offs and the rename, quoted from Q4 2018 on
# Q4 releases: the reconciliation row of the company's EPS and its columns (current year, prior year)
Q4REC = {
    "Q4 2017": (r"Earnings per share of common stock - assuming dilution, excluding pension mark-to-market expense, debt refinancing "
                r"expense, separation costs, impacts from Tax Reform, and 2016 divestitures", r"^Below is a reconciliation of earnings per "
                r"share to earnings per share, excluding pension", 2, 3),
    "Q4 2018": (r"Earnings per share of common stock - assuming dilution, excluding pension mark-to-market expense, separation costs, "
                r"and impacts from Tax Reform", r"^Below is a reconciliation of earnings per share to earnings per share, excluding", 2, 3),
    "Q4 2019": (r"Adjusted earnings per share of common stock - assuming dilution", r"^Reconciliation of Earnings per Share to Adjusted "
                r"Earnings per Share and Adjusted", 2, 3),
    "Q4 2020": (r"Adjusted earnings per share of common stock - assuming dilution", r"^Reconciliation of Earnings per Share to Adjusted "
                r"Earnings per Share and Adjusted", 3, 4)}
GAAPREC = r"Earnings (\(loss\) )?per share of common stock - assuming dilution( \(1\))?"


def prt(sid, acc, quarter, fy, q, release):
    global SPINS
    p = path(acc, "EX-99*.rows.txt")
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} results (8-K exhibit 99)",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"{quarter}: net sales, the Aerospace and Automation and Control Solutions segments' net sales "
                                     "(SUCCESSORS), total segment profit, income before taxes, diluted EPS and diluted shares, against "
                                     "the year-ago quarter; the outlook"}
    rv, t_rv = row(p, r"Net sales", RST)
    pti, t_pt = row(p, r"Income (\(loss\) )?before taxes", RST)
    ep, t_e = row(p, r"Earnings (\(loss\) )?per share of common stock - assuming dilution", RST)
    sh, t_s = row(p, r"Weighted average number of shares outstanding [-–—] assuming dilution", RST)
    ae, t_a = row(p, r"Aerospace", SEG)
    hb_lab = "Home and Building Technologies" if has_row(p, r"Home and Building Technologies", SEG) else "Honeywell Building Technologies"
    hb, t_h = row(p, hb_lab, SEG)
    sps, t_x = row(p, r"Safety and Productivity Solutions", SEG)
    ac = [a + b for a, b in zip(hb, sps)]
    if hb_lab == "Home and Building Technologies":
        acs_note = ("Home and Building Technologies plus Safety and Productivity Solutions {now} vs {prior} (the realigned Automation and "
                    "Control Solutions: '" + REALIGN + "')")
        succ = "Home and Building Technologies and Safety and Productivity Solutions"
    else:   # (HON 2018-2021) from Q4 2018 Home and Building Technologies, without the Homes business, is Honeywell Building Technologies
        if SPINS is None:
            SPINS = quote(p, "the spin-offs of the former Transportation Systems business (formerly in Aerospace) and the former Homes and "
                             "ADI Global Distribution business (formerly in Honeywell Building Technologies)")
        acs_note = ("Honeywell Building Technologies plus Safety and Productivity Solutions {now} vs {prior} (the realigned Automation and "
                    "Control Solutions: '" + REALIGN + "'; Home and Building Technologies without the Homes business is Honeywell "
                    "Building Technologies: '" + SPINS + "')")
        succ = "Honeywell Building Technologies and Safety and Productivity Solutions"
    f["sources"][sid]["supports"] = f["sources"][sid]["supports"].replace(
        " (SUCCESSORS)", f" (as the two segments it was realigned into, {succ})")
    sp, t_p = row(p, r"Total [Ss]egment [Pp]rofit", SEG)
    tot, t_t = row(p, r"Total", SEG)
    assert tot[:2] == rv[:2], (quarter, "segment total against net sales")
    assert sum(row(p, r"Corporate", SEG)[0][:1]) <= 0
    cash, t_k = row(p, r"Cash and cash equivalents", r"^Consolidated Balance Sheet")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "aero_m": ae[0], "aero_prior_m": ae[1], "acs_m": ac[0], "acs_prior_m": ac[1],
                 "sp_m": sp[0], "sp_prior_m": sp[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": ep[0], "eps_q_prior": ep[1],
                 "dil_sh_m": sh[0]},
         "rows": {"net_sales": t_rv, "pretax": t_pt, "eps": t_e, "shares": t_s, "aerospace": t_a, "acs": f"{t_h} + {t_x}",
                  "segment_profit": t_p, "segment_total": t_t, "cash": t_k, "hbt": t_h, "sps": t_x}}
    r = d["raw"]
    spin = ""
    if "2019-01-01" < day < "2019-12-31":     # Q4 2018 to Q3 2019: a year-ago quarter before the 2018 spin-offs, the quarter after
        spin = ("; the Transportation Systems (Garrett) and Homes and ADI Global Distribution (Resideo) businesses are in the quarters "
                "before their spin-offs (2018-10-01, 2018-10-29) and out after them, as published")
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "aero_pct": g1(r["aero_prior_m"], r["aero_m"]), "acs_pct": g1(r["acs_prior_m"], r["acs_m"]),
              "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"net sales {fm(r['rev_m'])} vs {fm(r['rev_prior_m'])} a year earlier",
              "seg_note": (f"Aerospace {fm(r['aero_m'])} vs {fm(r['aero_prior_m'])}, "
                           + acs_note.format(now=fm(r["acs_m"]), prior=fm(r["acs_prior_m"])) + spin),
              "margin_note": (f"total segment profit {fm(r['sp_m'])} vs {fm(r['sp_prior_m'])}, income before taxes {fm(r['pti_m'])} vs "
                              f"{fm(r['pti_prior_m'])}"),
              "eps_note": f"diluted {fe(r['eps_q'])} vs {fe(r['eps_q_prior'])}",
              "cash_note": f"cash and cash equivalents {fm(cash[0])} at the quarter's end",
              "next_print": NEXT[q], "source_title": f["sources"][sid]["title"]})
    if q == 4:                         # the Q4 release's twelve-month columns: the full year, until the 10-K (the UNH and CB builders)
        assert len(rv) == 4
        tax, _ = row(p, r"Tax expense( \(benefit\))?", RST)
        lab, anc, ic, ip = Q4REC[quarter]
        x, tx = row(p, lab, anc)
        g, tg = row(p, GAAPREC, anc)
        assert g[ic] == ep[2], (quarter, x, g)
        CO[fy] = (x[ic], sid, tx)
        note = (f"FY{fy % 100:02d} ${x[ic]:.2f}, the company's diluted EPS excluding the pension mark-to-market adjustment and the "
                f"one-off items the release lists ('{tx}'; GAAP {fe(g[ic])}), from the {quarter} release's twelve months, until the 10-K")
        d["fy_actual_gaap_eps"] = g[ic]
        d["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": x[ic], "revenue_usd_b": round(rv[2] / 1000, 6),
            "diluted_shares_m": sh[2], "op_margin": mg(sp[2], rv[2]),
            "op_margin_note": f"FY{fy % 100:02d} total segment profit {fm(sp[2])} / net sales {fm(rv[2])} ({quarter} release), the segment margin",
            "pretax_margin": mg(pti[2], rv[2]),
            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {fm(pti[2])} / net sales {fm(rv[2])} ({quarter} release)",
            "tax_rate": round(tax[2] / pti[2], 4),
            "tax_note": f"FY{fy % 100:02d} tax expense {fm(tax[2])} / income before taxes {fm(pti[2])}",
            "sales_growth": round((rv[2] / rv[3] - 1) * 100 + 0.0, 1),
            "normalization_note": note}
        d["_prior_company"] = x[ip]
    PR.append(d)
    return p


RL = {}
for sid, acc, qq, fy, q, rel in (
        ("HN81", "0000930413-18-000180", "Q4 2017", 2017, 4, "Jan 26"), ("HN82", "0000930413-18-001358", "Q1 2018", 2018, 1, "Apr 20"),
        ("HN83", "0000930413-18-002301", "Q2 2018", 2018, 2, "Jul 20"), ("HN84", "0000930413-18-003108", "Q3 2018", 2018, 3, "Oct 19"),
        ("HN85", "0000930413-19-000246", "Q4 2018", 2018, 4, "Feb 1"), ("HN86", "0000930413-19-001231", "Q1 2019", 2019, 1, "Apr 18"),
        ("HN87", "0000773840-19-000012", "Q2 2019", 2019, 2, "Jul 18"), ("HN88", "0000773840-19-000025", "Q3 2019", 2019, 3, "Oct 17"),
        ("HN89", "0000773840-20-000005", "Q4 2019", 2019, 4, "Jan 31"), ("HN90", "0000773840-20-000024", "Q1 2020", 2020, 1, "May 1"),
        ("HN91", "0000773840-20-000037", "Q2 2020", 2020, 2, "Jul 24"), ("HN92", "0000773840-20-000047", "Q3 2020", 2020, 3, "Oct 30"),
        ("HN93", "0000773840-21-000005", "Q4 2020", 2020, 4, "Jan 29"), ("HN94", "0000773840-21-000030", "Q1 2021", 2021, 1, "Apr 23"),
        ("HN95", "0000773840-21-000055", "Q2 2021", 2021, 2, "Jul 23"), ("HN96", "0000773840-21-000064", "Q3 2021", 2021, 3, "Oct 22")):
    RL[qq] = prt(sid, acc, qq, fy, q, rel)
# the Q2 2019 release's 8-K/A (2019-07-18) corrects a summary table and a sentence only: the segment data the print reads are equal
_a = path("0000773840-19-000015", "EX-99*.rows.txt")
for _lab in (r"Net sales", r"Income (\(loss\) )?before taxes"):
    assert row(_a, _lab, RST)[0] == row(RL["Q2 2019"], _lab, RST)[0]
assert row(_a, r"Safety and Productivity Solutions", SEG)[0] == row(RL["Q2 2019"], r"Safety and Productivity Solutions", SEG)[0]
assert [CO[y][0] for y in (2017, 2018, 2019, 2020)] == [7.11, 8.01, 8.16, 7.10], CO
TAX17 = quote(RL["Q4 2017"], "The Company recorded a provisional charge of $3.8 billion in the fourth quarter to reflect the estimated "
                             "impacts of the U.S. Tax Cuts and Jobs Act of 2017")
GAR20 = quote(RL["Q4 2020"], "Garrett related adjustment (4)(5) | 0.11 | — | 0.49 | 0.60 | —")
# the prior-year column of each Q4 reconciliation: Q4 2017's $6.46 is FY2016 also without the 2016 divestitures' recurring earnings
# (display only, as in 2014-2017; FY16 stays $6.60), Q4 2018's $7.15 is FY2017 as the 8-K of 2018-08-23 revises it (below)
PRIOR = {p["quarter"]: p.pop("_prior_company") for p in PR if "_prior_company" in p}
assert PRIOR == {"Q4 2017": 6.46, "Q4 2018": 7.15, "Q4 2019": 8.01, "Q4 2020": 8.16}, PRIOR

# ── the 8-K of 2018-08-23 (Item 7.01): the Bendix asbestos accounting revision, which revises net income and EPS for 2013-2017 and the
# company's FY2017 EPS excluding its one-offs, $7.11 to $7.15 (no effect on net sales): a vintage of its own (the MSFT recast rule) ──
BX = "0000930413-18-002680"
src("HN97", BX, "Honeywell 8-K (Item 7.01): supplemental revised historical information for the Bendix asbestos accounting (exhibit 99)",
    "FY2017's company EPS excluding pension mark-to-market, separation costs and the tax legislation charge revised to $7.15 (from "
    "$7.11); 2013-2017 net income and GAAP EPS as revised; no effect on net sales")
pbx = path(BX, "EX-99*.rows.txt")
BXREC = row(pbx, r"EPS, excluding pension mark-to-market expense, separation costs, and impacts from 4Q17 U.S. tax legislation charge",
            r"^Reconciliation of Earnings Per Share to Earnings Per Share, Excluding Pension")
assert BXREC[0] == [7.11, 7.15], BXREC
BXQ = quote(pbx, "The following information presents a revision to the non-gaap reconciliation as it was previously reported in the "
                 "Company’s press release dated January 26, 2018.")
BXG = row(pbx, r"Earnings per share of common stock—assuming dilution", r"^As Revised$", n=5)[0]
assert BXG == [2.00, 6.21, 6.04, 5.36, 4.92], BXG
quote(path(BX, "8-K__*.rows.txt"), "the revised treatment reflects the full term of epidemiological projections through 2059")
quote(pbx, "There was no impact to net sales or to cash flows from operating, investing or financing activities as a result of the "
           "revisions for the years ended December 31, 2017, 2016, 2015, 2014 and 2013.")

# ── the four 10-K vintages (and the 8-K of 2018-08-23): EPS the company's figures (2009 on), net sales from Item 6 (five years) and
# earlier years from the latest earlier vintage, diluted shares from the earnings per share note (three years) and earlier years
# likewise; from the FY2018 10-K the ten fiscal years to the latest one ──
V = []
GAAP = {2009: 1.98, 2010: 2.49, 2011: 2.35, 2012: 3.69}               # as the FY2016 vintage's note states them (GAAP, from 2009)
GAAP_OWN = {}
prev = P16
for fk, fy, gaap_expect in (("F2017", 2017, [2.14, 6.20, 6.04, 5.33, 4.92]), ("F2018", 2018, [8.98, 2.00, 6.21, 6.04, 5.36]),
                            ("F2019", 2019, [8.41, 8.98, 2.00, 6.21, 6.04]), ("F2020", 2020, [6.72, 8.41, 8.98, 2.00, 6.21])):
    ep, rv = item6(fk)
    assert ep == gaap_expect, (fk, ep)
    GAAP.update({fy - i: ep[i] for i in range(5)})
    GAAP_OWN[fy] = ep[0]                               # the year's GAAP EPS as its own 10-K first prints it
    sh = eps_note_shares(fk)
    first = max(2009, fy - 9)                         # the ten fiscal years to the latest one (FY2009 leaves with the FY2019 10-K)
    years = list(range(first, fy + 1))
    rev = {y: prev["revenue_usd_b"][str(y)] * 1000 for y in years if y <= fy - 5}
    rev.update({fy - i: rv[i] for i in range(5)})
    rev_src = {y: prev["revenue_sources"][str(y)] for y in years if y <= fy - 5}
    rev_src.update({fy - i: SID[fk] for i in range(5)})
    shs = {y: prev["diluted_shares_m"][str(y)] for y in years if y <= fy - 3}
    shs.update({fy - i: sh[i] for i in range(3)})
    sh_src = {y: prev["shares_sources"][str(y)] for y in years if y <= fy - 3}
    sh_src.update({fy - i: SID[fk] for i in range(3)})
    for y in years:                    # an overlapping year must agree with the earlier vintage (no restatement of sales or shares)
        if str(y) in prev["revenue_usd_b"]:
            assert abs(rev[y] / 1000 - prev["revenue_usd_b"][str(y)]) < 1e-6, (fk, y, "net sales restated")
        if str(y) in prev["diluted_shares_m"]:
            assert abs(shs[y] - prev["diluted_shares_m"][str(y)]) < 0.05, (fk, y, "shares restated", shs[y], prev["diluted_shares_m"][str(y)])
    # the FY2008 reading (distorted, taking the years before it) bounds the window while 2009 is the first year; once the ten-year
    # cut takes FY2009 out (the FY2019 10-K), the note leaves with it (the NEM and OKE rule)
    fx = FIRST if first == 2009 else {}
    v = vintage(fk, fy, {y: CO[y][0] for y in years}, {y: CO[y][1] for y in years}, rev, rev_src, shs, sh_src,
                norm_text(fy, GAAP, years), fx, "2009-01-01" if first == 2009 else f"{first}-01-01")
    V.append(v)
    prev = v
    if fk == "F2017":                  # the 8-K of 2018-08-23: the FY2017 vintage with FY17 at the revised $7.15
        CO[2017] = (7.15, "HN97", BXREC[1])
        vb = copy.deepcopy(v)
        vb.update(published=f["sources"]["HN97"]["published"], sources=sorted(set(v["sources"]) | {"HN97"}, key=lambda s: -int(s[2:])),
                  eps_normalized={**v["eps_normalized"], "2017": 7.15}, eps_sources={**v["eps_sources"], "2017": "HN97"})
        g_rev = {**GAAP, 2017: 2.00, 2016: 6.21, 2015: 6.04, 2014: 5.36}
        vb["normalization"] = (norm_text(fy, g_rev, years).replace(f"FY17 $7.15 (GAAP $2.00, HN97)", "FY17 $7.15 (GAAP $2.00, HN97: '"
                               + BXQ + "' '" + BXREC[1] + "'; the Bendix asbestos accounting revision)")
                               + "; 2013-2016 keep the company's figures as first printed, as no filing reprints them on the revised "
                               "accounting (GAAP revised by at most $0.03 a year: a seam)")
        assert "Bendix" in vb["normalization"]
        V.append(vb)
        prev = vb
for v in V:
    assert all(x > 0 for x in v["eps_normalized"].values())
    assert len(v["eps_normalized"]) <= 10
# each Q4 release's full year agrees with the 10-K that follows it (net sales; shares within 0.6M; GAAP EPS; the company's figure)
for q, v in (("Q4 2017", V[0]), ("Q4 2018", V[2]), ("Q4 2019", V[3]), ("Q4 2020", V[4])):
    a = next(x for x in PR if x["quarter"] == q)
    y = str(a["fy_actual"]["fy"])
    assert a["fy_actual"]["revenue_usd_b"] == v["revenue_usd_b"][y], q
    assert abs(a["fy_actual"]["diluted_shares_m"] - v["diluted_shares_m"][y]) < 0.6, (q, a["fy_actual"]["diluted_shares_m"])
    assert a["fy_actual"]["eps_normalized"] == v["eps_normalized"][y], q
    assert a["fy_actual_gaap_eps"] == GAAP_OWN[int(y)], q
    assert a["published"] < v["published"], q

# ── guides: each release's Table 1 (the fiscal-year sales in dollars, segment margin and EPS: the company's adjusted figure where the
# table gives both), the suspension of 2020, and nothing else in numbers ──
GD = []


def acc_of(sid):
    return next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))


def table_guide(sid, doc, fy, basis, fy_col_note=None):
    p = path(acc_of(sid), "EX-99*.rows.txt")
    ls = lines(p)
    i0 = next(k for k in range(len(ls)) if re.search(r"(?i)^TABLE 1: .*GUIDANCE", ls[k]))
    assert str(fy) in ls[i0], (sid, ls[i0])
    tab = {}
    for k in range(i0 + 1, i0 + 16):
        cells = [c.strip() for c in ls[k].split("|")]
        lab = re.sub(r"\d+$", "", cells[0]).strip()
        key = {"Sales": "sales", "Segment Margin": "segm", "Earnings Per Share": "eps", "Adjusted Earnings Per Share": "adj"}.get(lab)
        if key and len(cells) > 1:
            tab.setdefault(key, (cells, ls[k]))
    rng = lambda s: [float(x) for x in re.findall(r"\d+\.\d+", s.replace("$", ""))]
    cur = lambda cells: cells[-1]                                           # the current (or fiscal-year) column: the last cell
    e_cells, e_line = tab.get("adj") or tab["eps"]
    sl_cells, sl_line = tab["sales"]
    sm_cells, sm_line = tab["segm"]
    ep_g, rv_g, segm = rng(cur(e_cells)), rng(cur(sl_cells)), rng(cur(sm_cells))
    assert len(ep_g) == len(rv_g) == len(segm) == 2, (sid, e_cells, sl_cells, sm_cells)
    for x in (e_line, sl_line, sm_line):
        quote(p, x)
    note = "sales: '" + norm(sl_line) + "'; segment margin: '" + norm(sm_line) + "'"
    if "adj" in tab and "eps" in tab:
        quote(p, tab["eps"][1])
        note += ("; the table's other EPS row, '" + norm(tab["eps"][1]) + "', includes the year's listed one-offs: the company's figure "
                 "without them is used (the ACN rule for a guide given with and without announced items)")
    if fy_col_note:
        note += "; " + fy_col_note
    GD.append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": norm(e_line),
               "eps_guide": ep_g, "eps_guide_note": basis(p), "rev_guide_usd_b": rv_g, "note": note, "seg_margin_guide": segm})


def b_quote(frag, lead="the company's range, which excludes any pension mark-to-market adjustment and the listed one-offs"):
    return lambda p: f"{lead} ('{quote(p, frag)}')"


def b_words(p):
    return ("the company's range; the release states no other EPS range (the company measures EPS excluding any pension mark-to-market "
            "adjustment and the one-offs it lists, its only guided basis since 2010)")


table_guide("HN81", "Q4 2017 release", 2018, b_quote(
    "EPS, EPS V% exclude pension mark-to-market, 2016 divestitures, 4Q16 debt refinancing, separation costs related to the spin-offs of "
    "the Homes and Transportation Systems businesses, the provisional charge related to the Tax Cuts and Jobs Act of 2017 and adjustments "
    "to such charge"))
table_guide("HN82", "Q1 2018 release", 2018, b_quote(
    "EPS guidance excludes pension mark-to-market, separation costs, and adjustments to the provisional charge related to tax legislation"))
table_guide("HN83", "Q2 2018 release", 2018, b_quote(
    "EPS guidance excludes pension mark-to-market, separation costs related to the spin-offs of the Homes and Transportation Systems "
    "businesses, and adjustments to the 4Q17 U.S. tax legislation charge."))
table_guide("HN84", "Q3 2018 release", 2018, b_quote(
    "Adjusted EPS guidance excludes pension mark-to-market, separation costs related to the spin-offs of Resideo and Garrett, and "
    "adjustments to the 4Q17 U.S. tax legislation charge."),
    fy_col_note="the guide 'NOW UPDATED TO REFLECT SPIN-OFFS' (the table's title): sales and EPS without the spun businesses after their "
                "spin-off dates")
quote(RL["Q3 2018"], "TABLE 1: FULL-YEAR 2018 GUIDANCE – NOW UPDATED TO REFLECT SPIN-OFFS5")
table_guide("HN85", "Q4 2018 release", 2019, b_words)
table_guide("HN86", "Q1 2019 release", 2019, b_words)
table_guide("HN87", "Q2 2019 release", 2019, b_words)
table_guide("HN88", "Q3 2019 release", 2019, b_quote(
    "Adjusted EPS and adjusted EPS V%, ex-spins, guidance excludes pension mark-to-market, adjustments to the charges taken in connection "
    "with the 4Q17 U.S. tax legislation charge"))
table_guide("HN89", "Q4 2019 release", 2020, b_quote(
    "For forward looking information, management cannot reliably predict or estimate, without unreasonable effort, the pension "
    "mark-to-market expense", lead="the company's range, which excludes any pension mark-to-market adjustment"))
# Q1 2020: the full-year guidance suspended (the 'withdrawn' encoding of SPGI, V, UNH and UPS): from it no earlier FY2020 field stands
p20 = RL["Q1 2020"]
GD.append({"fy": 2020, "published": f["sources"]["HN90"]["published"], "source": "HN90", "doc": "Q1 2020 release",
           "quote": quote(p20, "Due to the evolving nature of the COVID-19 pandemic and related supply chain and market disruptions, "
                               "Honeywell announced that it has temporarily suspended its full-year financial guidance until the economic "
                               "impact of COVID-19 stabilizes."),
           "eps_guide": None, "eps_guide_note": None, "rev_guide_usd_b": None, "withdrawn": True,
           "note": ("the full-year guidance suspended ('" + quote(p20, "Suspended Full Year Guidance Due to Uncertainty Related to the "
                    "COVID-19 Pandemic") + "'): no FY2020 field stands from this release until a later one states one")})
# the Q2 2020 release repeats the suspension in words (no new record; asserted)
quote(RL["Q2 2020"], "Honeywell previously announced that it has suspended providing full financial guidance until the economic impact of "
                     "COVID-19 stabilizes.")
table_guide("HN92", "Q3 2020 release", 2020, b_quote(
    "Adjusted EPS and adjusted EPS V% guidance exclude 4Q19 pension mark-to-market, adjustments to the charges taken in connection with "
    "the 4Q17 U.S. tax legislation charge, 2Q20 favorable resolution of a foreign tax matter related to the spin-off transactions, and the "
    "impact of a non-cash $350M pre-tax and after-tax charge"),
    fy_col_note="the table gives the fourth quarter and the full year: the full-year column ('" +
                quote(RL["Q3 2020"], "4Q Guidance | FY Guidance") + "'); the guidance reinstated ('" +
                quote(RL["Q3 2020"], "Reinstates Financial Guidance") + "')")
table_guide("HN93", "Q4 2020 release", 2021, b_quote(
    "For forward looking information, management cannot reliably predict or estimate, without unreasonable effort, the pension "
    "mark-to-market expense", lead="the company's range, which excludes any pension mark-to-market adjustment"))
table_guide("HN94", "Q1 2021 release", 2021, b_quote(
    "Adjusted EPS guidance excludes the $0.11 impact of the sale of the retail footwear business and any potential future one-time items "
    "that we cannot reliably predict or estimate such as pension mark-to-market"))
table_guide("HN95", "Q2 2021 release", 2021, b_quote(
    "Adjusted EPS guidance excludes the $0.11 impact of the sale of the retail footwear business, a non-cash charge associated with a "
    "further reduction in value of reimbursement receivables following Garrett's emergence from bankruptcy on April 30, 2021, and any "
    "potential future one-time items that we cannot reliably predict or estimate such as pension mark-to-market and changes in fair value "
    "for Garrett equity securities"))
table_guide("HN96", "Q3 2021 release", 2021, b_quote(
    "Adjusted EPS guidance excludes an expense related to UOP matters, gain on the sale of the retail footwear business, non-cash charges "
    "associated with a further reduction in value of reimbursement receivables following Garrett's emergence from bankruptcy on April 30, "
    "2021, and any potential future one-time items that we cannot reliably predict or estimate such as pension mark-to-market and changes "
    "in fair value for Garrett equity securities."))
GX = [(g["fy"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide")) for g in GD]
assert GX == [
    (2018, [7.75, 8.0], [41.8, 42.5], [19.3, 19.6]), (2018, [7.85, 8.05], [42.7, 43.5], [19.3, 19.6]),
    (2018, [8.05, 8.15], [43.1, 43.6], [19.4, 19.6]), (2018, [7.95, 8.0], [41.7, 41.8], [19.5, 19.6]),
    (2019, [7.8, 8.1], [36.0, 36.9], [20.7, 21.0]), (2019, [7.9, 8.15], [36.5, 37.2], [20.7, 21.0]),
    (2019, [7.95, 8.15], [36.7, 37.2], [20.7, 21.0]), (2019, [8.1, 8.15], [36.7, 36.9], [20.9, 21.0]),
    (2020, [8.6, 9.0], [36.7, 37.8], [21.3, 21.6]), (2020, None, None, None), (2020, [7.0, 7.05], [31.9, 32.2], [20.4, 20.5]),
    (2021, [7.6, 8.0], [33.4, 34.4], [20.7, 21.1]), (2021, [7.75, 8.0], [34.0, 34.8], [20.7, 21.1]),
    (2021, [7.95, 8.1], [34.6, 35.2], [20.8, 21.1]), (2021, [8.0, 8.1], [34.2, 34.6], [20.9, 21.1])], GX

# ── the Garrett and Resideo spin-offs: distributions (Yahoo books them as 1011:1000 and 1032:1000 splits on 2018-10-01 and 2018-10-29) ──
DS = []
for sid, acc, ex, eff, ratio, name, q1, q2, q3 in (
        ("HN98", "0000930413-18-002815", "EX-99.2*.rows.txt", "2018-10-01", (1011, 1000), "Garrett Motion",
         "Honeywell (NYSE: HON) today announced that its Board of Directors has declared a pro rata dividend of Garrett Motion Inc. common "
         "stock to be made effective at 12:01 a.m. EDT on October 1, 2018, to Honeywell’s shareowners of record as of 5:00 p.m. EDT on "
         "September 18, 2018, the record date.",
         "Each Honeywell shareowner of record will receive a distribution of one share of Garrett Motion Inc. common stock for every 10 "
         "shares of common stock, par value $1.00 per share, of Honeywell, that it holds on the record date.",
         "On Monday, October 1 Garrett common stock will begin regular-way trading on the NYSE under the symbol, “GTX.”"),
        ("HN99", "0001193125-18-290912", "EX-99.2*.rows.txt", "2018-10-29", (1032, 1000), "Resideo",
         "Honeywell (NYSE: HON) today announced that its Board of Directors has declared a pro rata dividend of Resideo Technologies, Inc. "
         "common stock, to be made effective at 12:01 a.m. EDT on October 29, 2018, to Honeywell’s shareowners of record as of 5:00 p.m. "
         "EDT on October 16, 2018, the record date.",
         "Each Honeywell shareowner of record will receive a distribution of one share of Resideo common stock for every six shares of "
         "common stock, par value $1.00 per share, of Honeywell that it holds on the record date.",
         "On Monday, October 29, Resideo common stock will begin regular-way trading on the NYSE under the symbol, “REZI.”")):
    src(sid, acc, f"Honeywell 8-K (Item 8.01): spin-off dividend of {name} shares declared (exhibit 99.2)",
        f"the distribution of {name} shares to Honeywell shareowners, effective {eff}; regular-way trading from {eff}")
    pd = path(acc, ex)
    a1, a2, a3 = quote(pd, q1), quote(pd, q2), quote(pd, q3)
    assert YAHOO[eff] == ratio, (eff, YAHOO.get(eff))
    assert f["sources"][sid]["published"] < eff
    DS.append({"effective": eff, "yahoo_factor": round(ratio[0] / ratio[1], 4), "yahoo_ratio": list(ratio), "published": eff,
               "source": sid, "kind": "spin-off", "name": name,
               "note": (f"the spin-off of {name}: '{a1}' '{a2}' '{a3}' ({sid}); Yahoo books it as a {ratio[0]}:{ratio[1]} split on {eff}, "
                        "the first day the stock traded without it; it is not a split, so from that date its factor is undone for the days "
                        "before it and prices stay as traded (the AdvanSix, SO, CMCSA, SPGI and OKE 'distributions' rule; the window's "
                        "earlier days with the spun business); per-share facts are not restated, and the history keeps its results as "
                        "published (the releases and 10-Ks include it through the spin-off date; no filing presents it as discontinued "
                        "operations)")})
quote(path(K19, "10-K__*.rows.txt"), "We included the results of operations for Garrett and Resideo in our Consolidated Statement of "
                                     "Operations through the effective dates of the respective spin-offs.")

# ── the listing: NYSE to Nasdaq on 2021-05-11 (the 8-K of 2021-04-30, Items 3.01 and 7.01; the PEP and SCHW 'listings' encoding) ──
NQ = "0000773840-21-000036"
src("HN100", NQ, "Honeywell 8-K (Items 3.01, 7.01): transfer of the stock exchange listing to Nasdaq",
    "the common stock's listing moves from the NYSE to the Nasdaq Stock Market, trading on Nasdaq from May 11, 2021, symbol HON")
pnq = path(NQ, "8-K__*.rows.txt")
LST = {"symbol": "HON", "exchange": "Nasdaq", "published": f["sources"]["HN100"]["published"], "effective": "2021-05-11",
       "source": "HN100",
       "note": ("Honeywell (NASDAQ: HON) from 2021-05-11: '" + quote(pnq, "The Company expects that listing and trading of its Common Stock "
                "and Notes on the NYSE will end at market close on or about May 10, 2021, and that trading will begin on Nasdaq at market "
                "open on or about May 11, 2021.") + "' (the 8-K of 2021-04-30)")}
quote(RL["Q2 2021"], "Honeywell (NASDAQ: HON) today announced")     # the first release after the move names the new listing (asserted)
assert LST["published"] < LST["effective"]

# ── dividends: each quarterly rate from the first filing that states it in numbers: the Q3 10-Qs' sentence on the fourth-quarter
# increase (2018-2020), else the Q1 10-Qs' statement of operations ──
DV = []
for sid, acc, quarter, qv, how in (
        ("HN101", "0000930413-18-001371", "Q1 2018", 0.745, "stmt"),
        ("HN102", "0000930413-18-003111", "Q3 2018", 0.82, "The Company increased the quarterly dividend rate by 10% to $.82 per share of "
                                                           "common stock effective with the fourth quarter 2018 dividend."),
        ("HN103", "0000773840-19-000026", "Q3 2019", 0.90, "The Company increased the quarterly dividend rate by 10% to $.90 per share of "
                                                           "common stock effective with the fourth quarter 2019 dividend."),
        ("HN104", "0000773840-20-000048", "Q3 2020", 0.93, "The Company increased the quarterly dividend rate by 3% to $0.93 per share of "
                                                           "common stock effective with the fourth quarter 2020 dividend.")):
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} 10-Q",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"the quarterly dividend rate, ${qv:g} a share"}
    p10q = path(acc, "10-Q__*.rows.txt")
    if how == "stmt":
        v_, t = row(p10q, r"Cash dividends per share of common stock", RST)
        assert v_[0] == qv, (quarter, v_)
        note = f"${qv:g} a quarter, ${qv * 4:g} a year: '{t}' (the {quarter} 10-Q's statement of operations, {day})"
    else:
        note = f"${qv:g} a quarter, ${qv * 4:g} a year: '{quote(p10q, how)}' (the {quarter} 10-Q, {day}, the first filing that states it)"
    DV.append({"published": day, "quarterly": qv, "source": sid, "note": note})
# the later Q1 10-Qs' statements agree with the rates above (no new rate): 2019 $0.82, 2020 $0.90, 2021 $0.93
for acc, qv in (("0001628280-19-004415", 0.82), ("0000773840-20-000025", 0.90), ("0000773840-21-000032", 0.93)):
    assert row(path(acc, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock", RST)[0][0] == qv, acc

# ── assemble: the 2008-2017 facts unchanged, the new ones appended ──
for k in ("prints", "guides", "dividends", "history_vintages", "distributions"):
    assert all(x["published"] <= "2017-12-31" for x in old[k])
assert len(old["distributions"]) == 1 and len(old["listings"]) == 1
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + GD
f["dividends"] = old["dividends"] + DV
f["distributions"] = old["distributions"] + DS
f["listings"] = old["listings"] + [LST]
f["_doc"] = old["_doc"].replace("gen_hon_1013.py (2010-2013) and gen_hon_1417.py (2014-2017)",
                                "gen_hon_1013.py (2010-2013), gen_hon_1417.py (2014-2017) and gen_hon_1821.py (2018-2021)")
assert "gen_hon_1821.py" in f["_doc"]
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
for k in old:
    if k not in ("sources", "prints", "guides", "dividends", "history_vintages", "_doc", "distributions", "listings"):
        assert f[k] == old[k], k
for k, s in old["sources"].items():
    assert f["sources"][k] == s, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "HON.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hon_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(GD)} guides, +{len(DV)} dividends, +{len(DS)} distributions, +1 listing; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-40:], p["sales_pct"], p["aero_pct"], p["acs_pct"], p["segm_bp"], p["ptm_bp"],
          p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["kind"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"],
          v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["groups"])
for g in GD:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide"), g.get("withdrawn"))
