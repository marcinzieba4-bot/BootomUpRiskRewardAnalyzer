#!/usr/bin/env python3
"""Extend retro/facts/VMC.json with 2022-2026 (filings accepted 2021-12-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_vmc.py, gen_vmc_1013.py, gen_vmc_1417.py and gen_vmc_1821.py (whose row readers it imports): each raw
figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and
change is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27
are read. The downloads (keep them outside the repo, e.g. the session scratchpad), all from Vulcan Materials Company (CIK 1396009):

    python3 retro/tools/edgar.py index 1396009 <dir>
    python3 retro/tools/edgar.py fetch 1396009 <dir> --from 2021-12-01 --to 2026-11-27 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/vmc/gen_vmc_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/VMC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vmc_2226.json

--facts-in is the 2008-2021 sheet gen_vmc_1821.py writes (default: retro/facts/VMC.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "VMC 2022-2026". This is VMC's last range.

From the Q4 2021 release the statements print millions to one decimal (not thousands), the shipments table prints thousands of tons to
Q1 2023 and millions of tons from Q2 2023, and every release guides the year's net earnings attributable to Vulcan (a stated range in
some, the reconciliation of the Projected EBITDA midpoint in all), never a per-share range: each is a net earnings guide over the
release's diluted shares (the 2014-2021 reading of the KMI and TRGP rule).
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
import gen_vmc as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
CIK = G.NEW
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("VMC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "VMC.json")
old = json.load(open(IN, encoding="utf-8"))
old_copy = copy.deepcopy(old)
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
assert len(old["sources"]) == 92 and len(old["history_vintages"]) == 15 and len(old["prints"]) == 58, "the 2008-2021 sheet"
F = lambda acc, pat="*": G.Filing(R, acc, pat)
g1 = G.g1
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
usd = lambda x: f"${x:,.1f}M" if x >= 0 else f"$({-x:,.1f})M"
eps_txt = lambda e: f"${e:.2f}" if e >= 0 else f"$({-e:.2f})"
NUM = r"\(?\$?\s?[\d,]+\.\d\)?"          # a cell in millions to one decimal, e.g. '1,731.9' or '(299.4)'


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
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session: public before that day's close"
    assert START <= day <= CUT, (acc, day)
    return day, when


sources, sid = {}, {}


def add_source(key, acc, title, supports):
    n = f"VM{len(old['sources']) + len(sources) + 1}"
    day, when = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title,
                  "url": G.URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    sid[key] = n
    return n


def row_after(f, regex, start, ncols=None):
    ln, v = f.row(regex, start)
    assert ncols is None or len(v) == ncols, (f.acc, regex, ln, v)
    return ln, v


# ── the 10-Ks: five more history vintages (Item 6 reserved in every one: three statement years each, the rest carried) ─────────────
TENK = {2021: "0001396009-22-000010", 2022: "0001396009-23-000007", 2023: "0001396009-24-000006", 2024: "0001396009-25-000005",
        2025: "0001628280-26-009546"}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Vulcan FY{fy} 10-K, Vulcan Materials Company (CIK 1396009)",
               "the statements of earnings and cash flows, the segment note, the business and risk-factor words; history vintage")
K = {fy: F(acc, "10-K__*") for fy, acc in TENK.items()}

old_v = old["history_vintages"]
v20 = old_v[-1]
assert v20["fy_label"] == "FY20" and sorted(v20["eps_excluded"]) == ["2011", "2012"]


def statement(fy):
    """The statement of earnings (three years, millions), the cash flow rows and the diluted share counts, from the FY10-K's Item 8."""
    f = K[fy]
    assert not [ln for ln in f.lines if ln.strip().upper() == "SELECTED FINANCIAL DATA"], (fy, "Item 6 is reserved")
    assert [ln for ln in f.lines if re.match(r"^Item 6\.? \| \[Reserved\]", ln)] or fy < 2024, fy
    i = next(k for k, ln in enumerate(f.lines) if re.match(rf"^Total revenues \| \$?\s?[\d,]+\.\d \| \$?\s?[\d,]+\.\d \| \$?\s?[\d,]+\.\d$", ln)
             and k > 1000)
    hdr = next(ln for ln in reversed(f.lines[i - 8:i]) if re.search(rf"(^|\| ){fy} \| {fy - 1} \| {fy - 2}$", ln))
    G.record(f.files, hdr)
    st = {"ns": row_after(f, rf"^Total revenues \| {NUM}", i, 3)}
    for k, r_ in {"gp": rf"^Gross profit \| {NUM}",
                  "pt": r"^Earnings from continuing operations before income taxes \|",
                  "tax": r"^Total income tax expense \|"}.items():
        st[k] = row_after(f, r_, i, 3)
    d = f.index("Diluted earnings (loss) per share attributable to Vulcan", i)
    st["eps"] = row_after(f, r"^Continuing operations \|", d, 3)
    j = f.index("Weighted-average common shares outstanding", i)
    st["sh"] = row_after(f, r"^Assuming dilution \| [\d,]+\.\d", j, 3)
    c = next(k for k, ln in enumerate(f.lines) if k > i and re.match(rf"^Net cash provided by operating activities \| {NUM}", ln))
    st["cfo"] = row_after(f, rf"^Net cash provided by operating activities \| {NUM}", c - 1, 3)
    st["capex"] = row_after(f, r"^Purchases of property, plant (and|&) equipment \| \([\d,]+\.\d\)", c, 3)
    st["div"] = row_after(f, r"^Dividends paid \| \([\d,]+\.\d\)", c, 3)
    st["buy"] = row_after(f, r"^Purchases of common stock \|", c, 3)
    st["hdr"] = (hdr, None)
    return st


ST = {fy: statement(fy) for fy in TENK}
# the overlapping years equal the earlier filings' (asserted: EPS exactly, revenues and diluted shares to the 0.1 million they print)
for fy in TENK:
    for k in (1, 2):
        y = fy - k
        if fy - 1 in ST and k == 1:
            j = 0 if k == 1 else 1
            assert ST[fy]["eps"][1][k] == ST[fy - 1]["eps"][1][k - 1], (fy, y)
            assert ST[fy]["ns"][1][k] == ST[fy - 1]["ns"][1][k - 1] and ST[fy]["sh"][1][k] == ST[fy - 1]["sh"][1][k - 1], (fy, y)
CYC = r"Furthermore, our sales and earnings are sensitive to national, regional and local economic conditions(, demographic and " \
      r"population fluctuations,)? and particularly to cyclical swings in construction spending, primarily in the private sector\."
SEGS = r"We have (four|three) operating segments organized around our principal product lines: [A-Za-z ,]+\."
ENERGY21 = (r"We use large amounts of electricity, diesel fuel, liquid asphalt and other petroleum-based resources that are subject to "
            r"potential supply constraints and significant price fluctuation, which could affect our operating results and profitability")
ENERGY22 = (r"In our production and distribution processes, we consume significant amounts of electricity, diesel fuel, liquid asphalt "
            r"and other petroleum-based resources\.")
CLIMATE_H = r"Climate change( and climate change)? legislation or regulations may adversely impact our business"
BATTERY = (r"An example of an additional opportunity that we are exploring is the installation of battery storage for electricity at "
           r"multiple locations so that energy can be stored during off peak periods to run the plant equipment, thereby minimizing "
           r"peak load usage\.")
BATTERY25 = r"Another energy management strategy that has proven successful is the use of battery storage projects at select sites\."
AI23 = (r"In addition, the rapid evolution and increased adoption of (artificial intelligence|artificial intelligence and machine learning"
        r"|AI and machine learning) technologies may intensify our cybersecurity risks\.")
AI25 = r"Additionally, we have started to assess and use artificial intelligence \(AI\) technology to drive further business value\."
DC25 = r"Additionally, data centers have recently become an increasing portion of nonresidential building construction\."
CLOUD25 = r"Our program also incorporates continuous monitoring of critical SaaS and Cloud providers\."

all_v = list(old_v)
vintages = []
for fy in sorted(TENK):
    f, st = K[fy], ST[fy]
    prev = all_v[-1]
    eps, gaap, esrc, rev, rsrc, sh, ssrc, excl = {}, {}, {}, {}, {}, {}, {}, {}
    s10k = sid[("10-K", fy)]
    stmt3 = {fy - k: (st["eps"][1][k], st["ns"][1][k], st["sh"][1][k]) for k in range(3)}
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if y in stmt3:                               # no selected financial data: the statement's three years
            e, n, s_ = stmt3[y]
            eps[ys], gaap[ys], esrc[ys] = e, e, s10k
            rev[ys], rsrc[ys] = round(n / 1000, 4), s10k
            sh[ys], ssrc[ys] = s_, s10k
            if ys in prev["eps_normalized"]:         # no restatement: the earlier vintage's figure, to the rounding printed
                assert eps[ys] == prev["eps_normalized"][ys], (fy, y, eps[ys], prev["eps_normalized"][ys])
                assert abs(rev[ys] - prev["revenue_usd_b"][ys]) < 0.00006, (fy, y, rev[ys], prev["revenue_usd_b"][ys])
                assert abs(sh[ys] - prev["diluted_shares_m"][ys]) < 0.051, (fy, y, sh[ys], prev["diluted_shares_m"][ys])
        else:
            eps[ys], gaap[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_gaap"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
        if eps[ys] < 0:
            assert y == 2012, (fy, y)
            excl[ys] = prev["eps_excluded"][ys]               # FY2012, as the earlier vintages exclude it, while in the ten years
    ns_, gp_, pt_, tx_ = st["ns"][1], st["gp"][1], st["pt"][1], st["tax"][1]
    segs_q = f.find(SEGS)
    why = (f"'{segs_q}' '{f.find(CYC)}' (the FY{fy} 10-K's own words: CYCLICAL, the CAT, TMO and UPS rule; label only)")
    # segment revenues (the segment note): total revenues by segment, the Aggregates intersegment sales deducted (Aggregates, Asphalt,
    # Concrete and, to the FY2023 10-K, Calcium; from the FY2024 10-K three segments)
    k0 = next(k for k, ln in enumerate(f.lines) if ln.strip().upper() == "SEGMENT FINANCIAL DISCLOSURE" and "Total Revenues" in f.lines[k + 2])
    names = ["Aggregates", "Asphalt", "Concrete"] + (["Calcium"] if "Calcium" in segs_q else [])
    seg = {}
    for key in names:
        seg[key] = row_after(f, rf"^{key}( \d)? \| \$?\s?[\d,]+\.\d", k0, 3)
    seg["agg_ix"] = row_after(f, r"^Aggregates intersegment sales \| ", k0, 3)
    net = {nm: seg[nm][1] for nm in names}
    net["Aggregates"] = [a + b for a, b in zip(seg["Aggregates"][1], seg["agg_ix"][1])]
    groups = [[nm, round(net[nm][0] / 1000, 4), g1(net[nm][1], net[nm][0])] for nm in names]
    groups_rows = [v_[0] for v_ in seg.values()]
    gbasis = f"FY{fy % 100:02d} segment total revenues less the Aggregates intersegment sales (the FY{fy} 10-K's segment note)"
    assert abs(sum(g[1] for g in groups) - round(ns_[0] / 1000, 4)) < 0.0006, (fy, groups, ns_[0])
    carried = sorted(int(y) for y in eps if esrc[y] != s10k)
    note = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it "
            f"({fy - 2}-{fy} the FY{fy} 10-K's statement of earnings, as Item 6 is reserved; {carried[0]}-{carried[-1]} as the earlier "
            "vintages carry them; per-share figures on the basis after the 1999 three-for-one split)"
            "; no year meets the AAPL FY2002 test or its mirror on the items the filings list"
            + ("; FY13 $0.16 kept at GAAP: its gains on sale are a line of every year's statement (the 2010-2013 reading)" if "2013" in eps else "")
            + "".join(f"; FY{int(y) % 100:02d} {eps_txt(eps[y])} excluded, a loss with no figure excluding only one-offs" for y in sorted(excl))
            + ("; FY14 $1.56 at GAAP with the Florida cement and concrete sale's gain in (its listed items net under the year's EPS "
               "without them, so the mirror test is not met)" if "2014" in eps else "")
            + ("; FY17 $4.40 at GAAP with the 2017 tax legislation's discrete benefits and the debt purchase charges in (the Q4 2017 "
               "release lists a net $1.36 of benefits under the $3.04 without them, so the mirror test is not met; no filing prints the "
               "year's EPS excluding only the tax items)" if "2017" in eps else "")
            + "; from 2021 the Q4 releases' Adjusted Diluted EPS also removes gains on sale (read as recurring since 2010-2013), so it is "
              "unused and each year stays at GAAP"
            + "; revenue: total revenues (net sales plus delivery revenues) as the 10-Ks report them")
    cfo, capex = st["cfo"][1][0], st["capex"][1][0]
    buy_txt = (f"purchases of common stock ${-st['buy'][1][0]:,.1f}M in {fy}" if st["buy"][1][0] else
               f"no purchases of common stock in {fy} (the statement of cash flows: 0.0)")
    tx_rate = round(abs(tx_[0]) / pt_[0], 4)
    # live themes, read on this 10-K's own words (text and exhibits): CLOUD (from 2012-10-30), ECOMMERCE (2015-01-01), STREAMING
    # (2015-08-04), ENERGY_TRANSITION (2015-12-12), EV (2020-01-01), CRYPTO (2020-10-21), GENAI (2022-11-30) and GLP1 (2023-08-08)
    txt = (f.text + "\n" + "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in F(TENK[fy]).files
                                     if "/XML__" not in p)).lower()
    for w in ("e-commerce", "ecommerce", "streaming", "electric vehicle", "electric-vehicle", "crypto", "blockchain", "bitcoin",
              "digital currenc", "digital asset", "generative", "glp-1", "obesity", "weight-loss", "weight loss"):
        assert w not in txt, (fy, w)
    assert ("cloud" in txt) == (fy == 2025), fy
    assert ("artificial intelligence" in txt) == (fy >= 2023), fy
    assert "battery" in txt, fy
    energy_q = f.find(ENERGY21) if fy == 2021 else f.find(ENERGY22)
    climate_h = f.find(CLIMATE_H)
    battery_q = f.find(BATTERY25) if fy == 2025 else f.find(BATTERY)
    ai_q = f.find(AI23) if fy >= 2023 else None
    vint = {
        "published": sources[s10k]["published"], "sources": [s10k], "company": "Vulcan Materials Company", "exchange": "NYSE",
        "symbol": "VMC",
        "business_line": "construction aggregates (crushed stone, sand and gravel), asphalt mix, ready-mixed concrete"
                         + (" and calcium products" if "Calcium" in names else ""),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc, "eps_excluded": excl, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": mg(pt_[0], ns_[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes {usd(pt_[0])} / "
                                  f"total revenues {usd(ns_[0])} (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": mg(pt_[0], ns_[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes / total revenues",
        "tax_rate": tx_rate,
        "tax_note": f"FY{fy % 100:02d} income tax expense {usd(abs(tx_[0]))} / pre-tax earnings {usd(pt_[0])} (FY{fy} 10-K, as published)",
        "prev_fy_sales_growth": g1(ns_[1], ns_[0]), "gross_margin": mg(gp_[0], ns_[0]),
        "normalization": note,
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
        "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL",
        "kind_text": "A construction aggregates producer", "why": why,
        "groups": groups, "groups_basis": gbasis, "group_rows": groups_rows,
        "fcf_b": round((cfo + capex) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${cfo:,.1f}M less purchases of property, plant and equipment "
                    f"${-capex:,.1f}M (the statement of cash flows)",
        "cash_return_text": f"{buy_txt}; dividends paid ${-st['div'][1][0]:,.1f}M (the statement of cash flows)",
        "rows": {k_: v_[0] for k_, v_ in st.items() if v_[0]} | {"item6": "(Item 6 reserved: no selected financial data)"},
        "cloud_note": (f"the FY{fy} 10-K's one cloud sentence is its cybersecurity program's vendor oversight, '{f.find(CLOUD25)}': Vulcan's "
                       "own IT suppliers, no part of its business" if fy == 2025 else
                       f"the FY{fy} 10-K contains no 'cloud' (its text and exhibits searched): cloud computing is no part of Vulcan's "
                       "business or its stated risks"),
        "theme_notes": {
            "ECOMMERCE": (f"the FY{fy} 10-K contains no 'e-commerce' (its text and exhibits searched): Vulcan sells aggregates, asphalt "
                          "mix and concrete to construction customers, no retail or distribution business"),
            "STREAMING": f"the FY{fy} 10-K contains no 'streaming' (its text and exhibits searched): no media business",
            "ENERGY_TRANSITION": (f"Vulcan holds no oil, gas or coal reserves and no refining; it buys its energy ('{energy_q}'), and the "
                                  f"FY{fy} 10-K's climate words are a regulatory and energy-cost risk to an energy user: '{climate_h}'"),
            "EV": (f"the FY{fy} 10-K contains no 'electric vehicle' (its text and exhibits searched); its battery words are storage for "
                   f"its own plants' electricity, '{battery_q}': Vulcan makes no vehicles, powertrains or auto parts and sells no fuel"),
            "CRYPTO": (f"the FY{fy} 10-K contains no 'crypto', 'blockchain', 'bitcoin', 'digital currency' or 'digital asset' (its text "
                       "and exhibits searched): no payments, banking or exchange business"),
            # (VMC 2022-2026) the themes live from 2022-11-30 (GENAI) and 2023-08-08 (GLP1), each read on this 10-K's own words
            "GENAI": ((f"the FY{fy} 10-K contains no 'generative' (its text and exhibits searched); its AI words are a cybersecurity "
                       f"risk, '{ai_q}'" + (f", and Vulcan's own use, '{f.find(AI25)}'; data centers are a source of demand, "
                                            f"'{f.find(DC25)}'" if fy == 2025 else "")
                       + ": no software seats, IT services, BPO hours, professional information, search or content are its product")
                      if ai_q else
                      f"the FY{fy} 10-K contains no 'artificial intelligence' or 'generative' (its text and exhibits searched): Vulcan "
                      "sells construction materials, no software, IT services, BPO hours, professional information, search or content"),
            "GLP1": (f"the FY{fy} 10-K contains no 'GLP-1', 'obesity' or 'weight-loss' (its text and exhibits searched): no snacks, "
                     "beverages or medical devices"),
        },
        "rev_basis": "total revenues",
    }
    vintages.append(vint)
    all_v.append(vint)

# ── the quarterly prints: the earnings releases (8-K Item 2.02, Exhibit 99.1), every one before the open ─────────────────────────────
REL = [  # quarter, fy, q, acc, next print
    ("Q4 2021", 2021, 4, "0001104659-22-024089", "Q1 print (late April or early May)"),
    ("Q1 2022", 2022, 1, "0001104659-22-055545", "Q2 print (late July or early August)"),
    ("Q2 2022", 2022, 2, "0001104659-22-085870", "Q3 print (late October or early November)"),
    ("Q3 2022", 2022, 3, "0001140361-22-039456", "Q4 print (February)"),
    ("Q4 2022", 2022, 4, "0001140361-23-007393", "Q1 print (late April or early May)"),
    ("Q1 2023", 2023, 1, "0001140361-23-022853", "Q2 print (late July or early August)"),
    ("Q2 2023", 2023, 2, "0001140361-23-037768", "Q3 print (late October or early November)"),
    ("Q3 2023", 2023, 3, "0001140361-23-049589", "Q4 print (February)"),
    ("Q4 2023", 2023, 4, "0001140361-24-008270", "Q1 print (late April or early May)"),
    ("Q1 2024", 2024, 1, "0001140361-24-023839", "Q2 print (late July or early August)"),
    ("Q2 2024", 2024, 2, "0001140361-24-035798", "Q3 print (late October or early November)"),
    ("Q3 2024", 2024, 3, "0001140361-24-044579", "Q4 print (February)"),
    ("Q4 2024", 2024, 4, "0001140361-25-004970", "Q1 print (late April or early May)"),
    ("Q1 2025", 2025, 1, "0001140361-25-016513", "Q2 print (late July or early August)"),
    ("Q2 2025", 2025, 2, "0001140361-25-028104", "Q3 print (late October or early November)"),
    ("Q3 2025", 2025, 3, "0001140361-25-039792", "Q4 print (February)"),
    ("Q4 2025", 2025, 4, "0001140361-26-005605", "Q1 print (late April or early May)"),
    ("Q1 2026", 2026, 1, "0001140361-26-017638", "Q2 print (late July or early August)"),
    ("Q2 2026", 2026, 2, "0001140361-26-029958", "Q3 print (late October or early November)"),
    ("Q3 2026", 2026, 3, "0001140361-26-041095", "Q4 print (February)"),
]
relmap = {x[0]: x for x in REL}


def pretax(f, i):
    """Earnings from continuing operations before income taxes: one row, or a label row followed by 'before income taxes | ...'."""
    for k, ln in enumerate(f.lines[i:], i):
        if re.match(r"^Earnings from continuing operations before income taxes \| \$?\s?\(?[\d,]+", ln):
            G.record(f.files, ln)
            return ln, G.nums(ln)
        if ln == "Earnings from continuing operations" and f.lines[k + 1].startswith("before income taxes |"):
            G.record(f.files, ln)
            G.record(f.files, f.lines[k + 1])
            return f"{ln} {f.lines[k + 1]}", G.nums(f.lines[k + 1])
    raise AssertionError((f.acc, "no pre-tax row"))


prints = []
for quarter, fy, q, acc, nxt in REL:
    f = F(acc, "EX-99*")
    day, when = pub(acc)
    assert "before the open" in when, (quarter, when)
    src = add_source(("rel", quarter), acc, f"Vulcan {quarter} results (8-K Item 2.02, Exhibit 99.1)",
                     f"{quarter}: total revenues, gross profit, earnings from continuing operations before income taxes, diluted EPS and "
                     "shares, aggregates shipments and the freight-adjusted aggregates price" + (", the full year" if q == 4 else "")
                     + ", the year's outlook")
    i0 = next(k for k, ln in enumerate(f.lines) if ln.startswith("Consolidated Statements of Earnings"))
    rows, v = {}, {}
    rows["ns"], v["ns"] = f.row(rf"^Total revenues \| {NUM}", i0)
    rows["gp"], v["gp"] = f.row(rf"^Gross profit \| {NUM}", i0)
    rows["pt"], v["pt"] = pretax(f, i0)
    d = next(k for k, ln in enumerate(f.lines) if k > i0 and ln == "Diluted earnings (loss) per share attributable to Vulcan")
    rows["eps"], v["eps"] = f.row(r"^Continuing operations \| \$?\s?\(?\s?\d+\.\d\d", d)
    rows["sh"], v["sh"] = f.row(r"^Assuming dilution \| [\d,]+\.\d", i0)
    rows["tons"], v["tons"] = f.row(r"^Aggregates - tons( \(thousands\))? \| [\d,]+(\.\d)?")
    rows["price"], v["price"] = f.row(r"^Freight-adjusted sales price( \([a-z]\)| \d)? \| ")
    n = 4 if q in (2, 3, 4) else 2
    for k in v:
        assert len(v[k]) == n, (quarter, k, rows[k], v[k])
    thousands = "(thousands)" in rows["tons"]
    tons_k = v["tons"] if thousands else [round(x * 1000, 1) for x in v["tons"]]
    raw = {"ns_m": v["ns"][0], "ns_prior_m": v["ns"][1], "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1],
           "pti_m": v["pt"][0], "pti_prior_m": v["pt"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0], "tons_k": tons_k[0], "tons_prior_k": tons_k[1],
           "price": v["price"][0], "price_prior": v["price"][1], "price_pct_stated": None}
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": f"8-K {when}",
         "raw": raw, "rows": rows,
         "sales_b": round(raw["ns_m"] / 1000, 4), "sales_pct": g1(raw["ns_prior_m"], raw["ns_m"]),
         "vol_pct": g1(raw["tons_prior_k"], raw["tons_k"]), "price_pct": g1(raw["price_prior"], raw["price"]),
         "gm": mg(raw["gp_m"], raw["ns_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["ns_m"]) - mg(raw["gp_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["ns_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["ns_m"]) - mg(raw["pti_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt,
         "rev_label": "total revenues"}
    p["sales_note"] = f"total revenues ${raw['ns_m']:,.1f}M vs ${raw['ns_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%)"
    p["seg_note"] = (f"aggregates shipments {tons_k[0] / 1000:,.1f}M tons vs {tons_k[1] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                     f"freight-adjusted aggregates price ${raw['price']:.2f} vs ${raw['price_prior']:.2f} ({p['price_pct']:+.1f}%)")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% of total revenues ({p['gm_bp']:+.0f}bp), earnings from continuing operations "
                        f"before income taxes {usd(raw['pti_m'])}, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted from continuing operations {eps_txt(raw['eps_q'])} vs {eps_txt(raw['eps_q_prior'])}"
    if q == 4:
        yr = {"ns": v["ns"][2], "gp": v["gp"][2], "pt": v["pt"][2], "eps": v["eps"][2], "sh": v["sh"][2]}
        tl, tv = f.row(r"^Income tax expense \| ", i0)
        assert len(tv) == 4, (quarter, tl)
        vt = next(x for x in vintages if x["fy_label"] == f"FY{fy % 100:02d}")
        # the release's full year equals the 10-K's (asserted)
        assert yr["eps"] == vt["eps_gaap"][str(fy)] and round(yr["ns"] / 1000, 4) == vt["revenue_usd_b"][str(fy)], (quarter, yr)
        assert yr["sh"] == vt["diluted_shares_m"][str(fy)], (quarter, yr["sh"])
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["ns"] / 1000, 4),
             "diluted_shares_m": yr["sh"], "margin": mg(yr["pt"], yr["ns"]),
             "margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes {usd(yr['pt'])} / "
                            f"total revenues {usd(yr['ns'])} ({quarter} release), the pre-tax margin",
             "gross_margin": mg(yr["gp"], yr["ns"]), "tax_rate": round(abs(tv[2]) / yr["pt"], 4),
             "tax_note": f"FY{fy % 100:02d} income tax expense {usd(abs(tv[2]))} / pre-tax earnings {usd(yr['pt'])} "
                         f"({quarter} release, as published)",
             "sales_growth": g1(v["ns"][3], yr["ns"]),
             "note": f"the {quarter} release's full year: diluted EPS from continuing operations {eps_txt(yr['eps'])}, total revenues "
                     f"${yr['ns']:,.1f}M, {yr['sh']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        assert yr["eps"] > 0
        p["fy_actual"] = a
        p["rows"]["tax"] = tl
    prints.append(p)

# each print's year-ago columns against the year-ago print (asserted, the same basis to the rounding printed): total revenues, diluted
# EPS and aggregates shipments equal the year-ago print's own figures (the 2021 prints' thousands against the releases' millions to one
# decimal); gross profit, pre-tax earnings and the price where a later release revises the year-ago quarter, each print against its
# own year-ago column as published (listed in regp)
allp = {p["quarter"]: p for p in old["prints"] + prints}
regp = []
for p in prints:
    yq = f"{p['quarter'][:3]}{p['fy'] - 1}"
    b_ = allp[yq]
    a_ = p
    assert abs(a_["raw"]["ns_prior_m"] - b_["raw"]["ns_m"]) < 0.051, (a_["quarter"], yq, a_["raw"]["ns_prior_m"], b_["raw"]["ns_m"])
    assert abs(a_["raw"]["tons_prior_k"] - b_["raw"]["tons_k"]) <= 100, (a_["quarter"], yq, a_["raw"]["tons_prior_k"], b_["raw"]["tons_k"])
    for k in ("gp", "pti"):
        if abs(a_["raw"][f"{k}_prior_m"] - b_["raw"][f"{k}_m"]) > 0.051:
            regp.append((a_["quarter"], k, b_["raw"][f"{k}_m"], a_["raw"][f"{k}_prior_m"]))
    if abs(a_["raw"]["price_prior"] - b_["raw"]["price"]) > 0.001:
        regp.append((a_["quarter"], "price", b_["raw"]["price"], a_["raw"]["price_prior"]))
    if a_["eps_q_prior"] != b_["eps_q"]:
        regp.append((a_["quarter"], "eps", b_["eps_q"], a_["eps_q_prior"]))
for r_ in regp:                          # every revision is small (under 2% of the figure)
    assert abs(r_[3] - r_[2]) <= 0.02 * abs(r_[2]), r_

# components the releases guide: net earnings ranges, Adjusted EBITDA, aggregates shipments and price: display only (the XOM
# production and MSFT segment rules, as in 2008-2021); a quotation that names a later year is left out
COMP = {
    "Q4 2021": [r"Net earnings attributable to Vulcan of between \$800 to \$890 million",
                r"Adjusted EBITDA of between \$1\.720 to \$1\.820 billion",
                r"Total shipment growth of 5 to 7 percent \(222\.9 million tons in 2021\)",
                r"Freight-adjusted price increase of 6 to 8 percent \(\$14\.87 per ton in 2021\)"],
    "Q1 2022": [r"We reiterate our full-year Adjusted EBITDA range of \$1\.72 to \$1\.82 billion\."],
    "Q2 2022": [r"Net earnings attributable to Vulcan of between \$680 to \$760 million",
                r"Adjusted EBITDA of between \$1\.60 to \$1\.70 billion",
                r"Aggregates freight-adjusted price increase of 9 to 11 percent \(\$14\.87 per ton in 2021\)"],
    "Q3 2022": [r"We have continued to execute well and now expect full-year Adjusted EBITDA of \$1\.640 to \$1\.680 billion\."],
    "Q4 2022": [r"Total shipments down 2 to 6 percent \(236\.3 million tons in 2022\)",
                r"Freight-adjusted price growth of 11 to 13 percent \(\$16\.40 in 2022\)",
                r"Net earnings attributable to Vulcan of between \$715 and \$835 million"],
    "Q1 2023": [r"Aggregates freight-adjusted price growth of approximately 15 percent \(\$16\.40 in 2022\)",
                r"Net earnings attributable to Vulcan of between \$815 and \$895 million",
                r"Adjusted EBITDA of between \$1\.850 and \$1\.950 billion"],
    "Q2 2023": [r"Aggregates shipments down 1 to 4 percent \(236\.3 million tons in 2022\)",
                r"Net earnings attributable to Vulcan of between \$855 and \$935 million",
                r"Adjusted EBITDA of between \$1\.9 and \$2\.0 billion"],
    "Q3 2023": [r"As a result, we expect full-year Adjusted EBITDA of \$1\.95 to \$2\.00 billion, a 21 percent improvement at the "
                r"midpoint\."],
    "Q4 2023": [r"Total shipments flat to down 4 percent \(234\.3 million tons in 2023\)",
                r"Freight-adjusted price improvement of 10 to 12 percent \(\$19\.00 in 2023\)",
                r"Net earnings attributable to Vulcan of \$1\.07 to \$1\.19 billion"],
    "Q1 2024": [r"We remain on track to deliver \$2\.15 to \$2\.30 billion of Adjusted EBITDA, marking the fourth consecutive year of "
                r"double-digit growth\."],
    "Q2 2024": [r"Total shipments down 4 to 7 percent \(234\.3 million tons in 2023\)",
                r"Net earnings attributable to Vulcan of \$0\.95 to \$1\.07 billion",
                r"Adjusted EBITDA between \$2\.00 and \$2\.15 billion"],
    "Q3 2024": [r"Given the decline in shipments to date and continued weather events so far in the fourth quarter, we now expect "
                r"full-year Adjusted EBITDA of approximately \$2 billion\."],
    "Q4 2024": [r"Shipments growth of 3 to 5 percent \(219\.9 million tons in 2024\)",
                r"Freight-adjusted price improvement of 5 to 7 percent \(\$21\.08 in 2024\)",
                r"Net earnings attributable to Vulcan of \$1\.01 to \$1\.17 billion"],
    "Q1 2025": [r"Our execution in the first quarter was strong, and we reiterate our full-year outlook to deliver \$2\.35 to \$2\.55 "
                r"billion of Adjusted EBITDA\."],
    "Q2 2025": [r"Our execution in the first half of the year along with an acceleration in new highway construction activity in our "
                r"markets supports our full-year outlook to deliver \$2\.35 to \$2\.55 billion of Adjusted EBITDA\."],
    "Q3 2025": [r"As a result, we expect to deliver between \$2\.35 and \$2\.45 billion of Adjusted EBITDA in 2025, representing 17 "
                r"percent year-over-year growth at the midpoint\."],
    "Q4 2025": [r"Total shipments up 1 to 3 percent \(226\.8 million tons in 2025\)",
                r"Freight-adjusted price improvement of 4 to 6 percent \(\$21\.98 in 2025\)",
                r"Net earnings attributable to Vulcan of \$1\.1 to \$1\.3 billion",
                r"We expect to deliver between \$2\.4 and \$2\.6 billion of Adjusted EBITDA\."],
    "Q1 2026": [r"We reiterate our full-year outlook to deliver between \$2\.4 and \$2\.6 billion of Adjusted EBITDA\."],
    "Q2 2026": [r"Our aggregates business is executing well, and we reiterate our full-year outlook to deliver between \$2\.4 and \$2\.6 "
                r"billion of Adjusted EBITDA\."],
    "Q3 2026": [r"Backed by our operational and commercial discipline, we expect to deliver approximately \$2\.4 billion in Adjusted "
                r"EBITDA for the full year\."],
}
for p in prints:
    f = F(relmap[p["quarter"]][3], "EX-99*")
    p["components"] = [f.find(r_).strip() for r_ in COMP[p["quarter"]]]

# no release of the range states the year's earnings per diluted share as a range or a figure (asserted on each release's text before
# its forward-looking statement disclaimer), and none withdraws its guidance
eps_guides, withdrawals, guide_words = [], [], []
for p in prints:
    f = F(relmap[p["quarter"]][3], "EX-99*")
    out = re.split(r"FORWARD-LOOKING STATEMENT", f.flat, flags=re.I)[0]
    assert not re.findall(r"(?:expect|reiterate|guidance)[^.]{0,200}?\$(\d+\.\d\d)[^.]{0,30}per diluted share", out), p["quarter"]
    assert not re.search(r"withdraw|not reinstating|suspend", out, re.I), p["quarter"]

# ── net earnings at the Projected (Adjusted) EBITDA midpoint over the release's diluted shares (a point; the KMI and TRGP rule, as for
# 2017 and 2020-2021): every release reconciles one for the year it guides (a Q4 release guides the next year) ──────────────────────
ni_guides = []
for p in prints:
    quarter = p["quarter"]
    fy_ = p["fy"] + (1 if p["q"] == 4 else 0)
    f = F(relmap[quarter][3], "EX-99*")
    k = next(k for k, ln in enumerate(f.lines) if re.fullmatch(rf"{fy_} Projected (Adjusted )?EBITDA", ln))
    hl = f.lines[k]
    G.record(f.files, hl)
    assert not [ln for ln in f.lines if re.fullmatch(rf"{fy_ + 1} Projected (Adjusted )?EBITDA", ln)], (quarter, "a later year's guide")
    nl, nv = f.row(r"^Net earnings attributable to Vulcan \| [\d,]+(\.\d)?$", k)
    el, ev = f.row(r"^Projected EBITDA \| [\d,]+(\.\d)?$", k)
    assert f.index(nl, k) < f.index(el, k) < k + 12, quarter
    ml = [ln for ln in f.lines[k:k + 4] if ln == "Mid-point"]
    if ml:
        G.record(f.files, ml[0])
    ni = nv[0]
    shares = p["raw"]["dil_sh_m"]
    ni_guides.append({"fy": fy_, "published": p["published"], "source": p["source"], "doc": f"{quarter} release",
                      "kind": "ni_point", "ni_m": float(ni), "shares_m": shares,
                      "shares_note": f"the {quarter} release's diluted shares for the quarter, {shares:,.1f}M ('{p['rows']['sh']}')",
                      "quote": f"'{hl}'" + (" 'Mid-point'" if ml else "") + f" '{nl}' '{el}'"})

# ── dividends: the quarterly rate from the first filing that states it (each year's Q1 10-Q) ────────────────────────────────────────
dividends = []
for acc, rate, q_ in (("0001396009-22-000017", 0.40, "Q1 2022"), ("0001396009-23-000013", 0.43, "Q1 2023"),
                      ("0001396009-24-000009", 0.46, "Q1 2024"), ("0001396009-25-000008", 0.49, "Q1 2025"),
                      ("0001628280-26-028318", 0.52, "Q1 2026")):
    s = add_source(("10-Q", q_), acc, f"Vulcan {q_} 10-Q, Vulcan Materials Company (CIK 1396009)",
                   f"the quarterly dividend of ${rate:.2f} a share (the first filing that states the rate)")
    fq = F(acc, "10-Q__*")
    if q_ in ("Q1 2022", "Q1 2023"):
        t = fq.find(rf"Returned capital to shareholders via dividends \(\$[\d.]+ million @ \${rate:.2f} per share versus "
                    rf"\$[\d.]+ million @ \${rate - 0.03:.2f} per share\)")
    else:
        t = fq.find(rf"Cash dividends on common stock ?\(\${rate:.2f}/\${rate - 0.03:.2f} per share, respectively\)")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t}' (the {q_} 10-Q, the first filing that states it)"})
# no earlier filing of the range states each new rate (asserted on every release, 10-K and 10-Q before it)
for d in dividends:
    pat = re.compile(rf"(\${d['quarterly']:.2f}\b|{int(round(d['quarterly'] * 100))} cents)")
    for acc, r_ in ROWS.items():
        if r_[0] in ("8-K", "10-K", "10-Q") and "2021-12-01" <= r_[1][:10] <= CUT and pub(acc)[0] < d["published"]:
            for sub in ("eightk", "tenk", "tenq"):
                p_ = os.path.join(R, sub, acc)
                if os.path.isdir(p_):
                    for fn in os.listdir(p_):
                        if fn.endswith(".rows.txt") and fn.startswith(("EX-99", "10-K", "10-Q", "8-K")):
                            tx = open(os.path.join(p_, fn), encoding="utf-8", errors="replace").read()
                            assert not re.search(rf"dividend[^.]{{0,80}}{pat.pattern}|{pat.pattern}[^.]{{0,40}}per share[^.]{{0,40}}dividend", tx,
                                                 re.I), (d["published"], acc, fn)

# ── assemble: the old sheet, unchanged, plus the new facts ───────────────────────────────────────────────────────────────────────
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for VMC retrospectives (retro/build_vmc.py): Vulcan Materials Company (NYSE: VMC). Generated by "
               "retro/generators/vmc/gen_vmc.py (2008-2009) from the filings of Legacy Vulcan Corp. (CIK 103973) and of its successor "
               "issuer Vulcan Materials Company (CIK 1396009), extended by gen_vmc_1013.py (2010-2013), gen_vmc_1417.py (2014-2017), "
               "gen_vmc_1821.py (2018-2021) and gen_vmc_2226.py (2022-2026); do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["dividends"] += dividends
new["ni_guides"] += ni_guides
for k in old:
    if k not in ("_doc", "sources", "history_vintages", "prints", "dividends", "ni_guides"):
        assert new[k] == old_copy[k], k
for k in ("sources", "history_vintages", "prints", "dividends", "ni_guides"):
    n0 = len(old_copy[k])
    assert (list(new[k].items())[:n0] if isinstance(new[k], dict) else new[k][:n0]) == \
           (list(old_copy[k].items()) if isinstance(old_copy[k], dict) else old_copy[k]), k
for s_ in sources.values():
    assert START <= s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "VMC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_vmc_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
print("year-ago revisions:", regp)
for v in vintages:
    print(v["published"], v["fy_label"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])}, sorted(v["eps_excluded"]),
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["vol_pct"], p["price_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p.get("fy_actual", {}).get("eps"), p["release_time"])
for g in ni_guides:
    print(g["published"], g["fy"], g["ni_m"], g["shares_m"], round(g["ni_m"] / g["shares_m"], 3))
for d in dividends:
    print(d["published"], d["quarterly"])
