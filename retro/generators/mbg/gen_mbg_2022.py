#!/usr/bin/env python3
"""
Append 2022-2026 to retro/facts/MBG.json (Mercedes-Benz Group AG, Daimler AG to 2022-01-31) from the company's own documents.

    python3 -I retro/generators/mbg/gen_mbg_2022.py DIR [--check]
    python3 -I retro/generators/mbg/gen_mbg_2022.py --urls     # the addresses of the documents, one per line

DIR/co holds the files of fetch_mbg_2022.py (never committed). Every earlier fact must be unchanged (its digest is asserted). Every figure is asserted
in its own document, every rate is computed, every quotation is checked, and DIR/checklist_mbg_2022.json is written for retro/tools/verbatim.py.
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
from fetch_mbg_2022 import CO  # noqa: E402

EARLIER = "5d4f412cb3d8cb3bb4b8f294eeff2ca39fb710aba20b0458d4c0d7274d9787a3"          # sha256 of the 2008-2021 facts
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
    return float(t.strip().replace("−", "-").replace(",", ""))


NUM = re.compile(r"(?<![\w.,])-?\d[\d,]*(?:\.\d+)?(?![\w%])")


def cells(sid, label, now, prior, year=False):
    """Assert a table row that starts with label and prints the period's figure and the year-ago one, as printed; return them as numbers.
    To the first quarter of 2022 a sheet prints each quarter beside its year-ago one (now, prior); later sheets print five quarters (the year-ago one
    first, the latest last) and then the year to date (prior, now)."""
    for l in text(paths(sid)[0]).splitlines():
        m = re.match(rf"\s*(?:{label})\d?\*?(?![A-Za-z])", l)
        if not m:
            continue
        n = NUM.findall(l[m.end():].replace("*", " "))
        pair = lambda a, b, v: any(v[i:i + 2] == [a, b] for i in range(len(v)))
        if sid in ("MB186", "MB189"):
            ok = pair(now, prior, n)
        elif year:
            ok = pair(prior, now, n[5:])
        else:
            ok = len(n) > 4 and (n[0], n[4]) == (prior, now)
        if ok:
            quote(sid, l.strip())
            return num(now), num(prior)
    raise AssertionError((sid, label, now, prior, year))


# ── sources ──
Q = "%s unit sales, revenue, EBIT, earnings per share and shares, with the year-ago quarter"
R_, I_, A_ = "%s results: the outlook in words", "%s figures; the outlook in words", "the company's words on its markets and on the live themes"
NAMED = {"MB183": ("Daimler release of 2022-02-01", "the new name and the new stock exchange symbol"),
         "MB184": ("Mercedes-Benz Group ad hoc release of 2022-02-11", "preliminary 2021 figures (text)"),
         "MB197": ("Mercedes-Benz Group ad hoc release of 2023-02-16", "a share buyback programme (text)"),
         "MB201": ("Mercedes-Benz Group ad hoc release of 2023-04-20", "preliminary Q1 2023 figures (text)"),
         "MB204": ("Mercedes-Benz Group ad hoc release of 2023-07-26", "preliminary Q2 2023 figures; the 2023 outlook raised, in words"),
         "MB210": ("Mercedes-Benz Group ad hoc release of 2024-02-01", "the preliminary free cash flow of 2023 (text)"),
         "MB211": ("Mercedes-Benz Group ad hoc release of 2024-02-21", "a share buyback policy and a further programme (text)"),
         "MB220": ("Mercedes-Benz Group ad hoc release of 2024-09-19", "the 2024 outlook lowered, in words"),
         "MB244": ("Mercedes-Benz Group ad hoc release of 2026-10-27", "preliminary Q3 2026 figures; the 2026 outlook lowered, in words"),
         "MB248": ("Mercedes-Benz Group presentation of the 2022 results", "2022 earnings per share, EBIT and the car division's figures")}
RELEASE = {"MB185": "2021", "MB188": "Q1 2022", "MB191": "Q2 2022", "MB194": "Q3 2022", "MB198": "2022", "MB205": "Q2 2023", "MB212": "2023", "MB217": "Q2 2024",
           "MB221": "Q3 2024", "MB224": "2024", "MB227": "Q1 2025", "MB230": "Q2 2025", "MB233": "Q3 2025", "MB236": "2025", "MB241": "Q2 2026", "MB245": "Q3 2026"}
SHEET = {"MB186": "Q4 and full year 2021", "MB189": "Q1 2022", "MB192": "Q2 2022", "MB195": "Q3 2022", "MB199": "Q4 and full year 2022", "MB202": "Q1 2023",
         "MB206": "Q2 2023", "MB208": "Q3 2023", "MB213": "Q4 and full year 2023", "MB215": "Q1 2024", "MB218": "Q2 2024", "MB222": "Q3 2024",
         "MB225": "Q4 and full year 2024", "MB228": "Q1 2025", "MB231": "Q2 2025", "MB234": "Q3 2025", "MB237": "Q4 and full year 2025", "MB239": "Q1 2026",
         "MB242": "Q2 2026", "MB246": "Q3 2026"}
INTERIM = {"MB190": "Q1 2022", "MB193": "Q2 2022", "MB196": "Q3 2022", "MB203": "Q1 2023", "MB207": "Q2 2023", "MB209": "Q3 2023", "MB216": "Q1 2024",
           "MB219": "Q2 2024", "MB223": "Q3 2024", "MB229": "Q1 2025", "MB232": "Q2 2025", "MB235": "Q3 2025", "MB240": "Q1 2026", "MB243": "Q2 2026", "MB247": "Q3 2026"}
ANNUAL = {"MB187": 2021, "MB200": 2022, "MB214": 2023, "MB226": 2024, "MB238": 2025}
WEB = dict(NAMED)
WEB.update({s: (f"Mercedes-Benz Group release of the {q} results", R_ % q) for s, q in RELEASE.items()})
WEB.update({s: (f"Mercedes-Benz Group Fact Sheet {q}", (Q % q[:2] + q[-5:]) + (f"; the year {q[-4:]}" if "full year" in q else "") if "full year" in q else Q % q) for s, q in SHEET.items()})
WEB.update({s: (f"Mercedes-Benz Group Interim Report {q}", I_ % q) for s, q in INTERIM.items()})
WEB.update({s: (f"Mercedes-Benz Group Annual Report {y}", A_) for s, y in ANNUAL.items()})
assert set(WEB) == set(CO)
HOUR = {"MB184": "09:07", "MB197": "18:36", "MB201": "21:10", "MB204": "20:19", "MB210": "21:15", "MB211": "18:08", "MB220": "21:09", "MB244": "09:58"}
SOURCES = {}
after = lambda day: next(d for d in DAYS if d > day)
for sid, (day, u) in sorted(CO.items()):
    pub, said = after(day), f"released {day}, no hour of the release printed: it counts from the next Xetra trading day"
    if sid in ANNUAL:
        said = f"authorised for publication on {day}, no hour printed: it counts from the next Xetra trading day"
        if sid == "MB187":
            said = f"authorised for publication on 2022-03-10; the company's fact sheet made again with it prints {day}, so it counts from the next Xetra trading day"
    if sid in HOUR:
        d = dt.date.fromisoformat(day)
        quote(sid, f"{d.day:02d}-{d:%b-%Y} / {HOUR[sid]} CET/CEST")
        if HOUR[sid] < "17:30" and day in CLOSES:
            pub, said = day, f"released {day} {HOUR[sid]} Stuttgart time: public by that day's Xetra close"
        else:
            said = f"released {day} {HOUR[sid]} Stuttgart time, after the Xetra close: it counts from the next trading day"
    assert pub in CLOSES, (sid, pub)
    SOURCES[sid] = {"published": pub, "release_time": said, "title": WEB[sid][0],
                    "url": f"the company's own document; its address is under {sid} in retro/README.md, 'MBG'", "supports": WEB[sid][1], "hosted_at": u}
PUB = {s: v["published"] for s, v in SOURCES.items()}
MONTHS_IT = {1: "Gennaio", 2: "Febbraio", 4: "Aprile", 7: "Luglio", 10: "Ottobre"}
for sid in ("MB183", *RELEASE):
    d = dt.date.fromisoformat(CO[sid][0])
    quote(sid, f"{d.day:02d}\n{MONTHS_IT[d.month]}\n{d.year}")
# no figure may enter before the day its own document prints: a sheet's printed day is the results day (CO) or up to one day before it
for sid in SHEET:
    d = dt.date.fromisoformat(CO[sid][0])
    if sid not in ("MB234", "MB237", "MB239", "MB242", "MB246"):        # these print no day
        days_ = [f"{x.day} {x:%B %Y}" for x in (d, d - dt.timedelta(days=1))]
        assert any(w in one(text(paths(sid)[0]))[:400] for w in days_), (sid, days_)
# the days as the documents print them: a fact sheet the results day or the day before, a report the day its publication was authorised
for sid, words in (("MB186", "24 February 2022"), ("MB187", "for publication on 10 March 2022"), ("MB189", "27 April 2022"), ("MB192", "27 July 2022"), ("MB193", "26 July 2022"),
                   ("MB195", "26 October 2022"), ("MB196", "25 October 2022"), ("MB199", "13 March 2023"), ("MB200", "for publication on 13 March 2023"), ("MB202", "28 April 2023"),
                   ("MB203", "for publication on 27 April 2023"), ("MB206", "26 July 2023"), ("MB207", "for publication on 26 July 2023"), ("MB208", "25 October 2023"),
                   ("MB209", "for publication on 25 October 2023"), ("MB213", "22 February 2024"), ("MB214", "for publication on 15 March 2024"), ("MB215", "30 April 2024"),
                   ("MB216", "for publication on 29 April 2024"), ("MB218", "25 July 2024"), ("MB219", "for publication on 25 July 2024"), ("MB222", "24 October 2024"),
                   ("MB223", "for publication on 24 October 2024"), ("MB225", "20 February 2025"), ("MB226", "for publication on 11 March 2025"), ("MB228", "29 April 2025"),
                   ("MB231", "29 July 2025"), ("MB232", "for publication on 29 July 2025"), ("MB235", "for publication on 28 October 2025"),
                   ("MB238", "for publication on 3 March 2026"), ("MB243", "for publication on 27 July 2026"), ("MB247", "for publication on 27 October 2026"),
                   ("MB248", "February 17, 2023"), ("MB201", "April 28th, 2023"), ("MB204", "July 27th, 2023"), ("MB210", "February 22, 2024"), ("MB244", "28 October 2026")):
    quote(sid, words)
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)

# ── the 2008-2021 facts, unchanged ──
with open(OUT, encoding="utf-8") as fh:
    F = json.load(fh)
mine = lambda s: int(s[2:]) >= 183
F.pop("_doc_2022_2026", None)
F.pop("distribution_notes", None)
F["sources"] = {k: v for k, v in F["sources"].items() if not mine(k)}
for k in ("history_vintages", "prints", "guides", "theme_readings", "distributions", "company_names"):
    F[k] = [x for x in F[k] if x["published"] < "2022-01-01"]
F["one_off_tests"] = {k: v for k, v in F["one_off_tests"].items() if k < "2021"}
F["price_basis"].pop("period_end_close", None)
digest = hashlib.sha256(json.dumps(F, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
assert digest == EARLIER, ("an earlier fact differs", digest)

# ── the new name and symbol ──
quote("MB183", "Daimler AG will become Mercedes-Benz Group AG on February 1, 2022")
quote("MB183", "the company's stock exchange symbol also changes from »DAI« to »MBG«")
NAMES = [{"published": PUB["MB183"], "source": "MB183", "name": "Mercedes-Benz Group AG", "listed_symbol": "MBG"}]

# ── quarterly prints: the operations that stay, as the quarter's own fact sheet prints them ──
PRINTS = []
CONT = "thereof from continuing operations"
m0 = lambda x: f"€{x:,.0f}M".replace("€-", "-€")
SEASON = {1: "spring", 2: "summer", 3: "autumn"}


def add(sid, q, year, raw, eps, sh, div, note, sh_note=None):
    """A print from its raw figures (each a pair: the quarter, the year-ago one). The truck business has left: its unit sales are no longer reported."""
    rev, ebit, crev, cebit, cars = (raw[k] for k in ("revenue_m", "ebit_m", "cars_revenue_m", "cars_ebit_m", "cars_units"))
    raw = {**raw, "trucks_units": [None, None], "adjusted_growth": None}
    m, g = [[e / x * 100 for e, x in zip(*y)] for y in ((cebit, crev), (ebit, rev))]
    rep = pct(*rev)
    nxt = f"Q4 {year} print (early {year + 1})" if q == 3 else f"Q{q % 4 + 1} {year + (q == 4)} print ({SEASON[q % 4 + 1]} {year + (q == 4)})"
    p = {"quarter": f"Q{q} {year}", "fy": year, "q": q, "published": PUB[sid], "source": sid, "release": f"published {PUB[sid]}",
         "release_time": SOURCES[sid]["release_time"], "raw": raw, "revenue_b": round(rev[0] / 1000, 3), "revenue_pct": rep, "cars_pct": pct(*cars), "trucks_pct": None,
         "cars_ros": round(m[0], 2), "cars_ros_bp": round((m[0] - m[1]) * 100, 1), "ebit_margin": round(g[0], 2), "ebit_margin_bp": round((g[0] - g[1]) * 100, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "shares_m": sh, "shares_basis": sh_note or "weighted average of the quarter (basic)", "lc_pct": rep,
         "lc_note": f"revenue {rep:+.1f}% as reported: {note}", "divisions_note": f"EBIT {div}, Group {m0(ebit[0])} ({m0(ebit[1])})", "next_print": nxt}
    if (q, year) == (4, 2021):
        p["ros_name"] = "Cars & Vans"
    PRINTS.append(p)


def sheet(sid, q, year, rev, ebit, crev, cebit, vebit, cars, eps, sh, note="the reports give no figure for the currency effect"):
    """One quarter of a fact sheet. Revenue, EBIT and EPS are those of the continuing operations; to 2022 the sheets print them on their own rows."""
    lab = lambda x: CONT if year <= 2022 else x
    c = lambda label, k: list(cells(sid, label, *k))
    first = sid == "MB186"
    E = r"basic(?: = diluted)?|Earnings per share \(basic = diluted, in EUR\)"
    S = r"basic(?: = diluted)?|\(basic = diluted, in millions\)"
    raw = {"revenue_m": c(lab("Revenue"), rev), "ebit_m": c(lab("EBIT"), ebit), "cars_revenue_m": c("Mercedes-Benz Cars & Vans" if first else "Mercedes-Benz Cars", crev),
           "cars_ebit_m": c("EBIT", cebit), "cars_units": c("Mercedes-Benz Cars" if first else r"Unit sales \(units\)", cars)}
    div = f"Mercedes-Benz Cars{' & Vans' if first else ''} {m0(raw['cars_ebit_m'][0])} ({m0(raw['cars_ebit_m'][1])} a year earlier)"
    if vebit:
        raw["vans_ebit_m"] = c("EBIT", vebit)
        div += f", Mercedes-Benz Vans {m0(raw['vans_ebit_m'][0])} ({m0(raw['vans_ebit_m'][1])})"
    add(sid, q, year, raw, c(lab(E), eps), c(S, sh)[0], div, note)


S0 = "1,069.8"
sheet("MB186", 4, 2021, ("35,240", "36,684"), ("4,046", "4,166"), ("29,007", "30,613"), ("4,106", "3,669"), None, ("511,114", "600,127"), ("2.17", "3.01"), (S0, S0))
sheet("MB189", 1, 2022, ("34,858", "32,882"), ("5,229", "4,701"), ("25,836", "23,924"), ("4,271", "3,790"), ("348", "290"), ("487,008", "538,869"), ("3.26", "3.18"), (S0, S0))
quote("MB193", "Also adjusted for positive exchange-rate effects, revenue was slightly higher than in the same quarter of the previous year.")
sheet("MB192", 2, 2022, ("36,440", "34,124"), ("4,622", "4,374"), ("26,999", "24,974"), ("3,792", "3,021"), ("382", "432"), ("487,116", "521,190"), ("2.91", "2.84"), (S0, S0),
      "the report gives the currency effect in words only")
sheet("MB195", 3, 2022, ("37,716", "31,647"), ("5,196", "2,838"), ("28,209", "22,434"), ("4,034", "1,838"), ("497", "165"), ("530,414", "383,450"), ("3.66", "1.74"), (S0, S0))
# Q4 2022, from the results day's presentation: the year less its nine months (the rule of 2010-2012); the fact sheet of 2023-03-13 replaces it
for w in ("150.0", "20,458", "16,340", "111.6", "13.55"):
    quote("MB248", w)
quote("MB198", "Mercedes-Benz Cars sold 2,040,719 vehicles (+5%)")
quote("MB198", "a 12% rise in revenue to €150.0 billion (2021: €133.9 billion)")
nine = lambda label, now, prior: cells("MB195", label, now, prior, year=True)[0]
r9, e9, cr9, ce9, u9, p9 = (nine(CONT, "109,014", "98,653"), nine(CONT, "15,047", "11,913"), nine("Mercedes-Benz Cars", "81,044", "71,332"), nine("EBIT", "12,097", "8,649"),
                            nine(r"Unit sales \(units\)", "1,504,538", "1,443,509"), nine(CONT, "9.83", "7.76"))


def second(label, value):
    """The fourth quarter of 2021 as the Q3 2022 sheet prints it (its second column)."""
    for l in text(paths("MB195")[0]).splitlines():
        m = re.match(rf"\s*(?:{label})", l)
        if m and (NUM.findall(l[m.end():]) + ["", ""])[1] == value:
            quote("MB195", l.strip())
            return num(value)
    raise AssertionError((label, value))


raw = {"revenue_m": [round(150000.0 - r9, 1), second(CONT, "35,240")], "ebit_m": [20458.0 - e9, second(CONT, "4,115")],
       "cars_revenue_m": [round(111600.0 - cr9, 1), second("Mercedes-Benz Cars", "25,380")], "cars_ebit_m": [16340.0 - ce9, second("EBIT", "3,838")],
       "cars_units": [2040719.0 - u9, second(r"Unit sales \(units\)", "500,421")]}
add("MB248", 4, 2022, raw, [round(13.55 - p9, 2), second(CONT, "2.24")], 1069.8, f"Mercedes-Benz Cars {m0(raw['cars_ebit_m'][0])} ({m0(raw['cars_ebit_m'][1])} a year earlier)",
    "the year less its nine months, from revenue printed to €0.1B; the presentation gives no figure for the currency effect", "weighted average of the first nine months (basic)")
sheet("MB199", 4, 2022, ("41,003", "35,240"), ("5,411", "4,115"), ("30,557", "25,380"), ("4,243", "3,838"), ("670", "256"), ("536,181", "500,421"), ("3.72", "2.24"), (S0, S0))
assert all(abs(PRINTS[-1][k] - PRINTS[-2][k]) < t for k, t in (("revenue_pct", 0.11), ("cars_pct", 0.01), ("cars_ros_bp", 1), ("ebit_margin_bp", 1), ("eps_q", 0.001)))
sheet("MB202", 1, 2023, ("37,516", "34,858"), ("5,504", "5,229"), ("27,812", "25,836"), ("4,148", "4,271"), ("762", "348"), ("503,483", "487,008"), ("3.69", "3.26"), (S0, S0))
sheet("MB206", 2, 2023, ("38,241", "36,440"), ("4,988", "4,622"), ("28,244", "26,999"), ("3,852", "3,792"), ("806", "382"), ("515,746", "487,116"), ("3.34", "2.91"), ("1,065.4", S0))
sheet("MB208", 3, 2023, ("37,200", "37,716"), ("4,842", "5,196"), ("27,131", "28,209"), ("3,312", "4,034"), ("715", "497"), ("510,564", "530,414"), ("3.44", "3.66"), ("1,057.2", S0))
sheet("MB213", 4, 2023, ("40,261", "41,003"), ("4,326", "5,411"), ("29,569", "30,557"), ("2,912", "4,243"), ("855", "670"), ("514,258", "536,181"), ("2.99", "3.72"), ("1,046.0", S0))
sheet("MB215", 1, 2024, ("35,873", "37,516"), ("3,863", "5,504"), ("25,713", "27,812"), ("2,456", "4,148"), ("933", "762"), ("462,978", "503,483"), ("2.86", "3.69"), ("1,038.4", S0))
sheet("MB218", 2, 2024, ("36,743", "38,241"), ("4,037", "4,988"), ("27,170", "28,244"), ("2,756", "3,852"), ("830", "806"), ("496,712", "515,746"), ("2.95", "3.34"),
      ("1,022.1", "1,065.4"))
sheet("MB222", 3, 2024, ("34,528", "37,001"), ("2,517", "4,842"), ("25,602", "27,131"), ("1,198", "3,312"), ("618", "715"), ("503,573", "510,564"), ("1.81", "3.44"),
      ("980.4", "1,057.2"))
sheet("MB225", 4, 2024, ("38,450", "39,976"), ("3,182", "4,326"), ("29,276", "29,569"), ("2,050", "2,912"), ("551", "855"), ("520,140", "514,258"), ("2.57", "2.99"),
      ("967.3", "1,046.0"))
sheet("MB228", 1, 2025, ("33,224", "35,873"), ("2,289", "3,863"), ("24,238", "25,713"), ("1,758", "2,456"), ("229", "933"), ("446,300", "462,978"), ("1.74", "2.86"),
      ("962.9", "1,038.4"))
sheet("MB231", 2, 2025, ("33,153", "36,743"), ("1,273", "4,037"), ("24,162", "27,170"), ("783", "2,756"), ("274", "830"), ("453,674", "496,712"), ("0.95", "2.95"),
      ("962.9", "1,022.1"))
sheet("MB234", 3, 2025, ("32,147", "34,528"), ("750", "2,517"), ("23,742", "25,602"), ("430", "1,198"), ("358", "618"), ("441,453", "503,573"), ("1.22", "1.81"),
      ("962.9", "980.4"))
sheet("MB237", 4, 2025, ("33,690", "38,450"), ("1,508", "3,182"), ("24,265", "29,276"), ("593", "2,050"), ("448", "551"), ("459,864", "520,140"), ("1.43", "2.57"),
      ("961.0", "967.3"))
sheet("MB239", 1, 2026, ("31,602", "33,224"), ("1,904", "2,289"), ("22,958", "24,238"), ("809", "1,758"), ("392", "229"), ("419,430", "446,300"), ("1.49", "1.74"),
      ("953.0", "962.9"))
sheet("MB242", 2, 2026, ("32,061", "33,153"), ("1,547", "1,273"), ("22,987", "24,162"), ("49", "783"), ("502", "274"), ("417,765", "453,674"), ("1.14", "0.95"),
      ("934.8", "962.9"))
sheet("MB246", 3, 2026, ("30,698", "32,147"), ("1,773", "750"), ("22,374", "23,742"), ("455", "430"), ("414", "358"), ("407,232", "441,453"), ("1.64", "1.22"),
      ("924.7", "962.9"))
# the interim reports, authorised on or before the results day, print the same revenue, EBIT and earnings per share as the fact sheets
for sid, q in INTERIM.items():
    p = next(p for p in PRINTS if p["quarter"] == q)
    for w in (f"{p['raw']['revenue_m'][0]:,.0f}", f"{p['raw']['ebit_m'][0]:,.0f}", f"{p['eps_q']:.2f}"):
        quote(sid, w)

# ── annual vintages: each results release or fact sheet and each annual report ──
C, V, M, MF = "Mercedes-Benz Cars", "Mercedes-Benz Vans", "Mercedes-Benz Mobility", "Mercedes-Benz Financial Services"
B20 = F["history_vintages"][-1]
EPS, REV, SH = dict(B20["eps_as_reported"]), dict(B20["revenue_eur_b"]), dict(B20["shares_m"])
EXCL = dict(B20["excluded_years"])
E_ = r"basic(?: = diluted)?|Earnings per share \(basic = diluted, in EUR\)"
S_ = r"basic(?: = diluted)?|\(basic = diluted, in millions\)"
ATT = r"(?:Mercedes-)?Benz Group AG|Group AG|AG|Profit attributable to shareholders of Mercedes-Benz Group AG"
FCF = "Free cash flow industrial business"
Y = {}


def year(y, sid, rev, ebit, net, att, eps, sh, fcf, cash, cars, groups):
    """A year of a fact sheet (each pair: the year, the year before), the operations that stay."""
    c = lambda label, k: cells(sid, label, *k, year=True)
    a = lambda x: CONT if y <= 2022 else x
    Y[str(y)] = dict(rev=c(a("Revenue"), rev), ebit=c(a("EBIT"), ebit), net=c(a("Net profit"), net), att=c(a(ATT), att), eps=c(a(E_), eps), sh=c(S_, sh),
                     fcf=c(a(FCF), fcf)[0] / 1000 if y != 2021 else num(fcf[0]) / 1000, cash=c("Cash and cash equivalents", cash)[0] / 1000,
                     cars=c(C if y == 2021 else r"Unit sales \(units\)", cars), groups=[[n, round(x[0] / 1000, 3), pct(*x)] for n, *k in groups for x in (c(n, k),)])


year(2021, "MB186", ("133,893", "121,778"), ("16,028", "6,091"), ("11,050", "4,031"), ("10,695", "3,656"), ("10.00", "3.42"), (S0, S0), ("7,880", None), ("23,182", "23,048"),
     ("1,953,023", "2,057,312"), (("Mercedes-Benz Cars & Vans", "109,648", "98,576"), (M, "27,941", "27,699")))
quote("MB186", next(l.strip() for l in text(paths("MB186")[0]).splitlines() if CONT in l and "7,880" in l))
year(2022, "MB199", ("150,017", "133,893"), ("20,458", "16,028"), ("14,809", "11,050"), ("14,501", "10,695"), ("13.55", "10.00"), (S0, S0), ("8,128", "7,880"), ("17,679", "23,182"),
     ("2,040,719", "1,943,930"), ((C, "111,601", "96,712"), (V, "17,217", "14,735"), (M, "26,954", "27,941")))
year(2023, "MB213", ("153,218", "150,017"), ("19,660", "20,458"), ("14,531", "14,809"), ("14,261", "14,501"), ("13.46", "13.55"), ("1,059.6", S0), ("11,316", "8,128"),
     ("15,972", "17,679"), ("2,044,051", "2,040,719"), ((C, "112,756", "111,601"), (V, "20,288", "17,217"), (M, "26,718", "26,954")))
year(2024, "MB225", ("145,594", "152,390"), ("13,599", "19,660"), ("10,409", "14,531"), ("10,207", "14,261"), ("10.19", "13.46"), ("1,002.0", "1,059.6"), ("9,152", "11,316"),
     ("14,516", "15,972"), ("1,983,403", "2,044,051"), ((C, "107,761", "112,756"), (V, "19,320", "20,288"), (M, "25,083", "25,571")))
year(2025, "MB237", ("132,214", "145,594"), ("5,820", "13,599"), ("5,331", "10,409"), ("5,141", "10,207"), ("5.34", "10.19"), ("962.4", "1,002.0"), ("5,414", "9,152"),
     ("12,276", "14,516"), ("1,801,291", "1,983,403"), ((C, "96,407", "107,761"), (V, "17,148", "19,320"), (MF, "24,625", "25,083")))
# the 2022 results day: the presentation and the release, to the decimals they print; the first nine months' share count (no share was bought back before March 2023)
quote("MB248", "14.8")
quote("MB248", "17.2")
quote("MB198", "The free cash flow of the industrial business rose to €8.1 billion (2021: €7.9 billion)")
y22, rest = Y["2022"], (133893.0 - 96712.0 - 14735.0)
Y["2022P"] = dict(rev=(150000.0, 133893.0), ebit=(20458.0, 16028.0), net=(14800.0, 11050.0), eps=(13.55, 10.0), sh=(1069.8, 1069.8), fcf=8.1, cash=None, cars=y22["cars"],
                  groups=[[C, 111.6, pct(111600.0, 96712.0)], [V, 17.2, pct(17200.0, 14735.0)], ["Mobility, net of the rest", 21.2, pct(21200.0, rest)]])
cells("MB195", C, "81,044", "71,332", year=True)

# ── one-off tests on the operations that stay: EBIT less the company's adjusted EBIT, against the profit for the shareholders; and the mirror test on the Group ──
TESTS = {}


def one_off(y, sid, adj, prior):
    a = cells(sid, CONT if y == 2021 else "EBIT adjusted", adj, prior, year=True)[0]
    s, n = Y[str(y)]["ebit"][0] - a, Y[str(y)]["att"][0]
    r, t = n / (n - s), n / (n - s * (1 - 0.29825))
    TESTS[str(y)] = {"special_items_m": {"EBIT less EBIT adjusted": s}, "net_income_m": n, "special_items_total_m": s, "share_before_tax": round(r, 3),
                     "share_with_full_tax_relief": round(t, 3), "distorted": not 0.5 <= r <= 2}


one_off(2021, "MB186", "17,158", "7,976")
for y, sid, adj, prior in ((2022, "MB199", "20,655", "19,230"), (2023, "MB213", "20,004", "20,655"), (2024, "MB225", "13,713", "20,004"), (2025, "MB237", "8,235", "13,713")):
    one_off(y, sid, adj, prior)
TESTS["2021"]["mirror_whole_group"] = {"eps": 21.50, "eps_without_the_deconsolidation_result": 12.89, "ratio": round(21.50 / 12.89, 3), "source": "MB186"}
quote("MB186", "EPS amounted to €12.89")
quote("MB185", "one-time Group EBIT gain of €9.2 billion from deconsolidation")
assert not any(t["distorted"] for t in TESTS.values()) and TESTS["2021"]["mirror_whole_group"]["ratio"] < 2

GLOBAL = "strongly affected by the cyclical situation of the global economy"
W = lambda y, sid: f"the Annual Report {y} calls the development of automotive markets '" + quote(sid, GLOBAL) + "'"
VINTAGES = []


def vintage(srcs, key, gbasis, why, ret, div, div_note):
    """The history in force from the latest of srcs."""
    v, y_ = Y[key], key[:4]
    y = int(y_)
    ys = [str(k) for k in range(y - 9, y + 1)]
    excl = {k: EXCL[k] for k in ys if k in EXCL}
    REV[y_], EPS[y_], SH[y_] = round(v["rev"][0] / 1000, 3), v["eps"][0], v["sh"][0]
    p_ = str(y - 1)                                                     # the year before as the latest document prints it
    REV[p_], EPS[p_] = round(v["rev"][1] / 1000, 3), v["eps"][1]
    ebit, rev, net, u = v["ebit"][0], v["rev"][0], v["net"][0], v["cars"]
    VINTAGES.append({
        "published": max(PUB[s] for s in srcs), "sources": srcs, "company": "Mercedes-Benz Group AG", "exchange": "Xetra", "listed_symbol": "MBG", "fy_label": f"FY{yy(y)}",
        "business_line": "premium cars and vans and vehicle finance", "eps_normalized": {k: EPS[k] for k in ys if k not in excl},
        "eps_as_reported": {k: EPS[k] for k in ys}, "excluded_years": excl, "revenue_eur_b": {k: REV[k] for k in ys}, "revenue_label": "revenue",
        "shares_m": {k: SH[k] for k in ys}, "margin_signal_name": "Group EBIT margin change",
        "prev_fy_ebit_margin": round(ebit / rev * 100, 2), "prev_fy_ebit_margin_note": f"FY{yy(y)} EBIT €{ebit:,.0f}M / revenue €{rev:,.0f}M",
        "prev_fy_revenue_growth": pct(REV[y_], REV[p_]), "prev_fy_cars_pct": pct(*u), "prev_fy_trucks_pct": None,
        "tax_rate": round(1 - net / ebit, 4), "tax_note": f"FY{yy(y)}: 1 less net profit €{net:,.0f}M / EBIT €{ebit:,.0f}M (tax, interest)",
        "fcf_label": f"FY{yy(y)}", "fcf_b": round(v["fcf"], 3), "fcf_note": f"free cash flow of the industrial business, {y}", "cash_b": v["cash"] and round(v["cash"], 3),
        "dividend_annual": div, "dividend_note": div_note, "cash_return_text": ret, "groups": v["groups"], "groups_basis": gbasis, "why": why, "history_sources": [],
        "pe_window_start": None, "normalization": "; ".join(["basic earnings per share from continuing operations: under IFRS"] + [x["note"] for x in excl.values()])})


fsb = lambda y: f"FY{yy(y)} revenue by division (fact sheet of the {y} results)"
quote("MB185", "will propose a dividend of €5.00 per share (2020: €1.35), thereof approximately €0.70 covers the dividend share of Daimler Trucks & Buses")
quote("MB198", "Dividend increased: Proposal of €5.20 (2021: €5.00)")
quote("MB198", "Shares worth up to €4 billion to be repurchased over 2 years")
quote("MB212", "Dividend of €5.30 per share proposed (2022: €5.20)")
quote("MB212", "Shares worth up to €3 billion to be repurchased, new buyback policy introduced")
quote("MB224", "Dividend of €4.30 per share proposed and new share buyback programme for a maximum of up to €5 billion in up to 24 months decided")
quote("MB236", "Dividend proposal of €3.50 per share")
R21, N21 = "a dividend raised from €1.35 for 2020, about €0.70 of it for the truck business's share", "the FY2021 dividend proposed on 2022-02-24"
vintage(["MB185", "MB186"], "2021", fsb(2021), B20["why"], R21, 5.00, N21)
vintage(["MB186", "MB187"], "2021", fsb(2021), W(2021, "MB187"), R21, 5.00, N21)
R22, N22 = "a dividend raised from €5.00 for 2021 and a buyback of up to €4B over two years", "the FY2022 dividend proposed on 2023-02-17"
vintage(["MB198", "MB248"], "2022P", "FY22 revenue by division (presentation of the 2022 results)", W(2021, "MB187"), R22, 5.20, N22)
vintage(["MB199", "MB200"], "2022", fsb(2022), W(2022, "MB200"), R22, 5.20, N22)
R23, N23 = "a dividend raised from €5.20 for 2022 and a further buyback of up to €3B", "the FY2023 dividend proposed on 2024-02-22"
vintage(["MB212", "MB213"], "2023", fsb(2023), W(2022, "MB200"), R23, 5.30, N23)
vintage(["MB213", "MB214"], "2023", fsb(2023), W(2023, "MB214"), R23, 5.30, N23)
R24, N24 = "a dividend cut from €5.30 for 2023 and a new buyback programme of up to €5B in up to 24 months", "the FY2024 dividend proposed on 2025-02-20"
vintage(["MB224", "MB225"], "2024", fsb(2024), W(2023, "MB214"), R24, 4.30, N24)
vintage(["MB225", "MB226"], "2024", fsb(2024), W(2024, "MB226"), R24, 4.30, N24)
R25, N25 = "a dividend cut from €4.30 for 2024", "the FY2025 dividend proposed on 2026-02-12"
vintage(["MB236", "MB237"], "2025", fsb(2025), W(2024, "MB226"), R25, 3.50, N25)
vintage(["MB237", "MB238"], "2025", fsb(2025), W(2025, "MB238"), R25, 3.50, N25)
assert [(v["published"], v["fy_label"]) for v in VINTAGES] == [("2022-02-25", "FY21"), ("2022-03-14", "FY21"), ("2023-02-20", "FY22"), ("2023-03-14", "FY22"),
    ("2024-02-23", "FY23"), ("2024-03-18", "FY23"), ("2025-02-21", "FY24"), ("2025-03-12", "FY24"), ("2026-02-13", "FY25"), ("2026-03-04", "FY25")], [v["published"] for v in VINTAGES]
assert all(len(v["eps_normalized"]) == 9 for v in VINTAGES)

# ── outlooks: words only, no revenue figure and no earnings per share ──
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": SOURCES[sid]["title"], "words": quote(sid, words), **k}
GUIDES = [
    G(2021, "MB184", "The company now expects this effect on Group EBIT in the order of magnitude of 9 to 10bn Euros", preliminary="full-year 2021"),
    G(2022, "MB185", "Mercedes-Benz Group anticipates revenue in 2022 slightly above the previous year’s figure from continued operations"),
    G(2022, "MB188", "Guidance for Group KPI’s confirmed despite impact of geopolitical situation"),
    G(2022, "MB191", "Mercedes-Benz Group revenue seen “significantly above” prior-year level and Group EBIT now seen “slightly above” prior-year level"),
    G(2022, "MB194", "Outlook raised: Mercedes-Benz Cars adjusted RoS for the full-year now seen in the range of 13%-15%"),
    G(2022, "MB196", "EBIT: now significantly higher than the prior-year level"),
    G(2022, "MB197", "Beginning March 2023, own shares worth up to EUR 4 billion (not including incidental costs) are intended to be acquired on the stock exchange over a period of up to two years",
      notice="buyback"),
    G(2023, "MB198", "Group revenue expected at prior-year level, EBIT seen slightly below 2022 level"),
    G(2023, "MB201", "Mercedes-Benz Group EBIT: € 5.5 billion (consensus: € 4.9 billion)", preliminary="Q1 2023"),
    G(2023, "MB203", "Revenue: at the prior-year level • EBIT: slightly below the prior-year level"),
    G(2023, "MB204", "Mercedes-Benz Group anticipates EBIT in 2023 at the same level as last year (previously: slightly below)"),
    G(2023, "MB204", "Mercedes-Benz Group EBIT increased to €5.0 billion (consensus: € 4.7 billion)", preliminary="Q2 2023"),
    G(2023, "MB205", "Group EBIT now seen “at” prior-year level"),
    G(2023, "MB209", "Revenue: at the prior-year level • EBIT: now at the prior-year level"),
    G(2023, "MB210", "The preliminary and unaudited free cash flow of the industrial business amounts to € 11.3 billion", preliminary="full-year 2023"),
    G(2023, "MB211", "it is intended to acquire own shares worth up to EUR 3 billion (not including incidental costs) on the stock exchange and to then cancel them", notice="buyback"),
    G(2024, "MB212", "Group Revenue expected at prior-year level, Group EBIT seen slightly below 2023 level"),
    G(2024, "MB217", "Guidance for Group revenue, Group EBIT and Group free cash flow from the industrial business remains unchanged"),
    G(2024, "MB220", "Mercedes-Benz Group’s EBIT is now expected to be significantly below the prior year level (previously: slightly below the prior-year level)"),
    G(2024, "MB221", "Group outlook on EBIT and Free Cash Flow remains in line with September 19th update"),
    G(2025, "MB224", "Group revenue expected slightly below prior-year level, Group EBIT and free cash flow from the industrial business expected significantly below prior-year level"),
    G(2025, "MB227", "The Group and divisional guidance would remain unchanged before considering any additional tariff impact"),
    G(2025, "MB230", "Mercedes-Benz Group now sees Group revenue significantly below the prior-year level"),
    G(2025, "MB233", "Full-year outlook 2025: Group guidance reconfirmed"),
    G(2026, "MB236", "Group revenue seen at the prior-year level, Group EBIT seen significantly above the previous year’s level"),
    G(2026, "MB240", "The Group has confirmed the forecast statements for the year 2026 made in the 2025 Annual Report"),
    G(2026, "MB241", "Mercedes-Benz Cars unit sales and Group revenue now anticipated slightly below prior-year levels"),
    G(2026, "MB244", "Mercedes-Benz Group EBIT is now expected to be at the prior-year level (previously: significantly above the prior-year level)"),
    G(2026, "MB244", "Mercedes-Benz Group EBIT: € 1.77 billion (consensus: € 1.6 billion)", preliminary="Q3 2026"),
    G(2026, "MB245", "Group EBIT now expected at prior-year level and free cash flow of the industrial business significantly below prior-year level"),
]

# ── the truck spin-off, once its result is reported ──
DIST_NOTES = [{"published": PUB["MB186"], "source": "MB186", "sources": ["MB185", "MB186"], "name": "Daimler Truck",
               "note": ("65% of Daimler Truck Holding AG, one share for every two Daimler shares; the price is without the truck business from 2021-12-10 and closes before it stay as "
                        "traded. The trucks' result to the spin-off and its one-time gain of €9.2B are discontinued operations and outside this EPS; the years 2020 and 2021 are printed "
                        "without the trucks, earlier years hold them")}]

# ── the live themes, read on the company's annual reports ──
READINGS = []
REG = "might even mean that vehicles with conventional drive systems"
EVW = {"MB187": (REG + " could not or could no longer be registered in the relevant markets", "The lack of market acceptance for electric vehicles"),
       "MB200": (REG + " could not or could no longer be registered in the relevant markets", "A lower-than-expected market acceptance of electric vehicles"),
       "MB214": (REG + " could not or could no longer be registered in the relevant markets", "A lower-than-expected market acceptance of electric vehicles"),
       "MB226": (REG + " in particular could not or could no longer be registered in the relevant markets", "A lower-than-expected market acceptance of electric vehicles"),
       "MB238": (REG + " could no longer be registered", "A lower-than-expected market acceptance of electric vehicles")}
CLOUDW = {s: "smart connectivity between the vehicle, the cloud and the IoT world" for s in ("MB187", "MB200", "MB214", "MB226")}
CLOUDW["MB238"] = "chip-to-cloud architecture"
SHOP = {"MB200": "direct and online sales", "MB214": "online sales channels", "MB226": "online sales channels"}
AI = {"MB200": "training programmes of content relating to artificial intelligence", "MB214": "the increasing use of powerful artificial intelligence (AI) systems",
      "MB226": "an internal application based on generative artificial intelligence",
      "MB238": "With generative AI, we are making the interaction between customer and vehicle even more intuitive and personalized"}
AIT = {"MB200": "names artificial intelligence only in its staff training", "MB214": "names artificial intelligence as a tool and for changing the job profiles of its own employees",
       "MB226": "names it only as its own tool", "MB238": "names it only as a feature of its own vehicles"}
for sid, y in ANNUAL.items():
    ar, t = f"the Annual Report {y}", one(text(paths(sid)[-1]))
    put_ = lambda theme, words, **k: READINGS.append({"theme": theme, "published": PUB[sid], "source": sid, "text": words, **k})
    absent = lambda pat: re.search(pat, t) is None
    put_("CLOUD", f"{ar} names it only as a tool of the company's own vehicles ('{quote(sid, CLOUDW[sid])}')")
    if sid in SHOP:
        put_("ECOMMERCE", f"{ar} speaks of it only as the company's own '{quote(sid, SHOP[sid])}'")
    else:
        assert absent(r"(?i)e-commerce|online sales|online store"), sid
        put_("ECOMMERCE", f"{ar} does not name it")
    assert absent(r"(?i)streaming") and absent(r"(?i)cryptocurrenc|crypto asset|bitcoin|digital currenc") and absent(r"(?i)GLP-1|obesity") and absent(r"(?i)stranded"), sid
    put_("STREAMING", f"{ar} does not name it")
    quote(sid, "Paris Agreement" if y == 2021 else "Paris Climate Agreement")
    put_("ENERGY_TRANSITION", f"{ar} names the Paris Agreement for the company's own emission targets and no stranded reserves")
    risk, slow = quote(sid, EVW[sid][0]), quote(sid, EVW[sid][1])
    put_("EV", f"{ar} says that breaches of the emission rules '{risk}'; it also names the opposite risk, '{slow}'", acknowledged=True, doc=f"Annual Report {y}", risk_quote=risk,
         risk_lead="breaches of the emission rules", risk_short="emission rules may keep vehicles with conventional drives off its markets")
    put_("CRYPTO", f"{ar} names no cryptocurrency")
    if sid in AI:
        quote(sid, AI[sid])
        put_("GENAI", f"{ar} {AIT[sid]}")
        assert sid in ("MB226", "MB238") or absent(r"(?i)generative"), sid
    else:
        assert absent(r"(?i)artificial intelligence|generative"), sid
        put_("GENAI", f"{ar} does not name it")
    put_("GLP1", f"{ar} does not name it")

# ── prices: the fact sheets print the closing price at each quarter's end ──
PEC = {}
for sid, qe, w in (("MB186", "2021-12-31", "67.59"), ("MB189", "2022-03-31", "63.81"), ("MB202", "2022-06-30", "55.22"), ("MB202", "2022-09-30", "52.35"), ("MB202", "2022-12-31", "61.40"),
                   ("MB202", "2023-03-31", "70.78"), ("MB215", "2023-06-30", "73.67"), ("MB215", "2023-09-30", "65.89"), ("MB215", "2023-12-31", "62.55"), ("MB228", "2024-03-31", "73.81"),
                   ("MB228", "2024-06-30", "64.57"), ("MB228", "2024-09-30", "58.04"), ("MB228", "2024-12-31", "53.80"), ("MB228", "2025-03-31", "54.19"), ("MB239", "2025-06-30", "49.69"),
                   ("MB239", "2025-09-30", "53.47"), ("MB239", "2025-12-31", "60.07"), ("MB239", "2026-03-31", "52.39"), ("MB246", "2026-06-30", "43.92"), ("MB246", "2026-09-30", "40.60")):
    d = max(x for x in DAYS if x <= qe)
    assert abs(CLOSES[d] - float(w)) < 0.006, (d, CLOSES[d], w)
    quote(sid, w)
    PEC[d] = {"close": float(w), "source": sid}

# ── append and write ──
F["sources"].update(SOURCES)
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["company_names"] += NAMES
F["one_off_tests"].update(TESTS)
F["price_basis"]["period_end_close"] = PEC
F["theme_readings"] += READINGS
F["distribution_notes"] = DIST_NOTES
for k in ("prints", "history_vintages"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
F["guides"].sort(key=lambda g: g["published"])
OUTF = {}
for k, v in F.items():
    OUTF[k] = v
    if k == "_doc_2018_2021":
        OUTF["_doc_2022_2026"] = ("2022-2026, appended by retro/generators/mbg/gen_mbg_2022.py from the releases, fact sheets and reports on the company's own sites "
                                  "(retro/README.md, 'MBG 2022-2026'). Method r2. Do not edit by hand.")
out = json.dumps(OUTF, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
with open(os.path.join(D, "checklist_mbg_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for p in PRINTS:
        print(p["published"], p["quarter"], [p[k] for k in ("revenue_pct", "cars_pct", "cars_ros", "cars_ros_bp", "ebit_margin", "ebit_margin_bp", "eps_q", "eps_q_prior", "shares_m")])
    for v in VINTAGES:
        print(v["published"], v["fy_label"], v["eps_normalized"], v["tax_rate"], v["prev_fy_revenue_growth"], v["prev_fy_cars_pct"])
    for y, t in TESTS.items():
        print(y, t)
