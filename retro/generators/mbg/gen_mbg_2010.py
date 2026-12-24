#!/usr/bin/env python3
"""
Append 2010-2013 to retro/facts/MBG.json (Daimler AG, Xetra: DAI) from the company's own documents.

    python3 -I retro/generators/mbg/gen_mbg_2010.py DIR [--check]
    python3 -I retro/generators/mbg/gen_mbg_2010.py --urls     # the addresses of the documents, one per line

DIR holds retro/tools/edgar.py's folder for CIK 1067318 (forms 20-F and 6-K to June 2010) and DIR/co of fetch_mbg_2010.py (never committed).
Every earlier fact must be unchanged (its digest is asserted). Every figure is asserted in its own document, every rate is computed, every
quotation is checked, and DIR/checklist_mbg_2010.json is written for retro/tools/verbatim.py.
Dates: an SEC filing counts from EDGAR's acceptance in Stuttgart time (gen_mbg.py's rule); a document of the company's own sites prints no hour,
so it counts from the next Xetra trading day.
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MBG.json")
sys.path[:0] = [HERE, os.path.join(ROOT, "retro")]
from fetch_mbg_2010 import CO  # noqa: E402
EARLIER = "967ec5222590b597b7a0090df4b4b094d4a8cf5f2b0e5f949e223cc417a6ea98"          # sha256 of the 2008-2009 facts
SEC = {   # id: accession, document, title, supports
    "MB30": ("0001104659-10-007752", "a10-3836_26k", "Daimler release of the 2009 results (Form 6-K)",
             "2009 results: special items, dividend, free cash flow; the 2010 outlook"),
    "MB31": ("0001104659-10-007779", "a10-3836_16k", "Daimler annual press conference of 2010-02-18 with fact sheet (Form 6-K)",
             "Q4 2009 and the full year 2009: unit sales, revenue, EBIT, earnings per share, shares; EBIT without special items"),
    "MB32": ("0001047469-10-001729", "20-F", "Daimler AG, Form 20-F for 2009",
             "2005-2009 earnings per share from continuing operations, revenue and shares; revenue by division; the statutory tax rate; share prices"),
    "MB33": ("0001104659-10-020491", "a10-8349_16k", "Daimler release of preliminary first-quarter figures, 2010-04-19 (Form 6-K)",
             "preliminary Q1 2010 revenue and EBIT (text)"),
    "MB34": ("0001104659-10-021958", "a10-8652_16k", "Daimler Interim Report Q1 2010 (Form 6-K)",
             "Q1 2010 and Q1 2009 unit sales, revenue, EBIT and earnings per share; the 2010 outlook"),
}
WEB = {   # id: title, supports
    "MB35": ("Daimler release of preliminary second-quarter figures, 2010-07-16", "preliminary Q2 2010 revenue and EBIT (text)"),
    "MB36": ("Daimler release of the Q2 2010 results", "Q2 2010 unit sales, revenue, EBIT, return on sales and earnings per share; the 2010 outlook"),
    "MB37": ("Daimler release of the Q3 2010 results", "Q3 2010 unit sales, revenue, EBIT, return on sales and earnings per share; the 2010 outlook"),
    "MB38": ("Daimler release of the 2010 results (Dutch text)", "full year 2010: unit sales, revenue, EBIT, earnings per share, dividend"),
    "MB39": ("Daimler release of the 2010 results (English summary)", "2010 Group EBIT and dividend; the 2011 outlook"),
    "MB40": ("Daimler Annual Report 2010", "2010 earnings per share, revenue, shares, cash and free cash flow; revenue by division; share prices"),
    "MB41": ("Daimler release of the Q1 2011 results", "Q1 2011 unit sales, revenue, EBIT, return on sales and earnings per share; the 2011 outlook"),
    "MB42": ("Daimler release of the Q2 2011 results", "Q2 2011 unit sales, revenue, EBIT, return on sales and earnings per share; the 2011 outlook"),
    "MB43": ("Daimler release of the Q3 2011 results (English summary)", "Q3 2011 Group EBIT, revenue and earnings per share; the 2011 outlook"),
    "MB44": ("Daimler release of the Q3 2011 results (Dutch text)", "Q3 2011 unit sales, EBIT and return on sales by division"),
    "MB45": ("Daimler release of the 2011 results", "full year 2011: unit sales, revenue, EBIT, earnings per share, dividend; the 2012 outlook"),
    "MB46": ("Daimler Annual Report 2011", "2011 earnings per share, revenue, shares, cash and free cash flow; revenue by division; share prices"),
    "MB47": ("Daimler release of the Q1 2012 results (Dutch text)", "Q1 2012 unit sales, revenue, EBIT, return on sales and earnings per share"),
    "MB48": ("Daimler release of the Q1 2012 results (English summary)", "Q1 2012 Group EBIT and earnings per share; the 2012 outlook"),
    "MB49": ("Daimler release of the Q2 2012 results", "Q2 2012 unit sales, revenue, EBIT, return on sales and earnings per share; the 2012 outlook"),
    "MB50": ("Daimler release of the Q3 2012 results", "Q3 2012 unit sales, revenue, EBIT, return on sales and earnings per share; the 2012 outlook"),
    "MB51": ("Daimler release of the 2012 results", "full year 2012: unit sales, revenue, EBIT, earnings per share, dividend; the 2013 outlook"),
    "MB52": ("Daimler Annual Report 2012", "2012 earnings per share, revenue, shares, cash and free cash flow; revenue by division; share prices"),
    "MB53": ("Daimler Interim Report Q1 2013", "Q1 2013 revenue growth without exchange rates"),
    "MB54": ("Daimler Fact Sheet Q1 2013", "Q1 2013 and Q1 2012 unit sales, revenue, EBIT and earnings per share"),
    "MB55": ("Daimler Interim Report Q2 2013", "the date of the 2013 results"),
    "MB56": ("Daimler Fact Sheet Q2 2013", "Q2 2013 and Q2 2012 unit sales, revenue, EBIT and earnings per share"),
    "MB57": ("Daimler release of the Q3 2013 results", "Q3 2013 revenue growth without exchange rates; the 2013 outlook"),
    "MB58": ("Daimler Fact Sheet Q3 2013", "Q3 2013 and Q3 2012 unit sales, revenue, EBIT and earnings per share"),
    "MB59": ("Daimler release of the Q2 2013 results", "Q2 2013 revenue growth without exchange rates; the 2013 outlook"),
    "MB60": ("Daimler release of the Q1 2013 results (English summary)", "Q1 2013 Group EBIT and earnings per share; the 2013 outlook"),
}
sec_url = lambda s: f"https://www.sec.gov/Archives/edgar/data/1067318/{SEC[s][0].replace('-', '')}/{SEC[s][0]}-index.htm"
if "--urls" in sys.argv:
    print("\n".join([sec_url(s) for s in SEC] + [u for _, u in CO.values()]))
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
    if sid in CO:
        return os.path.join(D, "co", f"{sid}.txt")
    f = os.path.join(D, "other", SEC[sid][0])
    c = [x for x in os.listdir(f) if x.endswith(".rows.txt") and SEC[sid][1] in x and not x.startswith("EX")]
    assert len(c) == 1, (sid, c)
    return os.path.join(f, c[0])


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
        m = (re.search if sid in ("MB40", "MB46", "MB52") else re.match)(rf"\s*(?:{label})(?![A-Za-z])[^\d(\-]*(.*)$", l)
        if m and re.search(rf"(?<![\d.,(]){re.escape(first)}[\s|]+{re.escape(second)}(?![\d,])", m.group(1)):
            quote(sid, l.strip())
            return num(first), num(second)
    raise AssertionError((sid, label, first, second))


with open(os.path.join(D, "allrows.json"), encoding="utf-8") as fh:
    ACCEPT = {r[3]: (r[0], r[1]) for r in json.load(fh)}
SOURCES = {}
for sid, (acc, doc, title, sup) in SEC.items():
    loc = dt.datetime.fromisoformat(ACCEPT[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Berlin"))
    day = loc.date().isoformat()
    if loc.strftime("%H:%M") < "17:30":
        pub, said = day, f"accepted by EDGAR {day} {loc:%H:%M} Stuttgart time: public by that day's Xetra close"
    else:
        pub = next(d for d in DAYS if d > day)
        said = f"accepted by EDGAR {day} {loc:%H:%M} Stuttgart time, after the Xetra close: it counts from the next trading day"
    assert pub in CLOSES, (sid, pub)
    SOURCES[sid] = {"published": pub, "release_time": said, "title": title, "url": sec_url(sid), "supports": sup}
for sid, (day, u) in CO.items():
    SOURCES[sid] = {"published": next(d for d in DAYS if d > day), "release_time": f"released {day}, no hour printed: it counts from the next Xetra trading day",
                    "title": WEB[sid][0], "url": f"the company's own document; its address is under {sid} in retro/README.md, 'MBG'", "supports": WEB[sid][1],
                    "hosted_at": u}
PUB = {s: v["published"] for s, v in SOURCES.items()}
# the release days as the documents or the calendars of earlier reports print them
for sid, words in (("MB30", "February 18, 2010"), ("MB34", "July 27, 2010"), ("MB35", "July 27, 2010"), ("MB40", "Presentation of the Annual Report 2010"),
                   ("MB40", "March 2, 2011"), ("MB40", "February 16, 2011"), ("MB40", "April 29, 2011"), ("MB46", "February 22, 2012"), ("MB46", "April 27, 2012"),
                   ("MB46", "February 9, 2012"), ("MB52", "February 25, 2013"), ("MB52", "February 7, 2013"), ("MB37", "28\nOttobre\n2010"),
                   ("MB38", "16\nfebruari\n2011"), ("MB39", "16\nFebbraio\n2011"), ("MB43", "27\nOttobre\n2011"), ("MB44", "27\noktober\n2011"),
                   ("MB47", "27\napril\n2012"), ("MB48", "27\nAprile\n2012"), ("MB54", "April 24, 2013"), ("MB56", "July 24, 2013"), ("MB58", "October 24, 2013")):
    quote(sid, words)
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the 2008-2009 facts, unchanged ──
with open(OUT, encoding="utf-8") as fh:
    F = json.load(fh)
mine = lambda s: int(s[2:]) >= 30
F.pop("_doc_2010_2013", None)
F.pop("theme_readings", None)
F["sources"] = {k: v for k, v in F["sources"].items() if not mine(k)}
for k in ("history_vintages", "prints", "guides"):
    F[k] = [x for x in F[k] if x["published"] < "2010-01-01"]
F["one_off_tests"] = {k: v for k, v in F["one_off_tests"].items() if k < "2009"}
F["price_basis"]["yearly_close_high_low"] = {k: v for k, v in F["price_basis"]["yearly_close_high_low"].items() if k < "2009"}
F["price_basis"]["sources"] = [s for s in F["price_basis"]["sources"] if not mine(s)]
digest = hashlib.sha256(json.dumps(F, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
assert digest == EARLIER, ("an earlier fact differs", digest)

# ── quarterly prints ──
PRINTS = []
PREVQ = {p["quarter"]: p for p in F["prints"]}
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
        assert abs(growth - rep) <= 9, (q, growth, rep)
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


def said(printed, a, b):
    """A growth rate the release prints as a whole percentage agrees with the two figures used."""
    assert abs((a / b - 1) * 100 - printed) <= 0.62, (printed, a, b)
    return a, b


# Q4 2009: the fact sheet of the press conference, columns Q1 to Q4 of 2009 and 2008
def col09(label, lo, hi, a, b):
    v = cells("MB31", label, a, b)
    assert lo <= abs(v[0]) <= hi, (label, v)
    return v


put("MB31", "Q4 2009", 2009, 4, "Q1 2010 print (April 27, 2010)", col09("Revenue", 2e4, 3e4, "21,323", "23,996"), col09("EBIT", 0, 5e3, "448", "(1,947)"),
    col09("Mercedes-Benz Cars", 1e4, 2e4, "11,445", "10,746"), col09("Mercedes-Benz Cars", 0, 1e3, "608", "(359)"), None,
    col09("Daimler Trucks", 0, 1e3, "(224)", "86"), col09(r"Mercedes-Benz Cars\*", 2e5, 4e5, "303,552", "284,956"),
    col09("Daimler Trucks", 5e4, 2e5, "73,718", "118,859"), col09("continuing operations, basic", 0, 9, "(0.34)", "(1.32)"), None, None,
    sh=cells("MB31", "basic", "1,024.0", "927.8")[0])
quote("MB31", "Fact Sheet for Q4 2009 and Full Year 2009")
T34 = lambda label, a, b: cells("MB34", label, a, b)
put("MB34", "Q1 2010", 2010, 1, "Q2 2010 print (July 27, 2010)", T34("Revenue", "21,187", "18,679"), T34("EBIT", "1,190", "(1,426)"),
    T34("Revenue", "11,595", "9,067"), T34("EBIT", "806", "(1,123)"), None, T34("EBIT", "130", "(142)"), T34("Unit sales", "277,117", "231,193"),
    T34("Unit sales", "70,557", "65,405"), T34("Basic", "0.65", "(1.40)"), 15, "adjusted for exchange-rate effects, revenue grew by 15%.")

# Q2 2010 to Q3 2012: the releases print figures rounded to 0.1 billion euros and to hundreds of vehicles
quote("MB36", "Group EBIT of €2,104 million in the second quarter (Q2 2009: minus €1,005 million)")
quote("MB36", "€25.1 billion (Q2 2009: €19.6 billion)")
quote("MB36", "increased its unit sales by 19% to 342,500 vehicles")
quote("MB36", "increased by 33% to €14.0 billion. EBIT rose by €1.7 billion to €1,376 million. The division’s return on sales was 9.8% (Q2 2009: minus 3.2%).")
quote("MB36", "Daimler Trucks increased its unit sales by 55% to 83,800 vehicles")
quote("MB36", "€1.18 (Q2 2009: loss per share of €0.99)")
cars09, trucks09 = cells("MB31", r"Mercedes-Benz Cars\*", "287,243", "353,976")[0], cells("MB31", "Daimler Trucks", "54,134", "122,809")[0]
quote("MB36", "EBIT of €300 million (Q2 2009: minus €508 million) and a return on sales of 5.1% (Q2 2009: minus 12.0%)")
put("MB36", "Q2 2010", 2010, 2, "Q3 2010 print (October 28, 2010)", (25100.0, 19600.0), (2104.0, -1005.0), (14000.0, None), (1376.0, -340.0), (9.8, -3.2),
    (300.0, -508.0), said(19, 342500.0, cars09), said(55, 83800.0, trucks09), (1.18, -0.99), 21, "adjusted for exchange-rate effects, revenue grew by 21%.")
quote("MB34", "October 28, 2010")

quote("MB37", "€2,418 million (Q3 2009: €470 million)")
quote("MB37", "€25.1 billion (Q3 2009: €19.3 billion)")
quote("MB37", "€1.44 (Q3 2009: €0.04)")
quote("MB37", "by 17% to 317,500 vehicles. Revenue rose by 33% to €13.7 billion.")
quote("MB37", "EBIT of €1,299 million")
quote("MB37", "(Q3 2009: EBIT of €355 million). The return on sales improved from 3.5% to 9.5%.")
quote("MB37", "to 94,800 vehicles, compared with 66,100 in the third quarter of last year")
quote("MB37", "EBIT of €500 million")
quote("MB37", "(Q3 2009: EBIT of minus €127 million)")
put("MB37", "Q3 2010", 2010, 3, "Q4 2010 print (February 16, 2011)", (25100.0, 19300.0), (2418.0, 470.0), (13700.0, None), (1299.0, 355.0), (9.5, 3.5),
    (500.0, -127.0), said(17, 317500.0, cells("MB31", r"Mercedes-Benz Cars\*", "271,917", "315,796")[0]), (94800.0, 66100.0), (1.44, 0.04), 22,
    "adjusted for exchange-rate effects, revenue grew by 22%.")

# a fourth quarter after 2009: no table of quarters is published with the year's results, so it is the year less the three quarters, both as the releases print them
def fourth(sid, year, nxt, fy, prior):
    """fy: the year as its release prints it; prior: the derived or published fourth quarter of the year before."""
    ps = [p for p in PRINTS if p["fy"] == year][:3]
    assert [p["q"] for p in ps] == [1, 2, 3], year
    r = lambda k, i=0: [p["raw"][k][i] for p in ps]
    # hundreds of vehicles and tenths of billions, as every release of the year prints them
    now = {"rev": fy["rev"] - sum(round(x, -2) for x in r("revenue_m")), "ebit": fy["ebit"] - sum(r("ebit_m")),
           "crev": fy["crev"] - sum(round(x, -2) for x in r("cars_revenue_m")), "cebit": fy["cebit"] - sum(r("cars_ebit_m")),
           "tebit": fy["tebit"] - sum(r("trucks_ebit_m")), "cars": fy["cars"] - sum(round(x, -2) for x in r("cars_units")),
           "trucks": fy["trucks"] - sum(round(x, -2) for x in r("trucks_units")), "eps": round(fy["eps"] - sum(p["eps_q"] for p in ps), 2)}
    now = {k: round(v, 2) + 0.0 for k, v in now.items()}
    pair = lambda k: (now[k], prior[k])
    put(sid, f"Q4 {year}", year, 4, nxt, pair("rev"), pair("ebit"), pair("crev"), pair("cebit"), None, pair("tebit"), pair("cars"), pair("trucks"), pair("eps"),
        None, None, note="the year less its first three quarters as published; the release states the currency effect for the year only")
    return now


for w in ("€ 7.274 (2009: - 1.513) mio.", "€ 4,28 (2009: - 2,63)", "met 24% naar € 97,8 mrd.", "met 17% naar 1.276.800 (2009: 1.093.900)", "met 29% naar € 53,4 mrd.",
          "een EBIT van € 4.656 (2009: - 500) mio.", "met 37% naar 355.300 (2009: 259.300) voertuigen", "€ 1.323 (2009:", "Na wisselkoerscorrectie bedroeg de toename 19%.",
          "naar € 4.674 (2009: - 2.644) mio.", "in 2010 duidelijk met € 2,7 mrd. naar € 5,4 mrd.", "€ 1,85 per aandeel"):
    quote("MB38", w)
p09 = PRINTS[0]["raw"]
FY10 = {"rev": 97800.0, "ebit": 7274.0, "crev": 53400.0, "cebit": 4656.0, "tebit": 1323.0, "cars": 1276800.0, "trucks": 355300.0, "eps": 4.28}
Q410 = fourth("MB38", 2010, "Q1 2011 print (April 29, 2011)", FY10,
              {"rev": p09["revenue_m"][0], "ebit": p09["ebit_m"][0], "crev": p09["cars_revenue_m"][0], "cebit": p09["cars_ebit_m"][0], "tebit": p09["trucks_ebit_m"][0],
               "cars": p09["cars_units"][0], "trucks": p09["trucks_units"][0], "eps": -0.34})
SHARES_AT.append((PUB["MB40"], cells("MB40", r"[^\d]*of shares outstanding – basic", "1,050.8", "1,003.8")[0]))
for w in ("€2,031 million (Q1 2010: €1,190 million)", "€0.99 (Q1 2010: €0.65)", "€24.7 billion (Q1 2010: €21.2 billion)", "by 12% to 310,700 vehicles (Q1 2010: 277,100)",
          "by 20% to €13.9 billion. With EBIT of €1,288 million in the first quarter", "Its return on sales was 9.3% (Q1 2010: 7.0%)",
          "increased by 27% to 89,300 units", "The division’s EBIT of €415 million"):
    quote("MB41", w)
put("MB41", "Q1 2011", 2011, 1, "Q2 2011 print (July 27, 2011)", (24700.0, 21200.0), (2031.0, 1190.0), (13900.0, None), (1288.0, 806.0), (9.3, 7.0), (415.0, 130.0),
    said(12, 310700.0, 277100.0), said(27, 89300.0, 70600.0), (0.99, 0.65), 15, "Adjusted for exchange-rate effects, revenue grew by 15%.")
quote("MB40", "July 27, 2011")
for w in ("Group EBIT amounted to €2,581 million (Q2 2010: €2,104 million)", "€1.51 (Q2 2010: €1.18)", "by 5% to €26.3 billion (Q2 2010: €25.1 billion)",
          "to a new record of 357,600 vehicles in the second quarter (Q2 2010: 342,500)", "Revenue rose by 4% to €14.6 billion.",
          "EBIT of €1,566 million (Q2 2010: €1,376 million). Its return on sales was 10.7%, which was also a new record (Q2 2010: 9.8%).",
          "by 9% to 91,500 vehicles (Q2 2010: 83,800)", "EBIT of €474 million (Q2 2010: €300 million)"):
    quote("MB42", w)
put("MB42", "Q2 2011", 2011, 2, "Q3 2011 print (October 27, 2011)", (26300.0, 25100.0), (2581.0, 2104.0), (14600.0, None), (1566.0, 1376.0), (10.7, 9.8), (474.0, 300.0),
    (357600.0, 342500.0), (91500.0, 83800.0), (1.51, 1.18), 9, "adjusted for exchange-rate effects, revenue grew by 9%.")
quote("MB40", "October 27, 2011")
for w in ("€1,968 million (Q3 2010: €2,418 million)", "€26.4 billion (Q3 2010: €25.1 billion)", "€1.21 (Q3 2010: €1.44)", "€1,108 million (Q3 2010: €1,299 million)",
          "€555 million (Q3 2010: €496 million)"):
    quote("MB43", w)
for w in ("337.200 eenheden (2010: 317.500 eenheden)", "€ 13,8 miljard (2010: 13,7 miljard)", "Het omzetrendement bedroeg 8% (2010: 9,5%).",
          "met 22% in vergelijking met dezelfde periode vorig jaar verhogen naar 115.600 eenheden", "€ 555 miljoen (2010: € 496 miljoen)"):
    quote("MB44", w)
put("MB44", "Q3 2011", 2011, 3, "Q4 2011 print (February 9, 2012)", (26400.0, 25100.0), (1968.0, 2418.0), (13800.0, 13700.0), (1108.0, 1299.0), (8.0, 9.5), (555.0, 496.0),
    (337200.0, 317500.0), said(22, 115600.0, 94800.0), (1.21, 1.44), 8, "Na correctie van wisselkoersschommelingen bedroeg de omzetstijging 8%.")
for w in ("Group EBIT rose by 20% to €8,755 million (2010: €7,274 million)", "€8,977 million in 2011 (2010: €7,212 million)", "€6,029 million", "€5.32 (2010: €4.28)",
          "by 9% to €106.5 billion", "sales of 1,381,400 vehicles (2010: 1,276,800)", "by 7% to a record of €57.4 billion (2010: €53.4 billion)",
          "EBIT of €5,192 million, a significant improvement compared with the prior-year result (2010: €4,656 million)", "by 20% to 425,800 vehicles",
          "EBIT of €1,876 million was also significantly higher than in the prior year (2010: €1,332 million)", "a dividend of €2.20 per share be paid out (2010: €1.85)"):
    quote("MB45", w)
FY11 = {"rev": 106500.0, "ebit": 8755.0, "crev": 57400.0, "cebit": 5192.0, "tebit": 1876.0, "cars": 1381400.0, "trucks": 425800.0, "eps": 5.32}
# the trucks' fourth quarter of 2010 with the restated year (1,332) and third quarter (496) that the 2011 releases print
Q411 = fourth("MB45", 2011, "Q1 2012 print (April 27, 2012)", FY11, {**Q410, "tebit": 1332.0 - 130.0 - 300.0 - 496.0})
SHARES_AT.append((PUB["MB46"], cells("MB46", r"[^\d]*of shares outstanding – basic", "1,066.0", "1,050.8")[0]))
for w in ("€ 2.130 mio.", "(Q1/2011: € 2.031 mio.)", "van € 0,99 in 2011 naar € 1,25", "€ 27 mrd. en dat is 9% hoger dan vorig jaar", "met 9% naar 338.300 (Q1/2011: 310.700) eenheden",
          "met 8% naar € 14,9 mrd.", "een EBIT van € 1.252 mio.", "(Q1/2011: 1.288 mio.). Het omzetrendement bedroeg 8,4% (Q1/2011: 9,3%).",
          "€ 383 mio. onder het niveau van vorig jaar (Q1/2011: € 413 mio.)", "steeg met 21% naar 107.700 eenheden"):
    quote("MB47", w)
quote("MB48", "(Q1 2011: €2,031 million)")
put("MB47", "Q1 2012", 2012, 1, "Q2 2012 print (July 25, 2012)", (27000.0, 24700.0), (2130.0, 2031.0), (14900.0, None), (1252.0, 1288.0), (8.4, 9.3), (383.0, 413.0),
    (338300.0, 310700.0), said(21, 107700.0, 89300.0), (1.25, 0.99), 7, "Na correctie van wisselkoersverschillen bedroeg de omzetstijging 7%.")
quote("MB46", "July 25, 2012")
for w in ("€2,243 million (Q2 2011: €2,581 million)", "€1.34 (Q2 2011: €1.51)", "by 10% to €28.9 billion", "by 4% to 370,400 units", "by 5% to €15.4 billion",
          "return on sales was 8.6% (Q2 2011: 10.7%)", "by 34% to 122,200 units", "EBIT of €524 million (Q2 2011: €486 million)", "With EBIT of €1,314 million in the second quarter of 2012"):
    quote("MB49", w)
put("MB49", "Q2 2012", 2012, 2, "Q3 2012 print (October 25, 2012)", said(10, 28900.0, 26300.0), (2243.0, 2581.0), (15400.0, None), (1314.0, 1566.0), (8.6, 10.7), (524.0, 486.0),
    said(4, 370400.0, 357600.0), said(34, 122200.0, 91500.0), (1.34, 1.51), 4, "Adjusted for exchange-rate effects, revenue grew by 4%.")
quote("MB46", "October 25, 2012")
for w in ("€1,921 million", "€1.03 (Q3 2011: €1.21)", "Revenue of €28.6 billion was 8% above the prior-year level", "by 2% to 345,400 units",
          "€15.2 billion (Q3 2011: €13.8 billion)", "EBIT of €975 million", "return on sales was 6.4% (Q3 2011: 8.0%)", "by 3% to 119,100 vehicles",
          "EBIT of €507 million and a return on sales of 6.3% (Q3 2011: €555 million and 7.3%)"):
    quote("MB50", w)
put("MB50", "Q3 2012", 2012, 3, "Q4 2012 print (February 7, 2013)", said(8, 28600.0, 26400.0), (1921.0, 1968.0), (15200.0, 13800.0), (975.0, 1108.0), (6.4, 8.0), (507.0, 555.0),
    said(2, 345400.0, 337200.0), said(3, 119100.0, 115600.0), (1.03, 1.21), 3, "Adjusted for changes in currency exchange rates, the increase amounted to 3%.")
for w in ("EBIT of €8.6 billion in 2012 (2011: €8.8 billion). EBIT from the ongoing business amounted to €8.1 billion (2011: €9.0 billion).", "€6.5 billion (2011: €6.0 billion)",
          "€5.71 (2011: €5.32)", "by 7% to €114.3 billion", "sold 1,451,600 vehicles in the year under review (2011: 1,381,400)", "by 7% to a new record of €61.7 billion",
          "EBIT of €4,389 million was below the prior-year figure of €5,192 million", "sold 462,000 vehicles during in 2012, which is 9% more", "EBIT of €1,714 million was below the prior-year figure (2011: €1,876 million)",
          "amounted to €1.5 billion in 2012", "a dividend of €2.20 per share"):
    quote("MB51", w)
FY12 = {"rev": 114300.0, "ebit": 8600.0, "crev": 61700.0, "cebit": 4389.0, "tebit": 1714.0, "cars": 1451600.0, "trucks": 462000.0, "eps": 5.71}
Q412 = fourth("MB51", 2012, "Q1 2013 print (April 24, 2013)", FY12, Q411)
SHARES_AT.append((PUB["MB52"], cells("MB52", r"[^\d]*of shares outstanding – basic", "1,066.8", "1,066.0")[0]))


# 2013: the fact sheets, this year's quarter beside the year-ago quarter
def y13(sid, q, nxt, r, growth, words, wsid):
    c = lambda label, k: cells(sid, label, *r[k])
    put(sid, f"Q{q} 2013", 2013, q, nxt, c("Revenue", "rev"), c(r"EBIT\*?", "ebit"), c("Mercedes-Benz Cars", "crev"), c("EBIT", "cebit"), None, c("EBIT", "tebit"),
        c("Mercedes-Benz Cars", "cars"), c("Daimler Trucks", "trucks"), c("basic", "eps"), growth, words, wsid, sh=c("basic", "sh")[0])


y13("MB54", 1, "Q2 2013 print (July 24, 2013)", {"rev": ("26,102", "27,011"), "ebit": ("917", "2,098"), "crev": ("14,110", "14,937"), "cebit": ("460", "1,230"),
    "tebit": ("116", "376"), "cars": ("341,511", "338,303"), "trucks": ("101,433", "107,664"), "eps": ("0.50", "1.26"), "sh": ("1,067.7", "1,066.4")},
    -1.5, "Adjusted for the effects of currency translation, decrease in revenue of 1.5%.", "MB53")
quote("MB52", "July 24, 2013")
y13("MB56", 2, "Q3 2013 print (October 24, 2013)", {"rev": ("29,692", "28,884"), "ebit": ("5,242", "2,268"), "crev": ("16,324", "15,364"), "cebit": ("1,041", "1,337"),
    "tebit": ("434", "524"), "cars": ("404,711", "370,384"), "trucks": ("123,763", "122,217"), "eps": ("2.65", "1.39"), "sh": ("1,068.4", "1,066.4")},
    5, "Adjusted for exchange-rate effects, revenue grew by 5%.", "MB59")
quote("MB52", "October 24, 2013")
quote("MB55", "February 6, 2014")
y13("MB58", 3, "Q4 2013 print (February 6, 2014)", {"rev": ("30,099", "28,572"), "ebit": ("2,231", "1,923"), "crev": ("16,521", "15,238"), "cebit": ("1,200", "973"),
    "tebit": ("522", "501"), "cars": ("395,446", "345,418"), "trucks": ("124,465", "119,142"), "eps": ("1.72", "1.06"), "sh": ("1,069.4", "1,067.0")},
    11, "Adjusted for exchange-rate effects, revenue grew by 11%.", "MB57")

# ── annual vintages: each results release and each annual report ──
NAMES = ("Mercedes-Benz Cars", "Daimler Trucks", "Mercedes-Benz Vans", "Daimler Buses", "Daimler Financial Services")
def groups(sid, rows):
    v = [cells(sid, n, a, b) for n, (a, b) in zip(NAMES, rows)]
    return [[n, round(a / 1000, 3), pct(a, b)] for n, (a, b) in zip(NAMES, v)]


# the 20-F's table holds revenue | EBIT of 2009, 2008 and 2007 side by side
quote("MB32", "Mercedes-Benz Cars | 41,318 | (500) | 47,772 | 2,117 | 52,430 | 4,753")
G09 = groups("MB31", (("41,318", "47,772"), ("18,360", "28,572"), ("6,215", "9,479"), ("4,238", "4,808"), ("11,996", "11,964")))
G10 = groups("MB40", (("53,426", "41,318"), ("24,024", "18,360"), ("7,812", "6,215"), ("4,558", "4,238"), ("12,788", "11,996")))
G11 = groups("MB46", (("57,410", "53,426"), ("28,751", "24,024"), ("9,179", "7,812"), ("4,418", "4,558"), ("12,080", "12,788")))
G12 = groups("MB52", (("61,660", "57,410"), ("31,389", "28,751"), ("9,070", "9,179"), ("3,929", "4,418"), ("13,550", "12,080")))
B08 = F["history_vintages"][-1]
EPS = {**{y: x for v in F["history_vintages"] for y, x in v["eps_as_reported"].items()}, **{y: x for y, x in B08["eps_as_reported"].items()}}
for y, a in (("2009", "(2.63)"), ("2008", "1.71"), ("2007", "4.67"), ("2006", "3.06"), ("2005", "2.16")):
    EPS[y] = EPS[y] if y != "2009" else -2.63
    assert num(a) == EPS[y]
quote("MB32", "Net profit (loss) from continuing operations | (2.63) | 1.71 | 4.67 | 3.06 | 2.16")
quote("MB32", "Revenue1 | € | 78,924 | € | 98,469 | € | 101,569 | € | 99,222 | € | 95,209")
quote("MB32", "Basic | 1,003.8 | 957.7 | 1,037.8 | 1,022.1 | 1,014.7")
quote("MB40", "4.28          -2.63")
quote("MB46", "5.32          4.28     -2.63")
quote("MB52", "5.71       5.32      4.28")
EPS.update({"2010": 4.28, "2011": 5.32, "2012": 5.71})
REV = {**{y: x for v in F["history_vintages"] for y, x in v["revenue_eur_b"].items()}, **B08["revenue_eur_b"], "2009": 78.924}
SH = {**{y: x for v in F["history_vintages"] for y, x in v["shares_m"].items()}, **B08["shares_m"], "2009": 1003.8}
assert [REV[y] for y in ("2006", "2005")] == [99.222, 95.209] and [SH[y] for y in ("2008", "2007", "2006", "2005")] == [957.7, 1037.8, 1022.1, 1014.7]
# the revenue of 2008 and 2007 is restated: the fact sheet of the 2009 results prints 2008 (98,469, before 95,873), the 20-F for 2009 both (2007: 101,569, before 99,399)
assert (REV["2008"], REV["2007"]) == (95.873, 99.399)
REV["2008"] = cells("MB31", "Revenue", "78,924", "98,469")[1] / 1000
cells("MB40", "Revenue", "97,761", "78,924")
cells("MB46", "Revenue", "106,540", "97,761")
cells("MB52", "Revenue", "114,297", "106,540")
OLD_EX = {k: v for x in F["history_vintages"] for k, v in x["excluded_years"].items()}
quote("MB31", "When special items are excluded, EBIT from ongoing operations amounts to minus €0.8 billion.")
quote("MB30", "€2.63")
EX = {**OLD_EX, "2009": {"note": ("2009 leaves the history: a loss (-€2.63 a share), and a loss too without its special items (EBIT from ongoing operations of minus €0.8 billion, "
                                  "the company says), and no earnings per share without them is published"), "source": "MB31"}}
W09 = ("the release of the 2009 results says that 'vehicle unit sales fell in all segments due to the global economic crisis', a year after the release of the 2008 results saw the "
       "commercial vehicle business 'at the beginning of a distinct cyclical downturn phase'")
quote("MB30", "vehicle unit sales fell in all segments due to the global economic crisis")
quote("MB40", "Prices of cyclical stocks such as Daimler’s suffered")
quote("MB46", "price of cyclical stocks such as Daimler’s")
quote("MB52", "of cyclical stocks such as Daimler’s")
stock = lambda r: f"the {r} counts the company's own shares among the 'cyclical stocks such as Daimler’s'"
cycles = lambda r, sid: f"the {r} sets its return target of 9% in the automotive business '" + quote(sid, "across market and product cycles") + "'"


def basis(y):
    us = {2009: "without one-time effects as the company printed it for 2000-2002", 2010: "without one-time effects as the company printed it for 2001-2002",
          2011: "without one-time effects as the company printed it for 2002"}.get(y)
    return "basic earnings per share from continuing operations: under U.S. GAAP to 2004" + (f", {us}; under IFRS from 2005" if us else "; under IFRS from 2005")


UNITS = {2009: (1093905.0, 1273013.0, 259328.0, 472074.0), 2010: (1276800.0, 1093900.0, 355300.0, 259300.0), 2011: (1381400.0, 1276800.0, 425800.0, 355300.0),
         2012: (1451600.0, 1381400.0, 462000.0, 425800.0)}
cells("MB31", r"Mercedes-Benz Cars\*", "1,093,905", "1,273,013"), cells("MB31", "Daimler Trucks", "259,328", "472,074")
VINTAGES = []


def vintage(srcs, y, ebit, rev, net, groups_, gbasis, why, ret, fcf, cash, div, div_note, avg=True, rev_hist=None):
    """The history in force from the latest of srcs. ebit, rev, net in EUR million; avg: whether the year's average share count is printed."""
    ys, y_ = [str(k) for k in range(y - 9, y + 1)], str(y)
    excl = {k: EX[k] for k in ("2003", "2008", "2009") if k in ys}
    REV[y_] = round(rev / 1000, 3)
    u = UNITS[y]
    if ebit > 0:
        tax, note = round(1 - net / ebit, 4), f"FY{yy(y)}: 1 less net profit €{net:,.0f}M / EBIT €{ebit:,.0f}M (tax, interest)"
    else:
        tax, note = 0.29825, f"FY{yy(y)} EBIT is a loss: the German statutory rate of 29.825% stands in its place (display only)"
    hs = [s for s, last in (("MB3", 2000), ("MB5", 2001), ("MB7", 2002)) if last >= y - 9]
    VINTAGES.append({
        "published": max(PUB[s] for s in srcs if s in PUB), "sources": srcs, "company": "Daimler AG", "exchange": "Xetra", "listed_symbol": "DAI", "fy_label": f"FY{yy(y)}",
        "business_line": "premium cars, trucks, vans, buses and vehicle finance", "eps_normalized": {k: EPS[k] for k in ys if k not in excl},
        "eps_as_reported": {k: EPS[k] for k in ys}, "excluded_years": excl, "revenue_eur_b": {k: REV[k] for k in ys}, "revenue_label": "revenue",
        "shares_m": {k: SH[k] for k in ys if k in SH and (avg or k != y_)}, "margin_signal_name": "Group EBIT margin change",
        "prev_fy_ebit_margin": round(ebit / rev * 100, 2), "prev_fy_ebit_margin_note": f"FY{yy(y)} EBIT €{ebit:,.0f}M / revenue €{rev:,.0f}M".replace("€-", "-€"),
        "prev_fy_revenue_growth": pct(REV[y_], REV[str(y - 1)]), "prev_fy_cars_pct": pct(u[0], u[1]), "prev_fy_trucks_pct": pct(u[2], u[3]), "tax_rate": tax,
        "tax_note": note, "fcf_label": f"FY{yy(y)}", "fcf_b": fcf, "fcf_note": f"free cash flow of the industrial business, {y}", "cash_b": cash, "dividend_annual": div,
        "dividend_note": div_note, "cash_return_text": ret, "groups": groups_, "groups_basis": gbasis, "why": why, "history_sources": hs, "pe_window_start": None,
        "normalization": "; ".join([basis(y)] + [x["note"] for x in excl.values()])})


quote("MB30", "no dividend should be distributed for the year 2009")
quote("MB30", "€2.7 billion")
quote("MB32", "Cash and cash equivalents at the end of the period | 9,800 | 6,912 | 15,631")
R9 = "no dividend for 2009 after €0.60 for 2008"
vintage(["MB23", "MB30", "MB31"], 2009, -1513.0, 78924.0, -2644.0, G09, "FY09 revenue by division (fact sheet of the 2009 results)", W09, R9, 2.7, None, 0.0,
        "no dividend for 2009 (release of 2010-02-18)")
quote("MB32", "statutory rate of 29.825%")
REV["2007"] = 101.569
vintage(["MB23", "MB30", "MB31", "MB32"], 2009, -1513.0, 78924.0, -2644.0, G09, "FY09 revenue by division (Form 20-F for 2009)", W09, R9, 2.7, 9.8, 0.0,
        "no dividend for 2009 (Form 20-F for 2009)")
R10 = "a dividend again after none for 2009"
vintage(["MB23", "MB30", "MB38"], 2010, 7274.0, 97800.0, 4674.0, G09, "FY09 revenue by division (Form 20-F for 2009)", W09, R10, 5.4, None, 1.85,
        "the FY2010 dividend proposed on 2011-02-16", avg=False)
SH["2010"] = cells("MB40", r"[^\d]*of shares outstanding – basic", "1,050.8", "1,003.8")[0]
UNITS[2010] = (*cells("MB40", "Unit sales", "1,276,827", "1,093,905"), *cells("MB40", "Unit sales", "355,263", "259,328"))
vintage(["MB40"], 2010, 7274.0, 97761.0, 4674.0, G10, "FY10 revenue by division (Annual Report 2010)", stock("Annual Report 2010"), R10, 5.43,
        cells("MB40", "Cash and cash equivalents", "10,903", "9,800")[0] / 1000, 1.85, "the FY2010 dividend proposed to the annual meeting (Annual Report 2010)")
R11 = "a dividend raised from €1.85 for 2010"
vintage(["MB45"], 2011, 8755.0, 106500.0, 6029.0, G10, "FY10 revenue by division (Annual Report 2010)", cycles("release of the 2011 results", "MB45"), R11, None, None, 2.20,
        "the FY2011 dividend proposed on 2012-02-09", avg=False)
SH["2011"] = cells("MB46", r"[^\d]*of shares outstanding – basic", "1,066.0", "1,050.8")[0]
cells("MB46", "Free cash flow of the industrial business", "989", "5,432")
UNITS[2011] = (*cells("MB46", "Unit sales", "1,381,416", "1,276,827"), *cells("MB46", "Unit sales", "425,756", "355,263"))
vintage(["MB46"], 2011, 8755.0, 106540.0, 6029.0, G11, "FY11 revenue by division (Annual Report 2011)", stock("Annual Report 2011"), R11, 0.99,
        cells("MB46", "Cash and cash equivalents", "9,576", "10,903")[0] / 1000, 2.20, "the FY2011 dividend proposed to the annual meeting (Annual Report 2011)")
R12 = "a dividend unchanged from 2011"
vintage(["MB51"], 2012, 8600.0, 114300.0, 6500.0, G11, "FY11 revenue by division (Annual Report 2011)", cycles("release of the 2012 results", "MB51"), R12, 1.5, None, 2.20,
        "the FY2012 dividend proposed on 2013-02-07", avg=False)
SH["2012"] = cells("MB52", r"[^\d]*of shares outstanding – basic", "1,066.8", "1,066.0")[0]
UNITS[2012] = (*cells("MB52", "Unit sales", "1,451,569", "1,381,416"), *cells("MB52", "Unit sales", "461,954", "425,756"))
quote("MB52", "1,452        989      5,432")
quote("MB52", "8,615      8,755     7,274")
quote("MB52", "6,495      6,029     4,674")
vintage(["MB52"], 2012, 8615.0, 114297.0, 6495.0, G12, "FY12 revenue by division (Annual Report 2012)", stock("Annual Report 2012"), R12, 1.45,
        cells("MB52", "Cash and cash equivalents", "10,996", "9,576")[0] / 1000, 2.20, "the FY2012 dividend proposed to the annual meeting (Annual Report 2012)")

# ── one-off tests: reported EBIT against the company's EBIT from ongoing business (before tax), and the profit for the shareholders ──
TESTS = {}
for y, ebit, going, eps, sh in (("2009", -1513.0, -800.0, -2.63, 1003.8), ("2010", 7274.0, 7212.0, 4.28, 1050.8), ("2011", 8755.0, 8977.0, 5.32, 1066.0),
                                ("2012", 8600.0, 8100.0, 5.71, 1066.8)):
    s, n = ebit - going, round(eps * sh)
    TESTS[y] = {"special_items_m": {"EBIT less EBIT from ongoing business": s}, "net_income_m": n, "special_items_total_m": s,
                "share_before_tax": round(n / (n - s), 3) if n > 0 else None, "share_with_full_tax_relief": round(n / (n - s * (1 - 0.29825)), 3) if n > 0 else None,
                "distorted": n - s < 0 if n < 0 else not 0.5 <= n / (n - s) <= 2}
assert [y for y, t in TESTS.items() if t["distorted"]] == ["2009"]

# ── outlooks: words and EBIT bounds, no revenue figure and no earnings per share ──
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": re.sub(r" \((Form 6-K|English summary|Dutch text)\)", "", SOURCES[sid]["title"]),
                                 "words": quote(sid, words), **k}
GUIDES = [
    G(2010, "MB30", "Daimler expects to post Group EBIT of more than €2.3 billion from its ongoing business"),
    G(2010, "MB33", "Group revenues amount to 21.2 billion €, while Group Earnings before Interest and Taxes (EBIT) including special reporting items amount to 1.2 "
                    "(2009: -1.4) billion €", preliminary="Q1 2010"),
    G(2010, "MB34", "We expect the Daimler Group to achieve EBIT from the ongoing business of more than €4 billion in 2010"),
    G(2010, "MB35", "Group revenues amount to 25.1 (2009:19.6) billion €, while Group Earnings before Interest and Taxes (EBIT) including special reporting items "
                    "amount to 2.1 (2009: -1.0) billion €", preliminary="Q2 2010"),
    G(2010, "MB36", "EBIT from the ongoing business of €6 billion is targeted"),
    G(2010, "MB37", "EBIT from its ongoing business of more than €7.0 billion"),
    G(2011, "MB39", "Group EBIT in 2011 expected to be significantly above prior-year figure"),
    G(2011, "MB41", "EBIT from ongoing business expected to be significantly higher than in 2010"),
    G(2011, "MB42", "Group EBIT from ongoing business will very significantly exceed the level of 2010"),
    G(2011, "MB43", "Group EBIT from ongoing business expected to very significantly exceed the level of 2010"),
    G(2012, "MB45", "Daimler aims to post EBIT from the ongoing business in the magnitude of the prior year"),
    G(2012, "MB48", "We are on schedule to meet our targets for this year as well as our medium-term targets."),
    G(2012, "MB49", "Daimler aims to achieve Group EBIT from the ongoing business in 2012 that is in the magnitude of the prior year"),
    G(2012, "MB50", "EBIT from the ongoing business of approximately €8 billion in 2012"),
    G(2013, "MB51", "Daimler currently assumes that Group EBIT from the ongoing business in 2013 will reach the magnitude of the prior year"),
    G(2013, "MB60", "Group EBIT from the ongoing business in 2013 expected to be below the magnitude of the prior year"),
    G(2013, "MB59", "Group EBIT from the ongoing business in full year 2013 is expected to be below the previous year’s level"),
    G(2013, "MB57", "EBIT from the ongoing business of around €7.5 billion for full-year 2013"),
]

# ── the theme that goes live on 2012-10-30, read on the company's own words ──
assert not re.search(r"(?i)\bcloud\b|cloud computing", text("MB46") + text("MB52"))
READINGS = [{"theme": "CLOUD", "published": PUB[s], "source": s, "text": f"{SOURCES[s]['title'].replace('Daimler ', 'the ')} does not name cloud computing"}
            for s in ("MB46", "MB52")]

# ── prices: the 20-F and the annual reports print each year's highest and lowest close ──
PX = {}
for y, sid, hi, lo in (("2009", "MB32", "37.65", "17.44"), ("2010", "MB40", "54.87", "30.35"), ("2011", "MB46", "58.46", "29.16"), ("2012", "MB52", "48.45", "33.40")):
    cl = [c for d, c in CLOSES.items() if d[:4] == y]
    assert abs(float(hi) - max(cl)) < 0.006 and abs(float(lo) - min(cl)) < 0.006, (y, max(cl), min(cl))
    PX[y] = {"high": float(hi), "low": float(lo), "source": sid}
quote("MB32", "2009 | 37.65 | 17.44")
for sid, w in (("MB40", "54.87          37.65"), ("MB40", "30.35          17.44"), ("MB46", "58.46         54.87"), ("MB46", "29.16        30.35"),
               ("MB52", "48.45         58.46"), ("MB52", "33.40         29.16")):
    quote(sid, w)

# ── append and write ──
F["sources"].update(SOURCES)
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["one_off_tests"].update(TESTS)
F["price_basis"]["yearly_close_high_low"].update(PX)
F["price_basis"]["sources"] += [x["source"] for x in PX.values()]
F["theme_readings"] = READINGS
OUTF = {}
for k, v in F.items():
    OUTF[k] = v
    if k == "_doc_2008_2009":
        OUTF["_doc_2010_2013"] = ("2010-2013, appended by retro/generators/mbg/gen_mbg_2010.py from the last Forms 20-F and 6-K and, from July 2010, the releases, fact sheets "
                                  "and reports on the company's own sites (retro/README.md, 'MBG 2010-2013'). Method r2. Do not edit by hand.")
out = json.dumps(OUTF, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
with open(os.path.join(D, "checklist_mbg_2010.json"), "w", encoding="utf-8") as fh:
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
