#!/usr/bin/env python3
"""
Extend retro/facts/AMAT.json (Applied Materials, Inc., Nasdaq: AMAT, CIK 6951) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "AMAT 2018-2021"). The readers and row helpers are gen_amat.py's and gen_amat_2010.py's own, taken from their source.

    python3 retro/tools/edgar.py index 6951 DIR
    python3 retro/tools/edgar.py fetch 6951 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/amat/gen_amat_2018.py DIR      # -> retro/facts/AMAT.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_amat_2014.py writes. To rebuild from
nothing, run gen_amat.py, gen_amat_2010.py, gen_amat_2014.py, then this file. Every figure is read from its own row by label, every quotation is
asserted word for word. Asserted: sales less costs and every operating line add up; each year-ago column equals that quarter's own release, but for
fiscal 2019, whose releases restate fiscal 2018 for a new revenue standard (MOVED); each 10-Q repeats its release; the quarters add to the year, those
of fiscal 2018 in both forms; each Q4 release agrees with the 10-K after it; the 10-Ks repeat the earlier years, the FY2019 10-K restating two;
segments add to net sales; every line of the reconciliations adds up; the average prices of the quarters' repurchases lie inside Yahoo's range of the
quarter. No filing accepted after 2021-12-31 is read.

EPS stays U.S. GAAP: the company's non-GAAP figure still leaves out the amortization of purchased intangible assets, which recurs (the AVGO rule).
FY2018 to FY2021 pass the one-off test on their own Q4 releases (TEST below). FY2018 is $3.23 until the Q4 FY19 release restates it to $2.96.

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
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "46fd919afc7e7f4755f1a22517063ea8aaa643bbcea21906d95d970c4abb5388"
TK, TQ, REL, K8, X1 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("eightk", "EX-99.1__*")
SRC = {
    "AT102": ("0000006951-18-000004", REL, "Q1 FY18 results (8-K)", "the Q1 FY18 print, the Q2 FY18 outlook, the dividend of $0.20 a quarter and the $6.0 billion repurchase program"),
    "AT103": ("0000006951-18-000011", REL, "Q2 FY18 results (8-K)", "the Q2 FY18 print and the Q3 FY18 outlook"),
    "AT104": ("0000006951-18-000025", REL, "Q3 FY18 results (8-K)", "the Q3 FY18 print, the Q4 FY18 outlook and the range for fiscal 2018"),
    "AT105": ("0000006951-18-000032", REL, "Q4 and full-year FY18 results (8-K)", "the Q4 FY18 print, the FY2018 figures and the Q1 FY19 outlook"),
    "AT106": ("0000006951-18-000041", TK, "FY2018 Form 10-K", "the FY2018 history vintage; the business, industry and dividend sentences"),
    "AT107": ("0000006951-19-000004", REL, "Q1 FY19 results (8-K)", "the Q1 FY19 print, the new revenue standard and the Q2 FY19 outlook"),
    "AT108": ("0000006951-19-000014", REL, "Q2 FY19 results (8-K)", "the Q2 FY19 print, the Q3 FY19 outlook and the dividend of $0.21 a quarter"),
    "AT109": ("0001193125-19-186522", K8, "Form 8-K of July 1, 2019", "the agreement to buy Kokusai Electric"),
    "AT110": ("0000006951-19-000022", REL, "Q3 FY19 results (8-K)", "the Q3 FY19 print and the Q4 FY19 outlook"),
    "AT111": ("0000006951-19-000038", REL, "Q4 and full-year FY19 results (8-K)", "the Q4 FY19 print, the FY2019 figures, fiscal 2018 restated and the Q1 FY20 outlook"),
    "AT112": ("0000006951-19-000046", TK, "FY2019 Form 10-K", "the FY2019 history vintage, fiscal 2017 and 2018 restated; the business, industry and dividend sentences"),
    "AT113": ("0000006951-20-000007", REL, "Q1 FY20 results (8-K)", "the Q1 FY20 print and the Q2 FY20 outlook"),
    "AT114": ("0001193125-20-082653", X1, "business update (Form 8-K of March 23, 2020)", "the withdrawal of the Q2 FY20 outlook"),
    "AT115": ("0001193125-20-082684", K8, "Form 8-K of March 23, 2020 on borrowings", "the $1.5 billion drawn on the credit agreement"),
    "AT116": ("0000006951-20-000020", REL, "Q2 FY20 results (8-K)", "the Q2 FY20 print, without an outlook"),
    "AT117": ("0000006951-20-000028", TQ, "Q2 FY20 Form 10-Q", "the dividend of $0.22 a quarter"),
    "AT118": ("0001193125-20-155870", K8, "Form 8-K of May 29, 2020", "the senior notes of May 29, 2020"),
    "AT119": ("0001193125-20-184542", K8, "Form 8-K of July 1, 2020", "the date for closing with Kokusai Electric extended"),
    "AT120": ("0000006951-20-000032", REL, "Q3 FY20 results (8-K)", "the Q3 FY20 print and the Q4 FY20 outlook"),
    "AT121": ("0001193125-20-260456", K8, "Form 8-K of October 1, 2020", "the date for closing with Kokusai Electric extended again"),
    "AT122": ("0000006951-20-000041", REL, "Q4 and full-year FY20 results (8-K)", "the Q4 FY20 print, the FY2020 figures and the Q1 FY21 outlook"),
    "AT123": ("0000006951-20-000048", TK, "FY2020 Form 10-K", "the FY2020 history vintage; the business, industry and dividend sentences"),
    "AT124": ("0001193125-21-000294", K8, "Form 8-K of January 4, 2021", "the price for Kokusai Electric raised"),
    "AT125": ("0000006951-21-000005", REL, "Q1 FY21 results (8-K)", "the Q1 FY21 print and the Q2 FY21 outlook"),
    "AT126": ("0001193125-21-088636", X1, "press release of March 22, 2021 (8-K)", "the state of the Kokusai Electric agreement; the $7.5 billion repurchase program"),
    "AT127": ("0001193125-21-097484", X1, "press release of March 29, 2021 (8-K)", "the Kokusai Electric agreement terminated"),
    "AT128": ("0000006951-21-000018", REL, "Q2 FY21 results (8-K)", "the Q2 FY21 print and the Q3 FY21 outlook"),
    "AT129": ("0000006951-21-000023", TQ, "Q2 FY21 Form 10-Q", "the dividend of $0.24 a quarter"),
    "AT130": ("0000006951-21-000028", REL, "Q3 FY21 results (8-K)", "the Q3 FY21 print and the Q4 FY21 outlook"),
    "AT131": ("0000006951-21-000038", REL, "Q4 and full-year FY21 results (8-K)", "the Q4 FY21 print, the FY2021 figures and the Q1 FY22 outlook"),
    "AT132": ("0000006951-21-000043", TK, "FY2021 Form 10-K", "the FY2021 history vintage; the business, industry and dividend sentences"),
}
# read for the checks only: each 10-Q repeats its release
TENQ = {"AT102": "0000006951-18-000008", "AT103": "0000006951-18-000017", "AT104": "0000006951-18-000029", "AT107": "0000006951-19-000008", "AT108": "0000006951-19-000019",
        "AT110": "0000006951-19-000029", "AT113": "0000006951-20-000014", "AT116": "0000006951-20-000028", "AT120": "0000006951-20-000037", "AT125": "0000006951-21-000013",
        "AT128": "0000006951-21-000023", "AT130": "0000006951-21-000034"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "ROWS = {}\n"), "gen_amat.py (readers)", "exec"))
exec(compile(_part("# ── prices: the vendor's closes", "SOURCES = {}\n").replace('"2010-01-01"', '"2022-01-01"').replace('"2009-12-31"', '"2021-12-31"'), "gen_amat.py (prices)", "exec"))
assert all(ACC[v[0]][1] < "2022-01-01" for v in SRC.values()), "a filing accepted after 2021-12-31"

# ── the 2008-2017 sheet and the new sources; the helpers ──
exec(compile(_part("sheet = json.load(open(OUT", "ST, BS, RC = ", _s10), "gen_amat_2010.py (sheet, sources and rows)", "exec"))
exec(compile(_part("ST, BS, RC = ", "L = {", _s10), "gen_amat_2010.py (headings)", "exec"))
r1 = lambda x: round(x + 0.0, 1) + 0.0                 # no "-0.0"
L = {"sales": "Net sales", "cost": "Cost of products sold", "gp": r"Gross (?:margin|profit)", "rd": "Research, development and engineering", "ms": "Marketing and selling", "ga": "General and administrative",
     "sev": "Severance and related charges", "fee": "Deal termination fee",
     "oi": r"Income(?: \(loss\))? from operations", "pt": r"Income(?: \(loss\))? before income taxes", "tax": "Provision(?: \\(benefit\\))? for income taxes", "ni": r"Net income(?: \(loss\))?"}


def statement(sid, after=ST):
    """Every line of the income statement, column by column, in $ thousands; EPS and diluted shares."""
    out = {}
    assert unit(sid, after) == 1000
    for key, lab in L.items():
        v = row(sid, lab, after, optional=key in ("sev", "fee"))
        out[key] = [int(round(x)) * 1000 for x in v] if v else None
    n = len(out["sales"])
    for key in ("sev", "fee"):
        out[key] = out[key] or [0] * n
    out["sga"] = [a + b for a, b in zip(out["ms"], out["ga"])]
    both = row(sid, "Basic and diluted", after, optional=True)          # one line for both where they are equal
    out["eps"], out["sh"] = both or row(sid, "Diluted", after), row(sid, "Diluted", after, nth=0 if both else 1)
    for j in range(n):
        assert out["sales"][j] - out["cost"][j] == out["gp"][j], (sid, j, "gross margin")
        assert out["gp"][j] - out["rd"][j] - out["sga"][j] - out["sev"][j] - out["fee"][j] == out["oi"][j], (sid, j, "operating income")
        assert out["pt"][j] - out["tax"][j] == out["ni"][j] and abs(out["ni"][j] / 1000 / out["sh"][j] - out["eps"][j]) < 0.0055 + out["eps"][j] / 2 / out["sh"][j], (sid, j, "net income")
    return out


exec(compile(_part('ORD = {1: "first"', "Q = {}\n", _s10), "gen_amat_2010.py (quarter names)", "exec"))
Q = {}
for p in sheet["prints"][-4:]:
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_q"])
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


AMORT = "Certain items associated with acquisitions"
low = lambda a: a[0].lower() + a[1:]


def listed(sid, col):
    """The items that the reconciliation of operating income lists for one column, the recurring amortization aside, in words."""
    z = [(low(a), v) for a, v in recon(sid, col, "operating income")[1:-1] if v and not a.startswith(AMORT)]
    return ", ".join(f"{a} {mil(v)}" for a, v in z)


def add_print(q, end, quote, extra_margin="", extra_sales="", activity=None):
    s = next(k_ for k_, v in SRC.items() if v[2].startswith(q + " ") or v[2].startswith(f"Q4 and full-year {q[3:]} ") and q[1] == "4")
    n, y = int(q[1]), 2000 + int(q[-2:])
    old, prev = Q[f"Q{n} FY{(y - 1) % 100:02d}"], Q[f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"]
    x = statement(s)
    j = 1                                        # every release of the range prints the year-ago quarter in its second column
    me = {k_: x[k_][0] for k_ in ("sales", "gp", "oi", "rd", "sga", "sev", "fee", "pt", "tax", "ni", "eps", "sh")}
    yo = {k_: x[k_][j] for k_ in ("sales", "gp", "oi", "rd", "sga", "sev", "fee", "eps")}
    diff = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga", "eps") if yo[k_] != old[k_]]
    assert diff == MOVED.get(q, []), (q, "the year-ago column differs from that quarter's own release", diff, yo, old)
    b = lambda lab: int(round(row(s, lab, BS)[0])) * 1000
    assert unit(s, BS) == 1000
    me.update(source=s, inv=b("Inventories"), cash=b("Cash and cash equivalents"), sti=b("Short-term investments"), lti=b("Long-term investments"), ltd=b(r"Long-term debt(?:, net of current portion)?"))
    cp = r"(?:Short-term debt|Current portion of long-term debt)"
    std = b(cp) if any(re.match(cp + r" \|", z) for z in lines(s)) else 0
    me["debt"] = me["ltd"] + std
    if s in TENQ:                                # the 10-Q repeats the release
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        keep = {k_: list(v) for k_, v in CHECK.items()}
        z = statement("Q" + s, r"^(?:UNAUDITED )?CONSOLIDATED CONDENSED STATEMENTS OF OPERATIONS$")
        d = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga", "sev", "fee", "pt", "ni", "eps") if z[k_][0] != me[k_]]
        assert not d and int(row("Q" + s, "Inventories", BS)[0]) * 1000 == me["inv"], (q, "the 10-Q differs", d)
        avg = row("Q" + s, "Average price paid per share") if "Average price paid per share" in load("Q" + s) else None
        AVG[q] = avg and avg[0]
        CHECK.clear(), CHECK.update(keep)
        del SRC["Q" + s]
    assert activity or not re.search(r"new orders|backlog", load(s), re.I), (q, "the release has orders or a backlog")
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
    m_ = re.search(r"SANTA CLARA, Calif\., (\w+?)\.? (\d+), (20\d\d) [—–-]", load(s))
    assert t.hour >= 16 and dt.datetime.strptime(f"{m_[1][:3]} {m_[2]} {m_[3]}", "%b %d %Y").date() == t.date(), (s, m_[0], t)
    check(s, m_[0])
    act_ = activity or "the release gives no new orders and no backlog"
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
        k_ = 2                                   # the quarter and the year-ago one, the year and the year before
        assert len(x["sales"]) == 4 and x["sales"][k_] > 2 * me["sales"]
        FULL[y] = {a: x[a][k_] for a in ("sales", "gp", "oi", "pt", "tax", "ni", "eps", "sh")} | {"prior": x["sales"][k_ + 1], "before": {a: x[a][k_ + 1] for a in ("sales", "eps", "sh")}, "recon": recon(s, k_), "source": s,
                                                                                               "company": row(s, "Non-GAAP adjusted earnings per diluted share")[k_]}


# Applied adopts a new revenue standard and a new one on retirement benefits with fiscal 2019, both by restating the periods before: the year-ago columns of the
# fiscal 2019 releases differ from the releases of fiscal 2018, each restated quarter first appearing in the release a year after it
MOVED = {"Q1 FY19": ["sales", "gp", "oi", "rd", "eps"], "Q2 FY19": ["sales", "gp", "oi", "sga", "eps"], "Q3 FY19": ["sales", "gp", "oi", "rd", "eps"], "Q4 FY19": ["sales", "gp", "oi", "rd", "sga", "eps"]}
AVG = {}
ASC = "Applied adopted Accounting Standards Update 2014-09, Revenue from Contracts with Customers (ASC 606), as of the first day of fiscal 2019 using the full retrospective method."
new = lambda was, tail="": f"; the year-ago quarter is restated for the revenue standard adopted with fiscal 2019, from {was} as first reported{tail}"
W14 = "; the quarter has 14 weeks (October 26, 2020 to January 31, 2021), the year-ago one 13"
add_print("Q1 FY18", "2018-01-28", "We see sustainable strength in our markets as large, powerful trends drive a fundamental shift in the demand for semiconductors and displays")
add_print("Q2 FY18", "2018-04-29", "Applied’s performance in the second fiscal quarter was another all-time record for the company")
add_print("Q3 FY18", "2018-07-29", "While we have seen some near-term adjustments in customer spending, fiscal 2018 is on track to be another record-setting year for Applied Materials")
add_print("Q4 FY18", "2018-10-28", "While near-term market headwinds remain, overall industry spending remains robust")
add_print("Q1 FY19", "2019-01-27", "Applied Materials delivered solid first quarter results in a challenging business environment", extra_sales=new("$4,204M", "; the quarter before is as first reported"))
add_print("Q2 FY19", "2019-04-28", "In the second fiscal quarter Applied Materials delivered results toward the top-end of our guidance range, reflecting solid execution across the company in a business environment that remains challenging", extra_sales=new("$4,567M"))
add_print("Q3 FY19", "2019-07-28", "Applied Materials is delivering solid financial performance in a market environment that remains challenging for the time being", extra_sales=new("$4,468M"))
add_print("Q4 FY19", "2019-10-27", "Applied Materials’ fourth quarter results reflect a healthy uptick in demand for semiconductor equipment, combined with strong execution across the company", extra_sales=new("$4,014M"))
for s_ in ("AT107", "AT108", "AT110", "AT111"):
    need(s_, ASC)
add_print("Q1 FY20", "2020-01-26", "Applied Materials’ first quarter earnings exceeded the top-end of our guidance, giving us great momentum entering 2020")
add_print("Q2 FY20", "2020-04-26", "While the situation remains fluid, based on the visibility we have today, our supply chain is recovering, and underlying demand for our semiconductor equipment and services remains robust.")
add_print("Q3 FY20", "2020-07-26", "Thanks to the hard work and agility of our employees and suppliers, Applied Materials is operating at pre-COVID levels of productivity and delivering outstanding financial results")
add_print("Q4 FY20", "2020-10-25", "Applied Materials closed fiscal 2020 with record quarterly performance as demand for our semiconductor systems and services remains very strong")
add_print("Q1 FY21", "2021-01-31", "In our first fiscal quarter, we’ve seen a continued acceleration of demand in our semiconductor business as major macro and industry trends fuel increasing consumption of silicon across a wide range of markets and applications", extra_sales=W14)
add_print("Q2 FY21", "2021-05-02", "Applied Materials’ record performance is underpinned by broad-based strength across our semiconductor businesses")
add_print("Q3 FY21", "2021-08-01", "Applied Materials delivered record performance as long-term trends fueled by the digital transformation of the economy drive strong, secular demand for semiconductors")
add_print("Q4 FY21", "2021-10-31", "We expect supply shortages of certain silicon components to persist in the near-term, and managing these constraints in partnership with our suppliers and chipmakers is our top priority.",
          activity=f"no total for new orders or backlog, but '{need('AT131', 'overall orders up by 62 percent year over year')}' for the fiscal year and '{need('AT131', 'our Semiconductor Systems backlog increased during the fourth quarter from $5.5 billion to $6.7 billion')}'")
assert (dt.date(2021, 1, 31) - dt.date(2020, 10, 25)).days == 98
SRC["QAT125"] = (TENQ["AT125"], TQ, "", "")
need("QAT125", "the first three months of fiscal 2021 and 2020 contained 14 and 13 weeks, respectively")
CHECK.pop(FILE["QAT125"])
del SRC["QAT125"]

YEAR = {"AT106": 2018, "AT112": 2019, "AT123": 2020, "AT132": 2021}
DOC = {s: f"FY{y} 10-K" for s, y in YEAR.items()}
IS = {}
BEFORE = {2016: (10825000, 1.54), 2017: (14537000, 3.17)}
RESTATED = {2017: (14698000, 3.25), 2018: (16705000, 2.96)}          # by the FY2019 10-K; fiscal 2018 first by the Q4 FY19 release
for s, y in YEAR.items():
    z, f = statement(s, r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"), FULL[y]
    IS[y] = z
    d_ = [key for key in ("sales", "gp", "oi", "pt", "tax", "ni", "eps", "sh") if z[key][0] != f[key]]
    assert not d_, (y, "the 10-K differs from the Q4 release", d_)
    for key in ("sales", "gp", "oi"):
        t_ = sum(Q[f"Q{i} FY{y % 100:02d}"][key] for i in (1, 2, 3, 4))
        assert abs(t_ - z[key][0]) <= 1001, (y, key, t_, z[key][0])
    for d_ in (1, 2):                                        # the 10-Ks repeat the earlier years
        if y >= 2019 and y - d_ in RESTATED:
            assert (z["sales"][d_], z["eps"][d_]) == RESTATED[y - d_], (y, d_)
        elif y - d_ in IS:
            assert all(z[key][d_] == IS[y - d_][key][0] for key in ("sales", "gp", "oi", "pt", "ni", "eps")), (y, d_)
        else:
            assert (z["sales"][d_], z["eps"][d_]) == BEFORE[y - d_], (y, d_)
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    z["ocf"], z["capex"] = int(row(s, "Cash provided by operating activities", cf, 3)[0]) * 1000, -int(row(s, "Capital expenditures", cf, 3)[0]) * 1000
assert [IS[y]["eps"][0] for y in (2018, 2019, 2020, 2021)] == [3.23, 2.86, 3.92, 6.40]
b18 = FULL[2019]["before"]                                    # the Q4 FY19 release restates fiscal 2018, and the restated quarters add to it
assert (b18["sales"], b18["eps"]) == RESTATED[2018] and sum(next(p for p in PR if p["quarter"] == f"Q{i} FY19")["raw"]["sales_prior_k"] for i in (1, 2, 3, 4)) == b18["sales"]

# ── TEST: the one-off test and its mirror on the reconciliation of each Q4 release, after tax (gen_amat_2010.py's measure): the single tax line shared pro
# rata over the items before tax, listed tax items whole, the recurring amortization aside ──
TEST = {}
for y, f in FULL.items():
    rc = f["recon"]
    assert rc[0][1] == f["ni"], (y, rc[0], f["ni"])
    body = rc[1:-1]
    is_tax, is_rec, is_ti = (lambda a: a == "Income tax effect of non-GAAP adjustments"), (lambda a: a == AMORT), (lambda a: re.match(r"Resolution|Income tax effect of (?:share-based|changes)|Income tax effects related to", a))
    line, rec, ti = (sum(v for a, v in body if g(a)) for g in (is_tax, is_rec, is_ti))
    one = [(a, v) for a, v in body if not (is_tax(a) or is_rec(a) or is_ti(a)) and v]
    pre = sum(v for _, v in one)
    after = pre + line * pre / (pre + rec) + ti
    TEST[y] = dict(items=one, tax_items=ti, pre=pre, after=after, eps=f["eps"], without=(f["ni"] + after) / 1000 / f["sh"], share=f["ni"] / (f["ni"] + after), company=f["company"])
    print(f"FY{y} one-off test: reported {usd(f['eps'])}, one-offs {mil(pre)} before tax and {mil(round(after / 1000) * 1000)} after, EPS without them {usd(TEST[y]['without'])}, "
          f"reported at {TEST[y]['share'] * 100:.0f}%, the company's {usd(f['company'])}", one, ti)
assert all(0.5 < t_["share"] < 2 for t_ in TEST.values()) and [t_["company"] for t_ in TEST.values()] == [4.45, 3.04, 4.17, 6.84]


def fya(y):
    f = FULL[y]
    q4 = f"Q4 FY{y % 100:02d} release"
    return {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": f["eps"], "revenue_usd_b": round(f["sales"] / 1e6, 6), "diluted_shares_m": round(f["sh"], 3),
            "normalization_note": f"FY{y % 100:02d} GAAP {usd(f['eps'])} ({q4})",
            "op_margin": margin(f["oi"], f["sales"]), "op_margin_note": f"FY{y % 100:02d} income from operations {mil(f['oi'])} / net sales {mil(f['sales'])} ({q4})",
            "pretax_margin": margin(f["pt"], f["sales"]), "pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(f['pt'])} / net sales {mil(f['sales'])} ({q4})",
            "gross_margin": margin(f["gp"], f["sales"]), "sales_growth": r1(pct(f["prior"], f["sales"])), "tax_rate": round(f["tax"] / f["pt"], 4),
            "tax_note": f"FY{y % 100:02d} income taxes {mil(f['tax'])} / pre-tax {mil(f['pt'])}" + ("; $1,112M of the taxes are charges from the changes in U.S. tax law" if y == 2018 else "")}


for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])
        if p["fy"] == 2019:                  # the same release restates the year before: from then on it is the latest filing that reports it
            p["fy_actual"]["restated"] = {"2018": {"eps_normalized": b18["eps"], "revenue_usd_b": round(b18["sales"] / 1e6, 6), "diluted_shares_m": round(b18["sh"], 3)}}
            p["fy_actual"]["normalization_note"] += "; the same release restates FY18 to $2.96 and its net sales to $16,705M for the revenue standard adopted with fiscal 2019"
assert ("Income tax effect of changes in applicable U.S. tax laws", 1112000) in FULL[2018]["recon"]

# ── the vintages ──
exec(compile(_part("def says(sid, *texts):", "BIZ = {", _s10), "gen_amat_2010.py (says)", "exec"))
Y4 = tuple(YEAR)
BIZ = dict.fromkeys(Y4, "provides manufacturing equipment, services and software to the semiconductor, display and related industries")
CYC = dict.fromkeys(Y4, ["Applied’s industries historically have been cyclical, and are subject to volatility and sudden changes in customer requirements for new manufacturing capacity and advanced technology",
                         "Each of Applied’s businesses is subject to variable industry conditions"])
COMP = "The industries in which Applied operates are highly competitive and characterized by rapid technological change"
KEEP = dict.fromkeys(Y4, "Applied currently anticipates that cash dividends will continue to be paid on a quarterly basis")
RATE = {"AT106": (0.20, "During fiscal 2018, Applied's Board of Directors declared three quarterly cash dividends of $0.20 per share and one quarterly cash dividend of $0.10 per share"),
        "AT112": (0.21, "During fiscal 2019, Applied's Board of Directors declared one quarterly cash dividend of $0.20 per share and three quarterly cash dividends of $0.21 per share"),
        "AT123": (0.22, "During fiscal 2020, Applied's Board of Directors declared one quarterly cash dividend of $0.21 per share and three quarterly cash dividends of $0.22 per share"),
        "AT132": (0.24, "During fiscal 2021, Applied's Board of Directors declared one quarterly cash dividend of $0.22 per share and three quarterly cash dividends of $0.24 per share")}
AUTH = {"AT106": ["In February 2018, the Board of Directors approved a new common stock repurchase program authorizing up to an additional $6.0 billion in repurchases",
                  "At October 28, 2018, $4.3 billion remained available for future stock repurchases under this repurchase program"],
        "AT112": ["In February 2018, the Board of Directors approved a common stock repurchase program authorizing up to an aggregate of $6.0 billion in repurchases",
                  "At October 27, 2019, $1.9 billion remained available for future stock repurchases under this repurchase program"],
        "AT123": ["In February 2018, the Board of Directors approved a common stock repurchase program authorizing up to an aggregate of $6.0 billion in repurchases",
                  "At October 25, 2020, $1.3 billion remained available for future stock repurchases under this repurchase program"],
        "AT132": ["In March 2021, Applied’s Board of Directors approved a common stock repurchase program authorizing $7.5 billion in repurchases, which supplemented the previously existing $6.0 billion authorization approved in February 2018",
                  "At October 31, 2021, approximately $5.0 billion remained available for future stock repurchases under the repurchase program"]}
SEG = dict.fromkeys(Y4, ["Semiconductor Systems", "Applied Global Services", "Display and Adjacent Markets", "Corporate and Other"])
LINE = dict.fromkeys(Y4, "equipment, services and software to make semiconductor chips and displays")
FYE = {2018: "2018-10-28", 2019: "2019-10-27", 2020: "2020-10-25", 2021: "2021-10-31"}
has = lambda s, w: len(re.findall(w, load(s), re.I))
assert not any(has(s, r"\bcloud|e-?commerce|electronic commerce|online (?:shop|retail)|\bstreaming\b|decarboni") for s in Y4)
assert not any(has(s, r"electric (?:vehicle|car)|\bEVs?\b|crypto|bitcoin|blockchain|digital currenc") for s in Y4)
assert [has(s, "climate change") for s in Y4] == [0, 0, 0, 4] and not any(has(s, r"\bcarbon (?:dioxide|emission|price|tax)|fossil|\bcoal\b|\bcrude\b") for s in Y4), "a new word on the energy transition"
no_word = lambda s, w: f"is not read as Applied's: the {DOC[s]} does not contain the word"
AUTO = {"AT112": "smartphones and other mobile devices, servers, personal computers, automotive devices, storage, and other products", "AT123": "smartphones and other mobile devices, servers, personal computers, automotive electronics, storage, and other products"}
AUTO["AT132"] = AUTO["AT123"]
READS = {}
for s in Y4:
    READS[s] = {k_: no_word(s, k_) for k_ in ("CLOUD", "ECOMMERCE", "STREAMING")}
    READS[s]["ENERGY_TRANSITION"] = (f"is not read as Applied's: the {DOC[s]} names climate change only as a risk to its own operations and among the rules on them ('{need(s, 'impacts of climate change on the operations of Applied, its customers and suppliers')}')" if s == "AT132" else
                                     f"is not read as Applied's: the {DOC[s]} does not name climate change, and speaks of emissions where one of its products helps to '{need(s, 'meet Environmental Protection Agency reporting regulations for greenhouse gas emissions')}'")
    if s != "AT106":
        READS[s]["EV"] = f"is not read as Applied's: the {DOC[s]} does not mention electric vehicles, and names the car industry only among the uses of the chips that its customers make ('{need(s, AUTO[s])}')"
        READS[s]["CRYPTO"] = f"is not read as Applied's: the {DOC[s]} does not mention crypto-currencies or blockchains"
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


NAMES = {"AT18": "FY2007 10-K", "AT25": "FY2008 10-K", "AT36": "FY2009 10-K", "AT45": "FY2010 10-K", "AT54": "FY2011 10-K", "AT62": "FY2012 10-K", "AT70": "FY2013 10-K", "AT80": "FY2014 10-K", "AT89": "FY2015 10-K", "AT95": "FY2016 10-K", "AT101": "FY2017 10-K", **DOC}
for s, y in YEAR.items():
    doc, z = DOC[s], IS[y]
    cut = lambda d_: {k_: v for k_, v in d_.items() if int(k_) > y - 10}
    eps, rev, sh, es, rs, ss, exc = (cut(before[f]) for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "revenue_sources", "shares_sources", "eps_excluded"))
    five = row(s, "Net sales", r"^Fiscal Year\(1\) \|", 5) if y < 2021 else [x_ / 1000 for x_ in z["sales"][:3]]      # the five-year table, for the two years the statement no longer holds; the FY2021 10-K has none (Item 6 is reserved)
    for d_ in range(len(five)):
        yy = str(y - d_)
        v = z["sales"][d_] if d_ < 3 else five[d_] * 1000
        assert five[d_] * 1000 == v and (yy not in rev or abs(rev[yy] * 1e6 - v) <= 501 or v == RESTATED.get(int(yy), (0,))[0]), (s, yy, v)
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
        "published": PUB[s], "sources": list(dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()) | set(rs.values()) | {{"2009": "AT43", "2012": "AT61", "2013": "AT69"}[x_] for x_ in exc}, key=lambda t_: int(t_[2:])))),
        "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": f"Applied '{says(s, BIZ[s])}'. CYCLICAL on its own words: '" + "'; '".join(says(s, c) for c in CYC[s]) + f"'. '{says(s, COMP)}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": exc, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): FYE[y]},
        "normalization": ("diluted EPS under U.S. GAAP, each year from the latest filing that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAMES[es[yy]]})" for yy, e in eps.items())
                          + ("; FY17 and FY18 are restated for the revenue standard adopted with fiscal 2019, from $3.17 and $3.23" if y == 2019 else "; FY17 and FY18 as the FY2019 10-K restated them" if y > 2019 else "")
                          + "; from FY06 the company's own figures also leave out the amortization of purchased intangible assets, so they are not used"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(z["oi"][0], z["sales"][0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations {mil(z['oi'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_pretax_margin": margin(z["pt"][0], z["sales"][0]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(z['pt'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_gross_margin": margin(z["gp"][0], z["sales"][0]), "prev_fy_sales_growth": r1(pct(z["sales"][1], z["sales"][0])),
        "tax_rate": round(z["tax"][0] / z["pt"][0], 4), "tax_note": f"FY{y % 100:02d} income taxes {mil(z['tax'][0])} / pre-tax {mil(z['pt'][0])} ({doc})" + ("; $1,112M of the taxes are charges from the changes in U.S. tax law" if y == 2018 else ""),
        "fcf_b": round((z["ocf"] - z["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"cash provided by operating activities {mil(z['ocf'])} less capital expenditures {mil(z['capex'])}",
        "dividend_annual": round(RATE[s][0] * 4, 2), "dividend_note": f"${RATE[s][0]:.2f} a quarter: '{says(s, RATE[s][1])}' ({doc})",
        "cash_return_text": f"a dividend of ${RATE[s][0]:.2f} a quarter ('{says(s, KEEP[s])}', {doc}); on share repurchases: " + "; ".join(f"'{says(s, a)}'" for a in AUTH[s]) + f" ({doc})",
        "business_line": LINE[s],
        "groups": [[n_, round(a / 1e6, 6), r1(pct(b_, a))] for a, b_, n_ in sorted(zip(seg[0], seg[1], SEG[s]), reverse=True)], "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})",
        "company": "Applied Materials, Inc.", "exchange": "Nasdaq", "symbol": "AMAT", "pe_window_start": None, "theme_reads": READS[s]}
    says(s, "fiscal year ends on the last Sunday in October")
    VINT.append(v_)
    before = v_

# ── the outlooks: next quarter's net sales in dollars; fiscal years in words, but for the range of the Q3 FY18 release ──
exec(compile(_part("def words(s, fy, doc, quarter, text):", 'NG = "The company expects', _s10), "gen_amat_2010.py (guides)", "exec"))


def level(s, quarter, lo, hi, text, display):
    """A range in dollars, or a figure 'plus or minus' an amount, read against the year-ago quarter or year (the NVDA level rule)."""
    m_ = re.findall(r"\$(\d+\.?\d*) (billion|million)", need(s, text))
    v = [float(a) * (1e6 if b == "billion" else 1e3) for a, b in m_]
    lv = [round(x) for x in ([v[0] - v[1], v[0] + v[1]] if "plus or minus" in text else v)]
    assert lv == [round(lo * 1e6), round(hi * 1e6)], (s, lv)
    fy = 2000 + int(quarter[-2:])
    if quarter.startswith("FY"):
        d_, pr, sales, src = f"Q3 FY{fy % 100:02d} release", f"FY{fy - 1}", IS_PRIOR[fy - 1][0], IS_PRIOR[fy - 1][1]
    else:
        n = int(quarter[1])
        pq, pr = f"Q{(n - 2) % 4 + 1} FY{(fy - (n == 1)) % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
        assert Q[pq]["source"] == s
        d_, sales, src = f"{pq} release", Q[pr]["sales"], Q[pr]["source"]
    return {"fy": fy, "published": PUB[s], "source": s, "doc": d_, "quarter": quarter, "level_stated": True, "level_k": lv, "prior_label": pr, "prior_sales_k": sales,
            "prior_source": src, "yoy_pct": [r1(pct(sales, x)) for x in lv], "quote": text, "display": display}


IS_PRIOR = {2017: (14537000, "AT101")}
E = "Non-GAAP adjusted diluted EPS is expected to be in the range of "
dol = lambda n, y, a, b: f"In the {ORD[n]} quarter of fiscal {y}, Applied expects net sales to be in the range of ${a} billion to ${b} billion"
pm = lambda n, y, a, b: f"In the {ORD[n]} quarter of fiscal {y}, Applied expects net sales to be approximately ${a} billion, plus or minus ${b} million"
OLD = "; the year-ago quarter is as first reported, on the revenue standard before fiscal 2019: no filing restates it so far"
GUIDES = [
    level("AT102", "Q2 FY18", 4.35, 4.55, dol(2, 2018, "4.35", "4.55"), eps_words("AT102", E + "$1.10 to $1.18")),
    words("AT102", 2018, "Q1 FY18 release", "FY2018", "we’re confident that each of our three major business segments can deliver strong double-digit growth in 2018"),
    level("AT103", "Q3 FY18", 4.33, 4.53, dol(3, 2018, "4.33", "4.53"), eps_words("AT103", E + "$1.13 to $1.21")),
    level("AT104", "Q4 FY18", 3.85, 4.15, dol(4, 2018, "3.85", "4.15"), eps_words("AT104", E + "$0.92 to $1.00")),
    level("AT104", "FY2018", 17.1, 17.4, "Applied expects net sales for fiscal 2018 to be in the range of $17.1 billion to $17.4 billion",
          "non-GAAP EPS of $4.41 to $4.49, which leaves out the tax-law charges and the amortization of purchased intangible assets, so display only"),
    level("AT105", "Q1 FY19", 3.56, 3.86, dol(1, 2019, "3.56", "3.86"), eps_words("AT105", E + "$0.75 to $0.83")),
    level("AT107", "Q2 FY19", 3.33, 3.63, dol(2, 2019, "3.33", "3.63"), eps_words("AT107", E + "$0.62 to $0.70") + OLD),
    level("AT108", "Q3 FY19", 3.375, 3.675, pm(3, 2019, "3.525", "150"), eps_words("AT108", E + "$0.67 to $0.75") + OLD),
    level("AT110", "Q4 FY19", 3.535, 3.835, pm(4, 2019, "3.685", "150"), eps_words("AT110", E + "$0.72 to $0.80") + OLD),
    level("AT111", "Q1 FY20", 3.95, 4.25, pm(1, 2020, "4.10", "150"), eps_words("AT111", E + "$0.87 to $0.95")),
    level("AT113", "Q2 FY20", 4.14, 4.54, pm(2, 2020, "4.34", "200"), eps_words("AT113", E + "$0.98 to $1.10")),
    words("AT113", 2020, "Q1 FY20 release", "FY2020", "We believe we can deliver strong double-digit growth in our semiconductor business this year"),
    {"fy": 2020, "published": PUB["AT114"], "source": "AT114", "doc": "8-K of March 23, 2020", "quarter": "Q2 FY20",
     "withdrawn": need("AT114", "is withdrawing its business outlook for the second quarter of fiscal 2020, ending on April 26, 2020, because the evolving worldwide response to COVID-19 is impacting the company’s supply chain and manufacturing operations")},
    level("AT120", "Q4 FY20", 4.40, 4.80, pm(4, 2020, "4.60", "200"), eps_words("AT120", E + "$1.11 to $1.23")),
    level("AT122", "Q1 FY21", 4.75, 5.15, pm(1, 2021, "4.95", "200"), eps_words("AT122", E + "$1.20 to $1.32")),
    level("AT125", "Q2 FY21", 5.19, 5.59, pm(2, 2021, "5.39", "200"), eps_words("AT125", E + "$1.44 to $1.56")),
    words("AT125", 2021, "Q1 FY21 release", "FY2021", "put us in a great position to substantially outgrow our markets again in 2021 and beyond"),
    level("AT128", "Q3 FY21", 5.72, 6.12, pm(3, 2021, "5.92", "200"), eps_words("AT128", E + "$1.70 to $1.82")),
    level("AT130", "Q4 FY21", 6.08, 6.58, pm(4, 2021, "6.33", "250"), eps_words("AT130", E + "$1.87 to $2.01")),
    level("AT131", "Q1 FY22", 5.91, 6.41, pm(1, 2022, "6.16", "250") + ", which includes the expected impact of ongoing supply chain challenges", eps_words("AT131", E + "$1.78 to $1.92") + "; the year-ago quarter had 14 weeks"),
    words("AT131", 2022, "Q4 FY21 release", "FY2022", "we see this strength sustaining into 2022"),
]
assert [g["source"] for g in GUIDES if g["quarter"].startswith("Q") and "yoy_pct" in g] == [p["source"] for p in PR if p["quarter"] != "Q2 FY20"]      # every release but that of Q2 FY20 has an outlook
assert not re.search(r"Business Outlook$|expects net sales", "\n".join(lines("AT116")), re.M), "the Q2 FY20 release has an outlook"
# the releases of fiscal 2018 state the growth of the midpoints themselves
for s, q, up, g_ in (("AT102", "Q2 FY18", "an increase of", 26), ("AT103", "Q3 FY18", "an increase of", 18), ("AT105", "Q1 FY19", "down", -12), ("AT104", "FY2018", "up", 19)):
    need(s, f"the midpoint of the range would be {up} approximately {abs(g_)} percent, year over year")
    assert round(sum(next(g for g in GUIDES if g["quarter"] == q and "yoy_pct" in g)["yoy_pct"]) / 2) == g_, q
need("AT104", "the midpoint of the range would be approximately flat, year over year")
assert abs(sum(next(g for g in GUIDES if g["quarter"] == "Q4 FY18")["yoy_pct"]) / 2) < 1

act = lambda s, text, topic="action": {"published": PUB[s], "source": s, "topic": topic, "text": text}
NOTES = [
    act("AT102", f"'{need('AT102', 'The Board also approved a new $6.0 billion share repurchase authorization. This new authorization is incremental to $2.8 billion remaining in the previously approved authorization.')}' (Q1 FY18 release)", "buyback"),
    act("AT107", f"with fiscal 2019 it adopted a new revenue standard, ASC 606, '{need('AT107', 'using the full retrospective method')}': periods before are restated as they are reported again", "action"),
    act("AT109", f"on June 30, 2019 it agreed to buy Kokusai Electric Corporation of Japan from KKR: '{need('AT109', 'Buyer will pay $2.2 billion in cash for the Company')}', with 'a termination fee equal to $154 million' if required approvals fail"),
    act("AT115", f"on March 23, 2020 it gave notice '{need('AT115', 'to borrow the full $1.5 billion available under the Credit Agreement')}', '{need('AT115', 'as a precautionary measure')}'"),
    act("AT118", f"on May 29, 2020 it issued senior notes '{need('AT118', 'in the aggregate principal amount of $1.5 billion')}', due 2030 and 2050, to repay those due 2020 and 2021"),
    act("AT119", f"on June 30, 2020 it and the seller of Kokusai Electric '{need('AT119', 'mutually extended the Outside Date to September 30, 2020')}', with the approval of China's regulator still open"),
    act("AT121", f"on September 30, 2020 they '{need('AT121', 'mutually further extended the Outside Date to December 30, 2020')}'"),
    act("AT124", f"on January 1, 2021 the last date for closing with Kokusai Electric became March 19, 2021 and '{need('AT124', 'the Base Purchase Price is increased to $3.5 billion')}'"),
    act("AT126", f"on March 22, 2021 it said that the Kokusai Electric agreement '{need('AT126', 'may have terminated in accordance with its terms on March 19, 2021 after the parties were unable to confirm timely regulatory approval in China')}'"),
    act("AT126", f"'{need('AT126', 'The Applied Materials Board of Directors has approved a new $7.5 billion stock buyback authorization, supplementing the previous authorization which has approximately $1.3 billion remaining.')}' (press release of March 22, 2021)", "buyback"),
    act("AT127", f"on March 29, 2021 it said that the Kokusai Electric agreement had ended and that it '{need('AT127', 'is paying KKR a termination fee of $154 million in cash')}'")]
need("AT109", "a termination fee equal to $154 million in cash")
DIV = [{"published": PUB[s], "source": s, "quarterly": q_, "note": f"${q_:.2f} a quarter: '{says(s, t_)}' ({d_})"} for s, q_, t_, d_ in (
    ("AT102", 0.20, "Applied’s Board of Directors has approved a doubling of the quarterly cash dividend on the company's common stock to $0.20 per share", "Q1 FY18 release"),
    ("AT108", 0.21, "Applied’s Board of Directors approved a five percent increase in the quarterly cash dividend from $0.20 to $0.21 per share", "Q2 FY19 release"),
    ("AT117", 0.22, "In March 2020 and December 2019, Applied’s Board of Directors declared quarterly cash dividends, in the amount of $0.22 and $0.21 per share, respectively", "Q2 FY20 10-Q"),
    ("AT129", 0.24, "In March 2021 and December 2020, Applied’s Board of Directors declared quarterly cash dividends, in the amount of $0.24 and $0.22 per share, respectively", "Q2 FY21 10-Q"))]

# ── prices: the 10-Ks print no quarterly ranges any more, so the average price of each quarter's repurchases must lie inside Yahoo's range of the quarter ──
E_ = [sheet["prints"][-1]["period_end"]] + [p["period_end"] for p in PR]
for n, p in enumerate(PR):
    c = [CLOSE[d] for d in DAYS if E_[n] < d <= E_[n + 1]]
    a_ = AVG.get(p["quarter"])
    if a_:
        assert min(c) < a_ < max(c), (p["quarter"], a_, min(c), max(c))
print("price checks: average repurchase prices inside the range of the quarter's closes:", {k_: v for k_, v in AVG.items() if v})

sheet["prints"] += PR
sheet["history_vintages"] += VINT
sheet["guides"] += GUIDES
sheet["notes"] += NOTES
sheet["dividends"] += DIV
for key in ("prints", "history_vintages", "guides", "notes", "dividends"):
    assert [x["published"] for x in sheet[key]] == sorted(x["published"] for x in sheet[key]), key
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {sum(map(len, CHECK.values()))} strings on the new checklist")
