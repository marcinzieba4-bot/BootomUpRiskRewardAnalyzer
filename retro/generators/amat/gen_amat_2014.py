#!/usr/bin/env python3
"""
Extend retro/facts/AMAT.json (Applied Materials, Inc., Nasdaq: AMAT, CIK 6951) with 2014-2017, asserting every 2008-2013 fact unchanged
(retro/README.md, "AMAT 2014-2017"). The readers and row helpers are gen_amat.py's and gen_amat_2010.py's own, taken from their source.

    python3 retro/tools/edgar.py index 6951 DIR
    python3 retro/tools/edgar.py fetch 6951 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/amat/gen_amat_2014.py DIR      # -> retro/facts/AMAT.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_amat_2010.py writes. To rebuild from
nothing, run gen_amat.py, gen_amat_2010.py, then this file. Every figure is read from its own row by label, every quotation is asserted word for
word. Asserted: sales less costs and every operating line add up; each year-ago and prior-quarter column equals that quarter's own release, but for
the differences listed in MOVED and PREV_MOVED; each 10-Q repeats its release; the quarters add to the year; each Q4 release agrees with the 10-K
after it, but for the income taxes of fiscal 2014; the 10-Ks repeat the earlier years; segments add to net sales; every line of the reconciliations
adds up; the 10-Ks' quarterly ranges of closes equal Yahoo's. No filing accepted after 2017-12-31 is read.

EPS stays U.S. GAAP: the company's non-GAAP figure still leaves out the amortization of purchased intangible assets, which recurs (the AVGO rule).
FY2014 to FY2017 pass the one-off test on their own Q4 releases (TEST below). FY2014 is $0.90 in the Q4 release and $0.87 in the 10-K.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_amat.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "gen_amat_2010.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_amat.py (constants)", "exec"))
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "1c6dbb076f12203cd8e2b4937b725b2e0e386fdcff72fe2f90e96dc5609da77e"
TK, TQ, REL, K8, X1 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "EX-99.1__*")
SRC = {
    "AT72": ("0000006951-14-000004", REL, "Q1 FY14 results (8-K)", "the Q1 FY14 print and the Q2 FY14 outlook"),
    "AT73": ("0001193125-14-065564", K8, "Form 8-K of February 24, 2014", "the clearance of the Tokyo Electron combination by the U.S. committee on foreign investment"),
    "AT74": ("0000006951-14-000011", REL, "Q2 FY14 results (8-K)", "the Q2 FY14 print and the Q3 FY14 outlook"),
    "AT75": ("0001193125-14-245433", K8, "Form 8-K of June 23, 2014", "the stockholders' vote on the Tokyo Electron combination"),
    "AT76": ("0001193125-14-281242", K8, "Form 8-K of July 28, 2014", "the merger notification refiled in China"),
    "AT77": ("0000006951-14-000024", REL, "Q3 FY14 results (8-K)", "the Q3 FY14 print and the Q4 FY14 outlook"),
    "AT78": ("0001193125-14-385974", K8, "Form 8-K of October 29, 2014", "the closing of the combination may slip into 2015"),
    "AT79": ("0000006951-14-000032", REL, "Q4 and full-year FY14 results (8-K)", "the Q4 FY14 print, the FY2014 figures and the Q1 FY15 outlook"),
    "AT80": ("0000006951-14-000037", TK, "FY2014 Form 10-K", "the FY2014 history vintage; the business, industry and dividend sentences"),
    "AT81": ("0001193125-15-018046", K8, "Form 8-K of January 23, 2015", "the review of the combination in China"),
    "AT82": ("0000006951-15-000004", REL, "Q1 FY15 results (8-K)", "the Q1 FY15 print and the Q2 FY15 outlook"),
    "AT83": ("0001193125-15-063847", K8, "Form 8-K of February 26, 2015", "the end date of the combination agreement extended"),
    "AT84": ("0001193125-15-147980", K8, "Form 8-K of April 27, 2015", "the Tokyo Electron combination terminated; the $3 billion repurchase program"),
    "AT85": ("0000006951-15-000011", REL, "Q2 FY15 results (8-K)", "the Q2 FY15 print and the Q3 FY15 outlook"),
    "AT86": ("0000006951-15-000022", REL, "Q3 FY15 results (8-K)", "the Q3 FY15 print and the Q4 FY15 outlook"),
    "AT87": ("0001193125-15-327460", K8, "Form 8-K of September 24, 2015", "the senior notes of September 24, 2015"),
    "AT88": ("0000006951-15-000030", REL, "Q4 and full-year FY15 results (8-K)", "the Q4 FY15 print, the FY2015 figures and the Q1 FY16 outlook"),
    "AT89": ("0000006951-15-000034", TK, "FY2015 Form 10-K", "the FY2015 history vintage; the business, industry and dividend sentences"),
    "AT90": ("0000006951-16-000037", REL, "Q1 FY16 results (8-K)", "the Q1 FY16 print and the Q2 FY16 outlook"),
    "AT91": ("0000006951-16-000044", REL, "Q2 FY16 results (8-K)", "the Q2 FY16 print and the Q3 FY16 outlook"),
    "AT92": ("0000006951-16-000055", REL, "Q3 FY16 results (8-K)", "the Q3 FY16 print, the Q4 FY16 outlook and the change of segments"),
    "AT93": ("0000006951-16-000059", TQ, "Q3 FY16 Form 10-Q", "the $2 billion repurchase program of June 2016"),
    "AT94": ("0000006951-16-000063", REL, "Q4 and full-year FY16 results (8-K)", "the Q4 FY16 print, the FY2016 figures and the Q1 FY17 outlook"),
    "AT95": ("0000006951-16-000068", TK, "FY2016 Form 10-K", "the FY2016 history vintage; the business, industry and dividend sentences"),
    "AT96": ("0000006951-17-000003", REL, "Q1 FY17 results (8-K)", "the Q1 FY17 print and the Q2 FY17 outlook"),
    "AT97": ("0001193125-17-106733", K8, "Form 8-K of March 31, 2017", "the senior notes of March 31, 2017"),
    "AT98": ("0000006951-17-000011", REL, "Q2 FY17 results (8-K)", "the Q2 FY17 print and the Q3 FY17 outlook"),
    "AT99": ("0000006951-17-000022", REL, "Q3 FY17 results (8-K)", "the Q3 FY17 print and the Q4 FY17 outlook"),
    "AT100": ("0000006951-17-000030", REL, "Q4 and full-year FY17 results (8-K)", "the Q4 FY17 print, the FY2017 figures and the Q1 FY18 outlook"),
    "AT101": ("0000006951-17-000038", TK, "FY2017 Form 10-K", "the FY2017 history vintage; the business, industry and dividend sentences"),
}
# read for the checks only: each 10-Q repeats its release
TENQ = {"AT72": "0000006951-14-000007", "AT74": "0000006951-14-000016", "AT77": "0000006951-14-000028", "AT82": "0000006951-15-000008", "AT85": "0000006951-15-000014",
        "AT86": "0000006951-15-000026", "AT90": "0000006951-16-000041", "AT91": "0000006951-16-000048", "AT92": "0000006951-16-000059", "AT96": "0000006951-17-000007",
        "AT98": "0000006951-17-000015", "AT99": "0000006951-17-000026"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "ROWS = {}\n"), "gen_amat.py (readers)", "exec"))
exec(compile(_part("# ── prices: the vendor's closes", "SOURCES = {}\n").replace('"2010-01-01"', '"2018-01-01"').replace('"2009-12-31"', '"2017-12-31"'), "gen_amat.py (prices)", "exec"))
assert all(ACC[v[0]][1] < "2018-01-01" for v in SRC.values()), "a filing accepted after 2017-12-31"

# ── the 2008-2013 sheet and the new sources; the helpers ──
exec(compile(_part("sheet = json.load(open(OUT", "ST, BS, RC = ", _s10), "gen_amat_2010.py (sheet, sources and rows)", "exec"))
exec(compile(_part("ST, BS, RC = ", "L = {", _s10), "gen_amat_2010.py (headings)", "exec"))
r1 = lambda x: round(x + 0.0, 1) + 0.0                 # no "-0.0"
L = {"sales": "Net sales", "cost": "Cost of products sold", "gp": r"Gross (?:margin|profit)", "rd": "Research, development and engineering", "ms": "Marketing and selling", "ga": "General and administrative",
     "gw": "Impairment of goodwill and intangible assets", "rs": "Restructuring charges and asset impairments", "der": r"(?:Loss \(gain\)|Gain) on derivatives associated with (?:announced|terminated) business combination",
     "oi": r"Income(?: \(loss\))? from operations", "pt": r"Income(?: \(loss\))? before income taxes", "tax": "Provision(?: \\(benefit\\))? for income taxes", "ni": r"Net income(?: \(loss\))?"}


def statement(sid, after=ST):
    """Every line of the income statement, column by column, in $ thousands; EPS and diluted shares."""
    out = {}
    assert unit(sid, after) == 1000
    for key, lab in L.items():
        v = row(sid, lab, after, optional=key in ("gw", "rs", "der"))
        out[key] = [int(round(x)) * 1000 for x in v] if v else None
    n = len(out["sales"])
    for key in ("gw", "rs", "der"):
        out[key] = out[key] or [0] * n
    out["sga"] = [a + b for a, b in zip(out["ms"], out["ga"])]
    both = row(sid, "Basic and diluted", after, optional=True)          # one line for both where they are equal
    out["eps"], out["sh"] = both or row(sid, "Diluted", after), row(sid, "Diluted", after, nth=0 if both else 1)
    for j in range(n):
        assert out["sales"][j] - out["cost"][j] == out["gp"][j], (sid, j, "gross margin")
        assert out["gp"][j] - out["rd"][j] - out["sga"][j] - out["gw"][j] - out["rs"][j] - out["der"][j] == out["oi"][j], (sid, j, "operating income")
        assert out["pt"][j] - out["tax"][j] == out["ni"][j] and abs(out["ni"][j] / 1000 / out["sh"][j] - out["eps"][j]) < 0.0065, (sid, j, "net income")
    return out


exec(compile(_part('ORD = {1: "first"', "Q = {}\n", _s10), "gen_amat_2010.py (quarter names)", "exec"))
Q = {}
for p in sheet["prints"][-8:]:
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_q"],
                           orders=re.search(r"new orders \$(\S+) against", p["activity_note"])[1], backlog=re.search(r"backlog \$(\S+) against", p["activity_note"])[1])
PR, RECON, FULL = [], {}, {}


def recon(sid, col, what="net income"):
    """The lines between reported and non-GAAP net or operating income of one column: [(label, $ thousands)]; they add up."""
    ls = lines(sid)
    i0 = next(i for i, x in enumerate(ls) if re.match(rf"Reported {what}(?: \(loss\))? - GAAP basis\d* \|", x))
    i1 = next(i for i in range(i0, len(ls)) if re.match(rf"Non-GAAP adjusted {what}(?: \(loss\))? \|", ls[i]))
    out = []
    for x in ls[i0:i1 + 1]:
        c = [y.strip() for y in x.split("|")]
        check(sid, x)
        out.append((re.sub(r" ?\d(?:, ?\d)*$", "", c[0]), int(round(val(c[1 + col]))) * 1000))
    assert abs(sum(v for _, v in out[:-1]) - out[-1][1]) <= 1000, (sid, col, "the reconciliation does not add up", out)
    return out


def orders_of(sid):
    """New orders of the quarter, the one before and the one a year before in $ millions; None where the release gives none."""
    for x in lines(sid):
        c = [y.strip() for y in x.split("|")]
        if c[0] == "Consolidated" and len(c) == 10:
            check(sid, x)
            v = [val(y) for y in c[1:]]
            return [v[0], v[3], v[6]]
        if c[0] == "New orders" and len(c) > 5:
            check(sid, x)
            return [val(y) for y in c[1:4]]
    assert not re.search(r"new orders", load(sid), re.I), sid
    return None


AMORT = "Certain items associated with acquisitions"
low = lambda a: a[0].lower() + a[1:]


def listed(sid, col):
    """The items that the reconciliation of operating income lists for one column, the recurring amortization aside, in words."""
    z = [(low(a), v) for a, v in recon(sid, col, "operating income")[1:-1] if v and not a.startswith(AMORT)]
    return ", ".join(f"{a} {mil(v)}" for a, v in z)


def add_print(q, end, backlog_b, backlog_quote, quote, extra_margin="", extra_sales=""):
    s = next(k_ for k_, v in SRC.items() if v[2].startswith(q + " ") or v[2].startswith(f"Q4 and full-year {q[3:]} ") and q[1] == "4")
    n, y = int(q[1]), 2000 + int(q[-2:])
    old, prev = Q[f"Q{n} FY{(y - 1) % 100:02d}"], Q[f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"]
    x = statement(s)
    j = next(j for j in range(1, len(x["sales"])) if x["sales"][j] == old["sales"])      # the year-ago column: the third where the release prints the quarter before too
    if j == 2:
        d_ = [k_ for k_ in ("sales", "gp", "oi", "rd", "eps") if x[k_][1] != prev[k_]]
        assert d_ == PREV_MOVED.get(q, []), (q, "the quarter before", d_)
    me = {k_: x[k_][0] for k_ in ("sales", "gp", "oi", "rd", "sga", "rs", "gw", "der", "pt", "tax", "ni", "eps", "sh")}
    yo = {k_: x[k_][j] for k_ in ("sales", "gp", "oi", "rd", "sga", "rs", "gw", "der", "eps")}
    diff = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga", "eps") if yo[k_] != old[k_]]
    assert diff == MOVED.get(q, []), (q, "the year-ago column differs from that quarter's own release", diff, yo, old)
    b = lambda lab: int(round(row(s, lab, BS)[0])) * 1000
    assert unit(s, BS) == 1000
    me.update(source=s, inv=b("Inventories"), cash=b("Cash and cash equivalents"), sti=b("Short-term investments"), lti=b("Long-term investments"), ltd=b(r"Long-term debt1?"))
    std = b("Short-term debt") if any(z.startswith("Short-term debt |") for z in lines(s)) else 0
    me["debt"] = me["ltd"] + std
    if s in TENQ:                                # the 10-Q repeats the release
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        keep = {k_: list(v) for k_, v in CHECK.items()}
        z = statement("Q" + s, r"^(?:UNAUDITED )?CONSOLIDATED CONDENSED STATEMENTS OF OPERATIONS$")
        d = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga", "der", "pt", "ni", "eps") if z[k_][0] != me[k_]]
        assert d == TENQ_MOVED.get(q, []) and int(row("Q" + s, "Inventories", BS)[0]) * 1000 == me["inv"], (q, "the 10-Q differs", d, z["sga"], me["sga"])
        CHECK.clear(), CHECK.update(keep)
        del SRC["Q" + s]
    form = lambda v: f"{v / 1000:.2f}B" if v >= 1000 else f"{v:.0f}M"
    o = orders_of(s)
    me["orders"], me["backlog"] = form(o[0]) if o else None, backlog_b
    if o:
        assert form(o[1]) == prev["orders"] and form(o[2]) == old["orders"], (q, o, prev["orders"], old["orders"])
    if backlog_quote:
        need(s, backlog_quote)
        assert f"${backlog_b[:-1]} billion" in backlog_quote, (q, backlog_quote)
    else:
        assert backlog_b is None and not re.search(r"backlog", load(s), re.I), (q, "the release has a backlog")
    Q[q] = me
    rc = RECON[q] = recon(s, 0)
    assert rc[0][1] == me["ni"] and rc[1][0] == AMORT, (q, rc[:2])
    need(s, "amortization of purchased intangible assets")
    co = row(s, "Non-GAAP adjusted earnings per diluted share")[0]
    r_ = dict(sales_k=me["sales"], sales_prior_k=yo["sales"], sales_prev_q_k=prev["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=yo["gp"], op_income_k=me["oi"], op_income_prior_k=yo["oi"],
              rd_k=me["rd"], rd_prior_k=yo["rd"], sga_k=me["sga"], sga_prior_k=yo["sga"], inventory_k=me["inv"], inventory_prior_k=old["inv"])
    m = lambda a, b_: a / b_ * 100
    ox, ox0, sg = me["rd"] + me["sga"], yo["rd"] + yo["sga"], pct(yo["sales"], me["sales"])
    gm, gm0, om, om0 = m(me["gp"], me["sales"]), m(yo["gp"], yo["sales"]), m(me["oi"], me["sales"]), m(yo["oi"], yo["sales"])
    a_, b_ = listed(s, 0), listed(s, j)
    mn = "margins as reported; the operating margin is " + (f"after the items that the reconciliation lists beside the amortization of purchased intangible assets ({a_})" if a_ else
         "with no listed item beside the amortization of purchased intangible assets") + (f", the year-ago one after {b_}" if b_ else "") + extra_margin
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    m_ = re.search(r"SANTA CLARA, Calif\., (\w+?)\.? (\d+), (20\d\d) [—-]", load(s))
    assert t.hour >= 16 and dt.datetime.strptime(f"{m_[1][:3]} {m_[2]} {m_[3]}", "%b %d %Y").date() == t.date(), (s, m_[0], t)
    check(s, m_[0])
    pb, bn = prev["backlog"], backlog_b
    act_ = (f"new orders ${me['orders']} against ${prev['orders']} the quarter before" if o else "the release gives no new orders") + (
        f"; backlog ${bn} against ${pb}" if bn and pb else f"; backlog ${bn}" if bn else "; the release gives no backlog")
    PR.append({
        "quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
        "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": end, "raw": r_,
        "extra_sources": [z for z in dict.fromkeys((old["source"], prev["source"])) if z != s],
        "sales_b": round(me["sales"] / 1e6, 4), "sales_pct": r1(sg), "seq_pct": r1(pct(prev["sales"], me["sales"])),
        "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
        "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - sg), "inventory_b": round(me["inv"] / 1e6, 4), "inventory_pct": r1(pct(old["inv"], me["inv"])),
        "inventory_gap_pp": r1(pct(old["inv"], me["inv"]) - sg), "inventory_note": f"inventories {mil(me['inv'])} against {mil(old['inv'])} a year earlier",
        "eps_q": me["eps"], "eps_q_prior": yo["eps"], "eps_note": (f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(yo['eps'])} a year earlier (the company's non-GAAP {usd(co)} also leaves out the "
                                                                    "amortization of purchased intangible assets, so it is not used)"),
        "margin_note": mn, "sales_note": f"{mil(me['sales'])} against {mil(yo['sales'])} a year earlier and {mil(prev['sales'])} the quarter before{extra_sales}",
        "diluted_shares_m": round(me["sh"], 3), "cash_text": f"cash and investments of {mil(me['cash'] + me['sti'] + me['lti'])} ({mil(me['lti'])} of it long-term)", "debt_note": f"debt {mil(me['debt'])}",
        "activity_note": act_, "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "outlook": need(s, quote)})
    if n == 4:
        k_ = next(j_ for j_ in range(2, len(x["sales"])) if x["sales"][j_] > 2 * me["sales"])
        FULL[y] = {a: x[a][k_] for a in ("sales", "gp", "oi", "pt", "tax", "ni", "eps", "sh")} | {"prior": x["sales"][k_ + 1], "recon": recon(s, k_), "source": s,
                                                                                               "company": row(s, "Non-GAAP adjusted earnings per diluted share")[k_]}


# From fiscal 2015 the releases fold restructuring into general and administrative costs and, from Q2 FY15, print the gain or loss on the derivatives of
# the Tokyo Electron combination on a line of its own: the year-ago selling and administrative costs move, operating income does not. The FY2014 10-K
# raised the income taxes of the year by $34M after the Q4 FY14 release: Q4 FY14 EPS is $0.21 from then on, not $0.23
MOVED = {"Q1 FY15": ["sga"], "Q2 FY15": ["sga"], "Q3 FY15": ["sga"], "Q4 FY15": ["sga", "eps"], "Q1 FY16": ["sga"]}
PREV_MOVED = {"Q1 FY15": ["eps"]}
TENQ_MOVED = {"Q1 FY15": ["sga", "der"]}           # the 10-Q prints the $78M gain on derivatives on its own line, the release inside general and administrative costs
W14 = "; the quarter has 14 weeks (October 26, 2015 to January 31, 2016), the year-ago one 13"
W13 = "; the quarter has 13 weeks, the year-ago one 14"
add_print("Q1 FY14", "2014-01-26", "2.44B", "Backlog grew 3 percent to $2.44 billion", "This performance reflects healthy investment by our semiconductor and display customers and major technology trends that are playing to our strengths in precision materials engineering.")
add_print("Q2 FY14", "2014-04-27", "2.74B", "Backlog grew 12 percent sequentially to $2.74 billion", "Applied gained 1.4 points of wafer fab equipment market share in 2013 as we enabled major technology inflections for our customers",
          extra_margin="; the gross margin 'included the benefit of non-recurring items equivalent to approximately 50 basis points'")
need("AT74", "gross margin included the benefit of non-recurring items equivalent to approximately 50 basis points")
add_print("Q3 FY14", "2014-07-27", "2.97B", "Applied's backlog grew 9 percent sequentially to $2.97 billion", "With these actions, we have improved our operating margins for seven quarters in a row and are making substantial progress towards our long-term financial model.")
add_print("Q4 FY14", "2014-10-26", "2.92B", "Applied's backlog declined 2 percent sequentially to $2.92 billion", "We are making our largest gains in areas of the market that are growing the fastest, including etch and deposition, and we carry positive momentum into 2015.")
add_print("Q1 FY15", "2015-01-25", "2.78B", "Applied's backlog declined by 5 percent to $2.78 billion", "Major technology inflections in semiconductor and display are creating new growth opportunities for Applied’s precision materials engineering products and services",
          extra_margin="; general and administrative costs are printed after that gain on derivatives")
add_print("Q2 FY15", "2015-04-26", "2.78B", "Applied's backlog remained essentially flat at $2.78 billion", "Applied posted our highest quarterly revenue in the past three years and earnings near the top of our guidance range")
add_print("Q3 FY15", "2015-07-26", "3.10B", "Applied's backlog grew 11 percent sequentially to $3.10 billion", "Our highly differentiated materials engineering products help customers accelerate major technology inflections including 3D NAND, and this quarter we generated the highest flash memory orders in our history.",
          extra_margin="; the charges are '$34 million of inventory charges and $17 million of restructuring charges and asset impairments related to cost reductions in the solar business'")
need("AT86", "$34 million of inventory charges and $17 million of restructuring charges and asset impairments related to cost reductions in the solar business")
add_print("Q4 FY15", "2015-10-25", "3.14B", "Applied's backlog remained essentially flat at $3.14 billion", "We have positioned the company for sustainable profitable growth and we are winning share, growing our service business and expanding our available market.")
add_print("Q1 FY16", "2016-01-31", "3.11B", "Applied's backlog decreased 1% to $3.11 billion", "we see strong demand for our semiconductor, display and service businesses", extra_sales=W14)
add_print("Q2 FY16", "2016-05-01", "4.17B", "Applied's backlog increased 34 percent to $4.17 billion", "We are making significant progress with our strategy in semiconductor, display and service, and have a great pipeline of differentiated products that will fuel future growth.")
add_print("Q3 FY16", "2016-07-31", "4.95B", "Applied's backlog increased 19 percent to $4.95 billion", "We are in the early stages of large, multi-year industry inflections that are driving our business today and creating new opportunities for future growth.")
add_print("Q4 FY16", "2016-10-30", "4.58B", "Applied's backlog decreased 7 percent from the prior quarter to $4.58 billion", "In fiscal 2016, we grew orders, revenue, and earnings to the highest levels in the company’s history")
add_print("Q1 FY17", "2017-01-29", None, None, "Our inflection-focused innovation strategy is delivering results and we are increasingly confident that we can maintain our trajectory of sustainable growth and raise the ceiling on our performance.", extra_sales=W13)
add_print("Q2 FY17", "2017-04-30", None, None, "Across the company we have tremendous momentum as our markets are strong and getting stronger, and we’re sustainably growing faster than these markets by expanding our served opportunity and gaining share.")
add_print("Q3 FY17", "2017-07-30", None, None, "Our markets are growing with a broader set of demand drivers, and the breadth of Applied’s technology enables us to play a larger and more valuable role")
add_print("Q4 FY17", "2017-10-29", "6.03B", "record year-end backlog of $6.03 billion, up 32% year over year", "Fiscal 2017 was a record-breaking year for the company.")
assert (dt.date(2016, 1, 31) - dt.date(2015, 10, 25)).days == 98 and (dt.date(2017, 1, 29) - dt.date(2016, 10, 30)).days == 91

YEAR = {"AT80": 2014, "AT89": 2015, "AT95": 2016, "AT101": 2017}
DOC = {s: f"FY{y} 10-K" for s, y in YEAR.items()}
IS = {}
FIX14 = "Fiscal 2014 amount differs from the unaudited consolidated financial statements included in Applied’s press release issued on November 13, 2014, reflecting an increase to provision for income taxes of $34 million and a decrease to earnings per diluted share of $0.03."
need("AT80", FIX14)
for s, y in YEAR.items():
    z, f = statement(s, r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"), FULL[y]
    IS[y] = z
    d_ = [key for key in ("sales", "gp", "oi", "pt", "tax", "ni", "eps", "sh") if z[key][0] != f[key]]
    assert d_ == (["tax", "ni", "eps"] if y == 2014 else []), (y, "the 10-K differs from the Q4 release", d_)
    if y == 2014:
        assert (z["tax"][0] - f["tax"], z["ni"][0] - f["ni"], f["eps"], z["eps"][0]) == (34000, -34000, 0.90, 0.87)
    for key in ("sales", "gp", "oi"):
        t_ = sum(Q[f"Q{i} FY{y % 100:02d}"][key] for i in (1, 2, 3, 4))
        assert abs(t_ - z[key][0]) <= 1001, (y, key, t_, z[key][0])
    for d_ in (1, 2):                                        # the 10-Ks repeat the earlier years
        if y - d_ in IS:
            assert all(z[key][d_] == IS[y - d_][key][0] for key in ("sales", "gp", "oi", "pt", "ni", "eps")), (y, d_)
        else:
            assert abs(z["sales"][d_] - sheet["history_vintages"][-1]["revenue_usd_b"][str(y - d_)] * 1e6) <= 501 and z["eps"][d_] == {2012: 0.09, 2013: 0.21}[y - d_], (y, d_)
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    z["ocf"], z["capex"] = int(row(s, "Cash provided by operating activities", cf, 3)[0]) * 1000, -int(row(s, "Capital expenditures", cf, 3)[0]) * 1000
assert [IS[y]["eps"][0] for y in (2014, 2015, 2016, 2017)] == [0.87, 1.12, 1.54, 3.17]

# ── TEST: the one-off test and its mirror on the reconciliation of each Q4 release, after tax (gen_amat_2010.py's measure): the single tax line shared pro
# rata over the items before tax, listed tax items whole, the recurring amortization aside ──
TEST = {}
for y, f in FULL.items():
    rc = f["recon"]
    assert rc[0][1] == f["ni"], (y, rc[0], f["ni"])
    body = rc[1:-1]
    is_tax, is_rec, is_ti = (lambda a: a.startswith("Income tax effect")), (lambda a: a == AMORT), (lambda a: re.match(r"Reinstatement|Resolution", a))
    line, rec, ti = (sum(v for a, v in body if g(a)) for g in (is_tax, is_rec, is_ti))
    one = [(a, v) for a, v in body if not (is_tax(a) or is_rec(a) or is_ti(a)) and v]
    pre = sum(v for _, v in one)
    after = pre + line * pre / (pre + rec) + ti
    TEST[y] = dict(items=one, tax_items=ti, pre=pre, after=after, eps=f["eps"], without=(f["ni"] + after) / 1000 / f["sh"], share=f["ni"] / (f["ni"] + after), company=f["company"])
    print(f"FY{y} one-off test: reported {usd(f['eps'])}, one-offs {mil(pre)} before tax and {mil(round(after / 1000) * 1000)} after, EPS without them {usd(TEST[y]['without'])}, "
          f"reported at {TEST[y]['share'] * 100:.0f}%, the company's {usd(f['company'])}", one, ti)
assert all(0.8 < t_["share"] < 1.25 for t_ in TEST.values()) and [t_["company"] for t_ in TEST.values()] == [1.07, 1.19, 1.75, 3.25]


def fya(y):
    f = FULL[y]
    q4 = f"Q4 FY{y % 100:02d} release"
    return {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": f["eps"], "revenue_usd_b": round(f["sales"] / 1e6, 6), "diluted_shares_m": round(f["sh"], 3),
            "normalization_note": f"FY{y % 100:02d} GAAP {usd(f['eps'])} ({q4})",
            "op_margin": margin(f["oi"], f["sales"]), "op_margin_note": f"FY{y % 100:02d} income from operations {mil(f['oi'])} / net sales {mil(f['sales'])} ({q4})",
            "pretax_margin": margin(f["pt"], f["sales"]), "pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(f['pt'])} / net sales {mil(f['sales'])} ({q4})",
            "gross_margin": margin(f["gp"], f["sales"]), "sales_growth": r1(pct(f["prior"], f["sales"])), "tax_rate": round(f["tax"] / f["pt"], 4),
            "tax_note": f"FY{y % 100:02d} income taxes {mil(f['tax'])} / pre-tax {mil(f['pt'])}"}


for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])

# ── the vintages ──
exec(compile(_part("def says(sid, *texts):", "BIZ = {", _s10), "gen_amat_2010.py (says)", "exec"))
BIZ = {"AT80": "provides manufacturing equipment, services and software to the global semiconductor, flat panel display, solar photovoltaic (PV) and related industries",
       "AT89": "provides manufacturing equipment, services and software to the global semiconductor, display, solar photovoltaic (PV) and related industries",
       "AT95": "provides manufacturing equipment, services and software to the global semiconductor, display and related industries",
       "AT101": "provides manufacturing equipment, services and software to the semiconductor, display and related industries"}
CYC = {"AT80": ["Applied’s business is cyclical, based on capital equipment investment by major semiconductor, flat panel display, solar PV and other manufacturers", "Each of Applied’s businesses is subject to cyclical industry conditions"],
       "AT89": ["Applied’s business is based on capital equipment investments by major semiconductor, display, solar PV and other manufacturers, and is subject to cyclical industry conditions",
                "These industries historically have been cyclical due to sudden changes in customers’ requirements for new manufacturing capacity and advanced technology"],
       "AT95": ["These industries historically have been cyclical and are subject to volatility and sudden changes in customer requirements for new manufacturing capacity and advanced technology",
                "Each of Applied’s businesses is subject to variable industry conditions"],
       "AT101": ["Applied’s industries historically have been cyclical, and are subject to volatility and sudden changes in customer requirements for new manufacturing capacity and advanced technology",
                 "Each of Applied’s businesses is subject to variable industry conditions"]}
COMP = "The industries in which Applied operates are highly competitive and characterized by rapid technological change"
KEEP = {"AT80": "Applied currently anticipates that it will continue to pay cash dividends on a quarterly basis in the future", **dict.fromkeys(("AT89", "AT95", "AT101"), "Applied currently anticipates that cash dividends will continue to be paid on a quarterly basis")}
RATE = {"AT80": "During fiscal 2014, Applied’s Board of Directors declared four quarterly cash dividends of $0.10 per share each",
        "AT89": "During each of fiscal 2015 and 2014, Applied's Board of Directors declared four quarterly cash dividends of $0.10 per share",
        "AT95": "During each of fiscal 2016, 2015, and 2014, Applied’s Board of Directors declared four quarterly cash dividends in the amount of $0.10 per share",
        "AT101": "During each of fiscal 2017, 2016 and 2015, Applied’s Board of Directors declared four quarterly cash dividends in the amount of $0.10 per share"}
AUTH = {"AT80": ["On March 5, 2012, Applied's Board of Directors approved a stock repurchase program authorizing up to $3.0 billion in repurchases over the next three years ending in March 2015",
                 "Applied did not repurchase any shares of its common stock during fiscal 2014", "At October 26, 2014, $1.6 billion remained available for future stock repurchases under this repurchase program"],
        "AT89": ["On April 26, 2015, Applied's Board of Directors approved a common stock repurchase program authorizing up to $3.0 billion in repurchases over the three years ending April 2018",
                 "At October 25, 2015, $1.7 billion remained available for future stock repurchases under this repurchase program"],
        "AT95": ["On June 9, 2016, Applied’s Board of Directors approved a new common stock repurchase program authorizing up to $2.0 billion in repurchases, which followed the completion of a $3.0 billion common stock repurchase program approved on April 26, 2015",
                 "At October 30, 2016, $1.8 billion remained available for future stock repurchases under the new repurchase program"],
        "AT101": ["In September 2017, Applied’s Board of Directors approved an additional common stock repurchase program authorizing up to an additional $3.0 billion in repurchases",
                  "At October 29, 2017, $3.6 billion remained available for future stock repurchases under these repurchase programs"]}
SEG = {"AT80": ["Silicon Systems Group", "Applied Global Services", "Display", "Energy and Environmental Solutions"], "AT89": ["Silicon Systems", "Applied Global Services", "Display", "Energy and Environmental Solutions"],
       "AT95": ["Semiconductor Systems", "Applied Global Services", "Display and Adjacent Markets", "Corporate and Other"]}
SEG["AT101"] = SEG["AT95"]
LINE = {"AT80": "equipment, services and software to make semiconductor chips, flat panel displays and solar cells", "AT89": "equipment, services and software to make semiconductor chips, displays and solar cells",
        "AT95": "equipment, services and software to make semiconductor chips and displays", "AT101": "equipment, services and software to make semiconductor chips and displays"}
FYE = {2014: "2014-10-26", 2015: "2015-10-25", 2016: "2016-10-30", 2017: "2017-10-29"}
has = lambda s, w: len(re.findall(w, load(s), re.I))
assert [has(s, r"\bcloud") for s in YEAR] == [1, 3, 3, 3]
assert not any(has(s, r"e-?commerce|electronic commerce|online (?:shop|retail)|\bstreaming\b|decarboni") for s in YEAR)
assert [has(s, "climate change") for s in YEAR] == [1, 1, 0, 0] and not any(has(s, r"\bcarbon (?:dioxide|emission|price|tax)|fossil|\bcoal\b|\bcrude\b") for s in YEAR), "a new word on the energy transition"
RISK = "the adoption of cloud-based memory storage particularly for mobility products, and the associated inhibiting effect on NAND bit growth rates"
ACCT = "In April 2015, the FASB issued authoritative guidance for customers about whether a cloud computing arrangement includes a software license"
SUN = "the variability and uncertainty of government energy policies and their effect in influencing the rate of growth of the solar PV market"
for s in ("AT89", "AT95", "AT101"):                       # every mention of the cloud stands in the paragraph on that accounting rule
    para = [x for x in lines(s) if re.search(r"\bcloud", x, re.I)]
    assert len(para) == 1 and ACCT in para[0], (s, len(para))
no_word = lambda s, w: f"is not read as Applied's: the {DOC[s]} does not contain the word"
READS = {}
for s in YEAR:
    READS[s] = {"CLOUD": (f"is not read as Applied's: in a list of risks the {DOC[s]} names '{need(s, RISK)}', a matter of how much memory its customers sell, and nothing in it displaces the equipment that Applied makes" if s == "AT80" else
                          f"is not read as Applied's: the {DOC[s]} uses the word only in a paragraph on an accounting rule for customers of cloud services"),
                "ECOMMERCE": no_word(s, "e-commerce"), "STREAMING": no_word(s, "streaming")}
    if s != "AT80":
        READS[s]["ENERGY_TRANSITION"] = (f"is not read as Applied's: the {DOC[s]} names climate change once, among the rules on its own operations ('{need(s, 'such as those related to climate change')}'), and '{need(s, SUN)}', a market that Applied supplies" if s == "AT89" else
                                         f"is not read as Applied's: the {DOC[s]} does not name climate change, and speaks of emissions where one of its products helps to '{need(s, 'meet Environmental Protection Agency reporting regulations for greenhouse gas emissions')}'")
VINT, before = [], sheet["history_vintages"][-1]


def segments(s, total):
    """The segments' net sales in the segment note: consecutive rows that add to net sales, the latest year first."""
    ls, found = lines(s), []
    for i in range(len(ls) - 3):
        c = [[y_.strip() for y_ in ls[i + k_].split("|")] for k_ in range(4)]
        if [x[0] for x in c] == SEG[s] and all(len(x) >= 6 and all(CELL.match(y_) and "%" not in y_ for y_ in x[1:]) for x in c):
            v = [int(val(x[1])) * 1000 for x in c]
            found.append((sum(v), v, [ls[i + k_] for k_ in range(4)]))
    out = []
    for want in total:
        t_, v, rows = next(z for z in found if z[0] == want)
        for x in rows:
            check(s, x)
        out.append(v)
    return out


NAMES = {"AT18": "FY2007 10-K", "AT25": "FY2008 10-K", "AT36": "FY2009 10-K", "AT45": "FY2010 10-K", "AT54": "FY2011 10-K", "AT62": "FY2012 10-K", "AT70": "FY2013 10-K", **DOC}
for s, y in YEAR.items():
    doc, z = DOC[s], IS[y]
    cut = lambda d_: {k_: v for k_, v in d_.items() if int(k_) > y - 10}
    eps, rev, sh, es, rs, ss, exc = (cut(before[f]) for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "revenue_sources", "shares_sources", "eps_excluded"))
    five = row(s, "Net sales", r"^Fiscal Year\(1\) \|", 5)          # the five-year table, for the two years the statement no longer holds
    for d_ in range(5):
        yy = str(y - d_)
        v = z["sales"][d_] if d_ < 3 else five[d_] * 1000
        assert five[d_] * 1000 == v and (yy not in rev or abs(rev[yy] * 1e6 - v) <= 501), (s, yy, v)
        rev[yy], rs[yy] = round(v / 1e6, 6), s
        if d_ < 3:
            es[yy], ss[yy], sh[yy] = s, s, round(z["sh"][d_], 3)
            if yy not in exc:
                assert z["eps"][d_] > 0
                eps[yy] = z["eps"][d_]
    srt = lambda d_: {k_: d_[k_] for k_ in sorted(d_, key=int)}
    eps, rev, sh, es, rs, ss, exc = map(srt, (eps, rev, sh, es, rs, ss, exc))
    assert len(rev) == len(sh) == 10 and set(eps) | set(exc) == set(rev) and not set(eps) & set(exc), (s, eps, exc)
    seg = segments(s, z["sales"][:2])
    v_ = {
        "published": PUB[s], "sources": list(dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()) | set(rs.values()) | {"AT43", "AT61", "AT69"}, key=lambda t_: int(t_[2:])))),
        "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": f"Applied '{says(s, BIZ[s])}'. CYCLICAL on its own words: '" + "'; '".join(says(s, c) for c in CYC[s]) + f"'. '{says(s, COMP)}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": exc, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): FYE[y]},
        "normalization": ("diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAMES[es[yy]]})" for yy, e in eps.items())
                          + ("; the Q4 FY14 release gave FY14 $0.90, before $34M more of income taxes" if s == "AT80" else "")
                          + "; from FY06 the company's own figures also leave out the amortization of purchased intangible assets, so they are not used"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(z["oi"][0], z["sales"][0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations {mil(z['oi'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_pretax_margin": margin(z["pt"][0], z["sales"][0]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(z['pt'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_gross_margin": margin(z["gp"][0], z["sales"][0]), "prev_fy_sales_growth": r1(pct(z["sales"][1], z["sales"][0])),
        "tax_rate": round(z["tax"][0] / z["pt"][0], 4), "tax_note": f"FY{y % 100:02d} income taxes {mil(z['tax'][0])} / pre-tax {mil(z['pt'][0])} ({doc})",
        "fcf_b": round((z["ocf"] - z["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"cash provided by operating activities {mil(z['ocf'])} less capital expenditures {mil(z['capex'])}",
        "dividend_annual": 0.4, "dividend_note": f"$0.10 a quarter: '{says(s, RATE[s])}' ({doc})",
        "cash_return_text": f"a dividend of $0.10 a quarter ('{says(s, KEEP[s])}', {doc}); on share repurchases: " + "; ".join(f"'{says(s, a)}'" for a in AUTH[s]) + f" ({doc})",
        "business_line": LINE[s],
        "groups": [[n_, round(a / 1e6, 6), r1(pct(b_, a))] for a, b_, n_ in sorted(zip(seg[0], seg[1], SEG[s]), reverse=True)], "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})",
        "company": "Applied Materials, Inc.", "exchange": "Nasdaq", "symbol": "AMAT", "pe_window_start": None, "theme_reads": READS[s]}
    says(s, "fiscal year ends on the last Sunday in October")
    VINT.append(v_)
    before = v_

# ── the outlooks: next quarter's net sales as a change on the quarter before to Q4 FY16, in dollars from the Q4 FY16 release; fiscal years in words ──
exec(compile(_part("def words(s, fy, doc, quarter, text):", 'NG = "The company expects', _s10), "gen_amat_2010.py (guides)", "exec"))


def level(s, quarter, lo, hi, text, display):
    """A range in dollars, read against the year-ago quarter (the NVDA level rule)."""
    fy, n = 2000 + int(quarter[-2:]), int(quarter[1])
    pq, pr = f"Q{(n - 2) % 4 + 1} FY{(fy - (n == 1)) % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    assert Q[pq]["source"] == s and [float(x) for x in re.findall(r"\$(\d\.\d+) billion", need(s, text))] == [lo, hi]
    lv = [round(lo * 1e6), round(hi * 1e6)]
    return {"fy": fy, "published": PUB[s], "source": s, "doc": f"{pq} release", "quarter": quarter, "level_stated": True, "level_k": lv, "prior_label": pr, "prior_sales_k": Q[pr]["sales"],
            "prior_source": Q[pr]["source"], "yoy_pct": [r1(pct(Q[pr]["sales"], x)) for x in lv], "quote": text, "display": display}


E = "Non-GAAP adjusted diluted EPS is expected to be in the range of "
exp = lambda n, y, t: f"For the {ORD[n]} quarter of fiscal {y}, Applied expects net sales to be {t}"
dol = lambda n, y, a, b: f"In the {ORD[n]} quarter of fiscal {y}, Applied expects net sales to be in the range of ${a} billion to ${b} billion"
GUIDES = [
    seq("AT72", "Q2 FY14", [3, 10], exp(2, 2014, "up 3 percent to 10 percent from the previous quarter."), eps_words("AT72", E + "25 cents to 29 cents")),
    seq("AT74", "Q3 FY14", [-5, 0], exp(3, 2014, "in the range of flat to down 5 percent from the previous quarter"), eps_words("AT74", E + "$0.25 to $0.29")),
    seq("AT77", "Q4 FY14", [-3, 3], exp(4, 2014, "approximately flat, plus or minus three percent as compared to the previous quarter"), eps_words("AT77", E + "$0.25 to $0.29")),
    seq("AT79", "Q1 FY15", [0, 5], exp(1, 2015, "in the range of flat to up 5 percent from the previous quarter."), eps_words("AT79", E + "$0.25 to $0.29")),
    words("AT79", 2015, "Q4 FY14 release", "FY2015", "we carry positive momentum into 2015"),
    seq("AT82", "Q2 FY15", [0, 2], exp(2, 2015, "in the range of flat to up a couple of percentage points from the previous quarter."), "'a couple' is read as two; " + eps_words("AT82", E + "$0.26 to $0.30")),
    seq("AT85", "Q3 FY15", [2, 6], exp(3, 2015, "in the range of up 2 percent to up 6 percent from the previous quarter"), eps_words("AT85", E + "$0.31 to $0.35")),
    seq("AT86", "Q4 FY15", [-7, 0], exp(4, 2015, "in the range of flat to down 7 percent from the previous quarter"), eps_words("AT86", "non-GAAP adjusted diluted EPS is expected to be in the range of $0.27 to $0.31")),
    seq("AT88", "Q1 FY16", [-9, -2], exp(1, 2016, "down 2 percent to 9 percent sequentially."), eps_words("AT88", E + "$0.23 to $0.27")),
    seq("AT90", "Q2 FY16", [5, 10], exp(2, 2016, "up 5 percent to 10 percent sequentially."), eps_words("AT90", E + "$0.30 to $0.34")),
    words("AT90", 2016, "Q1 FY16 release", "FY2016", "We are maintaining a positive outlook for 2016"),
    seq("AT91", "Q3 FY16", [14, 18], "In the third quarter of fiscal 2016, Applied expects net sales to be up 14 percent to 18 percent sequentially.", eps_words("AT91", E + "$0.46 to $0.50")),
    words("AT91", 2016, "Q2 FY16 release", "FY2016", "we expect to deliver record earnings in fiscal 2016"),
    seq("AT92", "Q4 FY16", [15, 19], "In the fourth quarter of fiscal 2016, Applied expects net sales to be up 15 percent to 19 percent sequentially.", eps_words("AT92", E + "$0.61 to $0.69")),
    level("AT94", "Q1 FY17", 3.20, 3.34, dol(1, 2017, "3.20", "3.34"), eps_words("AT94", E + "$0.62 to $0.70")),
    words("AT94", 2017, "Q4 FY16 release", "FY2017", "As we look to 2017 and beyond, we see sustainable growth as new demand drivers layer on top of our traditional end markets"),
    level("AT96", "Q2 FY17", 3.45, 3.60, dol(2, 2017, "3.45", "3.60"), eps_words("AT96", E + "$0.72 to $0.80")),
    words("AT96", 2017, "Q1 FY17 release", "FY2017", "2017 is shaping up to be an outstanding year for Applied Materials"),
    level("AT98", "Q3 FY17", 3.6, 3.75, dol(3, 2017, "3.6", "3.75"), eps_words("AT98", E + "$0.79 to $0.87")),
    level("AT99", "Q4 FY17", 3.85, 4.0, dol(4, 2017, "3.85", "4.0"), eps_words("AT99", E + "$0.86 to $0.94")),
    level("AT100", "Q1 FY18", 4.0, 4.2, dol(1, 2018, "4.00", "4.20"), eps_words("AT100", E + "$0.94 to $1.02")),
    words("AT100", 2018, "Q4 FY17 release", "FY2018", "we’re confident that in 2018 we can deliver strong double-digit growth across our semiconductor, display and service businesses"),
]
assert [g["source"] for g in GUIDES if g["quarter"].startswith("Q")] == [p["source"] for p in PR]      # every release has its next-quarter entry
# the releases state the growth of the midpoints themselves: 45, 44, 30, 19 and 25 percent, and 12 percent for Q3 FY15
for s, q, g_ in (("AT94", "Q1 FY17", 45), ("AT96", "Q2 FY17", 44), ("AT98", "Q3 FY17", 30), ("AT99", "Q4 FY17", 19), ("AT100", "Q1 FY18", 25)):
    need(s, f"the midpoint of the range would be an increase of approximately {g_} percent, year over year")
    assert round(sum(next(g for g in GUIDES if g["quarter"] == q)["yoy_pct"]) / 2) == g_, q

act = lambda s, text, topic="action": {"published": PUB[s], "source": s, "topic": topic, "text": text}
NOTES = [
    act("AT73", f"on February 24, 2014 it said that the U.S. committee on foreign investment had cleared the combination with Tokyo Electron, '{need('AT73', 'without conditions')}'"),
    act("AT75", "on June 23, 2014 its stockholders adopted the agreement to combine with Tokyo Electron"),
    act("AT76", f"on July 28, 2014 it said that the two companies '{need('AT76', 'have refiled their merger notification form with MOFCOM')}', the Chinese ministry, and '{need('AT76', 'continue to expect to close the transaction in the second half of 2014')}'"),
    act("AT78", f"on October 29, 2014 it said of the closing with Tokyo Electron that '{need('AT78', 'completion may extend into the first calendar quarter of 2015')}'"),
    act("AT81", f"on January 23, 2015 it said of the review of the combination in China that it expects '{need('AT81', 'to continue discussions beyond such date')}', February 3, 2015"),
    act("AT83", f"on February 26, 2015 the last date for closing with Tokyo Electron was '{need('AT83', 'extended from March 24, 2015 to June 30, 2015')}'"),
    act("AT84", f"on April 26, 2015 it agreed with Tokyo Electron to end their combination agreement, after the U.S. Department of Justice advised that '{need('AT84', 'the coordinated remedy proposal submitted to all regulators would not be sufficient to replace the competition lost from the merger')}'"),
    act("AT84", f"on April 26, 2015 the board '{need('AT84', 'has authorized a repurchase program of up to $3 billion of its outstanding common stock over the next three years ending in April 2018')}'", "buyback"),
    act("AT87", f"on September 24, 2015 it issued senior notes '{need('AT87', 'in the aggregate principal amount of $1.8 billion')}', due 2020, 2025 and 2035"),
    act("AT92", f"from the third quarter of fiscal 2016 it reports three segments: '{need('AT92', 'The Display segment is now named Display and Adjacent Markets')}', and '{need('AT92', 'Applied no longer reports Energy and Environmental Solutions as a segment and its solar business is now included in Corporate and Other')}'"),
    act("AT93", "'" + need("AT93", "On June 9, 2016, Applied's Board of Directors approved a new common stock repurchase program authorizing up to $2.0 billion in repurchases, which followed the completion of a $3.0 billion common stock repurchase program approved on April 26, 2015") + "' (Q3 FY16 10-Q)", "buyback"),
    act("AT97", f"on March 31, 2017 it issued senior notes '{need('AT97', 'in the aggregate principal amount of $2.2 billion')}', due 2027 and 2047")]
need("AT75", "Proposal 1 was approved as follows:"), need("AT75", "Proposal 1. Adoption of the Business Combination Agreement.")

# ── prices: the 10-Ks' quarterly ranges of closing prices against Yahoo's closes ──
E_ = ["2012-10-28"] + [p["period_end"] for p in sheet["prints"][-4:]] + [p["period_end"] for p in PR]
assert E_[4] == "2013-10-27" and len(E_) == 21
FY_END = {2013: "2013-10-27", **FYE}
PC = []
for s, y in YEAR.items():
    assert re.search(r"high and low closing sale prices", load(s)), s
    for yy in (y, y - 1):
        for i, nme in enumerate(("First quarter", "Second quarter", "Third quarter", "Fourth quarter")):
            hi, lo = row(s, nme, rf"^Fiscal {yy}$", 2)
            n = E_.index(FY_END[yy]) - 4 + i
            c = [CLOSE[d] for d in DAYS if E_[n] < d <= E_[n + 1]]
            PC.append((s, E_[n + 1], max(c) / hi - 1, min(c) / lo - 1))
worst = max(abs(x) for p in PC for x in p[2:])
print(f"price checks: {2 * len(PC)} quarterly highs and lows of closes in the 10-Ks for FY2013-FY2017; largest difference {worst * 100:.2f}%")
assert worst < 0.001, [p for p in PC if max(abs(p[2]), abs(p[3])) >= 0.001]

sheet["prints"] += PR
sheet["history_vintages"] += VINT
sheet["guides"] += GUIDES
sheet["notes"] += NOTES
for key in ("prints", "history_vintages", "guides", "notes", "dividends"):
    assert [x["published"] for x in sheet[key]] == sorted(x["published"] for x in sheet[key]), key
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {sum(map(len, CHECK.values()))} strings on the new checklist")
