#!/usr/bin/env python3
"""
Append 2014-2017 to retro/facts/MBG.json (Daimler AG, Xetra: DAI) from the company's own documents.

    python3 -I retro/generators/mbg/gen_mbg_2014.py DIR [--check]
    python3 -I retro/generators/mbg/gen_mbg_2014.py --urls     # the addresses of the documents, one per line

DIR/co holds the files of fetch_mbg_2014.py (never committed). Every earlier fact must be unchanged (its digest is asserted). Every figure is asserted
in its own document, every rate is computed, every quotation is checked, and DIR/checklist_mbg_2014.json is written for retro/tools/verbatim.py.
Dates: a document of the company's own sites counts from the next Xetra trading day; an ad hoc release prints its hour and counts on its own day
when that is before the Xetra close (17:30).
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MBG.json")
sys.path[:0] = [HERE, os.path.join(ROOT, "retro")]
from fetch_mbg_2014 import CO  # noqa: E402
EARLIER = "f1453b1bf7065a399876ce9aa6de2cf3e8c062772bf18adf0cdd7e33aa6bf74a"          # sha256 of the 2008-2013 facts
Q = "%s unit sales, revenue, EBIT, earnings per share and shares, with the year-ago quarter"
WEB = {   # id: title, supports
    "MB61": ("Daimler release of the 2013 results", "2013 special items, dividend; the 2014 outlook"),
    "MB62": ("Daimler Fact Sheet Q4 and full year 2013", (Q % "Q4 2013") + "; the year 2013 and 2012 restated"),
    "MB63": ("Daimler Annual Report 2013", "2004-2013 revenue and shares; share prices; the dates of the 2014 reports"),
    "MB64": ("Daimler release of the Q1 2014 results", "the 2014 outlook"),
    "MB65": ("Daimler Fact Sheet Q1 2014", Q % "Q1 2014"),
    "MB66": ("Daimler Interim Report Q1 2014", "Q1 2014 revenue growth without exchange rates"),
    "MB67": ("Daimler release of the Q2 2014 results", "Q2 2014 revenue growth without exchange rates; the 2014 outlook"),
    "MB68": ("Daimler Fact Sheet Q2 2014", Q % "Q2 2014"),
    "MB70": ("Daimler release of the Q3 2014 results", "Q3 2014 revenue growth without exchange rates; the 2014 outlook"),
    "MB71": ("Daimler Fact Sheet Q3 2014", Q % "Q3 2014"),
    "MB72": ("Daimler Interim Report Q3 2014", "the dates of the 2014 results and the 2015 reports"),
    "MB73": ("Daimler release of the 2014 results", "2014 EBIT from ongoing business, dividend; the 2015 outlook"),
    "MB74": ("Daimler Fact Sheet Q4 and full year 2014", (Q % "Q4 2014") + "; the year 2014"),
    "MB75": ("Daimler Annual Report 2014", "2014 earnings per share; share prices"),
    "MB76": ("Daimler release of the Q1 2015 results", "Q1 2015 revenue growth without exchange rates; the 2015 outlook"),
    "MB77": ("Daimler Fact Sheet Q1 2015", Q % "Q1 2015"),
    "MB79": ("Daimler release of the Q2 2015 results", "Q2 2015 revenue growth without exchange rates; the 2015 outlook"),
    "MB80": ("Daimler Fact Sheet Q2 2015", Q % "Q2 2015"),
    "MB82": ("Daimler release of the Q3 2015 results", "Q3 2015 revenue growth without exchange rates; the 2015 outlook"),
    "MB83": ("Daimler Fact Sheet Q3 2015", Q % "Q3 2015"),
    "MB84": ("Daimler Interim Report Q3 2015", "the dates of the 2015 results and the 2016 reports"),
    "MB85": ("Daimler release of the 2015 results", "full year 2015: unit sales, revenue, EBIT, earnings per share, dividend; the 2016 outlook"),
    "MB86": ("Daimler Fact Sheet Q4 and full year 2015", (Q % "Q4 2015") + "; the year 2015"),
    "MB87": ("Daimler Annual Report 2015", "2015 earnings per share; share prices"),
    "MB88": ("Daimler release of the Q1 2016 results", "Q1 2016 revenue growth without exchange rates; the 2016 outlook"),
    "MB89": ("Daimler Fact Sheet Q1 2016", Q % "Q1 2016"),
    "MB91": ("Daimler release of preliminary second-quarter figures, July 2016", "preliminary Q2 2016 EBIT (text)"),
    "MB92": ("Daimler release of the Q2 2016 results (summary)", "Q2 2016 revenue growth without exchange rates; the 2016 outlook"),
    "MB93": ("Daimler Fact Sheet Q2 2016", Q % "Q2 2016"),
    "MB95": ("Daimler release of the Q3 2016 results", "Q3 2016 revenue growth without exchange rates; the 2016 outlook"),
    "MB96": ("Daimler Fact Sheet Q3 2016", Q % "Q3 2016"),
    "MB97": ("Daimler Interim Report Q3 2016", "the dates of the 2016 results and the 2017 reports"),
    "MB98": ("Daimler release of the 2016 results (Dutch text)", "2016 earnings per share, EBIT, special items, dividend; the 2017 outlook"),
    "MB99": ("Daimler Fact Sheet Q4 and full year 2016", (Q % "Q4 2016") + "; the year 2016"),
    "MB100": ("Daimler Annual Report 2016", "2016 earnings per share; share prices"),
    "MB101": ("Daimler ad hoc release of preliminary first-quarter figures, 2017-04-11", "preliminary Q1 2017 EBIT (text)"),
    "MB102": ("Daimler release of the Q1 2017 results", "Q1 2017 revenue growth without exchange rates; the 2017 outlook"),
    "MB103": ("Daimler Fact Sheet Q1 2017", Q % "Q1 2017"),
    "MB105": ("Daimler release of the Q2 2017 results", "Q2 2017 revenue growth without exchange rates; the 2017 outlook"),
    "MB106": ("Daimler Fact Sheet Q2 2017", Q % "Q2 2017"),
    "MB108": ("Daimler ad hoc release of 2017-10-16", "a decision on the divisional structure (text)"),
    "MB109": ("Daimler release of the Q3 2017 results", "Q3 2017 revenue growth without exchange rates; the 2017 outlook"),
    "MB110": ("Daimler Fact Sheet Q3 2017", Q % "Q3 2017"),
    "MB111": ("Daimler Interim Report Q3 2017", "the date of the 2017 results"),
    "MB112": ("Daimler ad hoc release of 2017-12-22", "the effect of the U.S. tax reform on the 2017 net profit (text)"),
}
assert set(WEB) == set(CO)
if "--urls" in sys.argv:
    print("\n".join(u for _, u in CO.values()))
    sys.exit(0)
D = sys.argv[1]
CHECK = "--check" in sys.argv
import retro_tool  # noqa: E402
_c = retro_tool.chart("MBG.DE")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
CLOSES = {_day(t): c for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
CLOSES = {d: c * retro_tool.split_factor(_c, d) for d, c in CLOSES.items()}
DAYS = sorted(CLOSES)
CHECKLIST, _TXT = {}, {}
one = lambda s: re.sub(r"\s+", " ", s)


def path(sid):
    return os.path.join(D, "co", f"{sid}.txt")


def text(sid):
    if sid not in _TXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            _TXT[sid] = fh.read()
    return _TXT[sid]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the document; record it for verbatim.py."""
    assert one(s) in one(text(sid)), (sid, s[:160])
    if s not in CHECKLIST.setdefault(path(sid), []):
        CHECKLIST[path(sid)].append(s)
    return s


def num(t):
    t = t.strip().replace("−", "-")
    v = float(t.strip("()-").replace(",", ""))
    return -v if t[0] in "(-" else v


def cells(sid, label, first, second):
    """Assert a table row that starts with label and holds the two figures side by side, as printed; return them as numbers."""
    for l in text(sid).splitlines():
        # an annual report's page has two columns, so its label need not open the line
        m = (re.search if sid in ("MB63", "MB75", "MB87", "MB100") else re.match)(rf"\s*(?:{label})(?![A-Za-z])[^\d(\-]*(.*)$", l)
        if m and re.search(rf"(?<![\d.,(]){re.escape(first)}[\s|]+{re.escape(second)}(?![\d,])", m.group(1)):
            quote(sid, l.strip())
            return num(first), num(second)
    raise AssertionError((sid, label, first, second))


NO_DAY = {"MB87": "2015", "MB100": "2016"}                             # annual reports that print no day of publication
HOUR = {"MB101": "21:32", "MB108": "11:24", "MB112": "18:46"}          # ad hoc releases, Stuttgart time as printed
SOURCES = {}
after = lambda day: next(d for d in DAYS if d > day)
for sid, (day, u) in CO.items():
    pub, said = after(day), f"released {day}, no hour printed: it counts from the next Xetra trading day"
    if sid in NO_DAY:
        said = f"no day of publication printed; the hosted file was last changed on {day}: it counts from the next Xetra trading day"
    if sid in HOUR:
        d = dt.date.fromisoformat(day)
        quote(sid, f"{d.day}-{d:%b-%Y} / {HOUR[sid]} CET/CEST")
        if HOUR[sid] < "17:30":
            pub, said = day, f"released {day} {HOUR[sid]} Stuttgart time: public by that day's Xetra close"
        else:
            said = f"released {day} {HOUR[sid]} Stuttgart time, after the Xetra close: it counts from the next trading day"
    assert pub in CLOSES, (sid, pub)
    SOURCES[sid] = {"published": pub, "release_time": said, "title": WEB[sid][0],
                    "url": f"the company's own document; its address is under {sid} in retro/README.md, 'MBG'", "supports": WEB[sid][1], "hosted_at": u}
PUB = {s: v["published"] for s, v in SOURCES.items()}
# the release days as the documents or the calendars of earlier reports print them
for sid, words in (("MB62", "February 21, 2014"), ("MB63", "February 6, 2014"), ("MB63", "February 21, 2014"), ("MB63", "April 30, 2014"), ("MB63", "July 23, 2014"),
                   ("MB63", "October 23, 2014"), ("MB65", "April 30, 2014"), ("MB66", "April 30, 2014"), ("MB68", "July 23, 2014"), ("MB71", "October 23, 2014"),
                   ("MB72", "February 5, 2015"), ("MB72", "February 17, 2015"), ("MB72", "April 28, 2015"), ("MB72", "July 23, 2015"), ("MB72", "October 22, 2015"),
                   ("MB74", "February 5, 2015"), ("MB77", "April 28, 2015"), ("MB80", "July 23, 2015"), ("MB83", "October 22, 2015"), ("MB84", "February 4, 2016"),
                   ("MB84", "April 22, 2016"), ("MB84", "July 21, 2016"), ("MB84", "October 21, 2016"), ("MB86", "February 18, 2016"), ("MB89", "April 22, 2016"),
                   ("MB91", "13\nLuglio\n2016"), ("MB93", "July 21, 2016"), ("MB96", "October 21, 2016"), ("MB97", "February 2, 2017"), ("MB97", "April 26, 2017"),
                   ("MB97", "July 26, 2017"), ("MB97", "October 20, 2017"), ("MB99", "February 2, 2017"), ("MB102", "26\nAprile\n2017"), ("MB103", "April 26, 2017"),
                   ("MB106", "July 26, 2017"), ("MB110", "October 20, 2017"), ("MB111", "February 1, 2018")):
    quote(sid, words)
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the 2008-2013 facts, unchanged ──
with open(OUT, encoding="utf-8") as fh:
    F = json.load(fh)
mine = lambda s: int(s[2:]) >= 61
for k in ("_doc_2014_2017", "refused"):
    F.pop(k, None)
F["sources"] = {k: v for k, v in F["sources"].items() if not mine(k)}
for k in ("history_vintages", "prints", "guides", "theme_readings"):
    F[k] = [x for x in F[k] if x["published"] < "2014-01-01"]
F["one_off_tests"] = {k: v for k, v in F["one_off_tests"].items() if k < "2013"}
F["price_basis"]["yearly_close_high_low"] = {k: v for k, v in F["price_basis"]["yearly_close_high_low"].items() if k < "2013"}
F["price_basis"]["sources"] = [s for s in F["price_basis"]["sources"] if not mine(s)]
digest = hashlib.sha256(json.dumps(F, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
assert digest == EARLIER, ("an earlier fact differs", digest)

# ── quarterly prints ──
PRINTS = []
SHARES_AT = [(F["prints"][-1]["published"], F["prints"][-1]["shares_m"])]


def put(sid, q, fy, n, nxt, rev, ebit, cars_rev, cars_ebit, ros, trucks_ebit, cars, trucks, eps, growth, words, wsid=None, sh=None, note=None):
    """One print. rev, ebit, ...: (this year, the year before). ros: the car division's return on sales as printed, where its revenue of the year
    before is not; growth: the company's own adjusted revenue growth (None: the quarter's is not stated, reported growth stands)."""
    rep = pct(*rev)
    m = list(ros) if ros else [e / r * 100 for e, r in zip(cars_ebit, cars_rev)]
    g = [e / r * 100 for e, r in zip(ebit, rev)]
    raw = {"revenue_m": list(rev), "ebit_m": list(ebit), "cars_revenue_m": list(cars_rev), "cars_ebit_m": list(cars_ebit), "trucks_revenue_m": [None, None],
           "trucks_ebit_m": list(trucks_ebit), "cars_units": list(cars), "trucks_units": list(trucks), "adjusted_growth": growth}
    if ros:
        raw["cars_ros_printed"] = list(ros)
        assert cars_rev[0] is None or abs(cars_ebit[0] / cars_rev[0] * 100 - ros[0]) < 0.12, (q, "return on sales", cars_ebit[0] / cars_rev[0] * 100, ros)
    if growth is not None:
        quote(wsid or sid, words)
        assert abs(growth - rep) <= 9.5, (q, growth, rep)
    if sh:
        basis = "weighted average of the quarter (basic)"
        SHARES_AT.append((PUB[sid], sh))
    else:
        sh, basis = [x for d, x in SHARES_AT if d <= PUB[sid]][-1], "the release prints no share count: the last average published stands"
    m0 = lambda x: f"€{x:,.0f}M".replace("€-", "-€")
    PRINTS.append({
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"published {PUB[sid]}",
        "release_time": SOURCES[sid]["release_time"], "raw": raw, "revenue_b": round(rev[0] / 1000, 3), "revenue_pct": rep,
        "cars_pct": pct(*cars), "trucks_pct": pct(*trucks), "cars_ros": round(m[0], 2), "cars_ros_bp": round((m[0] - m[1]) * 100, 1),
        "ebit_margin": round(g[0], 2), "ebit_margin_bp": round((g[0] - g[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
        "shares_m": sh, "shares_basis": basis, "lc_pct": float(growth) if growth is not None else rep,
        "lc_note": (f"revenue {rep:+.1f}% as reported, {growth:+g}% on the company's own adjusted basis ('{words}')" if growth is not None else
                    f"revenue {rep:+.1f}% as reported: {note or 'the release states the currency effect for the year only'}"),
        "divisions_note": (f"EBIT Mercedes-Benz Cars {m0(cars_ebit[0])} ({m0(cars_ebit[1])} a year earlier), Daimler Trucks {m0(trucks_ebit[0])} "
                           f"({m0(trucks_ebit[1])}), Group {m0(ebit[0])} ({m0(ebit[1])})"),
        "next_print": nxt})


def sheet(sid, q, year, r, nxt, growth=None, words=None, wsid=None):
    """One quarter of a fact sheet: this year's figure beside the year-ago one, as printed."""
    c = lambda label, k: cells(sid, label, *r[k])
    put(sid, f"Q{q} {year}", year, q, nxt, c("Revenue", "rev"), c(r"EBIT\*?", "ebit"), c("Mercedes-Benz Cars", "crev"), c("EBIT", "cebit"), None, c("EBIT", "tebit"),
        c("Mercedes-Benz Cars", "cars"), c("Daimler Trucks", "trucks"), c("basic", "eps"), growth, words, wsid, sh=c("basic", "sh")[0])


S0 = "1,069.8"
R = lambda rev, ebit, crev, cebit, tebit, cars, trucks, eps, sh=(S0, S0): dict(rev=rev, ebit=ebit, crev=crev, cebit=cebit, tebit=tebit, cars=cars, trucks=trucks, eps=eps, sh=sh)
FX = "djusted for exchange-rate effects, revenue "
sheet("MB62", 4, 2013, R(("32,089", "29,830"), ("2,425", "2,531"), ("17,352", "16,121"), ("1,305", "851"), ("565", "294"), ("423,895", "397,464"), ("134,550", "112,931"),
      ("1.53", "2.31"), ("1,069.7", "1,067.4")), "Q1 2014 print (April 30, 2014)")
sheet("MB65", 1, 2014, R(("29,457", "26,102"), ("1,787", "917"), ("17,004", "14,110"), ("1,183", "460"), ("341", "116"), ("389,476", "341,511"), ("108,529", "101,433"),
      ("0.96", "0.50"), (S0, "1,067.7")), "Q2 2014 print (July 23, 2014)", 18, "Adjusted for the effects of currency translation, increase in revenue of 18%.", "MB66")
sheet("MB68", 2, 2014, R(("31,544", "29,692"), ("3,095", "5,242"), ("17,771", "16,324"), ("1,409", "1,041"), ("455", "434"), ("418,685", "404,711"), ("126,066", "123,763"),
      ("1.97", "2.65"), (S0, "1,068.4")), "Q3 2014 print (October 23, 2014)", 11, "A" + FX + "grew by 11%.", "MB67")
sheet("MB71", 3, 2014, R(("33,122", "30,099"), ("3,732", "2,231"), ("18,677", "16,521"), ("1,584", "1,200"), ("588", "522"), ("431,041", "395,446"), ("125,556", "124,465"),
      ("2.56", "1.72"), (S0, "1,069.4")), "Q4 2014 print (February 5, 2015)", 11, "a" + FX + "increased by 11%.", "MB70")
sheet("MB74", 4, 2014, R(("35,749", "32,089"), ("2,138", "2,425"), ("20,132", "17,352"), ("1,677", "1,305"), ("494", "565"), ("483,359", "423,895"), ("135,517", "134,550"),
      ("1.02", "1.53"), (S0, "1,069.7")), "Q1 2015 print (April 28, 2015)")
GR = "Adjusted for the effects of exchange-rate changes, revenue growth amounted to %s."
sheet("MB77", 1, 2015, R(("34,236", "29,457"), ("2,906", "1,787"), ("19,509", "17,004"), ("1,841", "1,183"), ("472", "341"), ("459,708", "389,476"), ("112,424", "108,529"),
      ("1.83", "0.96")), "Q2 2015 print (July 23, 2015)", 9, GR % "9%", "MB76")
sheet("MB80", 2, 2015, R(("37,527", "31,544"), ("3,718", "3,095"), ("21,136", "17,771"), ("2,227", "1,409"), ("682", "455"), ("500,694", "418,685"), ("125,113", "126,066"),
      ("2.12", "1.97")), "Q3 2015 print (October 22, 2015)", 11, GR % "11%", "MB79")
sheet("MB83", 3, 2015, R(("37,276", "33,122"), ("3,661", "3,732"), ("20,707", "18,677"), ("2,183", "1,584"), ("791", "588"), ("508,350", "431,041"), ("128,496", "125,556"),
      ("2.23", "2.56")), "Q4 2015 print (February 4, 2016)", 7, "A" + FX + "rose by 7%.", "MB82")

# Q4 2015 first as the release of the results gives it: the year less its three quarters (the release prints no table of quarters)
for w in ("best ever EBIT of €13.5 billion (2014: €10.8 billion)", "EBIT from the ongoing business of €13.8 billion (2014: €10.1 billion)", "Earnings per share increased to €8.08 (2014: €6.51)",
          "increased its total revenue by 15% to €149.5 billion in 2015", "with 2,001,400 vehicles sold (+16%)", "Revenue rose by 14% to €83.8 billion", "EBIT for 2015 of €8,226 million",
          "prior-year figure of €5,853 million", "by 1% to 502,500 vehicles in 2015", "EBIT of €2,576 million was substantially higher than the €1,878 million",
          "Net profit of €8.9 billion", "a dividend of €3.25 per share (2014: €2.45)"):
    quote("MB85", w)
FY15 = {"revenue_m": 149500.0, "ebit_m": 13500.0, "cars_revenue_m": 83800.0, "cars_ebit_m": 8226.0, "trucks_ebit_m": 2576.0, "cars_units": 2001400.0, "trucks_units": 502500.0}
nine = [p for p in PRINTS if p["fy"] == 2015]
q414 = next(p for p in PRINTS if p["quarter"] == "Q4 2014")
assert [p["q"] for p in nine] == [1, 2, 3]
Q415 = {k: (v - sum(p["raw"][k][0] for p in nine), q414["raw"][k][0]) for k, v in FY15.items()}
put("MB85", "Q4 2015", 2015, 4, "Q1 2016 print (April 22, 2016)", Q415["revenue_m"], Q415["ebit_m"], Q415["cars_revenue_m"], Q415["cars_ebit_m"], None, Q415["trucks_ebit_m"],
    Q415["cars_units"], Q415["trucks_units"], (round(8.08 - sum(p["eps_q"] for p in nine), 2), q414["eps_q"]), None, None,
    note="the year less its first three quarters as published; the release states the currency effect for the year only")
# from its own day the fact sheet's fourth quarter replaces it
sheet("MB86", 4, 2015, R(("40,428", "35,749"), ("2,901", "2,138"), ("22,457", "20,132"), ("1,675", "1,677"), ("631", "494"), ("532,686", "483,359"), ("136,445", "135,517"),
      ("1.69", "1.02")), "Q1 2016 print (April 22, 2016)")
sheet("MB89", 1, 2016, R(("35,047", "34,236"), ("2,148", "2,906"), ("19,980", "19,509"), ("1,395", "1,841"), ("516", "472"), ("496,756", "459,708"), ("105,664", "112,424"),
      ("1.26", "1.83")), "Q2 2016 print (July 21, 2016)", 4, "Adjusted for changes in currency exchange rates, revenue grew by 4%.", "MB88")
sheet("MB93", 2, 2016, R(("38,616", "37,527"), ("3,258", "3,718"), ("22,122", "21,136"), ("1,410", "2,227"), ("621", "682"), ("546,517", "500,694"), ("108,282", "125,113"),
      ("2.27", "2.12")), "Q3 2016 print (October 21, 2016)", 5, "A" + FX + "grew by 5%.", "MB92")
sheet("MB96", 3, 2016, R(("38,597", "37,276"), ("4,037", "3,661"), ("23,251", "20,707"), ("2,746", "2,183"), ("464", "791"), ("565,564", "508,350"), ("97,143", "128,496"),
      ("2.43", "2.23")), "Q4 2016 print (February 2, 2017)", 3, "A" + FX + "grew by 3%.", "MB95")
sheet("MB99", 4, 2016, R(("41,001", "40,428"), ("3,459", "2,901"), ("23,931", "22,457"), ("2,561", "1,675"), ("347", "631"), ("589,119", "532,686"), ("104,019", "136,445"),
      ("2.01", "1.69")), "Q1 2017 print (April 26, 2017)")
sheet("MB103", 1, 2017, R(("38,776", "35,047"), ("4,008", "2,148"), ("22,723", "19,980"), ("2,234", "1,395"), ("668", "516"), ("568,070", "496,756"), ("94,007", "105,664"),
      ("2.53", "1.26")), "Q2 2017 print (July 26, 2017)", 7, "A" + FX + "increased by 7%.", "MB102")
sheet("MB106", 2, 2017, R(("41,158", "38,616"), ("3,746", "3,258"), ("23,571", "22,122"), ("2,404", "1,410"), ("543", "621"), ("595,178", "546,517"), ("116,429", "108,282"),
      ("2.28", "2.27")), "Q3 2017 print (October 20, 2017)", 5, "A" + FX + "increased by 5%.", "MB105")
sheet("MB110", 3, 2017, R(("40,807", "38,597"), ("3,458", "4,037"), ("23,449", "23,251"), ("2,147", "2,746"), ("614", "464"), ("597,253", "565,564"), ("126,558", "97,143"),
      ("2.03", "2.43")), "Q4 2017 print (February 1, 2018)", 8, "A" + FX + "rose by 8%.", "MB109")

# ── annual vintages: each results release or fact sheet and each annual report ──
NAMES = ("Mercedes-Benz Cars", "Daimler Trucks", "Mercedes-Benz Vans", "Daimler Buses", "Daimler Financial Services")


def groups(sid, rows):
    v = [cells(sid, n, a, b) for n, (a, b) in zip(NAMES, rows)]
    return [[n, round(a / 1000, 3), pct(a, b)] for n, (a, b) in zip(NAMES, v)]


G13 = groups("MB62", (("64,307", "61,660"), ("31,473", "31,389"), ("9,369", "9,070"), ("4,105", "3,929"), ("14,522", "13,550")))
G14 = groups("MB74", (("73,584", "64,307"), ("32,389", "31,473"), ("9,968", "9,369"), ("4,218", "4,105"), ("15,991", "14,522")))
G15 = groups("MB86", (("83,809", "73,584"), ("37,578", "32,389"), ("11,473", "9,968"), ("4,113", "4,218"), ("18,962", "15,991")))
G16 = groups("MB99", (("89,284", "83,809"), ("33,187", "37,578"), ("12,835", "11,473"), ("4,176", "4,113"), ("20,660", "18,962")))
B12 = F["history_vintages"][-1]
EPS, REV, SH = dict(B12["eps_as_reported"]), dict(B12["revenue_eur_b"]), dict(B12["shares_m"])
OLD_EX = B12["excluded_years"]
Y = {}
for y, sid, rev, ebit, net, att, eps, sh, fcf, cash, cars, trucks in (
        (2013, "MB62", ("117,982", "114,297"), ("10,815", "8,820"), ("8,720", "6,830"), ("6,842", "6,428"), ("6.40", "6.02"), ("1,068.8", "1,066.8"), ("4,842", "1,452"),
         ("11,053", "10,996"), ("1,565,563", "1,451,569"), ("484,211", "461,954")),
        (2014, "MB74", ("129,872", "117,982"), ("10,752", "10,815"), ("7,290", "8,720"), ("6,962", "6,842"), ("6.51", "6.40"), (S0, "1,068.8"), ("5,479", "4,842"),
         ("9,667", "11,053"), ("1,722,561", "1,565,563"), ("495,668", "484,211")),
        (2015, "MB86", ("149,467", "129,872"), ("13,186", "10,752"), ("8,711", "7,290"), ("8,424", "6,962"), ("7.87", "6.51"), (S0, S0), ("3,960", "5,479"),
         ("9,936", "9,667"), ("2,001,438", "1,722,561"), ("502,478", "495,668")),
        (2016, "MB99", ("153,261", "149,467"), ("12,902", "13,186"), ("8,784", "8,711"), ("8,526", "8,424"), ("7.97", "7.87"), (S0, S0), ("3,874", "3,960"),
         ("10,981", "9,936"), ("2,197,956", "2,001,438"), ("415,108", "502,478"))):
    c = lambda label, p: cells(sid, label, *p)
    Y[y] = dict(rev=c("Revenue", rev), ebit=c(r"EBIT\*?", ebit), net=c(r"Net profit \(loss\), Group\*?", net), att=c(r"Profit \(loss\) attributable to", att), eps=c("basic", eps),
                sh=c("basic", sh), fcf=c("Free cash flow", fcf)[0] / 1000, cash=c("Cash and cash equivalents", cash)[0] / 1000,
                units=(*c("Mercedes-Benz Cars", cars), *c("Daimler Trucks", trucks)))
quote("MB63", "142,059   95,209    99,222 101,569    98,469   78,924   97,761 106,540 114,297 117,982")
assert [round(REV[str(k)] * 1000) for k in range(2004, 2013)] == [142059, 95209, 99222, 101569, 98469, 78924, 97761, 106540, 114297]
quote("MB63", "1,012.8        1,014.7    1,022.1   1,037.8     957.7    1,003.8    1,050.8    1,066.0     1,066.8   1,068.8")
assert [SH[str(k)] for k in range(2004, 2013)] == [1012.8, 1014.7, 1022.1, 1037.8, 957.7, 1003.8, 1050.8, 1066.0, 1066.8]
quote("MB63", "6.40                 6.02                 5.32")
quote("MB75", "6.51                 6.40                 6.02")
quote("MB87", "representing earnings per share of €7.87")
quote("MB100", "representing earnings per share of €7.97")
EPS["2012"] = Y[2013]["eps"][1]                                          # restated for IAS 19 in the reports on 2013
cycles = lambda r, sid: f"the {r} sets its return target of 9% in the automotive business '" + quote(sid, "across market and product cycles") + "'"
W13 = cycles("release of the 2013 results", "MB61")
W14 = "the Annual Report 2014 speaks of the company's '" + quote("MB75", "exposure to cyclical demand for cars, trucks and other vehicles") + "'"
W15R = cycles("release of the 2015 results", "MB85")
W15 = "the Annual Report 2015 says that 'the business risk reflects the " + "cyclical development of the automotive markets" + "'"
quote("MB87", "the business risk reflects the cyclical development of")
W16 = "the Annual Report 2016 names the '" + quote("MB100", "cyclical development of the automotive markets") + "' as a business risk"
VINTAGES = []


def vintage(srcs, y, eps, ebit, rev, net, groups_, gbasis, why, ret, fcf, cash, div, div_note, avg=True, units=None):
    """The history in force from the latest of srcs. ebit, rev, net in EUR million; avg: whether the year's average share count is printed."""
    ys, y_ = [str(k) for k in range(y - 9, y + 1)], str(y)
    excl = {k: OLD_EX[k] for k in ("2003", "2008", "2009") if k in ys}
    REV[y_], EPS[y_], SH[y_] = round(rev / 1000, 3), eps, Y[y]["sh"][0]
    u = units or Y[y]["units"]
    gaap = "under U.S. GAAP in 2004; under IFRS from 2005" if "2004" in ys else "under IFRS"
    VINTAGES.append({
        "published": max(PUB[s] for s in srcs), "sources": srcs, "company": "Daimler AG", "exchange": "Xetra", "listed_symbol": "DAI", "fy_label": f"FY{yy(y)}",
        "business_line": "premium cars, trucks, vans, buses and vehicle finance", "eps_normalized": {k: EPS[k] for k in ys if k not in excl},
        "eps_as_reported": {k: EPS[k] for k in ys}, "excluded_years": excl, "revenue_eur_b": {k: REV[k] for k in ys}, "revenue_label": "revenue",
        "shares_m": {k: SH[k] for k in ys if avg or k != y_}, "margin_signal_name": "Group EBIT margin change",
        "prev_fy_ebit_margin": round(ebit / rev * 100, 2), "prev_fy_ebit_margin_note": f"FY{yy(y)} EBIT €{ebit:,.0f}M / revenue €{rev:,.0f}M",
        "prev_fy_revenue_growth": pct(REV[y_], REV[str(y - 1)]), "prev_fy_cars_pct": pct(u[0], u[1]), "prev_fy_trucks_pct": pct(u[2], u[3]),
        "tax_rate": round(1 - net / ebit, 4), "tax_note": f"FY{yy(y)}: 1 less net profit €{net:,.0f}M / EBIT €{ebit:,.0f}M (tax, interest)",
        "fcf_label": f"FY{yy(y)}", "fcf_b": fcf, "fcf_note": f"free cash flow of the industrial business, {y}", "cash_b": cash, "dividend_annual": div,
        "dividend_note": div_note, "cash_return_text": ret, "groups": groups_, "groups_basis": gbasis, "why": why, "history_sources": [], "pe_window_start": None,
        "normalization": "; ".join([f"basic earnings per share from continuing operations: {gaap}"] + [x["note"] for x in excl.values()])})


def full(srcs, y, g, gbasis, why, ret, div, note):
    v = Y[y]
    vintage(srcs, y, v["eps"][0], v["ebit"][0], v["rev"][0], v["net"][0], g, gbasis, why, ret, round(v["fcf"], 3), round(v["cash"], 3), div, note)


fsb = lambda y: f"FY{yy(y)} revenue by division (fact sheet of the {y} results)"
quote("MB61", "the distribution of a dividend of €2.25 (2012: €2.20) per share")
quote("MB73", "€2.45 per share (prior year: €2.25)")
quote("MB98", "€ 3,25 (2015: € 3,25) per aandeel")
for w in ("€ 7,97 (2015: € 7,87)", "€ 12,9 miljard (2015: € 13,2 miljard)", "€ 153,3 miljard (2015: € 149,5 miljard)", "Mercedes-Benz Cars (+10%)", "daling van de afzet met 17%"):
    quote("MB98", w)
for w in ("for 2014 of €10.8 billion is at the level of the previous year", "of €7.3 billion is lower than the prior-year amount of €8.7 billion", "increased by 10% to €129.9 billion"):
    quote("MB73", w)
# the 2015 and 2016 division totals before and after special items differ by the items the release of the 2016 results lists
for lab, a, b, items in (("Mercedes-Benz Cars", ("8,927", "8,343"), ("8,112", "7,926"), (-480 - 238 - 64 - 33, -300 - 64 - 121 - 19 + 87)),
                         ("Daimler Trucks", ("2,053", "2,742"), ("1,948", "2,576"), (-91 - 14, -58 - 47 - 61))):
    adj, rep = cells("MB99", "EBIT", *a), cells("MB99", "EBIT", *b)
    assert (rep[0] - adj[0], rep[1] - adj[1]) == items, lab
full(["MB62", "MB63"], 2013, G13, fsb(2013), W13, "a dividend raised from €2.20 for 2012", 2.25, "the FY2013 dividend proposed to the annual meeting (release of the 2013 results)")
R14, N14 = "a dividend raised from €2.25 for 2013", "the FY2014 dividend proposed on 2015-02-05"
full(["MB73", "MB74"], 2014, G14, fsb(2014), W13, R14, 2.45, N14)
full(["MB75"], 2014, G14, fsb(2014), W14, R14, 2.45, N14)
R15, N15 = "a dividend raised from €2.45 for 2014", "the FY2015 dividend proposed on 2016-02-04"
vintage(["MB85"], 2015, 8.08, 13500.0, 149500.0, 8900.0, G14, fsb(2014), W15R, R15, None, None, 3.25, N15, avg=False, units=(2001400.0, 1722561.0, 502500.0, 495668.0))
full(["MB86"], 2015, G15, fsb(2015), W15R, R15, 3.25, N15)
full(["MB87"], 2015, G15, fsb(2015), W15, R15, 3.25, N15)
R16, N16 = "a dividend unchanged from 2015", "the FY2016 dividend proposed on 2017-02-02"
full(["MB98", "MB99"], 2016, G16, fsb(2016), W15, R16, 3.25, N16)
full(["MB100"], 2016, G16, fsb(2016), W16, R16, 3.25, N16)

# ── one-off tests: the special items the company lists (before tax) and the profit for the shareholders ──
TESTS = {}
for w in ("+3,223", "-174", "-116"):
    quote("MB61", w)
quote("MB73", "increased by 27% to €10.1 billion")
quote("MB98", "€ 13,8 miljard in het voorgaande jaar met € 14,2 miljard in 2016")
quote("MB75", "EBIT")
for y, items, n in ((2013, {"gain on the sale of EADS shares": 3223.0, "alternative drive systems": -174.0, "workforce adjustments (trucks)": -116.0, "business repositioning (buses)": -39.0}, 6842),
                    (2014, {"EBIT less EBIT from ongoing business": 10752.0 - 10100.0}, 6962), (2015, {"EBIT less EBIT from ongoing business": 13186.0 - 13800.0}, 8424),
                    (2016, {"EBIT less EBIT adjusted for special items": 12902.0 - 14200.0}, 8526)):
    s = sum(items.values())
    assert n == Y[y]["att"][0]
    TESTS[str(y)] = {"special_items_m": items, "net_income_m": n, "special_items_total_m": s, "share_before_tax": round(n / (n - s), 3),
                     "share_with_full_tax_relief": round(n / (n - s * (1 - 0.29825)), 3), "distorted": not 0.5 <= n / (n - s) <= 2}
TESTS["2013"]["share_without_the_eads_gain_alone"] = round(6842 / (6842 - 3223), 3)
assert not any(t["distorted"] for t in TESTS.values()) and TESTS["2013"]["share_without_the_eads_gain_alone"] < 2

# ── outlooks: words only, no revenue figure and no earnings per share ──
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": re.sub(r" \(summary\)", "", SOURCES[sid]["title"]), "words": quote(sid, words), **k}
SAME = "Daimler assumes that EBIT from the ongoing business will increase significantly in %s"
GUIDES = [
    G(2014, "MB61", "Daimler assumes that Group EBIT from the ongoing business will increase significantly in 2014"),
    G(2014, "MB64", "the Group assumes that its EBIT from the ongoing business will increase significantly in 2014"),
    G(2014, "MB67", SAME % "2014"),
    G(2014, "MB70", "Daimler assumes that EBIT from ongoing business will increase significantly in the year 2014"),
    G(2015, "MB73", "the company assumes that it will significantly increase its unit sales, revenue and EBIT from the ongoing business once again in 2015"),
    G(2015, "MB76", SAME % "2015"),
    G(2015, "MB79", SAME % "2015"),
    G(2015, "MB82", SAME % "the year 2015"),
    G(2016, "MB85", "Daimler assumes that Group EBIT from the ongoing business will increase slightly in 2016"),
    G(2016, "MB88", "Daimler assumes that EBIT from ongoing business will increase slightly in 2016"),
    G(2016, "MB91", "Group EBIT adjusted for special reporting items sums up to €3,973 million (Q2 2015: €3,764 million)", preliminary="Q2 2016"),
    G(2016, "MB92", "Group EBIT adjusted for special items expected to be slightly higher than in 2015"),
    G(2016, "MB95", "Daimler assumes that EBIT adjusted for special items will increase slightly in 2016"),
    G(2017, "MB98", "Vooruitzicht 2017: lichte stijgingen bij afzet, omzet en EBIT"),
    G(2017, "MB101", "Group EBIT sums up to EUR4,008 million (Q1 2016: EUR2,148 million)", preliminary="Q1 2017"),
    G(2017, "MB102", "Significant growth in unit sales, revenue and Group EBIT anticipated for full-year 2017"),
    G(2017, "MB105", "Daimler assumes that Group EBIT will increase significantly once again in 2017"),
    G(2017, "MB108", "Daimler Board of Management decides on first steps to strengthen divisional structure", notice="structure"),
    G(2017, "MB109", "Daimler assumes that Group EBIT will increase significantly once again in 2017"),
    G(2017, "MB112", "will lead to an overall increase of Group Net Income by approximately only EUR1 billion net", notice="tax reform"),
]

# ── the live themes, read on the company's annual reports ──
READINGS = []
ABSENT = {"STREAMING": r"(?i)streaming", "ENERGY_TRANSITION": r"(?i)paris agreement|climate agreement|climate conference|stranded"}
for sid in ("MB63", "MB75", "MB87", "MB100"):
    ar, t = SOURCES[sid]["title"].replace("Daimler ", "the "), text(sid)
    put_ = lambda theme, words: READINGS.append({"theme": theme, "published": PUB[sid], "source": sid, "text": words})
    if sid in ("MB63", "MB75"):
        assert not re.search(r"(?i)\bcloud\b|cloud computing", t), sid
        put_("CLOUD", f"{ar} does not name cloud computing")
    else:
        put_("CLOUD", f"{ar} names it only as a tool of the company's own services ('{quote(sid, 'cloud-based')}')")
    put_("ECOMMERCE", f"{ar} speaks of it only as the company's own '{quote(sid, 'online sales')}'")
    if sid != "MB63":
        for theme, words in (("STREAMING", "does not name it"), ("ENERGY_TRANSITION", "names neither a climate agreement nor stranded reserves")):
            assert not re.search(ABSENT[theme], t), (sid, theme)
            put_(theme, f"{ar} {words}")

# ── prices: the annual reports print each year's highest and lowest close ──
PX = {}
for y, sid, hi, lo, h0, l0 in (("2013", "MB63", "63.15", "38.65", "48.45", "33.40"), ("2014", "MB75", "71.14", "56.01", "63.15", "38.65"),
                               ("2015", "MB87", "95.79", "63.26", "71.14", "56.01"), ("2016", "MB100", "73.64", "51.97", "95.79", "63.26")):
    cl = [c for d, c in CLOSES.items() if d[:4] == y]
    assert abs(float(hi) - max(cl)) < 0.006 and abs(float(lo) - min(cl)) < 0.006, (y, max(cl), min(cl))
    cells(sid, "Highest1?", hi, h0), cells(sid, "Lowest1?", lo, l0)
    PX[y] = {"high": float(hi), "low": float(lo), "source": sid}

# ── append and write ──
F["sources"].update(SOURCES)
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["one_off_tests"].update(TESTS)
F["price_basis"]["yearly_close_high_low"].update(PX)
F["price_basis"]["sources"] += [x["source"] for x in PX.values()]
F["theme_readings"] += READINGS
assert not re.search(r"6[.,]40|6[.,]02", text("MB61"))
F["refused"] = [{"from": PUB["MB61"], "before": PUB["MB62"],
                 "why": ("the 2013 results are public (release of 2014-02-06), but that release prints no earnings per share, and the first document from a permitted source "
                         "that does is the fact sheet dated February 21, 2014"),
                 "reopens": "a document of the company dated 2014-02-06 or 2014-02-07 that prints the 2013 and 2012 earnings per share, on a source that may be used"}]
OUTF = {}
for k, v in F.items():
    OUTF[k] = v
    if k == "_doc_2010_2013":
        OUTF["_doc_2014_2017"] = ("2014-2017, appended by retro/generators/mbg/gen_mbg_2014.py from the releases, fact sheets and reports on the company's own sites "
                                  "(retro/README.md, 'MBG 2014-2017'). Method r2. Do not edit by hand.")
out = json.dumps(OUTF, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
with open(os.path.join(D, "checklist_mbg_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for p in PRINTS:
        print(p["published"], p["quarter"], p["lc_pct"], [p[k] for k in ("revenue_pct", "cars_pct", "trucks_pct", "cars_ros", "cars_ros_bp", "ebit_margin", "ebit_margin_bp", "eps_q", "shares_m")])
    for v in VINTAGES:
        print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_revenue_growth"])
    for y, t in TESTS.items():
        print(y, t)
