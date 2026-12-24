#!/usr/bin/env python3
"""
Extend retro/facts/LRCX.json (Lam Research Corporation, Nasdaq: LRCX, CIK 707549) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "LRCX 2014-2017"). The constants and readers are gen_lrcx.py's own, the row and reconciliation readers gen_lrcx_2010.py's, taken from their source.

    python3 retro/tools/edgar.py index 707549 DIR
    python3 retro/tools/edgar.py fetch 707549 DIR --from 2013-10-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 425
    python3 -I retro/generators/lrcx/gen_lrcx_2014.py DIR     # -> retro/facts/LRCX.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_lrcx_2010.py writes. Every figure is read
from its own row by label, every quotation is asserted word for word. Asserted: the printed margins; each year-ago and prior-quarter column against that
quarter's own release; each reconciliation item by item, for margins and for net income; each 10-Q against its release; the quarters add to the year; each
full year agrees between the release and the 10-K; the 10-Ks repeat the earlier years; regions add to revenue; the one-off test of FY2014-FY2017; the
10-Ks' quarterly price ranges equal Yahoo's. Only filings dated to 2017-12-31 are read.

Margins and EPS are under U.S. GAAP for both quarters compared: the company's 'non-GAAP' figures leave out the amortization of acquired intangible assets
and of the notes' discounts, which recur. The Q4 FY17 release is the first with a full-year non-GAAP EPS; it leaves out the same amortization, so it is not used.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_lrcx.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_lrcx_2010.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_lrcx.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "708aacd6a7356585d5c8c9cb53aa6b2879417bdca1f9bdc5753ac94e557acdbb"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
R8 = "results (8-K)"
VINT = "history vintage; the business, industry and dividend sentences"
SRC = {
    "LR62": ("0001193125-14-026394", REL, f"Q2 FY14 {R8}", "the Q2 FY14 print and the revenue guide for the March 2014 quarter"),
    "LR63": ("0001193125-14-154836", REL, f"Q3 FY14 {R8}", "the Q3 FY14 print and the revenue guide for the June 2014 quarter"),
    "LR64": ("0001193125-14-167202", REL, "Form 8-K of April 29, 2014", "the first quarterly dividend, $0.18, and the $850 million repurchase authorization"),
    "LR65": ("0001193125-14-245474", K8, "Form 8-K of June 23, 2014", "the completed sale of real estate"),
    "LR66": ("0001193125-14-286883", REL, f"Q4 and full-year FY14 {R8}", "the Q4 FY14 print, the FY2014 figures and the revenue guide for the September 2014 quarter"),
    "LR67": ("0001193125-14-321759", TK, "FY2014 Form 10-K", f"the FY2014 {VINT}"),
    "LR68": ("0001193125-14-378739", REL, f"Q1 FY15 {R8}", "the Q1 FY15 print and the revenue guide for the December 2014 quarter"),
    "LR69": ("0001193125-14-394018", TQ, "Q1 FY15 Form 10-Q", "shipments of the June and September 2014 quarters, which the releases leave out"),
    "LR70": ("0001193125-15-023557", REL, f"Q2 FY15 {R8}", "the Q2 FY15 print and the revenue guide for the March 2015 quarter"),
    "LR71": ("0001193125-15-087594", K8, "Form 8-K of March 11, 2015", "the $1 billion of senior notes due 2020 and 2025"),
    "LR72": ("0001193125-15-138138", REL, f"Q3 FY15 {R8}", "the Q3 FY15 print and the revenue guide for the June 2015 quarter"),
    "LR73": ("0001193125-15-224648", REL, "Form 8-K of June 16, 2015", "the quarterly dividend of $0.30"),
    "LR74": ("0001193125-15-268230", REL, f"Q4 and full-year FY15 {R8}", "the Q4 FY15 print, the FY2015 figures and the revenue guide for the September 2015 quarter"),
    "LR75": ("0001193125-15-290023", TK, "FY2015 Form 10-K", f"the FY2015 {VINT}"),
    "LR76": ("0001193125-15-348705", REL, "Form 8-K of October 21, 2015", "the agreement to acquire KLA-Tencor"),
    "LR77": ("0001193125-15-348711", REL, f"Q1 FY16 {R8}", "the Q1 FY16 print and the revenue guide for the December 2015 quarter"),
    "LR78": ("0001193125-15-375749", K8, "Form 8-K of November 12, 2015", "the $900 million term loan agreement for the acquisition"),
    "LR79": ("0001628280-16-010412", REL, f"Q2 FY16 {R8}", "the Q2 FY16 print and the revenue guide for the March 2016 quarter"),
    "LR80": ("0001628280-16-011427", REL, "Form 8-K of February 19, 2016", "the stockholder votes on the KLA-Tencor merger"),
    "LR81": ("0000707549-16-000011", REL, f"Q3 FY16 {R8}", "the Q3 FY16 print and the revenue guide for the June 2016 quarter"),
    "LR82": ("0000707549-16-000023", REL, "Form 8-K of May 13, 2016", "the second request of the Department of Justice on the merger"),
    "LR83": ("0001193125-16-615331", K8, "Form 8-K of June 7, 2016", "the $2.4 billion of senior notes due 2021, 2023 and 2026"),
    "LR84": ("0000707549-16-000042", REL, f"Q4 and full-year FY16 {R8}", "the Q4 FY16 print, the FY2016 figures and the revenue guide for the September 2016 quarter"),
    "LR85": ("0000707549-16-000045", REL, "Form 8-K of August 10, 2016", "the regulatory clearances of the merger that may come after October 20, 2016"),
    "LR86": ("0000707549-16-000050", TK, "FY2016 Form 10-K", f"the FY2016 {VINT}"),
    "LR87": ("0001193125-16-731756", REL, "Form 8-K of October 5, 2016", "the end of the merger agreement with KLA-Tencor"),
    "LR88": ("0000707549-16-000081", REL, f"Q1 FY17 {R8}", "the Q1 FY17 print and the revenue guide for the December 2016 quarter"),
    "LR89": ("0000707549-16-000107", REL, "Form 8-K of November 18, 2016", "the quarterly dividend of $0.45 and the $1 billion repurchase authorization"),
    "LR90": ("0000707549-17-000007", REL, f"Q2 FY17 {R8}", "the Q2 FY17 print and the revenue guide for the March 2017 quarter"),
    "LR91": ("0000707549-17-000052", REL, f"Q3 FY17 {R8}", "the Q3 FY17 print and the revenue guide for the June 2017 quarter"),
    "LR92": ("0000707549-17-000095", REL, f"Q4 and full-year FY17 {R8}", "the Q4 FY17 print, the FY2017 figures and the revenue guide for the September 2017 quarter"),
    "LR93": ("0000707549-17-000100", TK, "FY2017 Form 10-K", f"the FY2017 {VINT}"),
    "LR94": ("0000707549-17-000129", REL, f"Q1 FY18 {R8}", "the Q1 FY18 print and the revenue guide for the December 2017 quarter"),
    "LR95": ("0000707549-17-000139", TQ, "Q1 FY18 Form 10-Q", "the acquisition of Coventor"),
    "LR96": ("0000707549-17-000162", REL, "Form 8-K of November 14, 2017", "the quarterly dividend of $0.50 and the further $2 billion repurchase authorization"),
}
# read for the checks only: the 10-Qs repeat their releases
TENQ = {"LR62": "0001193125-14-038822", "LR63": "0001193125-14-190001", "LR68": "0001193125-14-394018", "LR70": "0001193125-15-031451", "LR72": "0001193125-15-161955",
        "LR77": "0001193125-15-364406", "LR79": "0001628280-16-010687", "LR81": "0000707549-16-000014", "LR88": "0000707549-16-000085", "LR90": "0000707549-17-000010",
        "LR91": "0000707549-17-000056", "LR94": "0000707549-17-000139"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_lrcx.py (readers)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_lrcx.py (helpers)", "exec"))

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_lrcx_2010.py's sheet"
exec(compile(_part("for sid, (acc, doc, title, supports) in SRC.items():", "# ── each quarter's own figures", _s10), "gen_lrcx_2010.py (dates, rows, reconciliations)", "exec"))

# ── each quarter's own figures ──
L_EPS = r"Diluted net income per share|Diluted"
Q = {}
for p in sheet["prints"]:
    if p.get("selected_only"):
        continue
    r = p["raw"]
    m_ = re.search(r"shipments \$([\d,]+)M", p["activity_note"])
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_gaap"],
                           ship=int(m_[1].replace(",", "")) if m_ else None, ship_src=None)
PR, NIB = [], {}
NEXT = {1: "Q2 FY{} print (the quarter ends in late December)", 2: "Q3 FY{} print (the quarter ends in late March)",
        3: "Q4 FY{} print (the quarter ends in late June)", 4: "Q1 FY{} print (the quarter ends in late September)"}
REGIONS = ("North America", "Asia Pacific", "United States", "China", "Southeast Asia", "Europe", "Japan", "Korea", "Taiwan")
L_RELOI = r"Operating (?:margin|income) as a percent of revenue"


def regions(sid):
    """Revenue by region: the second column of the release's table."""
    ls = lines(sid)
    a = next(i for i, x in enumerate(ls) if x.startswith("Region | Shipments | Revenue"))
    v = {}
    for x in ls[a + 1:]:
        c = [y.strip() for y in x.split("|")]
        if c[0] not in REGIONS:
            break
        assert len(c) == 3, (sid, x)
        check(sid, x)
        v[c[0]] = val(c[2])
    assert 98 <= sum(v.values()) <= 102 and len(v) in (6, 7), (sid, v)
    return ", ".join(f"{n} {x:.0f}%" for n, x in sorted(v.items(), key=lambda t: -t[1]))


def tax_of(pt, t, ni):
    """The tax line as an expense (the filings print it with either sign)."""
    assert ni in (pt - t, pt + t), (pt, t, ni)
    return t if pt - t == ni else -t


def shares_row(s):
    ls = lines(s)
    a = next(i for i, x in enumerate(ls) if re.search(IS_, x))                # in some statements the EPS row is labelled 'Diluted' too, above the shares
    nth = 0 if any(x.startswith("Diluted net income per share |") for x in ls[a:a + 40]) else 1
    return ints(row(s, "Diluted", IS_, None, nth))


def shipments(s, q, prev):
    """(this quarter in $ millions or None, the text). The releases of June and September 2014 give no total."""
    t = [x for x in lines(s) if re.match(r"Shipments \| [\d,]{7,} \| ", x)]
    pv = Q[prev]["ship"]
    if t:
        now, was = [int(x.replace(",", "")) for x in t[0].split(" | ")[1:3]]
        check(s, " | ".join(t[0].split(" | ")[:3]))
        assert pv is None or abs(was / 1000 - pv) < 0.51, (q, was, pv)
        return now / 1000, f"shipments ${now / 1000:,.0f}M against ${was / 1000:,.0f}M the quarter before"
    m = re.search(r"Shipments of \$([\d,]+) million, (up|down) (\d+)% from the prior quarter", load(s))
    if not m:
        assert not re.search(r"(?i)shipments (?:of|were) \$", load(s)), (q, "shipments in another form")
        return None, "the release gives no total of shipments"
    check(s, m[0])
    now = int(m[1].replace(",", ""))
    assert abs(pct(pv, now) * (1 if m[2] == "up" else -1) - int(m[3])) < 0.51, (q, now, pv, m[0])
    return now, f"shipments ${now:,}M against ${pv:,}M the quarter before"


def add_print(q, s, end, quote, note=None):
    n, y = int(q[1]), 2000 + int(q[-2:])
    c = {k_: ints(row(s, lab, IS_))[:3] for k_, lab in (("sales", L_REV), ("gp", L_GM), ("oi", L_OI), ("rd", L_RD), ("sga", L_SGA), ("ni", L_NI))}
    eps3 = row(s, L_EPS, IS_)[:3]
    me = {k_: v[0] for k_, v in c.items()}
    me.update(source=s, eps=eps3[0], shares=shares_row(s)[0], inv=ints(row(s, "Inventories", BS_))[0])
    prev, old = f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", f"Q{n} FY{(y - 1) % 100:02d}"
    # the release's own year-ago and prior-quarter columns against those quarters' own releases
    for k_ in ("sales", "gp", "oi", "rd", "sga"):
        assert c[k_][1] == Q[prev][k_], (q, prev, k_, c[k_][1], Q[prev][k_])
        if c[k_][2] != Q[old][k_]:                 # FY2013's releases gave restructuring its own line; the later ones fold it into the cost lines
            assert k_ in ("rd", "sga") and MOVED.pop((old, k_)) == (Q[old][k_], c[k_][2]), (q, old, k_, Q[old][k_], c[k_][2])
    yago = Q[old]
    assert eps3[1:] == [Q[prev]["eps"], yago["eps"]], (q, eps3)
    assert abs(me["ni"] / me["shares"] - me["eps"]) < 0.0051
    g, o, ni = adjusted(s)
    NIB[q] = ni
    assert ni[0][1] == me["ni"] and any(re.search("mortization related to intangible assets", x[0]) for x in ni), q
    me["eps_co"] = row(s, OWN_ + r" net income per diluted share", A_NI)[0]
    for lab, k_ in ((r"Gross margin as a percent of revenue", "gp"), (L_RELOI, "oi")):
        assert abs(row(s, lab, IS_)[0] - me[k_] / me["sales"] * 100) < 0.051, (q, lab)
    co = (g / me["sales"] * 100, o / me["sales"] * 100)
    assert abs(row(s, OWN_ + r" operating margin as a percent of revenue", A_OI)[0] - co[1]) < 0.051, (q, "adjusted margin")
    if s in TENQ:                                  # the 10-Q repeats the release
        fs = glob.glob(os.path.join(DIR, "tenq", TENQ[s], "10-Q__*.rows.txt"))
        assert len(fs) == 1
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        for k_, lab, a_ in (("sales", L_REV, IS_), ("gp", L_GM, IS_), ("oi", L_OI, IS_), ("rd", L_RD, IS_), ("sga", r"Selling, general,? and administrative", IS_), ("ni", L_NI, IS_), ("inv", "Inventories", BS_)):
            assert int(row("Q" + s, lab, a_)[0]) == me[k_], (q, k_, "the 10-Q differs")
        CHECK.pop(FILE.pop("Q" + s), None)
        del SRC["Q" + s]
    me["ship"], ship_text = shipments(s, q, prev)
    Q[q] = me
    r_ = dict(sales_k=me["sales"], sales_prior_k=yago["sales"], sales_prev_q_k=Q[prev]["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=yago["gp"],
              gross_adj_k=me["gp"], gross_adj_prior_k=yago["gp"], op_income_k=me["oi"], op_income_prior_k=yago["oi"], op_adj_k=me["oi"], op_adj_prior_k=yago["oi"],
              rd_k=me["rd"], rd_prior_k=c["rd"][2], sga_k=me["sga"], sga_prior_k=c["sga"][2], inventory_k=me["inv"], inventory_prior_k=yago["inv"])
    m = lambda a_, b_: a_ / b_ * 100
    ox, ox0 = me["rd"] + me["sga"], c["rd"][2] + c["sga"][2]
    gm, gm0, om, om0 = m(me["gp"], me["sales"]), m(yago["gp"], yago["sales"]), m(me["oi"], me["sales"]), m(yago["oi"], yago["sales"])
    sg = pct(yago["sales"], me["sales"])
    mn = (f"margins under U.S. GAAP for both quarters: the company's 'non-GAAP' ones (gross {co[0]:.1f}%, operating {co[1]:.1f}%) leave out the amortization of acquired "
          "intangible assets as well as the items it lists")
    en = (f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(yago['eps'])} a year earlier; the company's non-GAAP {usd(me['eps_co'])} also leaves out the amortization "
          "of the notes' discounts and of acquired intangible assets")
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    if t.hour >= 16:
        rt = f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day"
    else:
        assert (t.hour, t.minute) < (9, 30), (s, "released during the session")
        rt = f"before the open on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET"
    cash = re.search(r"ash and cash equivalents, short-term investments, and restricted cash and investments? balances (?:remained steady at|(?:increased|decreased)(?: slightly)? to|to) (\$[\d.]+ [bm]illion)", load(s))
    check(s, cash[0])
    deferred = re.search(r"Deferred revenue (?:at|and)[^.|]*?\$[\d.]+ million(?: and \$[\d.]+ million, respectively)?", load(s))
    check(s, deferred[0])
    debt = []
    for x in lines(s):                             # the balance sheet's debt lines; the current portion has its own line from June 2015
        if re.match(r"(?:Current portion of|Long-term debt)[^|]*capital leases \|", x):
            lab, v_ = x.split(" | ")[0], x.split(" | ")[1]
            check(s, f"{lab} | {v_}")
            debt.append(f"{lab[0].lower() + lab[1:]} {mil(int(v_.replace(',', '')))}")
    assert len(debt) == (2 if end >= "2015-06" else 1), (q, debt)
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}", "release_time": rt, "period_end": end,
         "raw": r_, "extra_sources": [yago["source"]], "sales_b": round(me["sales"] / 1e6, 4), "sales_pct": r1(sg), "seq_pct": r1(pct(Q[prev]["sales"], me["sales"])),
         "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
         "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - sg), "inventory_b": round(me["inv"] / 1e6, 4), "inventory_pct": r1(pct(yago["inv"], me["inv"])),
         "inventory_gap_pp": r1(pct(yago["inv"], me["inv"]) - sg), "inventory_note": f"inventories {mil(me['inv'])} against {mil(yago['inv'])} a year earlier",
         "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": yago["eps"], "eps_gaap_prior": yago["eps"], "eps_note": en, "margin_note": mn,
         "sales_note": f"{mil(me['sales'])} against {mil(yago['sales'])} a year earlier and {mil(Q[prev]['sales'])} the quarter before",
         "diluted_shares_m": round(me["shares"] / 1000, 3), "shares_note": None,
         "cash_text": f"cash, short-term investments and restricted cash and investments of {cash[1]}", "debt_note": ", ".join(debt),
         "activity_note": f"{ship_text}; revenue by region: {regions(s)}; '{deferred[0]}'",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"the release: '{need(s, note)}'" if note else None,
         "outlook": need(s, quote), "margin_basis": "gaap"}
    PR.append(p)
    if q == "Q1 FY15":                             # the 10-Q's shipments of the two quarters whose releases leave them out, from the 10-Q's own day
        sh_ = ints(row("LR69", r"Shipments \(in millions\)"))
        assert sh_[2] == Q["Q1 FY14"]["ship"]
        Q["Q1 FY15"]["ship"], Q["Q4 FY14"]["ship"] = sh_[:2]
        sheet["print_revisions"].append({"published": PUB["LR69"], "quarter": q, "source": "LR69",
                                         "activity_note": p["activity_note"].replace(ship_text, f"shipments ${sh_[0]:,}M against ${sh_[1]:,}M the quarter before (Q1 FY15 10-Q)")})
    if q == "Q2 FY15":
        p["extra_sources"].append("LR69")
    return p


MOVED = {("Q2 FY13", "sga"): (144400, 145421), ("Q4 FY13", "sga"): (146417, 147209)}          # $1,021K and $792K of restructuring
for a in (
    ("Q2 FY14", "LR62", "2013-12-29", "Our December quarter results closed the year with record shipments, record revenues and earnings that exceeded our expectations"),
    ("Q3 FY14", "LR63", "2014-03-30", "We began 2014 by delivering another solid quarter with record shipments, record revenue, sequential operating margin expansion and very strong free cash flow"),
    ("Q4 FY14", "LR66", "2014-06-29", "Fiscal year results included record revenues in each successive quarter and operating income more than doubled year-over-year",
     "Our June 2014 results benefited from an $83 million gain on sale of non-essential real estate"),
    ("Q1 FY15", "LR68", "2014-09-28", "We are executing on the tremendous opportunity in front of us as key technology inflections in areas like multi-patterning, FinFET, 3DNAND and advanced packaging drive a multi-year, "
     "significant expansion in our served market"),
    ("Q2 FY15", "LR70", "2014-12-28", "For the year we grew revenue at twice the rate of the industry and made good progress on our market share objectives"),
    ("Q3 FY15", "LR72", "2015-03-29", "Lam’s March quarter results reached record levels further extending our outperformance trajectory"),
    ("Q4 FY15", "LR74", "2015-06-28", "Lam posted record June quarter results and concluded the strongest fiscal year in our history by delivering over $5 billion in both shipments and revenue and $1 billion in "
     "operating income for the first time", "income per diluted share were negatively impacted by a goodwill impairment charge of $79.4 million"),
    ("Q1 FY16", "LR77", "2015-09-27", "Lam posted record revenue and earnings in the September quarter and is on track to deliver over 20% revenue growth for the third consecutive year in calendar 2015"),
    ("Q2 FY16", "LR79", "2015-12-27", "We are excited about our proposed business combination with KLA-Tencor, which upon completion will deliver a new and unmatched capability to the benefit of the global semiconductor industry"),
    ("Q3 FY16", "LR81", "2016-03-27", "We expect to combine with KLA-Tencor mid-year and are focused on accelerating momentum to innovate beyond what is possible currently"),
    ("Q4 FY16", "LR84", "2016-06-26", "Our guidance for record shipments in September and outlook for second half 2016 growth confirms our increased strategic relevance, strong customer trust and the differentiation of our core values"),
    ("Q1 FY17", "LR88", "2016-09-25", "We continue to see strong momentum for differentiated products and services addressing key applications including multi-patterning, 3D device architecture and advanced packaging"),
    ("Q2 FY17", "LR90", "2016-12-25", "Lam delivered another record for shipments, revenue, and net income in December, concluding a fifth consecutive year of revenue growth and outperformance when compared against the "
     "overall wafer fab equipment industry"),
    ("Q3 FY17", "LR91", "2017-03-26", "The company continues to perform extremely well, again setting new records of financial performance with underlying business levels almost 70% higher than the year ago equivalent quarter",
     "earnings per diluted share also benefited from an income tax benefit on the conclusion of tax matters primarily related to a prior business combination"),
    ("Q4 FY17", "LR92", "2017-06-25", "Demand trends in our key end markets have improved, and we are on track once again to outperform overall industry growth in calendar 2017"),
    ("Q1 FY18", "LR94", "2017-09-24", "our positive momentum continues, with calendar year shipments on track to grow nearly double the rate of 2017 industry growth"),
):
    add_print(*a)
assert not MOVED, MOVED
sheet["prints"] += PR

# ── full years ──
FYS = {"LR67": 2014, "LR75": 2015, "LR86": 2016, "LR93": 2017}
QREL = {2014: "LR66", 2015: "LR74", 2016: "LR84", 2017: "LR92"}
SEL5, SH3, IS = {}, {}, {}
SEL = r"^Item 6\. \| Selected Financial Data(?: \(derived.*)?$"
V0 = sheet["history_vintages"][-1]
for s, y in FYS.items():
    e, rv = row(s, "Diluted", SEL, 5), ints(row(s, "Revenue", SEL, 5))
    SEL5[s] = {y - i: (e[i], rv[i]) for i in range(5)}
    d3 = shares_row(s)
    assert len(d3) == 3
    SH3[s] = {y - i: d3[i] / 1000 for i in range(3)}
    g = lambda lab, a_=IS_: ints(row(s, lab, a_, 3))
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    L_TAXL = r"Income tax (?:expense|benefit)(?: \(benefit\))?|Income tax \(expense\) benefit"
    IS[y] = dict(rev=g(L_REV)[0], revp=g(L_REV)[1], gp=g(L_GM)[0], oi=g(L_OI)[0], pt=g(r"Income before income taxes")[0], ni=g(L_NI)[0],
                 ocf=g(r"Net cash provided by operating activities", cf)[0], capex=-g("Capital expenditures and intangible assets", cf)[0])
    x = IS[y]
    x["tax"] = tax_of(x["pt"], g(L_TAXL)[0], x["ni"])
    assert x["rev"] == SEL5[s][y][1] and round(x["ni"] / 1000 / SH3[s][y] + 1e-9, 2) == SEL5[s][y][0], (y, x)
    qs = [f"Q{i} FY{y % 100:02d}" for i in (1, 2, 3, 4)]
    if y == 2014:                       # the first quarter is in the earlier sheet: its net income from the Q2 release's prior-quarter column
        Q["Q1 FY14"]["ni"] = ints(row("LR62", L_NI, IS_))[1]
    assert [sum(Q[z][k_] for z in qs) for k_ in ("sales", "gp", "oi", "ni")] == [x["rev"], x["gp"], x["oi"], x["ni"]], y
    for yy, (e_, r_) in SEL5[s].items():
        for o in [z for z in SEL5 if z != s and yy in SEL5[z]]:
            assert SEL5[o][yy] == (e_, r_), (s, yy)
        if str(yy) in V0["eps_normalized"]:
            assert V0["eps_normalized"][str(yy)] == e_ and round(r_ / 1e6, 6) == V0["revenue_usd_b"][str(yy)], (s, yy)
    f5 = lambda lab: row(QREL[y], lab, IS_, 5)
    rl = dict(rev=int(f5(L_REV)[3]), revp=int(f5(L_REV)[4]), gp=int(f5(L_GM)[3]), oi=int(f5(L_OI)[3]), pt=int(f5(L_PT)[3]), ni=int(f5(L_NI)[3]))
    rl["tax"] = tax_of(rl["pt"], int(f5(L_TAXL)[3]), rl["ni"])
    x["rel"] = dict(rl, eps=f5(L_EPS)[3], sh=shares_row(QREL[y])[3] / 1000)
    assert all(rl[k_] == x[k_] for k_ in rl) and x["rel"]["eps"] == SEL5[s][y][0] and x["rel"]["sh"] == SH3[s][y], (y, rl, x)

# ── the one-off test of each year (retro/README.md, method r2; the PFE measure: after tax, the release's single tax line shared pro rata, amortization aside) ──
RECUR = r"(?i)amortization related to intangible assets|amortization of (?:convertible )?note discounts?"
TAXLINE = r"(?i)net (?:income )?tax (?:benefit|expense|\(benefit\) expense|expense \(benefit\)) on non-gaap items"
b0 = block("LR62", A_NI, "U.S. GAAP net income", OWN_ + " net income")
NIB["Q1 FY14"] = [(x[0], x[2], None) for x in b0]
assert NIB["Q1 FY14"][0][1] == Q["Q1 FY14"]["ni"] and sum(x[1] for x in NIB["Q1 FY14"][:-1]) == NIB["Q1 FY14"][-1][1]
TEST, LISTED, SRCY = {}, {}, {v: k_ for k_, v in FYS.items()}
for y in FYS.values():
    pre = post = 0.0
    by = {}
    for i in (1, 2, 3, 4):
        b_all = NIB[f"Q{i} FY{y % 100:02d}"]
        its = [(a_, b_) for a_, b_, _ in b_all[1:-1] if b_]
        tax = sum(b_ for a_, b_ in its if re.fullmatch(TAXLINE, a_))
        direct = [(a_, b_) for a_, b_ in its if re.search(r"(?i)\btax\b", a_) and not re.fullmatch(TAXLINE, a_)]
        one = [(a_, b_) for a_, b_ in its if not re.search(r"(?i)\btax\b", a_) and not re.search(RECUR, a_)]
        rec = sum(b_ for a_, b_ in its if re.search(RECUR, a_))
        o1, d1 = sum(b_ for _, b_ in one), sum(b_ for _, b_ in direct)
        assert o1 + rec + tax + d1 == b_all[-1][1] - b_all[0][1], (y, i)
        for a_, b_ in one + direct:
            by[re.split(r" ?- ?(?:cost of|operating|other|selling|research)", a_)[0]] = by.get(re.split(r" ?- ?(?:cost of|operating|other|selling|research)", a_)[0], 0) + b_
        pre += o1
        post += o1 + d1 + tax * o1 / (o1 + rec)
    ni, sh, e = IS[y]["ni"], SH3[SRCY[y]][y], SEL5[SRCY[y]][y][0]
    TEST[y] = dict(pre=pre, post=post, without=(ni + post) / 1000 / sh, ratio=ni / (ni + post), eps=e)
    LISTED[y] = by
    assert 0.5 < TEST[y]["ratio"] < 2, (y, "a distorted year", TEST[y])
print("one-off test:", {y: {k_: round(v, 3) for k_, v in t.items()} for y, t in TEST.items()})
if "--items" in sys.argv:
    for y, b_ in LISTED.items():
        print(y, b_)
net = lambda v: mil(v) if v >= 0 else f"a net benefit of {mil(-v)}"
W_ = {2014: "a gain of $83.1M on real estate against impairments, product rationalization and integration", 2015: "the $79.4M goodwill impairment above all",
      2016: "the costs and the bridge loan of the KLA-Tencor agreement above all", 2017: "the costs of ending the KLA-Tencor financing above all"}
ITEMS = dict((2000 + int(x[2:4]), x) for x in re.split(r"; (?=FY\d\d )", V0["normalization"].split("before tax: ", 1)[1]))
assert sorted(ITEMS) == [2010, 2011, 2012, 2013]
for y, t_ in TEST.items():
    ITEMS[y] = f"FY{y % 100} {net(t_['pre'])}, {W_[y]}"
    if y == 2017:
        ITEMS[y] += f", and {mil(-sum(v for k_, v in LISTED[y].items() if re.search('(?i)conclusion of certain tax matters', k_)))} of tax benefits on matters concluded"
co17 = row("LR92", OWN_ + r" net income per diluted share", r"^Twelve Months Ended$", 2)
assert co17 == [9.98, 6.37]
CO17 = "the company's own $9.98 for the year ($6.37 for FY16), the first full-year figures it gives, also leaves out the amortization of acquired intangible assets and note discounts, so it is not used"
margin = lambda a_, b_: round(a_ / b_ * 100 + 0.0, 2)
taxn = lambda y, x: f"FY{y % 100:02d} income tax " + (f"benefit {mil(-x['tax'])}" if x["tax"] < 0 else f"expense {mil(x['tax'])}") + f" / pre-tax {mil(x['pt'])}"
for p in PR:
    if p["q"] == 4:
        y = p["fy"]
        x, yy = IS[y]["rel"], f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": yy, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
                          "normalization_note": f"{yy} GAAP {usd(x['eps'])} (Q4 {yy} release" + (f"; {CO17}" if y == 2017 else "") + ")",
                          "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": taxn(y, x)}

# ── the vintages ──
B_ = "has been an innovative supplier of wafer fabrication equipment and services to the semiconductor industry for more than 35 years"
BIZ = {2014: "is a global supplier of innovative wafer fabrication equipment and services to the semiconductor industry", 2015: B_, 2016: B_, 2017: B_}
I_ = "The semiconductor industry is cyclical in nature and has historically experienced periodic downturns and upturns"
MIT = "This cyclicality has been mitigated in recent years by market demands and consolidation among our customers"
CYQ = {2014: ["The semiconductor industry is cyclical in nature and experiences periodic downturns", "the cyclical behavior appears to have diminished somewhat"], 2015: [I_, MIT], 2016: [I_, MIT], 2017: [I_]}
DEP = "Our business depends on the capital equipment expenditures of semiconductor manufacturers"
COMP = "The semiconductor capital equipment industry is characterized by rapid change and is highly competitive throughout the world"
SEG = "The Company operates in one reportable business segment"
A14 = "On April 29, 2014, the Board of Directors authorized the repurchase of up to $850 million of Common Stock"
AUTH = {2014: "on April 29, 2014, the Board of Directors authorized the Company to repurchase up to $850 million of common stock, which includes the remaining value available under the Company’s prior authorization of $250 million",
        2015: A14, 2016: A14, 2017: "In November 2016, the Board of Directors authorized us to repurchase up to $1.0 billion of our Common Stock, which included the remaining value available under our prior authorization"}
RESTR = "We currently are restricted from repurchasing our common stock pursuant to the KLA-Tencor merger agreement"
DIVQ = {2014: (0.18, "we announced the initiation of a quarterly dividend and declared a dividend of $0.18 per share to our stockholders payable in the first quarter of fiscal year 2015"),
        2015: (0.30, "In May 2015, we announced an increase in our quarterly dividend to $0.30 per share, which is payable in the first quarter of fiscal year 2016"),
        2016: (0.30, "In fiscal year 2016 we paid our stockholders quarterly dividends of $0.30 per share"),
        2017: (0.45, "In the second fiscal quarter of 2017 we increased our stockholders quarterly dividend to $0.45 per share")}
KLA = "On October 20, 2015, we entered into an Agreement and Plan of Merger and Reorganization (the “merger agreement”) with KLA-Tencor to acquire all of KLA-Tencor’s issued and outstanding stock"
CLOUD = {y: "employ “cloud computing” technology" for y in (2014, 2015, 2016)}
CLOUD[2017] = "Demand from cloud computing (the “Cloud”), the Internet of Things (“IoT”), and other markets is driving the need for increasingly powerful and cost-efficient semiconductors"
NCLOUD = {2014: 1, 2015: 2, 2016: 2, 2017: 6}
ENDS_ = {2013: "2013-06-30", 2014: "2014-06-29", 2015: "2015-06-28", 2016: "2016-06-26", 2017: "2017-06-25"}
DOC = {"LR18": "FY2007 10-K", "LR24": "FY2008 10-K", "LR31": "FY2009 10-K", "LR37": "FY2010 10-K", "LR46": "FY2011 10-K", "LR54": "FY2012 10-K", "LR60": "FY2013 10-K", **{s: f"FY{y} 10-K" for s, y in FYS.items()}}
OTHER = {"ECOMMERCE": (r"(?i)e-commerce|\bAmazon\b|online retail", "does not name e-commerce"), "STREAMING": (r"(?i)\bstreaming\b|cord-cutting|pay-TV", "does not name streaming"),
         "ENERGY_TRANSITION": (r"(?i)renewable|fossil|decarboni|carbon (?:emission|dioxide)|climate change|Paris Agreement", "does not name the energy transition")}
for s, y in FYS.items():
    doc, yy = f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [z for z in FYS if FYS[z] <= y]
    eps, rev, sh = dict(V0["eps_normalized"]), dict(V0["revenue_usd_b"]), dict(V0["diluted_shares_m"])
    es, rs, ss = dict(V0["eps_sources"]), dict(V0["revenue_sources"]), dict(V0["shares_sources"])
    for z in known:                     # each year from the latest 10-K that reports it
        for w, (e_, r_) in SEL5[z].items():
            eps[str(w)], es[str(w)], rev[str(w)], rs[str(w)] = e_, z, round(r_ / 1e6, 6), z
        for w, v in SH3[z].items():
            assert str(w) not in V0["diluted_shares_m"] or V0["diluted_shares_m"][str(w)] == v, (z, w, v)
            sh[str(w)], ss[str(w)] = v, z
    srt = lambda d: {k_: d[k_] for k_ in sorted(d, key=int) if int(k_) > y - 10}          # the ten fiscal years to the latest
    eps, rev, sh, es, rs, ss = map(srt, (eps, rev, sh, es, rs, ss))
    assert set(rev) == set(sh) == {str(w) for w in range(y - 9, y + 1)} and set(eps) == set(rev) - {"2009"}
    x = IS[y]
    names = ("Korea", "Taiwan", "Japan", "China", "United States", "Europe", "Southeast Asia")
    g3 = {n_: ints(row(s, n_, r"^Revenue:$", 3)) for n_ in names}
    assert [sum(v[i] for v in g3.values()) for i in (0, 1)] == [x["rev"], x["revp"]], (s, g3)
    rate, dq = DIVQ[y]
    for z in [BIZ[y], *CYQ[y], DEP, COMP, dq, AUTH[y], SEG, CLOUD[y]] + ([KLA, RESTR] if y == 2016 else []):
        need(s, z)
    t_ = load(s)
    assert len(re.findall(r"(?i)cloud", t_)) == NCLOUD[y] and not any(re.search(p_, t_) for p_, _ in OTHER.values()), (s, "a theme's words: read them")
    used = [s] + [z for z in sorted(set(es.values()) | set(ss.values()), key=lambda t_: int(t_[2:])) if z != s]
    listed = "; ".join(ITEMS[w] for w in range(2010, y + 1))
    reads = {"CLOUD": (f"does not apply: the {doc} names cloud computing only as technology that its outside service providers use ('{CLOUD[y]}'), and Lam sells none of the products in that scope" if y < 2017 else
                       f"does not apply: the {doc} names the cloud as a source of demand ('{CLOUD[y]}') and as technology its service providers use, and Lam sells none of the products in that scope")}
    reads.update({k_: f"does not apply: the {doc} {w_}, and Lam sells to chipmakers" for k_, (_, w_) in OTHER.items()})
    v = {
        "published": PUB[s], "sources": used, "fy_label": yy, "kind": "CYCLICAL",
        "why": (f"Lam '{BIZ[y]}'" + (f" ('{KLA}')" if y == 2016 else "") + f". CYCLICAL on its own words: '{CYQ[y][0]}'" + (f" (though '{CYQ[y][1]}')" if len(CYQ[y]) > 1 else "")
                + f" and '{DEP}'. '{COMP}' ({doc})"),
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": V0["eps_excluded"], "eps_first_excluded": {}, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): ENDS_[y], str(y - 1): ENDS_[y - 1]},
        "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(w) % 100:02d} {usd(e_)} ({DOC[es[w]]})" for w, e_ in eps.items())
                          + ("; no filing to this 10-K gives a full-year figure without one-off items" if y < 2017 else f"; in the Q4 FY17 release {CO17}") + f"; the items listed from FY10 on, before tax: {listed}"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{taxn(y, x)} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": yy,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures and intangible assets {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter: '{dq}' ({doc})",
        "cash_return_text": f"a dividend of ${rate:.2f} a quarter ('{dq}', {doc}); on share repurchases: '{AUTH[y]}'" + (f"; '{RESTR}'" if y == 2016 else "") + f" ({doc})", "business_line": V0["business_line"],
        "groups": [[n_, round(z[0] / 1e6, 6), r1(pct(z[1], z[0]))] for n_, z in sorted(g3.items(), key=lambda t_: -t_[1][0])],
        "groups_basis": f"{yy} revenue by region ({doc}; one operating segment)", "company": "Lam Research Corporation", "exchange": "Nasdaq", "symbol": "LRCX", "pe_window_start": "",
        "theme_reads": reads}
    sheet["history_vintages"].append(v)

# ── guides in filings: the revenue outlook of each release for the next quarter ──
MQ = {"December": 2, "March": 3, "June": 4, "September": 1}
AMT = r"\$?[\d.]+ [BM]illion"
for p in PR:
    s, fy, n = p["source"], p["fy"] + (p["q"] == 4), p["q"] % 4 + 1
    nq, prior = f"Q{n} FY{fy % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    if s == "LR62":
        need(s, "For the March 2014 quarter, Lam is providing the following guidance on a non-GAAP basis")
        gq = need(s, "Revenue of approximately $1.215 billion plus or minus $30 million")
        need(s, "Shipments of approximately $1.250 billion plus or minus $30 million")
        gm, om, ep = "45.0% plus or minus 1.0%", "19.5% plus or minus 1.0%", "$1.15 plus or minus $0.05"
        for z in (f"Gross margin of approximately {gm}", f"Operating margin as a percent of revenue of approximately {om}", f"Earnings per share of approximately {ep}"):
            need(s, z)
        mid, half = 1.215e6, 30000
        disp = f"shipments of about $1.250 billion, gross margin {gm}, operating margin {om}, EPS {ep}, all but shipments non-GAAP, before the amortization of acquired intangible assets"
    else:
        ls = lines(s)
        a_ = next(i for i, x in enumerate(ls) if x == "Outlook")
        head_ = check(s, next(x for x in ls[a_:a_ + 3] if "Lam is providing the following guidance" in x))
        mo = re.search(r"(?:the (\w+) (\d{4}) quarter|the quarter ending (\w+) \d+, (\d{4}))", head_)
        assert MQ[mo[1] or mo[3]] == n and int(mo[2] or mo[4]) == fy - (n < 3), (s, head_, nq)
        assert re.match(r"(?:U\.S\. )?GAAP \| Reconciling ?Items \| Non-GAAP$", ls[a_ + 2]), ls[a_ + 2]
        T_ = {}
        for x in ls[a_ + 3:a_ + 9]:
            c_ = [z.strip() for z in x.split("|")]
            flat = re.sub(r" \| (\+/-) \| ", r" \1 ", x)              # 'value | +/- | range' in some releases, 'value +/- range' in others
            both = re.findall(r"\$?[\d.]+(?:%| [BM]illion)? \+/- \$?[\d.]+(?:%| Million)?", flat)
            if c_[0].startswith("Diluted share"):
                break
            assert len(both) == 2, (s, x, both)
            check(s, x)
            T_[c_[0]] = both
        kg = lambda w: next(v_ for k_, v_ in T_.items() if re.match(w, k_))
        assert len(T_) == 5 and kg("Shipments")[0] == kg("Shipments")[1] and kg("Revenue")[0] == kg("Revenue")[1], (s, T_)
        gq = f"Revenue {kg('Revenue')[0]}"
        m1, m2 = re.fullmatch(r"\$?([\d.]+) Billion \+/- \$?([\d.]+) Million", kg("Revenue")[0]).groups()
        mid, half = float(m1) * 1e6, int(float(m2) * 1000)
        ep = [z if z.startswith("$") else "$" + z.replace("+/- ", "+/- $") for z in kg(r"Earnings? per share|Net income per diluted")]
        disp = (f"shipments {kg('Shipments')[0]}; under U.S. GAAP gross margin {kg('Gross')[0]}, operating margin {kg('Operating')[0]}, EPS {ep[0]}; "
                f"non-GAAP, before the amortization of acquired intangible assets, {kg('Gross')[1]}, {kg('Operating')[1]} and {ep[1]}")
    lv = [int(round(mid)) - half, int(round(mid)) + half]
    if nq in Q:                          # a sanity check only: the quarter's own print lies near its guide
        assert abs(Q[nq]["sales"] / mid - 1) < 0.05, (nq, mid)
    sheet["guides"].append({"fy": fy, "published": PUB[s], "source": s, "doc": f"{p['quarter']} release", "quarter": nq, "level_stated": True, "level_k": lv, "prior_label": prior,
                            "prior_sales_k": Q[prior]["sales"], "prior_source": Q[prior]["source"], "yoy_pct": [r1(pct(Q[prior]["sales"], z)) for z in lv], "quote": gq, "quote_unit": "", "display": disp})

# ── dividends: each rate from the first filing that states it ──
div = lambda s, r_, text, more="": sheet["dividends"].append({"published": PUB[s], "source": s, "quarterly": r_, "note": f"${r_:.2f} a quarter{more}: '{need(s, text)}' (8-K of {SOURCES_DAY[s]})"})
SOURCES_DAY = {s: v["filed"].split()[1] for s, v in sheet["sources"].items() if v["filed"].startswith("accepted")}
div("LR64", 0.18, "The company plans to declare a quarterly dividend of $0.18 per share of common stock", ", the first")
div("LR73", 0.30, "the Company’s board of directors has declared a quarterly cash dividend payment of $0.30 per share on the Company’s common stock")
div("LR89", 0.45, "50% Increase of quarterly dividend to $0.45 from $0.30 per share")
div("LR96", 0.50, "11% Increase of quarterly dividend to $0.50 from $0.45 per share")

# ── notes: share repurchases and company actions, each until the next 10-K ──
note = lambda s, topic, text: sheet["notes"].append({"published": PUB[s], "source": s, "topic": topic, "text": text})
note("LR64", "buyback", f"on April 29, 2014 Lam announced '{need('LR64', 'an $850 million share repurchase authorization with execution currently planned over the next two year timeframe')}'")
note("LR65", "action", f"'{need('LR65', 'On June 4, 2014, the sale of certain interests in real estate in the San Francisco Bay Area was completed, resulting in $135 million in net proceeds and a gain of $83 million from the transaction')}' (8-K of June 23, 2014)")
note("LR71", "action", f"on March 5, 2015 Lam agreed to sell '{need('LR71', '$500 million aggregate principal amount of the Company’s 2.750% Senior Notes due 2020')}' and '{need('LR71', '$500 million aggregate principal amount of the Company’s 3.800% Senior Notes due 2025')}'")
note("LR76", "action", f"on October 21, 2015 Lam announced a definitive agreement '{need('LR76', 'for Lam Research to acquire all outstanding KLA-Tencor shares in a cash and stock transaction')}': "
     f"'{need('LR76', 'Lam will acquire KLA-Tencor for approximately $5.0 billion in aggregate cash consideration and approximately 80 million shares of Lam common stock')}'")
note("LR78", "action", f"on November 10, 2015 Lam signed a term loan agreement that '{need('LR78', 'provides for a $900 million senior unsecured term loan facility')}', to finance part of the acquisition")
note("LR80", "action", f"on February 19, 2016 '{need('LR80', 'Lam Research stockholders approved the issuance of shares required to complete the acquisition of KLA-Tencor, and KLA-Tencor stockholders approved the adoption of the merger agreement')}'")
note("LR82", "action", f"on May 13, 2016 '{need('LR82', 'Lam Research and KLA-Tencor each received a request for additional information and documentary material (commonly referred to as a “Second Request”) from the United States Department of Justice')}'")
note("LR83", "action", f"on June 7, 2016 Lam '{need('LR83', 'completed a public offering')}' of $2.4 billion of senior notes: '{need('LR83', '$800,000,000 aggregate principal amount of the Company’s 2.800% Senior Notes due June 15, 2021')}', "
     f"'{need('LR83', '$600,000,000 aggregate principal amount of the Company’s 3.450% Senior Notes due June 15, 2023')}' and '{need('LR83', '$1,000,000,000 aggregate principal amount of the Company’s 3.900% Senior Notes due June 15, 2026')}'")
note("LR85", "action", f"on August 10, 2016 Lam and KLA-Tencor said '{need('LR85', 'it has become more likely that obtaining regulatory clearances in one or more of the remaining jurisdictions may extend beyond October 20, 2016')}'")
note("LR87", "action", f"on October 5, 2016 Lam and KLA-Tencor '{need('LR87', 'announced that they have mutually agreed to terminate their proposed merger agreement')}'; '{need('LR87', 'no termination fees will be payable by either company')}'")
note("LR89", "buyback", f"on November 18, 2016 the board '{need('LR89', 'approved a $1 billion share repurchase authorization, with execution planned over the next 12 to 18 months')}', which '{need('LR89', 'supersedes the remaining balances from any prior authorizations')}'")
note("LR95", "action", f"the Q1 FY18 10-Q: '{need('LR95', 'On August 28, 2017, the Company completed the acquisition of the outstanding shares of Coventor, Inc.')}', '{need('LR95', 'for a total purchase consideration of $137.6 million')}'")
note("LR96", "buyback", f"on November 14, 2017 the board '{need('LR96', 'approved a $2 billion share repurchase authorization, with execution planned over the next 12 to 18 months')}', which '{need('LR96', 'supplements the remaining balances from any prior authorizations')}'")

# ── prices: the 10-Ks' quarterly highs and lows against Yahoo's, as traded ──
QE = ["2012-06-24", "2012-09-23", "2012-12-23", "2013-03-31", "2013-06-30", "2013-09-29"] + [p["period_end"] for p in PR]
diffs = []
for s, y in FYS.items():
    for j in (0, 1):                # the year, then the year before
        for i, n_ in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = row(s, n_ + " [Qq]uarter", r"^High \| Low$", 2, j)
            b = QE.index(ENDS_[y - j]) - 3 + i
            ds = [z for z in DAYS if QE[b - 1] < z <= QE[b]]
            diffs += [(max(PX[z][0] for z in ds) / hi - 1, s, n_, j), (min(PX[z][1] for z in ds) / lo - 1, s, n_, j)]
print(f"price checks: {len(diffs)} quarterly highs and lows against the 10-Ks; largest difference {max(abs(d[0]) for d in diffs) * 100:.2f}%", sorted(diffs, key=lambda d: -abs(d[0]))[:4])
assert max(abs(d[0]) for d in diffs) < 0.02

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the new checklist")
