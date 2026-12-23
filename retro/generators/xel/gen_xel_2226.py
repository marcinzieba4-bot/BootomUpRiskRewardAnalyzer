#!/usr/bin/env python3
"""Extend retro/facts/XEL.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_xel.py, gen_xel_1013.py, gen_xel_1417.py and gen_xel_1821.py: Xcel Energy Inc.'s consolidated figures
and per-share data only; each raw figure is read from its own labelled row (kept in the fact and written to the verbatim checklist);
every rate, margin and change is computed, never typed; every quoted sentence or table fragment is asserted present in its own filing
word for word. Only filings accepted on or before 2026-12-18 are read. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 72903 <dir>
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/xel/gen_xel_2226.py --filings <dir> --facts-in <the 2008-2021 sheet> [--out retro/facts/XEL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_xel_2226.json

(The 2008-2021 sheet is retro/facts/XEL.json at 3d0c3bbb06.) From the FY2021 10-K Item 6 is reserved: each vintage takes its three years from
the statement of income and the older ones from the latest 10-K that reported them. What the batch reads and decides is in
retro/README.md, "XEL 2022-2026".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 72903
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("XEL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "XEL.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").replace("¢", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has_row(p, label, start=0):
    try:
        row(p, label, start=start)
        CHECK[p].pop()
        return True
    except (AssertionError, StopIteration):
        return False


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


S = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in old["sources"], sid
    day, when = pub(acc)
    S[sid] = {"published": day, "filed": when, "title": title,
              "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the earnings releases (the prints). All twenty 8-Ks were accepted after the close (16:00 ET or later), so each counts from the next
# trading day, the release's own dateline; the Q3 2023 release (Thursday 2023-10-26, 19:19 ET) alone counts from a Friday, the week's last
# trading day. The next print's season is the one the same quarter's release had a year earlier (never the date it later had) ──────────
REL = [("XE87", "0000072903-22-000007", "Q4 2021", 2021, 4, "Jan 27", "Q1 print (late April)"),
       ("XE88", "0000072903-22-000024", "Q1 2022", 2022, 1, "Apr 28", "Q2 print (late July)"),
       ("XE89", "0000072903-22-000049", "Q2 2022", 2022, 2, "Jul 28", "Q3 print (late October)"),
       ("XE90", "0000072903-22-000060", "Q3 2022", 2022, 3, "Oct 27", "Q4 print (late January)"),
       ("XE91", "0000072903-23-000002", "Q4 2022", 2022, 4, "Jan 26", "Q1 print (late April)"),
       ("XE92", "0000072903-23-000023", "Q1 2023", 2023, 1, "Apr 27", "Q2 print (late July)"),
       ("XE93", "0000072903-23-000110", "Q2 2023", 2023, 2, "Jul 27", "Q3 print (late October)"),
       ("XE94", "0000072903-23-000158", "Q3 2023", 2023, 3, "Oct 27", "Q4 print (late January)"),
       ("XE95", "0000072903-24-000028", "Q4 2023", 2023, 4, "Jan 25", "Q1 print (late April)"),
       ("XE96", "0000072903-24-000092", "Q1 2024", 2024, 1, "Apr 25", "Q2 print (late July)"),
       ("XE97", "0000072903-24-000169", "Q2 2024", 2024, 2, "Aug 1", "Q3 print (late October)"),
       ("XE98", "0000072903-24-000196", "Q3 2024", 2024, 3, "Oct 31", "Q4 print (late January)"),
       ("XE99", "0000072903-25-000023", "Q4 2024", 2024, 4, "Feb 6", "Q1 print (late April)"),
       ("XE100", "0000072903-25-000084", "Q1 2025", 2025, 1, "Apr 24", "Q2 print (late July or early August)"),
       ("XE101", "0000072903-25-000221", "Q2 2025", 2025, 2, "Jul 31", "Q3 print (late October)"),
       ("XE102", "0000072903-25-000254", "Q3 2025", 2025, 3, "Oct 30", "Q4 print (late January or early February)"),
       ("XE103", "0000072903-26-000006", "Q4 2025", 2025, 4, "Feb 5", "Q1 print (late April)"),
       ("XE104", "0000072903-26-000070", "Q1 2026", 2026, 1, "Apr 30", "Q2 print (late July)"),
       ("XE105", "0000072903-26-000149", "Q2 2026", 2026, 2, "Jul 30", "Q3 print (late October)"),
       ("XE106", "0000072903-26-000178", "Q3 2026", 2026, 3, "Oct 29", "Q4 print (late January or early February)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Xcel Energy {qtr} earnings release (8-K exhibit 99.01)", f"the {qtr} print")
RP = {r[2]: path(r[1], "EX-99*xcelearnings*.rows.txt") for r in REL}
RSID = {r[2]: r[0] for r in REL}
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def dateline(p):
    """The release's own dateline: 'Jan. 27, 2022', 'October 30, 2025' or '4/28/2022'."""
    head = text(p)[0][:200]
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4}|\d{2}) \| Minneapolis", head)
    if m:
        return dt.date(int(m[3]) % 100 + 2000, int(m[1]), int(m[2]))
    m = re.search(r"\b([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4}) \| Minneapolis", head)
    return dt.date(int(m[3]), MON[m[1]], int(m[2]))


for sid, acc, qtr, fy, qn, rel, nxt in REL:      # the release's own dateline is the date it counts from
    d_ = dt.date.fromisoformat(S[sid]["published"])
    assert dateline(RP[qtr]) == d_ and rel == f"{d_:%b} {d_.day}", (qtr, rel, d_)

TENK = {2021: ("XE107", "0000072903-22-000010"), 2022: ("XE108", "0000072903-23-000007"), 2023: ("XE109", "0000072903-24-000034"),
        2024: ("XE110", "0000072903-25-000029"), 2025: ("XE111", "0000072903-26-000009")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"Xcel Energy Inc. FY{fy} 10-K", f"history vintage FY{fy} (statement of income, cash flows, equity); the 'why'")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}

# ── the company's ongoing EPS (the 2008 decision, year by year on its own Q4 release). 2021 and 2022 list no item. Every item of 2023-2025 is
# one named event: a jury verdict, a workforce reduction (the ACN FY09 rule), refunds of an earlier period's costs (the 2013 reading) and a
# wildfire's settled claims (the PCG Butte and EIX Woolsey reading). Each is read as a one-off; the size alone decides nothing ──
GAAP_FY = {2021: 2.96, 2022: 3.17, 2023: 3.21, 2024: 3.44, 2025: 3.42}
ONG_EXPECT = {2021: 2.96, 2022: 3.17, 2023: 3.35, 2024: 3.50, 2025: 3.80}
SAME_ROW = r"GAAP and [Oo]ngoing diluted EPS( ?\([a-z]\))*"
ONG_ROW = r"Ongoing diluted EPS( ?\([a-z]\))*"
GAAP_ROW = r"GAAP diluted EPS( ?\([a-z]\))*"
NCOL = {1: 2, 2: 4, 3: 4, 4: 4}
ALLOWED_ITEMS = ("Loss on Comanche Unit 3 litigation", "Workforce reduction expenses", "Sherco Unit 3 2011 outage refunds",
                 "Marshall Wildfire settlement", "Marshall Wildfire litigation", "Prairie Island outage refunds")


def reconciliation(qtr, qn):
    """The release's own reconciliation: (split?, the figure or GAAP and ongoing figures, the item rows). Every item between the GAAP and
    the ongoing row is read, must be a known one, and the three must add up to a cent a column (the releases' rounding)."""
    p = RP[qtr]
    if not has_row(p, ONG_ROW):         # one figure; the first table that prints the quarter beside its year-ago quarter
        v_, r_, _ = row(p, SAME_ROW)
        assert len(v_) >= 2, (qtr, v_)
        return False, v_[:2], r_, []
    # (the Q3 2023 release's year-to-date table labels its GAAP row 'GAAP and ongoing diluted EPS (a)': the first table is read)
    g_, rg, k0 = row(p, GAAP_ROW, n=NCOL[qn])
    o_, ro, k1 = row(p, ONG_ROW, n=NCOL[qn], start=k0)
    assert k0 < k1 <= k0 + 4, (qtr, "the reconciliation's rows")
    items = []
    for k in range(k0 + 1, k1):
        c = cells_of(text(p)[1][k])
        lab = re.sub(r"( ?\([a-z]\)| \(See Note \d+\))+$", "", c[0])
        assert lab in ALLOWED_ITEMS, (qtr, lab, "an item with no reading yet")
        v_, r_, _ = row(p, re.escape(c[0]), start=k, n=NCOL[qn])
        items.append((lab, v_, r_))
    for c in range(NCOL[qn]):
        assert abs(g_[c] + sum(i_[1][c] for i_ in items) - o_[c]) < 0.0151, (qtr, c, "GAAP plus the items is the ongoing figure")
    return True, (g_, o_), (rg, ro), items


REC = {r[2]: reconciliation(r[2], r[4]) for r in REL}
assert [q for q in REC if REC[q][0]] == ["Q3 2023", "Q4 2023", "Q3 2024", "Q4 2024", "Q3 2025", "Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"]
SAME_Q = {2021: quote(RP["Q4 2021"], "today reported 2021 GAAP and ongoing earnings of $1.60 billion, or $2.96 per share"),
          2022: quote(RP["Q4 2022"], "today reported 2022 GAAP and ongoing earnings of $1.74 billion, or $3.17 per share")}
ITEM_Q = {
    2023: [("a jury's verdict", quote(RP["Q4 2023"], "In the third quarter of 2023, PSCo recognized a $34 million loss due to a jury verdict in "
                                      "Denver County District Court awarding CORE lost power damages and other costs.")),
           ("a workforce reduction", quote(RP["Q4 2023"], "Workforce reduction expenses of $72 million were recorded in the fourth quarter of "
                                           "2023. Given the non-recurring nature of this item, it has been excluded from ongoing earnings."))],
    2024: [("a refund of an earlier period's costs, as 2013's",
            quote(RP["Q4 2024"], "In October 2024, following contested case procedures, the MPUC ordered a customer refund of $46 million for "
                  "replacement power incurred during the outage."))],
    2025: [("the settled claims of one wildfire",
            quote(RP["Q4 2025"], "In the third quarter of 2025, PSCo recognized a non-recurring $287 million charge as a result of a settlement "
                  "reached with the plaintiffs in the Marshall Wildfire litigation."))]}
ONG_FY, ONG_NOTE = {}, {}
for y, qtr in ((y, f"Q4 {y}") for y in GAAP_FY):
    split, fig, rr, items = REC[qtr]
    if not split:
        v_, r_, _ = row(RP[qtr], r"GAAP and ongoing diluted EPS — " + str(y), n=2)
        assert v_[1] == GAAP_FY[y] == ONG_EXPECT[y], (y, v_)
        ONG_FY[y] = (v_[1], RSID[qtr], r_)
        ONG_NOTE[y] = f"{y} GAAP {usd(GAAP_FY[y])}, equal to the ongoing figure (the {qtr} release: '{SAME_Q[y]}')"
    else:
        assert (fig[0][2], fig[1][2]) == (GAAP_FY[y], ONG_EXPECT[y]), (y, fig)
        ONG_FY[y] = (fig[1][2], RSID[qtr], rr[1])
        yr = [i_ for i_ in items if i_[1][2]]
        assert len(yr) == len(ITEM_Q[y]) and sum(abs(i_[1][2]) for i_ in yr) < GAAP_FY[y] / 2, (y, "far from the one-off tests")
        ONG_NOTE[y] = (f"{y} the company's ongoing {usd(ONG_EXPECT[y])} (GAAP {usd(GAAP_FY[y])}), its reconciling item"
                       + ("s " if len(yr) > 1 else " ") + " and ".join(f"'{i_[0]}' ({usd(i_[1][2])} a share)" for i_ in yr)
                       + ": " + "; ".join(f"{w} ('{q_}')" for w, q_ in ITEM_Q[y]))

# ── the 10-K's words ──
HOLD_NEW = ("Xcel Energy (the “Company”) is a major U.S. regulated electric and natural gas delivery company headquartered in Minneapolis, "
            "Minnesota (incorporated in Minnesota in 1909). The Company serves customers in eight states, including portions of Colorado, "
            "Michigan, Minnesota, New Mexico, North Dakota, South Dakota, Texas and Wisconsin.")
WHY_HOLD = {2021: ("Xcel Energy (the “Company”) is a major U.S. regulated electric and natural gas delivery company headquartered in "
                   "Minneapolis, Minnesota (incorporated in Minnesota in 1909). Xcel Energy serves customers in eight mid-western and western "
                   "states, including portions of Colorado, Michigan, Minnesota, New Mexico, North Dakota, South Dakota, Texas and Wisconsin."),
            **{y: HOLD_NEW for y in (2022, 2023, 2024, 2025)}}
WHY_SEASON = "Our operating results may fluctuate on a seasonal and quarterly basis and can be adversely affected by milder weather."
LISTING = "Xcel Energy Inc.’s common stock is listed on the Nasdaq Global Select Market (Nasdaq). The trading symbol is XEL."
CLIMATE = ("We are subject to physical and financial risks associated with climate change and other weather, natural disaster and resource "
           "depletion impacts.")
CLOUD_WORDS = "Extreme weather variations, windchill and cloud cover may not be reflected in weather-normalized estimates."
BUSINESS = old["history_vintages"][-1]["business_line"]
ABSENT = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
          "STREAMING": ("streaming", "cord-cutting", "cord cutting"), "OFFSHORE": ("offshore", "off-shore"),
          "CRYPTO": ("bitcoin", "blockchain", "digital currenc"), "GLP1": ("glp-1", "obesity", "weight loss", "weight-loss", "semaglutide")}
LOAD = "New demand remains robust in our territories, including load growth from new data centers, industrial electrification and electric vehicle adoption."
LOAD25 = ("New demand remains robust in our territories as we fuel the rapid growth from AI and data centers, industrial electrification and "
          "electric vehicle adoption.")
EV_WORDS = {2021: "we anticipate sales growth from electric vehicles will help keep bills low for all customers in the long term",
            2022: "expansions and modifications to its residential and commercial electric vehicle programs", 2023: LOAD, 2024: LOAD, 2025: LOAD25}
MINING = "New data centers and crypto mining facilities could generate significant increase in demand."
GENRISK = ("Generative Artificial Intelligence, such as large language models like ChatGPT, present a range of challenges and potential risks as "
           "we consider impacts to the business.")
AI_WORDS = {2022: ("a tool it uses", "including the use of drone technologies, automated work processes, artificial intelligence and continuous "
                   "improvement methodologies"),
            2023: ("a risk of its own systems", GENRISK), 2024: ("a risk of its own systems", GENRISK),
            2025: ("a risk of its own systems", "Advancements in artificial intelligence and large language models may increase cybersecurity "
                   "threats and operational risks.")}
# the annual increase each 10-K announces before the first release that declares it (cents a share; the releases print the exact new rate)
DIV_10K = {2021: (12, "In February 2022, Xcel Energy announced an increase in the annual dividend of 12 cents per share"),
           2022: (13, "In February 2023, Xcel Energy announced an increase in the annual dividend of 13 cents per share"),
           2023: (11, "In February 2024, Xcel Energy announced an increase in the annual dividend of 11 cents per share"),
           2024: (9, "In February 2025, Xcel Energy announced an increase in the annual dividend of 9 cents per share"),
           2025: (9, "In February 2026, Xcel Energy announced an increase in the annual dividend of 9 cents per share")}


def cloud_words(fy, p):
    """Every 'cloud' of the 10-K: the weather note's 'cloud cover' and, in the FY2021 10-K, a line's St. Cloud."""
    clouds = re.findall(r".{0,12}cloud.{0,6}", text(p)[0], re.I)
    city = [c for c in clouds if "St. Cloud" in c]
    assert clouds and all("cloud cover" in c or "St. Cloud" in c for c in clouds) and bool(city) == (fy == 2021), (fy, clouds)
    return (f"'cloud cover' in a weather note ('{quote(p, CLOUD_WORDS)}')"
            + (f" and the place name in a transmission line's ('{quote(p, 'West St. Cloud to Millwood Tap')}')" if city else ""))


def theme_reads(fy, p, low):
    """Each theme live while the vintage is in force, read on its own 10-K (the 2014-2021 encoding), with GENAI (from 2022-11-30) from the
    FY2021 vintage and GLP1 (from 2023-08-08) from the FY2022 one; the words a 10-K does contain are quoted (text only)."""
    for k, ws in ABSENT.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"refiner(y|ies)|\bcoal reserves\b|\boil reserves\b|proved reserves|natural gas reserves|"
                         r"\bcoal mines? (owned|operated)", low), fy
    assert (low.count("crypto mining"), low.count("cryptocurrency mining")) == (int(fy >= 2023), int(fy == 2024)) \
        and low.count("crypto") == int(fy >= 2023) + int(fy == 2024), (fy, "crypto words")
    ai = bool(re.search(r"artificial intelligence|\bAI\b|ChatGPT|[Ll]anguage model", text(p)[0], re.I))
    assert ai == (fy >= 2022) and ("data center" in low) == (fy >= 2023), (fy, "AI and data center words")
    r = {"CLOUD": f"out of scope: its scope names on-premise IT, and the FY{fy} 10-K's only 'cloud' words are {cloud_words(fy, p)}",
         "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                       "e-commerce words"),
         "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
         "ENERGY_TRANSITION": (f"out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, "
                               "mine or refinery of the company's own (it buys the coal and natural gas its plants and customers use); its "
                               f"risk factor '{quote(p, CLIMATE)}' is a cost and weather risk of its own utilities (text only)"),
         "EV": (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K's electric vehicle "
                f"words are its customers' use of the power it sells ('{quote(p, EV_WORDS[fy])}')"),
         "CRYPTO": ("out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY"
                    + (f"{fy} 10-K contains no crypto, blockchain or digital currency words" if fy < 2023 else
                       f"{fy} 10-K's only crypto words are customers' load ('{quote(p, MINING)}'"
                       + (f"; '{quote(p, 'primarily driven by the energy sector and cryptocurrency mining')}'" if fy == 2024 else "") + ")")),
         "GENAI": ("out of scope: its scope names software seats, IT services and BPO hours, professional information, search and education "
                   "content, and the FY" + (f"{fy} 10-K contains no artificial intelligence words" if fy == 2021 else
                                            f"{fy} 10-K's artificial intelligence words are {AI_WORDS[fy][0]} ('{quote(p, AI_WORDS[fy][1])}')"
                                            + (f", and data centers are load its utilities serve ('{quote(p, EV_WORDS[fy])}')"
                                               if fy >= 2023 else "")))}
    if fy >= 2022:
        r["GLP1"] = (f"out of scope: its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, and the FY{fy} 10-K contains "
                     "no GLP-1, obesity or weight-loss words")
    return r


def statement(fy):
    """The consolidated statements of income (three years, latest first, whole millions) and of cash flows, and the dividends declared a
    share (the statement of common stockholders' equity)."""
    p = D[fy]
    lines = text(p)[1]
    quote(p, "[RESERVED]")
    assert any(re.match(r"ITEM 6 — \[RESERVED\]", l) for l in lines), (fy, "Item 6 is no longer reserved: read it")
    kt = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues") and len(cells_of(l)) == 4)
    ks = max(k for k in range(kt) if re.match(r"^Operating revenues$", lines[k]))
    assert any("(amounts in millions, except per share data)" in lines[k] for k in range(ks - 6, ks)), (fy, "the statement's unit")
    assert cells_of(lines[ks - 1]) == [str(fy), str(fy - 1), str(fy - 2)], (fy, "the statement's years")
    out, rows_ = {}, []
    for key, lab, aft in (("el", r"Electric", None), ("gas", r"Natural gas", None), ("oth", r"Other", None),
                          ("rev", r"Total operating revenues", None), ("oi", r"Operating income", None),
                          ("pti", r"Income before income taxes", None), ("tax", r"Income tax (\(benefit\) expense|benefit)", None),
                          ("ni", r"Net income", None), ("sh", r"Diluted", r"^Weighted average common shares outstanding:$"),
                          ("eps", r"Diluted", r"^Earnings per average common share:$")):
        v_, r_, k = row(p, lab, start=ks, after=aft, n=3)
        assert k < ks + 45, (fy, key)
        out[key] = v_
        rows_.append(r_)
    kc = next(k for k in range(ks, len(lines)) if re.match(r"^Operating activities$", lines[k]))
    for key, lab in (("ocf", r"Net cash provided by operating activities"), ("capex", r"Capital/construction expenditures"),
                     ("divp", r"Dividends paid")):
        v_, r_, _ = row(p, lab, start=kc, n=3)
        out[key] = v_
        rows_.append(r_)
    dps = [l for l in lines if l.startswith("Dividends declared on common stock ($")]
    assert len(dps) == 3, (fy, dps)
    CHECK.setdefault(p, []).append(dps[-1])
    rows_.append(dps[-1])
    out["dps"] = float(re.search(r"\(\$([\d.]+) per share\)", dps[-1]).group(1))
    assert out["el"][0] + out["gas"][0] + out["oth"][0] == out["rev"][0], (fy, "the revenue lines sum")
    assert abs(out["pti"][0] - out["tax"][0] - out["ni"][0]) <= 1, (fy, "pre-tax income less taxes")
    return out, rows_


money_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
# the 2012-2020 decisions, restated from the sheet (asserted against it below)
NOTES = {2012: "2012 the company's ongoing $1.82 (GAAP $1.85)", 2013: "2013 the company's ongoing $1.95 (GAAP $1.91)", 2014: "2014 GAAP $2.03",
         2015: "2015 the company's ongoing $2.09 (GAAP $1.94)", 2016: "2016 GAAP $2.21", 2017: "2017 the company's ongoing $2.30 (GAAP $2.25)",
         2018: "2018 GAAP $2.47", 2019: "2019 GAAP $2.64", 2020: "2020 GAAP $2.79"}
for y, t in NOTES.items():
    v0 = old["history_vintages"][-1]
    assert v0["one_off_tests"][str(y)].startswith(t), y
    assert v0["eps_normalized"][str(y)] == float(re.search(r"\$([\d.]+\d)", t).group(1)), y


def vintage(fy, prev):
    sid = TENK[fy][0]
    p = D[fy]
    s, strows = statement(fy)
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: decide the kind first")
    why_hold, why_season = quote(p, WHY_HOLD[fy]), quote(p, WHY_SEASON)
    quote(p, LISTING)
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    for i, y in enumerate(range(fy, fy - 3, -1)):       # the statement's three years; older ones keep the latest 10-K that reported them
        k = str(y)
        assert k not in prev["eps_gaap"] or prev["eps_gaap"][k] == s["eps"][i], (fy, y, "a restated EPS: encode it")
        assert k not in prev["revenue_usd_b"] or prev["revenue_usd_b"][k] == s["rev"][i] / 1000, (fy, y, "a restated revenue: encode it")
        assert k not in prev["diluted_shares_m"] or prev["diluted_shares_m"][k] == s["sh"][i], (fy, y, "restated shares")
        eg[k], rv_[k], rs_[k], sh_[k], ss_[k] = s["eps"][i], s["rev"][i] / 1000, sid, s["sh"][i], sid
        if y in ONG_FY:
            en[k], es[k] = ONG_FY[y][0], ONG_FY[y][1]
            assert s["eps"][i] == GAAP_FY[y], (fy, y)
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    tests = {y: t for y, t in prev["one_off_tests"].items() if y in keep}
    tests[str(fy)] = ONG_NOTE[fy] + (": no item, kept at GAAP" if ONG_FY[fy][0] == GAAP_FY[fy] else
                                     f": the company's figure, which excludes only one-offs (the ACN rule); {ONG_FY[fy][0] - GAAP_FY[fy]:.2f} "
                                     "dollars a share in all, nowhere near the one-off tests")
    reads = theme_reads(fy, p, low)
    quote(p, DIV_10K[fy][1])
    v = {"published": S[sid]["published"],
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Xcel Energy Inc.", "exchange": "Nasdaq", "symbol": "XEL", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_note": ("average common and potentially dilutive shares, millions (each year from the latest filing that reports it: whole "
                         f"millions in the FY2017-FY{fy} 10-Ks)"),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it (from the FY2013 10-K on "
                           "net income, no business being discontinued; from the FY2021 10-K the statement of income's three years, Item 6 being "
                           "reserved); "
                           + "; ".join(t for y, t in NOTES.items() if y >= fy - 9) + "; "
                           + "; ".join(t for y, t in sorted(ONG_NOTE.items()) if y <= fy)
                           + "; no year's listed one-offs come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income {money_m(s['oi'][0])} / operating revenues {money_m(s['rev'][0])} "
                                    "(the statement of income)"),
         "check_pretax_margin": mg(s["pti"][0], s["rev"][0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes {money_m(s['pti'][0])} / operating revenues {money_m(s['rev'][0])}",
         "tax_rate": round(s["tax"][0] / s["pti"][0], 4),
         "tax_note": (f"FY{fy % 100:02d} income taxes {money_m(s['tax'][0])} / pre-tax income {money_m(s['pti'][0])}"
                      + (" (a benefit)" if s["tax"][0] < 0 else "")),
         "prev_fy_sales_growth": round((s["rev"][0] / s["rev"][1] - 1) * 100 + 0.0, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((s["ocf"][0] + s["capex"][0]) / 1e3, 2),
         "fcf_note": (f"net cash provided by operating activities {money_m(s['ocf'][0])} less capital/construction expenditures "
                      f"{money_m(-s['capex'][0])}"),
         "cash_return_text": f"dividends paid {money_m(-s['divp'][0])} in {fy} (${s['dps']:.2f} a share declared)",
         "dividend_annual": s["dps"],
         "dividend_note": f"${s['dps']:.2f} a share declared in {fy} (the statement of common stockholders' equity)",
         "groups": [["Electric utility", round(s["el"][0] / 1e3, 4), g1(s["el"][1], s["el"][0])],
                    ["Natural gas utility", round(s["gas"][0] / 1e3, 4), g1(s["gas"][1], s["gas"][0])],
                    ["Nonregulated and other", round(s["oth"][0] / 1e3, 4), g1(s["oth"][1], s["oth"][0])]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and natural gas utility holding company (rate-regulated utilities in eight states)",
         "why": (f"'{why_hold}' '{why_season}' (the FY{fy} 10-K's own words; no FY2006-FY{fy} 10-K uses the word cyclical, so DURABLE)"),
         "cloud_reading": f"the FY{fy} 10-K contains no 'offshore', and its only 'cloud' words are {cloud_words(fy, p)}",
         "theme_reads": reads,
         "rows": strows}
    return v


V = []
prev = old["history_vintages"][-1]
for fy in TENK:
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [2.96, 3.17, 3.35, 3.50, 3.80]
f["history_vintages"] += V
# the listing in the FY2021 10-K's words: the 2017 transfer notice's note speaks of its own range
f["listings"].append({"symbol": "XEL", "exchange": "Nasdaq", "published": S["XE107"]["published"], "effective": S["XE107"]["published"],
                      "source": "XE107", "note": f"{quote(D[2021], LISTING)} (the FY2021 10-K's Item 5)"})

# ── the prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def income(p):
    """The quarter's columns (current, year-ago) and, in a Q4 release, the years: whole millions; no discontinued operations (asserted),
    so continuing income is net income."""
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues"))
    assert any("(amounts in millions, except per share data)" in lines[k] for k in range(ks - 10, ks)), (p, "the statement's unit")
    ke = next(k for k in range(ks, len(lines)) if lines[k].startswith("Earnings per average common share"))
    assert ke < ks + 40 and not any("discontinued" in lines[k].lower() or "continuing" in lines[k].lower() for k in range(ks, ke + 4)), p
    rv, rrv, _ = row(p, r"Total operating revenues", start=ks)
    oi, roi, _ = row(p, r"Operating income", start=ks)
    pt, rpt, kp = row(p, r"Income before income taxes", start=ks)
    ic, ric, _ = row(p, r"Net income", start=kp + 1)
    sh, rsh, k1 = row(p, r"Diluted", start=ks, after=r"^Weighted average common shares outstanding:?$")
    eg, reg, k2 = row(p, r"Diluted", start=ke)
    assert k1 < ke < k2 < ke + 4, (p, "the per-share block")
    return {"rev": rv, "oi": oi, "pti": pt, "ic": ic, "sh": sh, "eps": eg}, \
        {"revenue": rrv, "op_income": roi, "pretax": rpt, "continuing": ric, "shares": rsh, "eps": reg}


def retail_sales(p, qn):
    """Total retail electric sales growth, actual, for the quarter: the first sales growth table ('Three Months Ended', 'Actual'), the
    Xcel Energy column located by the table's own header (the Q1 2026 table prints no period line: a first quarter has only one period)."""
    lines = text(p)[1]
    i = next(i for i, l in enumerate(lines) if l.startswith("Total retail electric sales"))
    k0 = max(k for k in range(i) if re.match(r"^Sales — Sales growth", lines[k]))
    block = lines[k0:i]
    if not block[1].startswith("Three Months Ended"):
        assert qn == 1 and not any("Months Ended" in l for l in block), (p, block)
        block = block[:1] + ["Three Months Ended"] + block[1:]
    assert len(block) == 6 and block[3] == "Actual", (p, block)
    head = cells_of(block[2])
    vals, r_, _ = row(p, r"Total retail electric sales", start=k0)
    assert len(head) == len(vals) == 5 and head[-1] == "Xcel Energy", (p, head)
    return vals[4], r_, "the Xcel Energy column"


def derive(r):
    return {"sales_b": round(r["rev_k"] / 1e6, 4), "sales_pct": g1(r["rev_prior_k"], r["rev_k"]),
            "opm": mg(r["oi_k"], r["rev_k"]), "opm_bp": round((mg(r["oi_k"], r["rev_k"]) - mg(r["oi_prior_k"], r["rev_prior_k"])) * 100, 1),
            "nm": mg(r["ic_k"], r["rev_k"]), "nm_bp": round((mg(r["ic_k"], r["rev_k"]) - mg(r["ic_prior_k"], r["rev_prior_k"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": round(r["dil_sh_k"] / 1000, 3)}


PRINTS, DIV = [], []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[qtr]
    x, rows = income(p)
    ks = next(k for k, l in enumerate(text(p)[1]) if l.startswith("Total operating revenues"))
    dv, rdv, _ = row(p, r"Cash dividends declared per common share", start=ks)
    rse, rrs, col = retail_sales(p, qn)
    split, fig, rr, items = REC[qtr]
    if split:           # the ETR rule, as decided in 2008: ongoing where the release reconciles both quarters
        assert fig[0][:2] == x["eps"][:2], (qtr, "the reconciliation starts from the statement's EPS")
        eps, reps = fig[1][:2], rr[1]
        q_items = [f"'{i_[2]}'" for i_ in items if i_[1][0] or i_[1][1]]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} ongoing, diluted (the release's reconciliation"
                    + (", per share: " + ", ".join(q_items) if q_items else ", no item of a cent in either quarter")
                    + f"; GAAP {usd(x['eps'][0])} vs {usd(x['eps'][1])} on net income)")
    else:
        eps, reps = x["eps"][:2], rows["eps"]
        assert fig == eps, (qtr, fig, eps, "GAAP and ongoing alike in both quarters")
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} diluted, on net income (the release's GAAP figures, with no reconciling item in either "
                    "quarter; no business is discontinued)")
    K = lambda v: v * 1000.0
    raw = {"rev_k": K(x["rev"][0]), "rev_prior_k": K(x["rev"][1]), "oi_k": K(x["oi"][0]), "oi_prior_k": K(x["oi"][1]), "pti_k": K(x["pti"][0]),
           "pti_prior_k": K(x["pti"][1]), "ic_k": K(x["ic"][0]), "ic_prior_k": K(x["ic"][1]), "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_k": K(x["sh"][0]), "dps_q": dv[0]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
          "release_time": S[sid]["filed"], "raw": raw, "rows": {**rows, "eps": reps, "dividend": rdv, "retail_sales": rrs},
          **derive(raw), "rse_pct": rse,
          "sales_note": (f"operating revenues {money_m(x['rev'][0])} vs {money_m(x['rev'][1])}, operating income {money_m(x['oi'][0])} vs "
                         f"{money_m(x['oi'][1])}, net income (no discontinued operations) {money_m(x['ic'][0])} vs {money_m(x['ic'][1])} (the "
                         "release's income statement, in whole millions)"),
          "rse_note": f"total retail electric sales {rse:+.1f}% (actual, the release's sales growth table, {col})",
          "eps_note": eps_note, "next_print": nxt, "source_title": S[sid]["title"]}
    assert "after the close" in pr["release_time"], (qtr, "release timing")
    assert (dt.date.fromisoformat(pr["published"]).weekday() == 4) == (qtr == "Q3 2023"), (qtr, "a Friday")
    if qn == 4:
        assert x["eps"][2] == GAAP_FY[fy], (qtr, "the year's GAAP EPS")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ONG_FY[fy][0], "eps_gaap": x["eps"][2],
                           "revenue_usd_b": x["rev"][2] / 1e3, "diluted_shares_m": x["sh"][2],
                           "sales_growth": round((x["rev"][2] / x["rev"][3] - 1) * 100 + 0.0, 1),
                           "normalization_note": (f"{ONG_NOTE[fy]}, operating revenues {money_m(x['rev'][2])} and {x['sh'][2]:.0f} million diluted "
                                                  f"shares from the {qtr} release until the 10-K")}
        v_ = V[fy - 2021]
        assert (v_["revenue_usd_b"][str(fy)], v_["diluted_shares_m"][str(fy)]) == (x["rev"][2] / 1e3, x["sh"][2]), (qtr, "the 10-K agrees")
    PRINTS.append(pr)
    DIV.append({"published": S[sid]["published"], "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.4g} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's cash dividends declared per common share"})
assert [d["quarterly"] for d in DIV] == [0.4575] + [0.4875] * 4 + [0.52] * 4 + [0.5475] * 4 + [0.57] * 4 + [0.5925] * 3
for fy, (cents, _) in DIV_10K.items():      # the releases print each new rate exactly: the 10-K's increase in the annual dividend
    q4, q1 = (next(d["quarterly"] for d in DIV if d["source"] == RSID[q]) for q in (f"Q4 {fy}", f"Q1 {fy + 1}"))
    assert abs((q1 - q4) * 4 - cents / 100) < 1e-9 and abs(q4 * 4 - V[fy - 2021]["dividend_annual"]) < 0.0051, fy
f["prints"] += PRINTS
f["dividends"] += DIV

# ── EPS guides: the filing that first states each range or its narrowing, and the Q4 release that reaffirms it once the year is current. To
# the Q2 2023 release the ranges are 'GAAP and ongoing'; from the Q3 2023 release (the first item since 2017) 'ongoing', the history's basis ──
GUIDE = [("Q4 2021", 2022, [3.10, 3.20], "Xcel Energy reaffirms 2022 EPS earnings guidance of $3.10 to $3.20 per share."),
         ("Q3 2022", 2022, [3.14, 3.19], "Xcel Energy narrows its 2022 EPS guidance range to $3.14 to $3.19 from $3.10 to $3.20."),
         ("Q3 2022", 2023, [3.30, 3.40], "Xcel Energy initiates 2023 EPS guidance of $3.30 to $3.40."),
         ("Q4 2022", 2023, [3.30, 3.40], "Xcel Energy reaffirms 2023 EPS guidance of $3.30 to $3.40 per share."),
         ("Q3 2023", 2023, [3.32, 3.37], "Xcel Energy narrows its 2023 ongoing EPS guidance to $3.32 to $3.37 from $3.30 to $3.40 per share."),
         ("Q3 2023", 2024, [3.50, 3.60], "Xcel Energy initiates 2024 EPS guidance of $3.50 to $3.60 per share."),
         ("Q4 2023", 2024, [3.50, 3.60], "Xcel Energy reaffirms 2024 EPS guidance of $3.50 to $3.60 per share."),
         ("Q3 2024", 2025, [3.75, 3.85], "Xcel Energy initiates 2025 ongoing EPS guidance of $3.75 to $3.85."),
         ("Q4 2024", 2025, [3.75, 3.85], "Xcel Energy reaffirms 2025 EPS guidance of $3.75 to $3.85 per share."),
         ("Q3 2025", 2026, [4.04, 4.16], "Xcel Energy initiates its 2026 ongoing earnings per share guidance of $4.04 to $4.16."),
         ("Q4 2025", 2026, [4.04, 4.16], "Xcel Energy reaffirms 2026 EPS guidance of $4.04 to $4.16 per share."),
         ("Q3 2026", 2026, [4.10, 4.16], "Xcel Energy narrows its 2026 ongoing earnings per share guidance to $4.10 to $4.16."),
         ("Q3 2026", 2027, [4.48, 4.62], "Xcel Energy initiates its 2027 ongoing earnings per share guidance of $4.48 to $4.62.")]
for qtr, gfy, rng, q_ in GUIDE:
    assert "%.2f to $%.2f" % tuple(rng) in q_, (qtr, gfy)
    f["eps_guides"].append({"fy": gfy, "published": S[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_guide": rng,
                            "quote": quote(RP[qtr], q_)})
assert f["eps_guides"] == sorted(f["eps_guides"], key=lambda g: (g["published"], g["fy"]))
# the quarters whose release reaffirms a range already in force, words only (not encoded, as in 2008-2021)
for qtr, q_ in (("Q1 2022", "Xcel Energy reaffirms 2022 EPS earnings guidance range of $3.10 to $3.20."),
                ("Q2 2022", "Xcel Energy reaffirms 2022 EPS earnings guidance range of $3.10 to $3.20."),
                ("Q1 2023", "Xcel Energy reaffirms 2023 EPS guidance of $3.30 to $3.40."),
                ("Q2 2023", "Xcel Energy reaffirms 2023 EPS guidance of $3.30 to $3.40."),
                ("Q1 2024", "Xcel Energy reaffirms 2024 EPS guidance of $3.50 to $3.60 per share."),
                ("Q2 2024", "Xcel Energy reaffirms 2024 EPS guidance of $3.50 to $3.60 per share."),
                ("Q3 2024", "Xcel Energy reaffirms its 2024 ongoing EPS guidance of $3.50 to $3.60."),
                ("Q1 2025", "Xcel Energy reaffirms its 2025 ongoing EPS guidance of $3.75 to $3.85."),
                ("Q2 2025", "Xcel Energy reaffirms its 2025 ongoing earnings per share guidance of $3.75 to $3.85."),
                ("Q3 2025", "Xcel Energy reaffirms its 2025 ongoing earnings per share guidance of $3.75 to $3.85."),
                ("Q1 2026", "Xcel Energy reaffirms its 2026 ongoing earnings per share guidance of $4.04 to $4.16."),
                ("Q2 2026", "Xcel Energy reaffirms its 2026 ongoing earnings per share guidance of $4.04 to $4.16.")):
    quote(RP[qtr], q_)

f["_doc"] = ("Point-in-time fact sheet for XEL retrospectives (retro/build_xel.py): Xcel Energy Inc. (NYSE: XEL to 2017, Nasdaq: XEL from "
             "2018-01-02). Generated by retro/generators/xel/gen_xel.py (2008-2009), gen_xel_1013.py (2010-2013), gen_xel_1417.py (2014-2017), "
             "gen_xel_1821.py (2018-2021) and gen_xel_2226.py (2022-2026) from the company's filings; do not edit by hand. Every value carries "
             "its source and the source's publication date (EDGAR's acceptance time, ET).")
SAME = ("sources", "history_vintages", "prints", "eps_guides", "dividends", "listings", "_doc")
for k in ("history_vintages", "prints", "eps_guides", "dividends", "listings"):
    assert f[k][:len(old[k])] == old[k], k
assert all(f["sources"][k] == v for k, v in old["sources"].items())
assert {k: v for k, v in f.items() if k not in SAME} == {k: v for k, v in old.items() if k not in SAME}

out = A.out or os.path.join(REPO, "retro", "facts", "XEL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_xel_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(S)} sources (+{len(S) - len(old['sources'])}), {len(V)} vintages, {len(PRINTS)} prints, "
      f"{len(GUIDE)} guides, {len(DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["opm_bp"], p_["nm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["rse_pct"],
          p_["raw"]["dps_q"], p_.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["fcf_b"], v["diluted_shares_m"])
