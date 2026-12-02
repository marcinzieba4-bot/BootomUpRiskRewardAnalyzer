#!/usr/bin/env python3
"""Extend retro/facts/IBM.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ibm.py and gen_ibm_1013.py (whose row readers it imports): each raw figure is read from its own
labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read, besides the
FY2004-FY2012 10-Ks the one-off notes already read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-K 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2004-01-01 --to 2013-12-31 --forms 10-K
    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2014-04-29 --to 2014-04-29 --forms 10-Q    # and 2015-04-28, 2016-04-26,
                                                                                                    # 2017-04-25 (the Q1 10-Qs)

    python3 -I retro/generators/ibm/gen_ibm_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/IBM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ibm_1417.json

--facts-in is the 2008-2013 sheet gen_ibm_1013.py writes (default: retro/facts/IBM.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "IBM 2014-2017".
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
START, CUT = "2014-01-01", "2017-12-31"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("IBM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "IBM.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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


# ── the 10-Ks (Exhibit 13, the annual report; Items 1 and 1A in the 10-K document) ───────────────────────────────────────────────
TENK = {2013: "0001047469-14-001302", 2014: "0001047469-15-001106", 2015: "0001047469-16-010329", 2016: "0001047469-17-001061"}
K = {fy: F(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
W = {fy: F(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"IBM FY{fy} 10-K (Exhibit 13, the annual report; Items 1 and 1A)",
               "history vintage: the statement of earnings, the five-year comparison of selected financial data, the segment "
               "reconciliation, the statement of cash flows; the 'why', the competitors, the cloud words and the live themes' words")


def five_year(fy):
    """{year: (diluted EPS from continuing operations, revenue $M, [header, revenue row, EPS row])} from the 10-K's five-year comparison.
    FY2013 prints 'Assuming dilution' (no discontinued operations); from FY2014 'Continuing operations' under 'Assuming dilution:' (the
    Microelectronics business discontinued, 2010-2014 restated in the FY2014 10-K)."""
    f = K[fy]
    yrs = " | ".join(str(fy - j) for j in range(5))
    i0 = next(i for i, ln in enumerate(f.lines) if ln == f"For the year ended December 31: | {yrs}"
              and re.match(r"^Revenue( \| [\d,]+){5}$", f.lines[i + 1]))
    hdr = f.lines[i0]
    G.record(f.files, hdr)
    rl, rv = f.row(r"^Revenue( \| [\d,]+){5}$", i0)
    if fy == 2013:
        el, ev = f.row(r"^Assuming dilution \| \d", i0)
    else:
        ia = f.index("Assuming dilution:", i0)
        el, ev = f.row(r"^Continuing operations \| \d", ia)
    assert len(ev) == 5 and len(rv) == 5 and f.index("Five", i0 - 5) < i0, (fy, rl, el)
    return {fy - i: (ev[i], rv[i], [hdr, rl, el]) for i in range(5)}


FIVE = {fy: five_year(fy) for fy in TENK}
for fy in (2015, 2016):                             # each year as the earlier 10-K reports it, where they overlap (one basis from FY2014)
    for y, (e, r, _) in FIVE[fy].items():
        if y in FIVE[fy - 1]:
            assert (e, r) == FIVE[fy - 1][y][:2], (fy, y, e, r, FIVE[fy - 1][y])
for y in (2010, 2011, 2012, 2013):                  # the FY2014 10-K restates 2010-2013 from continuing operations: both differ
    assert FIVE[2014][y][0] != FIVE[2013][y][0] and FIVE[2014][y][1] < FIVE[2013][y][1], y


def statement(fy):
    """The 10-K's consolidated statement of earnings: {line: (row text, [fy, fy-1, fy-2])}."""
    f = K[fy]
    i0 = max(i for i, ln in enumerate(f.lines) if ln == "Consolidated Statement of Earnings")
    G.record(f.files, f.lines[i0 + 3])
    assert re.search(rf"\| {fy} \| {fy - 1}\*? \| {fy - 2}\*?$", f.lines[i0 + 3]), (fy, f.lines[i0 + 3])
    out = {}
    for k, rx in {"rev": r"^Total revenue \|", "gp": r"^Gross profit \|",
                  "pti": r"^Income (from continuing operations )?before income taxes \|",
                  "tax": r"^Provision for income taxes \|", "shares": r"^Assuming dilution \| [\d,]{11,}"}.items():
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


SEGS = {2013: ["Global Technology Services", "Global Business Services", "Systems and Technology", "Software", "Global Financing"],
        2014: ["Global Technology Services", "Global Business Services", "Systems and Technology", "Software", "Global Financing"],
        2015: ["Global Technology Services", "Global Business Services", "Systems Hardware", "Software", "Global Financing"],
        2016: ["Cognitive Solutions", "Global Business Services", "Technology Services & Cloud Platforms", "Systems", "Global Financing"]}


def groups(fy):
    f = K[fy]
    out, rws = [], []
    for nm in SEGS[fy]:
        hits = [ln for ln in f.lines if re.match(rf"^{re.escape(nm)} \| \$?[\d,]{{5,}} \| \$?[\d,]{{5,}} \|", ln)]
        assert hits, (fy, nm)
        ln = hits[0]
        v = G.nums(ln)
        G.record(f.files, ln)
        out.append([nm, round(v[0] / 1000, 3), g1(v[1], v[0])])
        rws.append(ln)
    return out, rws


# ── the one-off check (the AAPL FY2002 test and its mirror), each year from the latest 10-K by the vintage's date that reconciles it:
# the items the segment reconciliation shows outside the segments (unallocated corporate amounts, the amortization of acquired
# intangible assets, acquisition-related charges and non-operating retirement-related costs or income), net, the elimination of
# internal transactions left out (as gen_ibm.py and gen_ibm_1013.py read 1997-2012); from the FY2014 10-K continuing operations ──
OLD_TENK = {2004: "0001047469-05-004595", 2005: "0001047469-06-002608", 2006: "0001047469-07-001434", 2007: "0001047469-08-001731",
            2008: "0001047469-09-001737"}
MID_TENK = {2009: "0001047469-10-001151", 2010: "0001047469-11-001117", 2011: "0001047469-12-001742", 2012: "0001047469-13-001698"}
recons = []                                         # (10-K fy, year, items net pre-tax, pre-tax income)
for fy, acc in OLD_TENK.items():
    f = F(acc, "EX-13__*.rows.txt")
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"(?i)^pre-tax income:", ln))
    ln, v = f.row(r"^Unallocated corporate amounts \|", i)
    tl, tv = f.row(r"^Total IBM consolidated", i)
    recons += [(fy, str(fy - j), v[j], tv[j]) for j in range(3)]
recon_rows = {}
for fy, f in list({fy: F(acc, "EX-13__*.rows.txt") for fy, acc in MID_TENK.items()}.items()) + list(K.items()):
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"(?i)^pre-tax income( from continuing operations)?:?$", ln))
    tl, tv = f.row(r"^Total (IBM [Cc]onsolidated [Pp]re-tax [Ii]ncome[^|]*|income from continuing operations, before tax|pre-tax income from "
                   r"continuing operations) \|", i)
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
    if fy in TENK:
        assert abs(items) <= pti / 6, (y, items, pti)


def one_off_note(vfy):
    best = {}
    for fy, y, items, pti in recons:
        if fy <= vfy and int(y) >= vfy - 9 and (y not in best or best[y][0] < fy):
            best[y] = (fy, items, pti)
    assert all(abs(i) <= p / 6 for _, i, p in best.values()), vfy
    return (f"no year of {vfy - 9}-{vfy} meets the AAPL FY2002 test or its mirror: the items each 10-K's segment reconciliation "
            "shows outside the segments (unallocated corporate amounts, the amortization of acquired intangible assets, "
            "acquisition-related charges and non-operating retirement-related costs or income"
            + ("; from the FY2014 10-K on continuing operations" if vfy >= 2014 else "") + "), net, are at most a sixth of the "
            "year's pre-tax income (" + "; ".join(f"{y} {usd(best[y][1])} of {usd(best[y][2])}" for y in sorted(best)) + ")")


# ── the vintages' words: the 'why' (no 10-K of FY2013-FY2016 calls a business cyclical), the competitors (OFFSHORE), the cloud,
# and the themes live from 2015 (ECOMMERCE, STREAMING, ENERGY_TRANSITION), each read on the 10-K's own words ──
model = {2013: "The business model is resilient, adapting to the continuously changing market and economic environment. The company "
               "continues to divest certain businesses and strengthen its position through strategic organic investments and "
               "acquisitions in higher-value areas.",
         2014: "The business model is dynamic, adapting to the continuously changing market and economic environment. The company "
               "continues to divest certain businesses and strengthen its position through strategic organic investments and "
               "acquisitions in higher-value areas.",
         2015: "The business model is dynamic, adapting to the continuously changing industry and economic environment, including the "
               "company's transformation into cloud and as-a-service delivery models. The company continues to strengthen its position "
               "through strategic organic investments and acquisitions in higher-value areas while divesting certain businesses.",
         2016: "The business model is dynamic, adapting to the continuously changing industry and economic environment, including the "
               "company's transformation into cloud and as-a-Service delivery models. The company continues to strengthen its position "
               "through strategic organic investments and acquisitions in higher-value areas, strengthening its industry expertise and "
               "applying advanced analytics across virtually all its offerings."}
risk = {2013: "Downturn in Economic Environment and Client Spending Budgets could impact the Company's Business: If overall demand for "
              "systems, software and services decreases, whether due to general economic conditions or a shift in client buying "
              "patterns, the company's revenue and profit could be impacted."}
for fy in (2014, 2015, 2016):
    risk[fy] = ("Downturn in Economic Environment and Client Spending Budgets could impact the Company's Business: If overall demand for "
                "IBM's products and solutions decreases, whether due to general economic conditions or a shift in client buying "
                "patterns, the company's revenue and profit could be impacted.")
competitors = {
    2013: "The company competes with broad based competitors including: Accenture, Amazon.com, Inc., Computer Sciences Corporation, "
          "Fujitsu and Hewlett-Packard Company (HP); India-based service providers; the consulting practices of public accounting firms; "
          "and many companies that primarily focus on local markets or niche service areas.",
    2014: "The company competes with broad based competitors including: Accenture, Amazon.com, Inc. (Amazon), Computer Sciences "
          "Corporation, Fujitsu, Google Inc., Hewlett-Packard Company (HP) and Microsoft Corporation (Microsoft); India-based service "
          "providers; the consulting practices of public accounting firms; and many companies that primarily focus on local markets or "
          "niche service areas.",
    2015: "The company competes with broad based competitors including: Accenture, Alphabet Inc. (Google), Amazon.com, Inc. (Amazon), "
          "Computer Sciences Corporation, Fujitsu, Hewlett-Packard Enterprise (HPE) and Microsoft Corporation (Microsoft); India-based "
          "service providers; the consulting practices of public accounting firms; and many companies that primarily focus on local "
          "markets or niche service areas.",
    2016: "The company competes with broad based competitors including: Accenture, Capgemini, Computer Sciences Corporation, Fujitsu, "
          "Google, Hewlett-Packard (HPE) and Microsoft; India-based service providers; the consulting practices of public accounting "
          "firms; and many companies that primarily focus on local markets or niche service areas."}
cloud_competitors = dict(competitors)
cloud_competitors[2016] = ("The company competes with broad based competitors including: Accenture, Amazon, Computer Sciences "
                           "Corporation, Fujitsu, Google, HPE and Microsoft; India-based service providers; and many companies that "
                           "primarily focus on local markets or niche service areas.")
own = {fy: ("The company's competitive advantages in the services business include its global reach and scale, global delivery model, "
            "best-of-breed process and industry skills, extensive technology expertise, services assets, an ability to deliver integrated "
            "solutions that can address clients' needs in any environment and a strong set of relationships with clients and strategic "
            "business partners worldwide.") for fy in (2013, 2014, 2015)}
own[2016] = ("The company's competitive advantages in these businesses include its global reach and scale, global delivery model, "
             "best-of-breed process and industry skills, extensive technology expertise, services assets, an ability to deliver integrated "
             "solutions that can address clients' needs in any environment and with a strong set of relationships with clients and "
             "strategic business partners worldwide.")
delivery = {2013: "Client adoption rates and viable economic models are less certain in the high-value, highly competitive, and "
                  "rapidly-growing segments, and new delivery models may unfavorably impact demand for our other products or services."}
for fy in (2014, 2015, 2016):
    delivery[fy] = ("Client adoption rates and viable economic models are less certain in the high-value, highly competitive, and "
                    "rapidly-growing segments, and new delivery models may unfavorably impact demand and profitability for our other "
                    "products or services.")
offering = {2013: "Cloud Services: delivers a comprehensive set of cloud services ranging from assisting clients with building their own "
                  "private clouds, to building customized dedicated managed clouds, to allowing clients to leverage standardized cloud "
                  "infrastructure services from the Soft-Layer and SmartCloud Enterprise+ offerings, to creating hybrid environments "
                  "linking their private and public workloads together.",
            2014: "IBM Cloud marketplace brings together the company's vast portfolio of cloud capabilities, delivering a self-service, "
                  "digital experience for developers, IT and business leaders.",
            2015: "Cloud Platform: New solutions will be built on the IBM Cloud and the company's offerings will be cloud-enabled.",
            2016: "Cloud Platform: IBM Cloud is the leading cloud platform for the enterprise, providing what enterprises need for speed, "
                  "agility and, combined with Watson, for cognitive capability."}
greenhouse_2013 = ("Faced with rising fuel costs and a goal to reduce greenhouse emissions, Jet Airways, India's premier international "
                   "airline, turned to IBM to more accurately calculate, track and report aircraft emissions and reduce fuel usage.")
theme_words = {}
for fy in TENK:
    w = W[fy]
    lo = w.text.lower()
    assert "cyclical" not in lo, (fy, "a 10-K that calls a business cyclical")
    for s in [model[fy], risk[fy], competitors[fy], cloud_competitors[fy], own[fy], delivery[fy], offering[fy]]:
        w.quote(s)
    assert "amazon" in cloud_competitors[fy].lower() and "India-based service providers" in competitors[fy], fy
    for word in ("offshore", "off-shore", "low-cost", "lower-cost", "e-commerce", "ecommerce", "streaming", "climate change",
                 "fossil", "oil and gas"):
        assert word not in lo, (fy, word)
    assert lo.count("greenhouse") == (1 if fy == 2013 else 0), fy
    if fy == 2013:
        w.quote(greenhouse_2013)
    theme_words[fy] = {
        "ECOMMERCE": f"the FY{fy} 10-K never uses the word e-commerce, and IBM sells no goods through physical retail, malls, grocery "
                     "or distribution",
        "STREAMING": f"the FY{fy} 10-K never uses the word streaming, and IBM owns no linear TV network or pay-TV bundle",
        "ENERGY_TRANSITION": (f"the FY{fy} 10-K names no climate change or greenhouse gas limit"
                              + (f" (its one greenhouse sentence is a client's: '{greenhouse_2013}')" if fy == 2013 else "")
                              + ", and IBM holds no oil, gas or coal reserves and no refining")}

# ── history vintages: each year from the latest filing by the vintage's 10-K that reports it, the ten fiscal years to the latest one;
# the years before the new 10-K's five come from the latest earlier vintage (the FY2012 10-K's for FY2013) ──
prev = copy.deepcopy(old["history_vintages"][-1])
assert prev["fy_label"] == "FY12"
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
    seam = ("; the FY2009 10-K restates 2005-2008 for the participating securities guidance (FSP EITF 03-6-1); no discontinued "
            "operations in 2008-2013, so the FY2013 10-K's five-year diluted EPS is from continuing operations" if fy == 2013 else
            "; from the FY2014 10-K the Microelectronics business is a discontinued operation and 2010-2014 are from continuing "
            "operations (the five-year comparison's 'Continuing operations' row), while the years before the 10-K's five keep the "
            "earlier vintages' figures with it: a seam as published")
    v = {
        "published": sources[src]["published"], "sources": [src], "company": "International Business Machines Corporation",
        "exchange": "NYSE", "symbol": "IBM",
        "business_line": ("IT services (Global Technology Services, Global Business Services), software, systems and technology "
                          "(servers, storage, semiconductors) and IT financing" if fy == 2013 else
                          "IT services (Global Technology Services, Global Business Services), software, systems hardware and IT "
                          "financing" if fy in (2014, 2015) else
                          "cognitive solutions (software), IT services (Global Business Services, Technology Services & Cloud "
                          "Platforms), systems and IT financing"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(esrc), "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": round(ptv[0] / rv[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income {'from continuing operations ' if fy >= 2014 else ''}before income taxes "
                                  f"${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": round(ptv[0] / rv[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M",
        "tax_rate": round(tv[0] / ptv[0], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[0]:,.0f}M / pre-tax income ${ptv[0]:,.0f}M",
        "prev_fy_sales_growth": g1(rv[1], rv[0]), "gross_margin": round(gv[0] / rv[0] * 100, 2),
        "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                         + "; ".join(f"{a}-{b} {t}" if a != b else f"{a} {t}" for a, b, t in spans)
                         + seam + "); " + one_off_note(fy),
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it; "
                       "2005-2006 before the FSP EITF 03-6-1 revision, as no later statement reports them)",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE",
        "kind_text": "An IT services, software and systems company",
        "why": (f"'{model[fy]}' '{risk[fy]}' (the FY{fy} 10-K); no 10-K of FY2009-FY{fy} calls a business cyclical (the FY2008 10-K's "
                "'commoditizing and cyclical businesses' and the earlier 'cyclical transaction-based sales' are gone), so the kind is "
                "DURABLE (label only; the HON and UPS rule)"),
        "offshore": {"competitors": competitors[fy], "own_delivery": own[fy],
                     "own_factor": "the global delivery model among IBM's services advantages: IBM runs global delivery itself",
                     "rival_factor": "India-based service providers named among the services competitors",
                     "doc": f"FY{fy} 10-K"},
        "cloud": {"risk_quote": delivery[fy], "competitor_quote": cloud_competitors[fy], "offering": offering[fy],
                  "competitor_name": "Amazon" if fy == 2016 else "Amazon.com", "doc": f"FY{fy} 10-K"},
        "theme_words": theme_words[fy],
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

# ── the quarterly releases (8-K Item 2.02, the release with its comparative financial results); the currency-adjusted revenue growth
# each one states: (value, the words that state it, the basis). Where a release states it only together with the divested businesses'
# adjustment (Q2 2014 to Q3 2015), that figure; from Q1 2016 the release's table row, and for Q2 2016 (no such row) the attached
# presentation's 'Revenue @ CC' ──
CUR, DIV = "currency", "currency and the divested businesses"
REL = [("Q4 2013", 2013, 4, "0001104659-14-003343", -5, -3, CUR, "decreased 5 percent (down 3 percent adjusting for currency)"),
       ("Q1 2014", 2014, 1, "0001104659-14-028123", -4, -2, CUR,
        "were down 4 percent (down 2 percent, adjusting for currency; down 1 percent, excluding the customer care outsourcing business)"),
       ("Q2 2014", 2014, 2, "0001104659-14-052018", -2, -1, DIV,
        "were down 2 percent (down 1 percent, as reported and adjusting for currency, adjusting for the divested customer care "
        "outsourcing business)"),
       ("Q3 2014", 2014, 3, "0001104659-14-072339", -4, -2, DIV,
        "were down 4 percent (down 2 percent, adjusting for the impact of the divested customer care outsourcing business and for "
        "currency)"),
       ("Q4 2014", 2014, 4, "0001104659-15-003332", -12, -2, DIV,
        "were down 12 percent (down 2 percent, adjusting for the impact of the divested customer care outsourcing and System x "
        "businesses and for currency)"),
       ("Q1 2015", 2015, 1, "0001104659-15-028716", -12, 0, DIV, "were down 12 percent, flat year-to-year adjusting for currency and "
        "divested businesses"),
       ("Q2 2015", 2015, 2, "0001104659-15-051905", -13, -1, DIV,
        "were down 13 percent (down 1 percent, adjusting for currency and the divested System x business)"),
       ("Q3 2015", 2015, 3, "0001104659-15-071368", -14, -1, DIV,
        "were down 14 percent (down 1 percent, adjusting for currency and the divested System x business)"),
       ("Q4 2015", 2015, 4, "0001104659-16-090410", -9, -2, CUR, "were down 9 percent (down 2 percent adjusting for currency)"),
       ("Q1 2016", 2016, 1, "0001104659-16-112120", -5, -2, CUR, "Year/Year adjusting for currency | -2% | 17% | 36%"),
       ("Q2 2016", 2016, 2, "0001104659-16-133009", -3, -3, CUR, "Revenue As Reported $20.2 (3%) Currency Impact ($0.0) -0.2Pts Revenue "
        "@ CC (3%)"),
       ("Q3 2016", 2016, 3, "0001104659-16-150502", 0, -1, CUR, "Year/Year adjusting for currency | -1% | 15% | 42%"),
       ("Q4 2016", 2016, 4, "0001104659-17-003081", -1, -1, CUR, "Year/Year adjusting for currency | -1% | 12% | 33%"),
       ("Q1 2017", 2017, 1, "0001104659-17-024159", -3, -2, CUR, "Year/Year adjusting for currency | -2% | 13% | 35%"),
       ("Q2 2017", 2017, 2, "0001104659-17-045578", -5, -3, CUR, "Year/Year adjusting for currency | -3% | 7% | 17% | 32%"),
       ("Q3 2017", 2017, 3, "0001104659-17-062532", 0, -1, CUR, "Year/Year adjusting for currency | -1% | 10% | 20% | 24%")]
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (mid-January)", 4: "Q1 print (mid-April)"}
prints = []
for quarter, fy, q, acc, rep, cc, basis, sentence in REL:
    f = F(acc)
    f.files = [x for x in f.files if "/XML__" not in x]
    day, when, acc_t = pub(acc)
    src = add_source(("rel", quarter), acc, f"IBM {quarter} results (8-K Item 2.02, the release)",
                     f"{quarter}: revenue (and its growth adjusting for {basis}), "
                     + ("Global Technology Services, Global Business Services and Software revenues, " if fy < 2016 else "")
                     + "gross profit, income from continuing operations before income taxes, diluted EPS and shares"
                     + (", the full year" if q == 4 else "") + "; the full-year EPS expectation")
    i0 = f.index("COMPARATIVE FINANCIAL RESULTS")
    i1 = min(i for i, ln in enumerate(f.lines) if i > i0 and ("STATEMENT OF FINANCIAL POSITION" in ln or "BALANCE SHEET" in ln))
    blk = G.Filing.__new__(G.Filing)
    blk.acc, blk.files, blk.lines = acc, f.files, f.lines[i0:i1]
    blk.text = "\n".join(blk.lines)
    rows, v = {}, {}
    keys = {"rev": r"^TOTAL REVENUE \|", "gp": r"^GROSS PROFIT \|",
            "pti": r"^INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|", "tax": r"^Provision for( / \(Benefit\) from| / \(Benefit from\))? income taxes \|"}
    if fy < 2016:      # from Q1 2016 the release reports the new segments only (Cognitive Solutions, Technology Services & Cloud
        # Platforms, ...): Global Services and Software are not reported (n/r)
        keys.update({"gts": r"^Global Technology Services( \*+)? \|", "gbs": r"^Global Business Services( \*+)? \|", "sw": r"^Software \|"})
    else:
        assert not [ln for ln in blk.lines if re.match(r"^(Global Technology Services|Software) \|", ln)], quarter
        blk.row(r"^Cognitive Solutions \|")
        blk.row(r"^Technology Services & Cloud Platforms \|")
    for k, rx in keys.items():
        if k == "pti" and not [ln for ln in blk.lines if re.match(rx, ln)]:     # the converted table splits the label over two lines
            j = next(i for i, ln in enumerate(blk.lines) if re.match(r"^BEFORE INCOME TAXES \| [\d,]+ \|", ln))
            assert blk.lines[j - 1] == "INCOME FROM CONTINUING OPERATIONS", quarter
            rows[k] = "INCOME FROM CONTINUING OPERATIONS " + blk.lines[j]
            G.record(blk.files, rows[k])
            v[k] = G.nums(blk.lines[j])
            continue
        rows[k], v[k] = blk.row(rx)
    ie = next(i for i, ln in enumerate(blk.lines) if ln.startswith("EARNINGS"))
    rows["eps"], v["eps"] = blk.row(r"(?i)^(ASSUMING DILUTION |CONTINUING OPERATIONS )\| \d", ie)
    if rows["eps"].upper().startswith("CONTINUING"):
        assert blk.lines[blk.lines.index(rows["eps"]) - 1].upper().startswith("ASSUMING DILUTION"), quarter
    iw = next(i for i, ln in enumerate(blk.lines) if ln.upper().startswith("WEIGHTED-AVERAGE NUMBER"))
    rows["shares"], v["shares"] = blk.row(r"(?i)^ASSUMING DILUTION \| [\d,]+\.\d", iw)
    sentence = f.quote(sentence)
    assert (cc == 0 and "flat" in sentence) or re.search(rf"(?<![\d.]){abs(cc)}( percent|%|\))", sentence), (quarter, cc)
    raw = {"rev_m": v["rev"][0], "rev_prior_m": v["rev"][1],
           "gs_m": v["gts"][0] + v["gbs"][0] if fy < 2016 else None, "gs_prior_m": v["gts"][1] + v["gbs"][1] if fy < 2016 else None,
           "sw_m": v["sw"][0] if fy < 2016 else None, "sw_prior_m": v["sw"][1] if fy < 2016 else None,
           "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1], "pti_m": v["pti"][0],
           "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0],
           "rev_cc_pct": cc, "rev_pct_stated": rep}
    assert round(raw["rev_m"] / raw["rev_prior_m"] * 100 - 100) == rep, (quarter, "the stated growth and the table differ")
    rel_time = (f"8-K accepted {acc_t} ET, after the close: counts from {day}, public before its open" if "after the close" in when
                else f"8-K accepted {acc_t} ET, before the open: counts from {day}")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": rel_time, "raw": raw,
         "rows": {k: rows[k] for k in ("gts", "gbs", "sw", "rev", "gp", "pti", "eps", "shares") if k in rows}, "rev_sentence": sentence,
         "cc_basis": basis,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]), "sales_cc_pct": float(cc),
         "gs_pct": g1(raw["gs_prior_m"], raw["gs_m"]) if fy < 2016 else None,
         "sw_pct": g1(raw["sw_prior_m"], raw["sw_m"]) if fy < 2016 else None,
         "gm": mg(raw["gp_m"], raw["rev_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["rev_m"]) - mg(raw["gp_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": NEXT[q]}
    cc_txt = "flat" if cc == 0 else f"{cc:+d}%"
    p["sales_note"] = (f"revenue{' from continuing operations' if (fy, q) >= (2014, 3) else ''} ${raw['rev_m']:,.0f}M vs "
                       f"${raw['rev_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, {cc_txt} adjusting for {basis}, the release)")
    p["seg_note"] = (f"Global Services (Global Technology Services plus Global Business Services) ${raw['gs_m']:,.0f}M vs "
                     f"${raw['gs_prior_m']:,.0f}M; Software ${raw['sw_m']:,.0f}M vs ${raw['sw_prior_m']:,.0f}M" if fy < 2016 else
                     "Global Services and Software not reported: from Q1 2016 the release's segments are Cognitive Solutions, Global "
                     "Business Services, Technology Services & Cloud Platforms, Systems and Global Financing")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), income before income taxes ${raw['pti_m']:,.0f}M, a "
                        f"{p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = (f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}"
                     + (" (continuing operations)" if rows["eps"].upper().startswith("CONTINUING") else ""))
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
            "note": f"the {quarter} release's full year: diluted EPS ${yr['eps']:.2f}"
                    + (" from continuing operations" if rows["eps"].upper().startswith("CONTINUING") else "")
                    + f", revenue ${yr['rev']:,.0f}M, {yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        p["_prior_year"] = (yrp["eps"], yrp["rev"], yrp["shares"], rows["eps"], rows["rev"], rows["shares"])
        if fy in FIVE:                                # the release's year equals its 10-K's
            assert (yr["eps"], yr["rev"]) == FIVE[fy][fy][:2], (quarter, yr, FIVE[fy][fy])
    prints.append(p)
yago = []
by_q = {p["quarter"]: p for p in old["prints"] + prints}
for p in prints:                     # the year-ago column against the year-ago release's own quarter (restated from Q3 2014, display)
    ya = by_q.get(f"Q{p['q']} {p['fy'] - 1}")
    if ya and abs(ya["raw"]["rev_m"] - p["raw"]["rev_prior_m"]) > 1:
        yago.append((p["quarter"], ya["raw"]["rev_m"], p["raw"]["rev_prior_m"]))
assert all(q >= "Q3 2014" or q.startswith("Q") and int(q[-4:]) >= 2015 for q, _, _ in yago), yago

# ── FY2013 from continuing operations: the Q3 2014 release's attached reconciliation first prints it ($15.30, the base of its 2014
# growth expectation); the Q4 2014 release's twelve-month columns print it with its revenue and shares; each until the FY2014 10-K ──
rel_acc = {x[0]: x[3] for x in REL}
q3 = F(rel_acc["Q3 2014"], "8-K__*.rows.txt")
q3_base = q3.quote("$15.30 Full Year 2013")
q3_growth = q3.quote("IBM Continuing Operations EPS (GAAP) Adjustments 2014 Expectations vs. 2013 0% to -2%")
q4p = next(p for p in prints if p["quarter"] == "Q4 2014")
e13, r13, s13, erow, rrow, srow = q4p.pop("_prior_year")
for p in prints:
    p.pop("_prior_year", None)
assert e13 == FIVE[2014][2013][0] == 15.30 and r13 == FIVE[2014][2013][1], (e13, r13)
restatements = [
    {"published": sources[sid[("rel", "Q3 2014")]]["published"], "source": sid[("rel", "Q3 2014")], "eps": {"2013": 15.30},
     "diluted_shares_m": {}, "rows": [q3_base], "note": "the 2014 expectation's base: FY2013 diluted EPS from continuing operations",
     "why": "FY13 $15.30 from continuing operations as the Q3 2014 release's attached reconciliation first prints it (the "
            "Microelectronics business discontinued; revenue and shares as the vintage reports them until a filing prints them)"},
    {"published": sources[sid[("rel", "Q4 2014")]]["published"], "source": sid[("rel", "Q4 2014")], "eps": {"2013": e13},
     "diluted_shares_m": {"2013": s13}, "revenue_usd_b": {"2013": round(r13 / 1000, 3)}, "rows": [erow, rrow, srow],
     "note": "the Q4 2014 release's year-ago twelve-month column, from continuing operations",
     "why": f"FY13 ${e13:.2f}, revenue ${r13:,.0f}M and {s13:,.1f}M diluted shares from continuing operations as the Q4 2014 release's "
            "twelve-month columns restate them (the Microelectronics business discontinued)"}]

# ── EPS guides: the latest numeric GAAP figure for the year. 2014: the Q3 2014 growth range (0% to -2% on FY2013's $15.30 from
# continuing operations, the UPS eps_growth rule); 2015: the GAAP ranges of the Q4 2014 release's attached reconciliation and the Q1-Q3
# 2015 releases. The 'at least' expectations (2014, 2016, 2017) and the CFO's '$12.45+' for 2016 are one-sided bounds, display only ──
eps_guides = [{"fy": 2014, "published": sources[sid[("rel", "Q3 2014")]]["published"], "source": sid[("rel", "Q3 2014")],
               "doc": "Q3 2014 release (its attached reconciliation)", "kind": "growth", "growth_pct": [-2, 0], "base_fy": 2013,
               "base_eps": 15.30, "eps_guide": [round(15.30 * 0.98, 4), round(15.30 * 1.0, 4)], "quote": q3_growth}]
G15 = [("Q4 2014", "Q4 2014 release (its attached reconciliation)", 14.35, 15.10,
        "IBM GAAP EPS Adjustments 2015 Expectations $14.35 - $15.10"),
       ("Q1 2015", "Q1 2015 release", 14.17, 14.92, "IBM expects full-year 2015 GAAP diluted earnings per share of $14.17 to $14.92"),
       ("Q2 2015", "Q2 2015 release", 14.25, 15.00, "IBM expects full-year 2015 GAAP diluted earnings per share of $14.25 to $15.00"),
       ("Q3 2015", "Q3 2015 release", 13.25, 14.25, "IBM expects full-year 2015 GAAP diluted earnings per share of $13.25 to $14.25")]
for quarter, doc, lo, hi, qt in G15:
    eps_guides.append({"fy": 2015, "published": sources[sid[("rel", quarter)]]["published"], "source": sid[("rel", quarter)],
                       "doc": doc, "kind": "range", "eps_guide": [lo, hi], "quote": F(rel_acc[quarter], "8-K__*.rows.txt").quote(qt)})

B = [("Q4 2013", 2014, 17.00, "IBM said that it expects to deliver full-year 2014 GAAP earnings per share of at least $17.00"),
     ("Q1 2014", 2014, 17.00, "IBM expects full-year 2014 GAAP diluted earnings per share of at least $17.00"),
     ("Q2 2014", 2014, 17.00, "IBM expects full-year 2014 GAAP diluted earnings per share of at least $17.00"),
     ("Q4 2015", 2016, 12.45, "IBM GAAP EPS Adjustments 2016 Expectations $13.50+ $12.45+"),
     ("Q1 2016", 2016, 12.35, "The company expects GAAP diluted earnings per share of at least $12.35"),
     ("Q2 2016", 2016, 12.23, "As a result, GAAP diluted earnings per share are now expected to be at least $12.23"),
     ("Q3 2016", 2016, 12.23, "The company continues to expect operating (non-GAAP) diluted earnings per share of at least $13.50 and "
                              "GAAP diluted earnings per share of at least $12.23"),
     ("Q4 2016", 2017, 11.95, "The company expects operating (non-GAAP) diluted earnings per share of at least $13.80 and GAAP diluted "
                              "earnings per share of at least $11.95"),
     ("Q1 2017", 2017, 11.95, "The company continues to expect operating (non-GAAP) diluted earnings per share of at least $13.80 and "
                              "GAAP diluted earnings per share of at least $11.95"),
     ("Q2 2017", 2017, 11.95, "The company continues to expect operating (non-GAAP) diluted earnings per share of at least $13.80 and "
                              "GAAP diluted earnings per share of at least $11.95"),
     ("Q3 2017", 2017, 11.95, "The company continues to expect operating (non-GAAP) diluted earnings per share of at least $13.80 and "
                              "GAAP diluted earnings per share of at least $11.95")]
# the CFO's prepared remarks of 2016-01-20 (8-K Item 2.02, before the open) hold the 2016 GAAP '$12.45+'; their own source
cfo16 = "0001104659-16-090528"
add_source(("cfo", "Q4 2015"), cfo16, "IBM Q4 2015 CFO prepared remarks (8-K Item 2.02, with the GAAP reconciliation of the 2016 "
           "expectation)", "the 2016 GAAP EPS expectation, '$12.45+' (a one-sided bound)")
bound_guides = []
for quarter, fy, b, qt in B:
    s = sid[("cfo", quarter)] if quarter == "Q4 2015" else sid[("rel", quarter)]
    t = F(cfo16 if quarter == "Q4 2015" else rel_acc[quarter])
    t.files = [x for x in t.files if "/XML__" not in x]
    assert f"at least ${b:.2f}" in qt or f"${b:.2f}+" in qt, (quarter, b)
    bound_guides.append({"fy": fy, "published": sources[s]["published"], "source": s,
                         "doc": "Q4 2015 CFO prepared remarks" if quarter == "Q4 2015" else f"{quarter} release", "bound": b,
                         "quote": t.quote(qt)})
assert sources[sid[("cfo", "Q4 2015")]]["published"] == sources[sid[("rel", "Q4 2015")]]["published"]
# no numeric EPS figure for 2014 before the Q3 2014 growth range, for 2016 or for 2017 in any filing: every other expectation is
# 'at least' a figure or an operating (non-GAAP) one (searched in every 8-K of 2014-2017)

# ── dividends: the quarterly rate from the first filing that states it (each Q1 10-Q's Subsequent Events note) ──
dividends = []
for acc, rate, qt in [
        ("0000051143-14-000004", 1.10, "Subsequent Events: On April 29, 2014, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.10 per common share"),
        ("0000051143-15-000003", 1.30, "Subsequent Events: On April 28, 2015, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.30 per common share"),
        ("0000051143-16-000013", 1.40, "Subsequent Events: On April 26, 2016, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.40 per common share"),
        ("0001104659-17-025881", 1.50, "Subsequent Events: On April 25, 2017, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.50 per common share")]:
    t = F(acc)
    t.files = [x for x in t.files if "/XML__" not in x]
    y = pub(acc)[0][:4]
    s = add_source(("div", acc), acc, f"IBM Q1 {y} 10-Q", "the quarterly dividend rate (Subsequent Events)")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for IBM retrospectives (retro/build_ibm.py): International Business Machines Corporation (NYSE: IBM). "
               "Generated by retro/generators/ibm/gen_ibm.py (2008-2009), gen_ibm_1013.py (2010-2013) and gen_ibm_1417.py (2014-2017) "
               "from the company's SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["restatements"] += restatements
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
for k in ("prints", "history_vintages", "bound_guides", "dividends", "restatements", "eps_guides"):
    assert new[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "IBM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_ibm_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(eps_guides)} EPS guides, +{len(bound_guides)} bounds, "
      f"+{len(restatements)} restatements, +{len(dividends)} dividends, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["sales_cc_pct"], p["gs_pct"], p["sw_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p["diluted_shares_m"], p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
print("year-ago columns restated:", yago)
