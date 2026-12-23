#!/usr/bin/env python3
"""
Extend retro/facts/ENI.json (Eni S.p.A., Borsa Italiana: ENI, CIK 1002242) with 2014-2017 from the filings' converted rows.

    python3 -I retro/generators/eni/gen_eni_2014.py DIR [--check]

DIR is the download directory of gen_eni.py and gen_eni_2010.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2014-01-01 --to 2018-01-15 --forms 20-F 20-F/A 6-K 6-K/A
    curl -o DIR/web/q42015.html https://www.eni.com/en-IT/media/press-release/2016/02/eni-fourth-quarter-and-full-year-2015-results.html
    python3 -I retro/tools/html2rows.py DIR/web/q42015.html          # the one Friday release whose calendar line has no footnote; the hour only
gen_eni_2010.py is run in memory up to its output, so every fact of 2008-2013 is read again from its document, and the result must be
the committed 2008-2013 sheet byte for byte (OLD_SHA). The new facts are only appended, with the same readers: each figure from its own
labelled row, every rate computed, every quotation asserted in its own document; DIR/checklist_eni_2014.json is written for verbatim.py.
The 20-F for FY2016 carries zero-width spaces and empty cells: they are removed into DIR/web/20f2016.clean.rows.txt, nothing else is changed.
The 6-K accepted on 2018-01-04 collects December 2017's press releases; only those are read, and each counts from its own dateline.
--check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "06dfee8a9a01e0a0a8652d76017ef8dd65247c7f5a1823cd98f7aa422cebd2ef"
END = "2017-12-31"
with open(os.path.join(HERE, "gen_eni_2010.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
b = {"__file__": os.path.join(HERE, "gen_eni_2010.py"), "__name__": "gen_eni_2010"}
exec(compile(_head, b["__file__"], "exec"), b)
dump, OLD, g = b["dump"], b["F"], b["g"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
g["CHECKLIST"].clear()                            # the checklist of this range only
D, CHECK, OUT, A, K, P20, CLOSE, DAYS, MON, NEXT = (g[k] for k in ("D", "CHECK", "OUT", "A", "K", "P20", "CLOSE", "DAYS", "MON", "NEXT"))
path, text, norm, quote, sentence, pct, at, split_row, row, url, accepted, latest, num, NUM = (g[k] for k in (
    "path", "text", "norm", "quote", "sentence", "pct", "at", "split_row", "row", "url", "accepted", "latest", "num", "NUM"))
after = lambda day: next(d for d in DAYS if d > day)
P1, P2, P3 = "0001311435-", "0001174947-", "0001672764-"
six = lambda a: path(a, "6-K__*.rows.txt")
stamp = lambda a: accepted(a).strftime("%Y-%m-%d %H:%M") + " Milan time"

# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered in the order of the dates they count from
# ══════════════════════════════════════════════════════════════════
YB = "Yesterday, Eni’s Board of Directors approved "
# release: (6-K, date, its opening words, its dateline as printed when that is another line)
REL = {"Q4 2013": (P1 + "14-000003", "2014-02-13", "Rome, February 13, 2014 - Eni, the international oil and gas company, today announces its Group results for the fourth quarter and the full year 2013", None),
       "Q1 2014": (P1 + "14-000007", "2014-04-29", "Rome, April 29, 2014 - Eni, the international oil and gas company, today announces its group results for the first quarter", None),
       "Q2 2014": (P1 + "14-000011", "2014-07-31", "San Donato Milanese, July 31, 2014 - Eni, the international oil and gas company, today announces its group results for the second quarter", None),
       "Q3 2014": (P1 + "14-000015", "2014-10-30", "San Donato Milanese, October 30, 2014 - " + YB + "group results for the third quarter", None),
       "Q4 2014": (P1 + "15-000004", "2015-02-18", "San Donato Milanese, February 18, 2015 - Yesterday Eni’s Board of Directors approved group results for the fourth quarter", None),
       "Q1 2015": (P1 + "15-000008", "2015-04-29", "Rome, April 29, 2015 - Yesterday Eni’s Board of Directors approved group results for the first quarter", None),
       "Q2 2015": (P1 + "15-000012", "2015-07-30", "San Donato Milanese, July 30, 2015 - " + YB + "group results for the second quarter", None),
       "Q3 2015": (P1 + "15-000016", "2015-10-29", YB + "group results for the third quarter", "October 29, 2015"),
       "Q4 2015": (P1 + "16-000020", "2016-02-26", YB + "group results for the fourth quarter and the full year 2015", "February 26, 2016"),
       "Q1 2016": (P1 + "16-000024", "2016-04-29", "Yesterday Eni’s Board of Directors approved group results for the first quarter 2016", "April 29, 2016"),
       "Q2 2016": (P2 + "16-002989", "2016-07-29", YB + "group results for the second quarter and the first half of 2016", "July 29, 2016"),
       "Q3 2016": (P2 + "16-003348", "2016-10-28", YB + "group results for the third quarter and the nine months of 2016", "October 28, 2016"),
       "Q4 2016": (P3 + "17-000027", "2017-03-01", YB + "group results for the full year and the fourth quarter 2016", "March 1, 2017"),
       "Q1 2017": (P2 + "17-000989", "2017-05-10", YB + "group results for the first quarter 2017", "May 10, 2017"),
       "Q2 2017": (P2 + "17-001135", "2017-07-28", YB + "the Group results for the second quarter and the first half 2017", "July 28, 2017"),
       "Q3 2017": (P2 + "17-001468", "2017-10-27", YB + "the Group results for the third quarter and the nine months of 2017", "October 27, 2017")}
F20 = {2013: P1 + "14-000005", 2014: P1 + "15-000006", 2015: P1 + "16-000022", 2016: P2 + "17-000442"}
WORDS = "the company's words on the matter"
# other press releases, none with an hour: from the next trading day. key: (6-K, date, dateline, title, supports)
PR = {"BUYBACK": (P1 + "14-000002", "2014-01-03", "San Donato Milanese, January 3, 2014 - Eni, pursuant to the resolution passed by the Shareholders’ Meeting", "start of the share buyback programme", WORDS),
      "ARCTIC": (P1 + "14-000002", "2014-01-15", "San Donato Milanese, January 15, 2014 - Eni announces that the sale of 60 percent stake held in Arctic Russia", "sale of the interest in Arctic Russia completed", WORDS),
      "ALGERIA": (P1 + "14-000002", "2014-01-16", "Rome, January 16, 2014 - Eni’s Board of Directors today examined the results of forensic audits", "forensic audits on activities in Algeria", WORDS),
      "BOARD13": (P1 + "14-000004", "2014-03-17", "San Donato Milanese (Milan), March 17, 2014 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2013", "FY2013 as approved by the Board"),
      "CEO": (P1 + "14-000009", "2014-05-09", "Rome, May 9, 2014 - Eni’s Board of Directors today appointed Claudio Descalzi as Chief Executive Officer and General Manager", "appointment of the Chief Executive Officer", WORDS),
      "UPDATE14": (P1 + "14-000011", "2014-07-31", "London, July 31, 2014 - Claudio Descalzi, Eni’s CEO, is today updating the financial community on Eni’s medium term strategy", "medium-term strategy update", WORDS),
      "OPL14": (P1 + "14-000014", "2014-09-11", "San Donato Milanese (Milan), September 11, 2014 - In relation to the preliminary investigation launched by the Milan Prosecutor's office", "statement on block OPL 245", WORDS),
      "SAIPEM14": (P1 + "15-000001", "2014-12-11", "San Donato Milanese (Milan), December 11, 2014 - Last July Eni introduced a new organizational structure", "statement on the interest in Saipem", WORDS),
      "SOUTH": (P1 + "15-000001", "2014-12-29", "San Donato Milanese (Milan), December 29, 2014 - Eni entered into an agreement for the sale of its 20% stake in South Stream Transport BV", "sale of the interest in South Stream Transport", WORDS),
      "BOARD14": (P1 + "15-000005", "2015-03-12", "Rome, March 12, 2015 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2014", "FY2014 as approved by the Board"),
      "PLAN15": (P1 + "15-000005", "2015-03-13", "London, March 13, 2015 - Claudio Descalzi, Eni’s CEO, presents today the Company’s 2015-2018 Strategic Plan", "strategic plan", WORDS),
      "ZOHR15": (P1 + "15-000013", "2015-08-30", "San Donato Milanese (Milan), August 30, 2015 - Eni has made a world class supergiant gas discovery at its Zohr Prospect", "Zohr gas discovery, Egypt", WORDS),
      "SAIPEM15": (P1 + "15-000015", "2015-10-27", "San Donato Milanese (Milan), October 27, 2015 - Earlier today, October 27, 2015, Eni SpA (\"Eni\") executed a sale and purchase agreement", "sale of an interest in Saipem", WORDS),
      "SAIPEM16": (P1 + "16-000019", "2016-01-22", "San Donato Milanese (Milan), January 22, 2016 - With reference to the sale and purchase agreement between Eni SpA", "sale of an interest in Saipem completed", WORDS),
      "BOARD15": (P1 + "16-000021", "2016-03-17", "Rome, March 17, 2016 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2015", "FY2015 as approved by the Board"),
      "VERSALIS": (P2 + "16-002854", "2016-06-21", "San Donato Milanese (Milan), 21 June 2016 – Eni announces that the negotiations with the U.S. investment fund SK Capital", "end of the negotiations on Versalis", WORDS),
      "CORAL": (P2 + "16-003444", "2016-11-18", "San Donato Milanese (Milan), 18 November 2016 - Eni's Board of Directors has authorized the investment", "investment in the Coral South project", WORDS),
      "ZOHRBP": (P2 + "16-003444", "2016-11-25", "San Donato Milanese (Milan), November 25, 2016 - Eni has agreed to sell to BP a 10% participating interest", "sale of an interest in the Zohr concession to BP", WORDS),
      "ZOHRRN": (P2 + "17-000002", "2016-12-12", "San Donato Milanese (Milan), 12 December 2016 – Eni has agreed to sell to Rosneft a 30% participating interest", "sale of an interest in the Zohr concession to Rosneft", WORDS),
      "OPL17": (P2 + "17-000273", "2017-02-08", "San Donato Milanese (Milan), 8 February 2017 – With regard to the news reported by the media on the request for trial", "statement on block OPL 245", WORDS),
      "EXXON": (P3 + "17-000027", "2017-03-09", "San Donato Milanese (MI), 9 March 2017 - ExxonMobil and Eni have signed today a sale and purchase agreement", "sale of an interest in Area 4, Mozambique", WORDS),
      "METERS": (P2 + "17-001715", "2017-11-22", "Rome, 22 November 2017 – Eni informs that Rome Prosecutor ordered the preventive seizure", "seizure of measurement devices in the Italian refineries", WORDS),
      "EXXON2": (P2 + "18-000009", "2017-12-13", "San Donato Milanese (Milan), 13 December 2017 – Eni has completed today the sale of a 25 percent indirect interest", "sale of an interest in Area 4, Mozambique, completed", WORDS),
      "TRIAL": (P2 + "18-000009", "2017-12-20", "San Donato Milanese (MI), 20 December 2017 – The Board of Directors of Eni notes the decision made by the preliminary hearing judge", "decision of the preliminary hearing judge on OPL 245", WORDS)}
IR16 = P2 + "16-002989"                   # the 6-K that also holds the interim consolidated report at June 30, 2016: no dateline of its own, so its acceptance
RAW16 = path(F20[2016], "20-F__*.rows.txt")
CLEAN = os.path.join(D, "web", "20f2016.clean.rows.txt")
with open(RAW16, encoding="utf-8") as fh:
    _l = [re.sub(r"\s+", " ", re.sub(r"(\s*\|\s*)+", " | ", x.replace("\u200b", " "))).strip().strip("|").strip() for x in fh.read().split("\n")]
with open(CLEAN, "w", encoding="utf-8") as fh:
    fh.write("\n".join(_l))
S, SIXK, PREL, START = {}, {}, {}, {}
for q, (a, day, line, dateline) in REL.items():
    p = PREL[q] = six(a)
    quote(p, line)
    START[q] = at(p, "^" + re.escape(line))
    if dateline:
        k = max(i for i, l in enumerate(text(p).split("\n")[:START[q]]) if dateline in l)
        assert START[q] - k < 40, (q, "the dateline is not at the head of the release")
        quote(p, dateline)
    S[q] = {"published": day, "title": f"Eni {q} results (press release)", "url": url(a, p), "filed": f"dated {day}", "supports": f"{q} results, operating data, outlook"}
    SIXK[q] = stamp(a)
for k, (a, day, line, what, sup) in PR.items():
    quote(six(a), line)
    S[k] = {"published": after(day), "title": f"Eni, {what} (press release of {day})", "url": url(a, six(a)),
            "filed": f"dated {day}, no hour given: used from the next trading day", "supports": sup}
    SIXK[k] = stamp(a)
for y, a in F20.items():
    raw20 = path(a, "20-F__*.rows.txt")
    P20[y] = CLEAN if y == 2016 else raw20
    t = accepted(a)
    day, late = t.date().isoformat(), t.strftime("%H:%M") >= "17:30"
    S[f"20-F {y}"] = {"published": after(day) if late else day, "title": f"Eni 20-F for FY{y}", "url": url(a, raw20),
                      "filed": f"accepted by EDGAR {t:%Y-%m-%d %H:%M} Milan time, " + ("after the 17:30 close" if late else "before the close"),
                      "supports": f"FY{y} history vintage: selected data, statements, segment sales, operating data, risk factors"}
t = accepted(IR16)
assert t.strftime("%H:%M") < "17:30"
S["INTERIM16"] = {"published": t.date().isoformat(), "title": "Eni interim consolidated report at June 30, 2016 (6-K)", "url": url(IR16, six(IR16)),
                  "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Milan time", "supports": "FY2015 with Versalis back in continuing operations and exploration on the successful-effort method"}
SIXK["INTERIM16"] = stamp(IR16)
_ord = sorted(S, key=lambda k: S[k]["published"])
ID = {k: f"EN{63 + i}" for i, k in enumerate(_ord)}
assert all(s["published"] <= END for s in S.values()) and "EN63" not in OLD["sources"] and "EN62" in OLD["sources"]
F["sources"].update({ID[k]: S[k] for k in _ord})
F["sixk_accepted"].update({ID[k]: SIXK[k] for k in _ord if k in SIXK})
for y in F20:
    K[y] = ID[f"20-F {y}"]
pub = lambda sid: F["sources"][sid]["published"]

# the hours of the releases: Eni's financial calendars, published beforehand
CAL = {"2014": (six(P1 + "14-000002"), "financial calendar of 2014-01-23", "issued in the morning (non-trading hours)"),
       "2015": (six(P1 + "15-000003"), "financial calendar of 2015-01-28", "issued in the morning (non-trading hours)"),
       "2016": (six(P1 + "16-000018"), "financial calendar of 2015-12-22", "issued in the morning (non-trading hours)"),
       "2017": (six(P2 + "17-000107"), "financial calendar of 2017-01-20", "Press Release scheduled for issue before markets open")}
CALROW = {"Q4 2013": "strategy presentation | February 13, 2014*", "Q1 2014": "conference call | April 29, 2014*", "Q2 2014": "conference call | July 31, 2014*",
          "Q3 2014": "conference call | October 30, 2014*", "Q4 2014": "conference call | February 18, 2015*", "Q1 2015": "conference call | April 29, 2015*",
          "Q2 2015": "conference call | July 30, 2015*", "Q3 2015": "conference call | October 29, 2015*", "Q4 2015": "conference call | February 26, 2016",
          "Q1 2016": "conference call | April 29, 2016*", "Q2 2016": "conference call | July 29, 2016*", "Q3 2016": "conference call | October 28, 2016*",
          "Q4 2016": "Press release | March 1, 2017*", "Q1 2017": "conference call | May 10, 2017*", "Q2 2017": "conference call | July 28, 2017*",
          "Q3 2017": "conference call | October 27, 2017*"}
WEB = os.path.join(D, "web", "q42015.rows.txt")
HOUR = {}
for q, (a, day, _, _) in REL.items():
    p, doc, words = CAL[day[:4]]
    quote(p, CALROW[q])
    friday = after(day) > (dt.date.fromisoformat(day) + dt.timedelta(days=2)).isoformat()
    if CALROW[q].endswith("*"):
        quote(p, words)
        HOUR[q] = f"public by that day's Milan close: '{words}' ({doc})" if friday else f"'{words}' ({doc}); used from the next trading day"
    else:                                         # the 2016 calendar's line for this release carries no footnote: the hour is on its own page
        assert friday
        HOUR[q] = f"public by that day's Milan close: the release's page on eni.com shows '{quote(WEB, '26 February 2016 - 7:37 AM CET')}'"
assert [q for q in HOUR if "public by" in HOUR[q]] == ["Q4 2015", "Q1 2016", "Q2 2016", "Q3 2016", "Q2 2017", "Q3 2017"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 20-F, continuing operations
# ══════════════════════════════════════════════════════════════════
OP, TOTAL = {}, {}
for v in F20:
    p, lo, ys = P20[v], at(P20[v], r"^CONSOLIDATED PROFIT STATEMENT DATA"), range(v - 4, v + 1)
    rev = row(p, r"Net sales from continuing operations", 5, lo)
    net = row(p, r"Net profit( \(loss\))? attributable to Eni from continuing operations", 5, lo)
    e = row(p, r"Net profit( \(loss\))? attributable to Eni basic and diluted from continuing operations", 5, lo)
    sh = row(p, r"Weighted average number of ordinary shares outstanding \(fully diluted - shares million\)", 5, lo)
    A[(v, "IFRS")] = {y: {"rev": rev[i], "net": net[i], "eps": e[i], "shares": sh[i]} for i, y in enumerate(ys)}
    s = at(p, r"(?i)^Profit( \(loss\))? before income taxes \|")
    for i, y in enumerate(range(v - 2, v + 1)):
        A[(v, "IFRS")][y]["pretax"] = row(p, r"(?i)Profit( \(loss\))? before income taxes", 3, s)[i]
        A[(v, "IFRS")][y]["tax"] = -row(p, r"Income taxes", 3, s)[i]
    pr = row(p, r"Average daily production of hydrocarbons available for sale \(KBOE/d\)( ?\(\d\))+", 5, lo)
    OP[v] = dict(zip(ys, pr))
    TOTAL[v] = dict(zip(ys, row(p, r"Net profit( \(loss\))? attributable to Eni basic and diluted", 5, lo)))

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the encodings of 2008-2013), each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
def rows(p, rx, s):
    """Every row from line s on whose label cell matches rx: (figures before the label, after it, the line)."""
    for l in text(p).split("\n")[s:]:
        c = [x.strip() for x in l.split("|")]
        k = next((i for i, x in enumerate(c) if re.fullmatch(rx, x)), None)
        if len(c) > 1 and k is not None:
            f = lambda xs: [num(x) for x in xs if NUM.fullmatch(x)]
            yield f(c[:k]), f(c[k + 1:]), l


def quarter(p, rx, nq, fy, s, nth=0):
    """(this quarter, the year-ago quarter). To 2016 'year-ago | previous | quarter | % | label | ...', in a first quarter 'previous | label |
    year-ago | quarter'; from the Q1 2017 release 'previous | label | quarter | year-ago | ...'. A row of another shape is another table."""
    n = 0
    for x, y, l in rows(p, rx, s):
        ok = (len(x) == 1 and len(y) >= 2) if fy == 2017 or nq == 1 else len(x) in (3, 4)
        if ok:
            if n == nth:
                quote(p, l)
                return (y[0], y[1]) if fy == 2017 else (y[1], y[0]) if nq == 1 else (x[2], x[0])
            n += 1
    raise AssertionError((p, rx))


def year(p, rx, s, nth=0):
    """(the year before, the year) of a fourth-quarter release's row."""
    hit = [(y, l) for x, y, l in rows(p, rx, s) if len(x) in (3, 4) and len(y) >= 2][nth]
    quote(p, hit[1])
    return hit[0][:2]


CONT = {"Q4 2013": ("Snam a discontinued operation in 2012", "Snam"), "Q4 2015": ("continuing operations: Saipem and Versalis are discontinued operations", "Saipem and Versalis"),
        "Q1 2016": ("continuing operations: Saipem and Versalis are discontinued operations", "Saipem and Versalis"),
        **{q: ("continuing operations: Saipem was a discontinued operation in 2015", "Saipem") for q in ("Q2 2016", "Q3 2016", "Q4 2016")}}
SALES = r"Net sales from operations( - continuing operations)?"
PRE = r"(?i)Profit( \(loss\))? before income taxes"
OE = r"(Production of oil and natural gas|Hydrocarbon production)( \([ab]\))*"
eur = lambda x: f"€{x:.2f}" if x >= 0 else f"€({-x:.2f})"
mln = lambda x: f"€{x:,.0f}M" if x >= 0 else f"€({-x:,.0f})M"
EXCL = {2014: lambda net, sp: f"its special items after tax, a net charge of {mln(sp)}, exceed its {mln(net)} net profit, and no published figure excludes only them",
        2015: lambda e, net, sp: f"a loss of {eur(e)} a share from continuing operations, and still a loss without the {mln(sp)} of special items after tax; no published figure excludes only them",
        2016: lambda e, net, sp: f"a loss of {eur(e)} a share from continuing operations, and still a loss without the {mln(sp)} of special items after tax; no published figure excludes only them"}
SPEC, NETQ = {}, {}
SHARES = None


def print_facts(q):
    global SHARES
    a, day, _, _ = REL[q]
    p, s, nq, fy, sid = PREL[q], START[q], int(q[1]), int(q[3:]), ID[q]
    if fy == 2017:                                # the key figures stand above the opening words
        s = max(i for i, l in enumerate(text(p).split("\n")[:s]) if REL[q][3] in l)
    rev, pre = quarter(p, SALES, nq, fy, s), quarter(p, PRE, nq, fy, s)
    old = q <= "Q4 2013" and fy == 2013 or fy == 2014 or q in ("Q1 2015", "Q2 2015", "Q3 2015")
    if old:                                       # the reported figure's row, then the adjusted one's
        e, ea = (quarter(p, r"per share \(euro\)", nq, fy, s, n) for n in (0, 1))
        adj = f"{eur(ea[0])} vs {eur(ea[1])}"
        aw = "the company's adjusted net profit per share" + (" from continuing operations" if fy == 2013 else "")
    else:
        ln = [i for i, l in enumerate(text(p).split("\n")) if i > s and re.search(r"\| *[-–] diluted", l)]
        st = ln[0]
        e = quarter(p, r"[-–] diluted", nq, fy, st, 1)                      # the profit and loss account: the total, then continuing operations
        tot = quarter(p, r"[-–] diluted", nq, fy, st)
        ea = quarter(p, r"Adjusted net profit( \(loss\))?( ?\([ab]\))+", nq, fy, s)
        adj = f"{mln(ea[0])} vs {mln(ea[1])}"
        aw = "the company's adjusted net result"
    oe, gs = quarter(p, OE, nq, fy, s), quarter(p, r"(?i)Worldwide gas sales", nq, fy, s)
    ref = quarter(p, r"Refining throughputs on own account|Total throughputs", nq, fy, s)
    sh_rows = [(x, y, l) for x, y, l in rows(p, r"Weighted average number of outstanding shares.*", s)]
    if sh_rows:
        SHARES = quarter(p, r"Weighted average number of outstanding shares.*", nq, fy, s)[0]
        sh_note = ""
    else:                                         # from the Q4 2015 release the count is not printed; no treasury share was bought since
        assert SHARES == 3601.1
        sh_note = "; share count of the Q3 2015 release, the last to print one"
    cap = quarter(p, r"Capital expenditures?( - continuing operations)?( \(d\))?", nq, fy, s)
    assert cap[0] > 0
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    note = f"{oe[0]:,.0f} vs {oe[1]:,.0f} thousand barrels of oil equivalent a day"
    if fy == 2016:                                # a new gas conversion rate from 2016-01-01; the releases state its effect and print no row without it
        quote(p, "From January 1, 2016, as part of a regular reviewing procedure, Eni has updated the conversion rate of gas to 5,458 cubic feet of gas equals 1 barrel of oil")
        assert re.search(r"The effect of this update on production expressed in boe for the [a-z ]+(quarter|quarter and [a-z ]+)( of)? 2016 was 5 kboe/d", norm(text(p))), q
        quote(p, "2016 was 5 kboe/d")
        note += ", as published; the gas conversion rate updated on 2016-01-01 adds 5 of them"
    d = dt.date.fromisoformat(day)
    P = {"quarter": q, "fy": fy, "q": nq, "published": day, "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": HOUR[q],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "gas_bcm": gs[0], "gas_prior_bcm": gs[1], "ref_mt": ref[0], "ref_prior_mt": ref[1]},
         "sales_note": f"net sales from operations €{rev[0]:,.0f}M vs €{rev[1]:,.0f}M" + (f" ({CONT[q][0]})" if q in CONT else ""),
         "pretax_margin_note": f"profit before income taxes {mln(pre[0])} vs {mln(pre[1])}", "production_note": note,
         "eps_q": e[0], "eps_q_prior": e[1],
         "eps_note": f"{aw} (before inventory holding gains or losses and special items) {adj}, shown only",
         "diluted_shares_m": SHARES, "capex_note": f"€{cap[0]:,.0f}M vs €{cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({'May 10 by the financial calendar of 2017-01-20' if q == 'Q4 2016' else NEXT[nq]})",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "gas_pct": pct(gs[1], gs[0]), "refining_pct": pct(ref[1], ref[0])}
    if not old and tot != e:
        P["eps_note"] += f"; {eur(tot[0])} vs {eur(tot[1])} with the discontinued operations"
    if q == "Q4 2013":
        tot = quarter(p, r"- diluted", nq, fy, s)
        P["eps_note"] += f"; {eur(tot[0])} vs {eur(tot[1])} with the discontinued operations"
    if nq == 4:
        r, t, x, o = year(p, SALES, s), year(p, PRE, s), year(p, r"Income taxes", s), year(p, OE, s)
        if old:
            ye, w = year(p, r"per share \(euro\)", s), year(p, r"Weighted average number of outstanding shares.*", s)
        else:
            ye, w = year(p, r"- per share \((euro|€)\) \(c\)", s), [3610.4 if fy == 2015 else 3601.1, 3601.1]
        # the company's own net sum of special items after tax for the year, on the figures this release reports
        nr = [i for i, l in enumerate(text(p).split("\n")) if i > s and re.search(r"\| *Net profit( \(loss\))? attributable to Eni['’]s shareholders( - continuing operations)? \|", l)][0]
        n2 = year(p, r"Net profit( \(loss\))? attributable to Eni['’]s shareholders( - continuing operations)?", nr)
        sp = year(p, r"Exclusion of special items( \(a\))?", nr)
        SPEC[fy], NETQ[fy] = -sp[1], n2[1]
        rel, y2 = f"{q} release", f"FY{fy % 100:02d}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": ye[1], "revenue_eur_b": r[1] / 1000, "diluted_shares_m": w[1],
            "normalization_note": f"{y2} {eur(ye[1])} net profit per share from continuing operations, fully diluted, from the {rel}",
            "pretax_margin": round(t[1] / r[1] * 100, 2),
            "pretax_margin_note": f"{y2} profit before income taxes {mln(t[1])} / net sales from operations €{r[1]:,.0f}M ({rel})",
            "sales_growth": pct(r[0], r[1]), "production_pct": pct(o[0], o[1]),
            "production_note": f"{o[1]:,.0f} thousand barrels of oil equivalent a day vs {o[0]:,.0f}, {rel}",
            "tax_rate": round(-x[1] / t[1], 4),
            "tax_note": f"{y2} effective rate: income taxes {mln(-x[1])} / profit before income taxes {mln(t[1])}", "eps_basis": "from continuing operations"}
        f = P["fy_actual"]
        if fy == 2013:
            f["normalization_note"] += f"; FY12 {eur(ye[0])} on the same basis"
            f["restates"] = {"2012": {"eps_normalized": ye[0], "revenue_eur_b": r[0] / 1000, "diluted_shares_m": w[0]}}
        else:
            f["eps_normalized"], f["eps_reported"] = None, ye[1]
            f["excluded_note"] = EXCL[2014](n2[1], sp[1]) if fy == 2014 else EXCL[fy](ye[1], n2[1], sp[1])
            f["normalization_note"] = f"{y2} {eur(ye[1])} net profit per share, fully diluted, from the {rel}, is excluded: {f['excluded_note']}"
            if fy >= 2015:                        # the year before in the same release, on the same operations; its EPS stays excluded
                f["restates"] = {str(fy - 1): {"revenue_eur_b": r[0] / 1000}}
                if fy == 2015:
                    f["restates"]["2014"]["excluded_note"] = EXCL[2014](n2[0], sp[0])
    return P


PRINTS = [print_facts(q) for q in REL]
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. The one-off test of each year, on the figures of each filing that reports the year and lists its items (€M after tax; + is a benefit)
# ══════════════════════════════════════════════════════════════════
assert SPEC == {2013: 1207, 2014: -1366, 2015: -6536, 2016: -831} and NETQ == {2013: 5196, 2014: 1333, 2015: -7793, 2016: -1051}, (SPEC, NETQ)
charge_fails = lambda net, sp: -sp > net > 0      # the AAPL FY2002 test: the charges exceed the profit left after them
benefit_fails = lambda net, sp: sp > net - sp     # its mirror (AVGO FY2018)
assert not benefit_fails(5196, 1207) and charge_fails(1333, -1366)
assert all(NETQ[y] < 0 and NETQ[y] - SPEC[y] < 0 for y in (2015, 2016))
TESTS = [{"fy": y, "source": ID[f"Q4 {y}"], "net_m": NETQ[y], "special_items_m": SPEC[y], "kept": y == 2013} for y in (2013, 2014, 2015, 2016)]
p, s = PREL["Q4 2015"], START["Q4 2015"]           # the Q4 2015 release restates 2014 without Saipem and Versalis, and gives the total's items
k = at(p, r"^Reported net profit \(loss\) attributable to Eni's shareholders \| 1,291 \|", s)
t14 = [row(p, z, 4, k) for z in (r"Reported net profit \(loss\) attributable to Eni's shareholders", r"Exclusion of inventory holding \(gains\) losses", r"Exclusion of special items")]
assert t14 == [[1291, -1190, 101, 101], [1008, -118, 890, 890], [1408, -199, 1209, 1209]], t14
assert charge_fails(1291, -1408) and charge_fails(101, -1209)
TESTS.insert(2, {"fy": 2014, "source": ID["Q4 2015"], "net_m": 101, "special_items_m": -1209, "kept": False})
p = P20[2015]                                     # the 20-F for FY2015 lists 2013 to 2015, special items and inventory holding in one sum
k = at(p, r"^Non-GAAP measure of net profitability of continuing operations \|")
i15 = row(p, r"Identified net charges and inventory holding gains and losses", 3, k)
n15 = row(p, r"GAAP measure of net profitability of continuing operations", 3, k)
assert i15 == [973, -2099, -6982] and n15 == [3472, 101, -7680] and i15[1] + 890 == -1209 and n15[2] - i15[2] - 561 < 0, (i15, n15)
quote(p, "post-tax loss of euro 561 million")
TESTS.append({"fy": 2014, "source": K[2015], "net_m": 101, "special_items_m": -1209, "kept": False})
TESTS.append({"fy": 2015, "source": K[2015], "net_m": -7680, "special_items_m": -6421, "kept": False})
p = P20[2016]                                     # the 20-F for FY2016 lists 2014 to 2016, Versalis back in and exploration on the successful-effort method
k = at(p, r"^GAAP measure of net profit of continuing operations \|")
n16 = row(p, r"GAAP measure of net profit of continuing operations", 3, k)
i16 = row(p, r"Identified net charges and inventory holding gains and losses", 3, k)
assert n16 == [1720, -7952, -1051] and i16 == [2479, 9269, 711], (n16, i16)
sp14 = -(i16[0] - 1008)                           # its inventory holding loss of 2014 with Versalis and without Saipem, which holds none: the total's €1,008M
assert sp14 == -1471 and not charge_fails(n16[0], sp14) and n16[2] + 831 < 0
p2 = PREL["Q4 2016"]
k = at(p2, r"\| Net profit \(loss\) attributable to Eni's shareholders - continuing operations \| \(7,952\) \| \(1,051\)", START["Q4 2016"])
assert year(p2, r"Exclusion of special items( \(a\))?", k) == [8487, 831]      # 2015 without its items would be a derived €535M: no document prints it
TESTS.append({"fy": 2014, "source": K[2016], "net_m": 1720, "special_items_m": sp14, "kept": True})
F["one_off_tests"] = sorted(TESTS, key=lambda z: (pub(z["source"]), z["fy"]))
F["one_off_after_tax_m"].update({str(y): float(x) for y, x in SPEC.items()})
F["total_eps_by_20f"] = {str(v): {str(y): x for y, x in t.items()} for v, t in TOTAL.items()}      # with the discontinued operations, as each 20-F prints them; sensitivity test only

# ══════════════════════════════════════════════════════════════════
# 5. The year as a later filing changes it before the 20-F: the statements the Board approves in March, and FY2015 in the interim report of 2016
# ══════════════════════════════════════════════════════════════════
def recast(key, fy, eps, r, t, x, why, excluded=None):
    y, sid = f"FY{fy % 100:02d}", ID[key]
    src = F["sources"][sid]["title"].split(" (")[0].replace("Eni, ", "").replace("Eni ", "")
    z = {"fy": fy, "published": pub(sid), "source": sid, "eps_normalized": None if excluded else eps, "revenue_eur_b": r / 1000,
         "normalization_note": f"{y} {eur(eps)} {why} ({src})" + (", still excluded" if excluded else ""), "pretax_margin": round(t / r * 100, 2),
         "pretax_margin_note": f"{y} profit before income taxes {mln(t)} / net sales from operations €{r:,.0f}M ({src})",
         "tax_rate": round(-x / t, 4), "tax_note": f"{y} effective rate: income taxes {mln(-x)} / profit before income taxes {mln(t)} ({src})", "eps_basis": "from continuing operations"}
    if excluded:
        z.update(excluded_note=excluded, eps_reported=eps)
    F["recasts"].append(z)


NEW = {}
for key, fy, lo_rx in (("BOARD13", 2013, r"San Donato Milanese \(Milan\), March 17, 2014 - Today, the Board"), ("BOARD14", 2014, r"Rome, March 12, 2015 - Today, the Board"),
                       ("BOARD15", 2015, r"Rome, March 17, 2016 - Today, the Board")):
    p = six(PR[key][0])
    lo = at(p, lo_rx)
    c = lambda lab, nth=0: split_row(p, lab, lo, nth)[1][:2]
    r, t, x = c(r"Net sales from operations"), c(PRE), c(r"Income taxes")
    e2 = c(r"- basic", 0 if fy == 2014 else 1)
    assert e2 == c(r"- diluted", 0 if fy == 2014 else 1)
    NEW[fy] = (e2[1], r[1], t[1], -x[1])
    c0 = A[(fy, "IFRS")][fy]
    if fy == 2013:         # the 20-F for FY2013 prints slightly lower sales and pre-tax profit and the same €1.42
        assert e2[1] == c0["eps"] and abs(r[1] / c0["rev"] - 1) < 0.001
    else:
        assert NEW[fy] == (c0["eps"], c0["rev"], c0["pretax"], c0["tax"]), (NEW[fy], c0)
    note = {2013: None, 2014: EXCL[2014](1291, 1408).replace(f"a net charge of {mln(1408)}, exceed its {mln(1291)} net profit", f"a net charge of {mln(1366)} in the Q4 2014 release, exceed its {mln(1291)} net profit"),
            2015: f"a loss of {eur(e2[1])} a share from continuing operations; no published figure excludes only its special items"}[fy]
    recast(key, fy, e2[1], r[1], t[1], x[1], "net profit per share from continuing operations, as approved by the Board", note)
p = six(IR16)
s0 = at(p, r"^72,286 \| Net sales from operations \| 41,317")
v = lambda rx, nth=0: split_row(p, rx, s0, nth)[0][0]
r15, t15, x15 = v(r"Net sales from operations"), v(PRE), v(r"Income taxes")
e15 = split_row(p, r"- per share \(a\)", at(p, r"^Net profit \(loss\) - continuing operations$"))[0][0]
assert (r15, t15, x15, e15) == (72286, -4277, -3122, -2.21), (r15, t15, x15, e15)
recast("INTERIM16", 2015, e15, r15, t15, x15, "net profit per share from continuing operations, Versalis among them, exploration on the successful-effort method",
       f"a loss of {eur(e15)} a share from continuing operations; no published figure excludes only its special items")
assert [z["published"] for z in F["recasts"]] == sorted(z["published"] for z in F["recasts"])
c16 = A[(2016, "IFRS")][2016]                      # FY2016's statements were approved with the Q4 release: nothing to recast
f16 = PRINTS[12]["fy_actual"]
assert (f16["eps_reported"], f16["revenue_eur_b"], f16["pretax_margin"]) == (c16["eps"], c16["rev"] / 1000, round(c16["pretax"] / c16["rev"] * 100, 2))

# ══════════════════════════════════════════════════════════════════
# 6. Production outlooks, display only
# ══════════════════════════════════════════════════════════════════
G = [("Q4 2013", 2014, r"production is expected to remain substantially in line to 2013, excluding the impact of the divestment of Eni’s interest in the Russian gas assets of Artic Russia"),
     ("Q1 2014", 2014, r"production is expected to remain substantially in line to 2013, excluding the impact of the divestment of Eni’s interest in the Artic Russia gas assets"),
     ("Q2 2014", 2014, r"production is expected to remain substantially in line with 2013, excluding the impact of the divestment of Eni’s interest in the Artic Russia gas assets"),
     ("Q3 2014", 2014, r"production is expected to remain substantially in line with 2013, excluding the impact of the divestment of Eni’s interest in the Artic Russia"),
     ("Q4 2014", 2015, r"production is expected to increase compared to the previous year when excluding price effects on the Company PSAs"),
     ("Q1 2015", 2015, r"production is expected to increase compared to the previous year even excluding positive price effects in the Company PSAs"),
     ("Q2 2015", 2015, r"Increased guidance for full-year production growth from 5% to over 7%"),
     ("Q3 2015", 2015, r"production is expected to achieve strong growth, increasing by approximately 9% from 2014"),
     ("Q4 2015", 2016, r"management expects production to be flat y-o-y"),
     ("Q1 2016", 2016, r"management expects production to be largely flat y-o-y even assuming a production shutdown in the Val d’Agri district until to year-end"),
     ("Q2 2016", 2016, r"Eni reaffirms guidance of stable production y-o-y, despite the Val d’Agri shutdown"),
     ("Q3 2016", 2016, r"Eni reaffirms the guidance of a production level essentially in line y-o-y, despite the impact of Val d’Agri shutdown"),
     ("20-F 2016", 2017, r"In 2017, we forecast a production growth of approximately 5%"),
     ("Q1 2017", 2017, r"Confirmed FY production target of 1\.84 mln boe/d \(up by 5% from 2016\)"),
     ("Q2 2017", 2017, r"Confirmed FY production target of 1\.84 mln boe/d \(up by 5% from 2016\)"),
     ("Q3 2017", 2017, r"Expected an average FY production of 1\.815 million boe/d, matching the all-time high in 2010, a 5% increase from 2016 excluding price effects at PSAs and OPEC cuts")]
for w, fy, rx in G:
    tf = w.startswith("20-F")
    F["guides"].append({"fy": fy, "published": pub(ID[w]), "source": ID[w], "doc": "20-F for FY2016" if tf else f"{w} release",
                        "production_quote": sentence(P20[2016] if tf else PREL[w], rx, 0 if tf else START[w])})

# ══════════════════════════════════════════════════════════════════
# 7. History vintages, the ten fiscal years to the latest one
# ══════════════════════════════════════════════════════════════════
BIZ = {2013: "engages in the oil and gas exploration and production, marketing of gas and LNG, refining and marketing of petroleum products, power generation, production and marketing of petrochemical products, commodity trading and oilfield services and engineering industries",
       2014: "engages in oil and gas exploration, development and production, marketing of gas, electricity and LNG, power generation, refining and marketing of petroleum products, production and marketing of petrochemical products, commodity trading and oilfield services and engineering industries",
       2015: "engages in oil&gas exploration, development and production, marketing of gas, electricity and LNG, power generation, refining and marketing of petroleum products and, commodity trading",
       2016: "engages in the exploration, development and production of hydrocarbons, in the supply and marketing of gas, LNG and power, in the refining and marketing of petroleum products, in the production and marketing of basic petrochemicals, plastics and elastomers and in commodity trading"}
VOL = "Prices of oil and natural gas have a history of volatility due to many factors that are beyond Eni’s control."
PRICE = {2013: "The e" + b["PRICE"], 2014: VOL + "|Generally speaking, lower oil prices from one year to another reduce the Group consolidated results of operations and cash flow and vice versa.",
         2015: VOL + "|Lower oil prices from one year to another negatively affect the Group’s consolidated results of operations and cash flow, because revenues are price sensitive",
         2016: VOL + "|Lower oil prices from period to period negatively affect the Group’s consolidated results of operations and cash flow, because revenues are price sensitive"}
COMP = "Eni faces strong competition in each of its business segments."
GH = "Changes in environmental requirements related to {} and climate change may negatively impact demand for oil and natural gas"
GHG = {2013: "greenhouse gases", 2014: "greenhouse gases", 2015: "GHG", 2016: "GHG"}
RENEW = {2014: None, 2015: "The worldwide goal to limit global warming has led to the need to gradually reduce fossil fuel use notably through the diversification of the energy mix.",
         2016: "The worldwide goal to limit global warming has led to the need to gradually reduce fossil fuel use notably through the diversification of the energy mix."}
NAMES = {2013: ("Exploration & Production", "Gas & Power", "Refining & Marketing", "Chemicals", "Engineering & Construction"),
         2015: ("Exploration & Production", "Gas & Power", "Refining & Marketing"), 2016: ("Exploration & Production", "Gas & Power", "Refining & Marketing and Chemicals")}
NAMES[2014] = NAMES[2013]
DIV = {2013: 1.10, 2014: 1.12, 2015: 0.80, 2016: 0.80}
SEAM = {2013: "2008-2013 from continuing operations, without Snam, 2004-2007 before Snam was a discontinued operation",
        2014: "2008-2014 from continuing operations, without Snam, 2005-2007 before Snam was a discontinued operation",
        2015: "2011-2015 from continuing operations, without Saipem and Versalis as well as Snam, 2008-2010 without Snam only, 2006-2007 with all three",
        2016: ("2012-2016 from continuing operations, without Snam and Saipem, Versalis among them again and exploration on the successful-effort method, 2011 without Snam, Saipem and Versalis, "
               "2008-2010 without Snam only, 2007 with all of them")}
OUTX = {2013: {}, 2014: {2014: EXCL[2014](1291, 1366)}, 2015: {2014: EXCL[2014](101, 1209), 2015: EXCL[2015](-2.13, -7680, 6421)},
        2016: {2015: "a loss of €(2.21) a share from continuing operations; no published figure excludes only its special items", 2016: EXCL[2016](-0.29, -1051, 831)}}
WORD = {"CLOUD": r"(?i)\bcloud\b", "ECOMMERCE": r"(?i)\be-?commerce\b|online (retail|shopping)|amazon\.com", "STREAMING": r"(?i)\bstreaming\b"}
for v in F20:
    p, ys = P20[v], range(v - 9, v + 1)
    e, r, s = ({y: latest(y, v, k) for y in ys} for k in ("eps", "rev", "shares"))
    x_ = OUTX[v]
    assert all(e[y][0] > 0 for y in ys if y not in x_) and all(y in ys for y in x_)
    c = A[(v, "IFRS")][v]
    cf = at(p, r"^Dividends paid to Eni[’']s shareholders \|")
    dv = abs(row(p, r"Dividends paid to Eni[’']s shareholders", 3, cf)[2])
    cash = row(p, r"Cash and cash equivalents - end of (the )?year( \(excluding discontinued operations\))?", 3, cf)[2]
    op = at(p, r"^Net cash provided by operating activities \|")
    ocf = row(p, r"Net cash provided by operating activities", 3, op)[2]
    cap = abs(row(p, r"Capital expenditures", 3, op)[2])
    if v == 2014:                                 # the buyback of 2014, the only one of these years (the 20-Fs for FY2015 and FY2016 print it under 2014 only)
        assert split_row(p, r"Acquisition of treasury shares", cf)[1] == [-380]
        bb = "€380M of net purchases of treasury shares"
    else:
        assert v == 2013 or split_row(p, r"Acquisition of treasury shares", cf)[1] == [-380]
        bb = "no net purchase of treasury shares"
    seg0 = at(p, r"^Exploration & Production \| [\d,]+ \| [\d,]+ \| [\d,]+$", at(p, r"^The table below sets forth, for the periods indicated, the net sales from operations"))
    groups = []
    for name in NAMES[v]:
        x = row(p, re.escape(name) + r"( \(\d\))?", 3, seg0)
        groups.append([name, x[2] / 1000, pct(x[1], x[2])])
    dps = row(p, r"Dividend per share \(euro\)( ?\(1\))?", 5)
    assert dps[4] == DIV[v], (v, dps)
    first_y, yy = v - 9, f"FY{v % 100:02d}"
    pl = " ".join(quote(p, z) for z in PRICE[v].split("|"))
    gh = quote(p, GH.format(GHG[v]))
    wd = {k: rx for k, rx in WORD.items()}
    assert not any(re.search(rx, text(p)) for rx in wd.values()), v
    F["history_vintages"].append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({z[1] for d in (e, r, s) for z in d.values()}, key=lambda t: -int(t[2:])))),
        "company": "Eni S.p.A.", "exchange": "Borsa Italiana", "listed_symbol": "ENI", "fy_label": yy,
        "why": (f"Eni '{quote(p, BIZ[v])}'; '{pl}'; '{quote(p, COMP)}'; and among its risk factors, '{gh}' (its own 20-F for FY{v}): earnings that move with the "
                "commodity cycle, by the company's own account"),
        "why_theme_tail": "no disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here",
        "theme_words": {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming"},
        **({"transition": {"doc": f"20-F for FY{v}", "risk_quote": gh, "more": quote(p, RENEW[v]) if RENEW[v] else None}} if v >= 2014 else {}),
        "eps_normalized": {str(y): z[0] for y, z in e.items() if y not in x_}, "eps_sources": {str(y): z[1] for y, z in e.items()},
        **({"eps_excluded": {str(y): z for y, z in x_.items()}, "eps_reported": {str(y): e[y][0] for y in x_}} if x_ else {}),
        "revenue_eur_b": {str(y): z[0] / 1000 for y, z in r.items()}, "revenue_sources": {str(y): z[1] for y, z in r.items()},
        "diluted_shares_m": {str(y): z[0] for y, z in s.items()}, "shares_sources": {str(y): z[1] for y, z in s.items()},
        "eps_basis": "from continuing operations", "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(c["pretax"] / c["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{yy} profit before income taxes {mln(c['pretax'])} / net sales from operations €{c['rev']:,.0f}M (20-F for FY{v})",
        "prev_fy_sales_growth": pct(A[(v, "IFRS")][v - 1]["rev"], c["rev"]), "prev_fy_production_pct": pct(OP[v][v - 1], OP[v][v]),
        "prev_fy_production_note": f"{OP[v][v]:,.0f} thousand barrels of oil equivalent a day available for sale vs {OP[v][v - 1]:,.0f}, 20-F for FY{v}",
        "tax_rate": round(c["tax"] / c["pretax"], 4),
        "tax_note": f"{yy} effective rate: income taxes {mln(c['tax'])} / profit before income taxes {mln(c['pretax'])} (20-F for FY{v})",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": yy, "fcf_note": f"operating cash flow €{ocf:,.0f}M less capital expenditures €{cap:,.0f}M, discontinued operations included",
        "cash_b": round(cash / 1000, 3), "cash_return_text": f"{bb} and €{dv:,.0f}M of dividends paid to Eni's shareholders in {yy}",
        "business_line": ", ".join(NAMES[v]),
        "normalization": (f"reported net profit per share, basic and diluted, each year from the latest 20-F that reports it, IFRS throughout: {SEAM[v]} (seams, as published); the company's adjusted net "
                          "profit also leaves out inventory holding gains and losses, which recur every year, so it is not used; "
                          + ("no year is excluded" if not x_ else "; ".join(f"FY{y % 100:02d} {eur(e[y][0])} is excluded: {z}" for y, z in x_.items()))
                          + ("; FY14 is back at €0.48: on this 20-F's figures its special items, a net charge of €1,471M after tax, stay below its €1,720M net profit from continuing operations" if v == 2016 else "")),
        "groups": groups, "groups_basis": f"{yy} net sales from operations, inter-segment sales included (20-F for FY{v}; "
                          + ("other activities, corporate and eliminations not shown)" if v < 2015 else "corporate and other activities and eliminations not shown)"),
        "dividend_annual": DIV[v], "dividend_note": f"the FY{v} dividend, €{DIV[v]:.2f} (20-F for FY{v})"})
for q in REL:
    t = "\n".join(text(PREL[q]).split("\n")[START[q]:START[q] + 1500])
    for k, rx in WORD.items():
        assert not re.search(rx, t), (q, k)

for q, x, rx in (("Q4 2013", 1.10, r"The Board of Directors will propose the distribution of a cash dividend of euro 1\.10 per share"),
                 ("Q4 2014", 1.12, r"The Board of Directors will propose to the Annual Shareholders’ Meeting to distribute a cash dividend of euro 1\.12 per share"),
                 ("Q4 2015", 0.80, r"The Board of Directors intends to submit a proposal for distributing a dividend of euro 0\.80 per share"),
                 ("Q4 2016", 0.80, r"the distribution of a cash dividend of €0\.8 per share in 2016")):
    F["dividends"].append({"published": pub(ID[q]), "source": ID[q], "annual": x,
                           "note": f"the FY{q[3:]} dividend the Board proposes ({q} release: '{sentence(PREL[q], rx, START[q])}')"})
for q, x, rx in (("Q2 2014", 0.56, r"I will propose to the Board of Directors an interim dividend per share of euro 0\.56"),
                 ("Q2 2015", 0.40, r"the proposal of an interim dividend of euro 0\.40 per share"),
                 ("Q2 2016", 0.40, r"Interim dividend proposal of €0\.40 per share"), ("Q2 2017", 0.40, r"2017 interim dividend proposal: €0\.40 per share")):
    F["interim_dividends"].append({"published": pub(ID[q]), "source": ID[q], "fy": int(q[3:]), "interim": x, "quote": sentence(PREL[q], rx, START[q])})

# ══════════════════════════════════════════════════════════════════
# 8. Company matters, text only: from the first Eni document used that states them until the next 20-F, the latest statement of each
# ══════════════════════════════════════════════════════════════════
BB, AR, MOZ, SAI, OPL, KASH, ZO, VE, DVD = ("share buyback", "Arctic Russia", "Mozambique, Area 4", "Saipem", "block OPL 245, Nigeria", "Kashagan", "Zohr, Egypt", "Versalis", "dividend for 2015")
VA = "Val d'Agri"
M = [(BB, "BUYBACK", r"will begin from January 6, 2014 the share buyback programme in accordance with the terms already announced to the market"),
     (AR, "ARCTIC", r"the sale of 60 percent stake held in Arctic Russia to Yamal Development, joint venture between Novatek and GazpromNeft, was completed"),
     ("Algeria", "ALGERIA", r"The results of the audits revealed neither evidence of illegal or corrupt conducts of Eni, nor the existence of intermediary contracts between Eni and the third parties under investigation"),
     (MOZ, 2013, r"Eni finalized the sale of a 28\.57% interest in Eni East Africa \(EEA\) to China National Petroleum Corp \(CNPC\)"),
     (AR, 2013, r"On January 15, 2014, Eni sold to certain Gazprom subsidiaries its 60% interest in Artic Russia"),
     (KASH, 2013, r"From October 2013 production has been halted due to a technical issue that occurred to the pipeline transporting acid gas from offshore to onshore facilities"),
     ("Algeria", 2013, r"Authorities in Italy and in other countries are investigating allegations of corrupt payments in connection with the award of certain contracts to Saipem"),
     ("Chief Executive Officer", "CEO", r"Eni’s Board of Directors today appointed Claudio Descalzi as Chief Executive Officer and General Manager"),
     (SAI, "UPDATE14", r"In this context the shareholding in Saipem is not considered core\. Eni is therefore examining a range of options"),
     (OPL, "OPL14", r"Eni’s CEO and Chief Development, Operations and Technology Officer are under preliminary investigation by the Milan prosecutor's office"),
     (SAI, "SAIPEM14", r"This has led Eni to put on hold this assessment whilst still confirming the above strategy"),
     ("South Stream", "SOUTH", r"Eni entered into an agreement for the sale of its 20% stake in South Stream Transport BV to Gazprom"),
     (DVD, "PLAN15", r"the company intends to propose a 2015 dividend of euro 0\.8/share"),
     (BB, "PLAN15", r"The buy-back program is suspended"),
     (DVD, 2014, r"the Company decided to rebase the annual dividend at euro 0\.8 per share in relation to 2015 fiscal year"),
     ("South Stream", 2014, r"In December 2014, Eni divested to Gazprom its 20% stake in South Stream Transport BV"),
     (KASH, 2014, r"The damaged pipeline needs to the replaced with the consequence of additional costs to the project and the production will resume in late 2016"),
     (OPL, 2014, r"the Italian Public Prosecutor in Milan served Eni with a notice of investigation relating to potential liability on the part of Eni arising from alleged international corruption"),
     (ZO, "ZOHR15", r"Eni has made a world class supergiant gas discovery at its Zohr Prospect, in the deep waters of Egypt"),
     (SAI, "SAIPEM15", r"it will sell a stake in Saipem SpA \(\"Saipem\" or the \"Company\"\) consisting of No\. 55,176,364 ordinary shares, representing approximately 12\.5% plus one share of the Company share capital"),
     (SAI, "SAIPEM16", r"Eni announces the closing of the transaction has taken place following occurrence of all the conditions precedent under the agreement"),
     (SAI, 2015, r"Eni closed the Sale and Purchase Agreement regarding the sale of 12\.503% of the share capital of Saipem to the Fondo Strategico Italiano \(FSI\)"),
     (VE, 2015, r"At the reporting date negotiations were underway to define an agreement with an industrial partner who, by acquiring a controlling stake of Versalis, would support Eni in implementing the industrial plan designed to upgrade this business"),
     (ZO, 2015, r"In August 2015, Eni made a large discovery at the Zohr exploration prospect in the deep waters of the Egyptian section of the Mediterranean Sea"),
     (KASH, 2015, r"The damaged pipeline needs to be replaced and activities are underway\. Management believes that production will resume as early as in late 2016"),
     (OPL, 2015, r"The criminal proceeding regarding alleged international corruption in the acquisition of Block OPL 245 in Nigeria is still pending"),
     ("exploration expenses", "Q1 2016", r"Effective January 1, 2016, management adopted the accounting of the successful-effort method \(SEM\) to recognize exploration expenses in the preparation of the Group consolidated financial statements"),
     (VE, "VERSALIS", r"starting from the second quarter results, Eni will fully consolidate Versalis within the group’s accounts"),
     (KASH, "Q3 2016", r"Restarted the Kashagan field ahead of schedule with a current production of approximately 100 kboe/d"),
     (MOZ, "CORAL", r"Eni's Board of Directors has authorized the investment for the first phase of the development of the Coral discovery \(Coral South project\)"),
     (ZO, "ZOHRBP", r"Eni has agreed to sell to BP a 10% participating interest in the Shorouk Concession, offshore Egypt, where the supergiant gas field Zohr is located"),
     (ZO, "ZOHRRN", r"Eni has agreed to sell to Rosneft a 30% participating interest in the Shourouk Concession, offshore Egypt, where the supergiant gas field Zohr is located"),
     (OPL, "OPL17", r"Eni’s Board of Directors, following an in-depth legal analysis, confirms its total confidence that Eni is entirely free of any involvement in the alleged corrupt conduct subject to investigation"),
     (MOZ, "EXXON", r"ExxonMobil and Eni have signed today a sale and purchase agreement to enable ExxonMobil to acquire from Eni a 25 percent indirect interest in the natural gas-rich Area 4 block, offshore Mozambique"),
     (MOZ, 2016, r"Eni and ExxonMobil signed a sale and purchase agreement to acquire a 25% indirect interest in the Area 4 block, offshore Mozambique"),
     (KASH, 2016, r"restarted production at the Kashagan field with the completion of works to fully replace the damaged pipelines following the gas leak occurred at the end of 2013"),
     (OPL, 2016, r"The acquisition of OPL 245 is subject to judicial proceedings in Italy and in Nigeria"),
     (VA, "Q2 2017", r"Eni resumed operations at the Val d'Agri Oil Center \(COVA\) following approval from the Regional Council of the Basilicata Region"),
     ("Italian refineries", "METERS", r"Rome Prosecutor ordered the preventive seizure of the measurement devices for oil products in the company’s refineries and storages in Italy"),
     (MOZ, "EXXON2", r"Eni has completed today the sale of a 25 percent indirect interest in the natural gas-rich Area 4 of the Rovuma Basin to ExxonMobil Development Africa B\.V\."),
     (OPL, "TRIAL", r"the decision made by the preliminary hearing judge at the court of Milan to send the company, its chief executive and a number of managers to trial on a charge of international corruption")]
new = []
for key, w, rx in M:
    if isinstance(w, int):
        sid, f, doc, lo = K[w], P20[w], f"20-F for FY{w}", 0
    elif w in REL:
        sid, f, doc, lo = ID[w], PREL[w], f"{w} release", START[w]
    else:
        sid, f, doc, lo = ID[w], six(PR[w][0]), f"press release of {PR[w][1]}", 0
    new.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(f, rx, lo)})
assert [m["published"] for m in new] == sorted(m["published"] for m in new), [(m["key"], m["published"]) for m in new]
F["company_matters"] += new

# ══════════════════════════════════════════════════════════════════
# 9. The closes as traded against the reference prices the 20-Fs print
# ══════════════════════════════════════════════════════════════════
for v in F20:
    p = P20[v]
    l = next(z for z in text(p).split("\n")[at(p, r"(?i)^\(euro per share\) \| "):] if re.match(rf"{v} \| [\d.]+ \| [\d.]+ \|", z))
    quote(p, l)
    hi, lo_ = (float(z) for z in l.split(" | ")[1:3])
    c = [x for d, x in CLOSE.items() if d[:4] == str(v)]
    assert abs(max(c) / hi - 1) < 0.003 and abs(min(c) / lo_ - 1) < 0.003, (v, max(c), hi, min(c), lo_)
    F["price_basis"]["yearly_high_low"][str(v)] = [hi, lo_]
    F["price_basis"]["sources"][str(v)] = K[v]

# only appended: every earlier fact stands
for k, x in OLD.items():
    if isinstance(x, list):
        assert F[k][:len(x)] == x, k
    elif isinstance(x, dict) and k != "price_basis":
        assert all(F[k][z] == x[z] for z in x), k
    elif k != "price_basis":
        assert F[k] == x, k
assert all(F["price_basis"][k][y] == OLD["price_basis"][k][y] for k in ("yearly_high_low", "sources") for y in OLD["price_basis"][k])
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
with open(os.path.join(D, "checklist_eni_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
