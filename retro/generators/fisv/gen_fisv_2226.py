#!/usr/bin/env python3
"""
Extend retro/facts/FISV.json with 2022-2026 (filings accepted 2021-12-19 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_fisv.py, gen_fisv_1013.py, gen_fisv_1417.py and gen_fisv_1821.py (whose helpers it imports): each raw
figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and
change is computed, and every quotation is asserted present in its own filing word for word. Only filings accepted on or before
2026-12-11 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 798354 <dir>
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 2021-12-19 --to 2026-12-14 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 8-A12B 25

    (and the earlier ranges' fetches, for the regression: retro/README.md, "FISV 2018-2021")
    python3 -I retro/generators/fisv/gen_fisv.py --filings <dir> --out <dir>/FISV_0809.json
    python3 -I retro/generators/fisv/gen_fisv_1013.py --filings <dir> --facts-in <dir>/FISV_0809.json --out <dir>/FISV_0813.json
    python3 -I retro/generators/fisv/gen_fisv_1417.py --filings <dir> --facts-in <dir>/FISV_0813.json --out <dir>/FISV_0817.json
    python3 -I retro/generators/fisv/gen_fisv_1821.py --filings <dir> --facts-in <dir>/FISV_0817.json --out <dir>/FISV_0821.json
    python3 -I retro/generators/fisv/gen_fisv_2226.py --filings <dir> --facts-in <dir>/FISV_0821.json [--out retro/facts/FISV.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fisv_2226.json

--facts-in is the 2008-2021 sheet gen_fisv_1821.py writes (default: retro/facts/FISV.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "FISV 2022-2026". This is FISV's last range.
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
import gen_fisv as G  # noqa: E402   (Filing, record, nums, g1, URL, CIK; G.CHECK collects this run's strings)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--filings", required=True)
ap.add_argument("--facts-in")
ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FISV.json"))
A = ap.parse_args()
R = A.filings
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "FISV.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
assert any(s["published"] > "2017-12-31" for s in old["sources"].values()), "--facts-in must hold 2018-2021"
f_ = copy.deepcopy(old)
F = lambda acc, pat="*": G.Filing(R, acc, pat)
sid = {}
ET = ZoneInfo("America/New_York")
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json"), encoding="utf-8"))}   # [filed, acceptance UTC, form, accession, ...]
LAST = "2026-12-11"


def accepted(acc):
    """EDGAR's acceptance time in ET ('YYYY-MM-DD HH:MM') from the index edgar.py wrote."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    return t.strftime("%Y-%m-%d %H:%M")


def counts_from(acc, pub):
    """The 'filed' words: after 16:00 ET counts from the next trading day (pub, given), before 09:30 ET public that day."""
    t = accepted(acc)
    hm = t[11:]
    if hm >= "16:00":
        assert pub > t[:10], (acc, t, pub)
        return f"accepted {t} ET, after the close: counts from {pub}"
    assert pub == t[:10], (acc, t, pub)
    if hm < "09:30":
        return f"accepted {t} ET, before the open: public from {pub}"
    return f"accepted {t} ET, during the session: public from {pub}"


def add_source(key, published, filed, title, acc, supports):
    assert published <= LAST, (key, published)
    n = f"FV{len(f_['sources']) + 1}"
    assert n not in f_["sources"]
    f_["sources"][n] = {"published": published, "filed": filed, "title": title,
                        "url": G.URL.format(cik=G.CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    sid[key] = n
    return n


# ── the 10-Ks: fiscal year -> (accession, the date a fact gets) ──
TENK = {2021: ("0000798354-22-000004", "2022-02-24"), 2022: ("0000798354-23-000004", "2023-02-23"),
        2023: ("0000798354-24-000037", "2024-02-22"), 2024: ("0000798354-25-000047", "2025-02-20"),
        2025: ("0000798354-26-000009", "2026-02-20")}
K = {fy: F(v[0], "10-K__*") for fy, v in TENK.items()}
for fy in sorted(TENK):
    acc, pub = TENK[fy]
    add_source(("10-K", fy), pub, counts_from(acc, pub), f"Fiserv FY{fy} 10-K (CIK 798354)", acc,
               "the statements of income and cash flows (three years; Item 6 reserved) and the segment note; history vintage")

# ── each 10-K's statement of income: three years (Item 6 is '[Reserved]' in every 10-K of the range) ──
STMT = {}
N3 = r"\| \(?[\d,.]+\)? \| \(?[\d,.]+\)? \| \(?[\d,.]+\)?$"
for fy in sorted(TENK):
    f = K[fy]
    assert f.find(r"Item 6\. \[Reserved\]"), fy
    j = next(k for k, ln in enumerate(f.lines) if re.match(r"^Processing and services( \(1\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", ln))
    got = {}
    for k_, r_ in {"ps": r"^Processing and services( \(1\))? " + N3, "rev": r"^Total revenues? " + N3, "oi": r"^Operating income " + N3,
                   "pti": r"^Income before income taxes and (\(loss\) income |\(loss\) |loss |income \(loss\) |income )?from investments? in unconsolidated "
                          r"affiliates? " + N3,
                   "tax": r"^Income tax provision " + N3,
                   "eps": (r"^(Net income attributable to Fiserv, Inc\. per share – diluted|Diluted) \| \d+\.\d\d \| \d+\.\d\d \| "
                           r"\d+\.\d\d$"),
                   "sh": r"^Diluted \| \d[\d,]*\.\d \| \d[\d,]*\.\d \| \d[\d,]*\.\d$"}.items():
        got[k_] = f.row(r_, j)
    STMT[fy] = {k: [x * (1.0 if k in ("sh", "eps") else 1000.0) for x in v[1]] for k, v in got.items()} | {"rows": {k: v[0] for k, v in got.items()}}
    for k_ in ("ps", "rev", "oi", "pti", "tax", "eps", "sh"):
        assert len(STMT[fy][k_]) == 3, (fy, k_)

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each Q4 release's listed per-share items, net of income taxes: every
# reconciling line but the amortization of acquisition-related intangible assets and the non wholly-owned entity activities (the
# amortization at affiliates and minority holders, which recurs) ──
Q4REL = {2021: "0000798354-22-000002", 2022: "0000798354-23-000002", 2023: "0000798354-24-000021", 2024: "0000798354-25-000018",
         2025: "0000798354-26-000006"}
ONE_OFF = {}
for fy, acc in Q4REL.items():
    f = F(acc, "EX-99.1*")
    i = f.index("Adjustments – net of income taxes:") if "Adjustments – net of income taxes:" in f.text else f.index(
        "Adjustments - net of income taxes:")
    e = f.index("Adjusted earnings per share |", i)
    items, rows = [], []
    for ln in f.lines[i + 1:e]:
        lab = ln.split("|")[0].strip()
        if re.match(r"^(Amortization of acquisition-related intangible assets|Non wholly-owned entity activities)", lab):
            continue
        cells = [c.strip() for c in ln.split("|")[1:]]
        v = 0.0 if cells[2] == "—" else G.nums("x | " + cells[2])[0]
        items.append((re.sub(r" \d+$", "", lab), v))
        rows.append(G.Filing.exact(f, ln))
    gaap = STMT[fy]["eps"][0] if fy in STMT else None
    net = round(sum(v for _, v in items), 2)
    ONE_OFF[fy] = {"items": items, "net": net, "rows": rows}
for fy in ONE_OFF:
    eps = STMT[fy]["eps"][0]
    without = eps + ONE_OFF[fy]["net"]
    assert abs(ONE_OFF[fy]["net"]) < without / 2, (fy, "a year meets the AAPL FY2002 test or its mirror: decide its encoding first")
    ONE_OFF[fy]["without"] = round(without, 2)

# ── the 2022-2026 history vintages: three statement years each; years before them carried from the latest earlier vintage with their
# own sources (so the builder's on_basis restates the ones published before the 2013 and 2018 splits) ──
vintages = f_["history_vintages"]
BIZ = r"Fiserv, Inc\. is a leading global provider of payments and financial services technology solutions\."
SEG = {  # the segment note's total revenue rows: the year, then the year before; names in the columns' order (before Corporate and Other)
    2021: (["Acceptance", "Fintech", "Payments"], r"^Total revenue \| 6,479 \| 3,022 \| 5,833 \| 892 \| 16,226$",
           r"^Total revenue \| 5,522 \| 2,901 \| 5,504 \| 925 \| 14,852$", "segment total revenues before Corporate and Other"),
    2022: (["Acceptance", "Fintech", "Payments"], r"^Total revenue \| 7,292 \| 3,170 \| 6,262 \| 1,013 \| 17,737$",
           r"^Total revenue \| 6,479 \| 3,022 \| 5,833 \| 892 \| 16,226$", "segment total revenues before Corporate and Other"),
    2023: (["Acceptance", "Fintech", "Payments"], r"^Total revenue \| 8,132 \| 3,171 \| 6,696 \| 1,094 \| 19,093$",
           r"^Total revenue \| 7,292 \| 3,170 \| 6,262 \| 1,013 \| 17,737$", "segment total revenues before Corporate and Other"),
    2024: (["Merchant", "Financial"], r"^Reportable segment revenue \| 9,631 \| 9,477 \| 19,108$",
           r"^Reportable segment revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$", "reportable segment revenue before Corporate and Other"),
    2025: (["Merchant", "Financial"], r"^Reportable segment revenue \| 10,140 \| 9,664 \| 19,804$",
           r"^Reportable segment revenue \| 9,631 \| 9,477 \| 19,108$", "reportable segment revenue before Corporate and Other"),
}
VENDORS = r"In addition, we compete with vendors that offer similar transaction processing products and services to financial institutions\."
OWN_OFFER = (r"account processing and digital banking solutions; card issuer processing and network services; payments; e-commerce; merchant "
             r"acquiring and processing; and the Clover® cloud-based point-of-sale")
AI_RISK = (r"If we fail to keep pace with technological change, including as a result of artificial intelligence, we could lose clients or "
           r"have trouble attracting new clients(, and our ability to grow may be limited)?\.")
AI_COMP = (r"In addition, (our )?competitors and other third parties may incorporate artificial intelligence into (their )?products and "
           r"offerings more quickly or more successfully than (us|we do), which could impair our ability to compete effectively and adversely "
           r"affect our results of operations\.")
AI_OWN = {2023: r"We currently use AI in a variety of ways, including to enable higher quality customer service experiences, platform "
                r"analytics, and fraud mitigation across a number of solutions\.",
          2024: r"We currently use AI in a variety of ways, including to enable higher quality customer service experiences, platform "
                r"analytics, and fraud mitigation across a number of solutions\.",
          2025: r"We are embedding artificial intelligence \(“AI”\) capabilities in our account processing solutions, led by Finxact\."}
CRYPTO_Q = r"Stablecoins and cryptocurrencies may also become more widely used as digital currencies provide increased accessibility and efficiency\."
CRYPTO_OWN = (r"We are building our stablecoin capabilities with the launch of FIUSD, embedded within our existing banking and payments ecosystem, "
              r"which allows customers access to more efficient and interoperable digital asset service\.")
LISTED = {2021: r"Our common stock is traded on the NASDAQ Global Select Market under the symbol “FISV\.”",
          2022: r"Our common stock is traded on the NASDAQ Global Select Market under the symbol “FISV\.”",
          2023: r"Our common stock is traded on the New York Stock Exchange \(“NYSE”\) under the symbol “FI\.”",
          2024: r"Our common stock is traded on the New York Stock Exchange \(“NYSE”\) under the symbol “FI\.”",
          2025: r"Our common stock is traded on the NASDAQ Global Select Market \(“NASDAQ”\) under the ticker symbol “FISV\.”"}
one_off_txt = lambda y: (f"{y}'s listed items, net ${ONE_OFF[y]['net']:.2f} a share ("
                         + ", ".join(f"{n.lower()} {v:+.2f}" for n, v in ONE_OFF[y]["items"] if v)
                         + f") against ${ONE_OFF[y]['without']:.2f} without them")
for fy in sorted(TENK):
    f = K[fy]
    prev = vintages[-1]
    me = sid[("10-K", fy)]
    S = STMT[fy]
    eps, esrc, rev, rsrc, sh, ssrc, shp = {}, {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if y in (fy, fy - 1, fy - 2):
            k = fy - y
            eps[ys], esrc[ys] = S["eps"][k], me
            rev[ys], rsrc[ys] = round(S["rev"][k] / 1e6, 6), me
            sh[ys], ssrc[ys] = round(S["sh"][k], 3), me
            if ys in prev["eps_normalized"] and prev["eps_sources"][ys] == prev["sources"][0]:
                assert abs(prev["eps_normalized"][ys] - eps[ys]) < 1e-9, (fy, ys, "a statement year differs from the year before's 10-K")
        else:
            eps[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
            if ys in prev.get("shares_published_m", {}):
                shp[ys] = prev["shares_published_m"][ys]
    cfo_l, cfo = f.row(r"^Net cash provided by operating activities( from continuing operations)? \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    k0 = f.lines.index(cfo_l)
    capex_l, capex = f.row(r"^Capital expenditures, including capitalized software and other intangibles \| \(", k0)
    buy_l, buy = f.row(r"^Purchases of treasury stock, including employee shares withheld for tax obligations \| \(", k0)
    cfo, capex, buy = cfo[0], capex[0], buy[0]
    for w in (r"\bcyclical\b", r"\boffshore\b", r"Infosys", r"streaming", r"television", r"cord[- ]cutting", r"climate", r"greenhouse",
              r"carbon", r"\boil\b", r"fossil", r"electric vehicle", r"\bEVs?\b", r"generative", r"GLP-?1", r"obesity", r"weight[- ]loss",
              r"blockchain", r"distributed ledger", r"bitcoin"):
        assert not re.search(w, f.flat, re.I), (fy, "the 10-K uses a theme's word: read it first", w)
    has_crypto = bool(re.search(r"crypto|stablecoin|digital currenc|digital asset|virtual currenc", f.flat, re.I))
    assert has_crypto == (fy == 2025), (fy, "crypto words: read them first")
    has_ai = bool(re.search(r"artificial intelligence|\bAI\b", f.flat))
    assert has_ai == (fy >= 2023), (fy, "AI words: read them first")
    why = (f"'{f.find(BIZ)}' (the FY{fy} 10-K's own words); the FY{fy} 10-K does not use the word cyclical: DURABLE (the MU, CAT "
           "and TMO rule; label only)")
    cq = f.find(r"Our principal competitors include [^.]*\.")
    vq = f.find(VENDORS)
    offshore = {"competitors_quote": cq,
                "absent": (f"the FY{fy} 10-K does not use the word offshore and names no offshore or Indian provider among its competitors "
                           f"(the sentence that named Infosys Ltd. in the FY2017-FY2020 10-Ks now names none: '{vq}')")}
    own = f.find(OWN_OFFER)
    cloud = {"absent": (f"the FY{fy} 10-K names cloud only as Fiserv's own offering or delivery ('{own}'), never as a competitor or a "
                        f"shift away from its hosted processing (its competitors: '{cq}')")}
    if fy >= 2023:
        ar = f.find(AI_RISK)
        ao = f.find(AI_OWN[fy])
        ac = f.find(AI_COMP) if fy >= 2024 else None
        genai = {"absent": (f"the FY{fy} 10-K names artificial intelligence as Fiserv's own tool ('{ao}') and as part of the pace of "
                            f"technological change ('{ar}')"
                            + (f" that competitors may adopt faster ('{ac}')" if ac else "")
                            + ", never as a substitute for the processing it sells or as a shift of its clients' work away from it"),
                 "own": ao, "risk": ar}
        if ac:
            genai["competitors"] = ac
    else:
        genai = {"absent": f"the FY{fy} 10-K does not use the words artificial intelligence, AI or generative"}
    crypto = None
    if has_crypto:
        crypto = {"quote": f.find(CRYPTO_Q), "own_quote": f.find(CRYPTO_OWN)}
    ecom = (f"out of scope: Fiserv is a payments and financial services technology provider, not a physical retailer, mall, grocer or "
            f"distributor; the FY{fy} 10-K names e-commerce as a service Fiserv itself provides ('{own}'), which serves online and "
            "physical sales alike")
    theme_notes = {
        "ECOMMERCE": ecom,
        "STREAMING": (f"out of scope: Fiserv owns no linear TV network or pay-TV bundle; the FY{fy} 10-K does not use the words streaming, "
                      "television or cord-cutting"),
        "ENERGY_TRANSITION": (f"out of scope: Fiserv holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K does not use the "
                              "words climate, greenhouse, carbon, oil or fossil"),
        "EV": (f"out of scope: Fiserv makes no vehicles, powertrains or auto parts and sells no fuel; the FY{fy} 10-K does not use the words "
               "electric vehicle"),
        "CRYPTO": ((f"in scope (Fiserv processes payments and runs debit networks for banks and merchants) and on the watch list, "
                    f"company-acknowledged: the FY{fy} 10-K says '{crypto['quote']}' and names a stablecoin offering of Fiserv's own "
                    f"('{crypto['own_quote']}'): a factor pair that nets to zero (the V, MA and PYPL encoding), no market read")
                   if crypto else
                   (f"in scope (Fiserv processes payments and runs debit networks for banks and merchants) but off the watch list: the "
                    f"FY{fy} 10-K does not use the words crypto, cryptocurrency, stablecoin, digital currency, digital asset, blockchain, "
                    "distributed ledger or bitcoin (the SCHW and MNST rule: no filing names it)")),
        "GENAI": (f"in scope (its scope names IT services and BPO hours, which covers Fiserv's outsourced account and transaction processing "
                  f"for financial institutions: the OFFSHORE and CLOUD reading, the IBM encoding) and on the watch list, not "
                  f"company-acknowledged: {genai['absent']}; label only, no factor"),
        "GLP1": (f"out of scope: Fiserv sells no snacks, beverages or medical devices; the FY{fy} 10-K does not use the words GLP-1, obesity "
                 "or weight-loss"),
    }
    names, cur_l, pri_l, gb = SEG[fy]
    gl = [f.row(cur_l)[0]]
    i_cur = f.lines.index(gl[0])
    gl.append(f.row(pri_l, i_cur + 1)[0] if fy >= 2024 else f.row(pri_l)[0])
    cur = G.nums(gl[0])
    pri = G.nums(gl[1])
    groups = [[n_, round(cur[k] / 1000, 4), G.g1(pri[k], cur[k])] for k, n_ in enumerate(names)]
    basis = f"FY{fy % 100:02d} {gb} (the FY{fy} 10-K's segment note)"
    rv_, oi_, pt_, ps_ = S["rev"], S["oi"], S["pti"], S["ps"]
    tx = abs(S["tax"][0])
    nd = f.find(r"We have never paid dividends on our common stock,? and we do not anticipate paying dividends in the foreseeable future\.")
    lq = f.find(LISTED[fy])
    spans = []
    for y in sorted(esrc):
        k_ = esrc[y]
        if spans and spans[-1][2] == k_:
            spans[-1][1] = y
        else:
            spans.append([y, y, k_])
    src_title = lambda s_: f_["sources"][s_]["title"].replace("Fiserv ", "the ").replace(" (CIK 798354)", "")
    tests = "; ".join(one_off_txt(y) for y in range(2021, fy + 1))
    norm_txt = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                + "; ".join((f"{a}-{b}" if a != b else a) + f" {src_title(k_)}" for a, b, k_ in spans)
                + f"; the FY{fy} 10-K reserves Item 6, so its statement of income's three years, on the 2018 two-for-one split's basis, "
                  "the earlier ones as their own filings published them; net income per diluted share where a table reports no continuing "
                  "figure, to FY2003: seams as published, the dispositions of each filing in its own years); the company's adjusted EPS "
                  "removes the recurring amortization of acquisition-related intangible assets, so GAAP stands; no year of "
                  f"{fy - 9}-{fy} meets the AAPL FY2002 test or its mirror (the largest listed items of the earlier years, 2008's loss on "
                  "the sale of businesses, 2011's and 2015's losses on early debt extinguishment, 2013's and 2016's StoneRiver gains, "
                  "2017's discrete tax benefits, 2018's Lending Solutions gain and 2019's and 2020's First Data merger costs, are each "
                  f"under half their years' EPS; {tests}: each a net per-share figure from the Q4 release's reconciliation, net of income "
                  "taxes, the amortization lines left in as recurring)")
    v = {
        "published": TENK[fy][1], "sources": [me], "company": "Fiserv, Inc.",
        "exchange": "Nasdaq" if fy in (2021, 2022, 2025) else "NYSE", "symbol": "FISV" if fy in (2021, 2022, 2025) else "FI",
        "business_line": ("payments and financial services technology: account processing and digital banking, card issuer processing "
                          "and network services, payments, merchant acquiring, e-commerce and the Clover point-of-sale platform"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc, "shares_published_m": shp,
        "pe_window_start": f"{fy - 9}-01-01",
        "prev_fy_op_margin": round(oi_[0] / rv_[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi_[0] / 1000:,.1f}M / total revenue ${rv_[0] / 1000:,.1f}M (FY{fy} 10-K)",
        "check_pretax_margin": round(pt_[0] / rv_[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes and income from investments in unconsolidated affiliates / total revenue",
        "tax_rate": round(tx / pt_[0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax provision ${tx / 1000:,.1f}M / pre-tax income ${pt_[0] / 1000:,.1f}M",
        "prev_fy_sales_growth": G.g1(rv_[1], rv_[0]), "prev_fy_ps_growth": G.g1(ps_[1], ps_[0]),
        "normalization": norm_txt,
        "shares_note": ("diluted weighted-average shares, millions (each year from the latest statement of income that reports it; the "
                        "FY1999 and FY2000 statements' counts times 1.5 for the 2001 three-for-two split; counts published before the "
                        "2013 and 2018 two-for-one splits as published, restated by the builder; the First Data merger shares in from 2019, "
                        "as published)"),
        "margin_signal_name": "Operating margin change (GAAP)", "kind": "DURABLE",
        "kind_text": "A payments and financial-institution processor",
        "why": why, "offshore": offshore, "cloud": cloud, "genai": genai, "theme_notes": theme_notes,
        "groups": groups, "groups_basis": basis, "group_rows": gl,
        "fcf_b": round((cfo + capex) / 1000, 3),
        "revenue_note": ("total revenues, each year from the latest filing that reports them ('Revenues' to FY2001, without customer "
                         "reimbursements; 'Total revenues' from the FY2002 statement of income, which adds the reimbursements back to 2000 "
                         "under EITF 01-14: a seam between 1999 and 2000, as published; 'Total revenue' from the FY2010 10-K; First Data from "
                         "its 2019-07-29 acquisition, as published)"),
        "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${cfo:,.1f}M less capital expenditures ${-capex:,.1f}M (the statement of "
                    "cash flows)",
        "cash_return_text": f"purchases of treasury stock ${-buy:,.1f}M in {fy} (the statement of cash flows); no dividend",
        "rows": {"cfo": cfo_l, "capex": capex_l, "buy": buy_l, "tax": S["rows"]["tax"], "stmt": list(S["rows"].values()),
                 "one_off": ONE_OFF[fy]["rows"]},
        "split_note": prev["split_note"],
        "carried_from": prev["published"],
        "no_dividend_quote": nd,
        "listing_quote": lq,
    }
    if crypto:
        v["crypto"] = crypto
    vintages.append(v)

# ── the listings: Nasdaq: FISV to 2023-06-06, NYSE: FI from 2023-06-07, Nasdaq: FISV again from 2025-11-11 (each 8-K's Item 3.01) ──
L1 = "0001193125-23-154199"
l1 = F(L1, "8-K__*")
s1 = add_source("nyse", "2023-05-26", counts_from(L1, "2023-05-26"),
                "Fiserv 8-K: transfer of the listing of the common stock from Nasdaq to the NYSE (Items 3.01 and 7.01)", L1,
                "the listing of the common stock on the NYSE under the symbol FI from the market open on or about 2023-06-07")
q1 = l1.find(r"The Company expects the listing and trading of its Common Stock on Nasdaq to cease at the close of trading on or about June 6, "
             r"2023, and the listing and trading of its Common Stock on the NYSE to begin at market open on or about June 7, 2023\.")
q1b = l1.find(r"The Common Stock has been approved for listing on the NYSE, where it will trade under the symbol “FI”\.")
f_["listings"].append({"symbol": "FI", "exchange": "NYSE", "published": "2023-05-26", "effective": "2023-06-07", "source": s1,
                       "note": f"Fiserv, Inc. (NYSE: FI): '{q1}' '{q1b}' (the 8-K of 2023-05-25, effective on the date it announces)"})
L2 = "0001193125-25-254670"
l2 = F(L2, "8-K__*")
s2 = add_source("nasdaq", "2025-10-29", counts_from(L2, "2025-10-29"),
                "Fiserv 8-K: transfer of the listing of the common stock from the NYSE to Nasdaq (Items 3.01 and 5.02)", L2,
                "the listing of the common stock on Nasdaq under the symbol FISV from the market open on or about 2025-11-11")
q2 = l2.find(r"It is expected that listing and trading of the Common Stock and the Notes on the NYSE will end at market close on or about "
             r"November 10, 2025, and that trading will begin on Nasdaq at market open on or about November 11, 2025\.")
q2b = l2.find(r"The Common Stock and the Notes have been approved for listing on Nasdaq, where they will trade under the symbols, “FISV”")
f_["listings"].append({"symbol": "FISV", "exchange": "Nasdaq", "published": "2025-10-29", "effective": "2025-11-11", "source": s2,
                       "note": f"Fiserv, Inc. (Nasdaq: FISV): '{q2}' '{q2b}' (the 8-K of 2025-10-29, effective on the date it announces)"})

# ── the quarterly releases (8-K Item 2.02, Exhibit 99.1): all accepted before the open, each public on its own day ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 print (early February)", 4: "Q1 print (late April)"}
REL = [  # quarter, fy, q, accession, published
    ("Q4 2021", 2021, 4, "0000798354-22-000002", "2022-02-08"), ("Q1 2022", 2022, 1, "0000798354-22-000006", "2022-04-27"),
    ("Q2 2022", 2022, 2, "0000798354-22-000013", "2022-07-26"), ("Q3 2022", 2022, 3, "0000798354-22-000017", "2022-10-27"),
    ("Q4 2022", 2022, 4, "0000798354-23-000002", "2023-02-07"), ("Q1 2023", 2023, 1, "0000798354-23-000006", "2023-04-25"),
    ("Q2 2023", 2023, 2, "0000798354-23-000012", "2023-07-26"), ("Q3 2023", 2023, 3, "0000798354-23-000016", "2023-10-24"),
    ("Q4 2023", 2023, 4, "0000798354-24-000021", "2024-02-06"), ("Q1 2024", 2024, 1, "0000798354-24-000098", "2024-04-23"),
    ("Q2 2024", 2024, 2, "0000798354-24-000154", "2024-07-24"), ("Q3 2024", 2024, 3, "0000798354-24-000188", "2024-10-22"),
    ("Q4 2024", 2024, 4, "0000798354-25-000018", "2025-02-05"), ("Q1 2025", 2025, 1, "0000798354-25-000102", "2025-04-24"),
    ("Q2 2025", 2025, 2, "0000798354-25-000161", "2025-07-23"), ("Q3 2025", 2025, 3, "0000798354-25-000168", "2025-10-29"),
    ("Q4 2025", 2025, 4, "0000798354-26-000006", "2026-02-10"), ("Q1 2026", 2026, 1, "0000798354-26-000014", "2026-05-05"),
    ("Q2 2026", 2026, 2, "0000798354-26-000028", "2026-08-06"), ("Q3 2026", 2026, 3, "0000798354-26-000039", "2026-11-03"),
]
relmap = {x[0]: x for x in REL}
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
PTI = (r"^Income (\(loss\) )?before income taxes ?and ?.{0,20}?from investments? in unconsolidated affiliates?( \d)? \| \(?[\d,]+")
EPS_ROW = r"^GAAP earnings (\(loss\) )?per share attributable to Fiserv [-–—] diluted \| \(?\d+\.\d\d"
TAX = r"^Income tax provision( \(\d\))? \| \(?[\d,]+"
SCOPE = ("total company, 'organic revenue growth' as the release's table states it (the company's organic measure, formerly called internal "
         "revenue growth: adjusted revenue excluding currency, acquisitions, dispositions and postage reimbursements)")


def pct_cell(c):
    c = c.strip()
    if c in ("—", "—%"):
        return 0.0
    m = re.fullmatch(r"(\()?(\d+(?:\.\d)?)\)?%", c)
    assert m, c
    return -float(m.group(2)) if m.group(1) else float(m.group(2))


for quarter, fy, q, acc, pub in REL:
    f = F(acc, "EX-99.1*")
    timing = counts_from(acc, pub)
    assert "before the open" in timing, (quarter, timing)
    src = add_source(("rel", quarter), pub, timing, f"Fiserv {quarter} results (8-K Item 2.02, Exhibit 99.1)", acc,
                     f"{quarter}: processing and services and total revenue, operating income, pre-tax income, diluted EPS and shares, "
                     "organic revenue growth" + (", the full year" if q == 4 else "") + ", the outlook")
    assert re.search(r"(Fourth|First|Second|Third) Quarter", f.text) and f"{fy}" in f.text
    i0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^(Fiserv, Inc\. )?Condensed Consolidated Statements of Income", ln))
    rows, v = {}, {}
    for k, r_ in {"ps": r"^Processing and services \| [\d,]+", "rev": r"^Total revenues? \| [\d,]+",
                  "oi": r"^Operating income( \(loss\))? \| \(?[\d,]+", "pti": PTI, "eps": EPS_ROW,
                  "sh": r"^Diluted shares used in computing earnings( \(loss\))? per share( attributable to Fiserv)? \|"}.items():
        rows[k], v[k] = f.row(r_, i0)
    ig = next(i for i, ln in enumerate(f.lines) if re.match(r"^Organic Revenue( Growth)? 1 \|", ln))
    tc = next(i for i in range(ig, ig + 4) if f.lines[i] == "Total Company")
    il, _ = f.row(r"^Organic revenue \| [\d,]+ \| [\d,]+ \| ", tc)
    ival = pct_cell(il.split("|")[3])
    rows["internal"] = il
    raw = {"ps_m": v["ps"][0], "ps_prior_m": v["ps"][1], "rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "oi_m": v["oi"][0],
           "oi_prior_m": v["oi"][1], "pti_m": v["pti"][0], "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0], "internal_pct": ival}
    assert raw["eps_q_prior"] != 0
    eps_pct = round((raw["eps_q"] - raw["eps_q_prior"]) / abs(raw["eps_q_prior"]) * 100 + 0.0, 1)
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "release_time": "8-K " + timing,
         "raw": raw, "rows": rows, "internal_scope": SCOPE,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": G.g1(raw["rev_prior_m"], raw["rev_m"]),
         "ps_pct": G.g1(raw["ps_prior_m"], raw["ps_m"]), "internal_pct": ival,
         "eps_pct": eps_pct,
         "opm": mg(raw["oi_m"], raw["rev_m"]),
         "opm_bp": round((mg(raw["oi_m"], raw["rev_m"]) - mg(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": NEXT[q]}
    p["sales_note"] = (f"total revenue ${raw['rev_m']:,.1f}M vs ${raw['rev_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%), "
                       f"processing and services ${raw['ps_m']:,.1f}M vs ${raw['ps_prior_m']:,.1f}M ({p['ps_pct']:+.1f}%)")
    p["seg_note"] = f"organic revenue growth {ival:+g}% as stated ({SCOPE}; the release's table: '{il}')"
    p["margin_note"] = (f"operating {'loss' if raw['oi_m'] < 0 else 'margin'} {p['opm']:.2f}% of total revenue ({p['opm_bp']:+.0f}bp), "
                        f"pre-tax income ${raw['pti_m']:,.1f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    if quarter == "Q3 2026":    # the goodwill impairment in operating income, as published
        gi = f.row(r"^Goodwill impairment \| 6,452 \| — \| 6,452 \| —$", i0)[0]
        p["margin_note"] += f" (the quarter's non-cash goodwill impairment in operating income, as published: '{gi}')"
    p["eps_note"] = (f"GAAP diluted {'loss' if raw['eps_q'] < 0 else 'EPS'} attributable to Fiserv (no discontinued operations, so the figure "
                     f"from continuing operations) ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f} (GAAP)")
    if q == 4:
        tl, tv = f.row(TAX, i0)
        yr = {k: v[k][2] for k in ("ps", "rev", "oi", "pti", "sh")}
        yp = {k: v[k][3] for k in ("ps", "rev", "sh")}
        tax = abs(tv[2])
        assert abs(v["eps"][2] - STMT[fy]["eps"][0]) < 1e-9 and abs(yr["rev"] * 1000 - STMT[fy]["rev"][0]) < 1e-3, (quarter, "the 10-K's year")
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": v["eps"][2], "revenue_usd_b": round(yr["rev"] / 1000, 6),
            "diluted_shares_m": round(yr["sh"], 3), "margin": mg(yr["oi"], yr["rev"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.1f}M / total revenue ${yr['rev']:,.1f}M ({quarter} release)",
            "pretax_margin": mg(yr["pti"], yr["rev"]), "tax_rate": round(tax / yr["pti"], 4),
            "tax_note": f"FY{fy % 100:02d} income tax provision ${tax:,.1f}M / pre-tax income ${yr['pti']:,.1f}M ({quarter} release)",
            "sales_growth": G.g1(yp["rev"], yr["rev"]), "ps_growth": G.g1(yp["ps"], yr["ps"]),
            "note": f"the {quarter} release's full year: GAAP diluted EPS attributable to Fiserv ${v['eps'][2]:.2f}, total revenue "
                    f"${yr['rev']:,.1f}M, {yr['sh']:,.3f}M diluted shares (GAAP; the 10-K replaces them)",
            "prior": {"fy": fy - 1, "eps": v["eps"][3], "revenue_usd_b": round(yp["rev"] / 1000, 6), "diluted_shares_m": round(yp["sh"], 3)}}
        p["rows"]["tax"] = tl
        f_["restatements"].append({"published": pub, "source": src, "doc": f"{quarter} release", "eps": {str(fy - 1): v["eps"][3]},
                                   "revenue_usd_b": {str(fy - 1): round(yp["rev"] / 1000, 6)},
                                   "diluted_shares_m": {str(fy - 1): round(yp["sh"], 3)},
                                   "why": "the year-ago column as the release publishes it"})
    f_["prints"].append(p)

# ── two more 8-Ks with an outlook: the investor conference schedules of 2023-11-15 (Item 2.02: the preliminary 2024 organic revenue
# growth outlook; no statement of income, so no print) and the leadership 8-K of 2026-06-15 (Item 7.01: the 2026 outlook reaffirmed) ──
IC = "0001193125-23-277510"
icf = F(IC, "8-K__*")
ic_src = add_source(("rel", "ic 2023"), "2023-11-15", counts_from(IC, "2023-11-15"),
                    "Fiserv 8-K of 2023-11-15: expected segment realignment and organic revenue growth outlook (Items 2.02 and 8.01)", IC,
                    "the preliminary 2024 organic revenue growth outlook (total company); the medium-term 2025-2026 outlook, multi-year, unused")
relmap["ic 2023"] = ("investor conference 8-K of 2023-11-15", 2024, None, IC, "2023-11-15")
LD = "0001193125-26-270336"
ldf = F(LD, "EX-99.1*")
ld_src = add_source(("rel", "ld 2026"), "2026-06-15", counts_from(LD, "2026-06-15"),
                    "Fiserv 8-K of 2026-06-15: leadership transition and the 2026 outlook reaffirmed (Items 5.02 and 7.01, Exhibit 99.1)", LD,
                    "the 2026 organic revenue growth outlook reaffirmed")
relmap["ld 2026"] = ("8-K of 2026-06-15", 2026, None, LD, "2026-06-15")

# ── EPS: every range of 2022-2026 is the adjusted EPS (it removes the recurring amortization of acquisition-related intangible
# assets): display only, no field (the 2008-2021 reading); no GAAP EPS range is given ──
WHY = (r"Examples of non-cash or other items may include, but are not limited to, [^.]*non-cash intangible asset amortization expense "
       r"associated with acquisitions[^.]*\.")
OUT = {  # the outlook sentence of each release: fiscal year, organic revenue growth range, adjusted EPS range, the sentence
    "Q4 2021": (2022, [7, 9], [6.40, 6.55], r"Fiserv expects organic revenue growth of 7% to 9% and adjusted earnings per share in a range of "
                                             r"\$6\.40 to \$6\.55, representing growth of 15% to 17%, for 2022\."),
    "Q1 2022": (2022, [7, 9], [6.40, 6.55], r"Fiserv continues to expect organic revenue growth of 7% to 9% and adjusted earnings per share in a "
                                             r"range of \$6\.40 to \$6\.55, representing growth of 15% to 17%, for 2022\."),
    "Q2 2022": (2022, [9, 11], [6.45, 6.55], r"Fiserv raises full year 2022 outlook and now expects organic revenue growth of 9% to 11% and "
                                              r"adjusted earnings per share of \$6\.45 to \$6\.55, representing growth of 16% to 17%\."),
    "Q3 2022": (2022, [11, 11], [6.48, 6.55], r"Fiserv raises full year 2022 outlook and now expects organic revenue growth of 11% and adjusted "
                                               r"earnings per share of \$6\.48 to \$6\.55, representing growth of 16% to 17%\."),
    "Q4 2022": (2023, [7, 9], [7.25, 7.40], r"Fiserv expects organic revenue growth of 7% to 9% and adjusted earnings per share of \$7\.25 to "
                                             r"\$7\.40, representing growth of 12% to 14%, for 2023\."),
    "Q1 2023": (2023, [8, 9], [7.30, 7.40], r"Fiserv raises full year 2023 outlook and now expects organic revenue growth of 8% to 9% and "
                                             r"adjusted earnings per share of \$7\.30 to \$7\.40, representing growth of 12% to 14%\."),
    "Q2 2023": (2023, [9, 11], [7.40, 7.50], r"Fiserv raises full year 2023 outlook and now expects organic revenue growth of 9% to 11% and "
                                              r"adjusted earnings per share of \$7\.40 to \$7\.50, representing growth of 14% to 16%\."),
    "Q3 2023": (2023, [11, 11], [7.47, 7.52], r"Fiserv raises full year 2023 outlook and now expects organic revenue growth of 11% and adjusted "
                                               r"earnings per share growth of 15% to 16%, a range of \$7\.47 to \$7\.52 per share\."),
    "Q4 2023": (2024, [15, 17], [8.55, 8.70], r"Fiserv expects organic revenue growth of 15% to 17% and adjusted earnings per share of \$8\.55 "
                                               r"to \$8\.70, representing growth of 14% to 16%, for 2024\."),
    "Q1 2024": (2024, [15, 17], [8.60, 8.75], r"Fiserv continues to expect organic revenue growth of 15% to 17% and raises adjusted earnings per "
                                               r"share outlook to \$8\.60 to \$8\.75, representing growth of 14% to 16%, for 2024\."),
    "Q2 2024": (2024, [15, 17], [8.65, 8.80], r"Fiserv continues to expect organic revenue growth of 15% to 17% and raises adjusted earnings per "
                                               r"share outlook to \$8\.65 to \$8\.80, representing growth of 15% to 17%, for 2024\."),
    "Q3 2024": (2024, [16, 17], [8.73, 8.80], r"Fiserv raises organic revenue growth outlook to 16% to 17% and adjusted earnings per share "
                                               r"outlook to \$8\.73 to \$8\.80, representing growth of 16% to 17%, for 2024\."),
    "Q4 2024": (2025, [10, 12], [10.10, 10.30], r"Fiserv expects organic revenue growth of 10% to 12% and adjusted earnings per share of "
                                                 r"\$10\.10 to \$10\.30, representing growth of 15% to 17%, for 2025\."),
    "Q1 2025": (2025, [10, 12], [10.10, 10.30], r"Fiserv continues to expect organic revenue growth of 10% to 12% and adjusted earnings per share "
                                                 r"of \$10\.10 to \$10\.30, representing growth of 15% to 17%, for 2025\."),
    "Q2 2025": (2025, [10, 10], [10.15, 10.30], r"Fiserv refines organic revenue growth outlook to approximately 10% and adjusted earnings per "
                                                 r"share to \$10\.15 to \$10\.30, representing growth of 15% to 17%, for 2025\."),
    "Q3 2025": (2025, [3.5, 4], [8.50, 8.60], r"Fiserv now expects organic revenue growth of 3\.5 to 4% and adjusted earnings per share of "
                                               r"\$8\.50 to \$8\.60 for 2025\."),
    "Q4 2025": (2026, [1, 3], [8.00, 8.30], r"Fiserv expects organic revenue growth of 1% to 3% and adjusted earnings per share of \$8\.00 to "
                                             r"\$8\.30 for 2026\."),
    "Q1 2026": (2026, [1, 3], [8.00, 8.30], r"Fiserv continues to expect organic revenue growth of 1% to 3% and adjusted earnings per share of "
                                             r"\$8\.00 to \$8\.30 for 2026\."),
    "ld 2026": (2026, [1, 3], None, r"Fiserv continues to expect organic revenue growth of 1% to 3% and adjusted earnings per share of "
                                    r"\$8\.00 to \$8\.30 for 2026\."),
    "Q2 2026": (2026, [-1, 0], [7.20, 7.40], r"Fiserv now expects organic revenue outlook for 2026 of \(1%\) to 0% and adjusted earnings per "
                                              r"share outlook of \$7\.20 to \$7\.40\."),
    "Q3 2026": (2026, [-1, 0], [7.20, 7.40], r"Fiserv continues to expect organic revenue outlook of \(1%\) to 0% and adjusted earnings per "
                                              r"share of \$7\.20 to \$7\.40 for 2026\."),
}
ORG = ("organic revenue growth (the company's organic measure, formerly called internal revenue growth: adjusted revenue growth excluding "
       "currency, acquisitions, dispositions and postage reimbursements)")
for qtr, (gfy, rg, ea, rx) in OUT.items():
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    doc = relmap[qtr][0] if qtr == "ld 2026" else f"{qtr} release"
    f_["rev_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": doc, "kind": "fy",
                             "quarter": None, "rev_growth": rg, "quote": qt,
                             "basis": ORG + ("; a point" if rg[0] == rg[1] else "")
                             + ("; a reaffirmation of the Q1 2026 release's outlook" if qtr == "ld 2026" else "")})
    if ea:
        assert all(f"${x:.2f}" in qt for x in ea), (qtr, qt)
        f_["adj_eps_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "doc": doc,
                                     "eps_adj": ea, "quote": qt, "adj_why": f.find(WHY)})
# the investor conference 8-K's preliminary 2024 outlook (total company), an outlook for the next year (the 2013 and 2019 preliminary
# reading): the Q4 2023 release gives FY2024's range before FY2024 is the current year
icq = icf.exact("Total Company | 11% - 13% | 9% - 12%")
ich = icf.find(r"In addition, the Company is providing anticipated new segment organic revenue growth outlook for 2024-2026, as follows:")
f_["rev_guides"].append({"fy": 2024, "published": "2023-11-15", "source": ic_src, "doc": "investor conference 8-K of 2023-11-15",
                         "kind": "fy", "quarter": None, "rev_growth": [11, 13], "quote": f"{ich} '{icq}' (the 'Preliminary Outlook 2024' column)",
                         "basis": ORG + "; preliminary, the medium-term 2025-2026 column (9% - 12%) multi-year and unused"})
f_["rev_guides"].sort(key=lambda g: g["published"])
f_["adj_eps_guides"].sort(key=lambda g: g["published"])

# ── no dividend (each 10-K repeats it) ──
for k, fy in enumerate(sorted(TENK)):
    f_["dividends"].append({"published": TENK[fy][1], "quarterly": 0.0, "source": sid[("10-K", fy)],
                            "note": f"no dividend: '{vintages[-5 + k]['no_dividend_quote']}' (the FY{fy} 10-K)"})

f_["_doc"] = ("Point-in-time fact sheet for FISV retrospectives (retro/build_fisv.py): Fiserv, Inc. (Nasdaq: FISV; NYSE: FI from 2023-06-07 to "
              "2025-11-10; CIK 798354). Generated by retro/generators/fisv/gen_fisv.py (2008-2009), gen_fisv_1013.py (2010-2013), "
              "gen_fisv_1417.py (2014-2017), gen_fisv_1821.py (2018-2021) and gen_fisv_2226.py (2022-2026) from Fiserv's own SEC filings; "
              "do not edit by hand.")

# every earlier fact unchanged
SORTED = ("rev_guides", "adj_eps_guides")
for k in old:
    if k in ("_doc", "price_basis"):
        continue
    if isinstance(old[k], list):
        assert f_[k][:len(old[k])] == old[k] or k in SORTED, k
    elif isinstance(old[k], dict):
        assert all(f_[k][x] == old[k][x] for x in old[k]), k
for k in SORTED:
    assert all(x in f_[k] for x in old[k]) and [x for x in f_[k] if x["published"] <= "2021-12-31"] == old[k], k
for x in f_["sources"].values():
    assert x["published"] <= LAST, x
with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(f_, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_fisv_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(f_['prints'])} prints, {len(vintages)} vintages; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for fy in ONE_OFF:
    print(fy, "one-off net", ONE_OFF[fy]["net"], "EPS", STMT[fy]["eps"][0], "without", ONE_OFF[fy]["without"], ONE_OFF[fy]["items"])
for v in vintages[-5:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"])
for p in f_["prints"][-20:]:
    print(p["quarter"], {k: p[k] for k in ("sales_pct", "ps_pct", "internal_pct", "eps_q", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp",
                                          "diluted_shares_m")}, p.get("fy_actual", {}).get("eps"))
