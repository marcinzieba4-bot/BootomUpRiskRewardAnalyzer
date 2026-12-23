#!/usr/bin/env python3
"""
Extend retro/facts/ENI.json (Eni S.p.A., Borsa Italiana: ENI, CIK 1002242) with 2022-2026 from the filings' converted rows.

    python3 -I retro/generators/eni/gen_eni_2022.py DIR [--check]

DIR is the download directory of gen_eni.py, gen_eni_2010.py, gen_eni_2014.py and gen_eni_2018.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2022-02-01 --to 2026-12-22 --forms 20-F 20-F/A 6-K 6-K/A
    fourteen release pages of eni.com, each into DIR/web/<name>.html and converted with html2rows.py, for the hour only (WEBS below has names
    and addresses): the financial calendars give no hour.
gen_eni_2018.py is run in memory up to its output, so every fact of 2008-2021 is read again from its document, and the result must be
the committed 2008-2021 sheet byte for byte (OLD_SHA). The new facts are only appended, with the same readers: each figure from its own
labelled row, every rate computed, every quotation asserted in its own document; DIR/checklist_eni_2022.json is written for verbatim.py.
The five 20-Fs print three years, not five: a year older than that keeps the latest 20-F that printed it (the rule of the README for Item 6).
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "bdc3709c4979ca266835d1f6b7145269d7cfe36295a8e02368f6f246db05bdd2"
END = "2026-12-18"
with open(os.path.join(HERE, "gen_eni_2018.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
b = {"__file__": os.path.join(HERE, "gen_eni_2018.py"), "__name__": "gen_eni_2018"}
exec(compile(_head, b["__file__"], "exec"), b)
# ── the older sheet is read ──
dump, OLD, g = b["dump"], b["F"], b["g"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
g["CHECKLIST"].clear()                            # the checklist of this range only
D, CHECK, OUT, A, K, P20, MON, NEXT = (g[k] for k in ("D", "CHECK", "OUT", "A", "K", "P20", "MON", "NEXT"))
path, text, norm, quote, sentence, pct, at, split_row, row, url, accepted, latest = (g[k] for k in (
    "path", "text", "norm", "quote", "sentence", "pct", "at", "split_row", "row", "url", "accepted", "latest"))
after, rows, eur, mln, six, stamp, EXCL, clean, quarter, year = (b[k] for k in ("after", "rows", "eur", "mln", "six", "stamp", "EXCL", "clean", "quarter", "year"))
P1, P2, P3 = "0001174947-", "0001104659-", "0001554855-"

# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered in the order of the dates they count from
# ══════════════════════════════════════════════════════════════════
def by(chair, un=True, apo="'"):
    return f"Eni{apo}s Board of Directors, chaired by {chair}, yesterday approved the {'unaudited ' if un else ''}consolidated results for the "


LC, GZ, GD = "Lucia Calvosa", "Giuseppe Zafarana", "Giuseppina Di Foggia"
# release: (6-K, date, its title, its opening words, its dateline as printed there)
REL = {"Q4 2021": (P2 + "22-025502", "2022-02-18", "Eni: fourth quarter and full year 2021 results", by(LC) + "full year and the fourth quarter of 2021", "February 18, 2022"),
       "Q1 2022": (P2 + "22-055680", "2022-04-29", "Eni: first quarter 2022 results", by(LC) + "first quarter of 2022", "April 29, 2022"),
       "Q2 2022": (P2 + "22-085880", "2022-07-29", "Eni: results for the second quarter and half year 2022", by(LC) + "second quarter and first half 2022", "July 29, 2022"),
       "Q3 2022": (P2 + "22-113871", "2022-10-28", "Eni results for the third quarter and nine months of 2022", by(LC) + "third quarter and the nine months of 2022", "October 28, 2022"),
       "Q4 2022": (P2 + "23-027768", "2023-02-23", "Eni: fourth quarter and full year 2022 results", by(LC, apo="’") + "full year and the fourth quarter of 2022", "February 23, 2023"),
       "Q1 2023": (P2 + "23-055284", "2023-04-28", "Eni: first quarter 2023 results", by(LC, apo="’") + "first quarter of 2023", "April 28, 2023"),
       "Q2 2023": (P2 + "23-086667", "2023-07-28", "Eni: results for the second quarter and half year 2023", by(GZ) + "second quarter and first half 2023", "July 28, 2023"),
       "Q3 2023": (P2 + "23-114160", "2023-10-27", "Eni results for the third quarter and nine months of 2023", by(GZ) + "third quarter and the nine months of 2023", "October 27, 2023"),
       "Q4 2023": (P2 + "24-025930", "2024-02-16", "Eni: fourth quarter and full year 2023 results", "San Donato Milanese, February 16, 2024 - " + by(GZ) + "full year and the fourth quarter of 2023", "February 16, 2024"),
       "Q1 2024": (P2 + "24-051048", "2024-04-24", "Eni: first quarter 2024 results", "San Donato Milanese, April 24, 2024 - " + by(GZ) + "first quarter of 2024", "April 24, 2024"),
       "Q2 2024": (P2 + "24-084198", "2024-07-26", "Eni: results for the second quarter and half year 2024", "San Donato Milanese, July 26, 2024 - " + by(GZ) + "second quarter and first half 2024", "July 26, 2024"),
       "Q3 2024": (P2 + "24-112945", "2024-10-25", "Eni: results for the third quarter and nine months of 2024", "San Donato Milanese, October 25, 2024 - " + by(GZ) + "third quarter and nine months of 2024", "October 25, 2024"),
       "Q4 2024": (P1 + "25-000264", "2025-02-27", "Eni: results for the fourth quarter and Full Year of 2024", "San Donato Milanese, February 27, 2025 - " + by(GZ) + "fourth quarter and FY 2024", "February 27, 2025"),
       "Q1 2025": (P2 + "25-038393", "2025-04-24", "Eni: results for the first quarter 2025", "San Donato Milanese, April 24, 2025 - " + by(GZ) + "first quarter 2025", "April 24, 2025"),
       "Q2 2025": (P1 + "25-001100", "2025-07-25", "Eni: results for the second quarter and half year 2025", "San Donato Milanese, July 25, 2025 - " + by(GZ) + "second quarter and first half 2025", "July 25, 2025"),
       "Q3 2025": (P2 + "25-103429", "2025-10-24", "Eni: results for the third quarter and nine months of 2025", "Rome, October 24, 2025 - " + by(GZ) + "third quarter and nine months of 2025", "October 24, 2025"),
       "Q4 2025": (P1 + "26-000271", "2026-02-26", "Eni: results for the fourth quarter and full year 2025", "Rome, February 26, 2026 - " + by(GZ) + "fourth quarter and the FY 2025", "February 26, 2026"),
       "Q1 2026": (P2 + "26-048393", "2026-04-24", "Eni: results for the first quarter 2026", "San Donato Milanese, April 24, 2026 - " + by(GZ) + "first quarter of 2026", "April 24, 2026"),
       "Q2 2026": (P1 + "26-000742", "2026-07-29", "Eni: results for the second quarter and half year 2026", "San Donato Milanese, July 29, 2026 - " + by(GD, un=False) + "second quarter and first half of 2026", "July 29, 2026"),
       "Q3 2026": (P2 + "26-119043", "2026-10-23", "Eni: results for the third quarter and nine months of 2026", "Rome, October 23, 2026 - " + by(GD, un=False) + "third quarter and nine months of 2026", "October 23, 2026")}
F20 = {2021: P2 + "22-043979", 2022: P3 + "23-000224", 2023: P3 + "24-000249", 2024: P3 + "25-000286", 2025: P3 + "26-000390"}
WORDS = "the company's words on the matter"
AGM = " – The Ordinary and Extraordinary Meeting of Eni’s Shareholders, held today, resolved the following"
# other press releases, none with an hour: from the next trading day. key: (6-K, date, dateline, title, supports)
PR = {"BOARD21": (P2 + "22-036336", "2022-03-17", "San Donato Milanese (Milan), March 17, 2022 – Today, the Board of Directors, chaired by Lucia Calvosa, approved Eni’s consolidated financial statements", "consolidated financial statements for 2021", "FY2021 as approved by the Board"),
      "PLAN22": (P2 + "22-036336", "2022-03-18", "San Donato Milanese (Milan), 18 March 2022 – Claudio Descalzi, Chief Executive Officer of Eni, today presented the company’s Strategic Plan for 2022-2025", "strategic plan", WORDS),
      "AGM22": (P1 + "22-000669", "2022-05-11", "Rome, 11 May 2022" + AGM, "resolutions of the shareholders' meeting", "the dividend for 2022"),
      "BUYBACK22": (P2 + "22-065446", "2022-05-26", "Rome, 26 May 2022 – Eni’s Board of Directors, chaired by Lucia Calvosa, in execution of the authorization granted by the Shareholders Meeting", "share buyback programme", WORDS),
      "PLAN23": (P2 + "23-027768", "2023-02-23", "Rome, 23 February 2023 – Claudio Descalzi, Chief Executive Officer of Eni, today presented the Company’s Strategic Plan for 2023-2026", "strategic plan", WORDS),
      "BOARD22": (P1 + "23-000375", "2023-03-16", None, "consolidated financial statements for 2022", "FY2022 as approved by the Board"),
      "AGM23": (P1 + "23-000766", "2023-05-10", "Rome, 10 May 2023" + AGM, "resolutions of the shareholders' meeting", "the dividend for 2023"),
      "NEPTUNE": (P2 + "23-074124", "2023-06-23", "San Donato Milanese (Milan), 23 June 2023 - Eni S.p.A. (“Eni”) is pleased to announce that along with Vår Energi ASA", "agreement to acquire Neptune", WORDS),
      "BOARD23": (P1 + "24-000382", "2024-03-13", "San Donato Milanese, March 13, 2024 - Today, the Board of Directors, chaired by Giuseppe Zafarana, approved the 2023 Eni’s Annual Report", "consolidated financial statements for 2023", "FY2023 as approved by the Board"),
      "PLAN24": (P1 + "24-000382", "2024-03-14", "Rome, 14 March 2024 – Claudio Descalzi, Chief Executive Officer of Eni, today presented the Company’s Strategic Plan for 2024-2027", "strategic plan", WORDS),
      "AGM24": (P1 + "24-000749", "2024-05-15", "Rome, 15 May 2024" + AGM, "resolutions of the shareholders' meeting", "the dividend for 2024"),
      "KKR": (P2 + "24-112945", "2024-10-24", "San Donato Milanese (MI), 24 October 2024 – Eni and KKR have signed an agreement", "agreement with KKR on Enilive", WORDS),
      "PLAN25": (P1 + "25-000264", "2025-02-27", "San Donato Milanese (Milan), 27 February 2025 - Eni’s 2025-28 Plan and Strategic Outlook presented today", "strategic plan", WORDS),
      "BOARD24": (P1 + "25-000355", "2025-03-18", "San Donato Milanese, March 18, 2025 - Today, the Board of Directors, chaired by Giuseppe Zafarana, approved the 2024 Eni’s Annual Report", "consolidated financial statements for 2024", "FY2024 as approved by the Board"),
      "AGM25": (P1 + "25-000766", "2025-05-14", "Rome, 14 May 2025" + AGM, "resolutions of the shareholders' meeting", "the dividend for 2025"),
      "BOARD25": (P1 + "26-000417", "2026-03-18", "Rome, March 18, 2026 - Today, the Board of Directors, chaired by Giuseppe Zafarana, approved the 2025 Eni’s Annual Report", "consolidated financial statements for 2025", "FY2025 as approved by the Board, unchanged"),
      "PLENI": (P1 + "26-000417", "2026-03-19", "San Donato Milanese (Milan), 19 March 2026 – Eni announces that it has initiated a reorganization of Plenitude's shareholding structure", "reorganization of Plenitude", WORDS),
      "PLAN26": (P1 + "26-000417", "2026-03-19", "Rome, 19 March 2026 - Eni’s 2026-30 Plan and Strategic Outlook presented today", "strategic plan", WORDS),
      "AGM26": (P1 + "26-000560", "2026-05-06", "Rome, 6 May 2026" + AGM, "resolutions of the shareholders' meeting", "the dividend for 2026")}

S, SIXK, PREL, START, CLEAN6 = {}, {}, {}, {}, {}


def six6(a):
    """The 6-K's converted rows without zero-width spaces and empty cells, like the 20-Fs."""
    if a not in CLEAN6:
        CLEAN6[a] = clean(six(a), os.path.join(D, "web", f"6k{a}.clean.rows.txt"))
    return CLEAN6[a]


for q, (a, day, title, words, dateline) in REL.items():
    p = PREL[q] = six6(a)
    quote(p, words)
    quote(p, dateline)
    ls = text(p).split("\n")
    k = at(p, "^" + re.escape(words))
    START[q] = max(i for i, l in enumerate(ls[:k]) if l.strip().startswith(title))
    quote(p, title)
    assert k - START[q] < 60, (q, k, START[q], "the title is not at the head of the release")
    S[q] = {"published": day, "title": f"Eni {q} results (press release)", "url": url(a, six(a)), "filed": f"dated {day}", "supports": f"{q} results, operating data, outlook"}
    SIXK[q] = stamp(a)
for k, (a, day, line, what, sup) in PR.items():
    if k == "BOARD22":                            # the statement stands on its own page of the 6-K, below a Board statement of the same day on the dividend
        p, y = six6(a), "Eni: 2022 Consolidated Financial Statements"
        i = at(p, "^" + re.escape(y))
        line = next(l for l in text(p).split("\n")[i:i + 12] if "16 March 2023" in l or "March 16, 2023" in l)
    quote(six6(a), line)
    S[k] = {"published": after(day), "title": f"Eni, {what} (press release of {day})", "url": url(a, six(a)),
            "filed": f"dated {day}, no hour given: used from the next trading day", "supports": sup}
    SIXK[k] = stamp(a)
    PR[k] = (a, day, line, what, sup)
for y, a in F20.items():
    raw20 = path(a, "20-F__*.rows.txt")
    P20[y] = clean(raw20, os.path.join(D, "web", f"20f{y}.clean.rows.txt"))
    t = accepted(a)
    day, late = t.date().isoformat(), t.strftime("%H:%M") >= "17:30"
    S[f"20-F {y}"] = {"published": after(day) if late else day, "title": f"Eni 20-F for FY{y}", "url": url(a, raw20),
                      "filed": f"accepted by EDGAR {t:%Y-%m-%d %H:%M} Milan time, " + ("after the 17:30 close" if late else "before the close"),
                      "supports": f"FY{y} history vintage: selected data, statements, segment sales, operating data, risk factors"}
_ord = sorted(S, key=lambda k: S[k]["published"])
ID = {k: f"EN{146 + i}" for i, k in enumerate(_ord)}
assert all(s["published"] <= END for s in S.values()) and "EN146" not in OLD["sources"] and "EN145" in OLD["sources"]
F["sources"].update({ID[k]: S[k] for k in _ord})
F["sixk_accepted"].update({ID[k]: SIXK[k] for k in _ord if k in SIXK})
for y in F20:
    K[y] = ID[f"20-F {y}"]
pub = lambda sid: F["sources"][sid]["published"]

# the hours of the releases: the calendars for 2022 to 2026 give none, so a Friday release's own page
_E = "https://www.eni.com/en-IT/media/press-release/"
WEBS = {"Q4 2021": ("q42021", "18 February 2022 - 7:45 AM CET", _E + "2022/02/eni-fourth-quarter-2021-results.html"),
        "Q1 2022": ("q12022", "29 April 2022 - 7:45 AM CEST", _E + "2022/04/eni-first-quarter-2022-ceo-claudio-descalzi-comments-results.html"),
        "Q2 2022": ("q22022", "29 July 2022 - 7:42 AM CEST", _E + "2022/07/2022-second-quarter-results.html"),
        "Q3 2022": ("q32022", "28 October 2022 - 7:45 AM CEST", _E + "2022/10/2022-third-quarter-results.html"),
        "Q1 2023": ("q12023", "28 April 2023 - 7:45 AM CEST", _E + "2023/04/eni-first-quarter-2023-results.html"),
        "Q2 2023": ("q22023", "28 July 2023 - 7:45 AM CEST", _E + "2023/07/eni-first-half-2023-ceo-claudio-descalzi-comments-results.html"),
        "Q3 2023": ("q32023", "27 October 2023 - 7:45 AM CEST", _E + "2023/10/eni-results-third-quarter-2023.html"),
        "Q4 2023": ("q42023", "16 February 2024 - 7:45 AM CET", _E + "2024/02/eni-fourth-quarter-and-2023-full-year-results-ceo-claudio-descalzi-comments-results.html"),
        "Q2 2024": ("q22024", "26 July 2024 - 7:30 AM CEST", _E + "2024/07/2024-second-quarter-results.html"),
        "Q3 2024": ("q32024", "25 October 2024 - 7:31 AM CEST", _E + "2024/10/2024-third-quarter-results.html"),
        "Q2 2025": ("q22025", "25 July 2025 - 7:30 AM CEST", _E + "2025/07/2025-second-quarter-results.html"),
        "Q3 2025": ("q32025", "24 October 2025 - 7:31 AM CEST", _E + "2025/10/2025-third-quarter-results.html"),
        "Q1 2026": ("q12026", "24 April 2026 - 7:32 AM CEST", _E + "2026/04/2026-first-quarter-results.html"),
        "Q3 2026": ("q32026", "23 October 2026 - 7:29 AM CEST", _E + "2026/10/2026-third-quarter-results.html")}
HOUR = {}
for q, (a, day, *_) in REL.items():
    friday = after(day) > (dt.date.fromisoformat(day) + dt.timedelta(days=2)).isoformat()
    assert friday == (q in WEBS), (q, day)
    HOUR[q] = (f"public by that day's Milan close: the release's page on eni.com shows '{quote(os.path.join(D, 'web', WEBS[q][0] + '.rows.txt'), WEBS[q][1])}'" if friday
               else "no hour given: used from the next trading day")
assert [q for q in HOUR if "public by" not in HOUR[q]] == ["Q4 2022", "Q1 2024", "Q4 2024", "Q1 2025", "Q4 2025", "Q2 2026"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 20-F, three years each, the latest first
# ══════════════════════════════════════════════════════════════════
OP, TOTAL, SPEC20, NET20 = {}, {}, {}, {}
for v in F20:
    p, ys = P20[v], range(v, v - 3, -1)
    s = at(p, r"^PROFIT( \(LOSS\))? BEFORE INCOME TAXES \|", at(p, r"^Earnings( \(loss\))? per share \(€ per share\)") - 12)      # the profit and loss account
    lo = max(i for i, l in enumerate(text(p).split("\n")[:s]) if l.startswith("Sales from operations |"))
    r2 = [float(x.strip().replace(",", "")) for x in text(p).split("\n")[lo].split("|")[1:]][::2]      # each year beside its sales to related parties
    quote(p, text(p).split("\n")[lo])
    rev = row(p, r"SALES FROM OPERATIONS", 3, at(p, r"^SALES FROM OPERATIONS \|"))
    assert r2 == list(rev), (v, r2, rev)
    pre, tax = row(p, r"PROFIT( \(LOSS\))? BEFORE INCOME TAXES", 3, s), row(p, r"Income taxes", 3, s)
    net, e = row(p, r"Attributable to Eni", 3, s), row(p, r"Diluted", 3, s)
    sh = [round(x / 1e6, 1) for x in row(p, r"Weighted average number of shares used for diluted earnings( \(loss\))? per share", 3)]
    A[(v, "IFRS")] = {y: {"rev": rev[i], "net": net[i], "eps": e[i], "shares": sh[i], "pretax": pre[i], "tax": -tax[i]} for i, y in enumerate(ys)}
    m = sentence(p, rf"In {v}, oil and natural gas production available for sale averaged 1,\d{{3}} KBOE/d \(1,\d{{3}} KBOE/d in {v - 1}\)")
    OP[v] = dict(zip((v, v - 1), (float(x.replace(",", "")) for x in re.findall(r"(1,\d{3}) KBOE", m))))
    TOTAL[v] = dict(zip(ys, e))
    # inventory holding and the identified items each in its own row
    w = at(p, r"^Inventory holding \(gains\) and losses, post tax \|")
    n3, i3, x3, a3 = (row(p, rx, 3, w - 1) for rx in (r"(Net profit \(GAAP measure\)|GAAP net profit \(loss\))", r"Inventory holding \(gains\) and losses, post tax",
                                                     r"Identified net \(gains\) losses, post tax", r"(Adjusted net profit \(Non-GAAP measure\)|Non-GAAP net profit \(loss\))"))
    for j, y in enumerate(ys):
        assert n3[j] == net[j] and abs(n3[j] + i3[j] + x3[j] - a3[j]) < 0.5, (v, y)
        SPEC20[(v, y)], NET20[(v, y)] = -x3[j], net[j]
assert all(A[(v, "IFRS")][y]["eps"] == A[(v - 1, "IFRS")][y]["eps"] and A[(v, "IFRS")][y]["rev"] == A[(v - 1, "IFRS")][y]["rev"]
           for v in F20 for y in (v - 1, v - 2)), "a 20-F restates a year of the one before: decide its text first"

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the encodings of 2008-2021), each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
SALES, PRE = r"Sales from operations", r"PROFIT \(LOSS\) BEFORE INCOME TAXES"
OE, GASR, REFR = r"Hydrocarbon production", r"Worldwide gas sales ?(\(\*\)|⁽\*⁾|\(a\))", r"Total throughputs( on own account)?"
ADJ, NETR = r"Adjusted net profit \(loss\) attributable to Eni['’]s shareholders", r"Net profit \(loss\) attributable to Eni['’]s shareholders"
SPR = r"Exclusion of special items ?(\(a\)|⁽ᵃ⁾)"
# a new gas conversion rate: (its sentence on the rate, its date, its effect, the sentence on the effect); the releases state the effect and print no row without it
GASRATE = {q: (f"Effective January 1, {y}, Eni has updated the conversion rate of gas produced to {n} cubic feet of gas equals 1 barrel of oil", f"{y}-01-01", x,
               rf"The effect of this update on production expressed in boe was {x} kboe/d for the {w}")
           for q, y, n, x, w in (("Q3 2022", 2022, "5,263", 8, "third quarter"), ("Q4 2022", 2022, "5,263", 8, "fourth quarter"),
                                 ("Q3 2023", 2023, "5,232", 5, "third quarter"), ("Q4 2023", 2023, "5,232", 5, "fourth quarter"))}
# the company's own growth net of price effects, beside the printed volumes (shown, not used, like every such figure of 2017-2021)
NETPRICE = {"Q4 2021": r"up 2\.7% net of price effects compared to the fourth quarter of 2020",
            "Q2 2026": r"Underlying production, net of price effects, grew by a robust 11% y-o-y to 1\.79 mln boe/d",
            "Q3 2026": r"a robust underlying production growth of 7% compared to 3Q .25, net of price effects"}
PLEN = "Plenitude has been accounted for as discontinued operation ex IFRS 5 in the Group consolidated statutory accounts because it represents a major business line"
SPEC, NETQ = {}, {}


def print_facts(q):
    a, day, *_ = REL[q]
    p, s, nq, fy, sid = PREL[q], START[q], int(q[1]), int(q[3:]), ID[q]
    pl = at(p, r"^GROUP PROFIT AND LOSS ACCOUNT", s)          # the segments print sales of their own from 2025, so sales come from the profit and loss account
    disc = fy == 2026                                          # Plenitude is a discontinued operation from the Q1 2026 release
    assert disc == any(l == "DISCONTINUED OPERATIONS" for l in text(p).split("\n")[pl:]), q
    rev, pre = quarter(p, SALES, pl), quarter(p, PRE, pl)
    e = quarter(p, r"[-–] ?diluted", pl, 1 if disc else 0)
    ea, oe, gs, ref = quarter(p, ADJ, s), quarter(p, OE, s), quarter(p, GASR, s), quarter(p, REFR, s)
    n = at(p, r"^Weighted average number of shares outstanding", pl)
    shares = quarter(p, r"[-–] ?diluted", n)[0]
    assert 2900 < shares < 3600, (q, shares)
    cap = quarter(p, r"Capital expenditures?", s, sign=-1)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    note = f"{oe[0]:,.0f} vs {oe[1]:,.0f} thousand barrels of oil equivalent a day"
    ls = text(p).split("\n")[s:]
    if q in GASRATE:
        words, since, x, rx = GASRATE[q]
        quote(p, words)
        sentence(p, rx, s)
        note += f", as published; the gas conversion rate updated on {since} adds {x} of them"
    else:
        assert not any("effect of this update" in l for l in ls), q
    if q in NETPRICE:
        note += f"; {'+' + re.search(r'[0-9.]+(?=%)', sentence(p, NETPRICE[q], s)).group(0)}% net of price effects, the company's own figure, shown only"
    else:
        assert not any(re.search(r"(?i)production.{0,60}net of price", l) for l in ls), q
    pure = [quarter(p, rx, s) for rx in (r"Throughputs in Italy( on own account)?", r"Throughputs in the rest of World( on own account)?")]
    assert all(abs(ref[i] - pure[0][i] - pure[1][i]) < 0.021 for i in (0, 1)), (q, ref, pure)
    assert not any("DNOC Refining 20%" in l for l in ls), q
    d = dt.date.fromisoformat(day)
    P = {"quarter": q, "fy": fy, "q": nq, "published": day, "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": HOUR[q],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "gas_bcm": gs[0], "gas_prior_bcm": gs[1], "ref_mt": ref[0], "ref_prior_mt": ref[1]},
         "sales_note": f"sales from operations €{rev[0]:,.0f}M vs €{rev[1]:,.0f}M" + (" (continuing operations: Plenitude is a discontinued operation)" if disc else ""),
         "pretax_margin_note": f"profit before income taxes {mln(pre[0])} vs {mln(pre[1])}", "production_note": note,
         "eps_q": e[0], "eps_q_prior": e[1],
         "eps_note": f"the company's adjusted net result (before inventory holding gains or losses and special items) {mln(ea[0])} vs {mln(ea[1])}, shown only",
         "diluted_shares_m": shares, "capex_note": f"€{-cap[0]:,.0f}M vs €{-cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({'February' if nq == 3 else NEXT[nq]})",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "gas_pct": pct(gs[1], gs[0]), "refining_pct": pct(ref[1], ref[0])}
    if disc:
        quote(p, PLEN if q != "Q3 2026" else "Completed the agreement with Ares to establish joint control over Plenitude")
        tot = quarter(p, r"[-–] ?diluted", pl)
        whole = [y[:2] for x, y, l in rows(p, SALES, s) if len(x) == 1 and len(y) >= 2 and y[0] > rev[0]]
        P["eps_note"] += (f", with Plenitude; the quarter's net profit per share is {eur(e[0])} vs {eur(e[1])} from continuing operations, {eur(tot[0])} vs {eur(tot[1])} with Plenitude; "
                          f"no document to date restates FY2025's €0.78 without Plenitude")
        P["sales_with_plenitude_m"] = list(whole[0])
    if nq == 4:
        r, t, x, o = year(p, SALES, pl), year(p, PRE, pl), year(p, r"Income taxes", pl), year(p, OE, s)
        ye, w = year(p, r"[-–] ?diluted", pl), year(p, r"[-–] ?diluted", n)
        adj = at(p, r"^[^|]*\| *" + ADJ + r" \|", s)          # the group's own table runs from the net profit over the items to the adjusted figure
        nr = max(i for i, l in enumerate(text(p).split("\n")[:adj]) if re.search(r"^[^|]*\| *" + NETR + r" \|", l))
        assert adj - nr == 3, (q, nr, adj)
        n2, sp = year(p, NETR, nr), year(p, SPR, nr)
        SPEC[fy], NETQ[fy] = -sp[1], n2[1]                      # the company's own net sum of special items after tax for the year
        rel, y2 = f"{q} release", f"FY{fy % 100:02d}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": ye[1], "revenue_eur_b": r[1] / 1000, "diluted_shares_m": w[1],
            "normalization_note": f"{y2} {eur(ye[1])} net profit per share, fully diluted, from the {rel}",
            "pretax_margin": round(t[1] / r[1] * 100, 2),
            "pretax_margin_note": f"{y2} profit before income taxes {mln(t[1])} / sales from operations €{r[1]:,.0f}M ({rel})",
            "sales_growth": pct(r[0], r[1]), "production_pct": pct(o[0], o[1]),
            "production_note": f"{o[1]:,.0f} thousand barrels of oil equivalent a day vs {o[0]:,.0f}, {rel}",
            "tax_rate": round(-x[1] / t[1], 4),
            "tax_note": f"{y2} effective rate: income taxes {mln(-x[1])} / profit before income taxes {mln(t[1])}", "eps_basis": ""}
        prior = A[(fy - 1, "IFRS")][fy - 1]            # the year before is the last 20-F's, unchanged: nothing to restate
        assert (r[0], t[0], ye[0]) == (prior["rev"], prior["pretax"], prior["eps"]), (q, r, t, ye, prior)
    return P


PRINTS = [print_facts(q) for q in REL]
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. The one-off test of each year, on the figures of each filing that reports the year and lists its items (€M after tax; + is a benefit)
# ══════════════════════════════════════════════════════════════════
charge_fails, benefit_fails = b["charge_fails"], b["benefit_fails"]
KEEP = lambda n, x: n > 0 and not charge_fails(n, x) and not benefit_fails(n, x)
TESTS = [{"fy": y, "source": ID[f"Q4 {y}"], "net_m": NETQ[y], "special_items_m": SPEC[y], "kept": KEEP(NETQ[y], SPEC[y])} for y in NETQ]
TESTS += [{"fy": y, "source": K[v], "net_m": NET20[(v, y)], "special_items_m": SPEC20[(v, y)], "kept": KEEP(NET20[(v, y)], SPEC20[(v, y)])} for v, y in SPEC20]
for z in TESTS:                                   # 2019 and 2020 stay out on every filing that lists them; 2021 to 2025 pass on every one
    assert z["kept"] == (z["fy"] >= 2021), z
F["one_off_tests"] += sorted(TESTS, key=lambda z: (pub(z["source"]), z["fy"]))
F["one_off_after_tax_m"].update({str(y): float(x) for y, x in SPEC.items()})
F["total_eps_by_20f"].update({str(v): {str(y): x for y, x in sorted(t.items())} for v, t in TOTAL.items()})

# ══════════════════════════════════════════════════════════════════
# 5. The year as the statements the Board approves in March change it before the 20-F
# ══════════════════════════════════════════════════════════════════
for key, fy in (("BOARD21", 2021), ("BOARD22", 2022), ("BOARD23", 2023), ("BOARD24", 2024), ("BOARD25", 2025)):
    p, sid, y2 = six6(PR[key][0]), ID[key], f"FY{fy % 100:02d}"
    lo = at(p, "^" + re.escape(PR[key][2]))
    c = lambda rx: next(y[:2] for x, y, l in rows(p, rx, lo) if len(y) == 2 and quote(p, l))
    r, t, x, e = c(SALES), c(PRE), c(r"Income taxes"), c(r"[-–] ?diluted")
    c0, f0 = A[(fy, "IFRS")][fy], next(z for z in PRINTS if z["quarter"] == f"Q4 {fy}")["fy_actual"]
    assert (e[0], t[0], -x[0]) == (c0["eps"], c0["pretax"], c0["tax"]), (key, e, r, t, x, c0)
    assert r[0] == (132265 if fy == 2022 else c0["rev"]), (key, r, c0)             # the 20-F for FY2022 prints €132,512M
    if fy == 2025:                                # 'Confirmed the 2025 preliminary results': nothing to recast
        quote(p, "Confirmed the 2025 preliminary results published in the press release issued on February 26, 2026")
        assert (f0["eps_normalized"], f0["revenue_eur_b"], f0["tax_rate"]) == (e[0], r[0] / 1000, round(-x[0] / t[0], 4))
        continue
    src = F["sources"][sid]["title"].split(" (")[0].replace("Eni, ", "")
    F["recasts"].append({"fy": fy, "published": pub(sid), "source": sid, "eps_normalized": e[0], "revenue_eur_b": r[0] / 1000,
                         "normalization_note": f"{y2} {eur(e[0])} net profit per share, fully diluted, as approved by the Board ({src})", "pretax_margin": round(t[0] / r[0] * 100, 2),
                         "pretax_margin_note": f"{y2} profit before income taxes {mln(t[0])} / sales from operations €{r[0]:,.0f}M ({src})",
                         "tax_rate": round(-x[0] / t[0], 4), "tax_note": f"{y2} effective rate: income taxes {mln(-x[0])} / profit before income taxes {mln(t[0])} ({src})", "eps_basis": ""})
assert [z["published"] for z in F["recasts"]] == sorted(z["published"] for z in F["recasts"])

# ══════════════════════════════════════════════════════════════════
# 6. Production outlooks, display only
# ══════════════════════════════════════════════════════════════════
G = [("PLAN22", 2022, r"Production: growing at average of 3% per year \(1\.7Mboe/d in 2022; 1\.66Mboe/d in 1Q22\) to a plateau of around 1\.9Mboe/d in 2025"),
     ("20-F 2021", 2022, r"In 2022, we expect production to be flat year-over-year"),
     ("Q1 2022", 2022, r"Hydrocarbon production is confirmed as expected at 1\.7 million boe/d at the Company.s price deck of 80 \$/bbl in 2022"),
     ("Q2 2022", 2022, r"Hydrocarbon production is expected at 1\.67 million boe/d, in line with previous guidance of 1\.7 million boe/d adjusted for force majeure effects and at the Company.s updated price deck of 105 \$/bbl"),
     ("Q3 2022", 2022, r"hydrocarbon production is expected at 1\.63 million boe/d, in line with previous guidance of 1\.67 million boe/d once adjusted for worsening force majeure impact mainly related to Nigeria"),
     ("PLAN23", 2023, r"Eni expects a production growth CAGR of 3-4% over the 4-year plan period"),
     ("20-F 2022", 2023, r"expect hydrocarbons production to achieve 1\.63-1\.67 million boe/d \(slightly lower on an available-for-sale basis\), projecting a small increase compared to the 2022 production level"),
     ("Q1 2023", 2023, r"Hydrocarbon production for 2023 is confirmed in the range of 1\.63-1\.67 million boe/d at the Company.s price scenario of \$85/bbl"),
     ("Q2 2023", 2023, r"Hydrocarbon production for 2023 is confirmed in the range of 1\.63-1\.67 mln boe/d in a price scenario of \$80/bbl"),
     ("Q3 2023", 2023, r"2023 guidance for hydrocarbon production is narrowed to between 1\.64-1\.66 mln boe/d"),
     ("PLAN24", 2024, r"Upstream production is expected to grow by an underlying 3-4% CAGR through 2027, extending by a further year the growth rate of last year.s Plan, with a reported growth of 2% after the effect of net portfolio activity"),
     ("Q1 2024", 2024, r"full-year hydrocarbon production is confirmed in a range of 1\.69 - 1\.71 mln boe/d at the revised Brent price of 86 \$/bbl"),
     ("Q2 2024", 2024, r"full-year hydrocarbon production is expected towards the top of the anticipated range of 1\.69 - 1\.71 mln boe/d at the forecast Brent price of 86 \$/bbl"),
     ("Q3 2024", 2024, r"full-year hydrocarbon production is expected at around 1\.70 mln boe/d at the forecast average Brent price of 83 \$/bbl"),
     ("PLAN25", 2025, r"Reported production, after the effects of portfolio management and high-grading transactions will be between 2-3% per annum"),
     ("Q1 2025", 2025, r"Oil and gas production is still expected at 1\.7 mln boe/d, assuming a FY Brent price of 65 \$/bbl"),
     ("Q2 2025", 2025, r"Continue to expect oil and gas production at 1\.7 mln boe/d, in line with original assumptions"),
     ("Q3 2025", 2025, r"Raising our expected oil and gas production guidance for 2025 to a 1\.71-1\.72 mln boe/d range, implying a Q4 level of around 1\.8 mln boe/d"),
     ("PLAN26", 2026, r"Reported production is expected to grow by 3-4% per annum"),
     ("Q2 2026", 2026, r"FY.26 underlying oil & gas production growth is now expected to be around 5%, compared with the previously announced 3–4% target range"),
     ("Q3 2026", 2026, r"FY.26 underlying oil & gas production growth is raised to a range of 6-7%")]
for w, fy, rx in G:
    f, doc, lo = ((P20[int(w[5:])], f"20-F for FY{w[5:]}", 0) if w.startswith("20-F") else (PREL[w], f"{w} release", START[w]) if w in REL
                  else (six6(PR[w][0]), f"press release of {PR[w][1]}", 0))
    F["guides"].append({"fy": fy, "published": pub(ID[w]), "source": ID[w], "doc": doc, "production_quote": sentence(f, rx, lo)})
assert [z["published"] for z in F["guides"]] == sorted(z["published"] for z in F["guides"])

# ══════════════════════════════════════════════════════════════════
# 7. History vintages, the ten fiscal years to the latest one
# ══════════════════════════════════════════════════════════════════
BIZ = {y: "engages in the exploration and production of oil and natural gas, processing, transportation and refining of crude oil, transport of natural gas, storage and distribution of petroleum products and the production of "
          "base chemicals, plastics, and elastomers" for y in F20}
_V = "The price of crude oil has a history of volatility because, like other commodities, it is influenced by the ups and downs in the economic cycle and "
_L = "Lower hydrocarbon prices from one year to another negatively affect the Group’s consolidated results of operations and cash flow"
_M = "Lower hydrocarbon prices negatively affect the Group’s consolidated results of operations and cash flow"
PRICE = {2021: _V + "several other macro-variables that are beyond management’s control.|" + _L, 2022: _V + "several other macro-variables that are beyond management’s control.|" + _L,
         2023: _V + "by several macro-variables that are beyond management’s control.|" + _L,
         2024: "Eni is primarily in a commodities business that by nature is exposed to the price volatility of the relevant commodities.|" + _M,
         2025: "Eni is primarily in a commodities business that has a history of price volatility.|" + _M}
COMP = {y: "There is strong competition worldwide, both within the oil industry and with other industries, to supply energy and petroleum products to the industrial, commercial" + ("" if y == 2021 else ",")
           + " and residential energy markets" for y in F20}
_G = ("are expected to bring about a gradual reduction in the use of fossil fuels over the medium to long-term, notably through the diversification of the energy mix, likely reducing local demand for fossil fuels and "
      "negatively affecting global demand for oil and natural gas")
_H = ("could negatively affect our investment returns, make our hydrocarbon-based products more expensive or less competitive, lengthen project implementation times, and reduce demand for hydrocarbons, as well as shift "
      "hydrocarbon demand toward relatively lower-carbon alternatives")
GH = {2021: _G, 2022: _G, 2023: _H, 2024: _H, 2025: _H}
_R = "Rising concerns about climate change and the effects of the energy transition could lead to a decline in demand for hydrocarbons and potentially lower prices"
MORE = {2021: None, 2022: None, 2023: None, 2024: _R, 2025: _R}
EV = {y: "mass adoption of electric vehicles trigger a structural decline in worldwide demand for oil and natural gas" for y in F20}
CLOUDQ = "The adoption of new technologies, such as the Internet of Things (IoT) or the migration to the cloud"
CLOUDN = {2021: 1, 2022: 1, 2023: 5, 2024: 5, 2025: 5}
STATIONS = {2021: "4,078", 2022: "4.003", 2023: "3,976", 2024: "3,925", 2025: "3,982"}
_N = ("Exploration & Production", "Global Gas & LNG Portfolio")
_T = ("Exploration & Production", "Global Gas & LNG Portfolio and Power", "Enilive and Plenitude", "Refining and Chemicals")
NAMES = {2021: _N + ("Refining & Marketing and Chemicals", "Plenitude & Power"), 2022: _N + ("Refining & Marketing and Chemicals", "Plenitude & Power"),
         2023: _N + ("Enilive, Refining and Chemicals", "Plenitude & Power"), 2024: _T, 2025: _T}
DIV = {2021: 0.86, 2022: 0.88, 2023: 0.94, 2024: 1.00, 2025: 1.05}
X15 = b["PLAIN"]
OUTX = {v: {y: z for y, z in ((2015, X15), (2016, b["X16"]), (2019, b["X19"]), (2020, EXCL[2016](-2.42, -8635, 6940))) if v - 9 <= y} for v in F20}
# the words of the live themes that name no oil and gas producer (CLOUD apart: 'cloud_quote'); no 20-F or release contains one
WORD = {"ECOMMERCE": r"(?i)e-?commerce", "STREAMING": r"(?i)\bstreaming\b", "CRYPTO": r"(?i)crypto|bitcoin|blockchain",
        "GENAI": r"(?i)generative (AI|art)|\bgen ?AI\b|chatgpt|large language", "GLP1": r"(?i)\bGLP-?1|obesity|semaglutide"}
for v in F20:
    p, ys = P20[v], range(v - 9, v + 1)
    e, r, s = ({y: latest(y, v, k) for y in ys} for k in ("eps", "rev", "shares"))
    x_ = OUTX[v]
    assert all(e[y][0] > 0 for y in ys if y not in x_) and all(y in ys for y in x_)
    c = A[(v, "IFRS")][v]
    cf = at(p, r"^Dividends paid to Eni[’']s shareholders \|")
    dv = -row(p, r"Dividends paid to Eni[’']s shareholders", 3, cf)[0]
    bl = next(l for l in text(p).split("\n")[cf:cf + 12] if re.match(r"(Acquisition|Purchase) of treasury shares \|", l))
    bb = float(re.sub(r"[(),]", "", quote(p, bl).split(" | ")[2 if "| (26) |" in bl else 1]))      # '(26)' is the note
    assert bb == {2021: 400, 2022: 2400, 2023: 1803, 2024: 2012, 2025: 1896}[v], (v, bl)
    cl = next(l for l in text(p).split("\n")[cf:cf + 40] if l.startswith("Cash and cash equivalents - end of the year"))
    cash = float(quote(p, cl).split(" | ")[2].replace(",", ""))
    op = at(p, r"^Capital expenditures \| \(")            # the summary of the cash flow in Item 5, below the operating cash flow
    ocf, cap = row(p, r"Net cash provided by operating activities", 3, op - 1)[0], abs(row(p, r"Capital expenditures", 3, op)[0])
    assert 0 < cap < ocf
    seg0 = at(p, r"^SALES FROM OPERATIONS \|") - 7
    groups = []
    for name in NAMES[v]:
        z = row(p, re.escape(name), 3, seg0)
        groups.append([name, z[0] / 1000, pct(z[1], z[0])])
    assert quote(p, text(p).split("\n")[at(p, r"^Dividend per share \|")]).startswith(f"Dividend per share | (€ per share) | {DIV[v]:.2f} |"), v
    yy = f"FY{v % 100:02d}"
    pl = quote(p, PRICE[v].split("|")[0]) + " " + quote(p, PRICE[v].split("|")[1])
    gh = quote(p, GH[v])
    t = text(p)
    assert not any(re.search(rx, t) for rx in WORD.values()), [(k, re.search(rx, t)) for k, rx in WORD.items()]
    assert len(re.findall(r"(?i)\bcloud\b", t)) == CLOUDN[v], (v, len(re.findall(r"(?i)\bcloud\b", t)))
    sentence(p, rf"As of December 31, {v}, (Eni|Enilive).s retail network in Italy consisted of {re.escape(STATIONS[v])} service stations")
    F["history_vintages"].append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({z[1] for d in (e, r, s) for z in d.values()}, key=lambda t: -int(t[2:])))),
        "company": "Eni S.p.A.", "exchange": "Borsa Italiana", "listed_symbol": "ENI", "fy_label": yy,
        "why": (f"Eni '{quote(p, BIZ[v])}'; '{pl}'; '{quote(p, COMP[v])}'; and among its risk factors, climate rules '{gh}' (its own 20-F for FY{v}): earnings that move with the "
                "commodity cycle, by the company's own account"),
        "theme_words": {"ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "crypto", "GENAI": "generative AI", "GLP1": "GLP-1"},
        "cloud_quote": quote(p, CLOUDQ), "cloud_uses": CLOUDN[v],
        "transition": {"doc": f"20-F for FY{v}", "risk_quote": gh, "more": quote(p, MORE[v]) if MORE[v] else None},
        "ev": {"doc": f"20-F for FY{v}", "risk_quote": quote(p, EV[v]), "stations": f"{STATIONS[v].replace('.', ',')} service stations in Italy at the end of {v}"},
        "eps_normalized": {str(y): z[0] for y, z in e.items() if y not in x_}, "eps_sources": {str(y): z[1] for y, z in e.items()},
        "eps_excluded": {str(y): z for y, z in x_.items()}, "eps_reported": {str(y): e[y][0] for y in x_},
        "revenue_eur_b": {str(y): z[0] / 1000 for y, z in r.items()}, "revenue_sources": {str(y): z[1] for y, z in r.items()},
        "diluted_shares_m": {str(y): z[0] for y, z in s.items()}, "shares_sources": {str(y): z[1] for y, z in s.items()},
        "eps_basis": "", "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(c["pretax"] / c["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{yy} profit before income taxes {mln(c['pretax'])} / sales from operations €{c['rev']:,.0f}M (20-F for FY{v})",
        "prev_fy_sales_growth": pct(A[(v, "IFRS")][v - 1]["rev"], c["rev"]), "prev_fy_production_pct": pct(OP[v][v - 1], OP[v][v]),
        "prev_fy_production_note": f"{OP[v][v]:,.0f} thousand barrels of oil equivalent a day available for sale vs {OP[v][v - 1]:,.0f}, 20-F for FY{v}",
        "tax_rate": round(c["tax"] / c["pretax"], 4),
        "tax_note": f"{yy} effective rate: income taxes {mln(c['tax'])} / profit before income taxes {mln(c['pretax'])} (20-F for FY{v})",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": yy, "fcf_note": f"operating cash flow €{ocf:,.0f}M less capital expenditures €{cap:,.0f}M",
        "cash_b": round(cash / 1000, 3), "cash_return_text": f"€{bb:,.0f}M of purchases of treasury shares and €{dv:,.0f}M of dividends paid to Eni's shareholders in {yy}",
        "business_line": ", ".join(NAMES[v]),
        "normalization": (f"reported net profit per share, fully diluted, each year from the latest 20-F that reports it, IFRS throughout: {v - 9}-{v} without the operations discontinued in those years, exploration on the "
                          "successful-effort method; the company's adjusted net profit also leaves out inventory holding gains and losses, which recur every year, so it is not used; "
                          + "; ".join(f"FY{y % 100:02d} {eur(e[y][0])} is excluded: {z}" for y, z in x_.items())),
        "groups": groups, "groups_basis": f"{yy} sales from operations, inter-segment sales included (20-F for FY{v}; corporate and other activities and eliminations not shown)",
        "dividend_annual": DIV[v], "dividend_note": f"the FY{v} dividend, €{DIV[v]:.2f} (20-F for FY{v})"})
for q in REL:
    t = "\n".join(text(PREL[q]).split("\n")[START[q]:START[q] + 1500])
    for k, rx in {**WORD, "CLOUD": r"(?i)\bcloud\b"}.items():
        assert not re.search(rx, t), (q, k, re.search(rx, t))

# the year's dividend: from 2022 the shareholders' meeting resolves the whole year's amount and its four payments, so the rate changes with that
# resolution (the r2 dividend rule); what a plan proposes in February or March does not count, as in 2013-2021. An extraordinary dividend is no part of the rate
for w, x, rx, how in (("Q4 2021", 0.86, r"Confirmed the 2021 dividend proposal already disclosed to the market of €0\.86 per share", "the FY2021 dividend"),
                      ("AGM22", 0.88, r"to approve the distribution of €0\.88 in tranches of equal amount in September 2022, November 2022, March 2023 and May 2023 by way of and in place of the payment of the dividend for the year 2022", "the FY2022 dividend"),
                      ("AGM23", 0.94, r"to approve the distribution by way of and in place of the payment of the dividend for the year 2023 of €0\.94 per share in tranches", "the FY2023 dividend"),
                      ("AGM24", 1.00, r"to approve the distribution for and in place of the payment of the dividend relating to financial year 2024 of a sum of € 1 per share in tranches of an equal amount \(€ 0\.25 per share\)", "the FY2024 dividend"),
                      ("AGM25", 1.05, r"to approve the distribution for and in place of the payment of the dividend relating to financial year 2025 of a sum of € 1\.05 per share in tranches", "the FY2025 dividend"),
                      ("AGM26", 1.10, r"to approve the distribution for and in place of the payment of the dividend relating to financial year 2026 of a sum of € 1\.1 per share in tranches", "the FY2026 dividend")):
    f, doc, lo = (PREL[w], f"{w} release", START[w]) if w in REL else (six6(PR[w][0]), f"press release of {PR[w][1]}", 0)
    F["dividends"].append({"published": pub(ID[w]), "source": ID[w], "annual": x, "note": f"{how} ({doc}: '{sentence(f, rx, lo)}')"})

# ══════════════════════════════════════════════════════════════════
# 8. Company matters, text only: from the first Eni document used that states them until the next 20-F, the latest statement of each
# ══════════════════════════════════════════════════════════════════
BB, SH, OPL, AO, RE, NW, TX, NP, UK, EL, CH, ID_, RU, VE, XD, PO = (
    "share buyback", "dividend", "block OPL 245, Nigeria", "Angola", "Plenitude", "Norway", "windfall taxes", "Neptune", "United Kingdom", "Enilive", "chemicals", "Indonesia and Malaysia", "Russian gas", "Venezuela",
    "extraordinary dividend", "portfolio")
M = [(NW, "Q4 2021", r"Floated about 12\.7% interest \(including the greenshoe option\) in the Vår Energi venture on the Norwegian stock exchange"),
     (RE, "Q4 2021", r"Started the listing process for Plenitude, newly created entity comprising renewable generation, customers and e-mobility"),
     (SH, "PLAN22", r"The annual total dividend is raised to €0\.88 per share from €0\.86, based on the 2022 Brent Reference between \$80/bbl to \$90/bbl"),
     (RE, 2021, r"In 2022, we are planning to divest a minority stake in Plenitude though an initial public offering of share and the listing at the Italian stock exchange"),
     (RU, 2021, r"The Group has announced the intention to divest its interest in the Blue Stream joint operation which manages the gas pipeline that transports natural gas produced in Russia to Turkey through the Black Sea"),
     (OPL, 2021, r"The acquisition of the OPL 245 property made by Eni in 2011 is the subject of certain judicial proceedings"),
     (AO, "Q1 2022", r"In March, Eni signed an agreement with BP to establish a financially independent, equally-owned joint venture in Angola, Azule Energy"),
     (BB, "BUYBACK22", r"has approved measures to execute the buyback program for an outlay of minimum €1\.1 billion, that can be increase for a maximum amount of €2\.5 billion according to the Brent price scenario"),
     (RE, "Q2 2022", r"given market condition, the IPO has been postponed but remains our intention"),
     (TX, "Q2 2022", r"a charge relating to an Italian windfall tax levied on energy companies for fiscal year 2022 enacted by Law 51/2022"),
     (BB, "Q2 2022", r"the buy-back commitment has been raised by €1\.3 billion to €2\.4 billion"),
     (AO, "Q3 2022", r"In August, Azule Energy, the equally-owned joint venture between bp and Eni started operations"),
     (TX, "Q3 2022", r"the Italian operations incurred a net loss of about €1 billion mainly due to the accrued windfall tax for the energy sector"),
     (BB, "Q4 2022", r"In November, Eni completed the announced buy-back program of €2\.4 bln, repurchasing 196 mln shares"),
     (SH, "PLAN23", r"In line with the policy the 2023 annual dividend is raised to €0\.94 per share, a 7% increase on 2022"),
     (AO, 2022, r"Azule Energy combines both companies. Angolan upstream, LNG and solar businesses and is Angola.s largest independent oil and gas producer"),
     (TX, 2022, r"In Italy, law n\.51 of May 20, 2022, enacted a solidarity contribution for energy companies by establishing a one-off, windfall tax on the profits of those businesses"),
     (OPL, 2022, r"The acquisition of the OPL 245 property made by Eni in 2011 is the subject of certain judicial proceedings"),
     (NP, "NEPTUNE", r"it has reached an agreement to acquire Neptune Energy Group Limited"),
     (BB, "Q2 2023", r"The planned €2\.2 bln share buyback, commenced in May after authorization at the AGM of a total of up to €3\.5 bln"),
     (NP, "Q4 2023", r"In January 2024, the Neptune acquisition was finalized and will contribute to 2024 results"),
     (SH, "PLAN24", r"The proposed 2024 dividend is raised by over 6% to €1\.00 per share, and share buyback set at €1\.1 billion"),
     (NP, 2023, r"At the beginning of 2024, Eni completed the acquisition of the group Neptune Energy with a transaction value of €2 billion"),
     (RE, "Q1 2024", r"In March, Plenitude and Energy Infrastructure Partners \(EIP\) finalized the agreement for EIP to enter Plenitude's share capital through a reserved capital increase of approximately €0\.6 bln"),
     (UK, "Q1 2024", r"Eni reached an agreement on the combination of substantially all its upstream assets in the UK, excluding East Irish Sea assets and CCUS activities with Ithaca Energy"),
     (BB, "Q1 2024", r"the 2024 share buy-back is now expected to be €1\.6 bln, a 45% increase versus the €1\.1 bln guidance"),
     (EL, "KKR", r"Eni and KKR have signed an agreement under which KKR will take a 25% stake in Enilive.s share capital, for a total agreed consideration of €2\.938 billion"),
     (UK, "Q3 2024", r"In October, completed the combination of the upstream assets in the UK, excluding East Irish Sea assets and CCUS activities, with Ithaca Energy plc"),
     (CH, "Q3 2024", r"Eni finalized its transformation, decarbonization and relaunch plan for its chemicals business first announced in March"),
     (BB, "Q3 2024", r"an additional increase in the 2024 share buyback to €2 bln"),
     (SH, "PLAN25", r"Eni intends to raise the 2025 dividend by 5% to €1\.05/share"),
     (ID_, "PLAN25", r"Eni and PETRONAS have announced today a Memorandum of Understanding to progress detailed discussions on establishing a joint venture holding company to oversee selected upstream assets in Indonesia and Malaysia"),
     (UK, 2024, r"In October 2024, we closed the combination of our North Sea oil&gas assets with Ithaca Energy, receiving in exchange a 37% interest in the newly formed entity"),
     (CH, 2024, r"In order to reduce Versalis. exposure to basic chemicals, in October 2024, Eni announced a transformation and relaunch plan"),
     (EL, "Q1 2025", r"30% investment by KKR into Enilive closed, generating €3\.6 bln"),
     (RE, "Q2 2025", r"In June, Eni signed an agreement with Ares Management Alternative Credit funds \(“Ares”\), affiliates of leading global alternative investment manager Ares Management Corporation \(NYSE: ARES\), for the sale of a 20% stake in the share capital of Plenitude"),
     (BB, "Q3 2025", r"Eni is raising its 2025 share buy-back commitment by €0\.3 bln to €1\.8 bln"),
     (RE, "Q4 2025", r"In November, Plenitude closed the 20% equity investment by Ares Alternative Credit funds, affiliates of Ares Management Corporation, for €2 bln"),
     (ID_, "Q4 2025", r"A binding agreement signed with Petronas to establish a jointly-controlled E&P satellite over Indonesia/Malaysia"),
     (RE, "PLENI", r"The aim is to establish a new governance framework based on joint control between Eni and Ares, resulting in the deconsolidation of Plenitude from Eni's financial statements"),
     (SH, "PLAN26", r"For 2026 this means we will propose a dividend of €1\.10, up around 5%, and a share buyback initially set at €1\.5 Bln"),
     (RE, 2025, r"Eni initiated a reorganization of the shareholding structure of its subsidiary Plenitude, involving noncontrolling shareholders Ares Alternative Credit \(affiliates of Ares Management Corporation\) and Energy Infrastructure Partners"),
     (ID_, 2025, r"we signed a binding agreement with Petronas to combine the two shareholders. gas assets in Indonesia/Malaysia"),
     (OPL, 2025, r"In March 2026, Eni signed an agreement between the Federal Government of Nigeria and Eni on the conversion of Oil Prospecting Licence 245 \(OPL 245\)"),
     (RE, "Q1 2026", r"from 1Q 2026, Plenitude has been accounted for as discontinued operation ex IFRS 5 in the Group consolidated statutory accounts because it represents a major business line"),
     (BB, "Q1 2026", r"the proposed share buyback is raised by around 90% to €2\.8 bln"),
     (ID_, "Q2 2026", r"Established Searah JV with Petronas, a regional leader in Southeast Asia.s LNG market"),
     (BB, "Q2 2026", r"increases its distribution policy to €3\.4 bln of share buyback"),
     (XD, "Q2 2026", r"an extraordinary dividend is expected to be defined in October and paid in the fourth quarter"),
     (RE, "Q3 2026", r"Completed the agreement with Ares to establish joint control over Plenitude by means of a non-proportional share capital increase diluting Eni.s interest from 70% to 65%"),
     (BB, "Q3 2026", r"a further increase of 12% in the buyback program to €3\.8 bln"),
     (XD, "Q3 2026", r"Eni has resolved to distribute an extraordinary dividend of €0\.46 per sh\. \(ca\. €1\.3 bln\) in December"),
     (VE, "Q3 2026", r"we signed strategic agreements with PDVSA to revitalize the giant Junin 5 oilfield under revised contractual terms and to export gas from the Perla field")]
new = []
for key, w, rx in M:
    if isinstance(w, int):
        sid, f, doc, lo = K[w], P20[w], f"20-F for FY{w}", 0
    elif w in REL:
        sid, f, doc, lo = ID[w], PREL[w], f"{w} release", START[w]
    else:
        sid, f, doc, lo = ID[w], six6(PR[w][0]), f"press release of {PR[w][1]}", 0
    new.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(f, rx, lo)})
new.sort(key=lambda m: m["published"])
F["company_matters"] += new

# the 20-Fs from FY2019 print no yearly high and low reference prices, so the closes of these years are checked against no document
assert not any(re.search(r"high and low reference prices", text(P20[v])) for v in F20)

# only appended: every earlier fact stands
for k, x in OLD.items():
    if isinstance(x, list):
        assert F[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(F[k][z] == x[z] for z in x), k
    else:
        assert F[k] == x, k
out = dump(F)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("ENI.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(F['prints'])} prints, {len(F['history_vintages'])} vintages, {len(F['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in g["CHECKLIST"].items() if v}
with open(os.path.join(D, "checklist_eni_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
