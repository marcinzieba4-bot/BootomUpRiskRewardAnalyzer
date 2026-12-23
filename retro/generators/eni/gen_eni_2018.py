#!/usr/bin/env python3
"""
Extend retro/facts/ENI.json (Eni S.p.A., Borsa Italiana: ENI, CIK 1002242) with 2018-2021 from the filings' converted rows.

    python3 -I retro/generators/eni/gen_eni_2018.py DIR [--check]

DIR is the download directory of gen_eni.py, gen_eni_2010.py and gen_eni_2014.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2018-01-01 --to 2022-01-31 --forms 20-F 20-F/A 6-K 6-K/A
    six release pages of eni.com, each into DIR/web/<name>.html and converted with html2rows.py, for the hour only (WEBS below has names and
    addresses): the financial calendars for 2020 and 2021 give no hour.
gen_eni_2014.py is run in memory up to its output, so every fact of 2008-2017 is read again from its document, and the result must be
the committed 2008-2017 sheet byte for byte (OLD_SHA). The new facts are only appended, with the same readers: each figure from its own
labelled row, every rate computed, every quotation asserted in its own document; DIR/checklist_eni_2018.json is written for verbatim.py.
The four 20-Fs carry zero-width spaces and empty cells: they are removed into DIR/web/20f<year>.clean.rows.txt, nothing else is changed.
From the 20-F for FY2017 the five-year tables run from the latest year to the earliest.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "10108295d605676203bf90cc5ac5ef16c71b358319079d6f162944f1807646c2"
END = "2021-12-31"
with open(os.path.join(HERE, "gen_eni_2014.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
b = {"__file__": os.path.join(HERE, "gen_eni_2014.py"), "__name__": "gen_eni_2014"}
exec(compile(_head, b["__file__"], "exec"), b)
dump, OLD, g = b["dump"], b["F"], b["g"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
g["CHECKLIST"].clear()                            # the checklist of this range only
D, CHECK, OUT, A, K, P20, CLOSE, MON, NEXT = (g[k] for k in ("D", "CHECK", "OUT", "A", "K", "P20", "CLOSE", "MON", "NEXT"))
path, text, norm, quote, sentence, pct, at, split_row, row, url, accepted, latest, num, NUM = (g[k] for k in (
    "path", "text", "norm", "quote", "sentence", "pct", "at", "split_row", "row", "url", "accepted", "latest", "num", "NUM"))
after, rows, eur, mln, six, stamp, EXCL = (b[k] for k in ("after", "rows", "eur", "mln", "six", "stamp", "EXCL"))
P1, P2 = "0001174947-", "0001104659-"

# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered in the order of the dates they count from
# ══════════════════════════════════════════════════════════════════
YB, TB = "Yesterday, Eni’s Board of Directors approved the Group results for the ", "Today, Eni’s Board of Directors approved the Group results for the "
BY, BL = "Eni’s Board of Directors yesterday approved the consolidated results for the ", "Eni's Board of Directors, chaired by Lucia Calvosa, yesterday approved the unaudited consolidated results for the "
# release: (6-K, date, its title, its opening words, its dateline as printed there or on the 6-K's cover)
REL = {"Q4 2017": (P1 + "18-000309", "2018-02-16", "Eni: full year 2017 and fourth quarter results", YB + "fourth quarter and the full year of 2017", "February 16, 2018"),
       "Q1 2018": (P1 + "18-000734", "2018-04-27", "Eni: first quarter 2018 results", YB + "first quarter of 2018", "April 27, 2018"),
       "Q2 2018": (P1 + "18-001071", "2018-07-27", "Eni results for the second quarter and half year 2018", YB + "second quarter and first half of 2018", "July 27, 2018"),
       "Q3 2018": (P1 + "18-001327", "2018-10-26", "Eni results for the third quarter and nine months of 2018", YB + "third quarter and the nine months of 2018", "October 26, 2018"),
       "Q4 2018": (P1 + "19-000281", "2019-02-15", "Eni: full year 2018 and fourth quarter results", YB + "full year and the fourth quarter of 2018", "Press release dated February 15, 2019"),
       "Q1 2019": (P1 + "19-000602", "2019-04-24", "Eni: first quarter 2019 results", TB + "first quarter of 2019", "Rome April 24, 2019"),
       "Q2 2019": (P1 + "19-000958", "2019-07-26", "Eni results for the second quarter and half year 2019", YB + "second quarter and first half of 2019", "Press release dated July 26, 2019"),
       "Q3 2019": (P1 + "19-001156", "2019-10-25", "Eni results for the third quarter and nine months of 2019", YB + "third quarter and the nine months of 2019", "Press release dated October 25, 2019"),
       "Q4 2019": (P1 + "20-000297", "2020-02-28", "Eni: full year 2019 and fourth quarter results", YB + "fourth quarter and the full year 2019", "Press release dated February 28, 2020"),
       "Q1 2020": (P2 + "20-056675", "2020-04-24", "Eni: first quarter 2020 results", BY + "first quarter of 2020", "April 24, 2020"),
       "Q2 2020": (P2 + "20-090064", "2020-07-30", "Eni result for the second quarter and half year 2020", BY.replace("’", "'") + "second quarter and first half of 2020", "Eni result for the second quarter and half year 2020, July 30, 2020"),
       "Q3 2020": (P2 + "20-120283", "2020-10-28", "Eni results for the third quarter and nine months of 2020", "Today, Eni's Board of Directors approved the consolidated results for the third quarter and the nine months of 2020",
                   "Eni results for the third quarter and nine months of 2020 - October 28, 2020"),
       "Q4 2020": (P2 + "21-026567", "2021-02-19", "Eni: full year 2020 and fourth quarter results", BL + "full year and the fourth quarter of 2020", "February 19, 2021"),
       "Q1 2021": (P1 + "21-000477", "2021-04-30", "Eni: first quarter 2021 results", BL + "first quarter of 2021", "April 30, 2021"),
       "Q2 2021": (P2 + "21-099808", "2021-07-30", "Eni results for the second quarter and half year 2021", BL + "second quarter and first half 2021", "July 30, 2021"),
       "Q3 2021": (P2 + "21-133439", "2021-10-29", "Eni results for the third quarter and nine months of 2021", BL + "third quarter and the nine months of 2021", "October 29, 2021")}
F20 = {2017: P1 + "18-000586", 2018: P1 + "19-000533", 2019: P2 + "20-042364", 2020: P2 + "21-046015"}
WORDS = "the company's words on the matter"
# other press releases, none with an hour: from the next trading day. key: (6-K, date, dateline, title, supports)
PR = {"BOARD17": (P1 + "18-000585", "2018-03-15", "Rome, March 15, 2018 – Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2017", "FY2017 as approved by the Board"),
      "PLAN18": (P1 + "18-000585", "2018-03-16", "London, March 16, 2018 - Claudio Descalzi, Eni’s CEO, today presents the company’s 2018-2021 Strategic Plan", "strategic plan", WORDS),
      "ADNOC": (P1 + "19-000099", "2019-01-27", "Abu Dhabi (United Arab Emirates), 27 January 2019 – Eni and ADNOC signed today a Share Purchase Agreement", "agreement to acquire an interest in ADNOC Refining", WORDS),
      "BOARD18": (P1 + "19-000517", "2019-03-14", "San Donato Milanese, March 14, 2019 – Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2018", "FY2018 as approved by the Board"),
      "PLAN19": (P1 + "19-000517", "2019-03-15", "San Donato Milanese, March 15, 2019 – Claudio Descalzi, Eni’s CEO, today presents the company’s 2019-2022 Strategic Plan", "strategic plan", WORDS),
      "BUYBACK19": (P1 + "19-000786", "2019-05-30", "San Donato Milanese (MI), 30 May 2019 – The Eni Board of Directors, in execution of the authorization granted by the Eni Shareholders’ Meeting", "start of the share buyback programme", WORDS),
      "NOTICE": (P1 + "19-001083", "2019-09-26", "San Donato Milanese (MI), 26 September 2019 – Eni confirms that today, 26 September 2019, the company’s Chief Executive Officer", "statement on a notice to the Chief Executive Officer", WORDS),
      "PLAN20": (P1 + "20-000297", "2020-02-28", "San Donato Milanese, 28th February 2020 – Eni announces Long-Term Strategic Plan to 2050 and Action Plan 2020-2023", "long-term strategic plan to 2050", WORDS),
      "COVID": (P1 + "20-000527", "2020-03-18", "Rome, 18 March 2020 – In light of recent market developments due to the spread of the COVID-19 pandemic", "share buyback proposal withdrawn, plan under revision", WORDS),
      "GROUPS": (P1 + "20-000809", "2020-06-04", "Rome, 4 June 2020 – Eni’s Board of Directors, chaired by Lucia Calvosa, has approved a new business structure", "new business structure", WORDS),
      "PRICES": (P2 + "20-090064", "2020-07-06", "Rome, 6 July 2020 – Following the assessment of the disruptions in the trading environment due to Covid-19 pandemic", "long-term price assumptions revised", WORDS),
      "POLICY20": (P2 + "20-090064", "2020-07-30", "San Donato Milanese (Milan), 30 July 2020 – Eni has updated its short and medium term strategy", "strategy update and new remuneration policy", "the dividend for 2020: a floor and a variable part"),
      "INTERIM20": (P1 + "20-000972", "2020-09-15", "Rome, 15 September 2020 – Eni’s Board of Directors", "interim dividend for 2020", "the interim dividend for 2020"),
      "CANCEL": (P1 + "20-001169", "2020-11-20", "Rome 20 November 2020 – Eni, pursuant to Article IA.2.3.4 of the Instructions", "change in share capital", WORDS),
      "PLAN21": (P2 + "21-026567", "2021-02-19", "San Donato Milanese (Milan), 19 February 2021 – Claudio Descalzi, Chief Executive Officer of Eni, has presented today", "strategic plan", WORDS),
      "BOARD20": (P1 + "21-000284", "2021-03-18", "Rome, March 18, 2021 – Today, the Board of Directors, chaired by Lucia Calvosa, approved Eni’s consolidated financial statements", "consolidated financial statements for 2020", "FY2020 as approved by the Board"),
      "RETAIL": (P1 + "21-000477", "2021-04-30", "San Donato Milanese (Milan), 30 April 2021 - The Board of Eni, chaired yesterday by Lucia Calvosa, has approved the launch of a strategic project", "project for the retail and renewables business", WORDS),
      "IPO": (P1 + "21-000891", "2021-10-07", "Rome, 7 October 2021 – The Board of Eni, chaired by Lucia Calvosa, has approved the launch of a process for an Initial Public Offering", "process for a listing of the retail and renewables business", WORDS)}


def clean(src, dst):
    with open(src, encoding="utf-8") as fh:
        ls = [re.sub(r"\s+", " ", re.sub(r"(\s*\|\s*)+", " | ", x.replace("\u200b", " ").replace("\ufeff", ""))).strip().strip("|").strip() for x in fh.read().split("\n")]
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write("\n".join(ls))
    return dst


S, SIXK, PREL, START = {}, {}, {}, {}
for q, (a, day, title, words, dateline) in REL.items():
    p = PREL[q] = six(a)
    quote(p, words)
    quote(p, dateline)
    ls = text(p).split("\n")
    k = at(p, "^" + re.escape(words))
    START[q] = max(i for i, l in enumerate(ls[:k]) if l.strip().startswith(title))      # the key figures stand between the title and the opening words
    quote(p, title)
    assert k - START[q] < 60, (q, k, START[q], "the title is not at the head of the release")
    S[q] = {"published": day, "title": f"Eni {q} results (press release)", "url": url(a, p), "filed": f"dated {day}", "supports": f"{q} results, operating data, outlook"}
    SIXK[q] = stamp(a)
for k, (a, day, line, what, sup) in PR.items():
    quote(six(a), line)
    S[k] = {"published": after(day), "title": f"Eni, {what} (press release of {day})", "url": url(a, six(a)),
            "filed": f"dated {day}, no hour given: used from the next trading day", "supports": sup}
    SIXK[k] = stamp(a)
for y, a in F20.items():
    raw20 = path(a, "20-F__*.rows.txt")
    P20[y] = clean(raw20, os.path.join(D, "web", f"20f{y}.clean.rows.txt"))
    t = accepted(a)
    day, late = t.date().isoformat(), t.strftime("%H:%M") >= "17:30"
    S[f"20-F {y}"] = {"published": after(day) if late else day, "title": f"Eni 20-F for FY{y}", "url": url(a, raw20),
                      "filed": f"accepted by EDGAR {t:%Y-%m-%d %H:%M} Milan time, " + ("after the 17:30 close" if late else "before the close"),
                      "supports": f"FY{y} history vintage: selected data, statements, segment sales, operating data, risk factors"}
_ord = sorted(S, key=lambda k: S[k]["published"])
ID = {k: f"EN{108 + i}" for i, k in enumerate(_ord)}
assert all(s["published"] <= END for s in S.values()) and "EN108" not in OLD["sources"] and "EN107" in OLD["sources"]
F["sources"].update({ID[k]: S[k] for k in _ord})
F["sixk_accepted"].update({ID[k]: SIXK[k] for k in _ord if k in SIXK})
for y in F20:
    K[y] = ID[f"20-F {y}"]
pub = lambda sid: F["sources"][sid]["published"]

# the hours of the releases: the financial calendars to 2019, published beforehand; the calendars for 2020 and 2021 give none, so the release's own page
CAL = {"2018": (six(P1 + "18-000111"), "financial calendar of 2018-01-09"), "2019": (six(P1 + "19-000099"), "financial calendar of 2019-01-29")}
CALROW = {"Q4 2017": "conference call | February 16, 2018*", "Q1 2018": "conference call | April 27, 2018*", "Q2 2018": "conference call | July 27, 2018*",
          "Q3 2018": "conference call | October 26, 2018*", "Q4 2018": "conference call | February 15, 2019*", "Q1 2019": "conference call | April 24, 2019**",
          "Q2 2019": "conference call | July 26, 2019*", "Q3 2019": "conference call | October 25, 2019*"}
_E = "https://www.eni.com/en-IT/media/press-release/"
WEBS = {"Q4 2019": ("q42019", "28 February 2020 - 8:00 AM CET", _E + "2020/02/eni-full-year-2019-and-fourth-quarter-results.html"),
        "Q1 2020": ("q12020", "24 April 2020 - 7:45 AM CEST", _E + "2020/04/eni-first-quarter-2020-results.html"),
        "Q4 2020": ("q42020", "19 February 2021 - 7:41 AM CET", _E + "2021/02/eni-fourth-quarter-2020-ceo-claudio-descalzi-comments-results.html"),
        "Q1 2021": ("q12021", "30 April 2021 - 7:45 AM CEST", _E + "2021/04/eni-first-quarter-2021-ceo-claudio-descalzi-comments-results.html"),
        "Q2 2021": ("q22021", "30 July 2021 - 8:23 AM CEST", _E + "2021/07/eni-results-for-the-second-quarter-and-half-year-2021.html"),
        "Q3 2021": ("q32021", "29 October 2021 - 7:45 AM CEST", _E + "2021/10/fr-eni-third-quarter-2021-results.html")}
HOUR = {}
for q, (a, day, *_) in REL.items():
    friday = after(day) > (dt.date.fromisoformat(day) + dt.timedelta(days=2)).isoformat()
    if q in CALROW:
        p, doc = CAL[day[:4]]
        quote(p, CALROW[q])
        words = quote(p, "are scheduled after the resolution of the Board of Directors" if CALROW[q].endswith("**") else "Press Release scheduled for issue before markets open")
        HOUR[q] = f"public by that day's Milan close: '{words}' ({doc})" if friday else f"'{words}' ({doc}); used from the next trading day"
        assert friday != CALROW[q].endswith("**")
    elif q in WEBS:
        assert friday
        HOUR[q] = f"public by that day's Milan close: the release's page on eni.com shows '{quote(os.path.join(D, 'web', WEBS[q][0] + '.rows.txt'), WEBS[q][1])}'"
    else:
        assert not friday
        HOUR[q] = "no hour given: used from the next trading day"
assert [q for q in HOUR if "public by" not in HOUR[q]] == ["Q1 2019", "Q2 2020", "Q3 2020"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 20-F, continuing operations (the latest year first)
# ══════════════════════════════════════════════════════════════════
OP, TOTAL = {}, {}
for v in F20:
    p, lo, ys = P20[v], at(P20[v], r"^CONSOLIDATED PROFIT STATEMENT DATA"), range(v, v - 5, -1)
    rev = row(p, r"(Net s|S)ales from continuing operations", 5, lo)
    net = row(p, r"Net profit \(loss\) attributable to Eni from continuing operations", 5, lo)
    e = row(p, r"Net profit \(loss\) attributable to Eni basic and diluted from continuing operations", 5, lo)
    sh = row(p, r"Weighted average number of ordinary shares outstanding \(fully diluted – shares million\)", 5, lo)
    A[(v, "IFRS")] = {y: {"rev": rev[i], "net": net[i], "eps": e[i], "shares": sh[i]} for i, y in enumerate(ys)}
    s = at(p, r"(?i)^Profit \(loss\) before income taxes \|")
    for i, y in enumerate(range(v, v - 3, -1)):
        A[(v, "IFRS")][y]["pretax"] = row(p, r"(?i)Profit \(loss\) before income taxes", 3, s)[i]
        A[(v, "IFRS")][y]["tax"] = -row(p, r"Income taxes", 3, s)[i]
    OP[v] = dict(zip(ys, row(p, r"Average daily production of hydrocarbons available for sale \(KBOE/d\) ?\(\d\)", 5, lo)))
    TOTAL[v] = dict(zip(ys, row(p, r"Net profit \(loss\) attributable to Eni basic and diluted", 5, lo)))

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the encodings of 2008-2017), each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
def quarter(p, rx, s, nth=0, sign=None):
    """(this quarter, the year-ago quarter): 'previous | label | quarter | year-ago | ...'. sign -1 takes only rows with an outflow."""
    n = 0
    for x, y, l in rows(p, rx, s):
        if len(x) == 1 and len(y) >= 2 and (sign is None or y[0] * sign > 0):
            if n == nth:
                quote(p, l)
                return y[0], y[1]
            n += 1
    raise AssertionError((p, rx))


def year(p, rx, s, nth=0):
    """(the year before, the year) of a fourth-quarter release's row: '... | quarter | year-ago | (%) | year | year before | (%)'."""
    n = 0
    for x, _, l in rows(p, rx, s):
        c = [z.strip() for z in l.split("|")]
        k = next(i for i, z in enumerate(c) if re.fullmatch(rx, z))
        y = [z for z in c[k + 1:] if NUM.fullmatch(z) or z == ".."]        # '..' stands for a change that is not meaningful
        if len(x) == 1 and len(y) in (4, 6):
            if n == nth:
                quote(p, l)
                i = 2 if len(y) == 4 else 3
                return num(y[i + 1]), num(y[i])
            n += 1
    raise AssertionError((p, rx))


SALES, PRE = r"(Net s|S)ales from operations", r"(?i)Profit \(loss\) before income taxes"
OE, GASR, REFR = r"Hydrocarbon production", r"Worldwide gas sales( ?(\(\*\)|⁽\*⁾))?", r"Total throughputs"
ADJ = r"Adjusted net profit \(loss\) attributable to Eni['’]s shareholders( - continuing operations)?"
NETR = r"Net profit \(loss\) attributable to Eni['’]s shareholders( - continuing operations)?"
SPR = r"Exclusion of special items ?(\(a\)|⁽ᵃ⁾)"
# a new gas conversion rate: (its sentence on the rate, its effect); the releases state the effect and print no row without it
GASRATE = {q: ("Effective January 1, 2019, Eni has updated the conversion rate of gas produced to 5,408 cubic feet of gas equals 1 barrel of oil", "2019-01-01", 9,
               r"The effect of this update on production expressed in boe was 9 kboe/d for the ") for q in ("Q3 2019", "Q4 2019")}
GASRATE.update({q: ("Effective January 1, 2020, Eni has updated the conversion rate of gas produced to 5,310 cubic feet of gas equals 1 barrel of oil", "2020-01-01", 16,
                    r"The effect of this update on production expressed in boe was 16 kboe/d for the ") for q in ("Q3 2020", "Q4 2020")})
SPEC, NETQ = {}, {}
SHARES = 3601.1                                    # the Q3 2015 release's count, until a release prints one again (Q3 2019)


def print_facts(q):
    global SHARES
    a, day, *_ = REL[q]
    p, s, nq, fy, sid = PREL[q], START[q], int(q[1]), int(q[3:]), ID[q]
    rev, pre = quarter(p, SALES, s), quarter(p, PRE, s)
    pl = at(p, r"(?i)\| PROFIT \(LOSS\) BEFORE INCOME TAXES \|", s)      # the profit and loss account; the per-share rows and the share count stand below it
    e = quarter(p, r"[-–] diluted", pl)
    if q == "Q4 2017":
        assert quarter(p, r"[-–] diluted", pl, 1) == e, "2017 and the fourth quarter of 2016 have no discontinued operations"
    ea = quarter(p, ADJ, s)
    oe, gs, ref = quarter(p, OE, s), quarter(p, GASR, s), quarter(p, REFR, s)
    ls = text(p).split("\n")[s:]
    if any(re.match(r"Weighted average number of (outstanding )?shares", l) for l in ls):
        n = at(p, r"^Weighted average number of (outstanding )?shares", pl)
        SHARES = quarter(p, r"[-–] diluted", n)[0]
        assert 3500 < SHARES < 3650
    else:
        assert (fy, nq) < (2019, 3), q
    cap = quarter(p, r"Capital expenditures?", s, sign=-1)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    note = f"{oe[0]:,.0f} vs {oe[1]:,.0f} thousand barrels of oil equivalent a day"
    if q in GASRATE:
        words, since, x, rx = GASRATE[q]
        quote(p, words)
        sentence(p, rx, s)
        note += f", as published; the gas conversion rate updated on {since} adds {x} of them"
    else:
        assert not any("kboe/d for the" in l and "effect of this update" in l for l in ls), q
    pure = [quarter(p, rx, s) for rx in (r"Throughputs in Italy", r"Throughputs in the rest of (Europe|World)")]
    me = r"Throughputs in the Middle East \(ADNOC Refining 20%\)"
    d = dt.date.fromisoformat(day)
    P = {"quarter": q, "fy": fy, "q": nq, "published": day, "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": HOUR[q],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "gas_bcm": gs[0], "gas_prior_bcm": gs[1], "ref_mt": ref[0], "ref_prior_mt": ref[1]},
         "sales_note": f"{'net ' if (fy, nq) < (2020, 3) else ''}sales from operations €{rev[0]:,.0f}M vs €{rev[1]:,.0f}M",
         "pretax_margin_note": f"profit before income taxes {mln(pre[0])} vs {mln(pre[1])}", "production_note": note,
         "eps_q": e[0], "eps_q_prior": e[1],
         "eps_note": f"the company's adjusted net result (before inventory holding gains or losses and special items) {mln(ea[0])} vs {mln(ea[1])}, shown only",
         "diluted_shares_m": SHARES, "capex_note": f"€{-cap[0]:,.0f}M vs €{-cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "gas_pct": pct(gs[1], gs[0]), "refining_pct": pct(ref[1], ref[0])}
    # Eni's share of ADNOC Refining, acquired on 2019-07-31, is in the total from the Q1 2020 release. Where the release itself compares without it (Q1 and Q2
    # 2020: none a year ago) the signal takes that comparison, the rule of the production rows of 2010 and 2012; from Q3 2020 both quarters hold it
    if q in ("Q1 2020", "Q2 2020", "Q3 2020"):
        z = [(x, y, l) for x, y, l in rows(p, me, s)][0]
        quote(p, z[2])
        gulf = (z[1][0], z[1][1] if q == "Q3 2020" else 0.0)
        assert abs(ref[0] - gulf[0] - pure[0][0] - pure[1][0]) < 0.011 and abs(ref[1] - gulf[1] - pure[0][1] - pure[1][1]) < 0.011, (q, ref, gulf, pure)
        if q == "Q3 2020":
            quote(p, "including ADNOC Refining throughputs, effective since August 1, 2019")
            P["refining_note"] = "with Eni's 20% of ADNOC Refining from August 1, 2019"
        else:
            like = round(ref[0] - gulf[0], 2)
            P["raw"]["ref_mt"], P["refining_pct"] = like, pct(ref[1], like)
            P["refining_with_adnoc_mt"] = ref[0]
            how = sentence(p, {"Q1 2020": r"When excluding this effect, throughputs declined by 14%",
                               "Q2 2020": r"were 3\.65 mmtonnes in the second quarter 2020, down by 35%"}[q], s)
            assert round(-P["refining_pct"]) == int(re.search(r"by (\d+)%", how).group(1)), (q, P["refining_pct"])
            P["refining_note"] = f"the company's comparison without its 20% of ADNOC Refining, acquired in July 2019: '{how}'; {ref[0]:.2f} with it"
    else:
        assert not [1 for x in rows(p, me, s)] and abs(ref[0] - pure[0][0] - pure[1][0]) < 0.011, (q, ref, pure)
        if q == "Q4 2020" or fy == 2021:      # 'the rest of World' from the Q4 2020 release, with ADNOC Refining in both years
            quote(p, "Throughputs in the rest of World")
            P["refining_note"] = "with Eni's 20% of ADNOC Refining in both quarters"
    if nq == 4:
        r, t, x, o = year(p, SALES, s), year(p, PRE, s), year(p, r"Income taxes", pl), year(p, OE, s)
        ye = year(p, r"[-–] diluted", pl)
        w = [3601.1, 3601.1] if fy < 2019 else list(year(p, r"[-–] diluted", at(p, r"^Weighted average number of (outstanding )?shares", pl)))
        nr = next(i for i, l in enumerate(text(p).split("\n")) if i > s and re.search(r"\| *Net profit \(loss\) attributable to Eni['’]s shareholders( - continuing operations)? \|", l) and "€" not in l)
        n2, sp = year(p, NETR, nr), year(p, SPR, nr)
        SPEC[fy], NETQ[fy] = -sp[1], n2[1]                      # the company's own net sum of special items after tax for the year
        rel, y2 = f"{q} release", f"FY{fy % 100:02d}"
        P["fy_actual"] = f = {
            "fy": fy, "fy_label": y2, "eps_normalized": ye[1], "revenue_eur_b": r[1] / 1000, "diluted_shares_m": w[1],
            "normalization_note": f"{y2} {eur(ye[1])} net profit per share from continuing operations, fully diluted, from the {rel}",
            "pretax_margin": round(t[1] / r[1] * 100, 2),
            "pretax_margin_note": f"{y2} profit before income taxes {mln(t[1])} / net sales from operations €{r[1]:,.0f}M ({rel})",
            "sales_growth": pct(r[0], r[1]), "production_pct": pct(o[0], o[1]),
            "production_note": f"{o[1]:,.0f} thousand barrels of oil equivalent a day vs {o[0]:,.0f}, {rel}",
            "tax_rate": round(-x[1] / t[1], 4),
            "tax_note": f"{y2} effective rate: income taxes {mln(-x[1])} / profit before income taxes {mln(t[1])}", "eps_basis": "from continuing operations"}
        prior = A[(fy - 1, "IFRS")][fy - 1]            # the year before is the last 20-F's, unchanged: nothing to restate
        assert r[0] == prior["rev"] and t[0] == prior["pretax"] and (ye[0] == prior["eps"] or q == "Q4 2017"), (q, r, t, ye, prior)
        if fy >= 2019:
            f["eps_normalized"], f["eps_reported"] = None, ye[1]
            f["excluded_note"] = EXCL[2014](n2[1], sp[1]) if fy == 2019 else EXCL[2016](ye[1], n2[1], sp[1])
            f["normalization_note"] = f"{y2} {eur(ye[1])} net profit per share, fully diluted, from the {rel}, is excluded: {f['excluded_note']}"
    return P


PRINTS = [print_facts(q) for q in REL]
F["prints"] += PRINTS

# ══════════════════════════════════════════════════════════════════
# 4. The one-off test of each year, on the figures of each filing that reports the year and lists its items (€M after tax; + is a benefit)
# ══════════════════════════════════════════════════════════════════
charge_fails, benefit_fails = b["charge_fails"], b["benefit_fails"]
assert NETQ == {2017: 3427, 2018: 4226, 2019: 148, 2020: -8563} and SPEC == {2017: 860, 2018: -297, 2019: -2885, 2020: -6884}, (NETQ, SPEC)
TESTS = [{"fy": y, "source": ID[f"Q4 {y}"], "net_m": NETQ[y], "special_items_m": SPEC[y], "kept": y in (2017, 2018)} for y in NETQ]
SPEC20 = {}
for v in F20:                                     # each 20-F lists three years, inventory holding and the identified items each in its own row
    p = P20[v]
    n = row(p, r"GAAP measure of net profit( \(loss\))?", 3) if v < 2020 else [A[(v, "IFRS")][y]["net"] for y in (v, v - 1, v - 2)]
    x = row(p, r"Identified net \(gains\) losses, post tax ?(\(\d\))?", 3)
    i = row(p, r"Inventory holding \(gains\) and losses, post tax", 3)
    for j, y in enumerate((v, v - 1, v - 2)):
        assert n[j] == A[(v, "IFRS")][y]["net"]
        SPEC20[(v, y)] = -x[j]
        kept = n[j] > 0 and not charge_fails(n[j], -x[j]) and not benefit_fails(n[j], -x[j])
        assert kept == (y in (2017, 2018)), (v, y, n[j], x[j])
        TESTS.append({"fy": y, "source": K[v], "net_m": n[j], "special_items_m": -x[j], "kept": kept})
assert SPEC20[(2017, 2015)] == -7973 and A[(2017, "IFRS")][2015]["net"] == -7952    # €21M without the items: a derived figure, printed nowhere (€0.01 a share)
assert all(A[(v, "IFRS")][y]["eps"] == z for v, y, z in ((2017, 2014, 0.48), (2018, 2014, 0.48), (2017, 2013, 1.60)))      # FY2014 as in the 20-F for FY2016
F["one_off_tests"] += sorted(TESTS, key=lambda z: (pub(z["source"]), z["fy"]))
F["one_off_after_tax_m"].update({str(y): float(x) for y, x in SPEC.items()})
F["total_eps_by_20f"].update({str(v): {str(y): x for y, x in sorted(t.items())} for v, t in TOTAL.items()})

# ══════════════════════════════════════════════════════════════════
# 5. The year as the statements the Board approves in March change it before the 20-F
# ══════════════════════════════════════════════════════════════════
for key, fy in (("BOARD17", 2017), ("BOARD18", 2018), ("BOARD20", 2020)):
    p, sid, y2 = six(PR[key][0]), ID[key], f"FY{fy % 100:02d}"
    lo = at(p, "^" + re.escape(PR[key][2]))
    c = lambda lab, nth=0: split_row(p, lab, lo, nth)[1][:2]
    r, t, x = c(r"(Net s|S)ales from operations"), c(r"(?i)Profit \(loss\) before income taxes"), c(r"Income taxes")
    e = c(r"[-–] basic")                          # the 20-F's 'basic and diluted' figure; the statement for 2020 gives the diluted loss as €(2.41)
    c0 = A[(fy, "IFRS")][fy]
    assert (e[0], r[0], t[0], -x[0]) == (c0["eps"], c0["rev"], c0["pretax"], c0["tax"]), (key, e, r, t, x, c0)
    src = F["sources"][sid]["title"].split(" (")[0].replace("Eni, ", "")
    z = {"fy": fy, "published": pub(sid), "source": sid, "eps_normalized": e[0], "revenue_eur_b": r[0] / 1000,
         "normalization_note": f"{y2} {eur(e[0])} net profit per share from continuing operations, as approved by the Board ({src})", "pretax_margin": round(t[0] / r[0] * 100, 2),
         "pretax_margin_note": f"{y2} profit before income taxes {mln(t[0])} / net sales from operations €{r[0]:,.0f}M ({src})",
         "tax_rate": round(-x[0] / t[0], 4), "tax_note": f"{y2} effective rate: income taxes {mln(-x[0])} / profit before income taxes {mln(t[0])} ({src})", "eps_basis": "from continuing operations"}
    if fy == 2020:
        z.update(eps_normalized=None, eps_reported=e[0], normalization_note=z["normalization_note"] + ", still excluded",
                 excluded_note=f"a loss of {eur(e[0])} a share from continuing operations; no published figure excludes only its special items")
    F["recasts"].append(z)
f19, c19 = PRINTS[8]["fy_actual"], A[(2019, "IFRS")][2019]      # FY2019's statements were approved with the Q4 release: nothing to recast
assert (f19["eps_reported"], f19["revenue_eur_b"], f19["pretax_margin"]) == (c19["eps"], c19["rev"] / 1000, round(c19["pretax"] / c19["rev"] * 100, 2))
assert [z["published"] for z in F["recasts"]] == sorted(z["published"] for z in F["recasts"])

# ══════════════════════════════════════════════════════════════════
# 6. Production outlooks, display only
# ══════════════════════════════════════════════════════════════════
G = [("Q4 2017", 2018, r"Expected a 3% growth rate in 2018 FY production"),
     ("Q1 2018", 2018, r"the Company has raised its initial growth forecast and now expects a 4% increase for the FY 2018 vs\. 2017, equalling to a production level of about 1\.9 million boe/d"),
     ("Q2 2018", 2018, r"the Company is forecasting a 4% increase for the FY 2018 vs\. 2017 at a Brent price scenario of 60 \$/bbl, equalling to a production level of about 1\.9 million boe/d"),
     ("Q3 2018", 2018, r"assuming the budget Brent price scenario of 60 \$/barrel, expected a roughly 3% growth in the FY 2018 vs\. 2017"),
     ("20-F 2018", 2019, r"In 2019, we expect a production growth of approximately 2\.5% at constant Brent prices and excluding the effects of portfolio transactions"),
     ("Q1 2019", 2019, r"the growth rate for 2019 is confirmed at 2\.5% y-o-y, under a Brent price forecast of 62 \$/bbl and net of portfolio transactions"),
     ("Q2 2019", 2019, r"reaffirmed the target of a production growth rate in the range of 2%-2\.5% y-o-y, assuming a Brent price forecast of 62 \$/bbl and net of portfolio transactions"),
     ("Q3 2019", 2019, r"reaffirmed the target of a production plateau in the range of 1\.87 -1\.88 mmboe/d, assuming a Brent price forecast of 62 \$/bbl"),
     ("20-F 2019", 2020, r"production in 2020 is expected to be between 1\.8 and 1\.84 million barrels of oil equivalent per day"),
     ("Q1 2020", 2020, r"Expected a production level of 1\.75–1\.80 mboe/d in 2020, which is lower than initial projections due to capex curtailments, COVID-19 effects"),
     ("Q2 2020", 2020, r"Expected production of 1\.71–1\.76 mboe/d in 2020 including OPEC\+ cuts, in line with the earlier guidance"),
     ("Q3 2020", 2020, r"Confirmed 2020 production target within the range of 1\.72-1\.74 mboe/d including OPEC\+ cuts"),
     ("PLAN21", 2021, r"For 2021, a transition year before fully recovering from Covid-19, production guidance is confirmed at around 1\.7Mboed"),
     ("Q1 2021", 2021, r"Reaffirming the guidance for hydrocarbon production at about 1\.7 million boe/d for the FY, assuming OPEC\+ cuts of about 35 kboe/d through the year on average"),
     ("Q2 2021", 2021, r"Reaffirming the guidance for hydrocarbon production at about 1\.7 million boe/d for the FY 2021"),
     ("Q3 2021", 2021, r"Reaffirmed the guidance for hydrocarbon production at almost 1\.7 mln boe/d for the FY 2021")]
for w, fy, rx in G:
    f, doc, lo = ((P20[int(w[5:])], f"20-F for FY{w[5:]}", 0) if w.startswith("20-F") else (PREL[w], f"{w} release", START[w]) if w in REL
                  else (six(PR[w][0]), f"press release of {PR[w][1]}", 0))
    F["guides"].append({"fy": fy, "published": pub(ID[w]), "source": ID[w], "doc": doc, "production_quote": sentence(f, rx, lo)})

# ══════════════════════════════════════════════════════════════════
# 7. History vintages, the ten fiscal years to the latest one
# ══════════════════════════════════════════════════════════════════
BIZ = {y: "engages in the exploration, development and production of hydrocarbons, in the supply and marketing of gas, LNG and power, in the refining and marketing of petroleum products, in the production and marketing of basic "
          "petrochemicals, plastics and elastomers and in commodity trading" for y in (2017, 2018, 2019)}
BIZ[2020] = ("engages in the exploration and production of oil and natural gas, processing, transportation and refining of crude oil, transport of natural gas, storage and distribution of petroleum products and the production of "
             "base chemicals, plastics and elastomers")
VOL = "Prices of oil and natural gas have a history of volatility due to many factors that are beyond Eni’s control."
LOWER = "Lower prices from one year to another negatively affect the Group’s consolidated results of operations and cash flow."
PRICE = {2017: VOL + "|" + LOWER, 2018: VOL + "|" + LOWER,
         2019: "Because it is a commodity business, the price of crude oil has a history of volatility and is influenced by a number of macro-factors that are beyond management’s control.|"
               "Lower oil and gas prices over prolonged periods of time or, in the worst of the scenarios, a structural decline in oil and gas prices may have material adverse effects on Eni’s performance and business outlook",
         2020: "The price of crude oil has a history of volatility because, like other commodities, it is cyclical and is influenced by several macro-factors that are beyond management’s control.|"
               "Lower hydrocarbon prices from one year to another negatively affect the Group’s consolidated results of operations and cash flow."}
COMP = {**{y: "Eni faces strong competition in each of its business segments." for y in (2017, 2018, 2019)},
        2020: "There is strong competition worldwide, both within the oil industry and with other industries, to supply energy and petroleum products to the industrial, commercial and residential energy markets"}
GH = {2017: "may increasingly focus on suppressing the demand for fossil fuels, which could negatively impact demand for oil and natural gas",
      2018: "will reduce local demand for fossil fuels, thus negatively affecting global demand for oil and natural gas",
      2019: "will likely reduce local demand for fossil fuels in the long-term, thus negatively affecting global demand for oil and natural gas",
      2020: "are expected to bring about a gradual reduction in the use of fossil fuels over the medium to long-term, notably through the diversification of the energy mix, likely reducing local demand for fossil fuels and negatively affecting global demand for oil and natural gas"}
MORE = {2017: "could bring about a gradual reduction in the use of fossil fuel over the long-term, notably through the diversification of the energy mix",
        2018: "are expected to bring about a gradual reduction in the use of fossil fuel over the medium to long-term, notably through the diversification of the energy mix",
        2019: "are expected to bring about a gradual reduction in the use of fossil fuels over the medium to long-term, notably through the diversification of the energy mix", 2020: None}
# the FY2019 20-F on its own cost of capital: a premium on the sector, not on Eni
SECTOR = {2019: "a step-up in the equity risk premium applied by financial markets to the oil&gas sector reflecting recent underperformance of the sector and uncertainties over future returns considering the structural decline in "
                "hydrocarbons prices and the risks associated with the energy transition"}
EV = {2018: "mass-adoption of electric vehicles reduce the worldwide demand for oil and natural gas by a large amount",
      2019: "mass-adoption of electric vehicles trigger a structural decline in the worldwide demand for oil and natural gas",
      2020: "mass-adoption of electric vehicles trigger a structural decline in worldwide demand for oil and natural gas"}
CLOUDQ = {2017: "The adoption of new technologies, such as the Internet of things (IoT) or the migration to the cloud", 2018: "The adoption of new technologies, such as the Internet of things (IoT) or the migration to the cloud",
          2019: "The adoption of new technologies, such as the Internet of Things (IoT) or the migration to the cloud", 2020: "The adoption of new technologies, such as the Internet of Things (IoT) or the migration to the cloud"}
NAMES = {y: ("Exploration & Production", "Gas & Power", "Refining & Marketing and Chemicals") for y in (2017, 2018, 2019)}
NAMES[2020] = ("Exploration & Production", "Global Gas & LNG Portfolio", "Refining & Marketing and Chemicals", "Eni gas e luce, Power & Renewables")
SEG0 = {2017: "19,525 | 16,089 | 21,436", 2018: "25,744 | 19,525 | 16,089", 2019: "23,572 | 25,744 | 19,525", 2020: "13,590 | 23,572 | 25,744"}
DIV = {2017: 0.80, 2018: 0.83, 2019: 0.86, 2020: 0.36}
SEAM = {v: (f"2012-{v} from continuing operations, without Snam and Saipem, Versalis among them and exploration on the successful-effort method, 2011 without Snam, Saipem and Versalis"
            + {2017: ", 2008-2010 without Snam only", 2018: ", 2009-2010 without Snam only", 2019: ", 2010 without Snam only", 2020: ""}[v]) for v in F20}
PLAIN = "a loss of €(2.21) a share from continuing operations; no published figure excludes only its special items"
X16 = EXCL[2016](-0.29, -1051, 831)
X19 = EXCL[2014](148, 2885)
OUTX = {2017: {2015: PLAIN + " (this 20-F lists €7,973M of them after tax beside a loss of €7,952M; it prints no result without them)", 2016: X16},
        2018: {2015: PLAIN, 2016: X16}, 2019: {2015: PLAIN, 2016: X16, 2019: X19}, 2020: {2015: PLAIN, 2016: X16, 2019: X19, 2020: EXCL[2016](-2.42, -8635, 6940)}}
WORD = {"ECOMMERCE": b["WORD"]["ECOMMERCE"], "STREAMING": b["WORD"]["STREAMING"], "CRYPTO": r"(?i)crypto|bitcoin|blockchain"}
for v in F20:
    p, ys = P20[v], range(v - 9, v + 1)
    e, r, s = ({y: latest(y, v, k) for y in ys} for k in ("eps", "rev", "shares"))
    x_ = OUTX[v]
    assert all(e[y][0] > 0 for y in ys if y not in x_) and all(y in ys for y in x_)
    c = A[(v, "IFRS")][v]
    cf = at(p, r"^Dividends paid to Eni[’']s shareholders \|")
    dv = -row(p, r"Dividends paid to Eni[’']s shareholders", 3, cf)[0]
    cash = row(p, r"Cash and cash equivalents – end of the year ?(\([a-z]\)|\(excluding discontinued operations\))?", 3, cf)[0]
    op = at(p, r"^Net cash provided by operating activities \|")
    ocf = row(p, r"Net cash provided by operating activities", 3, op)[0]
    cap = abs(row(p, r"Capital expenditures", 3, op)[0])
    assert 0 < cap < ocf
    if v == 2019:                                 # the buyback of 2019, the only one of these years (the 20-F for FY2020 prints it under 2019)
        assert split_row(p, r"Acquisition of treasury shares", cf)[1] == [-400]
        bb = "€400M of net purchases of treasury shares"
    else:
        lab = [l for l in text(p).split("\n")[cf:cf + 12] if "treasury shares |" in l]
        assert lab == ([] if v < 2019 else ["Acquisition of treasury shares | (400)"]), (v, lab)
        bb = "no net purchase of treasury shares"
    seg0 = next(i for i, l in enumerate(text(p).split("\n")) if l == f"Exploration & Production | {SEG0[v]}")
    groups = []
    for name in NAMES[v]:
        z = row(p, re.escape(name), 3, seg0)
        groups.append([name, z[0] / 1000, pct(z[1], z[0])])
    assert row(p, r"Dividend per share \(euro\) ?\(1\)", 5)[0] == DIV[v]
    yy = f"FY{v % 100:02d}"
    pl = " ".join(quote(p, z) for z in PRICE[v].split("|"))
    gh = quote(p, GH[v])
    assert not any(re.search(rx, text(p)) for rx in WORD.values()) and len(re.findall(r"(?i)\bcloud\b", text(p))) == 1, v
    st = row(p, r"Number of service stations at period end \(in Italy and rest of Europe\)", 5)[0]
    F["history_vintages"].append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({z[1] for d in (e, r, s) for z in d.values()}, key=lambda t: -int(t[2:])))),
        "company": "Eni S.p.A.", "exchange": "Borsa Italiana", "listed_symbol": "ENI", "fy_label": yy,
        "why": (f"Eni '{quote(p, BIZ[v])}'; '{pl}'; '{quote(p, COMP[v])}'; and among its risk factors, climate rules '{gh}' (its own 20-F for FY{v}): earnings that move with the "
                "commodity cycle, by the company's own account"),
        "theme_words": {"ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "crypto"}, "cloud_quote": quote(p, CLOUDQ[v]),
        "transition": {"doc": f"20-F for FY{v}", "risk_quote": gh, "more": quote(p, MORE[v]) if MORE[v] else None, **({"sector": quote(p, SECTOR[v])} if v in SECTOR else {})},
        **({"ev": {"doc": f"20-F for FY{v}", "risk_quote": quote(p, EV[v]), "stations": f"{st:,.0f} service stations in Italy and the rest of Europe at the end of {v}"}} if v in EV else {}),
        "eps_normalized": {str(y): z[0] for y, z in e.items() if y not in x_}, "eps_sources": {str(y): z[1] for y, z in e.items()},
        "eps_excluded": {str(y): z for y, z in x_.items()}, "eps_reported": {str(y): e[y][0] for y in x_},
        "revenue_eur_b": {str(y): z[0] / 1000 for y, z in r.items()}, "revenue_sources": {str(y): z[1] for y, z in r.items()},
        "diluted_shares_m": {str(y): z[0] for y, z in s.items()}, "shares_sources": {str(y): z[1] for y, z in s.items()},
        "eps_basis": "from continuing operations", "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(c["pretax"] / c["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{yy} profit before income taxes {mln(c['pretax'])} / net sales from operations €{c['rev']:,.0f}M (20-F for FY{v})",
        "prev_fy_sales_growth": pct(A[(v, "IFRS")][v - 1]["rev"], c["rev"]), "prev_fy_production_pct": pct(OP[v][v - 1], OP[v][v]),
        "prev_fy_production_note": f"{OP[v][v]:,.0f} thousand barrels of oil equivalent a day available for sale vs {OP[v][v - 1]:,.0f}, 20-F for FY{v}",
        "tax_rate": round(c["tax"] / c["pretax"], 4),
        "tax_note": f"{yy} effective rate: income taxes {mln(c['tax'])} / profit before income taxes {mln(c['pretax'])} (20-F for FY{v})",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": yy, "fcf_note": f"operating cash flow €{ocf:,.0f}M less capital expenditures €{cap:,.0f}M",
        "cash_b": round(cash / 1000, 3), "cash_return_text": f"{bb} and €{dv:,.0f}M of dividends paid to Eni's shareholders in {yy}",
        "business_line": ", ".join(NAMES[v]),
        "normalization": (f"reported net profit per share, basic and diluted, each year from the latest 20-F that reports it, IFRS throughout: {SEAM[v]} (seams, as published); the company's adjusted net "
                          "profit also leaves out inventory holding gains and losses, which recur every year, so it is not used; "
                          + "; ".join(f"FY{y % 100:02d} {eur(e[y][0])} is excluded: {z}" for y, z in x_.items())),
        "groups": groups, "groups_basis": f"{yy} net sales from operations, inter-segment sales included (20-F for FY{v}; corporate and other activities and eliminations not shown)",
        "dividend_annual": DIV[v], "dividend_note": f"the FY{v} dividend, €{DIV[v]:.2f} (20-F for FY{v})"})
for q in REL:
    t = "\n".join(text(PREL[q]).split("\n")[START[q]:START[q] + 1500])
    if q == "Q4 2020":                            # the plan's own press release follows in the same 6-K and announces a live streaming of its presentation
        t = t.split("Eni strategic plan 2021-2024: towards zero emissions")[0]
    for k, rx in {**WORD, "CLOUD": r"(?i)\bcloud\b"}.items():
        assert not re.search(rx, t), (q, k)

# the year's dividend: the Board's proposal, and from 2020 the year's own rate where a release states that it will be paid (the r2 dividend rule)
for w, x, rx, how in (("Q4 2017", 0.80, r"The Board of Directors intends to submit a proposal for distributing a dividend of €0\.80 per share", "the FY2017 dividend the Board proposes"),
                      ("Q4 2018", 0.83, r"The Board of Directors intends to submit a proposal for distributing a dividend of €0\.83 per share", "the FY2018 dividend the Board proposes"),
                      ("Q4 2019", 0.86, r"The Board of Directors intends to submit a proposal for distributing a dividend of €0\.86 per share", "the FY2019 dividend the Board proposes"),
                      ("POLICY20", 0.36, r"The floor dividend will be paid in 2020 notwithstanding today’s forecast of an annual average Brent price of 40\$/barrel: one third of the amount will be paid in September with the interim dividend and "
                                         r"two thirds in May 2021 with the final dividend", "the FY2020 floor dividend, €0.36 a share"),
                      ("Q4 2020", 0.36, r"The Board of Directors intends to submit a proposal for distributing a dividend of €0\.36 per share", "the FY2020 dividend the Board proposes"),
                      ("Q2 2021", 0.86, r"an annual dividend of €0\.86/sh\. for the fiscal year 2021", "the FY2021 dividend")):
    f, doc, lo = (PREL[w], f"{w} release", START[w]) if w in REL else (six(PR[w][0]), f"press release of {PR[w][1]}", 0)
    F["dividends"].append({"published": pub(ID[w]), "source": ID[w], "annual": x, "note": f"{how} ({doc}: '{sentence(f, rx, lo)}')"})
quote(six(PR["POLICY20"][0]), "an annual dividend composed of a floor amount currently set at 0.36 euros per share when the annual Brent scenario is at least 45 $/barrel, and a growing variable component")
for q, x, rx in (("Q2 2018", 0.42, r"I will propose an interim dividend of €0\.42 per share"), ("Q2 2019", 0.43, r"the proposal of an interim dividend of €0\.43 per share"),
                 ("INTERIM20", 0.12, r"an interim dividend for the fiscal year 2020 of € ?0\.12 per share"),
                 ("Q2 2021", 0.43, r"the Board of Directors approved the distribution of 50% of the expected dividend, equal to €0\.43/sh, as 2021 interim dividend to be paid in September")):
    F["interim_dividends"].append({"published": pub(ID[q]), "source": ID[q], "fy": 2020 if q == "INTERIM20" else int(q[3:]), "interim": x,
                                   "quote": sentence(PREL[q], rx, START[q]) if q in REL else sentence(six(PR[q][0]), rx)})

# ══════════════════════════════════════════════════════════════════
# 8. Company matters, text only: from the first Eni document used that states them until the next 20-F, the latest statement of each
# ══════════════════════════════════════════════════════════════════
BB, MOZ, OPL, ZO, NO, AD, CV, OR, RE, SH = ("share buyback", "Mozambique, Area 4", "block OPL 245, Nigeria", "Zohr, Egypt", "Norway", "ADNOC Refining", "COVID-19", "business structure", "retail and renewables", "dividend")
LT = "long-term plan"
M = [(SH, "PLAN18", r"2018 dividend proposal: €0\.83 per share \(\+3\.75% vs 2017\)"),
     (MOZ, 2017, r"sale of a 25% indirect interest in the Area 4 block, offshore Mozambique, through the sale of a 35\.7% stake in Mozambique Rovuma Venture"),
     (ZO, 2017, r"In March 2018, Eni signed an agreement with Mubadala Petroleum for the divestment of an additional 10% interest in Zohr for a cash consideration of \$934 million"),
     (OPL, 2017, r"The acquisition of the OPL 245 property made by Eni in 2011 is the subject of certain judicial proceedings"),
     ("Italian refineries", 2017, r"carried out a preventive seizure of the oil products meters at Eni’s refineries and depots in Italy"),
     ("accounting standards", "Q1 2018", r"For both standards Eni elected to apply the cumulative effect method, whereby the retrospective re-measurement of net equity is recognized as restatement of the opening balance of net equity at January 1, 2018"),
     (NO, "Q2 2018", r"Strengthened Eni presence in Norway following the agreement to merge the subsidiary Eni Norge AS with Point Resources"),
     (AD, "ADNOC", r"Eni and ADNOC signed today a Share Purchase Agreement to enable Eni to acquire from ADNOC a 20% equity interest in ADNOC Refining"),
     (NO, "Q4 2018", r"finalized the business combination between Eni Norge and Point Resources, leading to the creation of Vår Energi, an equity-accounted joint venture \(Eni’s interest 69\.6%\)"),
     (SH, "PLAN19", r"Eni intends to increase the 2019 dividend to €0\.86 per share"),
     (BB, "PLAN19", r"to start a four-year share buyback programme with a capital allocation of €400 million in 2019"),
     (NO, 2018, r"Vår Energi, an equity-accounted joint venture \(Eni’s interest 69\.6%\) that will develop the activities of the two partners in Norway targeting a production plateau of 250 kboe/d in 2023"),
     (AD, 2018, r"The total consideration of the deal amounts to \$3\.3 billion, net of acquired debt"),
     (OPL, 2018, r"The acquisition of the OPL 245 property made by Eni in 2011 is the subject of certain judicial proceedings"),
     (BB, "BUYBACK19", r"has approved measures to begin the 2019 share buy-back programme, in the maximum amount of €400,000,000 and up to a maximum of 67,000,000 shares"),
     ("Chief Executive Officer", "NOTICE", r"received a warranty notice by the Prosecution office in Milan, Italy, alleging that Mr\. Descalzi did not disclose – as per art\. 2629 bis of the Italian Civil Code – a potential conflict of interest with regards to "
                                           r"the relations between Eni Congo S\.A\. and the group Petroservice"),
     (NO, "Q3 2019", r"announced the acquisition of ExxonMobil’s upstream assets in Norway, which are expected to produce 150 kboe/d in 2019, with a production target in excess of 350 kboe/d by 2023"),
     (AD, "Q3 2019", r"Closed the acquisition of 20% stake in ADNOC Refining in Abu Dhabi, for a consideration of \$3\.24 billion"),
     (NO, "Q4 2019", r"finalized the acquisition of ExxonMobil’s upstream assets in Norway, with annual production of 150 kboe/d, for a total consideration of \$4\.5 billion fully financed by the JV"),
     (LT, "PLAN20", r"The production of oil and gas is expected to reach a plateau in 2025 followed by a flexible decline in the following years mainly for the oil component"),
     (SH, "PLAN20", r"a dividend of €0\.89 per share, an increase of 3\.5%"),
     (BB, "COVID", r"to withdraw the proposal to authorise the purchase of treasury shares at the Shareholder Meeting of 13 May 2020, with a total amount of €400 million in 2020"),
     (CV, "COVID", r"to update the commodities scenario for the years 2020 and 2021, downgrading the forecasts on the Brent price to 40-45 dollars in 2020 and 50-55 dollars in 2021"),
     (CV, 2019, r"crude oil prices took a hit due to a sudden drop in demand triggered by the outbreak of a pandemic disease known as COVID-19"),
     (AD, 2019, r"Closed the acquisition of a 20% interest in ADNOC Refining in Abu Dhabi, for a consideration of \$3\.24 billion"),
     (OPL, 2019, r"The first instance trial of the Milan Prosecutor.s OPL 245 charges began before the Court of Milan on June 20, 2018 and is currently ongoing"),
     (BB, 2019, r"The program will be reconsidered when the Brent price for the referenced year, which is the benchmark for decisions relating to the buyback plan activation, is at least equal to 60\$/barrel"),
     (OR, "GROUPS", r"The new Eni will have two business groups – Natural Resources and Energy Evolution"),
     (CV, "PRICES", r"The revised scenario adopted by Eni foresees a long-term price of the marker Brent of 60 \$/barrel in 2023 real terms compared to the previous assumption of 70 \$/barrel"),
     (SH, "POLICY20", r"an annual dividend composed of a floor amount currently set at 0\.36 euros per share when the annual Brent scenario is at least 45 \$/barrel, and a growing variable component which will increase when the Brent price grows above \$45"),
     ("share capital", "CANCEL", r"the new composition of the fully paid-up share capital following the cancellation of 28,590,482 treasury shares"),
     (SH, "PLAN21", r"dividend floor set at €0\.36 at \$43/bbl vs the previous level of \$45/bbl"),
     (BB, "PLAN21", r"€300mln/year buyback to re-start at \$56/bbl"),
     (RE, "PLAN21", r"Today we are also announcing the merge of our renewable and retail businesses"),
     (OPL, 2020, r"at the hearing of March 17, 2021 the judge fully acquitted all the defendants, since there was no case"),
     (OR, 2020, r"In June 2020, Eni’s Board of Directors established a new organizational structure with two business groups to align with the Company’s decarbonization strategy"),
     (RE, 2020, r"To maximize the synergies between the retail business and the renewable power business we intend to merge the two businesses"),
     (SH, 2020, r"The floor dividend is expected to be reassessed periodically to factor in the Company’s progress at delivering on its strategy and industrial targets"),
     (BB, 2020, r"In 2020, in order to preserve the Company’s cash flow we decided to suspend the buy-back program of Eni’s shares"),
     (RE, "RETAIL", r"has approved the launch of a strategic project to define and evaluate the industrial and financial plans of the new corporate entity that will result from the union between the retail and renewable energy activities"),
     ("Angola", "Q2 2021", r"signed a memorandum of understanding with bp to evaluate the combination of the respective upstream portfolios in the country"),
     (BB, "Q2 2021", r"the start of a buy-back program of €400 million"),
     (SH, "Q2 2021", r"an annual dividend of €0\.86/sh\. for the fiscal year 2021"),
     (RE, "IPO", r"has approved the launch of a process for an Initial Public Offering and listing of shares in Eni’s newly merged Gas&Power retail and renewables business"),
     (BB, "Q3 2021", r"as of October 22, 2021, 17\.63 mln shares were purchased at a cost of €197 mln")]
new = []
for key, w, rx in M:
    if isinstance(w, int):
        sid, f, doc, lo = K[w], P20[w], f"20-F for FY{w}", 0
    elif w in REL:
        sid, f, doc, lo = ID[w], PREL[w], f"{w} release", START[w]
    else:
        sid, f, doc, lo = ID[w], six(PR[w][0]), f"press release of {PR[w][1]}", 0
    new.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(f, rx, lo)})
new.sort(key=lambda m: m["published"])
F["company_matters"] += new

# ══════════════════════════════════════════════════════════════════
# 9. The closes as traded against the reference prices of the 20-Fs for FY2017 and FY2018, the last to print them
# ══════════════════════════════════════════════════════════════════
for v in (2017, 2018):
    p = P20[v]
    l = next(z for z in text(p).split("\n")[at(p, r"(?i)^\(euro per share\) \| "):] if re.match(rf"{v} \| [\d.]+ \| [\d.]+ \|", z))
    quote(p, l)
    hi, lo_ = (float(z) for z in l.split(" | ")[1:3])
    c = [x for d, x in CLOSE.items() if d[:4] == str(v)]
    assert abs(max(c) / hi - 1) < 0.003 and abs(min(c) / lo_ - 1) < 0.003, (v, max(c), hi, min(c), lo_)
    F["price_basis"]["yearly_high_low"][str(v)] = [hi, lo_]
    F["price_basis"]["sources"][str(v)] = K[v]
assert not any(re.search(r"high and low reference prices", text(P20[v])) for v in (2019, 2020))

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
with open(os.path.join(D, "checklist_eni_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
