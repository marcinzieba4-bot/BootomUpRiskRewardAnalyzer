#!/usr/bin/env python3
"""
Extend retro/facts/FISV.json with 2018-2021 (filings accepted 2017-12-19 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fisv.py, gen_fisv_1013.py and gen_fisv_1417.py (whose helpers it imports): each raw figure is read
from its own labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quotation is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are
read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 798354 <dir>
    python3 retro/tools/edgar.py fetch 798354 <dir> --from 2017-12-19 --to 2022-03-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fisv/gen_fisv.py --filings <dir> --out <dir>/FISV_0809.json
    python3 -I retro/generators/fisv/gen_fisv_1013.py --filings <dir> --facts-in <dir>/FISV_0809.json --out <dir>/FISV_0813.json
    python3 -I retro/generators/fisv/gen_fisv_1417.py --filings <dir> --facts-in <dir>/FISV_0813.json --out <dir>/FISV_0817.json
    python3 -I retro/generators/fisv/gen_fisv_1821.py --filings <dir> --facts-in <dir>/FISV_0817.json [--out retro/facts/FISV.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fisv_1821.json

--facts-in is the 2008-2017 sheet gen_fisv_1417.py writes (default: retro/facts/FISV.json, which must then hold 2008-2017 only). (The
fetch reaches 2022-03-15 only so the listing is complete; nothing accepted after 2021-12-31 is read.) What the batch reads and decides
is in retro/README.md, "FISV 2018-2021". Later batches append with their own generator (gen_fisv_2226.py).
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
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
assert any(s["published"] > "2013-12-31" for s in old["sources"].values()), "--facts-in must hold 2014-2017"
f_ = copy.deepcopy(old)
F = lambda acc, pat="*": G.Filing(R, acc, pat)
sid = {}
ET = ZoneInfo("America/New_York")
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json"), encoding="utf-8"))}   # [filed, acceptance UTC, form, accession, ...]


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
    n = f"FV{len(f_['sources']) + 1}"
    assert n not in f_["sources"]
    f_["sources"][n] = {"published": published, "filed": filed, "title": title,
                        "url": G.URL.format(cik=G.CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    sid[key] = n
    return n


# ── the two-for-one split of 2018 (Yahoo's factor of 2018-03-20): the 8-K of 2018-02-27 (Item 5.03), the 2013 encoding ──
SPLIT_ACC = "0001193125-18-061085"
sp = F(SPLIT_ACC, "8-K__*")
s = add_source("split", "2018-02-28", counts_from(SPLIT_ACC, "2018-02-28"),
               "Fiserv 8-K: amendment to the articles effecting a two-for-one stock split (Item 5.03)", SPLIT_ACC,
               "the two-for-one split of the common stock")
sq = sp.find(r"In connection with the two-for-one stock split, at the Record Date, each share of Common Stock outstanding or held in "
             r"treasury immediately prior to the Record Date will be changed into two shares of Common Stock\.")
sq2 = sp.find(r"the additional shares will be evidenced in book-entry form only, without stock certificates, on March 19, 2018 to persons "
              r"who were at the Record Date the holders of Common Stock")
f_["splits"].append({"effective": "2018-03-20", "ratio": 2.0, "label": "two-for-one", "published": "2018-02-28", "source": s,
                     "per_share_restated": True,
                     "note": f"'{sq}' '{sq2}' (the 8-K of 2018-02-27). Effective on Yahoo's split date, the 'effective' field (the first trading "
                             "day on the split basis; the 2013 encoding): from it every per-share fact published before it is divided by 2 and "
                             "every share count multiplied by 2 (the builder's on_basis); the price is the close as traded"})
f_["price_basis"] = ("Yahoo FISV, whose factors to 2026 are the three-for-two splits of 1991-1993, 1998-06-01, 1999-05-03 and 2001-09-04 and "
                     "the two-for-one splits of 2013-12-17 and 2018-03-20; the builder multiplies Yahoo's close by the factors after AS_OF "
                     "(the price as traded on AS_OF, every earlier day on AS_OF's share basis); every split is a 'splits' record, the 2013 "
                     "and 2018 ones marked per_share_restated (on_basis)")

# ── the 10-Ks: fiscal year -> (accession, the date a fact gets) ──
TENK = {2017: ("0000798354-18-000005", "2018-02-23"), 2018: ("0000798354-19-000005", "2019-02-22"),
        2019: ("0000798354-20-000006", "2020-02-28"), 2020: ("0000798354-21-000004", "2021-02-26")}
K = {fy: F(v[0], "10-K__*") for fy, v in TENK.items()}
for fy in sorted(TENK):
    acc, pub = TENK[fy]
    add_source(("10-K", fy), pub, counts_from(acc, pub), f"Fiserv FY{fy} 10-K (CIK 798354)", acc,
               "the selected financial data, the statements of income and cash flows and the segment note; history vintage")

FIVE, STMT = {}, {}
N3 = r"\| \(?[\d,.]+\)? \| \(?[\d,.]+\)? \| \(?[\d,.]+\)?$"
for fy in sorted(TENK):
    f = K[fy]
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"^Item 6\.?( \|)? Selected Financial Data", ln))
    rl, rv = f.row(r"^Total revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$", i)
    dh = next(k for k in range(i, len(f.lines)) if re.match(r"^Net income (\(loss\) |attributable to Fiserv, Inc\. )?per share [-–] diluted:", f.lines[k]))
    el, ev = f.row(r"^Continuing operations \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+$", dh)
    assert f.lines.index(el) == dh + 1, (fy, "the diluted continuing row follows its header")
    assert len(rv) == 5 and len(ev) == 5
    FIVE[fy] = ({fy - k: (ev[k], rv[k] * 1000.0) for k in range(5)}, [rl, f.lines[dh], el])
    j = next(k for k, ln in enumerate(f.lines) if re.match(r"^Processing and services( \(1\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", ln))
    got = {}
    for k_, r_ in {"ps": r"^Processing and services( \(1\))? " + N3, "rev": r"^Total revenues? " + N3, "oi": r"^Operating income " + N3,
                   "pti": r"^Income (from continuing operations )?before income taxes and income from investments? in unconsolidated "
                          r"affiliates? " + N3,
                   "tax": r"^Income tax provision " + N3, "sh": r"^Diluted \| [\d.]+ \| [\d.]+ \| [\d.]+$"}.items():
        got[k_] = f.row(r_, j)
    STMT[fy] = {k: [x * (1.0 if k == "sh" else 1000.0) for x in v[1]] for k, v in got.items()} | {"rows": {k: v[0] for k, v in got.items()}}
    for k_ in ("ps", "rev", "oi", "pti", "tax", "sh"):
        assert len(STMT[fy][k_]) == 3, (fy, k_)
    assert STMT[fy]["rev"][0] == FIVE[fy][0][fy][1], (fy, "Item 6 and the statement agree on the year's revenue")

# ── the 2017-2020 history vintages: each year from the latest filing that reports it; years before the new 10-K's Item 6 (EPS and
# revenue) or statement (diluted shares) carried from the latest earlier vintage with their own sources (so the builder's on_basis
# restates the ones published before each split) ──
vintages = f_["history_vintages"]
BIZ = r"Fiserv, Inc\. is a leading global provider of (payments and )?financial services technology( solutions)?\."
SEG = {  # the segment note's total revenue rows: the year, then the year before; names in the columns' order (before Corporate and Other)
    2017: (["Payments", "Financial"], r"^Total revenue \| 3,234 \| 2,530 \| \(68\) \| 5,696$", r"^Total revenue \| 3,090 \| 2,477 \| \(62\) \| 5,505$"),
    2018: (["Payments", "Financial"], r"^Total revenue \| 3,467 \| 2,395 \| \(39\) \| 5,823$", r"^Total revenue \| 3,234 \| 2,530 \| \(68\) \| 5,696$"),
    2019: (["First Data", "Payments", "Financial"], r"^Total revenue \| 4,078 \| 3,744 \| 2,407 \| \(42\) \| 10,187$",
           r"^Total revenue \| — \| 3,467 \| 2,395 \| \(39\) \| 5,823$"),
    2020: (["Acceptance", "Fintech", "Payments"], r"^Total revenue \| 5,522 \| 2,901 \| 5,504 \| 925 \| 14,852$",
           r"^Total revenue \| 2,571 \| 2,942 \| 3,909 \| 765 \| 10,187$")}
INFOSYS = (r"In addition, we compete with vendors that offer similar transaction processing products and services to financial "
           r"institutions, including .{0,200}?Infosys Ltd\..{0,300}?(Temenos Group AG|Temenos AG|nCino, Inc)\.")
OWN = (r"(We have entered into foreign currency forward exchange contracts with total notional values of approximately \$\d+ million as "
       r"of December 31, 20\d\d to hedge foreign currency exposure to the Indian Rupee\.|\$\d+ million as of December 31, 20\d\d to hedge "
       r"foreign currency exposure to the Indian Rupee\.|We have entered into foreign currency forward exchange contracts, which have been "
       r"designated as cash flow hedges, to hedge foreign currency exposure to our operating costs in India\.)")
CLOUD_ASU = r"Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"
CLOUD_OWN = {2019: r"our cloud-based Clover® line of payment solutions and related applications",
             2020: r"software-as-a-service hosted in the cloud"}
ECOM_OWN = {2019: r"The businesses in our First Data segment primarily provide merchant acquiring, e-commerce, mobile commerce and other "
                  r"business solutions at the point-of-sale to businesses of all sizes and types",
            2020: r"We provide account processing and digital banking solutions; card issuer processing and network services; payments; "
                  r"e-commerce; merchant acquiring and processing; and the Clover® cloud-based point-of-sale \(“POS”\) solution"}
ECOM_OLD = (r"Our Accel network point of sale support delivers comprehensive coverage of PIN and signature authentication support at "
            r"physical and electronic commerce merchants across the country\.")
for fy in sorted(TENK):
    f = K[fy]
    prev = vintages[-1]
    me = sid[("10-K", fy)]
    eps, esrc, rev, rsrc, sh, ssrc, shp = {}, {}, {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if y in FIVE[fy][0]:
            eps[ys], esrc[ys] = FIVE[fy][0][y][0], me
            rev[ys], rsrc[ys] = round(FIVE[fy][0][y][1] / 1e6, 6), me
        else:
            eps[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in (fy, fy - 1, fy - 2):
            sh[ys], ssrc[ys] = round(STMT[fy]["sh"][fy - y], 3), me
        else:
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
            if ys in prev.get("shares_published_m", {}):
                shp[ys] = prev["shares_published_m"][ys]
    S = STMT[fy]
    cfo_l, cfo = f.row(r"^Net cash provided by operating activities from continuing operations \| [\d,]+ \|")
    k0 = f.lines.index(cfo_l)
    capex_l, capex = f.row(r"^Capital expenditures, including (capitalization of software costs|capitalized software and other intangibles) \|", k0)
    buy_l, buy = f.row(r"^Purchases of treasury stock, including employee shares withheld for tax obligations \| \(", k0)
    cfo, capex, buy = cfo[0], capex[0], buy[0]
    for w in (r"\bcyclical\b", r"\boffshore\b", r"streaming", r"television", r"cord[- ]cutting", r"climate", r"greenhouse", r"carbon",
              r"\boil\b", r"fossil", r"electric vehicle", r"\bEVs?\b", r"crypto", r"digital currenc", r"virtual currenc", r"blockchain",
              r"distributed ledger", r"bitcoin"):
        assert not re.search(w, f.flat, re.I), (fy, "the 10-K uses a theme's word: read it first", w)
    why = (f"'{f.find(BIZ)}' (the FY{fy} 10-K's own words); the FY{fy} 10-K does not use the word cyclical: DURABLE (the MU, CAT "
           "and TMO rule; label only)")
    cq = f.find(r"Our principal competitors include [^.]*\.")
    iq = f.find(INFOSYS)
    oq = f.find(OWN)
    offshore = {"competitors_quote": cq, "infosys": iq, "own_delivery": oq,
                "absent": f"the FY{fy} 10-K does not use the word offshore"}
    # CLOUD, read on the vintage's words: the FY2017 10-K has none; the FY2018 10-K's one is an accounting standard; from FY2019 the
    # 10-Ks also name cloud as Fiserv's own offering or delivery (Clover, software-as-a-service), never as a competitor or a shift away
    cw = re.findall(r"\bcloud\b", f.flat, re.I)
    if fy == 2017:
        assert not cw
        cloud = {"absent": f"the FY{fy} 10-K does not contain the word cloud (its competitors: '{cq}')"}
    else:
        asu = f.find(CLOUD_ASU)
        own = f.find(CLOUD_OWN[fy]) if fy in CLOUD_OWN else None
        cloud = {"absent": (f"the FY{fy} 10-K names cloud only "
                            + (f"as Fiserv's own offering or delivery ('{own}') and " if own else "")
                            + f"in an accounting standard ('{asu}'), never as a competitor or a shift away from its hosted processing "
                              f"(its competitors: '{cq}')")}
    ecw = re.findall(r"e-?commerce", f.flat, re.I)
    if fy in ECOM_OWN:
        assert ecw
        eq = f.find(ECOM_OWN[fy])
        ecom = (f"out of scope: Fiserv is a payments and financial services technology provider, not a physical retailer, mall, grocer or "
                f"distributor; the FY{fy} 10-K names e-commerce as a service Fiserv itself provides to merchants ('{eq}'), which "
                "serves online and physical sales alike")
    else:
        assert not ecw
        eq = f.find(ECOM_OLD)
        ecom = (f"out of scope: Fiserv is a financial services technology provider, not a physical retailer, mall, grocer or distributor; "
                f"the FY{fy} 10-K does not use the word e-commerce, and its 'electronic commerce' merchants are a channel Fiserv's own "
                f"payments network serves beside physical ones ('{eq}')")
    theme_notes = {
        "ECOMMERCE": ecom,
        "STREAMING": (f"out of scope: Fiserv owns no linear TV network or pay-TV bundle; the FY{fy} 10-K does not use the words streaming, "
                      "television or cord-cutting"),
        "ENERGY_TRANSITION": (f"out of scope: Fiserv holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K does not use the "
                              "words climate, greenhouse, carbon, oil or fossil"),
        "EV": (f"out of scope: Fiserv makes no vehicles, powertrains or auto parts and sells no fuel; the FY{fy} 10-K does not use the words "
               "electric vehicle"),
        "CRYPTO": (f"in scope (Fiserv processes payments and runs debit networks for banks and merchants) but off the watch list: the FY{fy} "
                   "10-K does not use the words crypto, cryptocurrency, digital currency, virtual currency, blockchain, distributed ledger "
                   "or bitcoin (the SCHW and MNST rule: no filing names it)"),
    }
    names, cur_l, pri_l = SEG[fy]
    gl = [f.row(cur_l)[0], f.row(pri_l)[0]]
    cur = [x for x in G.nums(gl[0])]
    pcells = [c.strip() for c in gl[1].split("|")[1:]]
    pri = [None if c == "—" else G.nums("x | " + c)[0] for c in pcells]
    groups = [[n_, round(cur[k] / 1000, 4), (G.g1(pri[k], cur[k]) if pri[k] else None)] for k, n_ in enumerate(names)]
    basis = f"FY{fy % 100:02d} segment total revenues before Corporate and Other (the FY{fy} 10-K's segment note)"
    rv_, oi_, pt_, ps_ = S["rev"], S["oi"], S["pti"], S["ps"]
    tx = abs(S["tax"][0])
    nd = f.find(r"We have never paid dividends on our common stock,? and we do not anticipate paying dividends in the foreseeable future\.")
    spans = []
    for y in sorted(esrc):
        k_ = esrc[y]
        if spans and spans[-1][2] == k_:
            spans[-1][1] = y
        else:
            spans.append([y, y, k_])
    src_title = lambda s_: f_["sources"][s_]["title"].replace("Fiserv ", "the ").replace(" (CIK 798354)", "")
    basis_txt = ("on the 2013 two-for-one split's basis" if fy == 2017 else "on the 2018 two-for-one split's basis")
    norm_txt = ("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                + "; ".join((f"{a}-{b}" if a != b else a) + f" {src_title(k_)}" for a, b, k_ in spans)
                + f"; the FY{fy} 10-K's five years {basis_txt}, the earlier ones as their own filings published them; net income per "
                  "diluted share where a table reports no continuing figure, to FY2003: seams as published, the dispositions of each "
                  "filing in its own years); the company's adjusted EPS removes the recurring amortization of acquisition-related "
                  f"intangible assets, so GAAP stands; no year of {fy - 9}-{fy} meets the AAPL FY2002 test or its mirror (the largest "
                  "listed items, 2008's loss on the sale of businesses, 2011's and 2015's losses on early debt extinguishment, 2013's and "
                  "2016's StoneRiver gains"
                + (", 2017's discrete tax benefits of the Tax Cuts and Jobs Act ($1.28 of $5.71)" if fy >= 2017 else "")
                + (", 2018's gain on the sale of 55% of the Lending Solutions business ($0.37 of $2.87)" if fy >= 2018 else "")
                + (", 2019's merger and integration, severance and debt financing costs (about $696M after tax against $893M of net income)"
                   if fy >= 2019 else "")
                + (", 2020's merger and integration and severance costs net of the Investment Services gain (about $438M after tax "
                   "against $958M)" if fy >= 2020 else "")
                + ", are each under half their years' EPS)")
    v = {
        "published": TENK[fy][1], "sources": [me], "company": "Fiserv, Inc.", "exchange": "Nasdaq", "symbol": "FISV",
        "business_line": (("financial services technology for banks, thrifts, credit unions and other financial institutions: account and "
                           "transaction processing, outsourcing, electronic bill payment, debit and Internet banking") if fy <= 2018 else
                          ("payments and financial services technology: account processing and digital banking, card issuer processing "
                           "and network services, payments, merchant acquiring, e-commerce and the Clover point-of-sale platform")),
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
                        + ("2013 two-for-one split as published, restated by the builder)" if fy == 2017 else
                           "2013 and 2018 two-for-one splits as published, restated by the builder"
                           + ("; the First Data merger shares in from 2019, as published)" if fy >= 2019 else ")"))),
        "margin_signal_name": "Operating margin change (GAAP)", "kind": "DURABLE",
        "kind_text": "A financial-institution processor" if fy <= 2018 else "A payments and financial-institution processor",
        "why": why, "offshore": offshore, "cloud": cloud, "theme_notes": theme_notes,
        "groups": groups, "groups_basis": basis, "group_rows": gl,
        "fcf_b": round((cfo + capex) / 1000, 3),
        "revenue_note": ("total revenues, each year from the latest filing that reports them ('Revenues' to FY2001, without customer "
                         "reimbursements; 'Total revenues' from the FY2002 statement of income, which adds the reimbursements back to 2000 "
                         "under EITF 01-14: a seam between 1999 and 2000, as published; 'Total revenue' from the FY2010 10-K"
                         + ("; First Data from its 2019-07-29 acquisition, as published" if fy >= 2019 else "") + ")"),
        "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities from continuing operations ${cfo:,.1f}M less capital expenditures "
                    f"${-capex:,.1f}M (the statement of cash flows)",
        "cash_return_text": f"purchases of treasury stock ${-buy:,.1f}M in {fy} (the statement of cash flows); no dividend",
        "rows": {"cfo": cfo_l, "capex": capex_l, "buy": buy_l, "tax": S["rows"]["tax"], "stmt": list(S["rows"].values()),
                 "five": FIVE[fy][1]},
        "split_note": prev["split_note"],
        "carried_from": prev["published"],
        "no_dividend_quote": nd,
    }
    vintages.append(v)

# ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 print (early February)", 4: "Q1 print (late April)"}
REL = [  # quarter, fy, q, accession, published (the date the print counts from)
    ("Q4 2017", 2017, 4, "0000798354-18-000003", "2018-02-08"), ("Q1 2018", 2018, 1, "0000798354-18-000007", "2018-05-02"),
    ("Q2 2018", 2018, 2, "0000798354-18-000015", "2018-08-01"), ("Q3 2018", 2018, 3, "0000798354-18-000019", "2018-11-01"),
    ("Q4 2018", 2018, 4, "0000798354-19-000002", "2019-02-08"), ("Q1 2019", 2019, 1, "0000798354-19-000007", "2019-05-01"),
    ("Q2 2019", 2019, 2, "0000798354-19-000016", "2019-07-26"), ("Q3 2019", 2019, 3, "0000798354-19-000023", "2019-11-07"),
    ("Q4 2019", 2019, 4, "0000798354-20-000003", "2020-02-05"), ("Q1 2020", 2020, 1, "0000798354-20-000011", "2020-05-08"),
    ("Q2 2020", 2020, 2, "0000798354-20-000018", "2020-08-06"), ("Q3 2020", 2020, 3, "0000798354-20-000022", "2020-10-28"),
    ("Q4 2020", 2020, 4, "0000798354-21-000002", "2021-02-10"), ("Q1 2021", 2021, 1, "0000798354-21-000006", "2021-04-27"),
    ("Q2 2021", 2021, 2, "0000798354-21-000012", "2021-07-27"), ("Q3 2021", 2021, 3, "0000798354-21-000016", "2021-10-27"),
]
relmap = {x[0]: x for x in REL}
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
PTI = (r"^Income (\(loss\) )?(from continuing operations )?before income taxes ?and ?.{0,20}?from investments? in unconsolidated "
       r"affiliates?( \d)? \| \(?[\d,]+")
EPS_ROW = r"^(Continuing operations|GAAP earnings per share( attributable to Fiserv)? - diluted)[ ()\d]*\| (\d+\.\d\d|—)"
TAX = r"^Income tax (\(provision\) benefit|provision)( \(\d\))? \| \(?[\d,]+"


def pct_cell(c):
    c = c.strip()
    if c == "—":
        return 0.0
    m = re.fullmatch(r"(\()?(\d+(?:\.\d)?)\)?%", c)
    assert m, c
    return -float(m.group(2)) if m.group(1) else float(m.group(2))


for quarter, fy, q, acc, pub in REL:
    f = F(acc, "EX-99.1*")
    timing = counts_from(acc, pub)
    src = add_source(("rel", quarter), pub, timing, f"Fiserv {quarter} results (8-K Item 2.02, Exhibit 99.1)", acc,
                     f"{quarter}: processing and services and total revenue, operating income, pre-tax income, diluted EPS and shares, "
                     "internal revenue growth" + (", the full year" if q == 4 else "") + ", the outlook")
    assert re.search(r"(Fourth|First|Second|Third) Quarter", f.text) and f"{fy}" in f.text
    i0 = next(i for i, ln in enumerate(f.lines) if re.match(r"^(Fiserv, Inc\. )?Condensed Consolidated Statements of Income", ln))
    rows, v = {}, {}
    for k, r_ in {"ps": r"^Processing and services \| [\d,]+", "rev": r"^Total revenues? \| [\d,]+", "oi": r"^Operating income \| [\d,]+",
                  "pti": PTI, "eps": EPS_ROW,
                  "sh": r"^Diluted shares used in computing earnings( \(loss\))? per share( attributable to Fiserv)? \|"}.items():
        rows[k], v[k] = f.row(r_, i0)
    # (Q2 2020, Q2 2021) the release prints the quarter's EPS of $0.00 as '—': the EPS row is read cell by cell, '—' as 0.00
    v["eps"] = [0.0 if c.strip() == "—" else G.nums("x | " + c)[0] for c in rows["eps"].split("|")[1:]]
    eps_basis = ("diluted from continuing operations" if rows["eps"].startswith("Continuing operations") else
                 "GAAP diluted attributable to Fiserv (no discontinued operations, so the figure from continuing operations)"
                 if "attributable" in rows["eps"] else "GAAP diluted (no discontinued operations, so the figure from continuing operations)")
    ig = next(i for i, ln in enumerate(f.lines) if re.match(r"^(Adjusted )?Internal Revenue Growth( \d)?( \||$)", ln))
    if f.lines[ig + 1].startswith("Payments Segment"):          # to Q2 2019: a growth row per segment and the total company
        il, _ = f.row(r"^Total Company( \(\d\))? \|", ig)
        ival = pct_cell(il.split("|")[1])
        iscope = ("total company, 'internal revenue growth' (without postage reimbursements, with deferred revenue purchase accounting "
                  "adjustments, excluding acquisitions and dispositions)")
    else:                                                    # from Q3 2019: the total company's internal revenue, with First Data
        tc = next(i for i in range(ig, ig + 6) if f.lines[i] == "Total Company")
        il, _ = f.row(r"^Internal revenue \| [\d,]+ \| [\d,]+ \| ", tc)
        ival = pct_cell(il.split("|")[3])
        iscope = ("total company, 'internal revenue growth' on a combined basis with First Data and in constant currency (without "
                  "postage reimbursements and the Merchant Services adjustment, with deferred revenue purchase accounting adjustments, "
                  "excluding acquisitions and dispositions)")
    rows["internal"] = il
    raw = {"ps_m": v["ps"][0], "ps_prior_m": v["ps"][1], "rev_m": v["rev"][0], "rev_prior_m": v["rev"][1], "oi_m": v["oi"][0],
           "oi_prior_m": v["oi"][1], "pti_m": v["pti"][0], "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0], "internal_pct": ival}
    eps_pct = (None if raw["eps_q_prior"] == 0 else
               round((raw["eps_q"] - raw["eps_q_prior"]) / abs(raw["eps_q_prior"]) * 100 + 0.0, 1))
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "release_time": "8-K " + timing,
         "raw": raw, "rows": rows, "internal_scope": iscope,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": G.g1(raw["rev_prior_m"], raw["rev_m"]),
         "ps_pct": G.g1(raw["ps_prior_m"], raw["ps_m"]), "internal_pct": ival,
         "eps_pct": eps_pct,
         "opm": mg(raw["oi_m"], raw["rev_m"]),
         "opm_bp": round((mg(raw["oi_m"], raw["rev_m"]) - mg(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": NEXT[q]}
    p["sales_note"] = (f"total revenue ${raw['rev_m']:,.1f}M vs ${raw['rev_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%), "
                       f"processing and services ${raw['ps_m']:,.1f}M vs ${raw['ps_prior_m']:,.1f}M ({p['ps_pct']:+.1f}%)"
                       + ("; First Data from 2019-07-29, as published" if (fy, q) >= (2019, 3) and (fy, q) <= (2020, 2) else ""))
    p["seg_note"] = f"internal revenue growth {ival:+g}% as stated ({iscope}; the release's table: '{il}')"
    p["margin_note"] = (f"operating margin {p['opm']:.2f}% of total revenue ({p['opm_bp']:+.0f}bp), pre-tax income "
                        f"${raw['pti_m']:,.1f}M, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = (f"{eps_basis} ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f} (GAAP)"
                     + ("; the year-ago $0.00 gives no growth rate (n/m, the F rule)" if eps_pct is None else ""))
    if q == 4:
        tl, tv = f.row(TAX, i0)
        yr = {k: v[k][2] for k in ("ps", "rev", "oi", "pti", "sh")}
        yp = {k: v[k][3] for k in ("ps", "rev", "sh")}
        tax = abs(tv[2])
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": v["eps"][2], "revenue_usd_b": round(yr["rev"] / 1000, 6),
            "diluted_shares_m": round(yr["sh"], 3), "margin": mg(yr["oi"], yr["rev"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.1f}M / total revenue ${yr['rev']:,.1f}M ({quarter} release)",
            "pretax_margin": mg(yr["pti"], yr["rev"]), "tax_rate": round(tax / yr["pti"], 4),
            "tax_note": f"FY{fy % 100:02d} income tax provision ${tax:,.1f}M / pre-tax income ${yr['pti']:,.1f}M ({quarter} release)",
            "sales_growth": G.g1(yp["rev"], yr["rev"]), "ps_growth": G.g1(yp["ps"], yr["ps"]),
            "note": f"the {quarter} release's full year: {eps_basis} EPS ${v['eps'][2]:.2f}, total revenue "
                    f"${yr['rev']:,.1f}M, {yr['sh']:,.3f}M diluted shares (GAAP; the 10-K replaces them)",
            "prior": {"fy": fy - 1, "eps": v["eps"][3], "revenue_usd_b": round(yp["rev"] / 1000, 6), "diluted_shares_m": round(yp["sh"], 3)}}
        p["rows"]["tax"] = tl
        f_["restatements"].append({"published": pub, "source": src, "doc": f"{quarter} release", "eps": {str(fy - 1): v["eps"][3]},
                                   "revenue_usd_b": {str(fy - 1): round(yp["rev"] / 1000, 6)},
                                   "diluted_shares_m": {str(fy - 1): round(yp["sh"], 3)},
                                   "why": "the year-ago column as the release publishes it"
                                          + (", on the 2018 split's basis" if fy == 2018 else "")})
    f_["prints"].append(p)

# ── the preliminary-results 8-K of 2019-01-16 (Items 2.02 and 8.01; no statement of income, so no print: the WM rule, as in 2013) ──
PRE = "0001193125-19-010301"
pf = F(PRE, "EX-99.1*")
pre_src = add_source(("pre", 2019), "2019-01-16", counts_from(PRE, "2019-01-16"),
                     "Fiserv preliminary fourth quarter and full year 2018 results and 2019 outlook (8-K Items 2.02 and 8.01, Exhibit 99.1)",
                     PRE, "the GAAP EPS range from continuing operations expected for 2018 (the year just ended), the 2019 internal revenue "
                          "growth and adjusted EPS outlook")
relmap["pre 2019"] = ("preliminary-results 8-K of 2019-01-16", 2018, None, PRE, "2019-01-16")
sid[("rel", "pre 2019")] = pre_src
pq = pf.find(r"GAAP earnings per share from continuing operations is expected to be in the range of \$2\.87 to \$2\.88 for the full year")
pq2 = pf.find(r"GAAP earnings per share from continuing operations in 2018 included a gain of \$0\.37 per share on the sale of 55 percent "
              r"interest of the company’s Lending Solutions business")
f_["eps_guides"].append({"fy": 2018, "published": "2019-01-16", "source": pre_src, "doc": "preliminary-results 8-K of 2019-01-16",
                         "kind": "range", "eps_guide": [2.87, 2.88], "quote": pq,
                         "basis": f"GAAP from continuing operations, an estimate for the year just ended ('{pq2}')",
                         "how": ("an estimate for the year just ended, read as its guide (the TMO and UPS rule, the FISV 2013 reading), GAAP "
                                 "from continuing operations with the Lending Transaction gain in, as the history's GAAP years keep their "
                                 "one-offs")})

# ── EPS: every range of 2018-2021 is the adjusted EPS (it removes the recurring amortization of acquisition-related intangible
# assets): display only, no field (the 2008-2017 reading) ──
WHY = (r"(Examples of non-cash or (unusual|other) items may include, but are not limited to, [^.]*non-cash intangible asset amortization "
       r"expense associated with acquisitions[^.]*\.|Non-cash or other items may be significant and include, but are not limited to, "
       r"[^.]*non-cash intangible asset amortization expense associated with acquisitions[^.]*\.)")
ADJ = [("Q4 2017", 2018, [6.05, 6.30], r"The company also expects adjusted earnings per share in a range of \$6\.05 to \$6\.30"),
       ("Q1 2018", 2018, [3.02, 3.15], r"The company also expects adjusted earnings per share in a split-adjusted range of \$3\.02 to \$3\.15"),
       ("Q2 2018", 2018, [3.02, 3.15], r"adjusted earnings per share in a split-adjusted range of \$3\.02 to \$3\.15"),
       ("Q3 2018", 2018, [3.10, 3.15], r"The company now expects its adjusted earnings per share will be in a range of \$3\.10 to \$3\.15"),
       ("pre 2019", 2019, [3.39, 3.52], r"The company also expects adjusted earnings per share in a range of \$3\.39 to \$3\.52"),
       ("Q4 2018", 2019, [3.39, 3.52], r"The company also expects adjusted earnings per share in a range of \$3\.39 to \$3\.52"),
       ("Q1 2019", 2019, [3.39, 3.52], r"The company also expects adjusted earnings per share in a range of \$3\.39 to \$3\.52"),
       ("Q2 2019", 2019, [3.39, 3.52], r"The company also expects adjusted earnings per share in a range of \$3\.39 to \$3\.52"),
       ("Q3 2019", 2019, [3.98, 4.02], r"expects adjusted earnings per share in a range of \$3\.98 to \$4\.02"),
       ("Q4 2019", 2020, [4.86, 5.02], r"The company also expects adjusted earnings per share to grow in a range of 23% to 27% \(\$4\.86 to "
                                       r"\$5\.02\)"),
       ("Q4 2020", 2021, [5.30, 5.50], r"adjusted earnings per share in a range of \$5\.30 to \$5\.50"),
       ("Q1 2021", 2021, [5.35, 5.50], r"adjusted earnings per share in a range of \$5\.35 to \$5\.50"),
       ("Q2 2021", 2021, [5.50, 5.60], r"adjusted earnings per share in a range of \$5\.50 to \$5\.60"),
       ("Q3 2021", 2021, [5.55, 5.60], r"improves its adjusted earnings per share outlook to a range of \$5\.55 to \$5\.60")]
for qtr, gfy, rng, rx in ADJ:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    assert all(f"${x:.2f}" in qt for x in rng), (qtr, qt)
    why = f.find(WHY)
    f_["adj_eps_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)],
                                 "doc": (relmap[qtr][0] if qtr == "pre 2019" else f"{qtr} release"),
                                 "eps_adj": rng, "quote": qt, "adj_why": why})

# ── revenue: the fiscal year's internal revenue growth guide (no next-quarter guide in 2018-2021) ──
BASIS = ("internal revenue growth (the company's organic measure: adjusted revenue without postage reimbursements, with deferred revenue "
         "purchase accounting adjustments, excluding acquisitions and dispositions)")
FD_OUT = "; the outlook leaves out the pending First Data acquisition, as the release states (used as published: the pending-deal rule)"
COMB = ("internal revenue growth on a combined basis with First Data and in constant currency (the company's organic measure from the Q3 "
        "2019 release: First Data's revenue in both years, without postage reimbursements and the Merchant Services adjustment, "
        "excluding acquisitions and dispositions)")
RG = [("pre 2019", 2019, [4.5, 5], r"Fiserv expects internal revenue growth in a range of 4\.5 to 5 percent in 2019", BASIS + FD_OUT),
      ("Q4 2018", 2019, [4.5, 5], r"Fiserv expects internal revenue growth in a range of 4\.5 to 5 percent for 2019", BASIS + FD_OUT),
      ("Q1 2019", 2019, [4.5, 5], r"Fiserv continues to expect internal revenue growth in a range of 4\.5 to 5 percent for the year",
       BASIS + FD_OUT),
      ("Q2 2019", 2019, [4.5, 5], r"Fiserv continues to expect internal revenue growth in a range of 4\.5 to 5 percent for the year",
       BASIS + FD_OUT),
      ("Q3 2019", 2019, [6, 6], r"Fiserv now expects internal revenue growth of 6% for the full year", COMB + "; a point"),
      ("Q4 2019", 2020, [6, 8], r"Fiserv expects internal revenue growth of 6% to 8% for 2020", COMB),
      ("Q4 2020", 2021, [8, 12], r"Fiserv expects internal revenue growth of 8% to 12%", COMB),
      ("Q1 2021", 2021, [9, 12], r"Fiserv now expects internal revenue growth of 9% to 12%", COMB),
      ("Q2 2021", 2021, [10, 12], r"now expects internal revenue growth of 10% to 12%", COMB),
      ("Q3 2021", 2021, [11, 11], r"Fiserv tightens its full year outlook for internal revenue growth to 11%", COMB + "; a point")]
for qtr, gfy, rng, rx, basis in RG:
    f = F(relmap[qtr][3], "EX-99.1*")
    qt = f.find(rx)
    f_["rev_guides"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)],
                             "doc": (relmap[qtr][0] if qtr == "pre 2019" else f"{qtr} release"), "kind": "fy",
                             "quarter": None, "rev_growth": rng, "quote": qt, "basis": basis})

# ── words: FY2018's internal revenue growth 'of at least 4.5 percent' (a one-sided bound, no field) and FY2020's adjusted EPS growth
# bounds after the withdrawal (no field: adjusted, and bounds) ──
WORDS = [("Q4 2017", 2018, "revenue", r"Fiserv expects internal revenue growth of at least 4\.5 percent for the year\."),
         ("Q1 2018", 2018, "revenue", r"Fiserv continues to expect internal revenue growth of at least 4\.5 percent for the year\."),
         ("Q2 2018", 2018, "revenue", r"Fiserv continues to expect internal revenue growth of at least 4\.5 percent"),
         ("Q3 2018", 2018, "revenue", r"Fiserv continues to expect internal revenue growth of at least 4\.5 percent\."),
         ("Q2 2020", 2020, "eps", r"Fiserv expects full year 2020 adjusted earnings per share to grow at least 10% over adjusted earnings per "
                                  r"share for 2019, as revised for the net impact of divestitures\."),
         ("Q3 2020", 2020, "eps", r"Fiserv now expects adjusted earnings per share to grow at least 11% over adjusted earnings per share for "
                                  r"2019, as revised for the net impact of divestitures\.")]
for qtr, gfy, about, rx in WORDS:
    f = F(relmap[qtr][3], "EX-99.1*")
    f_["guide_words"].append({"fy": gfy, "published": relmap[qtr][4], "source": sid[("rel", qtr)], "about": about, "quote": f.find(rx)})

# ── the Q1 2020 release withdraws the 2020 outlook (new for FISV: every earlier field of the year void, the SPGI, UNH and MMM encoding) ──
wf = F(relmap["Q1 2020"][3], "EX-99.1*")
f_["withdrawals"].append({"fy": 2020, "published": relmap["Q1 2020"][4], "source": sid[("rel", "Q1 2020")], "doc": "Q1 2020 release",
                          "quote": wf.find(r"Due to the uncertainty surrounding the COVID-19 pandemic and the related negative impact on global "
                                           r"economic activity, the company is withdrawing its previously communicated financial outlook for "
                                           r"the year\.")})
f_["guide_words"].sort(key=lambda w: w["published"])
f_["rev_guides"].sort(key=lambda g: g["published"])
f_["adj_eps_guides"].sort(key=lambda g: g["published"])
f_["eps_guides"].sort(key=lambda g: g["published"])

# ── no dividend (each 10-K repeats it) ──
for k, fy in enumerate(sorted(TENK)):
    f_["dividends"].append({"published": TENK[fy][1], "quarterly": 0.0, "source": sid[("10-K", fy)],
                            "note": f"no dividend: '{vintages[-4 + k]['no_dividend_quote']}' (the FY{fy} 10-K)"})

f_["_doc"] = ("Point-in-time fact sheet for FISV retrospectives (retro/build_fisv.py): Fiserv, Inc. (Nasdaq: FISV, CIK 798354). Generated by "
              "retro/generators/fisv/gen_fisv.py (2008-2009), gen_fisv_1013.py (2010-2013), gen_fisv_1417.py (2014-2017) and "
              "gen_fisv_1821.py (2018-2021) from Fiserv's own SEC filings; do not edit by hand.")

# every earlier fact unchanged
SORTED = ("guide_words", "rev_guides", "adj_eps_guides", "eps_guides")
for k in old:
    if k in ("_doc", "price_basis"):
        continue
    if isinstance(old[k], list):
        assert f_[k][:len(old[k])] == old[k] or k in SORTED, k
    elif isinstance(old[k], dict):
        assert all(f_[k][x] == old[k][x] for x in old[k]), k
for k in SORTED:
    assert all(x in f_[k] for x in old[k]) and [x for x in f_[k] if x["published"] <= "2017-12-31"] == old[k], k
for x in f_["sources"].values():
    assert x["published"] <= "2021-12-31", x
with open(A.out, "w", encoding="utf-8") as fh:
    json.dump(f_, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_fisv_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(f_['prints'])} prints, {len(vintages)} vintages; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages[-4:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["tax_rate"])
for p in f_["prints"][-16:]:
    print(p["quarter"], {k: p[k] for k in ("sales_pct", "ps_pct", "internal_pct", "eps_q", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp",
                                          "diluted_shares_m")}, p.get("fy_actual", {}).get("eps"))
