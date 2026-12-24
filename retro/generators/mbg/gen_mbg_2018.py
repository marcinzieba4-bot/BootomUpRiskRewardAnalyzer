#!/usr/bin/env python3
"""
Append 2018-2021 to retro/facts/MBG.json (Daimler AG, Xetra: DAI) from the company's own documents.

    python3 -I retro/generators/mbg/gen_mbg_2018.py DIR [--check]
    python3 -I retro/generators/mbg/gen_mbg_2018.py --urls     # the addresses of the documents, one per line

DIR/co holds the files of fetch_mbg_2018.py (never committed). Every earlier fact must be unchanged (its digest is asserted). Every figure is asserted
in its own document, every rate is computed, every quotation is checked, and DIR/checklist_mbg_2018.json is written for retro/tools/verbatim.py.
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
from fetch_mbg_2018 import CO  # noqa: E402

EARLIER = "90d17c1b0db7be807836d987126a2d830986f56980078d8ffc03df5b5f028f30"          # sha256 of the 2008-2017 facts
Q = "%s unit sales, revenue, EBIT, earnings per share and shares, with the year-ago quarter"
R_ = "%s results: the outlook in words"
I_ = "%s revenue growth without exchange rates; the outlook in words; the dates of the next reports"
WEB = {   # id: title, supports
    "MB113": ("Daimler release of the 2017 results", "2017 earnings per share, dividend; the 2018 outlook"),
    "MB114": ("Daimler Fact Sheet Q4 and full year 2017", (Q % "Q4 2017") + "; the year 2017"),
    "MB115": ("Daimler Fact Sheet Q4 and full year 2017, reflecting IFRS 15 and 9", "2017 and its fourth quarter restated for new accounting standards"),
    "MB116": ("Daimler Annual Report 2017", "the company's words on its markets; share prices"),
    "MB117": ("Daimler release of the Q1 2018 results", R_ % "Q1 2018"),
    "MB118": ("Daimler Fact Sheet Q1 2018", Q % "Q1 2018"),
    "MB119": ("Daimler Interim Report Q1 2018", I_ % "Q1 2018"),
    "MB120": ("Daimler ad hoc release of 2018-05-16", "a settlement of the Toll Collect litigation (text)"),
    "MB121": ("Daimler ad hoc release of 2018-06-20", "the 2018 outlook lowered, in words"),
    "MB122": ("Daimler Fact Sheet Q2 2018", Q % "Q2 2018"),
    "MB123": ("Daimler Interim Report Q2 2018", I_ % "Q2 2018"),
    "MB124": ("Daimler ad hoc release of 2018-10-19", "preliminary Q3 2018 EBIT; the 2018 outlook lowered, in words"),
    "MB125": ("Daimler release of the Q3 2018 results", R_ % "Q3 2018"),
    "MB126": ("Daimler Fact Sheet Q3 2018", Q % "Q3 2018"),
    "MB127": ("Daimler Interim Report Q3 2018", I_ % "Q3 2018"),
    "MB128": ("Daimler release of the 2018 results", "2018 earnings per share, dividend; the 2019 outlook"),
    "MB129": ("Daimler Fact Sheet Q4 and full year 2018", (Q % "Q4 2018") + "; the year 2018 and its disclosed items"),
    "MB130": ("Daimler Annual Report 2018", "the company's words on its markets; share prices"),
    "MB132": ("Daimler Fact Sheet Q1 2019", Q % "Q1 2019"),
    "MB133": ("Daimler Interim Report Q1 2019", I_ % "Q1 2019"),
    "MB134": ("Daimler ad hoc release of 2019-06-23", "the 2019 outlook lowered, in words"),
    "MB135": ("Daimler ad hoc release of 2019-07-12", "preliminary Q2 2019 EBIT; the 2019 outlook lowered, in words"),
    "MB136": ("Daimler release of the Q2 2019 results", R_ % "Q2 2019"),
    "MB137": ("Daimler Fact Sheet Q2 2019", Q % "Q2 2019"),
    "MB138": ("Daimler Interim Report Q2 2019", I_ % "Q2 2019"),
    "MB139": ("Daimler ad hoc release of 2019-09-24", "a fine notice of the Stuttgart prosecutor (text)"),
    "MB141": ("Daimler Fact Sheet Q3 2019", Q % "Q3 2019"),
    "MB142": ("Daimler Interim Report Q3 2019", I_ % "Q3 2019"),
    "MB144": ("Daimler ad hoc release of 2020-01-22", "preliminary 2019 EBIT (text)"),
    "MB145": ("Daimler release of the 2019 results", "2019 dividend; the 2020 outlook"),
    "MB146": ("Daimler Fact Sheet Q4 and full year 2019", (Q % "Q4 2019") + "; the year 2019 and its disclosed items"),
    "MB147": ("Daimler Annual Report 2019", "the company's words on its markets; share prices"),
    "MB148": ("Daimler ad hoc release of 2020-03-17", "production suspended in the pandemic (text)"),
    "MB149": ("Daimler ad hoc release of 2020-04-23", "preliminary Q1 2020 EBIT; the 2020 outlook in words"),
    "MB150": ("Daimler release of the Q1 2020 results", R_ % "Q1 2020"),
    "MB151": ("Daimler Fact Sheet Q1 2020", Q % "Q1 2020"),
    "MB152": ("Daimler Interim Report Q1 2020", I_ % "Q1 2020"),
    "MB153": ("Daimler ad hoc release of 2020-07-16", "preliminary Q2 2020 EBIT (text)"),
    "MB154": ("Daimler release of the Q2 2020 results", "Q2 2020 results"),
    "MB155": ("Daimler Fact Sheet Q2 2020", Q % "Q2 2020"),
    "MB156": ("Daimler Interim Report Q2 2020", I_ % "Q2 2020"),
    "MB157": ("Daimler ad hoc release of 2020-08-13", "settlements in the United States on diesel emissions (text)"),
    "MB158": ("Daimler ad hoc release of 2020-10-15", "preliminary Q3 2020 EBIT (text)"),
    "MB159": ("Daimler release of the Q3 2020 results", R_ % "Q3 2020"),
    "MB160": ("Daimler Fact Sheet Q3 2020", Q % "Q3 2020"),
    "MB161": ("Daimler Interim Report Q3 2020", I_ % "Q3 2020"),
    "MB162": ("Daimler ad hoc release of 2021-01-28", "preliminary 2020 EBIT (text)"),
    "MB163": ("Daimler ad hoc release of 2021-02-03", "a plan to spin off the truck and bus business (text)"),
    "MB164": ("Daimler release of the 2020 results", "2020 earnings per share, dividend; the 2021 outlook"),
    "MB165": ("Daimler Fact Sheet Q4 and full year 2020", (Q % "Q4 2020") + "; the year 2020"),
    "MB166": ("Daimler Annual Report 2020", "the company's words on its markets and on electric vehicles; share prices"),
    "MB167": ("Daimler ad hoc release of 2021-04-16", "preliminary Q1 2021 EBIT (text)"),
    "MB168": ("Daimler release of the Q1 2021 results", R_ % "Q1 2021"),
    "MB169": ("Daimler Fact Sheet Q1 2021", Q % "Q1 2021"),
    "MB170": ("Daimler Interim Report Q1 2021", I_ % "Q1 2021"),
    "MB171": ("Daimler ad hoc release of 2021-07-15", "preliminary Q2 2021 EBIT (text)"),
    "MB172": ("Daimler release of the Q2 2021 results", R_ % "Q2 2021"),
    "MB173": ("Daimler Fact Sheet Q2 2021", Q % "Q2 2021"),
    "MB174": ("Daimler Interim Report Q2 2021", I_ % "Q2 2021"),
    "MB175": ("Daimler release on the shareholders' meeting of 2021-10-01 (Dutch text)", "the shareholders' decision on the truck spin-off (text)"),
    "MB176": ("Daimler release of the Q3 2021 results", R_ % "Q3 2021"),
    "MB177": ("Daimler Fact Sheet Q3 2021", (Q % "Q3 2021") + "; the share of discontinued operations"),
    "MB178": ("Daimler Interim Report Q3 2021", "the currency effect on Q3 2021 revenue; the spin-off"),
    "MB179": ("Daimler table of the Q4 and full-year 2017 figures", "2017 and its fourth quarter, the results-day table"),
    "MB180": ("Daimler table of the Q3 2021 figures", "Q3 2021 and the share of discontinued activities, the results-day table"),
    "MB181": ("Daimler release of 2021-07-30", "the terms of the truck spin-off"),
    "MB182": ("Daimler page on the truck business's capital market day, 2021-11-11", "the intended day of the truck business's listing"),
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


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


def paths(sid):
    """The document's text, and for a report also the text without its page layout (two columns break sentences)."""
    p = [os.path.join(D, "co", f"{sid}.txt"), os.path.join(D, "co", f"{sid}.raw.txt")]
    return [x for x in p if os.path.exists(x)]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the document; record it for verbatim.py."""
    p = next((p for p in paths(sid) if one(s) in one(text(p))), None)
    assert p, (sid, s[:160])
    if s not in CHECKLIST.setdefault(p, []):
        CHECKLIST[p].append(s)
    return s


def num(t):
    t = t.strip().replace("−", "-")
    v = float(t.strip("()-").replace(",", ""))
    return -v if t[0] in "(-" else v


def cells(sid, label, first, second):
    """Assert a table row that starts with label and holds the two figures side by side, as printed; return them as numbers."""
    for l in text(paths(sid)[0]).splitlines():
        # an annual report's page has two columns, so its label need not open the line
        m = (re.search if sid in ("MB116", "MB130", "MB147", "MB166") else re.match)(rf"\s*(?:{label})(?![A-Za-z])[^\d(\-]*(.*)$", l)
        if m and re.search(rf"(?<![\d.,(]){re.escape(first)}[\s|]+{re.escape(second)}(?![\d,])", l[m.start():]):
            quote(sid, l.strip())
            return num(first), num(second)
    raise AssertionError((sid, label, first, second))


NO_DAY = ("MB116", "MB147")                                             # annual reports that print no day of publication
HOUR = {"MB120": "21:15", "MB121": "22:05", "MB124": "14:46", "MB134": "19:02", "MB135": "08:30", "MB139": "13:57", "MB144": "09:05", "MB148": "17:05",
        "MB149": "00:19", "MB153": "21:14", "MB157": "18:22", "MB158": "22:01", "MB162": "20:17", "MB163": "16:07", "MB167": "00:53", "MB171": "00:16"}
SOURCES = {}
after = lambda day: next(d for d in DAYS if d > day)
for sid, (day, u) in CO.items():
    pub, said = after(day), f"released {day}, no hour printed: it counts from the next Xetra trading day"
    if u.startswith("https://media."):
        said = f"released {day}, no hour of the release printed: it counts from the next Xetra trading day"
    if sid in NO_DAY:
        said = f"no day of publication printed; the hosted file was last changed on {day}: it counts from the next Xetra trading day"
    if sid in HOUR:
        d = dt.date.fromisoformat(day)
        quote(sid, f"{d.day}-{d:%B-%Y} / {HOUR[sid]} CET/CEST" if sid == "MB148" else f"{d.day:02d}-{d:%b-%Y} / {HOUR[sid]} CET/CEST")
        if HOUR[sid] < "17:30" and day in CLOSES:
            pub, said = day, f"released {day} {HOUR[sid]} Stuttgart time: public by that day's Xetra close"
        else:
            said = f"released {day} {HOUR[sid]} Stuttgart time, after the Xetra close: it counts from the next trading day"
    assert pub in CLOSES, (sid, pub)
    SOURCES[sid] = {"published": pub, "release_time": said, "title": WEB[sid][0],
                    "url": f"the company's own document; its address is under {sid} in retro/README.md, 'MBG'", "supports": WEB[sid][1], "hosted_at": u}
PUB = {s: v["published"] for s, v in SOURCES.items()}
IT_ = {"MB113": "01\nFebbraio\n2018", "MB117": "27\nAprile\n2018", "MB125": "25\nOttobre\n2018", "MB128": "06\nFebbraio\n2019", "MB136": "24\nLuglio\n2019",
       "MB145": "11\nFebbraio\n2020", "MB150": "29\nAprile\n2020", "MB154": "23\nLuglio\n2020", "MB159": "23\nOttobre\n2020", "MB164": "18\nFebbraio\n2021",
       "MB168": "23\nAprile\n2021", "MB172": "21\nLuglio\n2021", "MB175": "01\noktober\n2021", "MB176": "29\nOttobre\n2021", "MB181": "30\nLuglio\n2021",
       "MB182": "11 November 2021"}
for sid, words in IT_.items():
    quote(sid, words)
# the release days as the documents or the calendars of earlier reports print them
for sid, words in (("MB114", "February 1, 2018"), ("MB115", "March 26, 2018"), ("MB118", "April 27, 2018"), ("MB119", "April 27, 2018"), ("MB119", "July 26, 2018"),
                   ("MB122", "July 26, 2018"), ("MB123", "July 26, 2018"), ("MB123", "October 25, 2018"), ("MB126", "October 25, 2018"), ("MB127", "October 25, 2018"),
                   ("MB127", "February 6, 2019"), ("MB127", "February 15, 2019"), ("MB127", "April 26, 2019"), ("MB129", "February 6, 2019"), ("MB132", "April 26, 2019"),
                   ("MB133", "April 26, 2019"), ("MB133", "July 24, 2019"), ("MB137", "July 24, 2019"), ("MB138", "October 24, 2019"), ("MB138", "July 24, 2019"),
                   ("MB141", "October 24, 2019"), ("MB142", "October 24, 2019"), ("MB142", "February 11, 2020"), ("MB142", "April 29, 2020"), ("MB146", "February 11, 2020"),
                   ("MB151", "April 29, 2020"), ("MB152", "April 29, 2020"), ("MB152", "July 23, 2020"), ("MB155", "July 23, 2020"), ("MB156", "July 23, 2020"),
                   ("MB156", "October 23, 2020"), ("MB160", "October 23, 2020"), ("MB161", "October 23, 2020"), ("MB161", "(with Annual Report 2020)"),
                   ("MB161", "February 18, 2021"), ("MB161", "April 23, 2021"), ("MB161", "July 21, 2021"), ("MB165", "February 18, 2021"), ("MB169", "April 23, 2021"),
                   ("MB170", "April 23, 2021"), ("MB170", "July 21, 2021"), ("MB173", "July 21, 2021"), ("MB174", "21 July 2021"), ("MB174", "29 October 2021"),
                   ("MB177", "October 29, 2021")):
    quote(sid, words)
quote("MB111", "April 26, 2018")                                        # the calendar public on 2018-02-02 (the report came a day later)
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the 2008-2017 facts, unchanged ──
with open(OUT, encoding="utf-8") as fh:
    F = json.load(fh)
mine = lambda s: int(s[2:]) >= 113
F.pop("_doc_2018_2021", None)
F["sources"] = {k: v for k, v in F["sources"].items() if not mine(k)}
for k in ("history_vintages", "prints", "guides", "theme_readings", "distributions"):
    F[k] = [x for x in F[k] if x["published"] < "2018-01-01"]
F["one_off_tests"] = {k: v for k, v in F["one_off_tests"].items() if k < "2017"}
F["price_basis"]["yearly_close_high_low"] = {k: v for k, v in F["price_basis"]["yearly_close_high_low"].items() if k < "2017"}
F["price_basis"]["sources"] = [s for s in F["price_basis"]["sources"] if not mine(s)]
digest = hashlib.sha256(json.dumps(F, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
assert digest == EARLIER, ("an earlier fact differs", digest)

# ── quarterly prints ──
PRINTS = []
CARS, CV = ("Mercedes-Benz Cars", "Daimler Trucks"), ("Mercedes-Benz Cars & Vans", "Daimler Trucks & Buses")


def sheet(sid, q, year, r, nxt, growth=None, words=None, wsid=None, note=None):
    """One quarter of a fact sheet: this year's figure beside the year-ago one, as printed. growth: the company's own adjusted revenue growth
    (None: the quarter's is not stated, reported growth stands). From 2020 the return on sales is that of Mercedes-Benz Cars & Vans, the division
    that took over the cars; unit sales of cars and of trucks are still printed on their own lines."""
    c = lambda label, k: cells(sid, label, *r[k])
    cd, td = CV if year >= 2020 else CARS
    rev, ebit, crev, cebit, tebit = c(r"Revenue\*?", "rev"), c(r"EBIT\*?", "ebit"), c(cd, "crev"), c("EBIT", "cebit"), c("EBIT", "tebit")
    cars, trucks, eps, sh = c("Mercedes-Benz Cars", "cars"), c("Daimler Trucks", "trucks"), c("basic", "eps"), c("basic", "sh")[0]
    if "off" in r:                                                      # the share of discontinued operations leaves the quarter's EPS
        off = c("thereof discontinued operations", "off")
        eps = tuple(round(a - b, 2) for a, b in zip(eps, off))
    rep = pct(*rev)
    m, g = [[e / x * 100 for e, x in zip(*y)] for y in ((cebit, crev), (ebit, rev))]
    raw = {"revenue_m": list(rev), "ebit_m": list(ebit), "cars_revenue_m": list(crev), "cars_ebit_m": list(cebit), "trucks_revenue_m": [None, None],
           "trucks_ebit_m": list(tebit), "cars_units": list(cars), "trucks_units": list(trucks), "adjusted_growth": growth}
    if words:
        quote(wsid, words)
    if growth is not None:
        assert abs(growth - rep) <= 5.6, (q, year, growth, rep)
    m0 = lambda x: f"€{x:,.0f}M".replace("€-", "-€")
    p = {"quarter": f"Q{q} {year}", "fy": year, "q": q, "published": PUB[sid], "source": sid, "release": f"published {PUB[sid]}",
         "release_time": SOURCES[sid]["release_time"], "raw": raw, "revenue_b": round(rev[0] / 1000, 3), "revenue_pct": rep,
         "cars_pct": pct(*cars), "trucks_pct": pct(*trucks), "cars_ros": round(m[0], 2), "cars_ros_bp": round((m[0] - m[1]) * 100, 1),
         "ebit_margin": round(g[0], 2), "ebit_margin_bp": round((g[0] - g[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "shares_m": sh, "shares_basis": "weighted average of the quarter (basic)", "lc_pct": float(growth) if growth is not None else rep,
         "lc_note": (f"revenue {rep:+.1f}% as reported, {growth:+g}% on the company's own adjusted basis ('{words}')" if growth is not None else
                     f"revenue {rep:+.1f}% as reported: {note or 'the reports state the currency effect for the year only'}"),
         "divisions_note": f"EBIT {cd} {m0(cebit[0])} ({m0(cebit[1])} a year earlier), {td} {m0(tebit[0])} ({m0(tebit[1])}), Group {m0(ebit[0])} ({m0(ebit[1])})",
         "next_print": nxt}
    if year >= 2020:
        p["ros_name"] = "Cars & Vans"
    PRINTS.append(p)


S0 = "1,069.8"
R = lambda rev, ebit, crev, cebit, tebit, cars, trucks, eps, sh=(S0, S0), **k: dict(rev=rev, ebit=ebit, crev=crev, cebit=cebit, tebit=tebit, cars=cars, trucks=trucks, eps=eps, sh=sh, **k)
INC, DEC = "Adjusted for the effects of currency translation, increase in revenue of %d%%.", "Adjusted for the effects of currency translation, decrease in revenue of %d%%."
sheet("MB114", 4, 2017, R(("43,589", "41,001"), ("3,470", "3,459"), ("24,952", "23,931"), ("2,422", "2,561"), ("555", "347"), ("613,026", "589,119"), ("133,711", "104,019"),
      ("2.99", "2.01")), "Q1 2018 print (April 26, 2018)")
for lab, a, b in (("Revenue, in millions of EUR", "43,589", "41,001"), ("EBIT, in millions of EUR", "3,470", "3,459"), (r"Earnings per share \(EPS\), in EUR", "2.99", "2.01"),
                  ("Mercedes-Benz Cars", "2,422", "2,561"), ("Mercedes-Benz Cars", "24,952", "23,931"), ("Mercedes-Benz Cars", "613,026", "589,119"),
                  ("Daimler Trucks", "133,711", "104,019")):
    cells("MB179", lab, a, b)                                          # the table made for the results day prints the same figures
# the fact sheet of 2018-03-26 restates the quarter for IFRS 15 and 9 (the year before is not restated) and replaces the first print from its own day
sheet("MB115", 4, 2017, R(("43,613", "41,001"), ("3,421", "3,459"), ("24,905", "23,931"), ("2,375", "2,561"), ("559", "347"), ("613,026", "589,119"), ("133,711", "104,019"),
      ("2.93", "2.01")), "Q1 2018 print (April 26, 2018)")
sheet("MB118", 1, 2018, R(("39,785", "38,582"), ("3,335", "3,771"), ("22,998", "22,521"), ("2,060", "1,998"), ("647", "662"), ("594,299", "568,070"), ("113,846", "94,007"),
      ("2.12", "2.39")), "Q2 2018 print (July 26, 2018)", 8, INC % 8, "MB119")
sheet("MB122", 2, 2018, R(("40,756", "41,214"), ("2,640", "3,747"), ("22,575", "23,570"), ("1,901", "2,365"), ("546", "548"), ("590,690", "595,178"), ("123,910", "116,429"),
      ("1.61", "2.28")), "Q3 2018 print (October 25, 2018)", 2, INC % 2, "MB123")
sheet("MB126", 3, 2018, R(("40,211", "40,745"), ("2,488", "3,409"), ("21,672", "23,355"), ("1,372", "2,105"), ("850", "614"), ("559,539", "597,253"), ("136,055", "126,558"),
      ("1.58", "2.01")), "Q4 2018 print (February 6, 2019)", 0, "Adjusted for the effects of currency translation 0%.", "MB127")
sheet("MB129", 4, 2018, R(("46,610", "43,613"), ("2,669", "3,421"), ("25,858", "24,905"), ("1,883", "2,375"), ("710", "559"), ("638,263", "613,026"), ("143,524", "133,711"),
      ("1.46", "2.93")), "Q1 2019 print (April 26, 2019)")
S7 = "1,069.7"
sheet("MB132", 1, 2019, R(("39,698", "39,785"), ("2,802", "3,335"), ("21,200", "22,998"), ("1,298", "2,060"), ("582", "647"), ("555,312", "594,299"), ("115,920", "113,846"),
      ("1.96", "2.12"), (S7, S0)), "Q2 2019 print (July 24, 2019)", -1, DEC % 1, "MB133")
sheet("MB137", 2, 2019, R(("42,650", "40,756"), ("-1,555", "2,640"), ("22,293", "22,575"), ("-672", "1,901"), ("725", "546"), ("575,639", "590,690"), ("126,474", "123,910"),
      ("-1.24", "1.61"), (S7, S0)), "Q3 2019 print (October 24, 2019)", 3, INC % 3, "MB138")
sheet("MB141", 3, 2019, R(("43,270", "40,211"), ("2,694", "2,488"), ("23,525", "21,672"), ("1,423", "1,372"), ("774", "850"), ("604,655", "559,539"), ("125,382", "136,055"),
      ("1.61", "1.58")), "Q4 2019 print (February 11, 2020)", 7, INC % 7, "MB142")
sheet("MB146", 4, 2019, R(("47,127", "46,610"), ("388", "2,669"), ("26,859", "25,858"), ("1,310", "1,883"), ("382", "710"), ("649,826", "638,263"), ("120,745", "143,524"),
      ("-0.10", "1.46"), (S7, S0)), "Q1 2020 print (April 29, 2020)")
sheet("MB151", 1, 2020, R(("37,223", "39,698"), ("617", "2,798"), ("23,196", "24,063"), ("510", "1,143"), ("247", "553"), ("470,581", "555,312"), ("92,468", "115,920"),
      ("0.09", "1.96"), (S0, S7)), "Q2 2020 print (July 23, 2020)", -7, DEC % 7, "MB152")
sheet("MB155", 2, 2020, R(("30,184", "42,650"), ("-1,682", "-1,558"), ("18,949", "25,418"), ("-1,125", "-2,784"), ("-756", "834"), ("408,924", "575,639"), ("57,945", "126,474"),
      ("-1.87", "-1.24"), (S0, S7)), "Q3 2020 print (October 23, 2020)", -29, DEC % 29, "MB156")
sheet("MB160", 3, 2020, R(("40,281", "43,270"), ("3,070", "2,690"), ("25,818", "26,562"), ("2,118", "1,470"), ("541", "838"), ("566,581", "604,655"), ("94,141", "125,382"),
      ("1.92", "1.61"), ("1,069.9", S7)), "Q4 2020 print (February 18, 2021)", -5, DEC % 5, "MB161")
sheet("MB165", 4, 2020, R(("46,621", "47,127"), ("4,598", "383"), ("30,613", "30,854"), ("3,669", "62"), ("493", "447"), ("641,146", "649,826"), ("113,795", "120,745"),
      ("3.26", "-0.10")), "Q1 2021 print (April 23, 2021)")
sheet("MB169", 1, 2021, R(("41,017", "37,223"), ("5,748", "617"), ("26,886", "23,196"), ("4,078", "510"), ("1,041", "247"), ("538,869", "470,581"), ("97,585", "92,468"),
      ("4.01", "0.09")), "Q2 2021 print (July 21, 2021)", 15, INC % 15, "MB170")
sheet("MB173", 2, 2021, R(("43,482", "30,184"), ("5,185", "-1,682"), ("28,152", "18,949"), ("3,438", "-1,125"), ("819", "-756"), ("521,190", "408,924"), ("112,139", "57,945"),
      ("3.36", "-1.87")), "Q3 2021 print (October 29, 2021)", 49, INC % 49, "MB174")
sheet("MB177", 3, 2021, R(("40,083", "40,281"), ("3,579", "3,070"), ("25,603", "25,818"), ("2,004", "2,118"), ("482", "541"), ("383,450", "566,581"), ("101,715", "94,141"),
      ("2.31", "1.91"), off=("0.50", "0.32")), "Q4 2021 print (early 2022)", None, "No currency-translation effects in the revenue of the third quarter of 2021.", "MB178",
      note="'No currency-translation effects in the revenue of the third quarter of 2021.'")
# the interim reports made on or before the results day print the same revenue, EBIT and earnings per share as the fact sheets
for sid, rev, ebit, eps in (("MB119", "39,785", "3,335", "2.12"), ("MB123", "40,756", "2,640", "1.61"), ("MB127", "40,211", "2,488", "1.58"), ("MB133", "39,698", "2,802", "1.96"),
                            ("MB138", "42,650", "-1,555", "-1.24"), ("MB142", "43,270", "2,694", "1.61"), ("MB152", "37,223", "617", "0.09"), ("MB156", "30,184", "-1,682", "-1.87"),
                            ("MB161", "40,281", "3,070", "1.92"), ("MB170", "41,017", "5,748", "4.01"), ("MB174", "43,482", "5,185", "3.36"), ("MB178", "40,083", "3,579", "2.31")):
    p = next(p for p in PRINTS if p["source"] == {"MB119": "MB118", "MB123": "MB122", "MB127": "MB126", "MB133": "MB132", "MB138": "MB137", "MB142": "MB141", "MB152": "MB151",
                                                  "MB156": "MB155", "MB161": "MB160", "MB170": "MB169", "MB174": "MB173", "MB178": "MB177"}[sid])
    assert (p["raw"]["revenue_m"][0], p["raw"]["ebit_m"][0]) == (num(rev), num(ebit)) and (sid == "MB178" or p["eps_q"] == num(eps)), sid
    for w in (rev, ebit, eps):
        quote(sid, w)
assert [p["eps_q"] for p in PRINTS][-1] == 1.81 and PRINTS[-1]["eps_q_prior"] == 1.59
for lab, a, b in (("Revenue, in millions of €", "40,083", "40,281"), ("EBIT, in millions of €", "3,579", "3,070"), (r"Earnings per share \(EPS\), in €", "2.31", "1.91"),
                  ("thereof from discontinued activities", "0.50", "0.32")):
    cells("MB180", lab, a, b)

# ── annual vintages: each results release or fact sheet and each annual report ──
N17 = ("Mercedes-Benz Cars", "Daimler Trucks", "Mercedes-Benz Vans", "Daimler Buses", "Daimler Financial Services")
N19 = N17[:4] + ("Daimler Mobility",)
N20 = CV + ("Daimler Mobility",)


def groups(sid, names, rows):
    v = [cells(sid, n, a, b) for n, (a, b) in zip(names, rows)]
    return [[n, round(a / 1000, 3), pct(a, b)] for n, (a, b) in zip(names, v)]


G17 = groups("MB114", N17, (("94,695", "89,284"), ("35,707", "33,187"), ("13,164", "12,835"), ("4,351", "4,176"), ("23,775", "20,660")))
G17R = groups("MB115", N17, (("94,351", "89,284"), ("35,755", "33,187"), ("13,161", "12,835"), ("4,524", "4,176"), ("23,776", "20,660")))
G18 = groups("MB129", N17, (("93,103", "94,351"), ("38,273", "35,755"), ("13,626", "13,161"), ("4,529", "4,524"), ("26,269", "24,530")))
G19 = groups("MB146", N19, (("93,877", "93,103"), ("40,235", "38,273"), ("14,801", "13,626"), ("4,733", "4,529"), ("28,646", "26,269")))
G20 = groups("MB165", N20, (("98,576", "106,897"), ("34,671", "44,429"), ("27,699", "28,646")))
B16 = F["history_vintages"][-1]
EPS, REV, SH = dict(B16["eps_as_reported"]), dict(B16["revenue_eur_b"]), dict(B16["shares_m"])
EXCL = dict(B16["excluded_years"])
Y = {}
for key, sid, rev, ebit, net, att, eps, sh, fcf, cash, cars, trucks in (
        ("2017", "MB114", ("164,330", "153,261"), ("14,682", "12,902"), ("10,864", "8,784"), ("10,525", "8,526"), ("9.84", "7.97"), (S0, S0), ("2,005", "3,874"),
         ("12,072", "10,981"), ("2,373,527", "2,197,956"), ("470,705", "415,108")),
        ("2017R", "MB115", ("164,154", "153,261"), ("14,348", "12,902"), ("10,617", "8,784"), ("10,278", "8,526"), ("9.61", "7.97"), (S0, S0), ("2,005", "3,874"),
         ("12,072", "10,981"), ("2,373,527", "2,197,956"), ("470,705", "415,108")),
        ("2018", "MB129", ("167,362", "164,154"), ("11,132", "14,348"), ("7,582", "10,617"), ("7,249", "10,278"), ("6.78", "9.61"), (S0, S0), ("2,898", "2,005"),
         ("15,853", "12,072"), ("2,382,791", "2,373,527"), ("517,335", "470,705")),
        ("2019", "MB146", ("172,745", "167,362"), ("4,329", "11,132"), ("2,709", "7,582"), ("2,377", "7,249"), ("2.22", "6.78"), (S0, S0), ("1,368", "2,898"),
         ("18,883", "15,853"), ("2,385,432", "2,382,791"), ("488,521", "517,335")),
        ("2020", "MB165", ("154,309", "172,745"), ("6,603", "4,313"), ("4,009", "2,709"), ("3,627", "2,377"), ("3.39", "2.22"), (S0, S0), ("8,259", "1,368"),
         ("23,048", "18,883"), ("2,087,232", "2,385,432"), ("358,349", "488,521"))):
    c = lambda label, p: cells(sid, label, *p)
    Y[key] = dict(rev=c(r"Revenue\*?", rev), ebit=c(r"EBIT\*?", ebit), net=c(r"Net profit \(loss\), Group\*?", net), att=c(r"Profit \(loss\) attributable to", att),
                  eps=c("basic", eps), sh=c("basic", sh), fcf=c("Free cash flow(?: industrial business)?", fcf)[0] / 1000, cash=c("Cash and cash equivalents", cash)[0] / 1000,
                  units=(*c("Mercedes-Benz Cars", cars), *c("Daimler Trucks", trucks)))
assert REV["2016"] == Y["2017"]["rev"][1] / 1000 and EPS["2016"] == Y["2017"]["eps"][1]

# ── one-off tests: the special items the company lists (before tax) and the profit for the shareholders ──
TESTS = {}
quote("MB128", "net profit was boosted by €1 billion due to the one-time effect of the US tax reform")
ITEMS17 = {"remeasurement of the investment in THERE Holding": 183.0,
           "voluntary service activities and a vehicle recall": -425.0, "sale of real estate at Kawasaki": 267.0, "fixed cost optimization (trucks)": -172.0,
           "impairment reversal, BAIC Motor": 240.0}


def item(sid, label, *figures):
    """Assert the row of a disclosed item that ends with the printed figures."""
    for l in text(paths(sid)[0]).splitlines():
        if re.search(label, l) and re.search(r"\s+".join(map(re.escape, figures)) + r"\s*$", l):
            quote(sid, l.strip())
            return
    raise AssertionError((sid, label, figures))


for sid, label, *figs in (("MB114", "now using the equity method", "183", "-"), ("MB114", "Expenses for voluntary service activities", "-425", "-"),
                          ("MB114", "Sale of real estate at the Kawasaki", "267", "-"), ("MB114", "Expenses related to fixed cost optimization", "-172", "-"),
                          ("MB114", "Impairment reversal of investment in BAIC", "240", "-"),
                          ("MB129", "Global Holdings plc", "111", "-"), ("MB129", "Settlement of the Toll Collect", "-418", "-"), ("MB129", "impairment of investment in BAIC", "-150", "240"),
                          ("MB146", "EBIT as reported", "4,329"), ("MB146", "as well as Takata", "5,448"), ("MB146", "Restructuring measures", "1,233"),
                          ("MB146", "M&A transactions", "-718"), ("MB146", "EBIT adjusted", "10,292")):
    item(sid, label, *figs)
quote("MB162", "€ 6,603 million")
quote("MB162", "€ 8,641 million")


def one_off(y, items, n, net_items=None):
    """items: before tax; net_items: after tax. The profit over what it is without them, on both readings of the tax."""
    s, t = sum(items.values()), sum((net_items or {}).values())
    a, b = n / (n - s - t), n / (n - s * (1 - 0.29825) - t)
    TESTS[y] = {"special_items_m": {**items, **(net_items or {})}, "net_income_m": n, "special_items_total_m": s + t, "share_before_tax": round(a, 3),
                "share_with_full_tax_relief": round(b, 3), "distorted": not 0.5 <= a <= 2}
    assert (0.5 <= a <= 2) == (0.5 <= b <= 2), y


one_off("2017", ITEMS17, Y["2017"]["att"][0], {"U.S. tax reform, net profit (after tax)": 1000.0})
one_off("2018", {"remeasurement of the investment in Aston Martin Lagonda": 111.0, "Toll Collect settlement": -418.0, "impairment, BAIC Motor": -150.0}, Y["2018"]["att"][0])
one_off("2019", {"legal proceedings (diesel) and Takata airbags": -5448.0, "restructuring measures": -1233.0, "M&A transactions": 718.0}, Y["2019"]["att"][0])
one_off("2020", {"EBIT less EBIT adjusted": 6603.0 - 8641.0}, Y["2020"]["att"][0])
assert [t["distorted"] for t in TESTS.values()] == [False, False, True, False] and 4329 + 5448 + 1233 - 718 == 10292
for sid in ("MB145", "MB146", "MB147", "MB164", "MB165", "MB166"):      # no earnings per share without the items
    assert not re.search(r"(?i)adjusted (?:basic )?earnings per share|earnings per share,? adjusted|adjusted net profit", one(text(paths(sid)[-1]))), sid
EXCL["2019"] = {"note": ("2019 leaves the history: the items the company lists (net -€5,963M before tax: diesel proceedings, Takata airbags, restructuring) take the €2.22 to under "
                         "half of what it is without them, and no earnings per share without them is published"), "source": "MB146"}

GLOBAL = "strongly affected by the cyclical situation of the global economy"
W16 = B16["why"]
W17 = "the Annual Report 2017 expects '" + quote("MB116", "a cyclical recovery of the truck market") + "' in the NAFTA region"
W = lambda y, sid: f"the Annual Report {y} calls the development of automotive markets '" + quote(sid, GLOBAL) + "'"
VINTAGES = []


def vintage(srcs, key, g, gbasis, why, ret, div, div_note):
    """The history in force from the latest of srcs."""
    v, y_ = Y[key], key[:4]
    y = int(y_)
    ys = [str(k) for k in range(y - 9, y + 1)]
    excl = {k: EXCL[k] for k in ys if k in EXCL}
    REV[y_], EPS[y_], SH[y_] = round(v["rev"][0] / 1000, 3), v["eps"][0], v["sh"][0]
    ebit, rev, net, u = v["ebit"][0], v["rev"][0], v["net"][0], v["units"]
    VINTAGES.append({
        "published": max(PUB[s] for s in srcs), "sources": srcs, "company": "Daimler AG", "exchange": "Xetra", "listed_symbol": "DAI", "fy_label": f"FY{yy(y)}",
        "business_line": "premium cars, trucks, vans, buses and vehicle finance", "eps_normalized": {k: EPS[k] for k in ys if k not in excl},
        "eps_as_reported": {k: EPS[k] for k in ys}, "excluded_years": excl, "revenue_eur_b": {k: REV[k] for k in ys}, "revenue_label": "revenue",
        "shares_m": {k: SH[k] for k in ys}, "margin_signal_name": "Group EBIT margin change",
        "prev_fy_ebit_margin": round(ebit / rev * 100, 2), "prev_fy_ebit_margin_note": f"FY{yy(y)} EBIT €{ebit:,.0f}M / revenue €{rev:,.0f}M",
        "prev_fy_revenue_growth": pct(REV[y_], REV[str(y - 1)]), "prev_fy_cars_pct": pct(u[0], u[1]), "prev_fy_trucks_pct": pct(u[2], u[3]),
        "tax_rate": round(1 - net / ebit, 4), "tax_note": f"FY{yy(y)}: 1 less net profit €{net:,.0f}M / EBIT €{ebit:,.0f}M (tax, interest)",
        "fcf_label": f"FY{yy(y)}", "fcf_b": round(v["fcf"], 3), "fcf_note": f"free cash flow of the industrial business, {y}", "cash_b": round(v["cash"], 3),
        "dividend_annual": div, "dividend_note": div_note, "cash_return_text": ret, "groups": g, "groups_basis": gbasis, "why": why, "history_sources": [],
        "pe_window_start": None, "normalization": "; ".join(["basic earnings per share from continuing operations: under IFRS"] + [x["note"] for x in excl.values()])})


fsb = lambda y: f"FY{yy(y)} revenue by division (fact sheet of the {y} results)"
quote("MB113", "€3.65 (prior year: €3.25)")
quote("MB113", "€9.84")
quote("MB128", "Dividend proposed of €3.25 (2017: €3.65) per share")
quote("MB128", "Earnings per share decreased to €6.78 (2017: €9.61)")
quote("MB145", "€0.90 per share (2018: €3.25)")
quote("MB164", "Dividend proposed of €1.35 per share (2019: €0.90)")
quote("MB164", "earnings per share to €3.39 (2019: €2.22)")
R17, N17_ = "a dividend raised from €3.25 for 2016", "the FY2017 dividend proposed on 2018-02-01"
vintage(["MB113", "MB114"], "2017", G17, fsb(2017), W16, R17, 3.65, N17_)
vintage(["MB113", "MB115"], "2017R", G17R, "FY17 revenue by division (fact sheet of 2018-03-26, new accounting standards)", W16, R17, 3.65, N17_)
vintage(["MB115", "MB116"], "2017R", G17R, "FY17 revenue by division (fact sheet of 2018-03-26, new accounting standards)", W17, R17, 3.65, N17_)
R18, N18 = "a dividend cut from €3.65 for 2017", "the FY2018 dividend proposed on 2019-02-06"
vintage(["MB128", "MB129"], "2018", G18, fsb(2018), W17, R18, 3.25, N18)
vintage(["MB129", "MB130"], "2018", G18, fsb(2018), W(2018, "MB130"), R18, 3.25, N18)
R19, N19_ = "a dividend cut from €3.25 for 2018", "the FY2019 dividend proposed on 2020-02-11"
vintage(["MB145", "MB146"], "2019", G19, fsb(2019), W(2018, "MB130"), R19, 0.90, N19_)
vintage(["MB146", "MB147"], "2019", G19, fsb(2019), W(2019, "MB147"), R19, 0.90, N19_)
vintage(["MB164", "MB165", "MB166"], "2020", G20, fsb(2020), W(2020, "MB166"), "a dividend raised from €0.90 for 2019", 1.35, "the FY2020 dividend proposed on 2021-02-18")
assert [(v["published"], v["fy_label"]) for v in VINTAGES] == [("2018-02-02", "FY17"), ("2018-03-27", "FY17"), ("2018-04-12", "FY17"), ("2019-02-07", "FY18"),
                                                               ("2019-02-18", "FY18"), ("2020-02-12", "FY19"), ("2020-03-12", "FY19"), ("2021-02-19", "FY20")]

# ── outlooks: words only, no revenue figure and no earnings per share ──
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": SOURCES[sid]["title"], "words": quote(sid, words), **k}
GUIDES = [
    G(2018, "MB113", "the company anticipates Group EBIT in the magnitude of the previous year in 2018"),
    G(2018, "MB117", "Slight growth in unit sales, revenue and Group EBIT anticipated for full-year 2018"),
    G(2018, "MB120", "a settlement could have a one-time negative EBIT effect in the magnitude of EUR0.6 billion", notice="legal matter"),
    G(2018, "MB121", "Daimler Group: slightly below the previous year's level"),
    G(2018, "MB123", "we now assume that Group EBIT in 2018 will be slightly lower than in the previous year"),
    G(2018, "MB124", "Daimler Group: significantly below the prior-year level"),
    G(2018, "MB124", "Group EBIT amounts to EUR2,488 million (Q3 2017: EUR3,409 million)", preliminary="Q3 2018"),
    G(2018, "MB125", "Slight increase in unit sales and revenue and significant decrease in Group EBIT expected for full-year 2018"),
    G(2019, "MB128", "Outlook for 2019: slight growth in unit sales, revenue and EBIT expected"),
    G(2019, "MB133", "we assume that Group EBIT in 2019 will be slightly higher than in the previous year"),
    G(2019, "MB134", "Outlook for Group EBIT in 2019 now expected to be in the magnitude of the previous year"),
    G(2019, "MB135", "Outlook for Group EBIT now expected to be significantly below prior year level (previously in the same magnitude)"),
    G(2019, "MB135", "Group EBIT sums up to EUR minus 1.6 billion (Q2 2018: EUR 2.6 billion)", preliminary="Q2 2019"),
    G(2019, "MB136", "Daimler expects Group EBIT in 2019 to be significantly below the prior-year level"),
    G(2019, "MB139", "Negligent violation of supervisory duties results in fine in the amount of EUR 870 million", notice="legal matter"),
    G(2019, "MB142", "we assume that Group EBIT in 2019 will be significantly lower than in the previous year"),
    G(2019, "MB144", "Daimler AG has achieved a preliminary Group EBIT of EUR 5.6 billion (financial year 2018: EUR 11.1 billion). Not included therein are anticipated additional expenses",
      preliminary="full-year 2019"),
    G(2020, "MB145", "Daimler assumes that Group EBIT in 2020 will be significantly above the level of 2019, which was negatively impacted by various material adjustments"),
    G(2020, "MB148", "the economic effects on Daimler cannot be adequately determined or reliably quantified at this time", notice="pandemic"),
    G(2020, "MB149", "we expect the group EBIT for the financial year 2020 to be below the prior year"),
    G(2020, "MB149", "Daimler Group EBIT: 617mn EUR (Q1-19: 2,798mn EUR)", preliminary="Q1 2020"),
    G(2020, "MB150", "Daimler expects Group revenue and Group EBIT for the financial year 2020 to be below the prior year"),
    G(2020, "MB153", "Daimler Group EBIT: minus €1,682 million", preliminary="Q2 2020"),
    G(2020, "MB156", "we expect both Group EBIT and the free cash flow of the industrial business to be positive in 2020, but lower than in the previous year"),
    G(2020, "MB157", "For the settlements with the U.S. authorities, Daimler expects costs of approx. USD 1.5 billion (approx. EUR 1.27 billion)", notice="legal matter"),
    G(2020, "MB158", "Daimler Group EBIT: € 3,071 million", preliminary="Q3 2020"),
    G(2020, "MB159", "Daimler anticipates Group EBIT in 2020 at the level of the prior year"),
    G(2020, "MB162", "Daimler Group EBIT: € 6,603 million", preliminary="full-year 2020"),
    G(2020, "MB163", "today decided to evaluate a spin-off of its Truck and Bus business and begin preparations for a separate listing of Daimler Truck", notice="structure"),
    G(2021, "MB163", "today decided to evaluate a spin-off of its Truck and Bus business and begin preparations for a separate listing of Daimler Truck", notice="structure"),
    G(2021, "MB164", "Daimler anticipates Group sales, revenues and EBIT in 2021 to be significantly above the prior-year’s level"),
    G(2021, "MB167", "Daimler Group EBIT: €5,748 million", preliminary="Q1 2021"),
    G(2021, "MB170", "We assume that Group EBIT will be significantly above the level of 2020, which was adversely affected in particular by the covid-19 pandemic"),
    G(2021, "MB171", "Daimler Group EBIT: €5,185 million", preliminary="Q2 2021"),
    G(2021, "MB172", "Daimler anticipates revenue and EBIT in 2021 to be significantly above the prior year’s level"),
    G(2021, "MB181", "Daimler shareholders are to receive one additional share in Daimler Truck Holding AG, the global market leader for commercial vehicles, for every two shares they hold in Daimler AG",
      notice="structure"),
    G(2021, "MB175", "één extra aandeel in Daimler Truck Holding AG voor elke twee aandelen in Daimler AG", notice="structure"),
    G(2021, "MB176", "Outlook for fiscal year 2021 (Daimler Trucks & Buses included for 12 months): Group EBIT to be significantly above the prior-year level"),
    G(2021, "MB182", "Stock market listing intended on December 10th, 2021", notice="structure"),
]

# ── the truck spin-off: the share trades without the truck business from the day of its listing ──
EX = "2021-12-10"
assert [(_day(v["date"]), v["numerator"]) for v in _c["events"]["splits"].values()] == [(EX, 1.202288)]
quote("MB181", "After the planned spin-off of Daimler Truck by the end of this year the shareholders of Daimler AG will hold a 65% stake in the new Daimler Truck Holding AG")
c21 = lambda a, b: cells("MB177", "thereof discontinued operations", a, b)
assert c21("1.85", "-0.28") == (1.85, -0.28) and cells("MB177", "basic", "9.68", "0.13") == (9.68, 0.13)
DISTRIBUTIONS = [{
    "published": PUB["MB182"], "effective": EX, "source": "MB182", "sources": ["MB181", "MB182"], "name": "Daimler Truck",
    "note": ("65% of Daimler Truck Holding AG, one share for every two Daimler shares; from its listing on 2021-12-10 the price is without the truck business. Closes before it stay as "
             "traded; the last full year's EPS still holds the trucks, and no report prints a full year without them"),
    "eps_share": {"nine_months_2021": round(1.85 / 9.68, 3), "nine_months_2020": "-0.28 of 0.13", "source": "MB177"},
    "business_line": "premium cars and vans and vehicle finance"}]

# ── the live themes, read on the company's annual reports ──
READINGS = []
STR, CLIM, CRY = r"(?i)streaming", r"(?i)paris agreement|climate agreement|climate conference|stranded", r"(?i)cryptocurrenc|crypto asset|bitcoin|digital currenc"
EVW = {"MB130": "a demand for vehicles with alternative drive systems", "MB147": "more demand for vehicles with alternative drive systems"}
EV20 = "may have an adverse impact on the development of unit sales of conventional vehicles, it may also lead to growing demand for vehicles with alternative drive systems"
CLOUDW = {"MB116": ("in a sentence on energy storage", "cloud-based solutions"), "MB130": ("as a tool of the company's own trucks", "connects the vehicle with the Cloud"),
          "MB147": ("as a tool of the company's own vehicles", "connects vehicles to the cloud"), "MB166": ("in a director's biography", "cloud computing")}
for sid, y in (("MB116", 2017), ("MB130", 2018), ("MB147", 2019), ("MB166", 2020)):
    ar, t = f"the Annual Report {y}", text(paths(sid)[-1])
    put_ = lambda theme, words, **k: READINGS.append({"theme": theme, "published": PUB[sid], "source": sid, "text": words, **k})
    put_("CLOUD", f"{ar} names it only {CLOUDW[sid][0]} ('{quote(sid, CLOUDW[sid][1])}')")
    put_("ECOMMERCE", f"{ar} speaks of it only as the company's own '{quote(sid, 'online sales channels')}'")
    assert not re.search(STR, t), sid
    put_("STREAMING", f"{ar} does not name it")
    if y <= 2018:
        assert not re.search(CLIM, t), sid
        put_("ENERGY_TRANSITION", f"{ar} names neither a climate agreement nor stranded reserves")
    else:
        put_("ENERGY_TRANSITION", f"{ar} names the {quote(sid, 'Paris Agreement')} only for the company's own emission targets")
    if sid in EVW:
        put_("EV", f"{ar} says only that traffic restrictions in cities can lead to '{quote(sid, EVW[sid])}', which it offers itself, and names no loss of demand for its combustion-engine vehicles")
    if y == 2020:
        put_("EV", f"{ar} says that traffic restrictions in cities '{quote(sid, EV20)}'", acknowledged=True, doc="Annual Report 2020", risk_quote=EV20,
             risk_short="restrictions in cities may hurt unit sales of conventional vehicles")
    if y >= 2019:
        assert not re.search(CRY, t), sid
        put_("CRYPTO", f"{ar} names no cryptocurrency")

# ── prices: the annual reports print each year's highest and lowest close ──
PX = {}
for y, sid, hi, lo, h0, l0 in (("2017", "MB116", "73.25", "59.29", "73.64", "51.97"), ("2018", "MB130", "75.69", "45.27", "73.25", "59.29"),
                               ("2019", "MB147", "59.31", "40.53", "75.69", "45.27"), ("2020", "MB166", "58.77", "21.84", "59.31", "40.53")):
    cl = [c for d, c in CLOSES.items() if d[:4] == y]
    assert abs(float(hi) - max(cl)) < 0.006 and abs(float(lo) - min(cl)) < 0.006, (y, max(cl), min(cl))
    cells(sid, "Highest1?", hi, h0), cells(sid, "Lowest1?", lo, l0)
    PX[y] = {"high": float(hi), "low": float(lo), "source": sid}

# ── append and write ──
F["sources"].update(SOURCES)
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["distributions"] += DISTRIBUTIONS
F["one_off_tests"].update(TESTS)
F["price_basis"]["yearly_close_high_low"].update(PX)
F["price_basis"]["sources"] += [x["source"] for x in PX.values()]
F["theme_readings"] += READINGS
for k in ("prints", "history_vintages"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
F["guides"].sort(key=lambda g: g["published"])
OUTF = {}
for k, v in F.items():
    OUTF[k] = v
    if k == "_doc_2014_2017":
        OUTF["_doc_2018_2021"] = ("2018-2021, appended by retro/generators/mbg/gen_mbg_2018.py from the releases, fact sheets and reports on the company's own sites "
                                  "(retro/README.md, 'MBG 2018-2021'). Method r2. Do not edit by hand.")
out = json.dumps(OUTF, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
with open(os.path.join(D, "checklist_mbg_2018.json"), "w", encoding="utf-8") as fh:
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
