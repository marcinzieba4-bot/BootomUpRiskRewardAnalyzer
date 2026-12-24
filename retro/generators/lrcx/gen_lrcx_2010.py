#!/usr/bin/env python3
"""
Extend retro/facts/LRCX.json (Lam Research Corporation, Nasdaq: LRCX, CIK 707549) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "LRCX 2010-2013"). The constants, load(), check(), need(), num() and prices() are gen_lrcx.py's own, taken from its source.

    python3 retro/tools/edgar.py index 707549 DIR             # and gen_lrcx.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 707549 DIR --from 2009-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 425
    python3 -I retro/generators/lrcx/gen_lrcx_2010.py DIR     # -> retro/facts/LRCX.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_lrcx.py writes. To rebuild from
nothing, run gen_lrcx.py, then this file. Every figure is read from its own row by label, every quotation is asserted word for word. Asserted: the
printed margins; each year-ago and prior-quarter column against that quarter's own release (two gross margins the company moved are listed in MOVED);
each reconciliation item by item, for margins and for net income; each 10-Q against its release; the quarters add to the year; each full year agrees
between the release and the 10-K; the 10-Ks repeat the earlier years; regions add to revenue; the one-off test of FY2010-FY2013; the 10-Ks' quarterly
price ranges equal Yahoo's. Only filings dated to 2013-12-31 are read.

Margins without one-offs. The company's 'ongoing' figures (to March 2011) and 'non-GAAP' ones (from June 2011) leave out listed one-off items in the
operating lines to the March 2012 quarter. From the June 2012 quarter they leave out the amortization of acquired intangible assets too, so from that
print both quarters compared are under U.S. GAAP. EPS: 'non-GAAP' EPS from June 2011 leaves out the amortization of the convertible notes' discount,
so from that print the quarter's EPS is GAAP for both quarters. Full years are GAAP throughout.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_lrcx.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_lrcx.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "b952e0314afd797097d7d845c9382534b17585ee9f1159be327626d0835a7ed0"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
R8 = "results (8-K)"
SRC = {
    "LR33": ("0001193125-10-014265", REL, f"Q2 FY10 {R8}", "the Q2 FY10 print"),
    "LR34": ("0001193125-10-021207", K8, "Form 8-K of February 4, 2010", "the resumption of share repurchases"),
    "LR35": ("0001193125-10-088934", REL, f"Q3 FY10 {R8}", "the Q3 FY10 print"),
    "LR36": ("0001193125-10-169088", REL, f"Q4 and full-year FY10 {R8}", "the Q4 FY10 print and the FY2010 figures"),
    "LR37": ("0001193125-10-194304", TK, "FY2010 Form 10-K", "the FY2010 history vintage; the business, industry and dividend sentences"),
    "LR38": ("0001193125-10-208200", K8, "Form 8-K of September 10, 2010", "the $250 million share repurchase authorization"),
    "LR39": ("0001193125-10-232697", REL, f"Q1 FY11 {R8}", "the Q1 FY11 print"),
    "LR40": ("0001193125-11-014847", REL, f"Q2 FY11 {R8}", "the Q2 FY11 print"),
    "LR41": ("0001193125-11-015120", K8, "Form 8-K of January 26, 2011", "the EPS expected for the quarter ending March 27, 2011"),
    "LR42": ("0001193125-11-103699", REL, f"Q3 FY11 {R8}", "the Q3 FY11 print"),
    "LR43": ("0001193125-11-129734", K8, "Form 8-K of May 6, 2011", "the pricing of the convertible notes due 2016 and 2018"),
    "LR44": ("0001193125-11-135828", K8, "Form 8-K of May 11, 2011", "the completed offering of the convertible notes"),
    "LR45": ("0001193125-11-199073", REL, f"Q4 and full-year FY11 {R8}", "the Q4 FY11 print and the FY2011 figures"),
    "LR46": ("0001193125-11-227691", TK, "FY2011 Form 10-K", "the FY2011 history vintage; the business, industry and dividend sentences"),
    "LR47": ("0001193125-11-239168", K8, "Form 8-K of September 1, 2011", "the $500 million increase in the share repurchase authorization"),
    "LR48": ("0001193125-11-274891", REL, f"Q1 FY12 {R8}", "the Q1 FY12 print"),
    "LR49": ("0001193125-11-342562", REL, "Form 8-K of December 14, 2011", "the agreement to acquire Novellus Systems and the $1.6 billion repurchase program"),
    "LR50": ("0001193125-12-023349", REL, f"Q2 FY12 {R8}", "the Q2 FY12 print"),
    "LR51": ("0001193125-12-168396", REL, f"Q3 FY12 {R8}", "the Q3 FY12 print"),
    "LR52": ("0001193125-12-258810", REL, "Form 8-K of June 4, 2012", "the completed merger with Novellus Systems"),
    "LR53": ("0001193125-12-314549", REL, f"Q4 and full-year FY12 {R8}", "the Q4 FY12 print and the FY2012 figures"),
    "LR54": ("0001193125-12-365446", TK, "FY2012 Form 10-K", "the FY2012 history vintage; the business, industry and dividend sentences"),
    "LR55": ("0001193125-12-426008", REL, f"Q1 FY13 {R8}", "the Q1 FY13 print"),
    "LR56": ("0001193125-13-020728", REL, f"Q2 FY13 {R8}", "the Q2 FY13 print"),
    "LR57": ("0001193125-13-170392", REL, f"Q3 FY13 {R8}", "the Q3 FY13 print"),
    "LR58": ("0001193125-13-211314", TQ, "Q3 FY13 Form 10-Q", "the $250 million share repurchase authorization of April 22, 2013"),
    "LR59": ("0001193125-13-312578", REL, f"Q4 and full-year FY13 {R8}", "the Q4 FY13 print, the FY2013 figures and the revenue guide for the September 2013 quarter"),
    "LR60": ("0001193125-13-348269", TK, "FY2013 Form 10-K", "the FY2013 history vintage; the business, industry and dividend sentences"),
    "LR61": ("0001193125-13-408127", REL, f"Q1 FY14 {R8}", "the Q1 FY14 print and the revenue guide for the December 2013 quarter"),
}
# read for the checks only: the 10-Qs repeat their releases; the Q1 FY10 release (a source of the earlier sheet) for its reconciliation
TENQ = {"LR33": "0001193125-10-022346", "LR35": "0001193125-10-109158", "LR39": "0001193125-10-246215", "LR40": "0001193125-11-023102", "LR42": "0001193125-11-123917",
        "LR48": "0001193125-11-295210", "LR50": "0001193125-12-038815", "LR51": "0001193125-12-208438", "LR55": "0001193125-12-446748", "LR56": "0001193125-13-032553",
        "LR57": "0001193125-13-211314", "LR61": "0001193125-13-432804"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "SOURCES = {}\n"), "gen_lrcx.py (readers)", "exec"))
exec(compile(_part("pct = lambda a, b", "# ── rule T"), "gen_lrcx.py (helpers)", "exec"))

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "print_revisions", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_lrcx.py's sheet"

for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Lam Research Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/707549/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)

# ── rows: one line of the converted document, label | cells ──
LINES = {}
CELL = re.compile(r"^\(?-?\$? ?\(?[\d,]*\.?\d+\)?%?$|^[—-]$")


def lines(sid):
    if sid not in LINES:
        load(sid)
        LINES[sid] = [norm(x) for x in open(FILE[sid], encoding="utf-8")]
    return LINES[sid]


def val(c):
    c = re.sub(r"[$,% ]", "", c)
    return 0.0 if c in ("—", "-") else -float(c.strip("()")) if c.startswith("(") else float(c)


def row(sid, label, after=None, n=None, nth=0):
    """The numbers of the nth line after the heading 'after' whose label matches in full; n: how many it must have."""
    ls = lines(sid)
    a = 0
    if after:
        a = next((i for i, x in enumerate(ls) if re.search(after, x)), None)
        assert a is not None, (sid, "no heading", after)
    hits = 0
    for x in ls[a:]:
        c = [y.strip() for y in x.split("|")]
        if len(c) > 1 and re.fullmatch(label, c[0]) and all(CELL.match(y) for y in c[1:]):
            if hits == nth:
                assert n is None or len(c) - 1 == n, (sid, label, x)
                check(sid, x)
                return [val(y) for y in c[1:]]
            hits += 1
    raise AssertionError((sid, "no row", label, after))


ints = lambda v: [int(x) for x in v]
IS_, BS_ = r"^(?:CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS$", r"^(?:CONDENSED )?CONSOLIDATED BALANCE SHEETS$"
L_REV, L_GM, L_OI, L_NI = r"Total revenue|Revenue", "Gross margin", r"Operating income(?: \(loss\))?", r"Net income(?: \(loss\))?"
L_RD, L_SGA = "Research and development", "Selling, general and administrative"
L_EPS, L_DEBT = r"Diluted net income(?: \(loss\))? per share", r"Long-term debt(?:, convertible notes,)? and capital leases"
L_PT, L_TAX = r"Income(?: \(loss\))? before income taxes", r"Income tax expense(?: \(benefit\))?"

# ── reconciliations: every item between the GAAP and the adjusted figure of the quarter (first column) ──
A_NI, A_OI = r"^Reconciliation of U\.S\. GAAP Net Income", r"^Reconciliation of U\.S\. GAAP (?:Gross Margin|Operating Expenses)"
OWN_ = r"(?:Ongoing|Non-GAAP)"


def block(sid, head, first, last):
    """The items between two rows after a heading: [(label, this quarter, quarter before)], with both ends."""
    ls = lines(sid)
    a = next(i for i, x in enumerate(ls) if re.search(head, x))
    i0 = next(i for i in range(a, len(ls)) if re.match(first + r" \|", ls[i]))
    i1 = next(i for i in range(i0, len(ls)) if re.match(last + r" \|", ls[i]))
    out = []
    for x in ls[i0:i1 + 1]:
        c = [y.strip() for y in x.split("|")]
        if len(c) > 1 and all(CELL.match(y) for y in c[1:]):
            check(sid, x)
            out.append((c[0], *(int(val(y)) for y in c[1:3])))
    return out


def adjusted(sid):
    """(gross margin, operating income, net income items) without the items the release lists; None where it lists none for the quarter."""
    ni = block(sid, A_NI, "U.S. GAAP net income", OWN_ + " net income")
    assert sum(x[1] for x in ni[:-1]) == ni[-1][1], (sid, "net income bridge", ni)
    ox = block(sid, A_OI, "U.S. GAAP operating expenses", OWN_ + " operating expenses") if any(re.search(A_OI, x) for x in lines(sid)) else None
    if ox is None:
        assert ni[0][1] == ni[-1][1], (sid, "no operating bridge, yet items")
        return None, None, ni
    assert sum(x[1] for x in ox[:-1]) == ox[-1][1], (sid, "operating expenses bridge", ox)
    gm = block(sid, A_OI, "U.S. GAAP gross margin", "U.S. GAAP operating expenses")
    end = [x for x in gm if re.fullmatch(OWN_ + " gross margin", x[0])]
    if end:
        its = gm[:gm.index(end[0])]
        assert sum(x[1] for x in its) == end[0][1], (sid, "gross margin bridge", its)
    g = end[0][1] if end else gm[0][1]
    o = ints(row(sid, OWN_ + " operating income", A_OI))[0]
    assert g - ox[-1][1] == o, (sid, "operating income", g, ox[-1], o)
    return g, o, ni


# ── each quarter's own figures ──
Q = {}
for p in sheet["prints"]:
    if p.get("selected_only"):
        continue
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], gp_adj=r["gross_adj_k"], oi_adj=r["op_adj_k"],
                           rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_gaap"], eps_adj=p["eps_q"])
# the 409A liabilities' credit moved between cost of goods sold and operating expenses in the FY2010 10-K: gross margin only, not operating income
MOVED = {("Q1 FY10", "gp"): (136770, 134435), ("Q2 FY10", "gp"): (223204, 221187)}
PR, NIB = [], {}
MONTH = {"December": 12, "March": 3, "June": 6, "September": 9}
NEXT = {1: "Q2 FY{} print (the quarter ends in late December)", 2: "Q3 FY{} print (the quarter ends in late March)",
        3: "Q4 FY{} print (the quarter ends in late June)", 4: "Q1 FY{} print (the quarter ends in late September)"}


def regions(sid):
    combined = any(x.startswith("Region | Combined") for x in lines(sid))          # June 2012: shipments and revenue, each combined and stand-alone
    v = {n: row(sid, n, r"^Region \|", 4 if combined else 2)[2 if combined else 1] for n in ("North America", "Europe", "Japan", "Korea", "Taiwan", "Asia Pacific")}
    assert 98 <= sum(v.values()) <= 102, (sid, v)
    return ", ".join(f"{n} {x:.0f}%" for n, x in sorted(v.items(), key=lambda t: -t[1]))


def add_print(q, s, end, ship, ship_quote, deferred, cash_quote, quote, note=None):
    n, y = int(q[1]), 2000 + int(q[-2:])
    five = ints(row(s, L_REV, IS_))
    c = {k_: ints(row(s, lab, IS_))[:3] for k_, lab in (("sales", L_REV), ("gp", L_GM), ("oi", L_OI), ("rd", L_RD), ("sga", L_SGA), ("ni", L_NI))}
    eps3 = row(s, L_EPS, IS_)[:3]
    me = {k_: v[0] for k_, v in c.items()}
    me.update(source=s, eps=eps3[0], shares=ints(row(s, "Diluted", IS_))[0], inv=ints(row(s, "Inventories", BS_))[0])
    prev, old = f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", f"Q{n} FY{(y - 1) % 100:02d}"
    # the release's own year-ago and prior-quarter columns against those quarters' own releases
    yago = dict(Q[old])
    for k_ in ("sales", "gp", "oi", "rd", "sga"):
        if c[k_][1] != Q[prev][k_]:
            assert (prev, k_) == ("Q4 FY13", "sga") and c[k_][1] - Q[prev][k_] == 792, (q, prev, k_, c[k_][1], Q[prev][k_])      # restructuring, folded into the line
        if k_ == "sga" and c[k_][2] != Q[old][k_]:                    # FY2009's releases kept the 409A expense in SG&A; the later ones give it its own line
            assert Q[old][k_] - c[k_][2] == ints(row(s, "409A expense", IS_))[2], (q, old, c[k_][2], Q[old][k_])
        elif c[k_][2] != Q[old][k_]:
            assert MOVED.get((old, k_)) == (Q[old][k_], c[k_][2]), (q, old, k_, c[k_][2], Q[old][k_])
            yago[k_] = c[k_][2]
    assert eps3[1:] == [Q[prev]["eps"], Q[old]["eps"]], (q, eps3)
    assert c["ni"][0] == me["ni"] and abs(me["ni"] / me["shares"] - me["eps"]) < 0.0051
    g, o, ni = adjusted(s)
    NIB[q] = ni
    assert ni[0][1] == me["ni"], q
    ongoing = ni[-1][0].startswith("Ongoing")
    me.update(gp_adj=me["gp"] if g is None else g, oi_adj=me["oi"] if o is None else o)
    me["eps_co"] = row(s, OWN_ + r" net income per diluted share", A_NI)[0]
    amort = (y, n) >= (2012, 4)             # from June 2012 the company's margins leave out the amortization of acquired intangible assets
    assert amort == any(re.search("mortization related to intangible assets", x[0]) for x in ni), q
    for lab, k_ in ((r"Gross margin as a percent of (?:total )?revenue", "gp"), (r"Operating margin as a percent of revenue", "oi")):
        assert abs(row(s, lab, IS_)[0] - me[k_] / me["sales"] * 100) < 0.051, (q, lab)
    co = (me["gp_adj"] / me["sales"] * 100, me["oi_adj"] / me["sales"] * 100)
    if o is not None:
        assert abs(row(s, OWN_ + r" operating margin as a percent of revenue", A_OI)[0] - co[1]) < 0.051, (q, "adjusted margin")
    # the 10-Q repeats the release
    if s in TENQ:
        fs = glob.glob(os.path.join(DIR, "tenq", TENQ[s], "10-Q__*.rows.txt"))
        assert len(fs) == 1
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        for k_, lab, a_ in (("sales", L_REV, IS_), ("gp", L_GM, IS_), ("oi", L_OI, IS_), ("rd", L_RD, IS_), ("sga", L_SGA, IS_), ("ni", L_NI, IS_), ("inv", "Inventories", BS_)):
            assert int(row("Q" + s, lab, a_)[0]) == me[k_], (q, k_, "the 10-Q differs")
        CHECK.pop(FILE.pop("Q" + s), None) if s != "LR57" else None
        del SRC["Q" + s]
    me["eps_adj"] = me["eps_co"] if ongoing else me["eps"]
    Q[q] = me
    # both quarters on one basis
    gq, oq, g0, o0 = (me["gp"], me["oi"], yago["gp"], yago["oi"]) if amort else (me["gp_adj"], me["oi_adj"], yago["gp_adj"], yago["oi_adj"])
    e0 = yago["eps_adj"] if ongoing else yago["eps"]
    r_ = dict(sales_k=me["sales"], sales_prior_k=yago["sales"], sales_prev_q_k=Q[prev]["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=yago["gp"],
              gross_adj_k=gq, gross_adj_prior_k=g0, op_income_k=me["oi"], op_income_prior_k=yago["oi"], op_adj_k=oq, op_adj_prior_k=o0,
              rd_k=me["rd"], rd_prior_k=c["rd"][2], sga_k=me["sga"], sga_prior_k=c["sga"][2], inventory_k=me["inv"], inventory_prior_k=yago["inv"])
    m = lambda a_, b_: a_ / b_ * 100
    ox, ox0 = me["rd"] + me["sga"], c["rd"][2] + c["sga"][2]
    gm, gm0, om, om0 = m(gq, me["sales"]), m(g0, yago["sales"]), m(oq, me["sales"]), m(o0, yago["sales"])
    sg = pct(yago["sales"], me["sales"])
    word = "ongoing" if ongoing else "non-GAAP"
    if amort:
        mn = (f"margins under U.S. GAAP for both quarters: the company's 'non-GAAP' ones (gross {co[0]:.1f}%, operating {co[1]:.1f}%) leave out the amortization of acquired "
              "intangible assets as well as the items it lists")
    elif me["gp_adj"] == me["gp"] and me["oi_adj"] == me["oi"]:
        mn = "margins as reported under U.S. GAAP"
    else:
        mn = (f"margins are the company's '{word}' ones, before the items it lists; under U.S. GAAP gross margin {m(me['gp'], me['sales']):.1f}% and operating margin "
              f"{m(me['oi'], me['sales']):.1f}%")
    if not amort and (yago["gp_adj"], yago["oi_adj"]) != (yago["gp"], yago["oi"]):
        mn += ", the year-ago quarter on the company's 'ongoing' basis too"
    if ongoing:
        en = f"diluted EPS {usd(me['eps'])} under U.S. GAAP" + (f", {usd(me['eps_co'])} ongoing" if me["eps_co"] != me["eps"] else "") + f", against {usd(e0)}"
        en += ("" if e0 == yago["eps"] else f" ({usd(yago['eps'])} under U.S. GAAP)") + " a year earlier"
    else:
        en = (f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(yago['eps'])} a year earlier; the company's non-GAAP {usd(me['eps_co'])} also leaves out the amortization "
              "of the convertible notes' discount" + (" and of acquired intangible assets" if amort else ""))
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not after the close")
    need(s, ship_quote)
    need(s, cash_quote)
    sp = Q[prev].get("ship")
    me["ship"] = ship
    assert f"${ship:,} million" in ship_quote and (sp is None or f"${sp} million" in ship_quote or abs(pct(sp, ship) - float(re.search(r"(?:up|down) (\d+)%", ship_quote)[1]) * (-1 if "down" in ship_quote else 1)) < 0.51), (q, ship_quote)
    sp = sp or 355
    ltd = ints(row(s, L_DEBT, BS_))[0]
    lab = next(x.split(" | ")[0] for x in lines(s) if re.match(L_DEBT + r" \|", x))
    extra = [x for x in dict.fromkeys((yago["source"],)) if x != s]
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
         "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": end,
         "raw": r_, "extra_sources": extra, "sales_b": round(me["sales"] / 1e6, 4), "sales_pct": r1(sg), "seq_pct": r1(pct(Q[prev]["sales"], me["sales"])),
         "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
         "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - sg), "inventory_b": round(me["inv"] / 1e6, 4), "inventory_pct": r1(pct(yago["inv"], me["inv"])),
         "inventory_gap_pp": r1(pct(yago["inv"], me["inv"]) - sg), "inventory_note": f"inventories {mil(me['inv'])} against {mil(yago['inv'])} a year earlier",
         "eps_q": me["eps_adj"], "eps_gaap": me["eps"], "eps_q_prior": e0, "eps_gaap_prior": yago["eps"], "eps_note": en, "margin_note": mn,
         "sales_note": f"{mil(me['sales'])} against {mil(yago['sales'])} a year earlier and {mil(Q[prev]['sales'])} the quarter before",
         "diluted_shares_m": round(me["shares"] / 1000, 3), "shares_note": None,
         "cash_text": "cash, short-term investments and restricted cash and investments of " + re.search(r"\$[\d.,]+ [bm]illion", cash_quote)[0],
         "debt_note": f"{lab[0].lower() + lab[1:]} {mil(ltd)}",
         "activity_note": f"shipments ${ship:,}M against ${sp:,}M the quarter before; revenue by region: {regions(s)}; '{need(s, deferred)}'",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": note, "outlook": need(s, quote), **({"margin_basis": "gaap"} if amort else {})}
    PR.append(p)
    return p


J = lambda a, b, c="": f"Shipments for the {a[0]} quarter were ${a[1]} million{c} compared to ${b[1]} million during the {b[0]} quarter"
D_ = lambda s, a, b, w="were": f"Deferred revenue and deferred profit balances at the end of the {s} quarter {w} ${a} million and ${b} million, respectively"
CB = "Cash and cash equivalents, short-term investments and restricted cash and investments balances "
CI = CB.replace("investments balances", "investment balances")
CC = CI.replace("short-term investments and", "short-term investments, and")
SH = {"December 2009": 519, "March 2010": 735, "June 2010": 694, "September 2010": 808, "December 2010": 892, "March 2011": 813, "June 2011": 793, "September 2011": 580,
      "December 2011": 563, "March 2012": 713, "June 2012": 816, "September 2012": 935, "December 2012": 803, "March 2013": 896, "June 2013": 1080, "September 2013": 987}
SK = ["September 2009"] + list(SH)
S = lambda m_, c="": J((m_, SH[m_]), (SK[SK.index(m_) - 1], {"September 2009": 355, **SH}[SK[SK.index(m_) - 1]]), c)
NOV = "the year-ago quarter precedes the merger with Novellus Systems of June 4, 2012, so the change includes the acquired business"
for a in (
    ("Q2 FY10", "LR33", "2009-12-27", "December 2009", S("December 2009"), D_("December 2009", "134.4", "73.9"), CB + "were $830.6 million at the end of the December 2009 quarter",
     "we will continue to focus on delivering market share gains in our etch and clean businesses to expand revenues, earnings per share and cash generation from cycle to cycle"),
    ("Q3 FY10", "LR35", "2010-03-28", "March 2010", S("March 2010"), D_("March 2010", "238.4", "138.2"), CB + "were $843.8 million at the end of the March 2010 quarter",
     "Shipments for the March 2010 quarter represented an all-time high for Lam Research reflecting market share gains in both our etch and clean businesses"),
    ("Q4 FY10", "LR36", "2010-06-27", "June 2010", S("June 2010"), D_("June 2010", "207.4", "123.2"), CB + "were $991.7 million at the end of the June 2010 quarter",
     "We believe that we will achieve substantial shipped market share gains in both the etch and clean businesses for calendar year 2010"),
    ("Q1 FY11", "LR39", "2010-09-26", "September 2010", S("September 2010"), D_("September 2010", "217.3", "132.3"), CB + "were $1.1 billion at the end of the September 2010 quarter",
     "Strong shipment and revenue performance along with solid execution drove record earnings for the September quarter"),
    ("Q2 FY11", "LR40", "2010-12-26", "December 2010", S("December 2010"), D_("December 2010", "222.9", "135.1"), CB + "were $1.2 billion at the end of the December 2010 quarter",
     "Lam delivered record shipments, revenues and earnings per share for the December quarter"),
    ("Q3 FY11", "LR42", "2011-03-27", "March 2011", S("March 2011"), D_("March 2011", "246.6", "150.3"), CB + "were $1.4 billion at the end of the March 2011 quarter",
     "Strong demand for smartphones, tablets and other electronic devices is expected to drive a healthy level of investment on the part of our customers"),
    ("Q4 FY11", "LR45", "2011-06-26", "June 2011", S("June 2011"), D_("June 2011", "257.6", "157.2"), CB + "were $2.3 billion at the end of the June 2011 quarter",
     "our September quarter shipments, revenues and earnings per share will be well below our June quarter results"),
    ("Q1 FY12", "LR48", "2011-09-25", "September 2011", S("September 2011"), D_("September 2011", "179.5", "112.5"), CB + "were $2.2 billion at the end of the September 2011 quarter",
     "our September quarter results reflect the impact of ongoing macroeconomic uncertainty on wafer fab equipment spending"),
    ("Q2 FY12", "LR50", "2011-12-25", "December 2011", S("December 2011"), D_("December 2011", "191.8", "117.3", "increased to"), CB + "were $2.4 billion at the end of the December 2011 quarter",
     "Lam delivered solid financial results in the December quarter consistent with expectations, supported by initial leading edge capacity shipments across all segments"),
    ("Q3 FY12", "LR51", "2012-03-25", "March 2012", S("March 2012"), D_("March 2012", "246.2", "139.6", "increased to"), CB + "were $2.6 billion at the end of the March 2012 quarter",
     "we are moving steadily towards the expected completion of our acquisition of Novellus Systems, with integration planning well underway"),
    ("Q4 FY12", "LR53", "2012-06-24", "June 2012", S("June 2012"), D_("June 2012", "335.4", "164.8", "increased to"), CB + "increased to $3.0 billion at the end of the June 2012 quarter",
     "Lam delivered solid financial performance in the June quarter, with sequential growth across our core product and service businesses", "@Q4FY12"),
    ("Q1 FY13", "LR55", "2012-09-23", "September 2012", S("September 2012"), D_("September 2012", "363.5", "208.1", "increased to"), CB + "decreased to $2.9 billion at the end of the September 2012 quarter",
     "While the near-term outlook for semiconductor equipment demand has softened, we are committed to achieving the appropriate balance between cost management and continued investment", NOV),
    ("Q2 FY13", "LR56", "2012-12-23", "December 2012", S("December 2012", ","), D_("December 2012", "282.0", "169.0", "decreased to"), CI + "decreased to $2.7 billion as planned at the end of the December 2012 quarter",
     "In the latter part of 2012, demand for semiconductor equipment declined, particularly in the NAND memory segment", NOV),
    ("Q3 FY13", "LR57", "2013-03-31", "March 2013", "Delivered shipments of $896 million during the March 2013 quarter, up 12% from the prior quarter", D_("March 2013", "326.6", "193.3", "increased to"),
     CI + "decreased to $2.5 billion at the end of the March 2013 quarter", "Lam delivered solid March quarter results, which underscore our ability to execute well as a newly integrated company", NOV),
    ("Q4 FY13", "LR59", "2013-06-30", "June 2013", "Shipments of $1,080 million, up 21% from the prior quarter", D_("June 2013", "389.2", "225.0", "increased to"),
     CC + "increased to $2.7 billion at the end of the June 2013 quarter", "Lam Research had a very strong June 2013 quarter, achieving record shipments and revenue and delivering EPS performance that exceeded our guidance range",
     "the year-ago quarter holds twenty days of Novellus Systems, so the change includes the acquired business"),
    ("Q1 FY14", "LR61", "2013-09-29", "September 2013", "Shipments of $987 million, down 9% from the prior quarter", D_("September 2013", "334.0", "188.4", "decreased to"),
     CC + "decreased to $2.6 billion at the end of the September 2013 quarter", "We continue to be excited about the opportunities for growth and remain confident in the depth of our strategies and support from our customers"),
):
    q, s, end, mth, sq, dq, cq, quote, *rest = a
    note = rest[0] if rest else None
    if note == "@Q4FY12":
        sa = need(s, "The Company completed the merger with Novellus Systems Inc. (Novellus) on June 4, 2012; results reflect twenty days of contributed financial performance")
        rv = ints(row(s, "Revenue", r"^Reconciliation of Combined Non-GAAP", 3))
        assert rv[0] - rv[1] == rv[2] == 715971
        note = f"'{sa}': {mil(rv[1])} of revenue, {mil(rv[2])} without it"
    add_print(q, s, end, SH[mth], sq, dq, cq, quote, note)
sheet["prints"] += PR
buy3 = need("LR57", "Completed $1.6 billion stock buyback reducing share count by approximately 5 million shares this quarter")

# ── full years ──
FYS = {"LR37": 2010, "LR46": 2011, "LR54": 2012, "LR60": 2013}
QREL = {2010: "LR36", 2011: "LR45", 2012: "LR53", 2013: "LR59"}
SEL5, SH3, IS = {}, {}, {}
SEL = r"^Item 6\. \| Selected Financial Data \(derived"
V0 = sheet["history_vintages"][-1]
for s, y in FYS.items():
    e, rv = row(s, "Diluted", SEL, 5), ints(row(s, "Revenue", SEL, 5))
    SEL5[s] = {y - i: (e[i], rv[i]) for i in range(5)}
    d3 = ints(row(s, "Diluted", IS_, 3))
    SH3[s] = {y - i: d3[i] / 1000 for i in range(3)}
    g = lambda lab, a_=IS_: ints(row(s, lab, a_, 3))
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    IS[y] = dict(rev=g(L_REV)[0], revp=g(L_REV)[1], gp=g(L_GM)[0], oi=g(L_OI)[0], pt=g(L_PT)[0], tax=g(L_TAX)[0], ni=g(L_NI)[0],
                 ocf=g(r"Net cash provided by (?:\(used for\) )?operating activities", cf)[0], capex=-g("Capital expenditures and intangible assets", cf)[0])
    x = IS[y]
    assert x["pt"] - x["tax"] == x["ni"] and x["rev"] == SEL5[s][y][1] and round(x["ni"] / 1000 / SH3[s][y] + 1e-9, 2) == SEL5[s][y][0], (y, x)
    # the quarters add to the year, on the 10-K's own columns
    qs = [f"Q{i} FY{y % 100:02d}" for i in (1, 2, 3, 4)]
    assert [sum(Q[z][k_] for z in qs) for k_ in ("sales", "oi", "ni")] == [x["rev"], x["oi"], x["ni"]] if y > 2010 else True, y
    # earlier years repeat: EPS and revenue of the five-year table, against the vintages before
    for yy, (e_, r_) in SEL5[s].items():
        for o in [z for z in SEL5 if z != s and yy in SEL5[z]]:
            assert SEL5[o][yy] == (e_, r_), (s, yy)
        if str(yy) in V0["eps_normalized"]:
            assert V0["eps_normalized"][str(yy)] == e_ and round(r_ / 1e6, 6) == V0["revenue_usd_b"][str(yy)], (s, yy)
    # the release agrees with the 10-K
    f5 = lambda lab: row(QREL[y], lab, IS_, 5)
    rl = dict(rev=int(f5(L_REV)[3]), revp=int(f5(L_REV)[4]), gp=int(f5(L_GM)[3]), oi=int(f5(L_OI)[3]), pt=int(f5(L_PT)[3]), tax=int(f5(L_TAX)[3]), ni=int(f5(L_NI)[3]))
    x["rel"] = dict(rl, eps=f5(L_EPS)[3], sh=f5("Diluted")[3] / 1000)
    assert all(rl[k_] == x[k_] for k_ in rl if k_ != "gp") and x["rel"]["eps"] == SEL5[s][y][0] and x["rel"]["sh"] == SH3[s][y], (y, rl, x)
    assert (rl["gp"], x["gp"]) == ((974287, 969935) if y == 2010 else (x["gp"], x["gp"])), (y, "gross margin")      # FY2010: the 409A credit, as in MOVED
Q1_10 = 16797          # FY2010's first quarter is in the earlier sheet: its net income from the Q2 release's prior-quarter column
assert ints(row("LR33", L_NI, IS_))[1] == Q1_10 and Q1_10 + sum(Q[f"Q{i} FY10"]["ni"] for i in (2, 3, 4)) == IS[2010]["ni"]
assert sum(Q[f"Q{i} FY10"]["sales"] for i in (1, 2, 3, 4)) == IS[2010]["rev"]

# ── the one-off test of each year (retro/README.md, method r2; the PFE measure: after tax, the release's single tax line shared pro rata, amortization aside) ──
RECUR = r"(?i)amortization related to intangible assets|amortization of convertible note discount|non-cash convertible debt interest"
TAXLINE = r"(?i)net tax (?:\(?benefit\)?|expense|\(benefit\) expense) on non-(?:ongoing|gaap) items?"
b0 = block("LR33", A_NI, "U.S. GAAP net income", OWN_ + " net income")
NIB["Q1 FY10"] = [(x[0], x[2], None) for x in b0]
assert NIB["Q1 FY10"][0][1] == Q1_10 and sum(x[1] for x in NIB["Q1 FY10"][:-1]) == NIB["Q1 FY10"][-1][1]
TEST = {}
for y in (2010, 2011, 2012, 2013):
    pre = post = own_tax = 0.0
    for i in (1, 2, 3, 4):
        its = [(a_, b_) for a_, b_, _ in NIB[f"Q{i} FY{y % 100:02d}"][1:-1] if b_]
        tax = sum(b_ for a_, b_ in its if re.fullmatch(TAXLINE, a_))
        direct = sum(b_ for a_, b_ in its if re.search(r"(?i)\btax\b", a_) and not re.fullmatch(TAXLINE, a_))
        one = sum(b_ for a_, b_ in its if not re.search(r"(?i)\btax\b", a_) and not re.search(RECUR, a_))
        rec = sum(b_ for a_, b_ in its if re.search(RECUR, a_))
        assert one + rec + tax + direct == NIB[f"Q{i} FY{y % 100:02d}"][-1][1] - NIB[f"Q{i} FY{y % 100:02d}"][0][1], (y, i)
        pre += one
        own_tax += direct
        post += one + direct + (tax * one / (one + rec) if one + rec else 0.0)
    ni, sh = IS[y]["ni"], SH3[{v: k_ for k_, v in FYS.items()}[y]][y]
    e = SEL5[{v: k_ for k_, v in FYS.items()}[y]][y][0]
    TEST[y] = dict(pre=pre, post=post, without=(ni + post) / 1000 / sh, ratio=ni / (ni + post), pre_ratio=ni / (ni + pre))
    assert 0.5 < TEST[y]["ratio"] < 2, (y, "a distorted year", TEST[y])
print("one-off test:", {y: {k_: round(v, 3) for k_, v in t.items()} for y, t in TEST.items()})
ITEMS = {2010: "FY10 a net benefit of {b}, credits on settling the tax liabilities of past option grants against restructuring",
         2011: "FY11 {p}, restructuring", 2012: "FY12 {p}, the costs of acquiring and integrating Novellus Systems above all",
         2013: "FY13 {p} before tax, the fair-value step-up of acquired inventories and integration above all, {a} after tax and tax benefits: its {e} is {r:.0f}% of the {w} without them, over the "
               "half below which a year is left out"}
item = lambda y: ITEMS[y].format(p=mil(TEST[y]["pre"]), b=mil(-TEST[y]["pre"]), a=mil(TEST[y]["post"]), e="$0.66", r=TEST[y]["ratio"] * 100, w=usd(TEST[y]["without"]))
margin = lambda a_, b_: round(a_ / b_ * 100 + 0.0, 2)
taxn = lambda y, x: f"FY{y % 100:02d} income tax " + (f"benefit {mil(-x['tax'])}" if x["tax"] < 0 else f"expense {mil(x['tax'])}") + f" / pre-tax {mil(x['pt'])}"
for p in PR:
    if p["q"] == 4:
        y = p["fy"]
        x, yy = IS[y]["rel"], f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": yy, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
                          "normalization_note": f"{yy} GAAP {usd(x['eps'])} (Q4 {yy} release" + (f"; {item(y)}" if y == 2013 else "") + ")",
                          "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} (Q4 {yy} release)",
                          "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": taxn(y, x)}

# ── the vintages ──
CYC = "enabling us to respond to the cyclical nature of our business"
IND = {2010: "The semiconductor industry is cyclical in nature and historically experiences periodic downturns", 2012: "The semiconductor industry is cyclical in nature and experiences periodic downturns"}
IND.update({2011: IND[2010], 2013: IND[2012]})
DEP = "Our business depends on the capital equipment expenditures of semiconductor manufacturers"
COMP = "The semiconductor capital equipment industry is characterized by rapid change and is highly competitive throughout the world"
DIV = "We currently have no plans to declare or pay cash dividends"
B10 = "is a leading supplier of wafer fabrication equipment and services to the worldwide semiconductor industry"
BIZ = {2010: B10, 2011: B10, 2012: "has enhanced its role as a leading supplier of wafer fabrication equipment and services to the worldwide semiconductor industry",
       2013: "is a global supplier of innovative wafer fabrication equipment and services to the semiconductor industry"}
AUTH = {2010: "on February 2, 2010, the Board of Directors authorized the resumption of the repurchase program",
        2011: "On September 10, 2010, the Board of Directors authorized the repurchase of up to an additional $250 million of Company common stock using our available cash",
        2012: "On December 14, 2011, the Board of Directors authorized the repurchase of up to $1.6 billion of our common stock in conjunction with the acquisition of Novellus, which replaces the previous repurchase authorizations",
        2013: "On April 22, 2013, the Board of Directors authorized the repurchase of up to $250 million of Company common stock"}
NOVQ = "Lam acquired Novellus Systems, Inc. (“Novellus”) on June 4, 2012"
LINE = {2010: "wafer fabrication equipment (etch and single-wafer clean)", 2012: "wafer fabrication equipment (deposition, etch and single-wafer clean)"}
LINE.update({2011: LINE[2010], 2013: LINE[2012]})
need("LR54", "With the acquisition of Novellus, we have expanded into the areas of thin-film deposition and surface preparation")
need("LR60", "including plasma etch, thin film deposition, photoresist strip, and wafer cleaning")
ENDS_ = {2010: "2010-06-27", 2011: "2011-06-26", 2012: "2012-06-24", 2013: "2013-06-30"}
DOC = {"LR18": "FY2007 10-K", "LR24": "FY2008 10-K", "LR31": "FY2009 10-K", **{s: f"FY{y} 10-K" for s, y in FYS.items()}}
W09 = V0["eps_excluded"]["2009"]
for s, y in FYS.items():
    doc, yy = f"FY{y} 10-K", f"FY{y % 100:02d}"
    known = [z for z in FYS if FYS[z] <= y]
    eps, rev, sh = dict(V0["eps_normalized"]), dict(V0["revenue_usd_b"]), dict(V0["diluted_shares_m"])
    es, rs, ss = dict(V0["eps_sources"]), dict(V0["revenue_sources"]), dict(V0["shares_sources"])
    for z in known:                     # each year from the latest 10-K that reports it
        for w, (e_, r_) in SEL5[z].items():
            if w != 2009:
                eps[str(w)], es[str(w)] = e_, z
            else:
                es[str(w)] = z
            rev[str(w)], rs[str(w)] = round(r_ / 1e6, 6), z
        for w, v in SH3[z].items():
            assert str(w) not in V0["diluted_shares_m"] or V0["diluted_shares_m"][str(w)] == v, (z, w, v)
            sh[str(w)], ss[str(w)] = v, z
    srt = lambda d: {k_: d[k_] for k_ in sorted(d, key=int)}
    eps, rev, sh, es, rs, ss = map(srt, (eps, rev, sh, es, rs, ss))
    assert set(rev) == set(sh) == {str(w) for w in range(2004, y + 1)} and set(eps) == set(rev) - {"2009"}
    x = IS[y]
    names = ("Korea", "Taiwan", "North America" if y > 2011 else "United States", "Japan", "Asia Pacific", "Europe")
    g3 = {n_: ints(row(s, n_, r"^Revenue:$", 3)) for n_ in names}
    assert [sum(v[i] for v in g3.values()) for i in (0, 1)] == [x["rev"], x["revp"]], (s, g3)
    qs = [BIZ[y], CYC, IND[y], DEP, COMP, DIV, AUTH[y], "The Company operates in one reportable business segment"] + ([NOVQ] if y == 2012 else [])
    for z in qs:
        need(s, z)
    assert "cloud" not in load(s).lower(), (s, "names the cloud: read it")
    t18 = [int(z[2:]) for z in dict.fromkeys([*es.values(), *ss.values()])]
    used = [s] + [z for z in sorted(set(es.values()) | set(ss.values()), key=lambda t_: int(t_[2:])) if z != s]
    listed = "; ".join(item(w) for w in range(2010, y + 1))
    v = {
        "published": PUB[s], "sources": used, "fy_label": yy, "kind": "CYCLICAL",
        "why": (f"Lam '{BIZ[y]}'" + (f" ('{NOVQ}')" if y == 2012 else "") + f". CYCLICAL on its own words: its outsourcing gives flexibility, '{CYC}'; '{IND[y]}' and '{DEP}'. '{COMP}' ({doc})"),
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {"2009": W09.replace("FY2009 10-K", DOC[es["2009"]]).replace("excluded as the latest year, it stays a gap after", "excluded in its own year, it is a gap in the history")},
        "eps_first_excluded": V0["eps_first_excluded"], "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): ENDS_[y], "2003": "2003-06-29"},
        "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(w) % 100:02d} {usd(e_)} ({DOC[es[w]]})" for w, e_ in eps.items())
                          + f"; no full-year figure without one-off items is published; the items listed from FY10 on, before tax: {listed}"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{yy} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{yy} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{taxn(y, x)} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": yy,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures and intangible assets {mil(x['capex'])}",
        "dividend_annual": 0.0, "dividend_note": f"none: '{DIV}' ({doc})",
        "cash_return_text": f"no dividend ('{DIV}', {doc}); on share repurchases: '{AUTH[y]}' ({doc})", "business_line": LINE[y],
        "groups": [[n_, round(z[0] / 1e6, 6), r1(pct(z[1], z[0]))] for n_, z in sorted(g3.items(), key=lambda t_: -t_[1][0])],
        "groups_basis": f"{yy} revenue by region ({doc}; one operating segment)", "company": "Lam Research Corporation", "exchange": "Nasdaq", "symbol": "LRCX",
        "pe_window_start": "2003-06-30"}
    if y >= 2012:                       # CLOUD is live from 2012-10-30, under the FY2012 10-K and every later one
        v["theme_reads"] = {"CLOUD": f"does not apply: the {doc} does not contain the word 'cloud', and Lam sells none of the products in that scope"}
    sheet["history_vintages"].append(v)

# ── guides in filings: a quarter's EPS once (words, display only), then revenue in the outlook the releases print from July 2013 ──
G11 = need("LR41", "The Company currently expects its earnings per share for the quarter ending March 27, 2011 to be $1.33, plus or minus $0.07 per share")
sheet["guides"].append({"fy": 2011, "published": PUB["LR41"], "source": "LR41", "doc": "8-K of January 26, 2011", "quarter": "Q3 FY11", "words": G11, "words_on": "the quarter's EPS", "words_short": "EPS"})
for s, nq, qm, mid, ship, gm, om, ep, prior, psrc in (
        ("LR59", "Q1 FY14", "September 2013", "$1 billion", "$1 billion", "44.0% plus or minus 1.0%", "14.0% plus or minus 1.5%", "$0.68 plus or minus $0.07, based on a diluted share count of 170 million", "Q1 FY13", "LR55"),
        ("LR61", "Q2 FY14", "December 2013", "$1.1 billion", "$1.125 billion", "46.0% plus or minus 1.0%", "18.5% plus or minus 1.0%", "$1.02 plus or minus $0.05, assuming a diluted share count of 174 million", "Q2 FY13", "LR56")):
    need(s, f"For the {qm} quarter, Lam is providing the following guidance on a non-GAAP basis")
    gq = need(s, f"Revenue of approximately {mid} plus or minus $30 million")
    for z in (f"Shipments of approximately {ship} plus or minus $30 million", f"Gross margin of approximately {gm}", f"Operating margin as a percent of revenue of approximately {om}", f"Earnings per share of approximately {ep}"):
        need(s, z)
    m_ = float(re.search(r"[\d.]+", mid)[0]) * 1e6
    lv = [int(m_ - 30000), int(m_ + 30000)]
    qn = next(p for p in PR if p["source"] == s)["quarter"]
    sheet["guides"].append({"fy": 2014, "published": PUB[s], "source": s, "doc": f"{qn} release", "quarter": nq, "level_stated": True, "level_k": lv, "prior_label": prior, "prior_sales_k": Q[prior]["sales"],
                            "prior_source": psrc, "yoy_pct": [r1(pct(Q[prior]["sales"], z)) for z in lv], "quote": gq, "quote_unit": "",
                            "display": f"shipments of about {ship}, gross margin {gm}, operating margin {om}, EPS {ep.split(',')[0]}, all but shipments non-GAAP, before the amortization of acquired intangible assets"})

# ── notes: share repurchases and company actions, each until the next 10-K ──
note = lambda s, topic, text: sheet["notes"].append({"published": PUB[s], "source": s, "topic": topic, "text": text})
note("LR34", "buyback", f"on February 2, 2010 the board '{need('LR34', 'authorized the resumption of repurchases of the Company’s common stock from the public market or in private purchases')}'")
note("LR38", "buyback", f"on September 10, 2010 '{need('LR38', 'its Board of Directors has authorized the repurchase of up to $250 million of the Company’s common stock')}'")
note("LR43", "action", f"on May 6, 2011 Lam announced '{need('LR43', 'the pricing of its private offering of $750 million in aggregate principal amount of convertible senior notes')}', due 2016 and 2018")
note("LR44", "action", f"on May 11, 2011 Lam '{need('LR44', 'completed the private offering of $450,000,000 aggregate principal amount of its 0.50% convertible notes due 2016')}' and '{need('LR44', '$450,000,000 aggregate principal amount of its 1.25% convertible notes due 2018')}'")
note("LR47", "buyback", f"on September 1, 2011 '{need('LR47', 'its Board of Directors has authorized an increase of $500 million in the Company’s previously announced program to repurchase its common stock, to an aggregate authorization of $750 million')}'")
note("LR49", "action", f"on December 14, 2011 Lam '{need('LR49', 'entered into a definitive merger agreement to acquire Novellus Systems, Inc. (NASDAQ: NVLS) in an all-stock transaction valued at approximately $3.3 billion')}', "
     f"'{need('LR49', '1.125 shares of Lam Research common stock for each share of Novellus')}'")
note("LR49", "buyback", f"on December 14, 2011 '{need('LR49', 'Lam announced a $1.6 billion common stock repurchase program')}', which '{need('LR49', 'replaces Lam’s existing share repurchase program')}'")
note("LR52", "action", f"on June 4, 2012 Lam '{need('LR52', 'has completed its merger with San Jose, Calif.-based Novellus Systems, Inc.')}'")
note("LR57", "buyback", f"the Q3 FY13 release: '{buy3}'")
note("LR58", "buyback", f"the Q3 FY13 10-Q: '{need('LR58', AUTH[2013])}'")

# ── prices: the 10-Ks' quarterly highs and lows against Yahoo's, as traded ──
QE = ["2008-06-29", "2008-09-28", "2008-12-28", "2009-03-29", "2009-06-28", "2009-09-27", "2009-12-27", "2010-03-28", "2010-06-27", "2010-09-26", "2010-12-26", "2011-03-27", "2011-06-26",
      "2011-09-25", "2011-12-25", "2012-03-25", "2012-06-24", "2012-09-23", "2012-12-23", "2013-03-31", "2013-06-30"]
assert all(p["period_end"] in QE or p["period_end"] == "2013-09-29" for p in PR)
diffs = []
for s, y in FYS.items():
    for j in (0, 1):                # the year, then the year before
        for i, n_ in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = row(s, n_ + " Quarter", r"^High \| Low$", 2, j)
            b = QE.index(ENDS_[y - j] if y - j > 2009 else "2009-06-28") - 3 + i
            ds = [z for z in DAYS if QE[b - 1] < z <= QE[b]]
            h_, l_ = (2, 2) if (s, j) == ("LR37", 0) else (0, 1)      # the FY2010 10-K gives FY2010's ranges of closes, the others of the day's prices
            diffs += [(max(PX[z][h_] for z in ds) / hi - 1, s, n_, j), (min(PX[z][l_] for z in ds) / lo - 1, s, n_, j)]
print(f"price checks: {len(diffs)} quarterly highs and lows against the 10-Ks; largest difference {max(abs(d[0]) for d in diffs) * 100:.2f}%", sorted(diffs, key=lambda d: -abs(d[0]))[:4])
assert max(abs(d[0]) for d in diffs) < 0.02

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the new checklist")
