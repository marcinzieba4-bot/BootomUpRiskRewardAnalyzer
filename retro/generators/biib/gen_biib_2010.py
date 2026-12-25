#!/usr/bin/env python3
"""
Extend retro/facts/BIIB.json (Biogen Idec Inc., Nasdaq: BIIB, CIK 875045) with 2010-2013: the facts public from 2010-01-01 to 2013-12-31,
from Biogen Idec's own filings.

    python3 -I retro/generators/biib/gen_biib.py BIIB_DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/biib/gen_biib_2010.py BIIB_DIR [--check]
    python3 -I retro/tools/verbatim.py BIIB_DIR/checklist_biib_2010.json

BIIB_DIR is gen_biib.py's edgar.py download directory (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2010-03-06 --to 2014-03-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
Every earlier source, vintage, print, guide and record is asserted unchanged and this script only appends. The reading helpers (labelled rows,
quotations, the acceptance-time rule) are gen_biib.py's own, executed from its text so that the two scripts read alike. Only filings public on
or before 2013-12-31 enter the sheet. --check compares the output with the committed sheet, cut back to the base first. Later ranges append to
this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_biib.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_biib.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 22                                      # BI1-BI22 are the 2008-2009 sheet's sources
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the 2008-2009 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in LISTS},
            "one_off_tests": {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2008}}
    for k in ("_doc_2010_2013", "company_actions", "theme_readings"):
        BASE.pop(k, None)
assert all(x["published"] < "2010-01-01" for k in LISTS for x in BASE[k]) and "company_actions" not in BASE, "start from gen_biib.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE and [len(BASE[k]) for k in ("prints", "history_vintages", "guides")] == [9, 3, 10]
BASE0 = copy.deepcopy(BASE)
CUTOFF = "2013-12-31"
usd = lambda x: f"${x / 1000:,.1f}M"

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2009: ("0000950123-10-010528", "BI23"), 2010: ("0000950123-11-009300", "BI24"), 2011: ("0001193125-12-039072", "BI25"),
        2012: ("0000875045-13-000006", "BI26")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Biogen Idec Inc. FY{fy} 10-K",
                   "statements of income, selected financial data, cash flows, product revenues, risk factors") for fy, (acc, sid) in TENK.items()}
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0000950123-10-010199", "BI27", "Q1 2010 print (late April)"),
    ("Q1 2010", "0000950123-10-036050", "BI28", "Q2 2010 print (late July)"),
    ("Q2 2010", "0000950123-10-066376", "BI29", "Q3 2010 print (late October)"),
    ("Q3 2010", "0000950123-10-095892", "BI30", "Q4 2010 print (early February)"),
    ("Q4 2010", "0000950123-11-007643", "BI31", "Q1 2011 print (late April)"),
    ("Q1 2011", "0000950123-11-037503", "BI32", "Q2 2011 print (late July)"),
    ("Q2 2011", "0000950123-11-068088", "BI33", "Q3 2011 print (late October)"),
    ("Q3 2011", "0000950123-11-092705", "BI34", "Q4 2011 print (early February)"),
    ("Q4 2011", "0001193125-12-030759", "BI35", "Q1 2012 print (late April)"),
    ("Q1 2012", "0001193125-12-198370", "BI36", "Q2 2012 print (late July)"),
    ("Q2 2012", "0001193125-12-311263", "BI37", "Q3 2012 print (late October)"),
    ("Q3 2012", "0001193125-12-434377", "BI38", "Q4 2012 print (late January)"),
    ("Q4 2012", "0000875045-13-000003", "BI39", "Q1 2013 print (late April)"),
    ("Q1 2013", "0000875045-13-000016", "BI40", "Q2 2013 print (late July)"),
    ("Q2 2013", "0000875045-13-000025", "BI41", "Q3 2013 print (late October)"),
    ("Q3 2013", "0000875045-13-000032", "BI42", "Q4 2013 print (late January)"),
]
UNGUIDED = ("Q1 2010", "Q3 2010", "Q1 2011")               # releases that print no outlook (asserted below)
PREL = {q: source(sid, acc, "eightk", "EX-99*.rows.txt", f"Biogen Idec Inc. {q} earnings release (8-K Item 2.02, exhibit 99)",
                  "statement of income, non-GAAP reconciliation, product revenues" + ("" if q in UNGUIDED else ", guidance")) for q, acc, sid, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
P1011 = source("BI43", "0000950123-10-099782", "eightk", "EX-99*.rows.txt", "Biogen Idec Inc. 8-K of 2010-11-03 (Items 2.05 and 5.02, exhibit 99.1: "
               "framework for growth)", "the restructuring and the revised FY2010 guidance")
P1010 = source("BI44", "0000950123-10-094943", "eightk", "8-K__*.rows.txt", "Biogen Idec Inc. 8-K of 2010-10-21 (Item 1.01: the amended Genentech agreement)",
               "RITUXAN profit shares, ocrelizumab, GA101")
P1106 = source("BI45", "0000950123-11-061038", "eightk", "8-K__*.rows.txt", "Biogen Idec Inc. 8-K of 2011-06-23 (Item 8.01: the Hoechst arbitration)",
               "the expected reduction of RITUXAN revenues in the second quarter of 2011")
P1302 = source("BI46", "0000875045-13-000008", "eightk", "EX-99.1__*.rows.txt", "Biogen Idec Inc. 8-K of 2013-02-06 (Items 1.01 and 8.01, exhibit 99.1: the TYSABRI "
               "purchase from Elan)", "the agreement, its price and the expected effect on 2013 EPS")
P1304 = source("BI47", "0000875045-13-000014", "eightk", "8-K__*.rows.txt", "Biogen Idec Inc. 8-K of 2013-04-02 (Items 1.02 and 2.01: the TYSABRI purchase "
               "completed)", "the closing and the end of the collaboration agreement")

# ══════════════════════════════════════════════════════════════════
# 2. The one-off test (method r2) on 2009-2012, from each Q4 release's own reconciliation table
# ══════════════════════════════════════════════════════════════════
RECON = r"(?i)itemized reconciliation between net income attributable to Biogen Idec,? Inc\. on a GAAP basis"
ONE_OFF = (r"(R&D|SG&A): Restructuring( and severance| and other)?|R&D: Expenses paid by Cardiokine|(2010 )?Restructuring (charges?|initiatives)|(In|Acquired in)-process research and development .*|"
           r"Gain on sale of long lived assets|Fair value adjustment of contingent consideration.*|Noncontrolling interest: .*")
RECUR = r"(R&D|SG&A): Stock option expense|Amortization of acquired intangible assets"


def one_offs(p, col, n):
    """(net income, sum of the listed one-off items net of the noncontrolling interests' part, recurring items, tax effect, items), $ millions"""
    i, tot, rec, tax, items, ni = line_index(p, RECON), 0.0, 0.0, None, [], None
    for l in text(p).split("\n")[i + 1:i + 30]:
        lab = l.split("|")[0].strip()
        if "|" not in l:
            continue
        v = cells(l)
        assert len(v) == n, (p, l)
        quote(p, l)
        if re.match(r"GAAP net income", lab):
            ni = v[col]
        elif re.match(r"Non-GAAP net income", lab):
            assert abs(ni + tot + rec + tax - v[col]) < 0.95, (p, ni, tot, rec, tax, v[col])       # the table adds up (rounded lines)
            return ni, round(tot, 1), round(rec, 1), tax, items
        elif re.match(r"Income tax(es| expense| effect)", lab):
            tax = v[col]
        elif re.fullmatch(RECUR, lab):
            rec += v[col]
        else:
            assert re.fullmatch(ONE_OFF, lab), (p, "an item not read as one-off or recurring", lab)
            tot += v[col]
            if v[col]:
                items.append([lab, v[col]])
    raise AssertionError(p)


SHOW = {}
for y in (2009, 2010, 2011, 2012):
    ni, off, rec, tax, items = one_offs(PREL[f"Q4 {y}"], 2, 4)
    after = off * (1 + tax / (off + rec))
    assert off < ni and after < ni and off > 0, (y, "the one-off test", ni, off, after)          # no year of the range is distorted
    SHOW[y] = {"net_income_m": ni, "one_offs_m": off, "one_offs_after_tax_m": round(after, 1), "reported_over_without": round(ni / (ni + after), 3),
               "items": items, "distorted": False}

# ══════════════════════════════════════════════════════════════════
# 3. The earnings releases, all accepted before the open
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^(REVENUES|Revenues:)( \|.*)?$")
    out = {}
    for k, rx in (("product", r"Product(, net)?"), ("jv", r"Unconsolidated joint business"), ("roy", r"Royalt(ies|y)"), ("corp", r"Corporate partner"),
                  ("total", r"Total revenues"), ("cos", r"Cost of sales.*"), ("pretax", r"(?i)income before income tax.*"),
                  ("taxes", r"(?i)income tax(es| expense)"), ("ni", r"(?i)net income attributable to biogen idec inc\.")):
        out[k], i = row(p, rx, 0, i)
    hits = rows_in(p, i, i + 22, r"(?i)diluted earnings per share.*")
    assert len(hits) == 2, (q, hits)                      # the EPS, then the share count
    for k, (_, l) in zip(("eps", "shares"), hits):
        quote(p, l)
        out[k] = cells(l)
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    for c in range(n):
        assert abs(out["product"][c] + out["jv"][c] + out["roy"][c] + out["corp"][c] - out["total"][c]) <= 2, (q, c)
        assert abs(out["ni"][c] / out["shares"][c] - out["eps"][c]) < 0.011, (q, c)
    out["nongaap"] = row(p, r"Non-GAAP earnings per share ?[—-] ?Diluted", 0, i)[0]
    assert len(out["nongaap"]) == n
    prod = {}
    for blk in range(n // 2):
        t, k = [], line_index(p, r"^PRODUCT REVENUES$", blk, i)
        while True:
            k += 1
            l = text(p).split("\n")[k]
            lab, v = re.sub(r"\s*(®|™|tm|TM)\s*$", "", l.split("|")[0].strip()).upper(), cells(l)
            assert len(v) == 2, (q, l)
            quote(p, l)
            if lab == "TOTAL PRODUCT REVENUES":
                assert v == out["product"][2 * blk:2 * blk + 2], (q, v)
                assert all(abs(sum(x[1][c] for x in t) - v[c]) <= 9 for c in (0, 1)), (q, t)
                break
            t.append((lab, v))
        prod["fy" if blk else "q"] = dict(t)
    out["products"] = prod
    return out


R = {q: release(q) for q, *_ in REL}


def groups_of(avonex, tysabri, product, jv, total, y):
    """the segment bridge's lines ($ thousands, year and prior year), as in the 2008-2009 sheet; the other products are the rest of the line"""
    rest = [product[c] - avonex[c] - tysabri[c] for c in (0, 1)]
    other = [total[c] - product[c] - jv[c] for c in (0, 1)]
    g = [["AVONEX", *avonex], ["RITUXAN joint business", *jv], ["TYSABRI", *tysabri], ["Royalties, corporate partner", *other],
         ["FUMADERM, FAMPYRA, other" if y >= 2011 else "FUMADERM and other", *rest]]
    assert all(x[1] > 0 and x[2] > 0 for x in g) and abs(sum(x[1] for x in g) - total[0]) < 3
    return sorted(([n, BN(a), pct(a, b)] for n, a, b in g), key=lambda x: -x[1])


SAID = {  # one to three sentences of the release: patients, new medicines, and what moved the quarter's margin or revenues
    "Q4 2009": [r"Based upon data available [^.]{0,120} as of the end of December 2009, we estimate that approximately 48,800 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q1 2010": [r"Biogen Idec estimates that as of the end of March 2010 approximately 50,300 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q2 2010": [r"Biogen Idec estimates that as of the end of June 2010 approximately 52,700 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q3 2010": [r"Biogen Idec estimates that as of the end of September 2010 approximately 55,100 patients were on commercial and clinical TYSABRI therapy worldwide",
                r"Year over year comparisons are impacted by an agreement with Knopp Neurosciences\. The impact of this agreement on results for the third quarter of 2010 was \$86 million and \$26 million on a GAAP and non-GAAP basis respectively\."],
    "Q4 2010": [r"as of the end of December 2010, we estimate that approximately 56,600 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q1 2011": [r"as of the end of March 2011, we estimate that approximately 58,400 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q2 2011": [r"as of the end of June 2011, we estimate that approximately 61,500 patients were on commercial and clinical TYSABRI therapy worldwide",
                r"Our share of RITUXAN revenues from our unconsolidated joint business was reduced by approximately \$50 million during the second quarter of 2011 as a result of an accrual "
                r"relating to an intermediate decision in Genentech, Inc\.’s ongoing arbitration with Hoechst GmbH\."],
    "Q3 2011": [r"as of the end of September 2011, we estimate that approximately 63,500 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q4 2011": [r"as of the end of December 2011, we estimate that approximately 64,400 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q1 2012": [r"as of the end of March 2012, we estimate that approximately 66,600 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q2 2012": [r"as of the end of June 2012, we estimate that approximately 69,100 patients were on commercial and clinical TYSABRI therapy worldwide"],
    "Q3 2012": [r"as of the end of September 2012, we estimate that approximately 71,100 patients are on commercial and clinical TYSABRI therapy worldwide"],
    "Q4 2012": [r"as of the end of December 2012, the Company estimates that approximately 72,700 patients were on commercial and clinical TYSABRI therapy worldwide",
                r"During the quarter, we corrected our accounting for taxes on capitalized interest at our Denmark facility\. The error accumulated over several prior years and increased tax expense in the quarter by \$29 million\."],
    "Q1 2013": [r"as of the end of March 2013, the Company estimates that approximately 73,600 patients were on commercial and clinical TYSABRI therapy worldwide",
                r"TECFIDERA is now available to MS patients across the United States\.",
                r"Our share of RITUXAN revenues from our unconsolidated joint business was reduced by approximately \$42 million during the first quarter of 2013 as a result of damages awarded "
                r"against Genentech in its arbitration with Hoechst GmbH\."],
    "Q2 2013": [r"Biogen Idec started booking 100% of TYSABRI revenues", r"We estimate that approximately \$82 million of TECFIDERA revenues in the second quarter represent inventory in the channel "
                r"while revenue generated from underlying patient demand was approximately \$110 million\."],
    "Q3 2013": [r"Global in-market sales of TYSABRI in the third quarter of 2013 totaled \$403 million, remaining flat when compared to TYSABRI global in-market sales in the third quarter of 2012\.",
                r"The Company estimates that approximately \$12 million of U\.S\. TECFIDERA revenues in the third quarter represent incremental inventory in the channel\."],
}
BUY = {
    "Q4 2009": r"During the fourth quarter of 2009, Biogen Idec repurchased 14\.8 million shares of stock at a total cost of \$694 million\.",
    "Q1 2010": r"The Company repurchased and retired 10\.5 million shares at a total cost of \$577\.6 million during the quarter\.",
    "Q2 2010": r"During the second quarter of 2010, Biogen Idec repurchased and retired 20\.8 million shares at a total cost of \$1 billion\.",
    "Q3 2010": r"During the third quarter of 2010, Biogen Idec completed the program by repurchasing and retiring 9 million shares at a total cost of \$468 million\.",
    "Q4 2010": r"During 2010, Biogen Idec repurchased 40\.3 million shares of stock at a total cost of \$2\.1 billion\.",
    "Q1 2011": r"During the first quarter of 2011, Biogen Idec repurchased 2\.8 million shares of stock at a total cost of \$195 million\.",
    "Q2 2011": r"During the second quarter of 2011, Biogen Idec repurchased 2\.2 million shares of stock at a total cost of \$191 million\.",
    "Q1 2012": r"it expects to repurchase an additional \$500 million in shares over the balance of the year for the purpose of retiring shares and returning capital to shareholders\.",
    "Q2 2012": r"completed its previously announced \$500 million share repurchase for the purpose of retiring shares and returning capital to shareholders\.",
    "Q3 2013": r"During the third quarter of 2013, Biogen Idec repurchased 1\.7 million shares of stock at a total cost of approximately \$360 million\."}
EARLIER = {p["quarter"]: p["raw"] for p in BASE["prints"]}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "before the open" in filed and pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    assert (q in BUY) or not re.search(r"(?i)repurchased? .{0,60}shares", norm(text(p))), (q, "a repurchase sentence")
    assert not re.search(r"(?i)(foreign (currency|exchange)|exchange rates?)[^.]{0,120}(revenue|sales)[^.]{0,80}(\$[\d.]+ million|\d+%)", norm(text(p))), (q, "a stated currency effect")
    t, t0 = r["total"][:2]
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    d = r["products"]["q"]
    note = " ".join("'" + sentence(p, x) + "'" for x in SAID[q])
    last = EARLIER.get(f"Q{qn} {fy - 1}")                  # the year-ago column against the release that first printed the quarter
    for k, c in (("rev_m", "total"), ("product_m", "product"), ("jv_m", "jv"), ("cos_m", "cos"), ("pretax_m", "pretax")):
        if last and last[k] != M(r[c][1]):
            assert (c == "pretax" and fy == 2009), (q, "a restated year-ago column", k, last[k], M(r[c][1]))
            note += (f"; the year-ago pre-tax income is this release's own column, {usd(r['pretax'][1])} before noncontrolling interests "
                     f"(the Q{qn} {fy - 1} release printed ${last[k]:,.1f}M after them)")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "jv_m": M(r["jv"][0]), "jv_prior_m": M(r["jv"][1]), "fx_m": None, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": pct(t, t0), "product_pct": pct(*r["product"][:2]), "jv_pct": pct(*r["jv"][:2]),
           "mix_note": (f"product revenues {usd(r['product'][0])} {pct(*r['product'][:2]):+.1f}% (AVONEX {usd(d['AVONEX'][0])} {pct(*d['AVONEX']):+.1f}%, "
                        f"TYSABRI {usd(d['TYSABRI'][0])} {pct(*d['TYSABRI']):+.1f}%"
                        + (f", TECFIDERA {usd(d['TECFIDERA'][0])}, new" if "TECFIDERA" in d else "") + "), revenues from the unconsolidated joint business on RITUXAN "
                        f"{usd(r['jv'][0])} {pct(*r['jv'][:2]):+.1f}%"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": pct(t, t0), "lc_stated": False,
           "lc_note": f"total revenues {pct(t, t0):+.1f}% as reported (the release states no currency effect in figures)",
           "cash_return_text": ("no cash dividend; '" + sentence(p, BUY[q]) + "'") if q in BUY else "no cash dividend; the release states no repurchase of the quarter",
           "next_print": nxt,
           "eps_note": (f"GAAP diluted EPS ${r['eps'][0]:.2f} against ${r['eps'][1]:.2f}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only "
                        "(it removes the amortization of acquired intangible assets and stock option expense, which recur)"),
           "note": note}
    if qn == 4:
        c = {k: v[2:] for k, v in r.items() if k != "products"}
        y, f_, s = f"FY{fy % 100:02d}", r["products"]["fy"], SHOW[fy]
        share = s["one_offs_m"] / s["net_income_m"]
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes {usd(c['pretax'][0])} / total revenues {usd(c['total'][0])} ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "product_pct": pct(*c["product"]), "jv_pct": pct(*c["jv"]),
            "groups": groups_of(f_["AVONEX"], f_["TYSABRI"], c["product"], c["jv"], c["total"], fy),
            "groups_basis": f"{y} revenues by product and source ({q} release)",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4), "tax_note": f"{y} income taxes {usd(c['taxes'][0])} / pre-tax {usd(c['pretax'][0])}",
            "one_off_test": s,
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (its listed one-off items, ${s['one_offs_m']:.1f}M net before tax, are "
                                   f"{'under a tenth' if share < 0.1 else 'under a fifth'} of net income: kept; the company's non-GAAP "
                                   f"${c['nongaap'][0]:.2f} also removes amortization and stock option expense, which recur: shown only)")}
        assert share < 0.2 and abs(s["net_income_m"] - c["ni"][0] / 1000) < 0.06, (q, s)
    PRINTS.append(rec)
    EARLIER[q] = rec["raw"]

# ══════════════════════════════════════════════════════════════════
# 4. The guides: a GAAP EPS range and a revenue growth figure are fields; a floor or words are text
# ══════════════════════════════════════════════════════════════════
GUIDES = []


def guide(fy, sid, p, doc, eps, rev, eps_rx, rev_rx, ng_rx):
    """eps: a range (list), or the floor (float); rev: figures (list), or None for words"""
    e, v, n = sentence(p, eps_rx), sentence(p, rev_rx), sentence(p, ng_rx)
    for x in eps if isinstance(eps, list) else [eps]:
        assert f"${x:.2f}" in e, (doc, x, e)
    assert isinstance(eps, list) == ("between" in e) and ("above" in e) != isinstance(eps, list), (doc, e)
    assert (rev is None) == ("single digit" in v) and all(f"{x}%" in v for x in rev or []), (doc, rev, v)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_quote": e, "rev_quote": v, "nongaap_quote": n}
    g["eps_guide" if isinstance(eps, list) else "eps_bound"] = eps
    if rev:
        g["rev_growth_guide"] = rev if len(rev) == 2 else rev * 2
    GUIDES.append(g)


D_ = lambda x: r"\$" + f"{x:.2f}".replace(".", r"\.")
for q in UNGUIDED:
    assert not re.search(r"(?i)financial guidance|EPS (is|are) expected|revenue growth is expected", norm(text(PREL[q]))), (q, "an outlook")
for q, fy, eps, ng, rev, words in (
        ("Q4 2009", 2010, 3.71, 4.55, None, r"Revenue growth in 2010 is expected to be in the mid single digits\."),
        ("Q2 2010", 2010, 3.82, 4.70, None, r"Revenue growth in 2010 is expected to be in the mid single digits, unchanged from previous guidance\."),
        ("8-K", 2010, 3.65, 4.85, None, r"Revenue growth in 2010 is expected to be in the mid single digits, unchanged from previous guidance\."),
        ("Q4 2010", 2011, 4.82, 5.70, None, r"Revenue growth is expected to be between flat and low single digit versus 2010\."),
        ("Q2 2011", 2011, 4.91, 5.70, None, r"Revenue growth is expected to be in the low to mid-single digits versus 2010\."),
        ("Q3 2011", 2011, 4.91, 5.70, None, r"Revenue growth is expected to be in the mid-single digits versus 2010\."),
        ("Q4 2011", 2012, [5.46, 5.56], [6.10, 6.20], None, r"Revenue growth is expected to be in the low to mid-single digits versus 2011\."),
        ("Q1 2012", 2012, 5.54, 6.15, None, r"Revenue growth is expected to be in the mid-single digits versus 2011\."),
        ("Q2 2012", 2012, 5.44, 6.20, None, r"Revenue growth is expected to be in the mid-single digits versus 2011\."),
        ("Q3 2012", 2012, [5.63, 5.73], [6.40, 6.50], None, r"Revenue growth is expected to be in the mid to high-single digits versus 2011\."),
        ("Q4 2012", 2013, [6.45, 6.55], [7.15, 7.25], [10], r"Revenue growth is expected to be approximately 10%\."),
        ("Q1 2013", 2013, [6.69, 6.79], [7.80, 7.90], [16, 18], r"Revenue growth is expected to be approximately 16% to 18%\."),
        ("Q2 2013", 2013, [7.28, 7.53], [8.25, 8.50], [22, 23], r"Revenue growth is expected to be approximately 22% to 23%\."),
        ("Q3 2013", 2013, [7.50, 7.70], [8.65, 8.85], [23, 25], r"Revenue growth is expected to be approximately 23% to 25%\.")):
    sid, p, doc = ("BI43", P1011, "8-K of 2010-11-03") if q == "8-K" else (SID[q], PREL[q], f"{q} release")
    say = lambda x: rf"between {D_(x[0])} and {D_(x[1])}\." if isinstance(x, list) else rf"above {D_(x)}(, [^.]*)?\."
    guide(fy, sid, p, doc, eps, rev, r"(?<!Non-)GAAP (diluted )?EPS is expected to be " + say(eps), words, r"Non-GAAP diluted EPS is expected to be " + say(ng))
assert [g["published"] for g in GUIDES] == sorted(g["published"] for g in GUIDES)

# ══════════════════════════════════════════════════════════════════
# 5. Company actions announced between two 10-Ks: text only, each from its first filing, in scope until the next 10-K (the events rule)
# ══════════════════════════════════════════════════════════════════
act = lambda sid, name, words, **kw: {"published": SOURCES[sid]["published"], "source": sid, "name": name, "text": words, **kw}
q_ = lambda p, rx: "'" + sentence(p, rx) + "'"
ACTIONS = [
    act("BI44", "genentech_2010", "the amended Genentech agreement (8-K of 2010-10-21): " + q_(P1010, r"Biogen Idec’s share of the co-promotion profits for RITUXAN will change, as summarized in the "
        r"table below, upon the following events") + ", each a later approval or sales level of another anti-CD20 product"),
    act("BI43", "framework_2010", "the restructuring (8-K of 2010-11-03): " + q_(P1011, r"Implementing these changes will result in an estimated \$115 million of restructuring costs, comprised of \$85 million "
        r"for the workforce reduction and \$30 million to close and consolidate facilities\.") + " and '" + sentence(P1011, r"reducing annual costs by approximately \$300 million") + "'"),
    act("BI45", "hoechst_2011", "the Hoechst arbitration (8-K of 2011-06-23): " + q_(P1106, r"We expect that our share of RITUXAN® \(rituximab\) revenues from unconsolidated joint business will be reduced by "
        r"approximately \$50 million during the second quarter of 2011")),
    act("BI46", "tysabri_2013", "the TYSABRI purchase from Elan, agreed and not closed (8-K of 2013-02-06): 'an upfront payment of $3.25Bn plus tiered contingent payments', "
        + q_(P1302, r"Biogen Idec anticipates the transaction will be approximately \$0\.20 to \$0\.30 accretive to 2013 GAAP earnings per share")
        + "; the 2013 guide in force does not include it, so the figures here do not either"),
    act("BI47", "tysabri_2013", "the TYSABRI purchase from Elan (8-K of 2013-04-02): " + q_(P1304, r"the Company paid Elan an upfront cash payment in the aggregate amount of \$3\.25 billion, which payment was funded "
        r"with cash on hand") + " and " + q_(P1304, r"the Company and Elan will continue to share TYSABRI profits equally until April 30, 2013"),
        margin_tail="where acquired research charges and amortization, the TYSABRI rights in it, land"),
]
quote(P1302, "an upfront payment of $3.25Bn plus tiered contingent payments")
assert not re.search(r"(?i)elan's (interest|rights) in tysabri", norm(text(PREL["Q4 2012"]))), "the Q4 2012 guide comes before the purchase"

# ══════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2009-FY2012 10-Ks): the history still starts with 2007
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    """{year: product, joint business, total revenues, cost of sales, income before taxes, taxes, EPS, shares} of the statement of income"""
    p = P10K[fy]
    i = line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$")
    out = {}
    for k, rx in (("product", r"Product(, net)?"), ("jv", r"Unconsolidated joint business"), ("other", r"Other"), ("total", r"Total revenues"),
                  ("cos", r"Cost of sales.*"), ("pretax", r"Income before income tax expense.*"), ("taxes", r"Income tax expense"),
                  ("eps", r"Diluted earnings per share attributable to Biogen Idec Inc\."), ("shares", r"Diluted earnings per share attributable to Biogen Idec Inc\.")):
        out[k], i = row(p, rx, 0, i + 1)
        assert len(out[k]) == 3, (fy, k, out[k])
    assert all(a + b + c == t for a, b, c, t in zip(out["product"], out["jv"], out["other"], out["total"])), fy
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate((fy, fy - 1, fy - 2))}


ST = {fy: statement(fy) for fy in TENK}
for fy in ST:                                             # the 10-Ks restate no earlier year's line, and each equals its Q4 release
    for y in ST[fy]:
        for g in ST:
            assert y not in ST[g] or ST[fy][y] == ST[g][y], (fy, g, y)
    a, r = ST[fy][fy], R[f"Q4 {fy}"]
    assert all(a[k] == r[k][2] for k in ("product", "jv", "total", "cos", "pretax", "taxes", "eps", "shares")), (fy, a)
OPEN = {2009: r"Biogen Idec is a global biotechnology company that creates new standards of care in therapeutic areas with high unmet medical needs\.",
        2010: r"Biogen Idec is a global biotechnology company focused on discovering, developing, manufacturing and marketing products for the treatment of neurological disorders and other serious diseases\.",
        2011: r"Biogen Idec is a global biotechnology company that discovers, develops, manufactures and markets therapies for the treatment of neurodegenerative diseases, hemophilia and autoimmune disorders\.",
        2012: r"Biogen Idec is a global biotechnology company focused on discovering, developing, manufacturing and marketing therapies for the treatment of multiple sclerosis \(MS\) and other autoimmune disorders, "
              r"neurodegenerative diseases and hemophilia\."}
THREE = {2009: "AVONEX, RITUXAN and TYSABRI", 2010: "AVONEX, RITUXAN and TYSABRI", 2011: "AVONEX, TYSABRI and RITUXAN", 2012: "AVONEX, TYSABRI and RITUXAN"}
RISK2 = r"We depend, to a significant extent, on reimbursement from third party payors and a reduction in the extent of reimbursement could reduce our product sales and revenue\."
WHY_OUT = BASE["history_vintages"][-1]["eps_first_excluded"]


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED FINANCIAL DATA")
    five = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, i, i + 40, rx) if len(cells(l)) == 5)
    out = {k: dict(zip(range(fy, fy - 5, -1), five(rx))) for k, rx in (
        ("total", r"Total revenues"), ("eps", r"Diluted earnings per share( attributable to Biogen Idec Inc\.)?"),
        ("shares", r"(Weighted-average s|S)hares used in calculating diluted earnings per share( attributable to Biogen Idec Inc\.)?"),
        ("cash", r"Cash, cash equivalents and marketable securities"))}
    return out


SEL = {fy: selected(fy) for fy in TENK}


def two_years(p, label, y):
    """The product's revenues of the year and the one before in the 10-K's product table ($ millions -> thousands), matched to the Q4 release"""
    want = R[f"Q4 {y}"]["products"]["fy"][label]
    for _, l in rows_in(p, 0, 10 ** 9, label):
        v = cells(l)
        if len(v) >= 2 and abs(v[0] * 1000 - want[0]) < 100 and abs(v[1] * 1000 - want[1]) < 100:
            quote(p, l)
            return [round(v[0] * 1000), round(v[1] * 1000)]
    raise AssertionError((p, label))


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    y, c, c0, sid = f"FY{fy % 100:02d}", s[fy], s[fy - 1], TENK[fy][1]
    eps, esrc, rev, sh, prev = {}, {}, {}, {}, BASE["history_vintages"][-1]
    for yy in range(2007, fy + 1):                        # each year from the latest 10-K that reports it
        k, sel = str(yy), SEL[fy]
        src = max(f for f in ST if f <= fy and yy in ST[f]) if yy >= 2007 else None
        a = ST[src][yy]
        assert yy < fy - 4 or (sel["eps"][yy] == a["eps"] and abs(sel["total"][yy] - a["total"] / 1000) < 0.06 and abs(sel["shares"][yy] - a["shares"] / 1000) < 0.06), (fy, yy)
        eps[k], esrc[k], rev[k], sh[k] = a["eps"], sid if yy >= fy - 4 else TENK[src][1], BN(a["total"]), M(a["shares"])
        assert k not in prev["eps_normalized"] or (prev["eps_normalized"][k], prev["revenue_usd_b"][k], prev["diluted_shares_m"][k]) == (eps[k], rev[k], sh[k]), (fy, k)
    get3 = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$"), 10 ** 9, rx) if len(cells(l)) == 3)[0]
    ocf, capex, buy = get3(r"Net cash flows provided by operating activities"), get3(r"Purchases of property, plant and equipment"), get3(r"Purchase of treasury stock")
    cash = SEL[fy]["cash"][fy] * 1000
    opening, r2 = sentence(p, OPEN[fy]), sentence(p, RISK2)
    r1 = sentence(p, rf"Our current and future revenues depend upon continued sales of our three principal products, {THREE[fy]}, which represented substantially all of our total revenues during {fy}\.")
    assert "cyclical" not in text(p).lower() and "cloud" not in text(p).lower(), fy
    sentence(p, r"We have not paid cash dividends since our inception\.")
    day = SOURCES[sid]["published"]
    return {"published": day, "sources": [sid, "BI8", "BI11", "BI12"], "company": "Biogen Idec Inc.", "exchange": "Nasdaq",
            "fy_label": y, "business_line": prev["business_line"],
            "eps_gaap": {str(k): v for k, v in sorted(SEL[fy]["eps"].items())}, "eps_normalized": eps, "eps_published": {k: day for k in eps}, "eps_sources": esrc,
            "revenue_usd_b": rev, "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": {k: day for k in sh},
            "shares_note": prev["shares_note"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2), "prev_fy_pretax_margin_note": f"{y} income before taxes {usd(c['pretax'])} / total revenues {usd(c['total'])} (FY{fy} 10-K)",
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_product_pct": pct(c["product"], c0["product"]), "prev_fy_jv_pct": pct(c["jv"], c0["jv"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
            "tax_note": f"{y} income taxes {usd(c['taxes'])} / pre-tax {usd(c['pretax'])} (FY{fy} 10-K)", "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash flows provided by operating activities {usd(ocf)} less purchases of property, plant and equipment {usd(-capex)}",
            "cash_b": round(cash / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities {usd(cash)} at year-end", "dividend_annual": 0.0,
            "dividend_note": f"'We have not paid cash dividends since our inception.' (FY{fy} 10-K)",
            "cash_return_text": f"no cash dividend; purchases of treasury stock {usd(-buy)} in {fy} (FY{fy} 10-K, statement of cash flows)",
            "groups": groups_of(two_years(p, "AVONEX", fy), two_years(p, "TYSABRI", fy), [c["product"], c0["product"]], [c["jv"], c0["jv"]], [c["total"], c0["total"]], fy),
            "groups_basis": f"{y} revenues by product and source (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2.rstrip('.')}'; the 10-K nowhere calls the business cyclical",
            "key_tail": (f"Its revenues depend on three principal products, {THREE[fy]}, by the\n"
                         "  company's own risk factors; the bear needs one of them to lose its place in treatment."),
            "pe_window_start": "2007-01-01", "eps_first_excluded": WHY_OUT,
            "normalization": "GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets and stock option expense, which recur, so it is shown only; "
            + ", ".join(f"FY{k[2:]} ${v:.2f}" for k, v in eps.items()) + f" (FY{fy} 10-K" + ("" if fy < 2012 else "; FY07 from the statement of income of the FY2009 10-K") + ")"}


VINTAGES = [vintage(fy) for fy in TENK]
READINGS = {"CLOUD": "names no biotechnology business in its scope, and no Biogen Idec 10-K of FY2009-FY2011 contains the word 'cloud'"}

# ══════════════════════════════════════════════════════════════════
# 7. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2010_2013"] = (
    "Biogen Idec Inc. 2010-2013, appended by retro/generators/biib/gen_biib_2010.py (retro/README.md, 'BIIB 2010-2013'). The rules of 2008-2009 unchanged: GAAP diluted EPS from "
    "2007, a floor or words set no field. company_actions are dated text, no input of any scenario.")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["one_off_tests"] = {**BASE["one_off_tests"], **{str(y): v for y, v in SHOW.items()}}
FACTS["company_actions"] = ACTIONS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits",
         "company_actions", "theme_readings", "one_off_tests", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k in ("sources", "one_off_tests"):
        assert all(FACTS[k][s] == v for s, v in BASE0[k].items()), k
    else:
        assert FACTS[k] == BASE0[k], k
assert all(s["published"] <= CUTOFF for s in FACTS["sources"].values())
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("BIIB.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, +{len(ACTIONS)} actions, {len(FACTS['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_biib_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
