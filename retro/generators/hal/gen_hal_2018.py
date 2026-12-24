#!/usr/bin/env python3
"""
Extend retro/facts/HAL.json (Halliburton Company, NYSE: HAL, CIK 45012) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "HAL 2018-2021"). The readers are gen_hal.py's own and the row patterns gen_hal_2014.py's, both taken from their source.

    python3 retro/tools/edgar.py index 45012 DIR
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/hal/gen_hal_2018.py DIR       # -> retro/facts/HAL.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_hal_2014.py writes. To rebuild from
nothing, run gen_hal.py, gen_hal_2010.py, gen_hal_2014.py, then this file. Every figure is read from its own row by label. Asserted: the segments,
corporate costs and the line of charges add to operating income; the regions add to revenue; each year-ago quarter equals that quarter's own release, but
for the operating income of Q3 and Q4 2017 that the 2018 releases print $8M and $4M higher (RECAST); the quarters add to the year; each full year agrees
between the release and the 10-K; the 10-Ks repeat the earlier years' revenue, EPS and shares; each 10-Q repeats its release; the FY2017 10-K's prices
equal Yahoo's. Only filings dated to 2021-12-31 are read.

Figures without items: gen_hal_2014.py's rules. A quarter: the release's own figure where it gives one, else as reported. The year-ago quarter: the same
table's figure, else that quarter's own release's. A full year: the company's own figure in its Q4 release. 2016 stays out: the Q4 2017 release repeats
$(0.02). 2019 and 2020 are losses as reported and profits on the company's figure, so they stay in.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_hal.py"), encoding="utf-8").read()
_s14 = open(os.path.join(HERE, "gen_hal_2014.py"), encoding="utf-8").read()
_part = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a))]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_hal.py (constants)", "exec"))
RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "a370a7558ec59f03aad7d50989d2a4a5fa6d459594a95afcdc3a448c43ab2152"
Q8 = "results (8-K)"
VIN = "history vintage"
SRC = {
    "HL67": ("0000045012-18-000045", "eightk", f"Q4 and full-year 2017 {Q8}", "the Q4 2017 print and the 2017 figures"),
    "HL68": ("0000045012-18-000059", "tenk", "FY2017 Form 10-K", f"the FY2017 {VIN}: 2013-2017; the business and demand sentences"),
    "HL69": ("0000045012-18-000082", "eightk", f"Q1 2018 {Q8}", "the Q1 2018 print"),
    "HL70": ("0000045012-18-000115", "eightk", f"Q2 2018 {Q8}", "the Q2 2018 print"),
    "HL71": ("0000045012-18-000165", "eightk", f"Q3 2018 {Q8}", "the Q3 2018 print"),
    "HL72": ("0000045012-19-000037", "eightk", f"Q4 and full-year 2018 {Q8}", "the Q4 2018 print and the 2018 figures"),
    "HL73": ("0000045012-19-000044", "tenk", "FY2018 Form 10-K", f"the FY2018 {VIN}: 2014-2018; the business and demand sentences"),
    "HL74": ("0000045012-19-000081", "eightk", f"Q1 2019 {Q8}", "the Q1 2019 print"),
    "HL75": ("0000045012-19-000109", "eightk", f"Q2 2019 {Q8}", "the Q2 2019 print"),
    "HL76": ("0000045012-19-000148", "eightk", f"Q3 2019 {Q8}", "the Q3 2019 print"),
    "HL77": ("0000045012-20-000023", "eightk", f"Q4 and full-year 2019 {Q8}", "the Q4 2019 print and the 2019 figures"),
    "HL78": ("0000045012-20-000031", "tenk", "FY2019 Form 10-K", f"the FY2019 {VIN}: 2015-2019; the business and demand sentences"),
    "HL79": ("0000045012-20-000051", "eightk", f"Q1 2020 {Q8}", "the Q1 2020 print"),
    "HL80": ("0000045012-20-000084", "eightk", f"Q2 2020 {Q8}", "the Q2 2020 print"),
    "HL81": ("0000045012-20-000089", "tenq", "Q2 2020 Form 10-Q", "the $0.045 quarterly dividend"),
    "HL82": ("0000045012-20-000103", "eightk", f"Q3 2020 {Q8}", "the Q3 2020 print"),
    "HL83": ("0000045012-21-000002", "eightk", f"Q4 and full-year 2020 {Q8}", "the Q4 2020 print and the 2020 figures"),
    "HL84": ("0000045012-21-000009", "tenk", "FY2020 Form 10-K", f"the FY2020 {VIN}: 2016-2020; the business and demand sentences"),
    "HL85": ("0000045012-21-000015", "eightk", f"Q1 2021 {Q8}", "the Q1 2021 print"),
    "HL86": ("0000045012-21-000039", "eightk", f"Q2 2021 {Q8}", "the Q2 2021 print"),
    "HL87": ("0000045012-21-000053", "eightk", f"Q3 2021 {Q8}", "the Q3 2021 print"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_hal.py (readers)", "exec"))
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "notes")
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_hal_2014.py's sheet"

exec(compile(_part("for sid, (acc, folder, title, supports) in SRC.items():", "# ── prints ──", _s14), "gen_hal_2014.py (sources)", "exec"))

# ── prints ──
exec(compile(_part("STM, ENDS =", "ADJ = r", _s14) + _part("QEND = {", "by = {p[", _s14) + _part("def has(", "def eps_row(", _s14) + _part("def charges(", "def adjusted(", _s14), "gen_hal_2014.py (patterns)", "exec"))
ONE = r"(?:Basic and d|D)iluted (?:net )?(?:income|loss|income \(loss\)|\(loss\)) per share"
DIL = r"^(?:Basic and d|D)iluted (?:income|loss|income \(loss\)) per share"
SHR = r"(?:Basic and d|D)iluted weighted average commons? shares outstanding"
# the 2018 releases print the operating income of these quarters of 2017 higher than their own releases did, all of it in the segments; revenue, pretax income and EPS stay
RECAST = {"Q3 2017": 8, "Q4 2017": 4}
# quarter, source, issue date, columns of the table of operating income without items (this quarter's, the year-ago one's; None: no such table or column),
# EPS without items (None: as reported), the year-ago one's column in its row, sentence on markets, items, further quotations
PRINTS = [
    ("Q4 2017", "HL67", "On January 22, 2018", (0, 1), 0.53, 1,
     "The North America completions market is tight, and demand for our completions equipment and our service quality remains strong.",
     "EPS and the operating margin as the company states them before a $385M charge on receivables in Venezuela, and EPS before $882M of tax charges, mostly from the United States tax reform ($1,267M after tax in all); the year-ago ones before $169M of impairments and other charges and a $54M class action settlement",
     ["Excluding special items, adjusted operating income for the fourth quarter of 2017 was $764 million.", "Total adjustments, net of taxes | 1,267 | 184 | 1,506 | 5,745",
      "Halliburton recorded an aggregate $882 million of non-cash discrete tax charges in the fourth quarter of 2017, primarily as a result of preliminary tax provisions for the net impact of this tax law."]),
    ("Q1 2018", "HL69", "On April 23, 2018", (0, 1), 0.41, 1,
     "Activity in U.S. land remains resilient as our customers have a large portfolio of economically viable projects in today’s commodity price environment.",
     "EPS and the operating margin as the company states them before a $265M write-down of its remaining investment in Venezuela ($312M with the taxes on it); the year-ago EPS before $104M of costs of redeeming debt early",
     ["This resulted in a charge of $312 million, net of tax", "Total adjustments, net of taxes | 312 | 66"]),
    ("Q2 2018", "HL70", "On July 23, 2018", (0, None), None, None,
     "Despite pricing levels that have yet to fully rebound from the recent down cycle, we are achieving outstanding margins.",
     "the release names none in the quarter; the year-ago EPS and operating margin are the company's before a $262M write-down of a promissory note in Venezuela", []),
    ("Q3 2018", "HL71", "On October 22, 2018", None, None, None,
     "In North America, a combination of offtake capacity constraints and our customers’ budget exhaustion led to less demand than expected for completion services.",
     "the release names none in the quarter or the year-ago one, whose operating income it prints $8M higher than that quarter's own release did", []),
    ("Q4 2018", "HL72", "On January 22, 2019", (0, 1), 0.41, 1,
     "As expected, in North America, the demand for completion services decreased during the fourth quarter, leading to lower pricing for hydraulic fracturing services.",
     "EPS as the company states it before a $306M tax benefit from a change in its corporate structure, none of it in operating income; the year-ago ones before the $385M charge on receivables in Venezuela and $882M of tax charges, the operating income printed $4M higher than that quarter's own release did",
     ["which resulted in a net tax benefit of $306 million, or $0.35 per diluted share", "Total adjustments, net of taxes (b) | (306) | 1,267 | 6 | 1,506"]),
    ("Q1 2019", "HL74", "On April 22, 2019", (0, 1), 0.23, 1,
     "We believe the worst in the pricing deterioration is now behind us. For the next couple of quarters, I see demand for our services progressing modestly.",
     "EPS and the operating margin as the company states them before $61M of impairments and other charges ($49M after tax), and the year-ago ones before the $265M write-down in Venezuela",
     ["primarily related to an impairment of legacy sand delivery equipment", "Total adjustments, net of taxes (c) | 49 | 312"]),
    ("Q2 2019", "HL75", "On July 22, 2019", (0, None), 0.35, None,
     "Momentum is building internationally and activity improvement should continue into 2020.",
     "EPS and the operating margin as the company states them before $247M of impairments and other charges ($228M after tax); none in the year-ago quarter",
     ["Halliburton recognized company-wide impairments and other charges during the second quarter of 2019 of $247 million, pre-tax.", "Total adjustments, net of taxes (a) | 228 | 49"]),
    ("Q3 2019", "HL76", "On October 21, 2019", (0, None), None, None,
     "Our North America revenue decreased 11% sequentially driven by customer activity declines and the execution of our new playbook.",
     "the release names none in the quarter or the year-ago one", []),
    ("Q4 2019", "HL77", "On January 21, 2020", (0, 1), 0.32, 1,
     "While we expect customer spending in North America to be down again this year, we will continue executing our playbook, implementing our service delivery improvement strategy, and focusing on maximizing our returns.",
     "EPS and the operating margin as the company states them before $2,198M of impairments and other charges ($1,938M after tax), and the year-ago EPS before a $306M tax benefit",
     ["These charges consisted primarily of non-cash asset impairments, mostly associated with pressure pumping and legacy drilling equipment, as well as severance and other costs.", "Total adjustments, net of taxes (b) | 1,938 | (306) | 2,215 | 6"]),
    ("Q1 2020", "HL79", "On April 20, 2020", (0, 1), 0.31, 1,
     "Consequently, we expect activity in North America land to sharply decline during the second quarter and remain depressed through year-end, impacting all basins.",
     "EPS and the operating margin as the company states them before $1,073M of impairments and other charges, and EPS before a $168M loss on redeeming debt early and a $310M tax charge ($1,287M after tax in all); the year-ago ones before $61M of impairments and other charges",
     ["the Company recognized a non-cash tax expense of approximately $310 million as a result of an adjustment to its deferred tax assets", "Total adjustments, net of taxes (b) | 1,287 | 49"]),
    ("Q2 2020", "HL80", "On July 20, 2020", (0, None), 0.05, None,
     "Halliburton’s second quarter performance in a tough market shows we can execute quickly and aggressively to deliver solid financial results and free cash flow despite a severe drop in global activity.",
     "EPS and the operating margin as the company states them before $2,147M of impairments and other charges ($1,722M after tax); the year-ago ones are the company's before $247M of the same",
     ["Halliburton recognized $2.1 billion of pre-tax impairments and other charges to further adjust its cost structure to current market conditions.", "Total adjustments, net of taxes (b) | 1,722 | 1,287"]),
    ("Q3 2020", "HL82", "On October 19, 2020", (0, None), 0.11, None,
     "The pace of activity declines in the international markets is slowing, while the North America industry structure continues to improve, and activity is stabilizing.",
     "EPS and the operating margin as the company states them before $133M of severance and other charges ($117M after tax); none in the year-ago quarter",
     ["Halliburton recognized $133 million of pre-tax severance and other charges in the third quarter to further adjust its cost structure to market conditions.", "Total adjustments, net of taxes (b) | 117 | 1,722"]),
    ("Q4 2020", "HL83", "On January 19, 2021", (0, 1), 0.18, 1,
     "I am optimistic about the activity momentum I see in North America, and expect international activity to bottom in the first quarter of this year.",
     "EPS and the operating margin as the company states them before $446M of impairments and other charges ($395M after tax), and the year-ago ones before $2,198M of the same",
     ["primarily related to a contemplated structured transaction for its North American real estate assets", "Total adjustments, net of taxes (b) | 395 | 1,938 | 117"]),
    ("Q1 2021", "HL85", "On April 21, 2021", (0, 1), 0.19, 1,
     "I expect international activity growth to accelerate, and the early positive momentum in North America gives me confidence in the activity cadence for the rest of the year.",
     "the release names none in the quarter; the year-ago EPS and operating margin are the company's before $1,073M of impairments and other charges, and EPS before a $168M loss on redeeming debt early and a $310M tax charge",
     ["Total adjustments, net of taxes (b) | — | 1,287 | 395"]),
    ("Q2 2021", "HL86", "On July 20, 2021", None, None, None,
     "The positive activity momentum we see in North America and international markets today, combined with our expectations for future customer demand, gives us conviction for an unfolding multi-year upcycle.",
     "the release names none in the quarter; the year-ago EPS and operating margin are that quarter's own release's, before $2,147M of impairments and other charges", []),
    ("Q3 2021", "HL87", "On October 19, 2021", (0, 1), 0.28, 1,
     "Structural global commodity tightness drives increased demand for our services, both internationally and in North America.",
     "EPS and the operating margin as the company states them before a net $12M of charges, a $74M gain on a real estate transaction among them, and the year-ago ones before $133M of severance and other charges",
     ["which resulted in a $74 million gain", "Total adjustments, net of taxes (b) | 12 | 117"]),
]
TARGET = {"HL74": "International revenue increased 11% year over year, which was a great first step towards our expectation of high single-digit international growth for all of 2019.",
          "HL75": "International revenue increased 6% sequentially, confirming our expectation of high single-digit international growth for all of 2019.",
          "HL76": "International revenue, which was flat sequentially, was up 10% year to date and we remain confident that we will achieve high single-digit international growth for all of 2019."}
BUY = {"HL71": "During the third quarter of 2018, Halliburton repurchased $200 million of common stock.",
       "HL72": "During the fourth quarter of 2018, Halliburton repurchased $200 million of common stock.",
       "HL75": "During the second quarter of 2019, Halliburton repurchased approximately 4.5 million shares of common stock at a total cost of $100 million."}
by = {p["quarter"]: p for p in sheet["prints"]}
out = []


def eps_row(s, n):
    """Diluted EPS from continuing operations: the row under the per-share heading while the statement shows a discontinued business, else the one line."""
    dis = [l for l in ROWS[s[0]][s[1]:s[2]] if re.match(LI + r" from discontinued", norm(l))]
    return row(s, IC, n, DIL) if any(is_num(c) and num(c) for l in dis for c in norm(l).split(" | ")[1:]) else row(s, ONE, n)


def company_eps(sid):
    """The rows of EPS without items and as reported, in the release's order, and the figures of each."""
    res = []
    for lab in (r"Adjusted ", r"As reported "):
        ls = [l for l in ROWS[load(sid)] if re.match(lab + r"[^|]*per diluted share(?: \(\w\))? \|", norm(l))]
        for l in ls:
            need(sid, l)
        res.append([[num(c) for c in norm(l).split(" | ")[1:] if is_num(c)] for l in ls])
    assert len(res[0]) == len(res[1]), sid
    return res


for qn, sid, issued, cols, eps_co, ago_col, outlook, items, quotes in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, STM, 0, ENDS)
    TOT = r"Total operating (?:income|loss|income \(loss\))"
    rev, op, corp = row(s, "Total revenue", 2), row(s, TOT, 2), row(s, CORP, 2)
    r2, o2 = (row(s, "Completion and Production", 2, "^Revenue:"), row(s, "Drilling and Evaluation", 2, "^Revenue:")), (row(s, "Completion and Production", 2, "^Operating income"), row(s, "Drilling and Evaluation", 2, "^Operating income"))
    seg, ch = [o2[0][i] + o2[1][i] for i in (0, 1)], charges(s, 2)
    assert all(r2[0][i] + r2[1][i] == rev[i] and seg[i] + corp[i] + ch[i] == op[i] for i in (0, 1)), (sid, "segments", seg, corp, ch, op)
    pt, ge, sh = row(s, PRE, 2), eps_row(s, 2), row(s, SHR, 1)[0]
    g = sec(sid, r"^By geographic region:", 0)
    ar = {n: row(g, n, 2) for n in AREAS4}
    na = ar["North America"]
    assert all(sum(v[i] for v in ar.values()) == rev[i] for i in (0, 1)), (sid, "regions")
    aq = f"Q{q} {fy - 1}"
    ago, off = by[aq], RECAST.get(aq, 0)
    ar_ = ago["raw"]
    # the year-ago quarter is that quarter's own release (and, for two quarters of 2017, its operating income as this one prints it)
    assert ar_["rev_m"] == rev[1] and ar_["na_m"] == na[1] and ar_["pt_m"] == pt[1] and ge[1] == ago["eps_gaap"], (qn, "year-ago", ge)
    assert ar_["op_m"] + off == op[1] and ar_["seg_m"] + off == seg[1] and ar_["seg_adj_m"] == ar_["seg_m"], (qn, "year-ago operating income")
    seg_a, op_a = list(seg), [op[0], op[1] + ar_["op_adj_m"] - ar_["op_m"]]
    tables = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Adjusted operating income(?: \(\w\))? \|", norm(l))]
    if cols:
        t_ = sec(sid, r"^Reconciliation of As Reported Operating (?:Income|Loss)(?: \(Loss\))? to Adjusted Operating Income", 0)
        n = max(c for c in cols if c is not None) + 1
        a_, g_ = row(t_, r"Adjusted operating income(?: \(\w\))?", n), row(t_, r"As reported operating (?:income|loss|income \(loss\))", n)
        assert g_[0] == op[0], (sid, g_)
        op_a[0] = a_[0]
        if cols[1] is not None:
            assert g_[cols[1]] == op[1] and a_[cols[1]] == op_a[1], (sid, a_, g_, op_a)
        assert op_a[0] - op[0] == -ch[0], (sid, "the items equal the line of charges")
    else:
        assert not tables and ch[0] == 0, (sid, "a table without items")
    e, e0 = eps_co if eps_co is not None else ge[0], ago["eps_q"]
    A, G = company_eps(sid)
    if eps_co is not None:
        assert A[0][0] == eps_co and G[0][0] == ge[0], (qn, A, G)
        if ago_col is not None:
            assert A[0][ago_col] == e0 and G[0][ago_col] == ge[1], (qn, A, G, e0)
    else:                                          # the table, where there is one, is the quarter before's alone
        prv = by[f"Q{q - 1} {fy}"]
        assert ch[0] == 0 and (not A or A == [[prv["eps_q"]]] and G == [[prv["eps_gaap"]]]), (qn, A, G, "a figure without items?")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "na_m": na[0], "na_prior_m": na[1], "seg_m": seg[0], "seg_prior_m": seg[1], "seg_adj_m": seg_a[0], "op_m": op[0], "op_prior_m": op[1], "op_adj_m": op_a[0],
           "pt_m": pt[0], "pt_prior_m": pt[1]}
    if op_a[1] != op[1]:
        raw.update(seg_prior_adj_m=seg_a[1], op_prior_adj_m=op_a[1])
    raw.update({k: v for k, v in (("corp_items_m", op_a[0] - op[0]), ("corp_items_prior_m", op_a[1] - op[1])) if v})
    m = lambda x, r: x / r * 100
    b = sec(sid, r"^Condensed Consolidated Balance Sheets", 0, r"^Condensed Consolidated Statements")
    assert not [l for l in ROWS[sid][b[1]:b[2]] if re.match(r"(?:Investments in marketable|Short-term notes|Short-term borrowings \|)", norm(l))], sid
    debt = row(b, "Long-term debt", 1)[0] + (row(b, CUR, 1)[0] if has(b, CUR) else 0)
    cash = row(b, "Cash and equivalents", 1)[0]
    cx = row(sec(sid, r"^Condensed Consolidated Statements of Cash Flows"), "Capital expenditures", 2)
    per = f"{PERIOD[q]} {fy}" if q in PERIOD else f"{fy}" if q == 4 else qn
    for k in quotes + [outlook, issued] + [d[sid] for d in (TARGET, BUY) if sid in d]:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"8-K {SOURCES[sid]['filed']}; the release was issued {issued[0].lower() + issued[1:]}", "raw": raw,
         "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(na[1], na[0]), "intl_pct": pct(rev[1] - na[1], rev[0] - na[0]),
         "seg_margin": round(m(seg_a[0], rev[0]), 2), "seg_margin_bp": round((m(seg_a[0], rev[0]) - m(seg_a[1], rev[1])) * 100 + 0.0, 1),
         "op_margin": round(m(op_a[0], rev[0]), 2), "op_margin_bp": round((m(op_a[0], rev[0]) - m(op_a[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": items,
         "areas_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in ar.items() if n != "North America"),
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "outlook": outlook, "buyback_quote": BUY.get(sid, ""),
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if sid in TARGET:
        p["target_quote"] = TARGET[sid]
    if q == 4:
        y = sec(sid, STM, 1, ENDS)
        yr, yp = row(y, "Total revenue", 2), row(y, PRE, 2)
        yt = row(y, r"Income tax (?:provision|\(provision\) benefit|benefit \(provision\))(?: \(\w\))?", 2)
        ye, ys = eps_row(y, 2), row(y, SHR, 2)
        g1, g2 = row(y, "Completion and Production", 2, "^Revenue:"), row(y, "Drilling and Evaluation", 2, "^Revenue:")
        ytd = [by[f"Q{i} {fy}"] for i in (1, 2, 3)]
        yo = row(y, TOT, 2)
        assert sum(x["raw"]["rev_m"] for x in ytd) + rev[0] == yr[0] and sum(x["raw"]["op_m"] for x in ytd) + op[0] == yo[0], (qn, "the quarters and the year")
        assert g1[0] + g2[0] == yr[0]
        assert fy != 2018 or yo[1] == 1362 + sum(RECAST.values()), (qn, "2017's operating income holds the two recast quarters")
        # the full year without items: the company's own row, the last two columns of one table (Q4 2020: a table of its own)
        av, gv = (A[1], G[1]) if fy == 2020 else (A[0][2:], G[0][2:])
        assert gv == ye and av[1] == {2017: -0.02, 2018: 1.22, 2019: 1.90, 2020: 1.24}[fy] and av[0] > 0, (qn, av, gv, ye)
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": av[0], "eps_reported": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
                          "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"income from continuing operations before income taxes as reported, its items included, {musd(yp[0])} on ${yr[0]:,.0f}M of revenue",
                          "tax_rate": r4(-yt[0] / yp[0]), "tax_note": f"{musd(-yt[0])} on the same income",
                          "groups": [["Completion and Production", g1[0], pct(g1[1], g1[0])], ["Drilling and Evaluation", g2[0], pct(g2[1], g2[0])]],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)
sheet["prints"] += out

# ── dividends ──
CUT = need("HL81", "During the second quarter of 2020, based on our market outlook, we reduced our quarterly dividend rate from $0.18 per common share to $0.045 per common share")
sheet["dividends"] += [{"published": pub("HL81"), "source": "HL81", "quarterly": 0.045, "quote": CUT, "note": "$0.045 a quarter, cut from $0.18 in the second quarter of 2020"}]
for acc in sorted(os.listdir(os.path.join(DIR, "tenq"))):                      # each 10-Q repeats the release's revenue, operating income and EPS, and names the dividend in force
    if os.path.isdir(os.path.join(DIR, "tenq", acc)):
        k_ = f"10-Q {acc}"
        SRC[k_] = (acc, "tenq", "", "")
        load(k_)
        k = next(i for i, l in enumerate(ROWS[k_]) if norm(l).startswith("Total revenue |"))      # in the statement of operations, the first table
        s = (k_, k, k + 36)
        rep = ACC[acc][0]
        p = next(p for p in reversed(out) if p["published"] <= rep and p["q"] < 4)
        v = eps_row(s, 1)
        assert v[0] == p["eps_gaap"], (acc, rep, p["quarter"], v, p["eps_gaap"], "the 10-Q moves the quarter")
        assert row(s, "Total revenue", 1)[0] == p["raw"]["rev_m"] and row(s, r"(?:Total o|O)perating (?:income|loss|income \(loss\))", 1)[0] == p["raw"]["op_m"], (acc, "10-Q")
        rate = re.search(r"(?:quarterly dividend rate is|to) \$(0\.\d+) per (?:common )?share, (?:or|which)", TXT[k_]) or re.search(r"from \$0\.18 per common share to \$(0\.\d+)", TXT[k_])
        assert float(rate[1]) == (0.18 if rep < pub("HL81") else 0.045), (acc, rate[0])
tq = os.path.join(DIR, "tenq", SRC["HL81"][0])
CHECK = {k: ([CUT] if k.startswith(tq) else v) for k, v in CHECK.items() if os.sep + "tenq" + os.sep not in k or k.startswith(tq)}      # the other 10-Qs are not sources of the sheet

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; 2012 and later at the company's own figure ──
DEMAND = "Demand for our services and products is particularly sensitive to the level of exploration, development and production activity of, and the corresponding capital spending by, oil and natural gas companies"
WORLD = "We are one of the world’s largest diversified energy services companies."
COMP = "Our services and products are sold in highly competitive markets throughout the world."
GREEN = {2017: "Changes in environmental requirements related to greenhouse gases and climate change may negatively impact demand for our services.",
         2018: "Changes in environmental requirements related to greenhouse gases, climate change and alternative energy sources may negatively impact demand for our services.",
         2019: "Changes in environmental requirements related to greenhouse gases, climate change and alternative energy sources may negatively impact demand for our services.",
         2020: "Changes in environmental requirements related to greenhouse gases, climate change, and alternative energy sources may negatively impact demand for our services and products."}
RANGE_ = "a comprehensive range of services and products to the energy industry"
EVS = {2018: "increased demand for alternative fuels and electric vehicles", 2019: "increased demand for alternative energy and electric vehicles", 2020: "increased demand for alternative energy and electric vehicles"}
TOOLS = "Examples of these digital technologies include analytics, automation, and cloud services."
LANDMARK = "provides cloud based digital services and artificial intelligence solutions on an open architecture for subsurface insights"
CO = {"2012": (3.00, "HL44"), "2013": (3.15, "HL44"), "2014": (4.02, "HL50"), "2015": (1.56, "HL55"),      # the later ones asserted against the releases' rows above
      "2017": (1.22, "HL67"), "2018": (1.90, "HL72"), "2019": (1.24, "HL77"), "2020": (0.65, "HL83")}
for sid, y in (("HL68", 2017), ("HL73", 2018), ("HL78", 2019), ("HL84", 2020)):
    s = sec(sid, r"Selected Financial Data\s*\(", -1)
    rev = row(s, "Revenue", 5)
    eps = row(s, r"(?:Basic and d|D)iluted income \(loss\) per share (?:from continuing operations|attributable to company shareholders)", 5)
    t = sec(sid, r"HALLIBURTON COMPANY\s*Consolidated Statements of Operations", -1, r"Consolidated Statements of Comprehensive")
    pt, tx, sh = row(t, PRE, 3), row(t, r"Income tax (?:provision|benefit \(provision\))", 3), row(t, SHR, 3)
    v0 = sheet["history_vintages"][-1]
    H = {k: dict(v0[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    excluded = dict(v0["eps_excluded"])
    assert list(excluded) == ["2016"]
    for i in range(5):
        k = str(y - i)
        H["revenue_usd_b"][k] = r4(rev[i] / 1000)
        if k in v0["revenue_usd_b"]:               # no 10-K of the range moves an earlier year
            assert v0["revenue_usd_b"][k] == H["revenue_usd_b"][k] and (k == "2016" and eps[i] == -6.69 or v0["eps_detail"][k]["gaap"] == eps[i]), (sid, k)
        if i < 3:
            assert k not in v0["diluted_shares_m"] or v0["diluted_shares_m"][k] == sh[i], (sid, k, "shares")
            H["diluted_shares_m"][k], H["shares_detail"][k] = sh[i], {"printed_m": sh[i], "source": sid, "times": 1}
        if k in CO:
            H["eps_normalized"][k] = CO[k][0]
            H["eps_detail"][k] = {"printed": CO[k][0], "source": CO[k][1], "divided_by": 1, "gaap": eps[i], "gaap_source": sid, "basis": "before the items the company lists, as its Q4 release published it"}
    keep = [str(z) for z in range(y - 9, y + 1)]
    H = {k: {z: v[z] for z in keep if z in v} for k, v in H.items()}
    a = by[f"Q4 {y}"]["fy_actual"]
    assert H["revenue_usd_b"][str(y)] == a["revenue_usd_b"] and eps[0] == a["eps_reported"] and H["diluted_shares_m"][str(y)] == a["diluted_shares_m"], (sid, a)
    assert H["eps_normalized"][str(y)] == a["eps_normalized"]
    assert round(pt[0] / rev[0] * 100, 2) == a["pretax_margin"] and r4(-tx[0] / pt[0]) == a["tax_rate"]
    g = sec(sid, r"^(?:REVENUE|Revenue): \| Favorable", 0)
    c_, e_ = row(g, "Completion and Production", 2), row(g, "Drilling and Evaluation", 2)
    grp = [["Completion and Production", c_[0], pct(c_[1], c_[0])], ["Drilling and Evaluation", e_[0], pct(e_[1], e_[0])]]
    assert c_[0] + e_[0] == rev[0] and c_[1] + e_[1] == rev[1] and grp == a["groups"], (sid, grp)
    ws = [need(sid, x) for x in (WORLD, DEMAND, COMP)]
    ids = {d["source"] for D in ("eps_detail", "shares_detail") for d in H[D].values()} | {d["gaap_source"] for d in H["eps_detail"].values()} | {"HL62"}
    co = [k for k in CO if k in H["eps_normalized"]]
    doc = SRC[sid][2].replace(" Form", "")
    assert not re.search(r"(?i)\b(?:e-?commerce|streaming|crypto\w*|bitcoin|blockchain)\b", TXT[sid]), sid
    assert (re.search(r"(?i)\bcloud", TXT[sid]) is not None) == (y >= 2018), (sid, "the word cloud")
    need(sid, GREEN[y]), need(sid, RANGE_)
    cloud = f"does not apply: the {doc} does not contain the word 'cloud', and Halliburton sells none of the products in that scope"
    if y >= 2018:
        need(sid, TOOLS)
        cloud = (f"does not apply: the {doc} names cloud services among the digital technologies Halliburton itself uses ('{TOOLS.rstrip('.')}')"
                 + (f" and among those its Landmark software line sells ('{need(sid, LANDMARK)}')" if y == 2020 else "") + ", not as a rival to its products")
    reads = {"CLOUD": cloud,
             "ECOMMERCE": f"does not apply: the {doc} does not contain the word 'e-commerce', and Halliburton has no retail or distribution business",
             "STREAMING": f"does not apply: the {doc} does not contain the word 'streaming', and Halliburton has no television business",
             "ENERGY_TRANSITION": (f"does not apply: Halliburton provides '{RANGE_}', and the reserves and the refineries belong to its customers; the {doc} names the "
                                   f"climate rules as a risk to their activity, not to assets of its own ('{GREEN[y].rstrip('.')}')")}
    if y >= 2018:                                  # EV goes live on 2020-01-01, on the FY2018 10-K
        reads["EV"] = (f"does not apply: Halliburton makes no vehicles or parts for them and sells no fuel; the {doc} names '{need(sid, EVS[y])}' among the factors in the demand for its customers' oil and gas")
    if y >= 2019:                                  # CRYPTO goes live on 2020-10-21, on the FY2019 10-K
        reads["CRYPTO"] = f"does not apply: the {doc} names no cryptocurrency or blockchain, and Halliburton has no payments, banking or exchange business"
    vin = {"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(ids - {sid}, key=lambda x: int(x[2:]), reverse=True), "fy_label": f"FY{y % 100:02d}", "company": "Halliburton Company", "exchange": "NYSE", "symbol": "HAL",
           "business_line": "oilfield services (Completion and Production; Drilling and Evaluation)", **{k: H[k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")},
           "eps_excluded": excluded,
           "normalization": "GAAP diluted EPS from continuing operations, but " + ", ".join(f"{k} {usd(CO[k][0])} (reported {usd(H['eps_detail'][k]['gaap'])})" for k in co)
                            + " are the company's own figures before the items it lists" + "".join(f"; {k} is excluded: {v}" for k, v in excluded.items()),
           "pe_window_start": None, "one_off_test": {k: v for k, v in v0["one_off_test"].items() if k in keep and k not in CO},
           "prev_fy_sales_growth": pct(rev[1], rev[0]), "prev_fy_pretax_margin": a["pretax_margin"], "prev_fy_pretax_margin_note": a["pretax_margin_note"],
           "tax_rate": a["tax_rate"], "tax_note": f"{musd(-tx[0])} on the same income ({sid})", "groups": grp, "groups_basis": f"FY{y % 100:02d} revenue by segment, $M ({sid})",
           "why": "CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '" + ws[2].rstrip(".") + "'", "theme_reads": reads}
    sheet["history_vintages"].append(vin)
assert [v["published"] for v in sheet["history_vintages"]] == sorted(v["published"] for v in sheet["history_vintages"])

# ── the FY2017 10-K's quarterly highs and lows of 2017 against Yahoo's (later 10-Ks print none) ──
sx = sec("HL68", r"Quarterly Data and Market Price", -1)
hi, lo = row(sx, "High", 5, r"^2017$"), row(sx, "Low", 5, r"^2017$")
off_ = []
for i, (a, b) in enumerate([("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]):
    ds_ = [d for d in DAYS if f"2017-{a}" <= d <= f"2017-{b}"]
    off_ += [(i + 1, v, round(w, 2)) for v, w in ((hi[i], max(PX[d][0] for d in ds_)), (lo[i], min(PX[d][1] for d in ds_))) if abs(v / w - 1) > 0.012]
print("price checks: 8, off by more than 1.2%:", off_)

if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
