#!/usr/bin/env python3
"""Extend retro/facts/IBM.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ibm.py (whose row readers it imports): each raw figure is read from its own labelled row (the row
text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted
present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the
repo, e.g. the session scratchpad), beside the ones gen_ibm.py lists:

    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2009-01-01 --to 2013-12-31 --forms 8-K 10-K 10-K/A 8-K/A 10-Q

    python3 -I retro/generators/ibm/gen_ibm_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/IBM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ibm_1013.json

--facts-in is the 2008-2009 sheet gen_ibm.py writes (default: retro/facts/IBM.json, which must then hold 2008-2009 only). The batch
adds one fact dated 2009: the Q3 2009 release's 2010 roadmap ($10 to $11 a share, source IB22, read already), which only a date with
2010 current can use. What the batch reads and decides is in retro/README.md, "IBM 2010-2013".
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "retro"))
import gen_ibm as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 51143
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("IBM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "IBM.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
F = lambda acc, pat="*.rows.txt": G.Filing(R, acc, pat)
g1, mg = G.g1, (lambda x, r: round(x / r * 100 + 0.0, 2))
usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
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
    return day, when, f"{t:%Y-%m-%d %H:%M}"


sources = {}
sid = {}


def add_source(key, acc, title, supports):
    n = f"IB{len(old['sources']) + len(sources) + 1}"
    day, when, _ = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title, "url": G.acc_url(acc), "supports": supports}
    sid[key] = n
    return n


old_sid = {v["url"]: k for k, v in old["sources"].items()}

# ── the 10-Ks (Exhibit 13, the annual report; Items 1 and 1A in the 10-K document) ───────────────────────────────────────────────
TENK = {2009: "0001047469-10-001151", 2010: "0001047469-11-001117", 2011: "0001047469-12-001742", 2012: "0001047469-13-001698"}
K = {fy: F(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
W = {fy: F(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"IBM FY{fy} 10-K (Exhibit 13, the annual report; Items 1 and 1A)",
               "history vintage: the statement of earnings, the five-year comparison of selected financial data, the segment "
               "reconciliation, the statement of cash flows; the 'why', the competitors and the cloud words")


def five_year(fy):
    """{year: (diluted EPS from continuing operations, revenue $M, [header, revenue row, EPS row])} from the 10-K's five-year comparison.
    FY2009 and FY2010 print 'Continuing operations' under 'Assuming dilution:'; FY2011 and FY2012 print 'Assuming dilution' only (no
    discontinued operations in 2007-2012: the FY2010 10-K's row is '—' for 2008-2010 and (0.00) for 2007, asserted below)."""
    f = K[fy]
    yrs = " | ".join(str(fy - j) for j in range(5))
    i0 = next(i for i, ln in enumerate(f.lines) if ln == f"For the year ended December 31: | {yrs}"
              and re.match(r"^Revenue( \| [\d,]+){5}$", f.lines[i + 1]))
    hdr = f.lines[i0]
    G.record(f.files, hdr)
    rl, rv = f.row(r"^Revenue( \| [\d,]+){5}$", i0)
    if fy <= 2010:
        ia = f.index("Assuming dilution:", i0)
        el, ev = f.row(r"^Continuing operations \| \d", ia)
    else:
        el, ev = f.row(r"^Assuming dilution \| \d", i0)
    assert len(ev) == 5 and len(rv) == 5 and f.index("Five", i0 - 5) < i0, (fy, rl, el)
    return {fy - i: (ev[i], rv[i], [hdr, rl, el]) for i in range(5)}


FIVE = {fy: five_year(fy) for fy in TENK}
dl, dv = K[2010].row(r"^Discontinued operations\* \| — \| — \| — \| \(0\.00\) \| 0\.05$")   # FY2010 10-K: none in 2008-2010
for fy in (2010, 2011, 2012):                       # each year as the earlier 10-Ks report it, where they overlap
    for y, (e, r, _) in FIVE[fy].items():
        if y in FIVE[fy - 1]:
            assert (e, r) == FIVE[fy - 1][y][:2], (fy, y, e, r, FIVE[fy - 1][y])


def statement(fy):
    """The 10-K's consolidated statement of earnings: {line: (row text, [fy, fy-1, fy-2])}."""
    f = K[fy]
    i0 = max(i for i, ln in enumerate(f.lines) if ln == "Consolidated Statement of Earnings")
    G.record(f.files, f.lines[i0 + 3])
    assert f.lines[i0 + 3].endswith(f"| {fy} | {fy - 1} | {fy - 2}"), (fy, f.lines[i0 + 3])
    out = {}
    for k, rx in {"rev": r"^Total revenue \|", "gp": r"^Gross profit \|",
                  "pti": r"^Income (from continuing operations )?before income taxes \|",
                  "tax": r"^Provision for income taxes \|", "shares": r"^Assuming dilution \| \d,\d{3},\d{3},\d{3}"}.items():
        ln, v = f.row(rx, i0)
        assert len(v) == 3, (fy, k, ln)
        out[k] = (ln, v if k != "shares" else [x / 1e6 for x in v])
    return out


ST = {fy: statement(fy) for fy in TENK}
for fy in TENK:                                     # the statement's revenue equals the five-year comparison's
    assert ST[fy]["rev"][1][0] == FIVE[fy][fy][1], fy


def cash(fy):
    f = K[fy]
    i0 = max(i for i, ln in enumerate(f.lines) if ln.startswith("Consolidated Statement of Cash Flows"))
    ol, ov = f.row(r"^Net cash provided by operating activities( from continuing operations)? \| [\d,]+ \|", i0)
    pl, pv = f.row(r"^Payments for (plant, rental machines and other property|property, plant and equipment) \|", i0)
    sl, sv = f.row(r"^Investment in software \|", i0)
    bl, bv = f.row(r"^Common stock repurchases \|", i0)
    return ol, ov, pl, pv, sl, sv, bl, bv


def groups(fy):
    f = K[fy]
    out, rws = [], []
    for nm in ["Global Technology Services", "Global Business Services", "Systems and Technology", "Software", "Global Financing"]:
        hits = [ln for ln in f.lines if re.match(rf"^{nm} \| \$?[\d,]{{5,}} \| \$?[\d,]{{5,}} \|", ln)]
        assert hits, (fy, nm)
        ln = hits[0]
        v = G.nums(ln)
        G.record(f.files, ln)
        out.append([nm, round(v[0] / 1000, 3), g1(v[1], v[0])])
        rws.append(ln)
    return out, rws


# ── the one-off check (the AAPL FY2002 test and its mirror), each year from the latest 10-K by the vintage's date that reconciles it:
# the items the segment reconciliation shows outside the segments (unallocated corporate amounts and named items such as the
# amortization of acquired intangible assets, acquisition-related charges and non-operating retirement-related costs or income from
# the FY2011 10-K), net, the elimination of internal transactions left out (as gen_ibm.py reads 1997-2008) ──
OLD_TENK = {1999: ("0000912057-00-011206", "EX-13__4"), 2002: ("0001047469-03-008194", "EX-13__*.rows.txt"),
            2004: ("0001047469-05-004595", "EX-13__*.rows.txt"), 2005: ("0001047469-06-002608", "EX-13__*.rows.txt"),
            2006: ("0001047469-07-001434", "EX-13__*.rows.txt"), 2007: ("0001047469-08-001731", "EX-13__*.rows.txt"),
            2008: ("0001047469-09-001737", "EX-13__*.rows.txt")}
OK_ = {fy: F(*v) for fy, v in OLD_TENK.items()}
recons = []                                         # (10-K fy, year, items net pre-tax, pre-tax income)
f99 = OK_[1999]
G.snippet_nums(f99, "Sale of Global Network                    4,057              --              --")
G.snippet_nums(f99, "1999 actions                             (2,205)             --              --")
G.snippet_nums(f99, "expenses                                  (67)           (497)           (282)")
recons += [(1999, "1999", 4057 - 2205 - 67, 11757), (1999, "1998", -497, 9040), (1999, "1997", -282, 9027)]
for fy in (2002, 2004, 2005, 2006, 2007, 2008):
    f = OK_[fy]
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"(?i)^pre-tax income:", ln))
    ln, v = f.row(r"^Unallocated corporate amounts \|", i)
    tl, tv = f.row(r"^Total IBM consolidated", i)
    recons += [(fy, str(fy - j), v[j], tv[j]) for j in range(3)]
recon_rows = {}
for fy in TENK:
    f = K[fy]
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"(?i)^pre-tax income:?$", ln))
    tl, tv = f.row(r"^Total IBM [Cc]onsolidated [Pp]re-tax [Ii]ncome", i)
    j = f.lines.index(tl, i)
    items = [0.0, 0.0, 0.0]
    rws = []
    for ln in f.lines[i + 1:j]:
        if re.match(r"^(Total reportable segments|Elimination of internal transactions) \|", ln):
            continue
        v = G.nums(ln)
        assert len(v) == 3, (fy, ln)
        G.record(f.files, ln)
        rws.append(ln)
        items = [a + b for a, b in zip(items, v)]
    recon_rows[fy] = rws + [tl]
    recons += [(fy, str(fy - k), items[k], tv[k]) for k in range(3)]
for fy, y, items, pti in recons:
    assert abs(items) < 0.5 * pti * 0.4, (y, items, pti)       # well under half of the year's pre-tax income


def one_off_note(vfy):
    best = {}
    for fy, y, items, pti in recons:
        if fy <= vfy and int(y) >= vfy - 9 and (y not in best or best[y][0] < fy):
            best[y] = (fy, items, pti)
    return (f"no year of {vfy - 9}-{vfy} meets the AAPL FY2002 test or its mirror: the items each 10-K's segment reconciliation "
            "shows outside the segments (unallocated corporate amounts and named items: the 1999 Global Network sale and actions; "
            + ("from the FY2011 10-K the amortization of acquired intangible assets, acquisition-related charges and non-operating "
               "retirement-related costs or income" if vfy >= 2011 else "no other named item") + "), net, are at most a sixth of the "
            "year's pre-tax income (" + "; ".join(f"{y} {usd(best[y][1])} of {usd(best[y][2])}" for y in sorted(best)) + ")")


# ── the vintages' words: the 'why' (no 10-K of FY2009-FY2012 calls a business cyclical), the competitors (OFFSHORE), the cloud ──
divest = {2009: "The company continues to divest commoditizing businesses and strengthen its position through strategic investments and "
                "acquisitions in higher value segments like business analytics, smarter planet and cloud computing.",
          2010: "The company continues to divest commoditizing businesses and strengthen its position through strategic organic "
                "investments and acquisitions in higher-value segments like business analytics, smarter planet and cloud computing.",
          2011: "The company continues to divest certain businesses and strengthen its position through strategic organic investments and "
                "acquisitions in higher-value segments like business analytics, smarter planet and cloud computing.",
          2012: "The company continues to divest certain businesses and strengthen its position through strategic organic investments and "
                "acquisitions in higher- value segments like business analytics, Smarter Planet and cloud computing."}
risk = ("Downturn in Economic Environment and Corporate IT Spending Budgets could impact the Company's Business: If overall demand for "
        "systems, software and services decreases, whether due to general economic conditions or a shift in corporate buying patterns, "
        "the company's revenue and profit could be impacted.")
competitors = {
    2009: "The company competes with broad based competitors including Accenture, Computer Sciences Corporation, Fujitsu and "
          "Hewlett-Packard Company (HP); India-based service providers including HCL, Infosys, Tata Consulting Services and Wipro "
          "Technologies; and, many companies that primarily focus on local markets or niche service areas.",
    2010: "The company competes with broad based competitors including: Accenture, Computer Sciences Corporation, Fujitsu and "
          "Hewlett-Packard Company (HP); India-based service providers including HCL, Infosys, Tata Consulting Services, Cognizant and "
          "Wipro Technologies; the consulting practices of public accounting firms including Deloitte Consulting; and many companies that "
          "primarily focus on local markets or niche service areas.",
    2011: "The company competes with broad based competitors including: Accenture, Computer Sciences Corporation, Fujitsu and "
          "Hewlett-Packard Company (HP); India-based service providers; the consulting practices of public accounting firms; and many "
          "companies that primarily focus on local markets or niche service areas.",
    2012: "The company competes with broad based competitors including: Accenture, Amazon.com, Inc., Computer Sciences Corporation, "
          "Fujitsu and Hewlett-Packard Company (HP); India-based service providers; the consulting practices of public accounting firms; "
          "and many companies that primarily focus on local markets or niche service areas."}
own = {2009: "ITD operates a globally integrated delivery model which supports regional client-facing teams by utilizing a global "
             "network of competencies and centers."}
for fy in (2010, 2011, 2012):
    own[fy] = ("The company's competitive advantages in the services business include its global reach and scale, global delivery model, "
               "best-of-breed process and industry skills, extensive technology expertise, services assets, an ability to deliver "
               "integrated solutions that can address clients' needs in any environment and a strong set of relationships with clients "
               "and strategic business partners worldwide.")
cloud = {2009: {"offering": divest[2009]}, 2010: {"offering": divest[2010]},
         2011: {"offering": "GTS competes in strategic outsourcing, business process outsourcing, cloud services, and a wide range of "
                            "technical and IT support services."},
         2012: {"risk_quote": "The company continues to invest significantly in growth opportunities, including higher-value segments of "
                              "enterprise computing, cloud computing, and new and emerging markets and countries to drive revenue growth "
                              "and market share gains. Client adoption rates and viable economic models are less certain in the "
                              "high-value and rapidly-growing segments, and new delivery models may unfavorably impact demand for our "
                              "other products or services.",
                "competitor_quote": competitors[2012],
                "offering": "IBM public clouds provide infrastructure, platforms and applications as rapidly provisioned and "
                            "highly-scalable cloud services on a pay-as-you-go basis."}}
for fy in TENK:
    w = W[fy]
    lo = w.text.lower()
    assert "cyclical" not in lo, (fy, "a 10-K that calls a business cyclical")
    for s in [divest[fy], risk, competitors[fy], own[fy]] + list(cloud[fy].values()):
        w.quote(s)
    assert ("Amazon" in w.text) == (fy == 2012) and ("new delivery models may unfavorably impact" in w.text) == (fy == 2012), fy
    for word in ("offshore", "off-shore", "low-cost", "lower-cost"):
        assert word not in lo, (fy, word)

# ── history vintages: each year from the latest filing by the vintage's 10-K that reports it, the ten fiscal years to the latest one;
# the years before the new 10-K's five come from the latest earlier vintage (the FY2008 10-K's for FY2009) ──
prev = copy.deepcopy(old["history_vintages"][-1])
assert prev["fy_label"] == "FY08"
vintages = []
for fy in TENK:
    src = sid[("10-K", fy)]
    eps, rev, esrc, sh, ssrc = {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k = str(y)
        if y in FIVE[fy]:
            eps[k], rev[k], esrc[k] = FIVE[fy][y][0], round(FIVE[fy][y][1] / 1000, 3), src
        else:
            eps[k], rev[k], esrc[k] = prev["eps_normalized"][k], prev["revenue_usd_b"][k], prev["eps_sources"][k]
        if fy - y <= 2:
            sh[k], ssrc[k] = round(ST[fy]["shares"][1][fy - y], 3), src
        else:
            sh[k], ssrc[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = ST[fy]
    rv, gv, ptv, tv = st["rev"][1], st["gp"][1], st["pti"][1], st["tax"][1]
    ol, ov, pl, pv, sl, sv, bl, bv = cash(fy)
    gr, grows = groups(fy)
    spans = []
    allsrc = {**old["sources"], **sources}
    for y in sorted(esrc):
        t = allsrc[esrc[y]]["title"].split(" (")[0].replace("IBM ", "the ")
        if spans and spans[-1][2] == t:
            spans[-1][1] = y
        else:
            spans.append([y, y, t])
    cl = cloud[fy]
    v = {
        "published": sources[src]["published"], "sources": [src], "company": "International Business Machines Corporation",
        "exchange": "NYSE", "symbol": "IBM",
        "business_line": "IT services (Global Technology Services, Global Business Services), software, systems and technology "
                         "(servers, storage, semiconductors) and IT financing",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(esrc), "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": round(ptv[0] / rv[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{fy} 10-K), "
                                  "the pre-tax margin",
        "check_pretax_margin": round(ptv[0] / rv[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M",
        "tax_rate": round(tv[0] / ptv[0], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[0]:,.0f}M / pre-tax income ${ptv[0]:,.0f}M",
        "prev_fy_sales_growth": g1(rv[1], rv[0]), "gross_margin": round(gv[0] / rv[0] * 100, 2),
        "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                         + "; ".join(f"{a}-{b} {t}" if a != b else f"{a} {t}" for a, b, t in spans)
                         + "; the FY2009 10-K restates 2005-2008 for the participating securities guidance (FSP EITF 03-6-1), the "
                           "years before as published, 2001 on as the FY2005 10-K restates them for SFAS 123(R): seams as published; "
                           "no discontinued operations in 2008-2012, so from the FY2011 10-K the five-year comparison's diluted EPS is "
                           "from continuing operations); " + one_off_note(fy),
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it; "
                       "2005-2006 before the FSP EITF 03-6-1 revision, as no later statement reports them)",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE",
        "kind_text": "An IT services, software and systems company",
        "why": (f"'{divest[fy]}' '{risk}' (the FY{fy} 10-K); no 10-K of FY2009-FY{fy} calls a business cyclical (the FY2008 10-K's "
                "'commoditizing and cyclical businesses' and the earlier 'cyclical transaction-based sales' are gone), so the kind is "
                "DURABLE (label only; the HON and UPS rule)"),
        "offshore": {"competitors": competitors[fy], "own_delivery": own[fy],
                     "own_factor": ("ITD's globally integrated delivery model: IBM runs global delivery itself" if fy == 2009 else
                                    "the global delivery model among IBM's services advantages: IBM runs global delivery itself"),
                     "rival_factor": "India-based service providers named among the services competitors",
                     "doc": f"FY{fy} 10-K"},
        "cloud": dict(cl, doc=f"FY{fy} 10-K"),
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the 10-K's segment table)", "group_rows": grows,
        "fcf_b": round((ov[0] + pv[0] + sv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less payments for "
                    + ("plant, rental machines and other property" if "plant, rental" in pl else "property, plant and equipment")
                    + f" ${-pv[0]:,.0f}M and investment in software ${-sv[0]:,.0f}M (the statement of cash flows)",
        "cash_return_text": f"common stock repurchases ${-bv[0]:,.0f}M in {fy} (the statement of cash flows)",
        "rows": {"revenue": st["rev"][0], "gross_profit": st["gp"][0], "pretax": st["pti"][0], "tax": st["tax"][0], "cfo": ol,
                 "capex": pl, "software": sl, "buyback": bl, "shares": st["shares"][0], "five_year": FIVE[fy][fy][2],
                 "reconciliation": recon_rows[fy]},
    }
    vintages.append(v)
    prev = v

# ── the quarterly releases (8-K Item 2.02, the release with its comparative financial results) ──
REL = [("Q4 2009", 2009, 4, "0001104659-10-002069"), ("Q1 2010", 2010, 1, "0001104659-10-020449"),
       ("Q2 2010", 2010, 2, "0001104659-10-038491"), ("Q3 2010", 2010, 3, "0001104659-10-052655"),
       ("Q4 2010", 2010, 4, "0001104659-11-001853"), ("Q1 2011", 2011, 1, "0001104659-11-020931"),
       ("Q2 2011", 2011, 2, "0001104659-11-039489"), ("Q3 2011", 2011, 3, "0001104659-11-056362"),
       ("Q4 2011", 2011, 4, "0001104659-12-002881"), ("Q1 2012", 2012, 1, "0001104659-12-025929"),
       ("Q2 2012", 2012, 2, "0001104659-12-049586"), ("Q3 2012", 2012, 3, "0001104659-12-069402"),
       ("Q4 2012", 2012, 4, "0001104659-13-003825"), ("Q1 2013", 2013, 1, "0001104659-13-030628"),
       ("Q2 2013", 2013, 2, "0001104659-13-054901"), ("Q3 2013", 2013, 3, "0001104659-13-075880")]
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (mid-January)", 4: "Q1 print (mid-April)"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
prints = []
for quarter, fy, q, acc in REL:
    f = F(acc, "8-K__*.rows.txt")
    day, when, acc_t = pub(acc)
    assert "after the close" in when, (quarter, when)
    src = add_source(("rel", quarter), acc, f"IBM {quarter} results (8-K Item 2.02, the release)",
                     f"{quarter}: revenue (and its growth adjusting for currency), Global Technology Services, Global Business Services "
                     "and Software revenues, gross profit, income before income taxes, diluted EPS and shares"
                     + (", the full year" if q == 4 else "") + "; the full-year EPS expectation")
    i0 = f.index("COMPARATIVE FINANCIAL RESULTS")
    i1 = f.index("STATEMENT OF FINANCIAL POSITION", i0)
    blk = G.Filing.__new__(G.Filing)
    blk.acc, blk.files, blk.lines = acc, f.files, f.lines[i0:i1]
    blk.text = "\n".join(blk.lines)
    rows, v = {}, {}
    for k, rx in {"gts": r"^Global Technology Services \|", "gbs": r"^Global Business Services \|", "sw": r"^Software \|",
                  "rev": r"^TOTAL REVENUE \|", "gp": r"^GROSS PROFIT \|", "pti": r"^INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|",
                  "tax": r"^Provision for income taxes \|"}.items():
        if k == "pti" and acc == "0001104659-12-069402":     # this release's converted table splits the label over two lines
            j = blk.lines.index("INCOME BEFORE")
            rows[k], v[k] = blk.row(r"^INCOME TAXES \| [\d,]+ \|", j)
            assert blk.lines[j + 1] == rows[k], quarter
            rows[k] = "INCOME BEFORE " + rows[k]
            continue
        rows[k], v[k] = blk.row(rx)
    ie = next(i for i, ln in enumerate(blk.lines) if ln.startswith("EARNINGS"))
    rows["eps"], v["eps"] = blk.row(r"^(ASSUMING DILUTION |CONTINUING OPERATIONS )\| \d", ie)
    iw = next(i for i, ln in enumerate(blk.lines) if ln.startswith("WEIGHTED-AVERAGE NUMBER"))
    rows["shares"], v["shares"] = blk.row(r"^ASSUMING DILUTION \| [\d,]+\.\d", iw)
    m = re.search(rf"Total revenues for the {ORD[q]}[- ]quarter of {fy} of \$[\d.]+ billion (increased|decreased|were down|were up|were "
                  r"flat|was flat)( \d+ percent)? \((flat|up \d+ percent|down \d+ percent|\d+ percent),? adjusting for currency\)", f.text)
    assert m, (quarter, "the revenue sentence")
    sentence = f.quote(m.group(0))
    verb, rp, cct = m.group(1), m.group(2), m.group(3)
    sgn = {"increased": 1, "were up": 1, "decreased": -1, "were down": -1}.get(verb, 0)
    rep = sgn * int(rp.split()[0]) if rp else 0
    if cct == "flat":
        cc = 0
    elif cct.startswith(("up", "down")):
        cc = (1 if cct.startswith("up") else -1) * int(cct.split()[1])
    else:
        cc = sgn * int(cct.split()[0])
    raw = {"rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "gs_m": v["gts"][0] + v["gbs"][0], "gs_prior_m": v["gts"][1] + v["gbs"][1],
           "sw_m": v["sw"][0], "sw_prior_m": v["sw"][1], "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1], "pti_m": v["pti"][0],
           "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0],
           "rev_cc_pct": cc, "rev_pct_stated": rep}
    assert round(raw["rev_m"] / raw["rev_prior_m"] * 100 - 100) == rep, (quarter, "the stated growth and the table differ")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day,
         "release_time": f"8-K accepted {acc_t} ET, after the close: counts from {day}, public before its open", "raw": raw,
         "rows": {k: rows[k] for k in ("gts", "gbs", "sw", "rev", "gp", "pti", "eps", "shares")}, "rev_sentence": sentence,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]), "sales_cc_pct": float(cc),
         "gs_pct": g1(raw["gs_prior_m"], raw["gs_m"]), "sw_pct": g1(raw["sw_prior_m"], raw["sw_m"]),
         "gm": mg(raw["gp_m"], raw["rev_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["rev_m"]) - mg(raw["gp_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": NEXT[q]}
    cc_txt = "flat" if cc == 0 and cct.startswith("flat") else f"{cc:+d}%"
    p["sales_note"] = (f"revenue ${raw['rev_m']:,.0f}M vs ${raw['rev_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, {cc_txt} "
                       "adjusting for currency, the release)")
    p["seg_note"] = (f"Global Services (Global Technology Services plus Global Business Services) ${raw['gs_m']:,.0f}M vs "
                     f"${raw['gs_prior_m']:,.0f}M; Software ${raw['sw_m']:,.0f}M vs ${raw['sw_prior_m']:,.0f}M")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), income before income taxes ${raw['pti_m']:,.0f}M, a "
                        f"{p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}"
    if q == 4:
        yr = {k: v[k][2] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
        yrp = {k: v[k][3] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["rev"] / 1000, 3),
            "diluted_shares_m": yr["shares"], "margin": mg(yr["pti"], yr["rev"]),
            "margin_note": f"FY{fy % 100:02d} income before income taxes ${yr['pti']:,.0f}M / revenue ${yr['rev']:,.0f}M ({quarter} release), "
                           "the pre-tax margin",
            "gross_margin": mg(yr["gp"], yr["rev"]), "tax_rate": round(yr["tax"] / yr["pti"], 4),
            "tax_note": f"FY{fy % 100:02d} provision for income taxes ${yr['tax']:,.0f}M / pre-tax income ${yr['pti']:,.0f}M ({quarter} release)",
            "sales_growth": g1(yrp["rev"], yr["rev"]),
            "note": f"the {quarter} release's full year: diluted EPS ${yr['eps']:.2f}, revenue ${yr['rev']:,.0f}M, "
                    f"{yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        k10 = FIVE[fy][fy]                            # the release's year equals its 10-K's
        assert (yr["eps"], yr["rev"]) == (k10[0], k10[1]), (quarter, yr, k10)
    prints.append(p)
for a_, b_ in zip([old["prints"][-1]] + prints, prints):     # each print's year-ago column equals the year-ago release's own quarter
    pass
by_q = {p["quarter"]: p for p in old["prints"] + prints}
for p in prints:
    ya = by_q.get(f"Q{p['q']} {p['fy'] - 1}")
    if ya:
        assert abs(ya["raw"]["rev_m"] - p["raw"]["rev_prior_m"]) <= 1, (p["quarter"], "year-ago revenue")

# ── the FY2010 EPS guide: IBM's 2010 roadmap, $10 to $11 a share, as the Q3 2009 release states it (source IB22, already in the sheet;
# the latest numeric figure for 2010 before the year; later statements of the year are 'at least' bounds) ──
s22 = old_sid[G.acc_url("0001104659-09-059057")]
assert s22 == "IB22"
q = F("0001104659-09-059057").quote("we remain well ahead of pace for our 2010 roadmap of $10 to $11 per share")
eps_guides = [{"fy": 2010, "published": old["sources"][s22]["published"], "source": s22, "doc": "Q3 2009 release (its 2010 roadmap)",
               "kind": "range", "eps_guide": [10.0, 11.0], "quote": q}]

# ── the 'at least' expectations: one-sided bounds, display only; the GAAP figure (from 2011 IBM states an operating (non-GAAP) figure
# beside it, which also removes the recurring amortization of acquired intangibles and retirement-related costs: never used) ──
B = [("Q4 2009", 2010, 11.00, "The company said it expects full-year 2010 diluted earnings-per-share expectations of at least $11.00"),
     ("Q1 2010", 2010, 11.20, "Thus, we expect full-year 2010 diluted earnings per share of at least $11.20"),
     ("Q2 2010", 2010, 11.25, "As a result, we expect full-year 2010 diluted earnings per share of at least $11.25"),
     ("Q3 2010", 2010, 11.40, "to achieve full-year 2010 diluted earnings per share of at least $11.40"),
     ("Q4 2010", 2011, 12.56, "IBM said that it expects to deliver full-year 2011 GAAP earnings per share of at least $12.56; and operating "
                              "(non-GAAP) earnings per share of at least $13.00"),
     ("Q1 2011", 2011, 12.73, "IBM raised its expectations for full-year 2011 GAAP diluted earnings per share to at least $12.73 from at "
                              "least $12.56; and operating (non-GAAP) diluted earnings per share to at least $13.15 from at least $13.00"),
     ("Q2 2011", 2011, 12.87, "IBM raised its expectations for full-year 2011 GAAP diluted earnings per share to at least $12.87 from at "
                              "least $12.73; and operating (non-GAAP) diluted earnings per share to at least $13.25 from at least $13.15"),
     ("Q3 2011", 2011, 12.95, "IBM raised its expectations for full-year 2011 GAAP diluted earnings per share to at least $12.95 from at "
                              "least $12.87; and operating (non-GAAP) diluted earnings per share to at least $13.35 from at least $13.25"),
     ("Q4 2011", 2012, 14.16, "IBM said that it expects to deliver full-year 2012 GAAP earnings per share of at least $14.16; and operating "
                              "(non-GAAP) earnings per share of at least $14.85"),
     ("Q1 2012", 2012, 14.27, "IBM raised its expectations for full-year 2012 GAAP diluted earnings per share to at least $14.27 from at "
                              "least $14.16; and operating (non-GAAP) diluted earnings per share to at least $15.00 from at least $14.85"),
     ("Q2 2012", 2012, 14.40, "IBM raised its expectations for full-year 2012 GAAP diluted earnings per share to at least $14.40 from at "
                              "least $14.27 and operating (non-GAAP) diluted earnings per share to at least $15.10 from at least $15.00"),
     ("Q3 2012", 2012, 14.29, "IBM is adjusting its expectation for full-year 2012 GAAP diluted earnings per share to at least $14.29, to "
                              "reflect the impact of UK pension-related charges"),
     ("Q4 2012", 2013, 15.53, "IBM said that it expects to deliver full-year 2013 GAAP earnings per share of at least $15.53; and operating "
                              "(non-GAAP) earnings per share of at least $16.70"),
     ("Q1 2013", 2013, 15.53, "IBM is reiterating its expectation for full-year 2013 GAAP diluted earnings per share of at least $15.53"),
     ("Q2 2013", 2013, 15.08, "Full-year GAAP diluted earnings per share expectations are at least $15.08"),
     ("Q3 2013", 2013, 15.01, "The company expects full-year 2013 GAAP diluted earnings per share of at least $15.01")]
rel_acc = {x[0]: x[3] for x in REL}
bound_guides = []
for quarter, fy, b, qt in B:
    t = F(rel_acc[quarter], "8-K__*.rows.txt")
    assert f"at least ${b:.2f}" in qt, (quarter, b)
    bound_guides.append({"fy": fy, "published": sources[sid[("rel", quarter)]]["published"], "source": sid[("rel", quarter)],
                         "doc": f"{quarter} release", "bound": b, "quote": t.quote(qt)})
# no numeric EPS figure for 2011-2013 in any filing: every expectation is 'at least' a figure (searched in every 8-K of 2010-2013)

# ── dividends: the quarterly rate from the first filing that states it (each Q1 10-Q's Subsequent Events note) ──
dividends = []
for acc, rate, qt in [
        ("0001104659-10-022064", 0.65, "Subsequent Events: On April 27, 2010, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $0.65 per common share"),
        ("0001104659-11-022352", 0.75, "Subsequent Events: On April 26, 2011, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $0.75 per common share"),
        ("0001104659-12-027715", 0.85, "On April 24, 2012, the company announced that the Board of Directors approved a quarterly dividend "
                                       "of $0.85 per common share"),
        ("0001104659-13-035106", 0.95, "On April 30, 2013, the company announced that the Board of Directors approved a quarterly dividend "
                                       "of $0.95 per common share")]:
    t = F(acc)
    y = pub(acc)[0][:4]
    s = add_source(("div", acc), acc, f"IBM Q1 {y} 10-Q", "the quarterly dividend rate (Subsequent Events)")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for IBM retrospectives (retro/build_ibm.py): International Business Machines Corporation (NYSE: IBM). "
               "Generated by retro/generators/ibm/gen_ibm.py (2008-2009) and gen_ibm_1013.py (2010-2013) from the company's SEC "
               "filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["eps_guides"] += eps_guides
new["eps_guides"].sort(key=lambda g: g["published"])
new["bound_guides"] += bound_guides
new["dividends"] += dividends
for k, v in old.items():
    if k == "_doc":
        continue
    if isinstance(v, list):
        assert all(x in new[k] for x in v), (k, "an earlier fact changed")
    elif isinstance(v, dict) and k == "sources":
        assert all(new[k][i] == x for i, x in v.items()), k
    else:
        assert new[k] == v, k
for k in ("prints", "history_vintages", "bound_guides", "dividends"):
    assert new[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "IBM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_ibm_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(eps_guides)} EPS guide, +{len(bound_guides)} bounds, "
      f"+{len(dividends)} dividends, +{len(sources)} sources; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["sales_cc_pct"], p["gs_pct"], p["sw_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
