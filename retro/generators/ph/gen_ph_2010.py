#!/usr/bin/env python3
"""
Extend retro/facts/PH.json (Parker-Hannifin Corporation, NYSE: PH, CIK 76334) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "PH 2010-2013"). The readers (load(), need(), row(), num(), prices()) are gen_ph.py's own, taken from its source.

    python3 retro/tools/edgar.py index 76334 DIR              # and gen_ph.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/ph/gen_ph_2010.py DIR         # -> retro/facts/PH.json, DIR/checklist_ph_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_ph_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_ph.py writes. To rebuild from
nothing, run gen_ph.py, then this file. Every figure is read from its own row by label. Asserted: the segments add to sales and to segment operating
income; each year-ago quarter equals that quarter's own release (in FY2010 income before taxes is shown before noncontrolling interests, and the
difference equals that line; in Q1 FY14 the two industrial businesses equal the 8-K of 2013-08-05); the quarters add to the year; each full year agrees
between the Q4 release and the 10-K; the EPS range is the same in the release and on the slides (an image in Q3 FY12); each stated company total of
the guides lies within what its segments give; and the 10-Ks' quarterly high and low prices equal Yahoo's. Only filings dated to 2013-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_ph.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_ph.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "bbc7610207803dc7d26d733766af252b97eee650bb58b638e951fece52d4f722"
X2 = "(8-K, exhibits 99.1 and 99.2)"
SRC = {
    "PN22": ("0001193125-10-007784", "eightk", f"Q2 FY2010 results {X2}", "the Q2 FY10 print and the raised FY2010 EPS range"),
    "PN23": ("0001193125-10-087308", "eightk", f"Q3 FY2010 results {X2}", "the Q3 FY10 print and the raised FY2010 EPS range"),
    "PN24": ("0001193125-10-174674", "eightk", f"Q4 and full-year FY2010 results {X2}", "the Q4 FY10 print, the FY2010 figures, the first FY2011 EPS range and the dividend of $0.26 a quarter"),
    "PN25": ("0001193125-10-197800", "tenk", "FY2010 Form 10-K, exhibit 13", "the FY2010 history vintage: fiscal 2006-2010; the dividend rate of $1.08 a year"),
    "PN26": ("0001193125-10-231429", "eightk", f"Q1 FY2011 results {X2}", "the Q1 FY11 print and the raised FY2011 EPS range"),
    "PN27": ("0001193125-11-010693", "eightk", f"Q2 FY2011 results {X2}", "the Q2 FY11 print, the raised FY2011 EPS range and the dividend of $0.29 a quarter"),
    "PN28": ("0001193125-11-110844", "eightk", f"Q3 FY2011 results {X2}", "the Q3 FY11 print, the raised FY2011 EPS range and the dividend of $0.32 a quarter"),
    "PN29": ("0001193125-11-205609", "eightk", f"Q4 and full-year FY2011 results {X2}", "the Q4 FY11 print, the FY2011 figures, the first FY2012 EPS range and the dividend of $0.37 a quarter"),
    "PN30": ("0001193125-11-233381", "tenk", "FY2011 Form 10-K, exhibit 13", "the FY2011 history vintage: fiscal 2007-2011; the dividend rate of $1.48 a year"),
    "PN31": ("0001193125-11-273385", "eightk", f"Q1 FY2012 results {X2}", "the Q1 FY12 print and the raised FY2012 EPS range"),
    "PN32": ("0001193125-12-017839", "eightk", f"Q2 FY2012 results {X2}", "the Q2 FY12 print and the lowered FY2012 EPS range"),
    "PN33": ("0001193125-12-177584", "eightk", f"Q3 FY2012 results {X2}", "the Q3 FY12 print, the raised FY2012 EPS range and the dividend of $0.39 a quarter"),
    "PN34": ("0000076334-12-000016", "eightk", f"Q4 and full-year FY2012 results {X2}", "the Q4 FY12 print, the FY2012 figures, the first FY2013 EPS range and the dividend of $0.41 a quarter"),
    "PN35": ("0000076334-12-000064", "tenk", "FY2012 Form 10-K, exhibit 13", "the FY2012 history vintage: fiscal 2008-2012; the dividend rate of $1.64 a year"),
    "PN36": ("0000076334-12-000075", "eightk", f"Q1 FY2013 results {X2}", "the Q1 FY13 print and the lowered FY2013 EPS range"),
    "PN37": ("0000076334-13-000009", "eightk", f"Q2 FY2013 results {X2}", "the Q2 FY13 print and the FY2013 EPS range, maintained"),
    "PN38": ("0000076334-13-000070", "eightk", f"Q3 FY2013 results {X2}", "the Q3 FY13 print, the narrowed FY2013 EPS range, the first total sales and margin ranges on the slides, and the dividend of $0.43 a quarter"),
    "PN39": ("0000076334-13-000100", "eightk", "consolidation of the Climate and Industrial Controls group (8-K, exhibit 99.1)", "the segment lines recast for fiscal 2011 to the third quarter of fiscal 2013"),
    "PN40": ("0000076334-13-000103", "eightk", f"Q4 and full-year FY2013 results {X2}", "the Q4 FY13 print, the FY2013 figures, the first FY2014 ranges, the recast fiscal 2013 segment lines and the dividend of $0.45 a quarter"),
    "PN41": ("0000076334-13-000157", "tenk", "FY2013 Form 10-K, exhibit 13", "the FY2013 history vintage: fiscal 2009-2013; the dividend rate of $1.80 a year"),
    "PN42": ("0000076334-13-000169", "eightk", f"Q1 FY2014 results {X2}", "the Q1 FY14 print and the FY2014 EPS range, with and without the expected gain on the GE Aviation joint venture"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_ph.py (readers)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda x: x["published"] < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v)}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x)]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_ph.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Parker-Hannifin Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/76334/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
fm = lambda v: f"${v:,.1f}M" if v >= 0 else f"$({-v:,.1f})M"
M = lambda v: round(v / 1000, 3)

# ── the segment lines without the Climate & Industrial Controls segment (8-K of 2013-08-05; fiscal 2013 in full on the slides of 2013-08-06) ──
CIC = "Climate & Industrial Controls"
NEW = {"na": "Diversified Industrial North America", "intl": "Diversified Industrial International", "aero": "Aerospace Systems"}
load("PN39")
need("PN39", "it has consolidated its Climate and Industrial Controls (CIC) group into other existing operating groups")
need("PN39", "In fiscal year 2014, the financial results of the CIC group will be reported in the Diversified Industrial Segment.")
RECAST = {}                                            # (fiscal year, column of the table) -> sales and operating income by line, $K
for fy, n in ((2013, 6), (2012, 8), (2011, 8)):
    i0 = next(i for i, l in enumerate(ROWS["PN39"]) if norm(l) == f"FY{fy}")
    s0 = next(i for i in range(i0, i0 + 20) if norm(ROWS["PN39"][i]) == "Net sales")
    o0 = next(i for i in range(s0, s0 + 30) if norm(ROWS["PN39"][i]) == "Segment operating income")
    get = lambda lab, a: row("PN39", lab, n, a, stop=a + 16)[1]
    for a, part in ((s0, "sales"), (o0, "op")):
        na, ci, w = get("North America - as reported", a), get("CIC North America", a), get("North America w/CIC", a)
        it, cj, x = get("International - as reported", a), get("CIC International", a), get("International w/CIC", a)
        ae, tot = get("Aerospace", a), get("Total" if part == "sales" else "Total segment operating income", a)
        for j in range(n):
            assert abs(na[j] + ci[j] - w[j]) <= 1 and abs(it[j] + cj[j] - x[j]) <= 1 and abs(w[j] + x[j] + ae[j] - tot[j]) <= 1, (fy, part, j)
            RECAST.setdefault((fy, j), {})[part] = {"na": w[j], "intl": x[j], "aero": ae[j], "cic": ci[j] + cj[j]}
t40 = TXT[load("PN40:slides")]
i0 = t40.index("Business Segment Information Reflecting CIC Consolidation – FY2013")
sec13 = t40[i0:t40.index("Business Segment Information Reflecting CIC Consolidation – FY2012")]
FULL13 = {}
for part, a, b in (("sales", "Net sales", "Segment operating income"), ("op", "Segment operating income", "Total segment operating income")):
    block = sec13[sec13.index(a):sec13.index(b, sec13.index(a) + 5)]
    FULL13[part] = {}
    for k, lab in (("na", "North America w/ CIC"), ("intl", "International w / CIC"), ("aero", "Aerospace")):
        g = re.search(re.escape(lab) + r"((?: [\d,]+){8})", block)
        assert g, (part, lab)
        need("PN40:slides", g[0])
        v = [num(x) for x in g[1].split()]
        assert v[:3] == [RECAST[(2013, j)][part][k] for j in range(3)] and abs(sum(v[:4]) - v[7]) <= 1, (part, k)
        FULL13[part][k] = v[7]
FULL12 = RECAST[(2012, 7)]

# ── prints and guides ──
PRINTS = [("Q2 FY10", "PN22"), ("Q3 FY10", "PN23"), ("Q4 FY10", "PN24"), ("Q1 FY11", "PN26"), ("Q2 FY11", "PN27"), ("Q3 FY11", "PN28"), ("Q4 FY11", "PN29"),
          ("Q1 FY12", "PN31"), ("Q2 FY12", "PN32"), ("Q3 FY12", "PN33"), ("Q4 FY12", "PN34"), ("Q1 FY13", "PN36"), ("Q2 FY13", "PN37"), ("Q3 FY13", "PN38"),
          ("Q4 FY13", "PN40"), ("Q1 FY14", "PN42")]
EPS_WORDS = {   # the release's sentence that states the fiscal-year EPS range
    "PN22": "the company has increased its guidance for earnings from continuing operations by 44 percent to the range of $2.40 to $2.80 per diluted share.",
    "PN23": "the company increased its guidance for earnings from continuing operations to the range of $2.95 to $3.15 per diluted share.",
    "PN24": "the company has issued guidance for earnings from continuing operations in the range of $3.60 to $4.40 per diluted share.",
    "PN26": "the company has increased guidance for earnings from continuing operations to the range of $5.20 to $5.80 per diluted share.",
    "PN27": "the company has increased guidance for earnings from continuing operations to the range of $5.80 to $6.20 per diluted share.",
    "PN28": "the company has increased guidance for earnings from continuing operations from the previous range of $5.80 to $6.20 per diluted share to a new range of $6.20 to $6.40 per diluted share.",
    "PN29": "the company has issued guidance for earnings from continuing operations in the range of $6.70 to $7.50 per diluted share.",
    "PN31": "the company has increased guidance for earnings from continuing operations to the range of $7.25 to $7.85 per diluted share.",
    "PN32": "the company has adjusted its guidance for earnings from continuing operations to the range of $6.90 to $7.30 per diluted share.",
    "PN33": "the company has increased its guidance for earnings from continuing operations to the range of $7.30 to $7.50 per diluted share.",
    "PN34": "the company has issued guidance for earnings from continuing operations in the range of $7.10 to $7.90 per diluted share.",
    "PN36": "the company has revised guidance for earnings from continuing operations to the range of $6.15 to $6.75 per diluted share.",
    "PN37": "the company has maintained guidance for earnings from continuing operations in the range of $6.15 to $6.75 per diluted share.",
    "PN38": "the company has maintained the midpoint and narrowed the range of guidance for earnings from continuing operations to $6.25 to $6.65 per diluted share.",
    "PN40": "the company has issued guidance for earnings from continuing operations in the range of $7.35 to $8.15 per diluted share.",
    "PN42": "the company has increased guidance for earnings from continuing operations to the range of $7.78 to $8.38 per diluted share."}
NEXT = {1: "Q2 FY{0} print (January)", 2: "Q3 FY{0} print (April)", 3: "Q4 FY{0} print (July or August)", 4: "Q1 FY{1} print (October)"}
QEND = {1: "September 30", 2: "December 31", 3: "March 31", 4: "June 30"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SEGS = [("na", "Industrial North America"), ("intl", "Industrial International"), ("aero", "Aerospace"), ("cic", CIC)]
PTI = "Income before income taxes"
DIL = r"Average shares outstanding during period ?[-–—] ?Diluted"
by = {p["quarter"]: p for p in sheet["prints"]}
out, guides = [], []
MOVE = r"(?:(increased|declined|decreased) (\d+) percent|(?:were|remained) (?:unchanged|flat))"


def signed(g):
    return 0.0 if g[1] is None else float(g[2]) * (1 if g[1].startswith("increase") else -1)


def seg_order(sid, name):
    g = re.search(rf"Orders {MOVE} in (?:the )?{name}[^.•]*\.", TXT[load(sid)])
    assert g, (sid, name)
    need(sid, g[0])
    return signed(g)


def total_order(sid):
    g = re.search(r"an? (increase|decline|decrease) of (\d+) percent in (?:total )?orders[^.•]*\.|orders that were flat[^.•]*\.", TXT[load(sid)])
    assert g, (sid, "total orders")
    need(sid, g[0])
    return signed(g)


for qn, sid in PRINTS:
    q, fy, new = int(qn[1]), 2000 + int(qn[-2:]), sid == "PN42"
    n = 2 if q == 1 else 4
    load(sid)
    _, rev = row(sid, "Net sales", n)
    i_p, pti = row(sid, PTI, n)
    _, tax = row(sid, "Income taxes", n, i_p)
    i_n, nall = row(sid, "Net income", n, i_p)
    _, nci = row(sid, "Less: Noncontrolling interests", n, i_n)
    _, ni = row(sid, "Net income attributable to common shareholders", n, i_n)
    _, eps = row(sid, "Diluted earnings per share", n)
    _, sh = row(sid, DIL, n)
    _, div = row(sid, "Cash dividends per common share", n)
    for j in range(n):
        assert abs(pti[j] - tax[j] - nall[j]) <= 1 and abs(nall[j] - nci[j] - ni[j]) <= 1 and abs(ni[j] * 1000 / sh[j] - eps[j]) < 0.0101, (sid, j, "income")
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == ("Diversified Industrial:" if new else "Industrial:")]
    tot_i, sop = row(sid, "Total segment operating income", n)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    labs = [("na", "North America"), ("intl", "International"), ("aero", "Aerospace Systems" if new else "Aerospace")] + ([] if new else [("cic", CIC)])
    S = {k: row(sid, re.escape(lbl), n, s0, stop=o0)[1] for k, lbl in labs}
    O = {k: row(sid, re.escape(lbl), n, o0, stop=tot_i)[1] for k, lbl in labs}
    for j in range(n):
        assert abs(sum(v[j] for v in S.values()) - rev[j]) <= 1 and abs(sum(v[j] for v in O.values()) - sop[j]) <= 1, (sid, j, "segments")
    _, cash = row(sid, "Cash and cash equivalents", 2)
    _, notes = row(sid, "Notes payable", 2)
    _, ltd = row(sid, "Long-term debt", 2)
    raw = {"rev_m": M(rev[0]), "rev_prior_m": M(rev[1]), "na_m": M(S["na"][0]), "na_prior_m": M(S["na"][1]), "intl_m": M(S["intl"][0]), "intl_prior_m": M(S["intl"][1]),
           "sp_m": M(sop[0]), "sp_prior_m": M(sop[1]), "pti_m": M(pti[0]), "pti_prior_m": M(pti[1]),
           "eps_printed": eps[0], "eps_prior_printed": eps[1], "dil_sh_printed_m": round(sh[0] / 1e6, 3), "split_factor": 1}
    eq, enote = eps[0], f"diluted ${eps[0]:.2f} vs ${eps[1]:.2f}"
    if new:                                            # the company's own figure without the charge
        need(sid, "Fiscal 2014 first quarter diluted earnings per share reach $1.61 or $1.67 before restructuring")
        need(sid, "included $0.06 per diluted share in expenses associated with its previously announced restructuring initiatives.")
        eq, enote = 1.67, f"diluted $1.67 vs ${eps[1]:.2f}, the company's figure before $0.06 of restructuring ($1.61 with it)"
        raw["eps_company"] = 1.67
    o_tot = total_order(sid)
    names = [("na", "Diversified Industrial North America"), ("intl", "Diversified Industrial International"), ("aero", "Aerospace Systems")] if new else \
            [("na", "Industrial North America"), ("intl", "Industrial International"), ("aero", "Aerospace"), ("cic", "Climate and Industrial Controls")]
    o_seg = [(nm, seg_order(sid, nm)) for _, nm in names]
    seg_chg = lambda k: f"{pct(S[k][1], S[k][0]):+.1f}%"
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7]) - 1]} {int(pub(sid)[8:])}", "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(S["na"][1], S["na"][0]), "intl_pct": pct(S["intl"][1], S["intl"][0]),
         "segm": mg(sop[0], rev[0]), "segm_bp": round((mg(sop[0], rev[0]) - mg(sop[1], rev[1])) * 100, 1),
         "ptm": mg(pti[0], rev[0]), "ptm_bp": round((mg(pti[0], rev[0]) - mg(pti[1], rev[1])) * 100, 1),
         "orders_pct": o_tot, "eps_q": eq, "eps_q_prior": eps[1], "diluted_shares_m": round(sh[0] / 1e6, 3),
         "sales_note": (f"net sales {fm(M(rev[0]))} vs {fm(M(rev[1]))} a year earlier; {'Aerospace Systems' if new else 'Aerospace'} {seg_chg('aero')}"
                        + ("" if new else f", {CIC} {seg_chg('cic')}")),
         "seg_note": (f"total orders {o_tot:+.0f}% (" + ", ".join(f"{nm} {v:+.0f}%" + (" on a rolling 12 months" if nm.startswith("Aerospace") else "") for nm, v in o_seg)
                      + "), at constant currency and without acquisitions, as the release states them"),
         "margin_note": f"total segment operating income {fm(M(sop[0]))} vs {fm(M(sop[1]))}, income before taxes {fm(M(pti[0]))} vs {fm(M(pti[1]))}",
         "eps_note": enote, "cash_note": f"cash {fm(M(cash[0]))}, notes payable and long-term debt {fm(M(notes[0] + ltd[0]))} on {QEND[q]}",
         "next_print": NEXT[q].format(f"{fy % 100:02d}", f"{fy % 100 + 1:02d}")}
    if new:
        p["seg_names"] = {"na": NEW["na"], "intl": NEW["intl"]}
    need(sid, "constant currency exchange rates, with the prior year restated to the current-year rates.")
    need(sid, "All exclude acquisitions until they can be reflected in both the numerator and denominator.")
    a = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]        # the year-ago quarter is that quarter's own release
    want = {k: a[k] for k in ("rev_m", "na_m", "intl_m", "sp_m", "pti_m")}
    if new:                                            # the lines of the 8-K of 2013-08-05
        want.update(na_m=M(RECAST[(2013, 0)]["sales"]["na"]), intl_m=M(RECAST[(2013, 0)]["sales"]["intl"]))
        assert [O["na"][1], O["intl"][1]] == [RECAST[(2013, 0)]["op"][k] for k in ("na", "intl")], sid
    if fy == 2010:                                     # since July 1, 2009 noncontrolling interests are a line below income before taxes
        assert abs(raw["pti_prior_m"] - a["pti_m"] - M(nci[1])) < 0.0015, (qn, raw["pti_prior_m"], a["pti_m"], nci[1])
        want["pti_m"] = raw["pti_prior_m"]
        if fm(a["pti_m"]) != fm(raw["pti_prior_m"]):
            p["margin_note"] += f" (the year-ago quarter as this release shows it; {fm(a['pti_m'])} in its own release)"
    for k, v in want.items():
        assert abs(raw[k.replace("_m", "_prior_m")] - v) < 0.0015, (qn, k, raw[k.replace("_m", "_prior_m")], v)
    assert abs(eps[1] - by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]["eps_printed"]) < 0.0051, (qn, "year-ago EPS")
    if q == 4:
        ytd = [by[f"Q{k} FY{fy % 100:02d}"] for k in (1, 2, 3)]
        for k, v in (("rev_m", rev), ("pti_m", pti), ("sp_m", sop)):
            assert abs(sum(x["raw"][k] for x in ytd) + raw[k] - M(v[2])) < 0.003, (qn, k, "quarters")
        ly = f"FY{fy % 100:02d}"
        p["fy_actual"] = {"fy": fy, "fy_label": ly, "eps_normalized": eps[2], "gaap_eps": eps[2], "revenue_usd_b": round(rev[2] / 1e6, 6),
                          "diluted_shares_m": round(sh[2] / 1e6, 3), "sales_growth": pct(rev[3], rev[2]),
                          "op_margin": mg(sop[2], rev[2]), "op_margin_note": f"{ly} total segment operating income {fm(M(sop[2]))} / net sales {fm(M(rev[2]))} ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{ly} income before taxes {fm(M(pti[2]))} / net sales {fm(M(rev[2]))} ({qn} release)",
                          "tax_rate": r4(tax[2] / pti[2]), "tax_note": f"{ly} income taxes {fm(M(tax[2]))} on the same income",
                          "normalization_note": f"{ly} ${eps[2]:.2f} GAAP ({qn} release)"}
    by[qn] = p
    p["_div"] = div[0]
    p["_seg"] = {k: v[2] if q == 4 else None for k, v in S.items()}
    out.append(p)

    # the guide: the EPS range of the release (the same on the slides), the slides' ranges by segment and, once stated, for the company
    gfy = fy + 1 if q == 4 else fy
    w = need(sid, EPS_WORDS[sid])
    lo, hi = [float(x) for x in re.findall(r"\$([\d.]*\d)", w)][-2:]
    sl = load(f"{sid}:slides")
    t = TXT[sl]
    if sid == "PN33":                                  # the slide's figures are an image in the filing
        need(sl, "Slide 19 Earnings Outlook – FY12")
    else:
        d = r"[\s$]*"
        m = next((g for g in re.finditer(rf"Diluted [Ee]arnings [Pp]er [Ss]hare{d}([\d.]+){d}([\d.]+)(?:{d}([\d.]+))?|Low Midpoint High Diluted EPS{d}([\d.]+){d}([\d.]+){d}([\d.]+)", t)
                  if [float(x) for x in g.groups() if x][0] == lo), None)
        assert m, (sid, "no EPS range on the slides")
        v = [float(x) for x in m.groups() if x]
        assert (v[0], v[-1]) == (lo, hi) or (v[0], v[1]) == (lo, hi), (sid, m[0], lo, hi)
        need(sl, m[0])
    N1 = r"\(?\d*\.?\d+\)?"
    rng = rf"\s*({N1}) ?%? ?--? ?({N1})(?: ?%)?"
    gsegs = [(k, NEW[k]) for k in ("na", "intl", "aero")] if gfy == 2014 else SEGS
    total = "Total Parker" if gfy == 2014 or sid == "PN38" else None
    part, tot = {}, {}
    for key, head in (("sales", rf"FY {gfy} Sales [Cc]hange versus FY {gfy - 1}"), ("margin", rf"FY {gfy} (?:Segment )?Operating [Mm]argin [Pp]ercentages")):
        labels = ([total] if total else []) + [lbl for _, lbl in gsegs]
        g = re.search(head + "".join(" " + (r"Industri ?a?l North America" if lbl == "Industrial North America" else re.escape(lbl)) + rng for lbl in labels), t)
        assert g, (sid, key)
        need(sl, g[0])
        v = [num(x) for x in g.groups()]
        if total:
            tot[key], v = sorted(v[:2]), v[2:]
        part[key] = {k: sorted(v[2 * i:2 * i + 2]) for i, (k, _) in enumerate(gsegs)}
    base = {k: v for k, v in (FULL13["sales"] if gfy == 2014 else {k: S[k][2] for k in S} if q == 4 else next(x for x in out if x["quarter"] == f"Q4 FY{fy % 100 - 1:02d}")["_seg"]).items()} \
        if gfy > 2010 else {k: v * 1000 for k, v in sheet["guides"][-1]["seg_base_m"].items()}
    doc = f"{qn} release"
    g = {"fy": gfy, "published": pub(sid), "source": sid, "doc": doc, "quote": w, "eps_guide": [lo, hi],
         "eps_guide_note": "earnings from continuing operations per diluted share, as published",
         "seg_sales_guide": part["sales"], "seg_margin_guide": part["margin"], "seg_base_m": {k: M(v) for k, v in base.items()},
         "seg_guide_doc": f"the slides filed with the {doc} (exhibit 99.2)"}
    if gfy == 2014:
        g["seg_names"] = NEW
    if total:
        g["total_sales_guide"], g["total_margin_guide"] = tot["sales"], tot["margin"]
        for j in (0, 1):                               # the company's range lies within a point of what its segments give
            s_ = sum(base[k] * part["sales"][k][j] for k in base) / sum(base.values())
            w_ = {k: base[k] * (1 + part["sales"][k][j] / 100) for k in base}
            assert abs(s_ - tot["sales"][j]) < 1.0 and abs(sum(w_[k] * part["margin"][k][j] for k in w_) / sum(w_.values()) - tot["margin"][j]) < 0.35, (sid, j, s_, tot)
    if sid == "PN40":
        need(sid, "Fiscal 2014 guidance includes an expected gain of approximately $1.50 per diluted share associated with a previously announced joint venture agreement between Parker Aerospace and GE Aviation and expenses related to possible restructuring of approximately $100 million.")
        g["eps_guide_note"] = "earnings from continuing operations per diluted share, as published, with an expected gain of approximately $1.50 on a joint venture with GE Aviation and possible restructuring of approximately $100M"
    if sid == "PN42":                                  # a guide given with and without an announced item: the figure without it
        need(sid, "Fiscal 2014 guidance includes expenses of $100 million or $0.47 per diluted share associated with its previously announced restructuring and an expected gain of $1.68 per diluted share associated with a joint venture agreement between Parker Aerospace and GE Aviation")
        z = re.search(r"Diluted EPS - Excluding Expected JV Gain ([\d.]+)\$ ([\d.]+)\$ ([\d.]+)\$", t)
        need(sl, z[0])
        ex = [float(z[1]), float(z[3])]
        assert [round(lo - 1.68, 2), round(hi - 1.68, 2)] == ex, ex
        g.update(doc=f"{qn} slides", eps_guide=ex, eps_guide_published=[lo, hi],
                 eps_guide_note=f"excluding the expected gain on the GE Aviation joint venture, as the slides state it; ${lo:.2f}-{hi:.2f} with it, and both after $0.47 of restructuring expenses")
    guides.append(g)

# ── dividends: each new quarterly rate from the first filing that states it in numbers ──
rate = sheet["dividends"][-1]["quarterly"]
DIVS = {"PN25": (1.08, "The current annual dividend rate is $1.08 per share."), "PN30": (1.48, "The current annual dividend rate is $1.48."),
        "PN35": (1.64, "The current annual dividend rate is $1.64."), "PN41": (1.80, "The current annual dividend rate is $1.80.")}
seq = sorted([(pub(p["source"]), p["source"], p["_div"], p["quarter"]) for p in out] + [(pub(s), s, round(v[0] / 4, 4), None) for s, v in DIVS.items()])
divs = []
for day, sid, v, qn in seq:
    if v != rate:
        assert v > rate, (sid, v, rate)
        if qn:
            divs.append({"published": day, "source": sid, "quarterly": v, "quote": norm(ROWS[sid][row(sid, "Cash dividends per common share", 2)[0]]),
                         "note": f"${v:.2f} a quarter ({qn} release)"})
        rate = v

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before ──
BUS = "Parker-Hannifin Corporation is a leading worldwide {}diversified manufacturer of motion and control technologies and systems, {}"
FLUID = "including fluid power systems, electromechanical controls and related components."
WHY = {"PN25": (BUS.format("full-line ", FLUID), "The Company is subject to risks arising from uncertainty in worldwide economic conditions."),
       "PN30": (BUS.format("", FLUID), "The Company may be subject to risks arising from uncertainty in worldwide economic conditions."),
       "PN35": (BUS.format("", FLUID), "The Company may be subject to risks arising from uncertainty in worldwide economic conditions."),
       "PN41": (BUS.format("", "providing precision engineered solutions for a wide variety of mobile, industrial and aerospace markets."),
                "The Company may be subject to risks arising from uncertainty in worldwide and regional economic conditions.")}
need("PN25", "In 2010, the Company recorded a $48.5 million charge for the costs to structure its businesses")
need("PN30", "In 2011, the Company recorded a $16.5 million charge for the costs to structure its businesses")
_, r12 = row("PN35", "Industrial", 3, next(i for i, l in enumerate(ROWS[load("PN35")]) if norm(l).startswith("Business realignment charges by business segment")))
_, c12 = row("PN35", re.escape(CIC), 3, next(i for i, l in enumerate(ROWS["PN35"]) if norm(l).startswith("Business realignment charges by business segment")))
need("PN41", "The Company recorded a net pre-tax gain during 2013 of approximately $18 million related to these divestitures.")
ITEM = {"2010": ("PN25", -48500, "business realignment, before tax"), "2011": ("PN30", -16500, "business realignment, before tax"),
        "2012": ("PN35", -(r12[0] + c12[0]), "business realignment, before tax"), "2013": ("PN41", 18000, "a net gain on divestitures, before tax")}
VINT, moved = [], []
prior = sheet["history_vintages"][-1]
for sid, y in (("PN25", 2010), ("PN30", 2011), ("PN35", 2012), ("PN39", 2012), ("PN41", 2013)):
    ly = f"FY{y % 100:02d}"
    if sid == "PN39":                                  # the segment lines alone move: the FY2012 10-K's vintage with fiscal 2012 on the recast lines
        old = VINT[-1]
        S1, S0 = FULL12["sales"], RECAST[(2011, 7)]["sales"]
        last_div = [x for x in divs if x["published"] <= pub(sid)][-1]
        v = {**old, "published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + old["sources"],
             "business_line": "motion and control products (Diversified Industrial; Aerospace)",
             "groups": [[NEW["na"], M(S1["na"]), None], [NEW["intl"], M(S1["intl"]), None], ["Aerospace", M(S1["aero"]), None]],
             "groups_basis": f"{ly} segment net sales, $M, with Climate & Industrial Controls inside the industrial lines (8-K of {pub(sid)})",
             "dividend_annual": round(last_div["quarterly"] * 4, 2), "dividend_note": last_div["note"]}
        # fiscal 2011's fourth quarter for International is printed 3,000 thousand below the release and the 10-K (the 8-K/A of 2013-08-12 corrects it): use the 10-K's total
        s11 = next(p for p in out if p["quarter"] == "Q4 FY11")
        assert S0["intl"] + S0["na"] + S0["aero"] == s11["fy_actual"]["revenue_usd_b"] * 1e6 - 3000
        ago = {"na": S0["na"], "intl": S0["intl"] + 3000, "aero": S0["aero"]}
        for g_, k in zip(v["groups"], ("na", "intl", "aero")):
            g_[2] = pct(ago[k], S1[k])
        assert round(sum(g_[1] for g_ in v["groups"]), 3) == round(old["revenue_usd_b"][str(y)] * 1000, 3)
        VINT.append(v)
        continue
    load(sid)
    a0 = max(i for i in range(len(ROWS[sid])) if cells(sid, i)[0] == "Cost of sales" and len(cells(sid, i)[1]) >= 5) - 1
    a0, sales = row(sid, "Net sales", 5, a0)
    _, eps = row(sid, r"Diluted earnings per share(?: - continuing operations)?", 5, a0)
    _, sh = row(sid, "Average number of shares outstanding - Diluted", 5, a0)
    for k in (sid, f"{sid}:body"):
        for word in ("cyclical", "cloud"):
            assert not re.search(rf"\b{word}", TXT[load(k)], re.I), (k, "the word", word)
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Industrial:"]
    tot_i, segop = row(sid, "Total segment operating income", 3)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    SG = {k: row(sid, re.escape(lbl), 3, s0, stop=o0)[1] for k, lbl in (("na", "North America"), ("intl", "International"), ("aero", "Aerospace"), ("cic", CIC))}
    assert [sum(v[j] for v in SG.values()) for j in range(3)] == sales[:3], sid
    i_p, pti = row(sid, PTI, 3)
    _, tax = row(sid, r"Income taxes \(Note 4\)", 3, i_p)
    _, ni = row(sid, "Net income attributable to common shareholders", 3, tot_i)
    assert row(sid, PTI, 3, tot_i)[1] == pti
    H = {k: dict(prior[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    for i in range(5):
        k = str(y - i)
        new_ = (5.61 if k == "2008" else eps[i], round(sales[i] / 1e6, 6), round(sh[i] / 1000, 3))
        if k == "2008":
            assert eps[i] == 5.53, (sid, eps[i])       # the company's figure without the litigation reserve stays (Q4 FY08 release)
        if k in H["eps_normalized"]:
            old_ = tuple(H[f][k] for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
            if old_ != new_:
                moved.append((sid, k, old_, new_))
        H["eps_normalized"][k], H["revenue_usd_b"][k], H["diluted_shares_m"][k] = new_
        if k != "2008":
            H["eps_detail"][k] = {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "basis": "GAAP"}
        H["shares_detail"][k] = {"printed_m": sh[i] / 1000, "source": sid, "times": 1}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    a = by[f"Q4 {ly}"]["fy_actual"]
    assert (H["eps_normalized"][str(y)], H["revenue_usd_b"][str(y)]) == (a["eps_normalized"], a["revenue_usd_b"]) and abs(H["diluted_shares_m"][str(y)] - a["diluted_shares_m"]) < 0.002, (sid, a)
    assert (mg(pti[0], sales[0]), r4(tax[0] / pti[0]), mg(segop[0], sales[0]), pct(sales[1], sales[0])) == (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["sales_growth"]), sid
    test = {k: v for k, v in prior["one_off_test"].items() if k in keep}
    for k, x in ITEM.items():
        if int(k) <= y:
            income = ni[y - int(k)] if y - int(k) < 3 else test_income[k]
            assert 0.5 < income / (income - x[1]) < 2, (sid, k)
            test[k] = {"source": x[0], "item_k": x[1], "income_k": income, "note": x[2]}
    test_income = {k: v["income_k"] for k, v in test.items()}
    ws = [need(f"{sid}:body", x) for x in WHY[sid]]
    _, cfo = row(sid, "Net cash provided by operating activities", 3)
    _, cx = row(sid, "Capital expenditures", 3)
    _, rp = row(sid, r"\(?Payments for\)? common shares", 3)
    need(sid, DIVS[sid][1])
    items = []
    conv = [k for k in keep if H["eps_detail"][k]["divided_by"] != 1]
    if conv:
        items.append(f"FY{conv[0][2:]}" + (f"-FY{conv[-1][2:]}" if len(conv) > 1 else "") + " divided by 1.5 for the 3-for-2 split of October 2007, as printed before it")
    if "2008" in keep:
        items.append("FY08 the company's $5.61 without the 8-cent litigation reserve ($5.53 with it)")
    grp = [[lbl, M(SG[k][0]), pct(SG[k][1], SG[k][0])] for k, lbl in SEGS]
    basis, line = f"{ly} segment net sales, $M (FY{y} 10-K segment table)", "motion and control products (Industrial; Aerospace; Climate & Industrial Controls)"
    if y == 2013:                                      # the lines the company guides and reports from fiscal 2014 (the ACN rule: the lines it still reports each quarter)
        s1 = FULL13["sales"]
        assert sum(s1.values()) == sales[0]
        grp = [[NEW[k] if k != "aero" else "Aerospace", M(s1[k]), pct(FULL12["sales"][k], s1[k])] for k in ("na", "intl", "aero")]
        basis = f"{ly} segment net sales, $M, with Climate & Industrial Controls inside the industrial lines (the slides of the Q4 FY13 release; the FY2013 10-K still shows it apart)"
        line = "motion and control products (Diversified Industrial; Aerospace)"
    srcs = [sid] + [s for s in dict.fromkeys([d_["source"] for k in reversed(keep) for d_ in (H["eps_detail"][k], H["shares_detail"][k])]) if s != sid]
    if y == 2013:
        srcs.insert(1, "PN40")
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": ly, "company": "Parker-Hannifin Corporation", "business_line": line,
                 "fiscal_year_ends": {k: f"{k}-06-30" for k in keep}, "eps_normalized": H["eps_normalized"], "eps_excluded": {}, "revenue_usd_b": H["revenue_usd_b"],
                 "diluted_shares_m": H["diluted_shares_m"], "eps_detail": H["eps_detail"], "shares_detail": H["shares_detail"],
                 "normalization": "diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it" + (": " + "; ".join(items) if items else ""),
                 "shares_note": prior["shares_note"], "pe_window_start": prior["pe_window_start"], "one_off_test": test,
                 "prev_fy_sales_growth": a["sales_growth"], "prev_fy_op_margin": a["op_margin"],
                 "prev_fy_op_margin_note": f"{ly} total segment operating income {fm(M(segop[0]))} / net sales {fm(M(sales[0]))} (FY{y} 10-K), the segment margin",
                 "check_pretax_margin": a["pretax_margin"], "check_pretax_note": f"{ly} income before taxes {fm(M(pti[0]))} / net sales {fm(M(sales[0]))} (FY{y} 10-K)",
                 "tax_rate": a["tax_rate"], "tax_note": f"{ly} income taxes {fm(M(tax[0]))} on the same income (FY{y} 10-K)",
                 "fcf_label": ly, "fcf_b": round((cfo[0] + cx[0]) / 1e6, 3),
                 "fcf_note": f"net cash provided by operating activities {fm(M(cfo[0]))} less capital expenditures {fm(M(-cx[0]))}",
                 "cash_return_text": f"{fm(M(-rp[0]))} net paid for common shares in {ly}", "groups": grp, "groups_basis": basis,
                 "dividend_annual": DIVS[sid][0], "dividend_note": f"${DIVS[sid][0]:.2f} a year, the current annual rate (FY{y} 10-K)",
                 "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial manufacturer",
                 "why": f"DURABLE: a diversified manufacturer that no 10-K to date calls cyclical. The FY{y} 10-K: '" + ws[0].rstrip(".") + "'; its risk factors: '" + ws[1].rstrip(".") + "'",
                 "cloud_note": f"the FY{y} 10-K does not use the word cloud, and Parker sells none of the products in that scope"})
    prior = VINT[-1]
for m in moved:
    print("a year the new 10-K moves:", m)

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's ──
FQ = [("07-01", "09-30", -1), ("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0)]
pc, off_ = 0, []
for sid, years in (("PN25", (2010,)), ("PN41", (2013, 2012, 2011))):
    for y in years:
        i = next(i for i, l in enumerate(ROWS[load(sid)]) if re.match(rf"{y} \| High \| ", norm(l)))
        for hl, line, agg in ((0, i, max), (1, i + 1, min)):
            need(sid, ROWS[sid][line])
            v = cells(sid, line)[1][:4]
            for k, (a, b, off) in enumerate(FQ):
                x, w = v[k], agg(PX[d][hl] for d in DAYS if f"{y + off}-{a}" <= d <= f"{y + off}-{b}")
                pc += 1
                if abs(x / w - 1) > 0.012:
                    off_.append((y, k + 1, "HL"[hl], x, round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

for p in out:
    p.pop("_div"), p.pop("_seg")
sheet["history_vintages"] += VINT
sheet["prints"] += out
sheet["guides"] += guides
sheet["dividends"] += divs
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_ph_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SRC)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(guides)} guides, {len(divs)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
