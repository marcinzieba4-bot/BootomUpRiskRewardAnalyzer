#!/usr/bin/env python3
"""
Extend retro/facts/PH.json (Parker-Hannifin Corporation, NYSE: PH, CIK 76334) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "PH 2014-2017"). The readers (need(), row(), num(), prices()) are gen_ph.py's own, taken from its source.

    python3 retro/tools/edgar.py index 76334 DIR
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/ph/gen_ph_2014.py DIR         # -> retro/facts/PH.json, DIR/checklist_ph_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_ph_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_ph_2010.py writes. To rebuild from
nothing, run gen_ph.py, gen_ph_2010.py, then this file. Every figure is read from its own row by label, except the guidance slides of three releases
(IMAGE below), which the filings hold as pictures only and which were read by eye. Asserted: the segments add to sales and to segment operating income;
each year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees between the Q4 release and the 10-K; the
company's adjusted EPS equals the reported one and its listed items; the EPS ranges are the same in the release and on the slides; each stated
company total of the guides lies within what its segments give; the 10-Ks' quarterly high and low prices equal Yahoo's. Only filings dated to
2017-12-31 are read.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_ph.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile("import datetime as dt\n" + _part("import glob", "# ── sources: accession"), os.path.join(HERE, "gen_ph.py"), "exec"))

RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "1e352df90f229a8eedcb21b3c31903af5e7d717b4ab01569567c406be38e97c6"
X2 = "(8-K, exhibits 99.1 and 99.2)"
SRC = {
    "PN43": ("0000076334-14-000005", "eightk", f"Q2 FY2014 results {X2}", "the Q2 FY14 print and the FY2014 adjusted EPS range, without the joint-venture gain and the asset write downs"),
    "PN44": ("0000076334-14-000024", "eightk", f"Q3 FY2014 results {X2}", "the Q3 FY14 print, the raised FY2014 adjusted EPS range and the dividend of $0.48 a quarter"),
    "PN45": ("0000076334-14-000075", "eightk", f"Q4 and full-year FY2014 results {X2}", "the Q4 FY14 print, the FY2014 figures, adjusted EPS for fiscal 2014 and 2013, and the first FY2015 ranges"),
    "PN46": ("0000076334-14-000114", "tenk", "FY2014 Form 10-K, exhibit 13", "the FY2014 history vintage: fiscal 2010-2014; the dividend rate of $1.92 a year"),
    "PN47": ("0000076334-14-000130", "eightk", f"Q1 FY2015 results {X2}", "the Q1 FY15 print and the raised FY2015 ranges"),
    "PN48": ("0000076334-15-000005", "eightk", f"Q2 FY2015 results {X2}", "the Q2 FY15 print, the raised FY2015 EPS range and the dividend of $0.63 a quarter"),
    "PN49": ("0000076334-15-000016", "eightk", f"Q3 FY2015 results {X2}", "the Q3 FY15 print and the lowered FY2015 ranges"),
    "PN50": ("0000076334-15-000055", "eightk", f"Q4 and full-year FY2015 results {X2}", "the Q4 FY15 print, the FY2015 figures and the first FY2016 ranges"),
    "PN51": ("0000076334-15-000079", "tenk", "FY2015 Form 10-K, exhibit 13", "the FY2015 history vintage: fiscal 2011-2015; the dividend rate of $2.52 a year"),
    "PN52": ("0000076334-15-000087", "eightk", f"Q1 FY2016 results {X2}", "the Q1 FY16 print and the lowered FY2016 ranges"),
    "PN53": ("0000076334-16-000114", "eightk", f"Q2 FY2016 results {X2}", "the Q2 FY16 print and the narrowed FY2016 EPS range"),
    "PN54": ("0000076334-16-000127", "eightk", f"Q3 FY2016 results {X2}", "the Q3 FY16 print and the raised FY2016 EPS range"),
    "PN55": ("0000076334-16-000168", "eightk", f"Q4 and full-year FY2016 results {X2}", "the Q4 FY16 print, the FY2016 figures and the first FY2017 ranges"),
    "PN56": ("0000076334-16-000196", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: fiscal 2012-2016; the dividend rate of $2.52 a year"),
    "PN57": ("0000076334-16-000204", "eightk", f"Q1 FY2017 results {X2}", "the Q1 FY17 print and the FY2017 EPS range, maintained"),
    "PN58": ("0000076334-17-000008", "eightk", f"Q2 FY2017 results {X2}", "the Q2 FY17 print and the raised FY2017 EPS range, without Clarcor"),
    "PN59": ("0000076334-17-000049", "eightk", f"Q3 FY2017 results {X2}", "the Q3 FY17 print, the raised FY2017 ranges with Clarcor and the dividend of $0.66 a quarter"),
    "PN60": ("0000076334-17-000073", "eightk", f"Q4 and full-year FY2017 results {X2}", "the Q4 FY17 print, the FY2017 figures and the first FY2018 ranges"),
    "PN61": ("0000076334-17-000095", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage: fiscal 2013-2017; the dividend rate of $2.64 a year"),
    "PN62": ("0000076334-17-000124", "eightk", f"Q1 FY2018 results {X2}", "the Q1 FY18 print and the raised FY2018 ranges"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_ph.py (readers)", "exec"))
_load = load


def load(key):
    """gen_ph.py's reader; from fiscal 2016 the annual report is inside the 10-K, without an exhibit 13."""
    if key in TXT:
        return key
    if key in ("PN56", "PN61"):
        k = _load(key + ":body")
        FILE[key], TXT[key], ROWS[key] = FILE[k], TXT[k], ROWS[k]
        return key
    return _load(key)


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda x: x["published"] < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v)}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x)]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_ph_2010.py's sheet"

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
NAMES = {"na": "Diversified Industrial North America", "intl": "Diversified Industrial International", "aero": "Aerospace Systems"}
SEG_ROWS = [("na", "North America"), ("intl", "International"), ("aero", "Aerospace Systems")]

# ── prints and guides ──
PRINTS = [("Q2 FY14", "PN43"), ("Q3 FY14", "PN44"), ("Q4 FY14", "PN45"), ("Q1 FY15", "PN47"), ("Q2 FY15", "PN48"), ("Q3 FY15", "PN49"), ("Q4 FY15", "PN50"),
          ("Q1 FY16", "PN52"), ("Q2 FY16", "PN53"), ("Q3 FY16", "PN54"), ("Q4 FY16", "PN55"), ("Q1 FY17", "PN57"), ("Q2 FY17", "PN58"), ("Q3 FY17", "PN59"),
          ("Q4 FY17", "PN60"), ("Q1 FY18", "PN62")]
# the quarter on the company's own basis: adjusted EPS, the year-ago quarter on the same basis (None: as reported), and what is left out, in the release's rows
ADJ = {"PN43": (1.24, None, "without the joint-venture gain of $1.68 and asset write downs of $1.26, after $0.07 of restructuring"),
       "PN44": (1.88, 1.69, "before $0.28 of restructuring"), "PN45": (2.06, 1.80, "before $0.08 of restructuring"),
       "PN47": (1.89, 1.67, "before $0.04 of restructuring"), "PN48": (1.84, 1.30, "before $0.04 of restructuring"),
       "PN49": (2.06, 1.88, "before $0.04 of restructuring"), "PN50": (1.43, 2.06, "before $0.05 of business realignment and $0.11 of voluntary retirement expenses"),
       "PN52": (1.52, 1.89, "before $0.11 of business realignment"), "PN53": (1.52, 1.84, "before $0.19 of business realignment"),
       "PN54": (1.51, 2.06, "before $0.14 of business realignment"), "PN55": (1.90, 1.43, "before $0.13 of business realignment"),
       "PN57": (1.61, 1.52, "before $0.06 of business realignment"), "PN58": (1.91, 1.52, "before business realignment and acquisition costs of $0.13"),
       "PN59": (2.11, 1.51, "before business realignment and acquisition costs of $0.36"), "PN60": (2.45, 1.90, "before $0.11 of business realignment and $0.19 of acquisition costs"),
       "PN62": (2.24, 1.61, "before $0.04 of business realignment, $0.03 of Clarcor costs and a $0.07 loss on an investment")}
G = "guidance for earnings from continuing operations "
WORDS = {   # the release's sentence with the fiscal-year EPS range, [reported], [adjusted], what the adjusted range leaves out
    "PN43": ("the company has provided guidance for adjusted earnings per diluted share in the range of $6.20 to $6.60.", None, [6.20, 6.60],
             "without the joint-venture gain of $1.68 and asset write downs of $1.26 a share, after approximately $0.47 of restructuring expenses"),
    "PN44": ("the company has increased guidance for adjusted earnings per diluted share to the range of $6.40 to $6.60, or $6.50 at the midpoint.", None, [6.40, 6.60],
             "without the joint-venture gain and the asset write downs, after approximately $0.55 of restructuring expenses"),
    "PN45": ("the company has issued guidance for earnings per diluted share in the range of $7.00 to $7.80, or $7.25 to $8.05 on an adjusted basis.", [7.00, 7.80], [7.25, 8.05],
             "before approximately $0.25 of restructuring expenses"),
    "PN47": (f"the company has increased {G}to the range of $7.20 to $7.80 per diluted share, or $7.45 to $8.05 per diluted share on an adjusted basis.", [7.20, 7.80], [7.45, 8.05],
             "before approximately $0.25 of restructuring expenses"),
    "PN48": (f"the company has increased {G}to the range of $7.70 to $8.10 per share, or $7.90 to $8.30 per share on an adjusted basis.", [7.70, 8.10], [7.90, 8.30],
             "before approximately $0.20 of restructuring expenses"),
    "PN49": (f"the company has revised {G}to the range of $7.25 to $7.45 per diluted share, or $7.55 to $7.75 per diluted share on an adjusted basis.", [7.25, 7.45], [7.55, 7.75],
             "before approximately $0.17 of restructuring and $0.13 of voluntary retirement expenses"),
    "PN50": (f"the company has issued {G}in the range of $6.15 to $6.85 per share, or $6.65 to $7.35 per share on an adjusted basis.", [6.15, 6.85], [6.65, 7.35],
             "before approximately $0.50 of business realignment expenses"),
    "PN52": (None, [5.30, 5.90], [5.80, 6.40], "before approximately $0.50 of business realignment expenses"),
    "PN53": (f"the company has maintained the midpoint and narrowed the range of {G}to $5.40 to $5.80 per share, or $5.90 to $6.30 per share on an adjusted basis.", [5.40, 5.80], [5.90, 6.30],
             "before approximately $0.50 of business realignment expenses"),
    "PN54": (f"the company has increased {G}to the range of $5.57 to $5.77 per share, or $6.20 to $6.40 per share, adjusted.", [5.57, 5.77], [6.20, 6.40],
             "before approximately $0.63 of business realignment expenses"),
    "PN55": (f"the company has issued {G}in the range of $6.15 to $6.85 per share, or $6.40 to $7.10 per share on an adjusted basis.", [6.15, 6.85], [6.40, 7.10],
             "before approximately $0.25 of business realignment expenses"),
    "PN57": (f"the company has maintained {G}in the range of $6.15 to $6.85 per share, or $6.40 to $7.10 per share on an adjusted basis.", [6.15, 6.85], [6.40, 7.10],
             "before approximately $0.25 of business realignment expenses"),
    "PN58": (f"the company has revised {G}to the range of $6.71 to $7.21 per share, or $7.05 to $7.55 per share on an adjusted basis.", [6.71, 7.21], [7.05, 7.55],
             "before approximately $0.25 of business realignment and $0.09 of acquisition expenses, without any benefits or costs of the Clarcor and Helac acquisitions in the second half"),
    "PN59": (f"the company has increased {G}to the range of $6.90 to $7.20 per share, or $7.70 to $8.00 per share on an adjusted basis.", [6.90, 7.20], [7.70, 8.00],
             "before approximately $0.25 of business realignment and $0.55 of acquisition expenses, with the acquisitions"),
    "PN60": (f"the company has issued {G}to the range of $7.88 to $8.58 per share, or $8.45 to $9.15 per share on an adjusted basis.", [7.88, 8.58], [8.45, 9.15],
             "before approximately $58 million of business realignment and $52 million of Clarcor costs, before tax"),
    "PN62": (f"the company has increased {G}to the range of $8.45 to $9.05 per share, or $9.10 to $9.70 per share on an adjusted basis.", [8.45, 9.05], [9.10, 9.70],
             "before approximately $58 million of business realignment, $52 million of Clarcor costs and a $14 million loss on an investment, before tax")}
# the guidance slide as a picture in the filing, read by eye: slide, then sales growth and segment margin ranges (North America, International, Aerospace, total)
IMAGE = {"PN47": ("GRAPHIC__exhibit992014.jpg", "FY2015 Guidance Adjusted EPS Increased to $7.75 Midpoint",
                  [[3, 7], [-4, -1], [2, 3], [0, 3]], [[16.9, 17.3], [15.3, 15.7], [13.3, 13.8], [15.7, 16.1]]),
         "PN49": ("GRAPHIC__exhibit992013.jpg", "FY2015 Guidance Adjusted EPS Revised to $7.65 Midpoint",
                  [[1, 2], [-12, -11], [3, 5], [-4, -3]], [[16.8, 16.9], [13.4, 13.6], [13.3, 13.5], [14.9, 15.1]]),
         "PN54": ("GRAPHIC__exhibit992final013.jpg", "FY2016 Guidance Adjusted EPS increased to $6.30 Midpoint",
                  [[-14.5, -12.5], [-14.2, -12.2], [-0.4, 1.2], [-11.9, -9.9]], [[16.7, 16.9], [12.3, 12.5], [14.8, 15.0], [14.7, 14.9]])}
NEXT = {1: "Q2 FY{0} print (January)", 2: "Q3 FY{0} print (April)", 3: "Q4 FY{0} print (July or August)", 4: "Q1 FY{1} print (October)"}
QEND = {1: "September 30", 2: "December 31", 3: "March 31", 4: "June 30"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PTI = "Income before income taxes"
DIL = r"Average shares outstanding during period ?[-–—] ?Diluted"
PCT = r"(?: percent|%)"
by = {p["quarter"]: p for p in sheet["prints"]}
out, guides = [], []
sgn = lambda word, n: float(n) * (1 if word.startswith("increase") else -1)


def seg_order(sid, name):
    g = re.search(rf"Orders (?:(increased|declined|decreased) (\d+){PCT}|(?:were|remained) (?:unchanged|flat)) (?:in|for) (?:the )?{name}[^.;•]*[.;•]?", TXT[load(sid)])
    assert g, (sid, name)
    need(sid, g[0])
    return 0.0 if g[1] is None else sgn(g[1], g[2])


def total_order(sid):
    t = TXT[load(sid)]
    g = re.search(rf"Orders Parker reported an? (increase|decline|decrease) (?:in orders )?of (\d+){PCT}[^.•]*\.", t)
    if not g:                                          # from the Q4 FY16 release: a line of the list
        g = re.search(rf"Orders (increased|declined|decreased) (\d+){PCT} for total Parker", t)
    assert g, (sid, "total orders", t[t.index("Orders Parker"):][:200])
    need(sid, g[0])
    return sgn(g[1], g[2])


def adj_total(sid, rev, sop):
    """The slides' company line of adjusted segment margin for the quarter: [$M, %, year-ago $M, %], found by the quarter's own sales and segment
    operating income (one release prints its title after the figures); None in Q2 FY14, whose slides have no such line."""
    if sid == "PN43":
        return None
    for g in re.finditer(r"Adjusted(?: Margin)? ([\d,]+)\$ ([\d.]+) ?% ([\d,]+)\$ ([\d.]+) ?%", TXT[load(f"{sid}:slides")]):
        v = [num(x) for x in g.groups()]
        # Q1 FY15 prints the year-ago margin on sales without the joint venture
        if abs(v[0] / (rev[0] / 1000) * 100 - v[1]) < 0.06 and abs(v[2] / (rev[1] / 1000) * 100 - v[3]) < (0.3 if sid == "PN47" else 0.12) and v[0] * 1000 > sop[0] and v[2] * 1000 > sop[1]:
            need(f"{sid}:slides", g[0])
            return v
    raise SystemExit(f"{sid}: no adjusted segment margin")


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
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
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
    tot_i, sop = row(sid, "Total segment operating income", n)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    S = {k: row(sid, re.escape(lbl), n, s0, stop=o0)[1] for k, lbl in SEG_ROWS}
    O = {k: row(sid, re.escape(lbl), n, o0, stop=tot_i)[1] for k, lbl in SEG_ROWS}
    for j in range(n):
        assert abs(sum(v[j] for v in S.values()) - rev[j]) <= 1 and abs(sum(v[j] for v in O.values()) - sop[j]) <= 1, (sid, j, "segments")
    _, cash = row(sid, "Cash and cash equivalents", 2)
    _, notes = row(sid, "Notes payable", 2)
    _, ltd = row(sid, "Long-term debt", 2)
    co, co0, why = ADJ[sid]
    raw = {"rev_m": M(rev[0]), "rev_prior_m": M(rev[1]), "na_m": M(S["na"][0]), "na_prior_m": M(S["na"][1]), "intl_m": M(S["intl"][0]), "intl_prior_m": M(S["intl"][1]),
           "sp_m": M(sop[0]), "sp_prior_m": M(sop[1]), "pti_m": M(pti[0]), "pti_prior_m": M(pti[1]),
           "eps_printed": eps[0], "eps_prior_printed": eps[1], "dil_sh_printed_m": round(sh[0] / 1e6, 3), "split_factor": 1, "eps_company": co}
    # the company's reconciliation: reported EPS, its items, adjusted EPS, for the quarter and the year-ago quarter
    if sid == "PN43":
        need(sid, "Adjusted net income for the fiscal 2014 second quarter was $189.9 million, or $1.24 earnings per diluted share.")
        need(sid, "Restructuring expenses were $0.07 per diluted share in the second quarter of fiscal 2014")
        assert round(1.66 - 1.68 + 1.26, 2) == co and eps[0] == 1.66
        A = None
    elif sid == "PN44":
        need(sid, "or $1.60 earnings per diluted share and when adjusted for restructuring expenses, was $285.0 million, or $1.88 earnings per diluted share.")
        need(f"{sid}:slides", "$1.88 $1.69 FY14 Q3* FY13 Q3* Adjusted EPS*")
        A = None
    else:
        i_a = row(sid, "Earnings per diluted share", n)[0]
        i_z, A = row(sid, "Adjusted earnings per diluted share", n, i_a)
        assert row(sid, "Earnings per diluted share", n)[1] == eps, (sid, "the reconciliation starts from reported EPS")
        items = [cells(sid, i) for i in range(i_a + 1, i_z)]
        items = [(lab, v) for lab, v in items if len(v) >= n]
        for j in range(n if q == 4 else 2):            # the quarter and its year-ago quarter; in a Q4 release the two years too
            assert abs(eps[j] + sum(v[j] for _, v in items) - A[j]) < 0.0101, (sid, j, eps[j], items, A[j])
        for i in range(i_a + 1, i_z):
            if len(cells(sid, i)[1]) >= n:
                need(sid, ROWS[sid][i])
        assert A[:2] == [co, co0], (sid, A)
        assert abs(sum(float(x) for x in re.findall(r"\$(\d\.\d\d)", why)) - (co - eps[0])) < 0.0101, (sid, why, items)
    if co0 is not None:
        raw["eps_prior_company"] = co0
    enote = f"diluted ${co:.2f} vs ${co0 if co0 is not None else eps[1]:.2f}, the company's adjusted figure" + ("s" if co0 is not None else "") + f", {why} (${eps[0]:.2f} vs ${eps[1]:.2f} as reported)"
    at = adj_total(sid, rev, sop)
    mnote = ""
    if at:
        raw["sp_adj_m"], raw["sp_adj_prior_m"] = at[0], at[2]
        mnote = f", segment margin {at[1]:.1f}% vs {at[3]:.1f}% as adjusted on the slides"
    o_tot = total_order(sid)
    o_seg = [(nm, seg_order(sid, nm)) for nm in NAMES.values()]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7]) - 1]} {int(pub(sid)[8:])}", "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(S["na"][1], S["na"][0]), "intl_pct": pct(S["intl"][1], S["intl"][0]),
         "segm": mg(sop[0], rev[0]), "segm_bp": round((mg(sop[0], rev[0]) - mg(sop[1], rev[1])) * 100, 1),
         "ptm": mg(pti[0], rev[0]), "ptm_bp": round((mg(pti[0], rev[0]) - mg(pti[1], rev[1])) * 100, 1),
         "orders_pct": o_tot, "eps_q": co, "eps_q_prior": co0 if co0 is not None else eps[1], "diluted_shares_m": round(sh[0] / 1e6, 3),
         "sales_note": f"net sales {fm(M(rev[0]))} vs {fm(M(rev[1]))} a year earlier; Aerospace Systems {pct(S['aero'][1], S['aero'][0]):+.1f}%",
         "seg_note": (f"total orders {o_tot:+.0f}% (" + ", ".join(f"{nm} {v:+.0f}%" + (" on a rolling 12 months" if nm.startswith("Aerospace") else "") for nm, v in o_seg)
                      + "), at constant currency and without acquisitions, as the release states them"),
         "margin_note": f"total segment operating income {fm(M(sop[0]))} vs {fm(M(sop[1]))}{mnote}, income before taxes {fm(M(pti[0]))} vs {fm(M(pti[1]))}"
                        + (" (with the joint-venture gain and the asset write downs)" if sid == "PN43" else " (the year-ago quarter with a joint-venture gain and asset write downs)" if sid == "PN48" else ""),
         "eps_note": enote, "cash_note": f"cash {fm(M(cash[0]))}, notes payable and long-term debt {fm(M(notes[0] + ltd[0]))} on {QEND[q]}",
         "next_print": NEXT[q].format(f"{fy % 100:02d}", f"{fy % 100 + 1:02d}"), "seg_names": {"na": NAMES["na"], "intl": NAMES["intl"]}}
    need(sid, "constant currency exchange rates, with the prior year restated to the current-year rates.")
    need(sid, "All exclude acquisitions until they can be reflected in both the numerator and denominator.")
    a = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]        # the year-ago quarter is that quarter's own release
    recast = {}
    if fy == 2014:                                     # fiscal 2013 with Climate & Industrial Controls inside the industrial lines
        assert abs(raw["na_prior_m"] + raw["intl_prior_m"] + M(S["aero"][1]) - a["rev_m"]) < 0.0025
        recast = {"na_m", "intl_m"}
    for k in ("rev_m", "na_m", "intl_m", "sp_m", "pti_m"):
        if k not in recast:
            assert abs(raw[k.replace("_m", "_prior_m")] - a[k]) < 0.0015, (qn, k, raw[k.replace("_m", "_prior_m")], a[k])
    assert abs(eps[1] - a["eps_printed"]) < 0.0051, (qn, "year-ago EPS")
    if co0 is not None and "eps_company" in a and fy != 2015:
        assert co0 == a["eps_company"], (qn, co0, a["eps_company"])
    if q == 4:
        ytd = [by[f"Q{k} FY{fy % 100:02d}"] for k in (1, 2, 3)]
        for k, v in (("rev_m", rev), ("pti_m", pti), ("sp_m", sop)):
            assert abs(sum(x["raw"][k] for x in ytd) + raw[k] - M(v[2])) < 0.0045, (qn, k, "quarters")
        ly = f"FY{fy % 100:02d}"
        # total segment operating income of the year on the company's adjusted basis: the FY2015 and FY2016 releases' own row; the slides in FY2014 and FY2017
        if sid in ("PN50", "PN55"):
            i_y = next(i for i in range(tot_i + 1, len(ROWS[sid])) if cells(sid, i)[0] in ("As reported", "Total segment operating income") and cells(sid, i)[1][:1] == [sop[2]])
            sadj = row(sid, "Adjusted(?: total segment operating income)?", 1, i_y)[1][0] / 1000
        else:
            w = need(f"{sid}:slides", {"PN45": "1,892$ 14.3 % 1,804$ 13.9 %", "PN60": "1,904$ 15.8 % 1,682$ 14.8 %"}[sid])
            sadj = num(w.split("$")[0])
        what = {2014: "restructuring", 2015: "business realignment and voluntary retirement expenses", 2016: "business realignment", 2017: "business realignment and acquisition expenses"}[fy]
        doc = f"{qn} {'release' if sid in ('PN50', 'PN55') else 'slides'}"
        left = {2014: "the joint-venture gain, asset write downs and restructuring", 2015: "business realignment and voluntary retirement expenses",
                2016: "business realignment", 2017: "business realignment and acquisition expenses"}[fy]
        p["fy_actual"] = {"fy": fy, "fy_label": ly, "eps_normalized": A[2], "gaap_eps": eps[2], "revenue_usd_b": round(rev[2] / 1e6, 6),
                          "diluted_shares_m": round(sh[2] / 1e6, 3), "sales_growth": pct(rev[3], rev[2]),
                          "op_margin": round(sadj / (rev[2] / 1000) * 100, 2),
                          "op_margin_note": f"{ly} total segment operating income before {what} {fm(sadj)} ({doc}) / net sales {fm(M(rev[2]))}; {mg(sop[2], rev[2]):.2f}% as reported",
                          "op_margin_reported": mg(sop[2], rev[2]),
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{ly} income before taxes {fm(M(pti[2]))} / net sales {fm(M(rev[2]))} ({qn} release), as reported",
                          "tax_rate": r4(tax[2] / pti[2]), "tax_note": f"{ly} income taxes {fm(M(tax[2]))} on the same income",
                          "normalization_note": f"{ly} the company's ${A[2]:.2f} without {left} (${eps[2]:.2f} GAAP, {qn} release)"}
        assert abs(sadj * 1000 - sop[2]) / rev[2] < 0.02 and sadj * 1000 > sop[2]
        if fy == 2014:                                 # the first company figure for fiscal 2013 (this release's reconciliation)
            assert A[3] == 6.33 and eps[3] == 6.26
            p["fy_actual"]["eps_restated"] = {"2013": A[3]}
            p["fy_actual"]["normalization_note"] += f"; FY13 the company's ${A[3]:.2f} without restructuring, first published in the same release (${eps[3]:.2f} GAAP)"
    by[qn] = p
    p["_div"] = div[0]
    p["_seg"] = {k: v[2] if q == 4 else None for k, v in S.items()}
    out.append(p)

    # the guide: the adjusted EPS range (release and slides), the slides' ranges by segment and for the company
    gfy = fy + 1 if q == 4 else fy
    w, rep, adj, left = WORDS[sid]
    if w is None:                                      # Q1 FY16: the sentence as the release has it
        w = re.search(r"the company has [^.]*guidance[^$]*\$5\.30 to \$5\.90 per share,[^$]*\$5\.80 to \$6\.40 per share[^.]*\.", TXT[load(sid)])[0]
    need(sid, w)
    vals = [float(x) for x in re.findall(r"\$(\d+\.\d\d)", w)]
    assert vals[:4] == rep + adj if rep else vals[:2] == adj, (sid, vals)
    sl = load(f"{sid}:slides")
    t = TXT[sl]
    N1 = r"\(?-?\d*\.?\d+%?\)?%?"
    rng = rf"\s*({N1}) ?--? ?({N1})"
    val = lambda x: num(x.replace("%", ""))
    if sid in IMAGE:
        pic, head, sales, margin = IMAGE[sid]
        need(sl, head)
        assert os.path.exists(os.path.join(os.path.dirname(FILE[sl]), pic))
    elif sid in ("PN43", "PN44"):                      # one figure, the guidance "at midpoint"
        i = t.index("FY2014 Guidance")
        lab = r"Diversified Industrial North America ({0}) Diversified Industrial International ({0}) Aerospace Systems \*? ?({0}) Total Parker \*{{0,2}} ?({0})".format(r"-?[\d.]+%")
        ga = re.search(lab, t[i:])
        gb = re.search(lab, t[i + ga.end():])
        need(sl, ga[0]), need(sl, gb[0])
        sales, margin = [[[val(x)] * 2 for x in g.groups()] for g in (ga, gb)]
    else:
        i = max(m.start() for m in re.finditer(rf"FY20\d\d Guidance (?:– Total Parker \(incl Clarcor\) )?(?:Adjusted EPS|EPS Midpoint)", t))
        u = t[i:i + 2200]
        lab = "Diversified Industrial North America{0} Diversified Industrial International{0} Aerospace Systems{0} Total Parker{0}"
        if fy <= 2016 or sid == "PN55":
            two = [m for m in re.finditer(lab.format(rng), u)][:2]
            assert len(two) == 2, sid
            sales, margin = [[sorted(val(x) for x in m.groups()[2 * k:2 * k + 2]) for k in range(4)] for m in two]
            for m in two:
                need(sl, m[0])
        elif sid == "PN60" or fy >= 2017:              # sales growth is printed after the table; margins as reported, then adjusted
            m = re.search(lab.format(rng + rng), u)
            z = re.search(r"Range \$[\d.]+ - \$[\d.]+ \$[\d.]+ - \$[\d.]+ (.*?)" + " ".join([rng.replace(r"\s*", "", 1)] * 4), u)
            assert m and z and len(z[1]) < 40, (sid, z and z[1])
            need(sl, m[0]), need(sl, z[0])
            margin = [sorted(val(x) for x in m.groups()[4 * k + 2:4 * k + 4]) for k in range(4)]
            sales = [sorted(val(x) for x in z.groups()[1:][2 * k:2 * k + 2]) for k in range(4)]
    if sid not in IMAGE:
        e = [f"${x:.2f}" for x in (rep or []) + adj]
        need(sl, "Range $6.20 - $6.60".replace("Range ", "") if sid == "PN43" else "Range $6.40 - $6.60" if sid == "PN44" else
             f"Range {e[0]} - {e[1]} {e[2]} - {e[3]}" if gfy >= 2018 or sid in ("PN57", "PN58", "PN59") else f"As Reported Range {e[0]} - {e[1]} Adjusted Range {e[2]} - {e[3]}")
    sales, margin = [[sorted(float(x) for x in v) for v in z_] for z_ in (sales, margin)]
    KS = ("na", "intl", "aero")
    base = by["Q4 FY13"] and ({k: v * 1000 for k, v in sheet["guides"][-1]["seg_base_m"].items()} if gfy == 2014 else
                              dict(S_last)) if q != 4 else {k: S[k][2] for k in KS}
    if q == 4:
        S_last = dict(base)
    g = {"fy": gfy, "published": pub(sid), "source": sid, "doc": f"{qn} release", "quote": w, "eps_guide": adj,
         "eps_guide_note": f"the company's adjusted range, {left}" + (f"; ${rep[0]:.2f}-{rep[1]:.2f} as reported" if rep else ""),
         "seg_sales_guide": dict(zip(KS, sales)), "seg_margin_guide": dict(zip(KS, margin)), "seg_base_m": {k: M(v) for k, v in base.items()},
         "seg_guide_doc": f"the slides filed with the {qn} release (exhibit 99.2)", "seg_names": NAMES, "total_sales_guide": sales[3], "total_margin_guide": margin[3]}
    if rep:
        g["eps_guide_published"] = rep
    if gfy == 2014:
        need(sl, "** Adjusted for Joint Venture with GE Aviation, Total Parker Sales Change versus FY 2013 is +3%" if sid == "PN43" else "** Total Parker Sales Change vs FY2013 is +3%")
        g["total_note"] = "one figure each, at the midpoint; sales +3% without the GE Aviation joint venture"
    elif gfy == 2015:                                  # growth measured from fiscal 2014 sales without the joint venture
        need(sl, re.search(r"FY15 (?:Adjusted )?Sales Growth %.?s calculated from FY14 Sales adjusted for JV with GE Aviation", t)[0])
        b15 = row("PN45", "Adjusted total net sales", 6)[1][3]
        g["total_sales_base_b"] = round(b15 / 1e6, 6)
        assert 0 < 13215971 - b15 < 60000                # the first half-year of the joint venture's sales
        g["total_note"] = f"sales growth from FY14's {fm(M(b15))} without the GE Aviation joint venture, margins before restructuring expenses, as the slides state"
    else:
        g["total_note"] = "margins before " + ("business realignment charges" if gfy == 2016 or sid in ("PN55", "PN57", "PN58") else "business realignment charges and Clarcor costs") + ", as the slides state"
    sb = sum(base.values())
    for j in (0, 1):                                   # the company's range lies within a point of what its segments give (2.1 on fiscal 2014's joint-venture base)
        s_ = sum(base[k] * g["seg_sales_guide"][k][j] for k in KS) / sb
        w_ = {k: base[k] * (1 + g["seg_sales_guide"][k][j] / 100) for k in KS}
        m_ = sum(w_[k] * g["seg_margin_guide"][k][j] for k in KS) / sum(w_.values())
        if abs(s_ - sales[3][j]) >= 1.0 or abs(m_ - margin[3][j]) >= 0.35:
            print("total against its segments:", sid, j, round(s_, 2), sales[3][j], round(m_, 2), margin[3][j])
            assert abs(s_ - sales[3][j]) < 1.6 and abs(m_ - margin[3][j]) < 0.4, (sid, j)
    guides.append(g)

# ── dividends: each new quarterly rate from the first filing that states it in numbers ──
rate = sheet["dividends"][-1]["quarterly"]
DIVS = {"PN46": (1.92, "The current annual dividend rate is $1.92."), "PN51": (2.52, "The current annual dividend rate is $2.52 per common share."),
        "PN56": (2.52, "The current annual dividend rate is $2.52 per common share."), "PN61": (2.64, "The current annual dividend rate is $2.64 per common share.")}
seq = sorted([(pub(p["source"]), p["source"], p["_div"], p["quarter"]) for p in out] + [(pub(s), s, round(v[0] / 4, 4), None) for s, v in DIVS.items()])
divs = []
for day, sid, v, qn in seq:
    if v != rate:
        assert v > rate and qn, (sid, v, rate)
        divs.append({"published": day, "source": sid, "quarterly": v, "quote": norm(ROWS[sid][row(sid, "Cash dividends per common share", 2)[0]]),
                     "note": f"${v:.2f} a quarter ({qn} release)"})
        rate = v

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; the company's own figure for a year keeps its place ──
BUS = ("Parker-Hannifin Corporation is a leading worldwide diversified manufacturer of motion and control technologies and systems, providing precision "
       "engineered solutions for a wide variety of mobile, industrial and aerospace markets.")
RISK = "The Company may be subject to risks arising from uncertainty in worldwide and regional economic conditions."
CLIM = "egulation of greenhouse gas emissions and other climate changes concerns could subject the Company to additional costs and restrictions"
CO = {y: next(p for p in out if p["quarter"] == f"Q4 FY{y % 100}") for y in (2014, 2015, 2016, 2017)}
CO_NOTE = {2013: "without restructuring", 2014: "without the joint-venture gain, asset write downs and restructuring", 2015: "without business realignment and voluntary retirement expenses",
           2016: "without business realignment", 2017: "without business realignment and acquisition expenses"}
VINT, moved = [], []
prior = sheet["history_vintages"][-1]
for sid, y in (("PN46", 2014), ("PN51", 2015), ("PN56", 2016), ("PN61", 2017)):
    ly = f"FY{y % 100:02d}"
    load(sid)
    five = 5 if y < 2016 else 3
    if y < 2016:
        a0 = max(i for i in range(len(ROWS[sid])) if cells(sid, i)[0] == "Cost of sales" and len(cells(sid, i)[1]) >= 5) - 1
        a0, sales = row(sid, "Net sales", 5, a0)
        _, eps = row(sid, "Diluted earnings per share", 5, a0)
        _, sh = row(sid, "Average number of shares outstanding - Diluted", 5, a0)
    else:                                              # selected data without shares: the three years of the earnings-per-share note
        a0, sales = row(sid, "Net sales", 5)
        _, eps = row(sid, "Diluted earnings per share", 5, a0)
        sh = [x / 1000 for x in row(sid, "Diluted - weighted-average common shares, assuming exercise of stock-based awards", 3)[1]]
    for k in (sid, f"{sid}:body"):
        for word in ("cyclical", "cloud", "e-commerce", "ecommerce", "online", "on-line", "streaming"):
            assert not re.search(rf"\b{word}", TXT[load(k)], re.I), (k, "the word", word)
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
    tot_i, segop = row(sid, "Total segment operating income", 3)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    SG = {k: row(sid, re.escape(lbl), 3, s0, stop=o0)[1] for k, lbl in SEG_ROWS}
    assert all(abs(sum(v[j] for v in SG.values()) - sales[j]) <= 1 for j in range(3)), sid
    i_p, pti = row(sid, PTI, 3)
    _, tax = row(sid, r"Income taxes \(Note 4\)", 3, i_p)
    assert row(sid, PTI, 3, tot_i)[1] == pti
    H = {k: dict(prior[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    for i in range(5):
        k = str(y - i)
        co = CO[y - i]["fy_actual"]["eps_normalized"] if y - i >= 2014 else CO[2014]["fy_actual"]["eps_restated"].get(k)
        if y - i >= 2014:
            assert CO[y - i]["fy_actual"]["gaap_eps"] == eps[i], (sid, k)
        new_ = (co if co is not None else eps[i], round(sales[i] / 1e6, 6), round(sh[i] / 1000, 3) if i < len(sh) else H["diluted_shares_m"][k])
        if k in H["eps_normalized"]:
            old_ = tuple(H[f][k] for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
            if old_ != new_:
                moved.append((sid, k, old_, new_))
        H["eps_normalized"][k], H["revenue_usd_b"][k], H["diluted_shares_m"][k] = new_
        H["eps_detail"][k] = ({"printed": co, "source": CO[max(y - i, 2014)]["source"], "divided_by": 1, "gaap": eps[i], "basis": f"{CO_NOTE[y - i]}, as the company published it"} if co is not None
                              else {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "basis": "GAAP"})
        if i < len(sh):
            H["shares_detail"][k] = {"printed_m": round(sh[i] / 1000, 6), "source": sid, "times": 1}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    a = CO[y]["fy_actual"]
    assert (H["eps_normalized"][str(y)], H["revenue_usd_b"][str(y)]) == (a["eps_normalized"], a["revenue_usd_b"]) and abs(H["diluted_shares_m"][str(y)] - a["diluted_shares_m"]) < 0.002, (sid, a)
    assert (mg(pti[0], sales[0]), r4(tax[0] / pti[0]), mg(segop[0], sales[0]), pct(sales[1], sales[0])) == (a["pretax_margin"], a["tax_rate"], a["op_margin_reported"], a["sales_growth"]), sid
    ws = [need(f"{sid}:body", BUS), need(f"{sid}:body", RISK)]
    g = re.search(r"(?:Increased r|R)" + CLIM, TXT[load(f"{sid}:body")])
    clim = need(f"{sid}:body", g[0])
    dist = need(f"{sid}:body", re.search(r"Diversified Industrial Segment products are marketed primarily through field sales employees and [^.]*independent distributor[^.]*\.", TXT[f"{sid}:body"])[0])
    _, cfo = row(sid, "Net cash provided by operating activities", 3)
    _, cx = row(sid, "Capital expenditures", 3)
    _, rp = row(sid, "Payments for common shares", 3)
    need(sid, DIVS[sid][1])
    items = []
    conv = [k for k in keep if H["eps_detail"][k]["divided_by"] != 1]
    if conv:
        items.append(f"FY{conv[0][2:]}" + (f"-FY{conv[-1][2:]}" if len(conv) > 1 else "") + " divided by 1.5 for the 3-for-2 split of October 2007, as printed before it")
    if "2008" in keep:
        items.append("FY08 the company's $5.61 without the 8-cent litigation reserve ($5.53 with it)")
    for n in range(2013, y + 1):
        d_ = H["eps_detail"][str(n)]
        items.append(f"FY{n % 100} the company's ${d_['printed']:.2f} {CO_NOTE[n]} (${d_['gaap']:.2f} GAAP)")
    srcs = [sid] + [s for s in dict.fromkeys([CO[y]["source"]] + [d_["source"] for k in reversed(keep) for d_ in (H["eps_detail"][k], H["shares_detail"][k])]) if s != sid]
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": ly, "company": "Parker-Hannifin Corporation",
                 "business_line": "motion and control products (Diversified Industrial; Aerospace Systems)",
                 "fiscal_year_ends": {k: f"{k}-06-30" for k in keep}, "eps_normalized": H["eps_normalized"], "eps_excluded": {}, "revenue_usd_b": H["revenue_usd_b"],
                 "diluted_shares_m": H["diluted_shares_m"], "eps_detail": H["eps_detail"], "shares_detail": H["shares_detail"],
                 "normalization": "diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it, except where the company published a figure without one-offs: " + "; ".join(items),
                 "shares_note": "average diluted shares, millions" + (", on the basis after the 3-for-2 split of October 2007" if keep[0] < "2008" else "") + " (the 10-Ks' five-year summaries and earnings-per-share notes)",
                 "pe_window_start": prior["pe_window_start"], "one_off_test": {k: v for k, v in prior["one_off_test"].items() if k in keep and k != "2013"},
                 "prev_fy_sales_growth": a["sales_growth"], "prev_fy_op_margin": a["op_margin"], "prev_fy_op_margin_note": a["op_margin_note"] + f" (FY{y} 10-K)",
                 "check_pretax_margin": a["pretax_margin"], "check_pretax_note": f"{ly} income before taxes {fm(M(pti[0]))} / net sales {fm(M(sales[0]))} (FY{y} 10-K), as reported",
                 "tax_rate": a["tax_rate"], "tax_note": f"{ly} income taxes {fm(M(tax[0]))} on the same income (FY{y} 10-K)",
                 "fcf_label": ly, "fcf_b": round((cfo[0] + cx[0]) / 1e6, 3),
                 "fcf_note": f"net cash provided by operating activities {fm(M(cfo[0]))} less capital expenditures {fm(M(-cx[0]))}",
                 "cash_return_text": f"{fm(M(-rp[0]))} paid for common shares in {ly}",
                 "groups": [[NAMES[k], M(SG[k][0]), pct(SG[k][1], SG[k][0])] for k in KS], "groups_basis": f"{ly} segment net sales, $M (FY{y} 10-K segment table)",
                 "dividend_annual": DIVS[sid][0], "dividend_note": f"${DIVS[sid][0]:.2f} a year, the current annual rate (FY{y} 10-K)",
                 "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial manufacturer",
                 "why": f"DURABLE: a diversified manufacturer that no 10-K to date calls cyclical. The FY{y} 10-K: '" + ws[0].rstrip(".") + "'; its risk factors: '" + ws[1].rstrip(".") + "'",
                 "cloud_note": f"the FY{y} 10-K does not use the word cloud, and Parker sells none of the products in that scope",
                 "ecommerce_note": (f"ECOMMERCE's 'distribution' is read as the retail and consumer distribution it displaces, which Parker does not run: the FY{y} 10-K says '"
                                    + dist.rstrip(".") + "', and never uses the words e-commerce or online"),
                 "streaming_note": "Parker owns no networks and sells no pay-TV",
                 "transition_note": (f"Parker holds no oil, gas or coal reserves and refines nothing (oil and gas is one of the markets it sells to), and the FY{y} 10-K's climate words name costs, not lost "
                                     f"markets: '{clim}'")})
    prior = VINT[-1]
for m in moved:
    print("a year the new 10-K moves:", m)

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's ──
FQ = [("07-01", "09-30", -1), ("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0)]
pc, off_ = 0, []
for sid, years in (("PN46", (2014,)), ("PN61", (2017, 2016, 2015))):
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
with open(os.path.join(DIR, "checklist_ph_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SRC)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(guides)} guides, {len(divs)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
