#!/usr/bin/env python3
"""
Extend retro/facts/ETN.json (Eaton Corporation plc, NYSE: ETN) with 2014-2017, asserting every 2008-2013 fact unchanged (retro/README.md,
"ETN 2014-2017"). The readers are gen_etn.py's own code, taken from its source.

    python3 retro/tools/edgar.py index 1551182 PLC
    python3 retro/tools/edgar.py fetch 1551182 PLC --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/etn/gen_etn_2014.py PLC       # -> retro/facts/ETN.json, PLC/checklist_etn_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py PLC/checklist_etn_2014.json

The sheet is read as it stands and cut at 2013-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_etn_2010.py writes. To rebuild from
nothing, run gen_etn.py, gen_etn_2010.py, then this file. Every figure is read from its own row by label. Asserted: the lines of each statement add
to pre-tax income; the segments add to net sales; each year-ago quarter equals that quarter's own release; the quarters add to the year; each
summary agrees with the statements of its own 10-K; each full year agrees between the release and the 10-K; and the 10-Ks' quarterly high and low
prices equal Yahoo's. Only filings dated to 2017-12-31 are read.

The FY2016 10-K prints five years: 2007-2011 stay as the FY2015 10-K, the latest one that reports them, prints them.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_etn.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = lambda a, b: exec(compile(_part(a, b), os.path.join(HERE, "gen_etn.py"), "exec"), globals())
RANGE_START, RANGE_END = "2014-01-01", "2017-12-31"
BASE_SHA = "b458027a2f8daceeac7efbdfc267f8d7392075c73eec9a926e131c97e968845e"
_run("import datetime as dt", "# ── sources: accession")
R8 = "results (8-K)"
SRC = {   # id: accession, form folder, title, what it supports
    "ET52": ("0001551182-14-000005", "eightk", f"Q4 and full-year 2013 {R8}", "the Q4 FY2013 print, the FY2013 figures, the FY2014 guide and the agreed sale of two aerospace units"),
    "ET53": ("0001551182-14-000011", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage: 2004-2013; the business and risk sentences; the FY2014 end-market outlook; the $0.49 dividend"),
    "ET54": ("0001551182-14-000015", "eightk", f"Q1 2014 {R8}", "the Q1 FY2014 print and the FY2014 guide"),
    "ET55": ("0001551182-14-000026", "eightk", f"Q2 2014 {R8}", "the Q2 FY2014 print, the FY2014 guide and the aerospace units sold"),
    "ET56": ("0001551182-14-000033", "eightk", f"Q3 2014 {R8}", "the Q3 FY2014 print and the FY2014 guide"),
    "ET57": ("0001551182-15-000003", "eightk", f"Q4 and full-year 2014 {R8}", "the Q4 FY2014 print, the FY2014 figures and the FY2015 guide"),
    "ET58": ("0001551182-15-000007", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage: 2005-2014; the business and risk sentences; the $0.55 dividend"),
    "ET59": ("0001157523-15-001394", "eightk", f"Q1 2015 {R8}", "the Q1 FY2015 print and the FY2015 guide"),
    "ET60": ("0001157523-15-002568", "eightk", f"Q2 2015 {R8}", "the Q2 FY2015 print and the FY2015 guide"),
    "ET61": ("0001157523-15-003577", "eightk", f"Q3 2015 {R8}", "the Q3 FY2015 print and the FY2015 guide"),
    "ET62": ("0001157523-16-004411", "eightk", f"Q4 and full-year 2015 {R8}", "the Q4 FY2015 print, the FY2015 figures and the FY2016 guide"),
    "ET63": ("0001551182-16-000041", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage: 2006-2015; the business and risk sentences; the $0.57 dividend"),
    "ET64": ("0001157523-16-005334", "eightk", f"Q1 2016 {R8}", "the Q1 FY2016 print and the FY2016 guide"),
    "ET65": ("0001157523-16-006360", "eightk", f"Q2 2016 {R8}", "the Q2 FY2016 print and the FY2016 guide"),
    "ET66": ("0001157523-16-007143", "eightk", f"Q3 2016 {R8}", "the Q3 FY2016 print and the FY2016 guide"),
    "ET67": ("0001157523-17-000308", "eightk", f"Q4 and full-year 2016 {R8}", "the Q4 FY2016 print, the FY2016 figures and the FY2017 guide"),
    "ET68": ("0001551182-17-000014", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; the business and risk sentences; the $0.60 dividend"),
    "ET69": ("0001157523-17-001332", "eightk", f"Q1 2017 {R8}", "the Q1 FY2017 print and the FY2017 guide"),
    "ET70": ("0001551182-17-000131", "tenq", "Q1 2017 Form 10-Q", "the agreed joint venture with Cummins, Inc. (display only)"),
    "ET71": ("0001157523-17-002201", "eightk", f"Q2 2017 {R8}", "the Q2 FY2017 print, the FY2017 guide and the joint venture closed"),
    "ET72": ("0001157523-17-002887", "eightk", f"Q3 2017 {R8}", "the Q3 FY2017 print without the gain on the joint venture, and the FY2017 guide"),
}
_run("FILE, TXT, ROWS, CHECK", "def load(doc)")


def load(doc):
    """The filing's document (the 10-K, the 10-Q or the release), converted to rows."""
    if doc not in TXT:
        acc, folder = SRC[doc][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, {"tenk": "10-K__*", "tenq": "10-Q__*"}.get(folder, "EX-99__*") + ".rows.txt"))
        assert len(fs) == 1, (doc, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[doc], TXT[doc], ROWS[doc], NATIVE[doc] = fs[0], norm(t), t.splitlines(), False
    return doc


_run("def need(doc, s)", "PX = prices()")
PX = prices()
DAYS = sorted(PX)

# ── the 2008-2013 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
LISTS = ("history_vintages", "recasts", "prints", "guides", "notes", "dividends", "events", "company_names", "splits")
for k in LISTS:
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
assert hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_etn_2010.py's sheet"

SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET_)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Eaton Corporation plc, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1551182/{acc.replace('-', '')}/{r[4]}", "supports": supports}
    assert RANGE_START <= day <= RANGE_END, (sid, day)
seen = [v["published"] for v in SOURCES.values()]
assert seen == sorted(seen)
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
m = lambda x, s: x / s * 100


def opt(s, label, n, span):
    """A line the statement has only in some periods: zeros where it is absent."""
    if any(re.fullmatch(label, norm(l.split(" | ")[0]), re.I) for l in ROWS[s[0]][s[1]:s[1] + span]):
        return get(s, label, n, None, span)
    return [0.0] * n


OTH = r"Other \(?(?:income|expense)\)?(?: \(?(?:income|expense)\)?)? ?- ?net"
TAXL = r"Income tax (?:\(benefit\) expense|expense(?: \(benefit\))?)"

# ── the multi-year summaries ──
TEN, TEN_K = {}, {"ET53": 2013, "ET58": 2014, "ET63": 2015, "ET68": 2016}
for sid, last in TEN_K.items():
    n = 5 if sid == "ET68" else 10
    s = sec(sid, rf"^{'FIVE' if n == 5 else 'TEN'}-YEAR CONSOLIDATED FINANCIAL SUMMARY \(unaudited\)$", -1)
    ys = [last - i for i in range(n)]
    head = next(l for l in ROWS[sid][s[1]:s[1] + 5] if "illions except" in l)
    assert [int(x) for x in re.findall(r"\b20\d\d\b", head)] == ys, (sid, head)
    sales, pt, inc = get(s, "Net sales", n), get(s, "Income before income taxes", n), get(s, "Net income" if n == 5 else "Income after income taxes", n)
    eps = get(s, "Diluted" if n == 5 else "Continuing operations", n, r"^Net income per (?:ordinary share - diluted|share attributable to Eaton ordinary shareholders(?: - diluted)?)$")
    sh = get(s, "Diluted", n, r"^Weighted-average number of ordinary shares outstanding$")
    TEN[sid] = {y: dict(sales=sales[i], pt=pt[i], inc=inc[i], eps=eps[i], sh=sh[i]) for i, y in enumerate(ys)}
TEN["ET68"].update({y: TEN["ET63"][y] for y in range(2007, 2012)})     # the years the FY2016 10-K no longer prints
old = next(v for v in reversed(sheet["history_vintages"]) if v["fy_label"] == "FY12")
for y in range(2004, 2013):                               # the years two 10-Ks share agree
    a, b = TEN["ET53"][y], {k: old[k][str(y)] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m")}
    assert (a["eps"], r4(a["sales"] / 1000), a["sh"]) == (b["eps_normalized"], b["revenue_usd_b"], b["diluted_shares_m"]), (y, a, b)
for a, b in (("ET53", "ET58"), ("ET58", "ET63"), ("ET63", "ET68")):
    assert all(TEN[a][y] == TEN[b][y] for y in set(TEN[a]) & set(TEN[b])), (a, b)

# ── the statements of income of the 10-Ks ──
STM = {}
for sid, last in TEN_K.items():
    load(sid)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Cost of products sold \| [\d,]+ \| [\d,]+ \| [\d,]+$", norm(l)))
    g = lambda lab: get((sid, i0 - 2), lab, 3, None, 14)
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"),
             lit=opt((sid, i0 - 2), "Litigation settlements", 3, 14), int=g("Interest expense - net"), oth=g(OTH), pt=g("Income before income taxes"), tax=g(TAXL))
    for i in range(3):
        y = last - i
        assert abs(d["sales"][i] - sum(d[k][i] for k in ("cogs", "sga", "rd", "lit", "int", "oth")) - d["pt"][i]) <= 1, (sid, y, d)
        assert (d["sales"][i], d["pt"][i]) == (TEN[sid][y]["sales"], TEN[sid][y]["pt"]), (sid, y, "the statement against the summary")
        STM.setdefault(sid, {})[y] = dict(sales=d["sales"][i], op=d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i], pt=d["pt"][i], tax=d["tax"][i])

# ── one-off test (the AAPL FY2002 rule and its mirror) ──
ONE_OFF = dict(old["one_off_test"])
IC = r"Excluding acquisition integration charges(?: and transaction costs)? \(after-tax\)"
for sid, y in (("ET52", 2013), ("ET57", 2014), ("ET62", 2015), ("ET67", 2016)):
    c = get(sec(sid, r"^Reconciliation of net income"), IC, 4, None, 12)[2]
    ONE_OFF[str(y)] = {"source": sid, "item_m": -c, "income_m": TEN[next(k for k, v in TEN_K.items() if v == y)][y]["inc"], "note": "acquisition integration charges"}
need("ET57", "Operating earnings per share for 2014, excluding the same items, were a record $4.67,")
ONE_OFF["2014"].update(item_m=-float(round((4.67 - 3.76) * TEN["ET58"][2014]["sh"])), note="acquisition integration charges, the legal settlements and the gain on the aerospace units sold: $4.67 against $3.76 a share")
for y, x in ONE_OFF.items():
    assert 0.5 < x["income_m"] / (x["income_m"] - x["item_m"]) < 2, (y, x)

# ── prints ──
UQ = {   # organic growth and end-market growth of the quarter, as the release states them, and its own sentence on the outlook
    "ET52": ("In addition to our 4 percent core sales growth, we had 25 percent growth from acquisitions, offset slightly by a reduction of 1 percent from currency exchange.", 4,
             "In 2014, we anticipate our markets will grow 3 percent,"),
    "ET54": ("sales growth in the first quarter consisted of a healthy increase of 4½ percent in core sales, partially offset by a 1 percent decline from currency translation,", 4.5,
             "We continue to believe our markets will grow 3 percent in 2014."),
    "ET55": ("Revenue came in as we expected, with core sales growth of 3 percent in the quarter,", 3, "For all of 2014, we continue to forecast our end markets will grow 3 percent."),
    "ET56": ("Sales growth consisted of 3 percent growth in core sales offset by 1 percent of negative foreign exchange.", 3,
             "Reflecting the continued slower growth in our markets outside North America, we now estimate our markets in 2014 are likely to grow 2 percent, down from our prior estimate of 3 percent."),
    "ET57": ("Organic sales growth was 5 percent, the strongest quarter since the fourth quarter of 2011.", 5, "In 2015, we anticipate our organic revenues will grow between 3 and 4 percent,"),
    "ET59": ("Our 5 percent sales decline in the first quarter consisted of 1 percent organic growth offset by negative 6 percent from currency translation,", 1,
             "As a result of weaker conditions in some of our markets, we now anticipate our organic revenue growth in 2015 will be between 2 and 3 percent, 1 percent lower than our earlier estimate,"),
    "ET60": ("The 7 percent sales decline in the second quarter consisted of a decline of 6 percent from currency translation and a decline of 1 percent in organic sales.", -1,
             "While demand in the second quarter did strengthen, we do not expect further strengthening over the balance of the year."),
    "ET61": ("The sales decline consisted of 6 percent from negative currency translation and 3 percent from a decline in organic sales.", -3,
             "As we begin to plan for 2016, it is apparent that markets are likely to remain soft,"),
    "ET62": ("Organic sales in the fourth quarter declined by 4 percent compared to the fourth quarter of 2014, reflecting weakness in most of our markets.", -4,
             "In 2016, we anticipate our organic revenues will decline between 2 and 4 percent, reflecting a continuation of sluggish markets around the world,"),
    "ET64": ("sales decline in the first quarter consisted of a 6 percent decline in organic sales and an additional 2 percent from negative currency translation,", -6,
             "We still expect a decline in organic revenue in 2016 of between 2 and 4 percent,"),
    "ET65": ("sales decline in the second quarter consisted of a 4 percent decline in organic sales and an additional 1 percent decline from negative currency translation,", -4,
             "We continue to expect a decline in organic revenue in 2016 of between 2 and 4 percent,"),
    "ET66": ("The sales decline consisted of 3 percent from a decline in organic sales and 1 percent from negative currency translation.", -3,
             "The decline in orders in several of our end markets in the third quarter suggests to us that sales in the fourth quarter of 2016 and in 2017 are likely to be soft,"),
    "ET67": ("The sales decrease consisted of 3 percent from a decline in organic sales and 1 percent from negative currency translation.", -3,
             "Our guidance is based on flat organic revenue and negative currency translation of $300 million."),
    "ET69": ("The sales increase consisted of 2 percent from growth in organic sales partially offset by a 1 percent decline from negative currency translation.", 2,
             "This is the first quarter of revenue growth since the fourth quarter of 2014, evidence that a number of our markets are starting to turn up."),
    "ET71": ("The sales increase consisted of 2 percent growth in organic sales partially offset by a 1 percent decline from negative currency translation.", 2,
             "Organic growth of 2 percent was the same growth rate we experienced in the first quarter of 2017."),
    "ET72": ("The sales increase consisted of 3½ percent growth in organic sales and 1 percent increase from positive currency translation.", 3.5,
             "Organic growth of 3½ percent exceeded the 2 percent growth rate that we experienced in both the first and second quarters of 2017."),
}
S5 = ["Electrical Products", "Electrical Systems and Services", "Hydraulics", "Aerospace", "Vehicle"]
PRINTS = [("Q4 FY13", "ET52"), ("Q1 FY14", "ET54"), ("Q2 FY14", "ET55"), ("Q3 FY14", "ET56"), ("Q4 FY14", "ET57"), ("Q1 FY15", "ET59"), ("Q2 FY15", "ET60"), ("Q3 FY15", "ET61"),
          ("Q4 FY15", "ET62"), ("Q1 FY16", "ET64"), ("Q2 FY16", "ET65"), ("Q3 FY16", "ET66"), ("Q4 FY16", "ET67"), ("Q1 FY17", "ET69"), ("Q2 FY17", "ET71"), ("Q3 FY17", "ET72")]
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
# items the release takes out itself, with the net income per share it publishes without them and nothing else: pre-tax $M, reported and stated EPS
need("ET72", "Net income and operating earnings per share, adjusted for the gain from the formation of the Eaton Cummins Automated Transmission Technologies joint venture, were $1.25, up 9 percent over the third quarter of 2016.")
need("ET72", "Eaton recorded a pre-tax gain of $1.077 billion,")
WITHOUT = {"ET72": (1077.0, 3.14, 1.25, "gain on the joint venture with Cummins, Inc.")}


def statement(sid, j, n):
    """A release's statement of income, columns j (the period) and j + 1 (the year-ago one) of n."""
    s = sec(sid, r"^Consolidated Statements of Income$")
    g = lambda lab, after=None: get(s, lab, n, after, 45)[j:j + 2]
    o = lambda lab: opt(s, lab, n, 24)[j:j + 2]
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling and administrative expense"), rd=g("Research and development expense"), lit=o("Litigation settlements"),
             int=g("Interest expense - net"), gain=o("Gain on sale of business"), oth=g(OTH), pt=g("Income before income taxes"), ni=g("Net income attributable to Eaton ordinary shareholders"),
             eps=g("Diluted", r"^Net income per (?:ordinary share|share attributable to Eaton ordinary shareholders)$"), sh=g("Diluted", r"^Weighted-average number of ordinary shares outstanding$"))
    for i in (0, 1):
        assert abs(d["sales"][i] + d["gain"][i] - sum(d[k][i] for k in ("cogs", "sga", "rd", "lit", "int", "oth")) - d["pt"][i]) <= 1, (sid, j, i, d)
        assert abs(d["ni"][i] / d["sh"][i] - d["eps"][i]) < 0.0101, (sid, j, i, d)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] for i in (0, 1)]
    return d


def segments(sid, j, n):
    s = sec(sid, r"^Business Segment Information$")
    return {x: get(s, re.escape(x), n, r"^Net sales$", 16)[j:j + 2] for x in S5}


gro = lambda v: pct(v[1], v[0])
seg = lambda g: ", ".join(f"{x} {gro(v):+.1f}%" for x, v in g.items())
out, by = [], {p["quarter"]: p for p in sheet["prints"]}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4
    d = statement(sid, 0, n)
    sg = segments(sid, 0, n)
    assert all(abs(sum(v[i] for v in sg.values()) - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments", sg)
    oq, og, ol = UQ[sid]
    need(sid, oq), need(sid, ol)
    ic = get(sec(sid, r"^Reconciliation of net income"), IC, 2, None, 12)
    what = "acquisition integration charges" + (" and transaction costs" if sid <= "ET56" else "")
    if sid in WITHOUT:
        x, a, b_, w = WITHOUT[sid]
        assert d["eps"][0] == a and d["gain"][0] == x
        extra = f"; EPS and pre-tax margin without the ${x:,.0f}M {w}, as the release states them apart (reported: ${money(a)} and {m(d['pt'][0], d['sales'][0]):.2f}%)"
        d["eps"][0], d["pt"][0] = b_, d["pt"][0] - x
    elif d["lit"][0]:
        extra = f"; reported, with ${d['lit'][0]:.0f}M of litigation settlements and the gain on the aerospace units sold"
    elif d["lit"][1]:
        extra = f"; the year-ago quarter is as reported, with ${d['lit'][1]:.0f}M of litigation settlements"
    else:
        extra = ""
    b = sec(sid, r"^Condensed Consolidated Balance Sheets$")
    cash, sti, std, cpl, ltd = (get(b, x, 2)[0] for x in ("Cash", "Short-term investments", "Short-term debt", "Current portion of long-term debt", "Long-term debt"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["organic_pct"] = og
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "organic_pct": og, "organic_quote": oq, "markets_pct": None,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]), "segments_note": seg(sg),
         "items_note": f"{what} ${ic[0]:.0f}M after tax vs ${ic[1]:.0f}M{extra}", "integration_m": ic, "integration_label": what,
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + cpl + ltd - cash - sti, "net_debt_date": f"{QEND[q]}, {fy}",
         "outlook": ol.rstrip(","), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by[f"Q{q} FY{(fy - 1) % 100:02d}"]
    for x, v in (("sales", d["sales"][1]), ("pt", d["pt"][1])):
        assert abs(ago["raw"][x] - v) <= 1, (qn, "year-ago", x, ago["raw"][x], v)
    assert abs(ago["eps_q"] - d["eps"][1]) < 0.0101, (qn, "year-ago EPS", ago["eps_q"], d["eps"][1])
    if q == 4:
        a = statement(sid, 2, 4)
        ag = segments(sid, 2, 4)
        assert all(abs(sum(v[i] for v in ag.values()) - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        tax = get(sec(sid, r"^Consolidated Statements of Income$"), TAXL, 4, None, 45)[2]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"income before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(tax / a["pt"][0]), "tax_note": f"{'-' if tax < 0 else ''}${abs(tax):,.0f}M on the same income",
                          "groups": [[x, v[0], gro(v)] for x, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment net sales, $M ({sid})"}
        ytd = [by[f"Q{i} FY{fy % 100:02d}"] for i in (1, 2, 3)] + [p]
        assert abs(sum(x["raw"]["sales"] for x in ytd) - a["sales"][0]) <= 2 and abs(sum(x["raw"]["pt"] for x in ytd) - a["pt"][0]) <= 2, (qn, "the quarters add to the year")
    by[qn] = p
    out.append(p)


# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


NI = "net income per share"
less = lambda op, c: [r4(x - c) for x in op]
# the charge per share left out of operating earnings: millions of dollars before tax, less tax at the rate the same release books on such charges, over
# that release's diluted shares (the rule of the 2013 guides)
TOT = {"ET52": (163, 110), "ET54": (66, 44), "ET55": (103, 67), "ET56": (122, 81), "ET57": (154, 102), "ET59": (11, 7), "ET60": (23, 15), "ET61": (33, 22)}      # before and after tax, the year to date
for sid, (a, b) in TOT.items():
    assert any(re.match(rf"Total acquisition integration charges(?: and transaction costs)? before income taxes \| {a} \|", norm(l)) and need(sid, l) for l in ROWS[load(sid)]), (sid, a)
    assert get(sec(sid, r"^Reconciliation of net income"), IC, 2 if sid in ("ET54", "ET59") else 4, None, 12)[0 if sid in ("ET54", "ET59") else 2] == b, (sid, b)
SHR = {p["source"]: p["diluted_shares_m"] for p in out}
chg = lambda sid, mm: round(mm * TOT[sid][1] / TOT[sid][0] / SHR[sid], 2)
C = {"ET52": chg("ET52", 168), "ET54": chg("ET54", 168), "ET55": chg("ET55", 160), "ET56": chg("ET56", 154), "ET57": chg("ET57", 45), "ET59": chg("ET59", 45), "ET60": chg("ET60", 45),
     "ET61": round(0.05 + chg("ET61", 14), 2)}
need("ET61", "Excluding per share impact of acquisition integration charges (after-tax) | 0.01 | 0.03 | 0.05 | 0.17")
how = lambda sid, mm, w="": f"${mm}M before tax{w}, taxed as the release's own charges are (${TOT[sid][0]}M before tax, ${TOT[sid][1]}M after), over {SHR[sid]:g}M diluted shares"
chn = lambda sid, lo, hi, w: f"operating earnings of ${lo:.2f} to ${hi:.2f} less ${C[sid]:.2f} of integration charges: {w}"
op = lambda sid, lo, hi, w: dict(eps_guide=less([lo, hi], C[sid]), eps_note=chn(sid, lo, hi, w), op_eps_guide=[lo, hi])
S = {y: TEN[k][y]["sales"] for k, y in TEN_K.items()}
fxm = lambda mm, y: dict(fx=round(-mm / S[y] * 100, 1), fx_note=f"${mm}M on ${S[y]:,.0f}M")
APART = ", without the gain on the aerospace units sold and the legal settlements"

GUIDES = [
    guide("ET52", 2014, "Q4 FY13 release", ["In 2014, we anticipate our markets will grow 3 percent,", "For the full year 2014, we estimate that operating earnings per share, which exclude an estimated $168 million of charges to integrate our recent acquisitions, will be between $4.50 and $4.90 per share.",
          "This guidance does not factor in any gain from the divestiture of the two aerospace units,"], markets=[3, 3], **op("ET52", 4.50, 4.90, how("ET52", 168))),
    guide("ET53", 2014, "FY2013 10-K", ["As of early February, Eaton anticipates that its end markets for 2014 will grow 3%."], markets=[3, 3]),
    guide("ET54", 2014, "Q1 FY14 release", ["We continue to believe our markets will grow 3 percent in 2014.", "We are maintaining our guidance for full year 2014 operating earnings per share of between $4.50 and $4.90,", "This guidance includes the impact of the restructuring charges in the Industrial Sector."],
          markets=[3, 3], **op("ET54", 4.50, 4.90, how("ET54", 168, " (Q4 FY13 release)"))),
    guide("ET55", 2014, "Q2 FY14 release", ["For all of 2014, we continue to forecast our end markets will grow 3 percent.",
          "We are lowering the top end of our full year 2014 guidance for operating earnings per share, which exclude an estimated $160 million in acquisition integration charges, and which are also adjusted for the impact of the Aerospace divestitures and the legal settlements, to between $4.50 and $4.70,"],
          markets=[3, 3], **op("ET55", 4.50, 4.70, how("ET55", 160) + APART)),
    guide("ET56", 2014, "Q3 FY14 release", ["we now estimate our markets in 2014 are likely to grow 2 percent, down from our prior estimate of 3 percent.",
          "Our updated guidance for 2014 operating earnings per share, which exclude an estimated $154 million in acquisition integration charges, and which are also adjusted for the impact of the Aerospace divestitures and the legal settlements, is between $4.55 and $4.65,"],
          markets=[2, 2], **op("ET56", 4.55, 4.65, how("ET56", 154) + APART)),
    guide("ET57", 2015, "Q4 FY14 release", ["In 2015, we anticipate our organic revenues will grow between 3 and 4 percent,", "we expect the impact of negative foreign exchange to be approximately 4 percent.",
          "For the full year 2015, we estimate that operating earnings per share, which exclude an estimated $45 million of charges to integrate our recent acquisitions, will be between $4.75 and $5.05 per share."],
          organic=[3, 4], fx=-4, **op("ET57", 4.75, 5.05, how("ET57", 45))),
    guide("ET59", 2015, "Q1 FY15 release", ["we now anticipate our organic revenue growth in 2015 will be between 2 and 3 percent,", "we now expect the impact of negative currency translation to be 5 percent,",
          "we are slightly reducing our guidance for full year 2015 operating earnings per share to between $4.65 and $4.95,"], organic=[2, 3], fx=-5, **op("ET59", 4.65, 4.95, how("ET59", 45, " (Q4 FY14 release)"))),
    guide("ET60", 2015, "Q2 FY15 release", ["we now believe our organic revenue growth will be just modestly positive in 2015, likely coming in between 0 and 1 percent,",
          "we are lowering our full year 2015 guidance for operating earnings per share to between $4.40 and $4.60,"], organic=[0, 1], **op("ET60", 4.40, 4.60, how("ET60", 45, " (Q4 FY14 release)"))),
    guide("ET61", 2015, "Q3 FY15 release", ["We anticipate operating earnings per share for the fourth quarter of 2015, which exclude an estimated $14 million of charges to integrate our recent acquisitions, to be between $1.05 and $1.15,",
          "For the full year 2015, we now expect our operating earnings per share to be between $4.20 and $4.30,"],
          **op("ET61", 4.20, 4.30, f"$0.05 booked in nine months and $14M before tax in the fourth quarter, taxed as the release's own charges are, over {SHR['ET61']:g}M diluted shares")),
    guide("ET62", 2016, "Q4 FY15 release", ["In 2016, we anticipate our organic revenues will decline between 2 and 4 percent,", "We expect the impact of negative currency translation to be approximately 2 percent.",
          "For the full year 2016, we estimate that operating earnings per share will be between $4.15 and $4.45 per share.", "We anticipate acquisition integration costs in 2016 will be insignificant, resulting in net income per share in 2016 equal to operating earnings per share,"],
          organic=[-4, -2], fx=-2, eps_guide=[4.15, 4.45], eps_note="operating earnings per share, which the release expects to equal net income per share"),
    guide("ET64", 2016, "Q1 FY16 release", ["We still expect a decline in organic revenue in 2016 of between 2 and 4 percent,", "Our current estimate is that negative currency translation for the year is likely to be about $200 million.",
          "We are maintaining our guidance for full year operating earnings per share of between $4.15 and $4.45."], organic=[-4, -2], **fxm(200, 2015), eps_guide=[4.15, 4.45],
          eps_note="operating earnings per share, equal to net income per share by the Q4 FY15 release"),
    guide("ET65", 2016, "Q2 FY16 release", ["We continue to expect a decline in organic revenue in 2016 of between 2 and 4 percent,", "We now estimate the impact of negative currency translation to be $225 million,",
          "We are maintaining the midpoint of our guidance for full year operating earnings per share, but narrowing our guidance range to between $4.20 and $4.40."], organic=[-4, -2], **fxm(225, 2015), eps_guide=[4.20, 4.40],
          eps_note="operating earnings per share, equal to net income per share by the Q4 FY15 release"),
    guide("ET66", 2016, "Q3 FY16 release", ["Looking at full-year 2016, we now expect a decline in organic revenue of approximately 4 percent,", "We are maintaining our estimate of the impact of negative currency translation at $225 million.",
          "For the full year, we expect net income and operating earnings per share to be between $4.15 and $4.25,"], organic=[-4, -4], **fxm(225, 2015), eps_guide=[4.15, 4.25], eps_note=NI),
    guide("ET67", 2017, "Q4 FY16 release", ["For 2017, we expect net income and operating earnings per share to be between $4.30 and $4.60,", "Our guidance is based on flat organic revenue and negative currency translation of $300 million."],
          organic=[0, 0], **fxm(300, 2016), eps_guide=[4.30, 4.60], eps_note=NI),
    guide("ET69", 2017, "Q1 FY17 release", ["For the whole of 2017, we now expect net income and operating earnings per share to be between $4.45 and $4.75,"], eps_guide=[4.45, 4.75], eps_note=NI),
    guide("ET71", 2017, "Q2 FY17 release", ["we now expect net income and operating earnings per share to be between $4.50 and $4.70."], eps_guide=[4.50, 4.70], eps_note=NI),
    guide("ET72", 2017, "Q3 FY17 release", ["For full year 2017, excluding the gain on the Eaton Cummins joint venture, we are affirming the midpoint of our guidance and narrowing our guidance range by 5 cents at the upper and lower ends of the range,",
          "we now expect net income and operating earnings per share to be between $4.55 and $4.65."], eps_guide=[4.55, 4.65], eps_note=f"{NI} without the gain on the joint venture with Cummins, Inc."),
]
print("integration charges per share:", C)

# ── agreed sales: display only, from the first filing to the one that reports them closed ──
NOTES = [{"published": pub(s), "source": s, "topic": "deal", "text": t, "quote": need(s, q), **({"ends": True} if e else {})} for s, t, q, e in (
    ("ET52", "The agreed sale of two aerospace units to Safran", "In mid-January we signed an agreement to sell two aerospace units to Safran for a price of $270 million.", 0),
    ("ET55", "Two aerospace units sold", "First, we closed the divestiture of two small Aerospace businesses for a pretax gain of $156 million.", 1),
    ("ET70", "The agreed joint venture with Cummins, Inc.", "On April 10, 2017, Eaton announced an agreement with Cummins, Inc. to form a joint venture for automated transmissions for heavy-duty and medium-duty commercial vehicles.", 0),
    ("ET71", "The joint venture with Cummins, Inc. closed", "We also closed our previously announced Eaton Cummins Automated Transmission Technologies joint venture on July 31,", 1))]

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": norm(need(s, f"On {day}, Eaton's Board of Directors declared a quarterly dividend of ${money(q)} per ordinary share")),
        "note": f"${money(q)} a quarter, raised in February {y}"} for s, q, day, y in (
    ("ET53", 0.49, "February 26, 2014", 2014), ("ET58", 0.55, "February 25, 2015", 2015), ("ET63", 0.57, "February 24, 2016", 2016), ("ET68", 0.60, "February 22, 2017", 2017))]

# ── vintages ──
PM = {"ET53": "is a power management company providing energy-efficient solutions that help its customers effectively manage electrical, hydraulic and mechanical power.",
      "ET58": "is a power management company with 2014 net sales of $22.6 billion.", "ET63": "is a power management company with 2015 net sales of $20.9 billion.",
      "ET68": "is a power management company with 2016 net sales of $19.7 billion."}
COMP = "Principal methods of competition in these segments are performance of products and systems, technology, customer service and support, and price."
RISK = "Future downturns in any of the markets could adversely affect revenues, operating results, and profitability."
BUY = {"ET53": ("In 2013, no ordinary shares were repurchased under the 2013 Program.", "no ordinary shares repurchased in 2013"),
       "ET58": ("During 2014, 9.6 million ordinary shares were repurchased under the 2013 Program in the open market at a total cost of $650.", "$650M of ordinary shares repurchased in 2014"),
       "ET63": ("During 2015 and 2014, 11.3 million and 9.6 million ordinary shares were repurchased under the 2013 Program in the open market at a total cost of $682 and $650, respectively.", "$682M of ordinary shares repurchased in 2015"),
       "ET68": ("On February 24, 2016, the Board of Directors approved a new share repurchase program for share repurchases up to $2,500 of ordinary shares (2016 Program).", "$730M of ordinary shares repurchased in 2016")}
need("ET67", "For all of 2016, our repurchases totaled $730 million,")
VINT = []
for sid, y in TEN_K.items():
    t = TXT[load(sid)]
    assert not re.search(r"\bcyclical", t, re.I) and not re.search(r"\bcloud\b|e-commerce|electronic commerce|online|\bretail|streaming|broadcast", t, re.I), (sid, "a word its readings say it lacks")
    fyl = f"the FY{y} 10-K"
    use = need(sid, next(x for x in re.findall(r"These products are used wherever there is a demand for electrical power in [^.|]*\.", t)))
    dist = need(sid, re.search(rf"In {y}, \d+% of these segments?'?s?'? sales were made to \w+ large distributors of electrical products and electrical systems and services\.", t).group(0))
    hyd = need(sid, re.search(r"The principal markets for the Hydraulics segment include [^.|]*?(?=, construction)", t).group(0))
    assert "oil and gas" in hyd and "renewable energy" in hyd
    T = TEN[sid]
    ws = [need(sid, x).rstrip(".") for x in (PM[sid], COMP, RISK)]
    i = next(i for i, l in enumerate(ROWS[sid]) if re.fullmatch(r"Electrical Products \| \d,\d+ \| \d,\d+ \| \d,\d+", norm(l)) and num(l.split("|")[1]) > 6000)
    gr = {x: get((sid, i), re.escape(x), 3, None, 8) for x in S5}
    assert all(sum(v[i] for v in gr.values()) == T[y - i]["sales"] for i in range(3)), (sid, "segments", gr)
    z = STM[sid][y]
    need(sid, BUY[sid][0])
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": ["ET63", "ET68"] if sid == "ET68" else [sid], "fy_label": f"FY{y % 100:02d}", "company": "Eaton Corporation plc", "exchange": "NYSE", "symbol": "ETN",
         "business_line": f"power management company ({'; '.join(S5)})", "eps_normalized": {str(x): T[x]["eps"] for x in range(y - 9, y + 1)}, "revenue_usd_b": {str(x): r4(T[x]["sales"] / 1000) for x in range(y - 9, y + 1)},
         "diluted_shares_m": {str(x): T[x]["sh"] for x in range(y - 9, y + 1)},
         "normalization": f"GAAP diluted EPS from continuing operations, the ten-year summary of the FY{y} 10-K; charges to integrate acquired businesses stay in, and so do 2012's transaction costs for Cooper",
         "pe_window_start": None, "one_off_test": {k: v for k, v in sorted(ONE_OFF.items()) if y - 9 <= int(k) <= y},
         "prev_fy_sales_growth": pct(T[y - 1]["sales"], T[y]["sales"]), "prev_fy_op_margin": round(m(z["op"], z["sales"]), 2), "prev_fy_pretax_margin": round(m(z["pt"], z["sales"]), 2),
         "prev_fy_pretax_margin_note": f"income before income taxes, ${z['pt']:,.0f}M on ${z['sales']:,.0f}M of net sales",
         "tax_rate": r4(z["tax"] / z["pt"]), "tax_note": f"{'-' if z['tax'] < 0 else ''}${abs(z['tax']):,.0f}M on the same income ({sid})", "buyback_note": BUY[sid][1],
         "groups": [[x, v[0], gro(v)] for x, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment net sales, $M ({sid})",
         "why": f"DURABLE: the FY{y} 10-K does not call its business cyclical. The business: Eaton '{ws[0]}'; '{ws[1]}' (the Electrical segments); the risk: '{ws[2]}'",
         "theme_reads": {
             "CLOUD": f"is not applied: {fyl} does not mention the cloud, and data centers are one of the places that use its power equipment: '{use.rstrip('.')}'",
             "ECOMMERCE": f"is not applied: {fyl} mentions no online or retail trade, and the Electrical segments sell through distributors: '{dist.rstrip('.')}'",
             "STREAMING": f"is not applied: {fyl} reports no television network and no pay-television service",
             "ENERGY_TRANSITION": f"is not applied: {fyl} reports no oil, gas or coal reserves and no refining; oil and gas and renewable energy are both customers' markets: '{hyd}'"}}
    if y >= 2014:
        v["normalization"] += " and 2014's legal settlements and gain on the aerospace units sold (no figure without only these is published)"
    if sid == "ET68":
        v["normalization"] = v["normalization"].replace("the ten-year summary of the FY2016 10-K", "the five-year summary of the FY2016 10-K and, for 2007-2011, the ten-year one of the FY2015 10-K")
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        assert v["revenue_usd_b"][str(a["fy"])] == a["revenue_usd_b"] and v["eps_normalized"][str(a["fy"])] == a["eps_normalized"] and v["diluted_shares_m"][str(a["fy"])] == a["diluted_shares_m"], p["quarter"]
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31"), ("07-01", "09-30"), ("04-01", "06-30"), ("01-01", "03-31")]
for sid, y in TEN_K.items():
    ln = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Market price per ordinary share", l)][0]
    v = {w: get((sid, ln), w, 8, None, 5) for w in ("High", "Low")}
    for i in range(8):
        yy, (a, b) = y - i // 4, Q_[i % 4]
        ds_ = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
        for x, j, f in ((v["High"][i], 0, max), (v["Low"][i], 1, min)):
            pc += 1
            w = f(PX[d][j] for d in ds_)
            if abs(x / w - 1) > 0.002:
                off_.append((sid, yy, 4 - i % 4, round(x, 2), round(w, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 64 and not off_

sheet["sources"].update(SOURCES)
NEW = {"history_vintages": VINT, "prints": out, "guides": GUIDES, "notes": NOTES, "dividends": DIV}
for k, v in NEW.items():
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in v), k
    sheet[k] += v
if "--check" in sys.argv:
    cur = json.load(open(OUT, encoding="utf-8"))
    cut = {**cur, "sources": {k: v for k, v in cur["sources"].items() if v["published"] <= RANGE_END}, **{k: [x for x in cur[k] if x["published"] <= RANGE_END] for k in LISTS}}
    same = cut == json.loads(json.dumps(sheet))
    print("fact sheet to", RANGE_END, "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_etn_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
