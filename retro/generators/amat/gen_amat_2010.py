#!/usr/bin/env python3
"""
Extend retro/facts/AMAT.json (Applied Materials, Inc., Nasdaq: AMAT, CIK 6951) with 2010-2013, asserting every 2008-2009 fact unchanged
(retro/README.md, "AMAT 2010-2013"). The constants, load(), check(), need(), num() and the price series are gen_amat.py's own, taken from its source.

    python3 retro/tools/edgar.py index 6951 DIR
    python3 retro/tools/edgar.py fetch 6951 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 425
    python3 -I retro/generators/amat/gen_amat_2010.py DIR      # -> retro/facts/AMAT.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_amat.py writes. To rebuild from
nothing, run gen_amat.py, then this file. Every figure is read from its own row by label, every quotation is asserted word for word. Asserted: sales
less costs and every operating line add up; each year-ago column equals that quarter's own release (within the rounding to $ millions that the
releases use from February 2011); each 10-Q repeats its release; the quarters add to the year; each Q4 release agrees with the 10-K after it; the 10-Ks
repeat the earlier years; segments add to net sales; every line of the reconciliation of net income adds up; the 10-Ks' quarterly ranges of closes
equal Yahoo's. No filing accepted after 2013-12-31 is read.

EPS stays U.S. GAAP. From fiscal 2010 the company's non-GAAP figure no longer leaves out stock compensation, but it still leaves out the amortization
of purchased intangible assets, which recurs (the AVGO rule). FY2012 and FY2013 are out by the one-off test: see TESTS below.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_amat.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_amat.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "2eae142fcdf8b0fa0aad53e3bc33088bb6506cd6426883a1e11805a22774f08a"
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
SRC = {
    "AT38": ("0000950123-10-013712", REL, "Q1 FY10 results (8-K)", "the Q1 FY10 print and the Q2 FY10 outlook; fiscal 2010 net sales in words"),
    "AT39": ("0000950123-10-022556", TQ, "Q1 FY10 Form 10-Q", "the dividend of $0.07 a quarter and the repurchase program of March 8, 2010; fiscal 2010 in words"),
    "AT40": ("0000950123-10-051246", REL, "Q2 FY10 results (8-K)", "the Q2 FY10 print and the Q3 FY10 outlook; fiscal 2010 net sales in words"),
    "AT41": ("0001193125-10-162373", K8, "Form 8-K of July 21, 2010", "the plan to restructure Energy and Environmental Solutions"),
    "AT42": ("0000950123-10-078847", REL, "Q3 FY10 results (8-K)", "the Q3 FY10 print and the Q4 FY10 outlook"),
    "AT43": ("0000950123-10-106638", REL, "Q4 and full-year FY10 results (8-K)", "the Q4 FY10 print, the FY2010 figures and the Q1 FY11 outlook"),
    "AT44": ("0001193125-10-270688", K8, "Form 8-K of November 30, 2010", "the settlement with Samsung"),
    "AT45": ("0000950123-10-112754", TK, "FY2010 Form 10-K", "the FY2010 history vintage; the business, industry and dividend sentences"),
    "AT46": ("0000950123-11-017841", REL, "Q1 FY11 results (8-K)", "the Q1 FY11 print and the Q2 FY11 outlook; fiscal 2011 in words"),
    "AT47": ("0000950123-11-044254", K8, "Form 8-K of May 4, 2011", "the agreement to acquire Varian"),
    "AT48": ("0000950123-11-053513", REL, "Q2 FY11 results (8-K)", "the Q2 FY11 print, the Q3 FY11 outlook and the dividend of $0.08 a quarter; fiscal 2011 in words"),
    "AT49": ("0001193125-11-162883", K8, "Form 8-K of June 10, 2011", "the senior notes of June 8, 2011"),
    "AT50": ("0001193125-11-230959", REL, "Q3 FY11 results (8-K)", "the Q3 FY11 print and the Q4 FY11 outlook"),
    "AT51": ("0001193125-11-243554", K8, "Form 8-K of September 8, 2011", "the income tax refund"),
    "AT52": ("0001193125-11-305751", K8, "Form 8-K of November 10, 2011", "the acquisition of Varian completed"),
    "AT53": ("0001193125-11-314298", REL, "Q4 and full-year FY11 results (8-K)", "the Q4 FY11 print, the FY2011 figures and the Q1 FY12 outlook; fiscal 2012 in words"),
    "AT54": ("0001193125-11-332050", TK, "FY2011 Form 10-K", "the FY2011 history vintage; the business, industry and dividend sentences"),
    "AT55": ("0001193125-12-065326", REL, "Q1 FY12 results (8-K)", "the Q1 FY12 print and the Q2 FY12 outlook"),
    "AT56": ("0001193125-12-223528", K8, "Form 8-K of May 10, 2012", "the second plan to restructure Energy and Environmental Solutions"),
    "AT57": ("0001445305-12-001808", REL, "Q2 FY12 results (8-K)", "the Q2 FY12 print, the Q3 FY12 outlook, the fiscal 2012 net sales range and the $3 billion repurchase program"),
    "AT58": ("0001445305-12-001872", TQ, "Q2 FY12 Form 10-Q", "the dividend of $0.09 a quarter"),
    "AT59": ("0000006951-12-000006", REL, "Q3 FY12 results (8-K)", "the Q3 FY12 print and the Q4 FY12 outlook"),
    "AT60": ("0001193125-12-414019", K8, "Form 8-K of October 3, 2012", "the plan to realign the workforce"),
    "AT61": ("0000006951-12-000014", REL, "Q4 and full-year FY12 results (8-K)", "the Q4 FY12 print, the FY2012 figures and the Q1 FY13 outlook"),
    "AT62": ("0000006951-12-000018", TK, "FY2012 Form 10-K", "the FY2012 history vintage; the business, industry and dividend sentences"),
    "AT63": ("0000006951-13-000003", REL, "Q1 FY13 results (8-K)", "the Q1 FY13 print and the Q2 FY13 outlook"),
    "AT64": ("0000006951-13-000014", REL, "Q2 FY13 results (8-K)", "the Q2 FY13 print; Q3 FY13 in words"),
    "AT65": ("0000006951-13-000017", TQ, "Q2 FY13 Form 10-Q", "the dividend of $0.10 a quarter"),
    "AT66": ("0000006951-13-000028", REL, "Q3 FY13 results (8-K)", "the Q3 FY13 print and the Q4 FY13 outlook"),
    "AT67": ("0000006951-13-000030", K8, "Form 8-K of August 15, 2013", "the change of chief executive"),
    "AT68": ("0001193125-13-376458", K8, "Form 8-K of September 24, 2013", "the agreement to combine with Tokyo Electron"),
    "AT69": ("0000006951-13-000040", REL, "Q4 and full-year FY13 results (8-K)", "the Q4 FY13 print, the FY2013 figures and the Q1 FY14 outlook"),
    "AT70": ("0000006951-13-000044", TK, "FY2013 Form 10-K", "the FY2013 history vintage; the business, industry and dividend sentences"),
    "AT71": ("0001445305-13-003194", K8, "Form 8-K of December 12, 2013", "the second request on the combination with Tokyo Electron"),
}
# read for the checks only: each 10-Q repeats its release
TENQ = {"AT38": "0000950123-10-022556", "AT40": "0000950123-10-056967", "AT42": "0000950123-10-083841", "AT46": "0000950123-11-019761", "AT48": "0000950123-11-055462",
        "AT50": "0000950123-11-080527", "AT55": "0001193125-12-081804", "AT57": "0001445305-12-001872", "AT59": "0000006951-12-000011", "AT63": "0000006951-13-000008",
        "AT64": "0000006951-13-000017", "AT66": "0000006951-13-000034"}
exec(compile(_part("FILE, TXT, CHECK = {}, {}, {}", "ROWS = {}\n"), "gen_amat.py (readers)", "exec"))
exec(compile(_part("# ── prices: the vendor's closes", "SOURCES = {}\n").replace('"2010-01-01"', '"2014-01-01"').replace('"2009-12-31"', '"2013-12-31"'), "gen_amat.py (prices)", "exec"))
assert all(ACC[v[0]][1] < "2014-01-01" for v in SRC.values()), "a filing accepted after 2013-12-31"

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if early(v["published"])}
for key in ("history_vintages", "prints", "guides", "notes", "dividends", "events", "company_names", "splits"):
    sheet[key] = [x for x in sheet[key] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_amat.py's sheet"

for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in CLOSE, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END, (sid, day)
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Applied Materials, Inc., {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/6951/{acc.replace('-', '')}/{r[4]}", "supports": supports}
PUB = {s: v["published"] for s, v in sheet["sources"].items()}
assert [PUB[s] for s in SRC] == sorted(PUB[s] for s in SRC)
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
margin = lambda a, b: round(a / b * 100 + 0.0, 2)


def mil(v):
    """$ thousands in millions: whole ones where the filing prints millions."""
    s = f"{abs(v) / 1000:,.0f}" if v % 1000 == 0 else f"{abs(v) / 1000:,.1f}"
    return f"${s}M" if v >= 0 else f"$({s})M"


# ── rows: one line of the converted document, label | cells ──
LINES = {}
CELL = re.compile(r"^\(?-?\$? ?\(?[\d,]*\.?\d+\)?%?$|^[—–-]$")


def lines(sid):
    if sid not in LINES:
        load(sid)
        LINES[sid] = [norm(x) for x in open(FILE[sid], encoding="utf-8")]
    return LINES[sid]


def val(c):
    c = re.sub(r"[$,% ]", "", c)
    return 0.0 if c in ("—", "–", "-") else -float(c.strip("()")) if c.startswith("(") else float(c)


def start(sid, after):
    """The line of a table's heading: the first that a unit of money follows (a contents page names the statements too), else the first."""
    ls = lines(sid)
    hits = [i for i, x in enumerate(ls) if re.search(after, x)]
    assert hits, (sid, "no heading", after)
    return next((i for i in hits if any(re.search(r"\(In (thousands|millions)", x) for x in ls[i:i + 12])), hits[0])


def row(sid, label, after=None, n=None, nth=0, optional=False):
    """The numbers of the nth line after the heading 'after' whose label matches in full; n: how many it must have."""
    ls = lines(sid)
    a = 0
    if after:
        a = start(sid, after)
    hits = 0
    for x in ls[a:]:
        c = [y.strip() for y in x.split("|")]
        if len(c) > 1 and re.fullmatch(rf"(?:{label})(?: ?\(Notes? [^)]*\))?", c[0]) and all(CELL.match(y) for y in c[1:]) and (n is None or len(c) - 1 == n):
            if hits == nth:
                check(sid, x)
                return [val(y) for y in c[1:]]
            hits += 1
        if optional and re.match(r"Weighted average number of shares", x):       # the end of the statement
            return None
    assert optional, (sid, "no row", label, after)
    return None


def unit(sid, after):
    """1 where the table is in $ thousands, 1000 where it is in $ millions."""
    a = start(sid, after)
    m = next(re.search(r"\(In (thousands|millions)", x) for x in lines(sid)[a:a + 12] if re.search(r"\(In (thousands|millions)", x))
    return 1 if m[1] == "thousands" else 1000


ST, BS, RC = r"^(?:UNAUDITED )?CONSOLIDATED (?:CONDENSED )?STATEMENTS OF OPERATIONS$", r"^(?:UNAUDITED )?CONSOLIDATED (?:CONDENSED )?BALANCE SHEETS\*?$", r"^(?:UNAUDITED )?RECONCILIATION OF GAAP TO NON-GAAP (?:ADJUSTED )?RESULTS"
L = {"sales": "Net sales", "cost": "Cost of products sold", "gp": r"Gross (?:margin|profit)", "rd": "Research, development and engineering", "ms": "Marketing and selling", "ga": "General and administrative",
     "sg": "Selling, general and administrative", "gw": r"Impairment of goodwill(?: and intangible assets)?", "rs": r"Restructuring (?:charges )?and asset impairments",
     "gain": r"(?:Gain|Loss \(gain\)) on sale of facilit(?:y|ies)(?:, net)?", "oi": r"(?:Income(?: \(loss\))?|Loss) from operations", "pt": r"(?:Income(?: \(loss\))?|Loss) before income taxes",
     "tax": r"Provision(?: \(benefit\))? for income taxes", "ni": r"Net income(?: \(loss\))?"}
L_EPS = r"(?:Basic and )?[Dd]iluted"


def statement(sid, after=ST):
    """Every line of the income statement, column by column, in $ thousands; EPS and diluted shares."""
    u = unit(sid, after)
    out = {}
    for key, lab in L.items():
        v = row(sid, lab, after, optional=key in ("ms", "ga", "sg", "gw", "gain"))
        out[key] = [int(round(x)) * u for x in v] if v else None
    n = len(out["sales"])
    zero = [0] * n
    for key in ("gw", "gain", "ms", "ga", "sg"):
        out[key] = out[key] or zero
    out["sga"] = [a + b + c for a, b, c in zip(out["ms"], out["ga"], out["sg"])]
    e = row(sid, L_EPS, after)
    out["eps"], out["sh"] = e, [x * u / 1000 for x in row(sid, "Diluted", after, nth=1 if row(sid, L_EPS, after, nth=0) == row(sid, "Diluted", after, nth=0) else 0)]
    for j in range(n):
        assert abs(out["sales"][j] - out["cost"][j] - out["gp"][j]) <= (u > 1) * u, (sid, j, "gross margin")
        # a gain on facilities stands below the expenses with its sign printed either way: an income of 21,837 in FY2008, (27) and (28) as a negative expense
        g = [out["gp"][j] - out["rd"][j] - out["sga"][j] - out["gw"][j] - out["rs"][j] + s * out["gain"][j] for s in (1, -1)]
        assert min(abs(x - out["oi"][j]) for x in g) <= (u > 1) * u, (sid, j, "operating income", g, out["oi"][j])
        assert abs(out["pt"][j] - out["tax"][j] - out["ni"][j]) <= (u > 1) * u and abs(out["ni"][j] / 1000 / out["sh"][j] - out["eps"][j]) < 0.0056, (sid, j, "net income")
    return out


ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
NEXT = {1: "Q2 FY{} print (the quarter ends in late April or early May)", 2: "Q3 FY{} print (the quarter ends in late July or early August)",
        3: "Q4 FY{} print (the quarter ends in late October)", 4: "Q1 FY{} print (the quarter ends in late January)"}
Q = {}
for p in sheet["prints"]:
    r = p["raw"]
    Q[p["quarter"]] = dict(source=p["source"], sales=r["sales_k"], gp=r["gross_profit_k"], oi=r["op_income_k"], rd=r["rd_k"], sga=r["sga_k"], inv=r["inventory_k"], eps=p["eps_q"],
                           orders=re.search(r"new orders \$(\S+) against", p["activity_note"])[1], backlog=re.search(r"backlog \$(\S+) against", p["activity_note"])[1])
PR, RECON, FULL = [], {}, {}
near = lambda a, b: abs(a - b) <= 501          # equal, or equal once rounded to $ millions


def recon(sid, col):
    """The lines between reported and non-GAAP net income of one column: [(label, amount)], in $ thousands; they add up."""
    ls = lines(sid)
    u = 1 if any("(In thousands" in x for x in ls[next(i for i, x in enumerate(ls) if re.search(RC, x)):][:8]) else 1000
    i0 = next(i for i, x in enumerate(ls) if re.match(r"Reported net income(?: \(loss\))? ?(?:-|\()? ?GAAP basis\)? \|", x))
    i1 = next(i for i in range(i0, len(ls)) if re.match(r"Non-GAAP (?:adjusted )?net income(?: \(loss\))? \|", ls[i]))
    out = []
    for x in ls[i0:i1 + 1]:
        c = [y.strip() for y in x.split("|")]
        check(sid, x)
        out.append((re.sub(r" ?\d(?:, ?\d)*$", "", c[0]), int(round(val(c[1 + col]))) * u))
    assert abs(sum(v for _, v in out[:-1]) - out[-1][1]) <= (u > 1) * 3 * u, (sid, col, "the reconciliation does not add up", out)
    return out


def add_print(q, end, orders_quote, backlog_b, backlog_quote, quote, extra_margin="", extra_sales="", col=None):
    s = next(k_ for k_, v in SRC.items() if v[2].startswith(q + " ") or v[2].startswith(f"Q4 and full-year {q[3:]} ") and q[1] == "4")
    n, y = int(q[1]), 2000 + int(q[-2:])
    old, prev = Q[f"Q{n} FY{(y - 1) % 100:02d}"], Q[f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"]
    x = statement(s)
    # the year-ago column: the second, or the third where the release prints the quarter before too
    j = next(j for j in range(1, len(x["sales"])) if near(x["sales"][j], old["sales"]))
    if j == 2:
        assert near(x["sales"][1], prev["sales"]) and near(x["oi"][1], prev["oi"]) and x["eps"][1] == prev["eps"], (q, "the quarter before")
    me = {k_: x[k_][0] for k_ in ("sales", "gp", "oi", "rd", "sga", "rs", "gw", "gain", "pt", "tax", "ni", "eps", "sh")}
    yo = {k_: x[k_][j] for k_ in ("sales", "gp", "oi", "rd", "sga", "rs", "gw", "gain", "eps")}
    diff = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga") if not near(yo[k_], old[k_]) and not (yo[k_] % 1000 == 0 and k_ == "sga" and abs(yo[k_] - old[k_]) <= 1001)] + (["eps"] if yo["eps"] != old["eps"] else [])
    assert diff == MOVED.get(q, []), (q, "the year-ago column differs from that quarter's own release", diff, yo, old)
    ub = unit(s, BS)
    b = lambda lab: int(round(row(s, lab, BS)[0])) * ub
    me.update(source=s, inv=b("Inventories"), cash=b("Cash and cash equivalents"), sti=b("Short-term investments"), lti=b("Long-term investments"), ltd=b("Long-term debt"))
    cp = row(s, "Current portion of long-term debt", BS, optional=True) if any(z.startswith("Current portion of long-term debt |") for z in lines(s)) else None
    me["debt"] = me["ltd"] + (int(round(cp[0])) * ub if cp else 0)
    if s in TENQ:                                # the 10-Q repeats the release
        SRC["Q" + s] = (TENQ[s], TQ, "", "")
        keep = {k_: list(v) for k_, v in CHECK.items()}
        z = statement("Q" + s, r"^(?:UNAUDITED )?CONSOLIDATED CONDENSED STATEMENTS OF OPERATIONS$")
        d = [k_ for k_ in ("sales", "gp", "oi", "rd", "sga", "pt", "ni", "eps") if z[k_][0] != me[k_] and not (k_ != "eps" and near(z[k_][0], me[k_]))]
        assert not d and near(int(row("Q" + s, "Inventories", BS)[0]) * unit("Q" + s, BS), me["inv"]), (q, "the 10-Q differs", d)
        CHECK.clear(), CHECK.update(keep)
        del SRC["Q" + s]
    c = row(s, "Consolidated", n=9)              # the segment table: orders, net sales, operating income of the quarter, the one before, the one a year before
    assert near(c[1] * 1000, me["sales"]) and near(c[4] * 1000, prev["sales"]) and near(c[2] * 1000, me["oi"]), (q, c)
    form = lambda v: f"{v / 1000:.2f}B" if v >= 1000 else f"{v:.0f}M"
    me["orders"] = form(c[0])
    assert form(c[3]) == prev["orders"] and form(c[6]) == old["orders"], (q, c, prev["orders"], old["orders"])
    if orders_quote:
        need(s, orders_quote)
    me["backlog"] = backlog_b
    if backlog_quote:
        need(s, backlog_quote)
    Q[q] = me
    rc = recon(s, 0)
    RECON[q] = rc
    assert rc[0][1] == me["ni"] or near(rc[0][1], me["ni"]), (q, rc[0])
    assert any(re.match("Certain items associated with acquisitions", a) for a, _ in rc)
    need(s, "amortization of purchased intangible assets")
    co = row(s, r"Non-GAAP (?:adjusted )?(?:net income(?: \(loss\))?|earnings) ?(?:—|–|-)? ?per diluted share", None)[0]
    r_ = dict(sales_k=me["sales"], sales_prior_k=yo["sales"], sales_prev_q_k=prev["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=yo["gp"], op_income_k=me["oi"], op_income_prior_k=yo["oi"],
              rd_k=me["rd"], rd_prior_k=yo["rd"], sga_k=me["sga"], sga_prior_k=yo["sga"], inventory_k=me["inv"], inventory_prior_k=old["inv"])
    m = lambda a, b_: a / b_ * 100
    ox, ox0, sg = me["rd"] + me["sga"], yo["rd"] + yo["sga"], pct(yo["sales"], me["sales"])
    gm, gm0, om, om0 = m(me["gp"], me["sales"]), m(yo["gp"], yo["sales"]), m(me["oi"], me["sales"]), m(yo["oi"], yo["sales"])

    def items(z):
        t_ = []
        if z["gw"]:
            t_.append(f"a {mil(z['gw'])} impairment of goodwill" + (" and intangible assets" if y == 2013 and z is me or y == 2014 else ""))
        if z["rs"] > 0:
            t_.append(f"{mil(z['rs'])} of restructuring and asset impairment charges")
        elif z["rs"] < 0:
            t_.append(f"a {mil(-z['rs'])} restructuring credit")
        if z["gain"]:
            t_.append(f"a {mil(abs(z['gain']))} net gain on the sale of facilities")
        return " and ".join(t_)

    mn = "margins as reported, operating margin " + (f"after {items(me)}" if items(me) else "with no restructuring charge") + (f"; the year-ago one after {items(yo)}" if items(yo) else "") + extra_margin
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    m_ = re.search(r"SANTA CLARA, Calif\., (\w+?)\.? (\d+), (20\d\d) —", load(s))
    assert t.hour >= 16 and dt.datetime.strptime(f"{m_[1][:3]} {m_[2]} {m_[3]}", "%b %d %Y").date() == t.date(), (s, m_[0], t)
    check(s, m_[0])
    pb, bn = prev["backlog"], backlog_b
    bl = f"; backlog ${bn} against ${pb}" if bn and pb else f"; backlog ${bn}" if bn else "; the release gives no backlog"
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
        "activity_note": f"new orders ${me['orders']} against ${prev['orders']} the quarter before{bl}",
        "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "outlook": need(s, quote)})
    if n == 4:
        k_ = next(j_ for j_ in range(2, len(x["sales"])) if x["sales"][j_] > 2 * me["sales"])
        FULL[y] = {a: x[a][k_] for a in ("sales", "gp", "oi", "rs", "gw", "pt", "tax", "ni", "eps", "sh")} | {"prior": x["sales"][k_ + 1], "recon": recon(s, 3), "source": s}      # the quarter, the two compared, then the year


MOVED = {}
VAR = "; the quarter includes Varian, bought on November 10, 2011, the year-ago one does not"
W14 = "; the quarter has 14 weeks, the year-ago one 13"
add_print("Q1 FY10", "2010-01-31", None, None, None, "Applied enters its second quarter with considerable momentum, and we are off to an excellent start for the year.", extra_sales=W14)
need("AT38", "Fiscal year 2010 is a 53-week year with 14 weeks in the first quarter.")
add_print("Q2 FY10", "2010-05-02", "Orders of $2.53 billion up 29% quarter over quarter", "2.99B", "Backlog increased by $59 million to $2.99 billion",
          "Global demand for computing and consumer electronics is giving our customers the confidence to make significant capacity additions",
          extra_margin="; the cost of sales takes in 'an $83 million inventory charge related to thin film solar manufacturing equipment'")
need("AT40", "an $83 million inventory charge related to thin film solar manufacturing equipment")
add_print("Q3 FY10", "2010-08-01", None, "3.13B", "Backlog increased by $136 million to $3.13 billion.",
          "During the quarter, we took actions that focus our Energy and Environmental Solutions segment on our most promising opportunities in solar and advanced energy",
          extra_margin="; the cost of sales takes in 'inventory-related charges of approximately $250 million' of the restructured solar business")
need("AT42", "inventory-related charges of approximately $250 million")
add_print("Q4 FY10", "2010-10-31", "Q4 orders of $3.03 billion up 11 percent over Q3 led by solar and semiconductor equipment", "3.24B", "Backlog increased by $114 million to $3.24 billion.",
          "We are seeing strong momentum in our business as we enter 2011, fueled by accelerated innovation and market share gains.")
add_print("Q1 FY11", "2011-01-30", "Applied generated orders of $2.97 billion", "3.54B", "Backlog increased by $292 million to $3.54 billion.",
          "Applied’s solid first quarter was driven by continued strength in semiconductor systems and record profitability in solar", extra_sales="; the quarter has 13 weeks, the year-ago one 14")
add_print("Q2 FY11", "2011-05-01", "Applied generated orders of $3.19 billion", "3.88B", "Backlog increased by $344 million to $3.88 billion.",
          "Applied delivered one of the best quarters in the company’s history, including record net sales in our solar business")
add_print("Q3 FY11", "2011-07-31", "Applied generated orders of $2.39 billion", "3.24B", "Backlog decreased by $637 million to $3.24 billion and included $248 million in negative adjustments.",
          "we are seeing softness in our business resulting from the uncertain economic environment and overcapacity in solar.")
add_print("Q4 FY11", "2011-10-30", "Applied generated orders of $1.60 billion", "2.39B", "Backlog decreased by $851 million to $2.39 billion and included $271 million in negative adjustments.",
          "Applied’s record year was driven by strength in our silicon business and our highest-ever revenue in solar and services")
add_print("Q1 FY12", "2012-01-29", "Applied generated orders of $2.01 billion", "2.2B", "Backlog decreased by $230 million from the fourth quarter to $2.2 billion.",
          "Global demand for mobile devices is driving a third consecutive year of strong capital investment by semiconductor customers", extra_sales=VAR)
add_print("Q2 FY12", "2012-04-29", "New orders were $2.77 billion, up 38 percent.", "2.37B", "Ending backlog was $2.37 billion, up 10 percent.",
          "Our strong performance in the quarter was driven by growing global demand for mobile products such as smartphones and tablets", extra_sales=VAR)
add_print("Q3 FY12", "2012-07-29", "Applied generated orders of $1.80 billion", "1.82B", "Backlog decreased by $551 million to $1.82 billion.",
          "We delivered solid financial performance in line with our outlook despite challenging industry conditions in semiconductor, display and solar", extra_sales=VAR)
add_print("Q4 FY12", "2012-10-28", "Applied generated orders of $1.47 billion", "1.6B", "Backlog decreased by $215 million to $1.6 billion and included negative adjustments of $42 million.",
          "We see improving business conditions entering 2013, with orders projected to increase after bottoming in the fourth quarter", extra_sales=VAR)
add_print("Q1 FY13", "2013-01-27", "Applied generated orders of $2.11 billion", "2.11B", "Backlog increased by 31 percent sequentially to $2.11 billion including negative adjustments of $40 million.",
          "with our semiconductor orders up over 80 percent from the previous quarter, we are optimistic about the potential of our markets this year")
add_print("Q2 FY13", "2013-04-28", None, "2.30B", "Backlog increased by 9 percent sequentially to $2.30 billion including negative adjustments of $102 million.",
          "We are seeing increasing pull from some of our largest strategic customers for our key enabling technologies.")
add_print("Q3 FY13", "2013-07-28", None, "2.29B", "Backlog was approximately flat sequentially at $2.29 billion including negative adjustments of $28 million.",
          "Consumers’ appetite for mobile devices and larger TVs is driving healthy demand for our semiconductor and display equipment")
add_print("Q4 FY13", "2013-10-27", "Fourth quarter orders of $2.09 billion up 5 percent sequentially", "2.37B", "Backlog grew 4 percent to $2.37 billion including negative adjustments of $21 million.",
          "we expect stronger investment by our semiconductor and display customers")

# ── full years: the statements of the 10-Ks, latest year first, against the Q4 releases and the quarters ──
YEAR = {"AT45": 2010, "AT54": 2011, "AT62": 2012, "AT70": 2013}
DOC = {s: f"FY{y} 10-K" for s, y in YEAR.items()}
IS = {}
for s, y in YEAR.items():
    a = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
    z = statement(s, a)
    u = unit(s, a)
    IS[y] = z
    f = FULL[y]
    for key in ("sales", "gp", "oi", "rs", "gw", "pt", "tax", "ni", "eps", "sh"):
        assert z[key][0] == f[key] or near(z[key][0], f[key]) and key != "eps", (y, key, z[key][0], f[key])
    for key in ("sales", "gp", "oi"):
        t_ = sum(Q[f"Q{i} FY{y % 100:02d}"][key] for i in (1, 2, 3, 4))
        assert abs(t_ - z[key][0]) <= 2001, (y, key, t_, z[key][0])
    for d_ in (1, 2):                                        # the 10-Ks repeat the earlier years
        if y - d_ in IS:
            assert all(near(z[key][d_], IS[y - d_][key][0]) for key in ("sales", "gp", "oi", "pt", "ni")) and z["eps"][d_] == IS[y - d_]["eps"][0], (y, d_)
        else:
            v0 = sheet["history_vintages"][-1]
            assert near(z["sales"][d_], v0["revenue_usd_b"][str(y - d_)] * 1e6) and (str(y - d_) in v0["eps_excluded"] and z["eps"][d_] == -0.23 or z["eps"][d_] == v0["eps_normalized"].get(str(y - d_))), (y, d_)
    ocf, cap = row(s, "Cash provided by operating activities", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", 3), row(s, "Capital expenditures", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", 3)
    z["ocf"], z["capex"] = int(ocf[0]) * u, -int(cap[0]) * u
assert [IS[y]["eps"][0] for y in (2010, 2011, 2012, 2013)] == [0.70, 1.45, 0.09, 0.21]

# ── TESTS: the one-off test and its mirror (the AAPL FY2002 and AVGO FY2018 tests) on the reconciliation of each Q4 release, after tax (the LRCX, PFE and
# BMY measure): the release's single tax line shared pro rata over the items before tax, listed tax items whole. "Certain items associated with
# acquisitions" (the amortization of purchased intangibles, with inventory fair value adjustments the release does not separate) recur and stay in ──
EX, TEST = {}, {}
for y, f in FULL.items():
    rc = f["recon"]
    assert near(rc[0][1], f["ni"]), (y, rc[0], f["ni"])
    body = rc[1:-1]
    is_tax = lambda a: re.match(r"Income tax effect", a)
    is_rec = lambda a: re.match(r"Certain items associated with acquisitions", a)
    is_ti = lambda a: re.match(r"Reinstatement|Resolution", a)
    line = sum(v for a, v in body if is_tax(a))
    rec = sum(v for a, v in body if is_rec(a))
    ti = sum(v for a, v in body if is_ti(a))
    one = [(a, v) for a, v in body if not (is_tax(a) or is_rec(a) or is_ti(a)) and v]
    pre = sum(v for _, v in one)
    after = pre + line * pre / (pre + rec) + ti
    wo = (f["ni"] + after) / 1000 / f["sh"]
    TEST[y] = dict(items=one, tax_items=ti, pre=pre, after=after, eps=f["eps"], without=wo, share=f["ni"] / (f["ni"] + after))
    print(f"FY{y} one-off test: reported {usd(f['eps'])}, one-offs {mil(round(pre / 1000) * 1000)} before tax and {mil(round(after / 1000) * 1000)} after, EPS without them {usd(wo)}, reported at {TEST[y]['share'] * 100:.0f}%", one, ti)
assert [y for y, t_ in TEST.items() if not 0.5 < t_["share"] < 2] == [2012, 2013], TEST
low = lambda a: a[0].lower() + a[1:] if not a.startswith("Varian") else a
CO = {}
for y, s in ((2010, "AT43"), (2011, "AT53"), (2012, "AT61"), (2013, "AT69")):
    CO[y] = row(s, r"Non-GAAP (?:adjusted )?(?:net income(?: \(loss\))?|earnings) ?(?:—|–|-)? ?per diluted share", None, 5)
assert [CO[y][3] for y in CO] == [0.88, 1.30, 0.75, 0.59] and CO[2010][4] == -0.05
for y in (2012, 2013):
    t_ = TEST[y]
    its = ", ".join(f"{mil(v)} {low(a)}" for a, v in t_["items"] if v > 0)
    dn = [f"a {mil(-v)} {low(a)}" for a, v in t_["items"] if v < 0] + ([f"{mil(-t_['tax_items'])} of tax credits and settlements"] if t_["tax_items"] < 0 else [])
    EX[y] = (f"distorted by one-off charges: {usd(t_['eps'])} a diluted share as reported, about {usd(t_['without'])} without the items the Q4 FY{y % 100:02d} release lists ({its}; less {' and '.join(dn)}), "
             f"after tax, so under half; the company's own {usd(CO[y][3])} also leaves out the amortization of purchased intangible assets, so no figure stands in; excluded as the latest year, it stays a gap after")
W09 = sheet["history_vintages"][-1]["eps_excluded"]["2009"] + "; the Q4 FY10 release restates the company's figure, with stock compensation back in, to $(0.05), a loss too"


def fya(y):
    f = FULL[y]
    q4 = f"Q4 FY{y % 100:02d} release"
    out = y in EX
    return {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": None if out else f["eps"], "revenue_usd_b": round(f["sales"] / 1e6, 6), "diluted_shares_m": round(f["sh"], 3),
            "normalization_note": f"FY{y % 100:02d} " + ("excluded: distorted by one-off charges" if out else f"GAAP {usd(f['eps'])}") + f" ({q4})",
            "op_margin": margin(f["oi"], f["sales"]), "op_margin_note": f"FY{y % 100:02d} income from operations {mil(f['oi'])} / net sales {mil(f['sales'])} ({q4})",
            "pretax_margin": margin(f["pt"], f["sales"]), "pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(f['pt'])} / net sales {mil(f['sales'])} ({q4})",
            "gross_margin": margin(f["gp"], f["sales"]), "sales_growth": r1(pct(f["prior"], f["sales"])), "tax_rate": round(f["tax"] / f["pt"], 4),
            "tax_note": f"FY{y % 100:02d} income taxes {mil(f['tax'])} / pre-tax {mil(f['pt'])}", **({"excluded_note": EX[y]} if out else {})}


for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])

# ── the vintages ──
def says(sid, *texts):
    """The first of these wordings (straight or curled apostrophes) that the filing prints."""
    for t_ in texts:
        for z in (t_, t_.replace("'", "’"), t_.replace("’", "'")):
            if norm(z) in load(sid):
                return check(sid, z)
    raise AssertionError((sid, texts))


BIZ = {"AT45": "Applied is the world’s largest semiconductor fabrication equipment supplier based on revenue", "AT62": "Applied is one of the world’s largest semiconductor fabrication equipment suppliers based on revenue",
       "AT70": "provides manufacturing equipment, services and software to the global semiconductor, flat panel display, solar photovoltaic (PV) and related industries"}
BIZ["AT54"] = BIZ["AT45"]
CYC = "it is highly cyclical, based on capital equipment investment by major semiconductor, flat panel display, solar PV and other manufacturers"
IND = "Each of Applied’s businesses is subject to highly cyclical industry conditions"
COMP = "The industries in which Applied operates are highly competitive and characterized by rapid technological change"
KEEP = "Applied currently anticipates that it will continue to pay cash dividends on a quarterly basis in the future"
RATE = {"AT45": ("0.07", 2010), "AT54": ("0.08", 2011), "AT62": ("0.09", 2012), "AT70": ("0.10", 2013)}
AUTH = {"AT45": ["On March 8, 2010, Applied’s Board of Directors approved a new stock repurchase program authorizing up to $2.0 billion in repurchases over the next three years ending in March 2013"],
        "AT62": ["On March 5, 2012, Applied's Board of Directors approved a new stock repurchase program authorizing up to $3.0 billion in repurchases over the next three years ending in March 2015",
                 "At October 28, 2012, $1.8 billion remains available for future stock repurchases under the new repurchase program"],
        "AT70": ["On March 5, 2012, Applied's Board of Directors approved a new stock repurchase program authorizing up to $3.0 billion in repurchases over the next three years ending in March 2015",
                 "At October 27, 2013, $1.6 billion remains available for future stock repurchases under this repurchase program"]}
AUTH["AT54"] = AUTH["AT45"]
SEG = ["Silicon Systems Group", "Applied Global Services", "Display", "Energy and Environmental Solutions"]
FYE = {2010: "2010-10-31", 2011: "2011-10-30", 2012: "2012-10-28", 2013: "2013-10-27"}
RISK = "the adoption of cloud-based memory storage particularly for mobility products, and the associated inhibiting effect on NAND bit growth rates"
clouds = lambda s: len(re.findall(r"\bcloud", load(s), re.I))
assert [clouds(s) for s in YEAR] == [0, 0, 2, 1], [clouds(s) for s in YEAR]
listed = "is not read as Applied's: in a list of risks the {} 10-K names '{}', a matter of how much memory its customers sell, and nothing in it displaces the equipment that Applied makes"
READS = {"AT54": {"CLOUD": "is not read as Applied's: the FY2011 10-K does not contain the word"},
         "AT62": {"CLOUD": listed.format("FY2012", need("AT62", RISK)) + f"; it also names the cloud as a source of demand ('{need('AT62', 'Mobility, connectivity and cloud computing trends drove the semiconductor industry spending')}')"},
         "AT70": {"CLOUD": listed.format("FY2013", need("AT70", RISK))}}
VINT, before = [], sheet["history_vintages"][-1]


def segments(s, u, total):
    """The four segments' net sales in the segment note: consecutive rows of five figures that add to net sales, the latest year first."""
    ls, found = lines(s), []
    for i in range(len(ls) - 3):
        c = [[y_.strip() for y_ in ls[i + k_].split("|")] for k_ in range(4)]
        if [x[0] for x in c] == SEG and all(len(x) == 6 and all(CELL.match(y_) and "%" not in y_ for y_ in x[1:]) for x in c):
            v = [int(val(x[1])) * u for x in c]
            found.append((sum(v), v, [ls[i + k_] for k_ in range(4)]))
    out = []
    for want in total:
        t_, v, rows = next(z for z in found if abs(z[0] - want) <= 2 * (u - 1))
        for x in rows:
            check(s, x)
        out.append(v)
    return out


for s, y in YEAR.items():
    doc, z = DOC[s], IS[y]
    u = unit(s, r"^CONSOLIDATED STATEMENTS OF OPERATIONS$")
    eps, rev, sh = ({**{k_: v for k_, v in before[f].items() if int(k_) > y - 10}} for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
    es, rs, ss = ({**{k_: v for k_, v in before[f].items() if int(k_) > y - 10}} for f in ("eps_sources", "revenue_sources", "shares_sources"))
    exc = {k_: v for k_, v in before["eps_excluded"].items() if int(k_) > y - 10}
    exc["2009"] = W09
    five = row(s, "Net sales", r"^Fiscal Year\(1\) \|", 5)          # the five-year table, for the two years the statement no longer holds
    for d_ in range(5):
        yy = str(y - d_)
        v = z["sales"][d_] if d_ < 3 else five[d_] * 1000
        assert near(five[d_] * 1000, v) and (yy not in rev or near(rev[yy] * 1e6, v)), (s, yy, v)
        rev[yy], rs[yy] = round(v / 1e6, 6), s
        if d_ < 3:
            es[yy], ss[yy], sh[yy] = s, s, round(z["sh"][d_], 3)
            if int(yy) in EX:
                exc[yy] = EX[int(yy)]
            elif z["eps"][d_] > 0:
                eps[yy] = z["eps"][d_]
            else:
                assert yy in exc, (s, yy)
    srt = lambda d_: {k_: d_[k_] for k_ in sorted(d_, key=int)}
    eps, rev, sh, es, rs, ss, exc = map(srt, (eps, rev, sh, es, rs, ss, exc))
    assert len(rev) == len(sh) == 10 and set(eps) | set(exc) == set(rev), (s, eps, exc)
    seg = segments(s, u, z["sales"][:2])
    rate, fy_ = RATE[s]
    if s == "AT54":                                                    # a table of the year's declarations
        for d_ in ("March 8, 2011 | June 1, 2011 | June 22, 2011", "June 6, 2011 | August 31, 2011 | September 21, 2011", "September 13, 2011 | November 23, 2011 | December 14, 2011"):
            need(s, d_ + " | $ 0.08")
        div = f"${rate} a quarter, declared on March 8, June 6 and September 13, 2011 ({doc})"
    else:
        old_ = f"{float(rate) - .01:.2f}"
        div = says(s, f"During fiscal {fy_}, Applied's Board of Directors declared three quarterly cash dividends in the amount of ${rate} per share each and one quarterly cash dividend in the amount of ${old_} per share",
                   f"During fiscal {fy_}, Applied's Board of Directors declared three quarterly cash dividends of ${rate} per share each and one quarterly cash dividend of ${old_} per share")
        div = f"${rate} a quarter: '{div}' ({doc})"
    keep, cyc, ind, comp = says(s, KEEP), says(s, CYC), says(s, IND), says(s, COMP)
    biz = says(s, BIZ[s])
    au = "; ".join(f"'{says(s, a)}'" for a in AUTH[s])
    names = {k_: v for k_, v in {"AT6": "Q4 FY03 release", "AT8": "Q4 FY04 release", "AT9": "FY2004 10-K", "AT10": "FY2005 10-K", "AT18": "FY2007 10-K", "AT25": "FY2008 10-K", "AT36": "FY2009 10-K", **DOC}.items()}
    adj = [yy for yy in ("2002", "2003", "2004") if yy in eps]
    gaap = {"2002": "$0.16", "2003": "$(0.09), a loss", "2004": "$0.78"}
    v_ = {
        "published": PUB[s], "sources": list(dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()) | set(rs.values()) | {"AT43"} | {FULL[y_]["source"] for y_ in EX if str(y_) in exc},
                                                                    key=lambda t_: int(t_[2:])))), "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": (f"Applied '{biz}'" if s == "AT70" else f"'{biz}'") + f". CYCLICAL on its own words: its business is usually not seasonal, but '{cyc}'; '{ind}'. '{comp}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": exc, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): FYE[y]},
        "normalization": ("diluted EPS, each year from the latest filing that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({names[es[yy]]})" for yy, e in eps.items())
                          + "; " + ", ".join(f"FY{yy[2:]}" for yy in adj) + (" is" if len(adj) == 1 else " are") + " the company's 'ongoing' figure" + ("" if len(adj) == 1 else "s") + " without the special items it lists (GAAP "
                          + "; ".join(f"FY{yy[2:]} {gaap[yy]}" for yy in adj) + "), the other years GAAP"
                          + ("; FY2001 is before the $(0.16) effect of an accounting change" if "2001" in eps else "")
                          + "; from FY06 the company's own figures also leave out the amortization of purchased intangible assets, so they are not used"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(z["oi"][0], z["sales"][0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations {mil(z['oi'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_pretax_margin": margin(z["pt"][0], z["sales"][0]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(z['pt'][0])} / net sales {mil(z['sales'][0])} ({doc})",
        "prev_fy_gross_margin": margin(z["gp"][0], z["sales"][0]), "prev_fy_sales_growth": r1(pct(z["sales"][1], z["sales"][0])),
        "tax_rate": round(z["tax"][0] / z["pt"][0], 4), "tax_note": f"FY{y % 100:02d} income taxes {mil(z['tax'][0])} / pre-tax {mil(z['pt'][0])} ({doc})",
        "fcf_b": round((z["ocf"] - z["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"cash provided by operating activities {mil(z['ocf'])} less capital expenditures {mil(z['capex'])}",
        "dividend_annual": round(float(rate) * 4, 2), "dividend_note": div,
        "cash_return_text": f"a dividend of ${rate} a quarter ('{keep}', {doc}); on share repurchases: {au} ({doc})",
        "business_line": "equipment, services and software to make semiconductor chips, flat panel displays and solar cells",
        "groups": [[n_, round(a / 1e6, 6), r1(pct(b_, a))] for a, b_, n_ in sorted(zip(seg[0], seg[1], SEG), reverse=True)], "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})",
        "company": "Applied Materials, Inc.", "exchange": "Nasdaq", "symbol": "AMAT", "pe_window_start": None, **({"theme_reads": READS[s]} if s in READS else {})}
    says(s, "fiscal year ends on the last Sunday in October")
    VINT.append(v_)
    before = v_

# ── the outlooks: next quarter's net sales as a change on the quarter before (the AMD and MRVL rule: read against the year-ago quarter), and fiscal years ──
def words(s, fy, doc, quarter, text):
    return {"fy": fy, "published": PUB[s], "source": s, "doc": doc, "quarter": quarter, "words": need(s, text)}


def seq(s, quarter, rng, text, display):
    fy, n = 2000 + int(quarter[-2:]), int(quarter[1])
    pq, pr = f"Q{(n - 2) % 4 + 1} FY{(fy - (n == 1)) % 100:02d}", f"Q{n} FY{(fy - 1) % 100:02d}"
    assert Q[pq]["source"] == s
    lv = [round(Q[pq]["sales"] * (1 + x / 100)) for x in rng]
    need(s, text)
    return {"fy": fy, "published": PUB[s], "source": s, "doc": f"{pq} release", "quarter": quarter, "seq_stated": True, "seq_pct": rng, "level_k": lv, "prev_label": pq, "prev_sales_k": Q[pq]["sales"],
            "prior_label": pr, "prior_sales_k": Q[pr]["sales"], "prior_source": Q[pr]["source"], "yoy_pct": [r1(pct(Q[pr]["sales"], x)) for x in lv], "quote": text, "display": display}


def eps_words(s, text):
    """The outlook's non-GAAP EPS range for the quarter, as the release gives it."""
    m = re.search(r"\$?(\d+\.?\d*)( cents)? to \$?(\d+\.?\d*)( cents)?", need(s, text))
    lo, hi = (float(x) / (100 if m[4] else 1) for x in (m[1], m[3]))
    return f"non-GAAP EPS of ${lo:.2f} to ${hi:.2f} for the quarter (without acquisition charges, so display only)"


NG = "The company expects non-GAAP EPS to be in the range of $"
FY12 = "The company now expects net sales to be at the high end of the range of $9.1 billion to $9.5 billion"
FY12E = "non-GAAP EPS to be at the high end of the range of $0.85 to $0.95"
need("AT57", FY12E), need("AT57", "excludes known charges related to completed acquisitions of approximately $0.23 per share but does not exclude other non-GAAP adjustments that may arise subsequent to this release")
need("AT57", "provided on March 28, 2012")
S11 = IS[2011]["sales"][0]
GUIDES = [
    seq("AT38", "Q2 FY10", [15, 25], "For the second quarter of fiscal 2010, Applied expects quarter over quarter net sales growth of between 15 percent and 25 percent.", eps_words("AT38", NG + "0.17 to $0.22")),
    words("AT38", 2010, "Q1 FY10 release", "FY2010", "For fiscal 2010, Applied expects net sales to grow by more than 50 percent, an increase from the previous outlook of greater than 30 percent."),
    words("AT39", 2010, "Q1 FY10 10-Q", "FY2010", "Applied currently expects net sales in fiscal 2010 to be greater than net sales in fiscal 2009."),
    seq("AT40", "Q3 FY10", [-2, 5], "For the third quarter of fiscal 2010, Applied expects net sales to be in the range of down two percent to up five percent quarter over quarter.", eps_words("AT40", NG + "0.22 to $0.26")),
    words("AT40", 2010, "Q2 FY10 release", "FY2010", "On March 30, 2010, Applied raised its fiscal year net sales outlook to growth of more than 60 percent over fiscal 2009."),
    seq("AT42", "Q4 FY10", [0, 5], "For the fourth quarter of fiscal 2010, Applied expects net sales to be in the range of flat to up 5 percent quarter over quarter.", eps_words("AT42", NG + "0.28 to $0.32")),
    seq("AT43", "Q1 FY11", [-15, -8], "For the first quarter of fiscal 2011, Applied expects net sales to be down in the range of 8 percent to 15 percent quarter over quarter.", eps_words("AT43", NG + "0.30 to $0.34")),
    seq("AT46", "Q2 FY11", [0, 5], "For the second quarter of fiscal 2011, Applied expects net sales to be in the range of flat to up 5 percent quarter over quarter.", eps_words("AT46", NG + "0.34 to $0.38")),
    words("AT46", 2011, "Q1 FY11 release", "FY2011", "Expects record net sales of more than $11 billion and non-GAAP EPS of more than $1.50 in fiscal 2011"),
    seq("AT48", "Q3 FY11", [-10, -3], "For the third quarter of fiscal 2011, Applied expects net sales to be down in the range of 3 percent to 10 percent sequentially.", eps_words("AT48", NG + "0.31 to $0.37")),
    words("AT48", 2011, "Q2 FY11 release", "FY2011", "While near-term economic conditions have tempered our growth expectations, our outlook for the year remains strong"),
    seq("AT50", "Q4 FY11", [-30, -15], "For the fourth quarter of fiscal 2011, Applied expects net sales to be down in the range of 15 percent to 30 percent sequentially.", eps_words("AT50", NG + "0.16 to $0.24")),
    seq("AT53", "Q1 FY12", [-15, -5], "Applied expects net sales to be down 5 percent to 15 percent sequentially.", "'including the impact of the recent acquisition of Varian Semiconductor Equipment'; " + eps_words("AT53", NG + "0.08 to $0.16")),
    words("AT53", 2012, "Q4 FY11 release", "FY2012", "we expect the first half of fiscal 2012 to be impacted by the challenging economic environment"),
    seq("AT55", "Q2 FY12", [5, 15], "For the second quarter of fiscal 2012, Applied expects net sales to be up 5 percent to 15 percent sequentially.", eps_words("AT55", NG + "0.20 to $0.28")),
    seq("AT57", "Q3 FY12", [-10, 0], "For the third quarter of fiscal 2012, Applied expects net sales to be flat to down 10 percent sequentially.", eps_words("AT57", NG + "0.21 to $0.29")),
    {"fy": 2012, "published": PUB["AT57"], "source": "AT57", "doc": "Q2 FY12 release", "quarter": "FY2012", "level_stated": True, "level_k": [9100000, 9500000], "prior_label": "FY11", "prior_sales_k": S11,
     "prior_source": "AT54", "yoy_pct": [r1(pct(S11, x)) for x in (9100000, 9500000)], "quote": need("AT57", FY12),
     "display": (f"'{FY12E}', before charges for acquisitions of about $0.23 a share and with other adjustments left open, so no GAAP figure is derived; the release says that the ranges were first given on March 28, 2012")},
    seq("AT59", "Q4 FY12", [-40, -25], "For the fourth quarter of fiscal 2012, Applied expects net sales to be 25 percent to 40 percent lower sequentially.", eps_words("AT59", NG + "0.00 to $0.06")),
    seq("AT61", "Q1 FY13", [-15, 0], "For the first quarter of fiscal 2013, Applied expects net sales to be flat to down 15 percent sequentially.", eps_words("AT61", NG + "0.00 to $0.06")),
    seq("AT63", "Q2 FY13", [15, 25], "For the second quarter of fiscal 2013, Applied expects net sales to be up 15 to 25 percent sequentially.", eps_words("AT63", NG + "0.09 to $0.15")),
    words("AT64", 2013, "Q2 FY13 release", "Q3 FY13", "For the third quarter of fiscal 2013, Applied expects net sales to be up slightly from the previous quarter."),
    seq("AT66", "Q4 FY13", [0, 0], "For the fourth quarter of fiscal 2013, Applied expects net sales to be approximately flat as compared to the previous quarter.", eps_words("AT66", "Non-GAAP adjusted EPS is expected to be in the range of $0.16 to $0.20")),
    seq("AT69", "Q1 FY14", [3, 10], "For the first quarter of fiscal 2014, Applied expects net sales to be up 3 percent to 10 percent from the previous quarter.", eps_words("AT69", "Non-GAAP adjusted diluted EPS is expected to be in the range of 20 cents to 24 cents")),
]
need("AT53", "including the impact of the recent acquisition of Varian Semiconductor Equipment")
# every release with a 'Business Outlook' has its next-quarter entry
assert {g["source"] for g in GUIDES if g["quarter"].startswith("Q")} == {p["source"] for p in PR}

DIVS = [
    {"published": PUB["AT39"], "source": "AT39", "quarterly": 0.07, "note": f"$0.07 a quarter: '{need('AT39', 'On March 8, 2010, Applied’s Board of Directors approved an increase in the quarterly cash dividend to $0.07 per share')}' (Q1 FY10 10-Q)"},
    {"published": PUB["AT48"], "source": "AT48", "quarterly": 0.08, "note": f"$0.08 a quarter: '{need('AT48', 'we also raised our dividend by 14 percent to 8 cents per share')}' (Q2 FY11 release)"},
    {"published": PUB["AT58"], "source": "AT58", "quarterly": 0.09, "note": "$0.09 a quarter, declared on March 5, 2012 (Q2 FY12 10-Q)"},
    {"published": PUB["AT65"], "source": "AT65", "quarterly": 0.10, "note": "$0.10 a quarter: '" + says("AT65", "In March 2013, Applied's Board of Directors declared a quarterly cash dividend in the amount of $0.10 per share") + "' (Q2 FY13 10-Q)"}]
need("AT58", "March 5, 2012 | May 24, 2012 | June 14, 2012 | $0.09 | $115")
act = lambda s, text, topic="action": {"published": PUB[s], "source": s, "topic": topic, "text": text}
NOTES = [
    act("AT39", f"on March 8, 2010 the board '{need('AT39', 'approved a new stock repurchase program authorizing up to $2 billion in repurchases over the next three years ending in March 2013')}'", "buyback"),
    act("AT41", f"on July 21, 2010 it announced a plan to restructure Energy and Environmental Solutions 'in response to market conditions for thin film solar', and '{need('AT41', 'will discontinue sales to new customers of its SunFab™ fully-integrated lines')}', at a cost of '{need('AT41', 'approximately $375 million to $425 million, or $0.18 to $0.21 per share')}'"),
    act("AT44", f"on November 29, 2010 it settled with Samsung over the alleged misuse of confidential information, and '{need('AT44', 'will provide volume-based rebates on purchases of semiconductor products by Samsung')}' for three years"),
    act("AT47", f"on May 3, 2011 it agreed to buy Varian Semiconductor Equipment Associates for '{need('AT47', '$63 in cash')}' a share; '{need('AT47', 'Varian designs, manufactures, markets and services semiconductor processing equipment')}'"),
    act("AT49", f"on June 8, 2011 it issued senior notes of '{need('AT49', 'aggregate principal amount of $1.75 billion')}', due 2016, 2021 and 2041"),
    act("AT51", f"on September 8, 2011 it said that it expects '{need('AT51', 'a tax benefit of $177 million, or approximately $0.13 per diluted share')}' in the fourth quarter from an income tax refund"),
    act("AT52", f"on November 10, 2011 it completed the purchase of Varian for '{need('AT52', 'approximately $4.2 billion, net of cash acquired')}'"),
    act("AT56", f"on May 10, 2012 it announced a plan to restructure Energy and Environmental Solutions '{need('AT56', 'in light of challenging industry conditions affecting the solar photovoltaic (PV) and light-emitting diode (LED) equipment markets')}', at a cost of '{need('AT56', 'approximately $70 million to $100 million, or $0.04 to $0.06 per share')}'"),
    act("AT57", f"in the quarter to April 2012 it '{need('AT57', 'established a new three-year $3 billion share repurchase program')}'", "buyback"),
    act("AT60", f"on October 3, 2012 it approved a plan that is '{need('AT60', 'expected to affect approximately 900 to 1,300 positions, or 6 percent to 9 percent of its global workforce')}', with charges '{need('AT60', 'in the range of $180 million to $230 million')}'"),
    act("AT67", "on August 15, 2013 it named Gary Dickerson, its president, as chief executive from September 1, 2013"),
    act("AT68", f"on September 24, 2013 it agreed with Tokyo Electron on '{need('AT68', 'a strategic combination of their respective businesses')}' under a new Dutch holding company: one of its shares for each share of Applied, '{need('AT68', '3.25 HoldCo Ordinary Shares')}' for each of Tokyo Electron"),
    act("AT71", f"on December 12, 2013 it received a second request from the U.S. Department of Justice on the combination with Tokyo Electron agreed on September 24, 2013, which it '{need('AT71', 'continues to expect')}' to close '{need('AT71', 'in mid to second half of 2014')}'")]
need("AT41", "in response to market conditions for thin film solar"), need("AT47", "On May 3, 2011"), need("AT67", "has been appointed as Applied's President and Chief Executive Officer")

# ── prices: the 10-Ks' quarterly ranges of closing prices against Yahoo's closes ──
E_ = ["2008-10-26", "2009-01-25", "2009-04-26", "2009-07-26", "2009-10-25"] + [Q_["period_end"] for Q_ in PR]
PC = []
for s, y in YEAR.items():
    assert re.search(r"high and low closing sale prices", load(s)), s
    for yy in (y, y - 1):
        for i, nme in enumerate(("First quarter", "Second quarter", "Third quarter", "Fourth quarter")):
            hi, lo = row(s, nme, rf"^Fiscal {yy}$", 2)
            n = E_.index({2009: "2009-10-25"}.get(yy) or FYE[yy]) - 4 + i
            c = [CLOSE[d] for d in DAYS if E_[n] < d <= E_[n + 1]]
            PC.append((s, E_[n + 1], max(c) / hi - 1, min(c) / lo - 1))
worst = max(abs(x) for p in PC for x in p[2:])
print(f"price checks: {2 * len(PC)} quarterly highs and lows of closes in the 10-Ks for FY2009-FY2013; largest difference {worst * 100:.2f}%")
assert worst < 0.001, [p for p in PC if max(abs(p[2]), abs(p[3])) >= 0.001]

sheet["prints"] += PR
sheet["history_vintages"] += VINT
sheet["guides"] += GUIDES
sheet["notes"] += NOTES
sheet["dividends"] += DIVS
for key in ("prints", "history_vintages", "guides", "notes", "dividends"):
    assert [x["published"] for x in sheet[key]] == sorted(x["published"] for x in sheet[key]), key
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} guides, {sum(map(len, CHECK.values()))} strings on the new checklist")
