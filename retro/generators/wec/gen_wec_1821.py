#!/usr/bin/env python3
"""Extend retro/facts/WEC.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wec.py, gen_wec_1013.py and gen_wec_1417.py: WEC Energy Group, Inc.'s consolidated figures and
per-share data only (each income statement located by its heading, the subsidiaries' statements never read); each raw figure is read from
its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is computed,
never typed; every quoted sentence or table fragment is asserted present in its own filing word for word. Only filings accepted on or
before 2021-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 783325 <dir>
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 783325 <dir> --acc 0000107815-17-000262          # the Q3 2017 10-Q (Q4 2017's nine months)

    python3 -I retro/generators/wec/gen_wec_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/WEC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wec_1821.json

--facts-in is the 2008-2017 sheet gen_wec_1417.py writes (default: retro/facts/WEC.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "WEC 2018-2021". Later ranges append the same way (a gen_wec_2226.py reading this sheet),
keeping every source id and fact written here.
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 783325
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WEC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WEC.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text, its line index)."""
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


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
dm = lambda x: "$" + (f"{x:.4f}".rstrip("0") if len(f"{x:.4f}".rstrip("0").split(".")[1]) > 2 else f"{x:.2f}")
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
NOCASE = lambda p: "(?i)" + p

# ── sources: the 10-Ks, the earnings releases, the 10-Qs (MWh), the investor presentations with a new guide or dividend rate ──────────
TENK = {2017: ("WE121", "0000107815-18-000134"), 2018: ("WE122", "0000107815-19-000128"), 2019: ("WE123", "0000107815-20-000089"),
        2020: ("WE124", "0000107815-21-000079")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"WEC Energy Group, Inc. FY{fy} 10-K",
        f"history vintage FY{fy} (selected data, income statement, cash flows); the Q4 {fy} quarter's electric MWh (the year's electric "
        "sales table less the nine months); the 'why' and the live themes' reading")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}
REL = [("WE125", "0000107815-18-000107", "Q4 2017", 2017, 4, "Jan 31", "Q1 print (early May)"),
       ("WE126", "0000107815-18-000174", "Q1 2018", 2018, 1, "May 1", "Q2 print (late July)"),
       ("WE127", "0000107815-18-000228", "Q2 2018", 2018, 2, "Jul 31", "Q3 print (late October)"),
       ("WE128", "0000107815-18-000273", "Q3 2018", 2018, 3, "Oct 31", "Q4 print (early February)"),
       ("WE129", "0000107815-19-000104", "Q4 2018", 2018, 4, "Feb 12", "Q1 print (late April)"),
       ("WE130", "0000107815-19-000172", "Q1 2019", 2019, 1, "Apr 25", "Q2 print (early August)"),
       ("WE131", "0000107815-19-000235", "Q2 2019", 2019, 2, "Aug 5", "Q3 print (early November)"),
       ("WE132", "0000107815-19-000299", "Q3 2019", 2019, 3, "Nov 6", "Q4 print (early February)"),
       ("WE133", "0000107815-20-000068", "Q4 2019", 2019, 4, "Jan 30", "Q1 print (early May)"),
       ("WE134", "0000107815-20-000171", "Q1 2020", 2020, 1, "May 4", "Q2 print (early August)"),
       ("WE135", "0000107815-20-000238", "Q2 2020", 2020, 2, "Aug 4", "Q3 print (early November)"),
       ("WE136", "0000107815-20-000272", "Q3 2020", 2020, 3, "Nov 3", "Q4 print (early February)"),
       ("WE137", "0000107815-21-000067", "Q4 2020", 2020, 4, "Feb 4", "Q1 print (early May)"),
       ("WE138", "0000107815-21-000140", "Q1 2021", 2021, 1, "May 3", "Q2 print (early August)"),
       ("WE139", "0000107815-21-000210", "Q2 2021", 2021, 2, "Aug 3", "Q3 print (early November)"),
       ("WE140", "0000107815-21-000259", "Q3 2021", 2021, 3, "Nov 2", "Q4 print (early February)")]
TENQ = {("Q1", 2018): ("WE141", "0000107815-18-000185"), ("Q2", 2018): ("WE142", "0000107815-18-000243"),
        ("Q3", 2018): ("WE143", "0000107815-18-000280"), ("Q1", 2019): ("WE144", "0000107815-19-000181"),
        ("Q2", 2019): ("WE145", "0000107815-19-000240"), ("Q3", 2019): ("WE146", "0000107815-19-000304"),
        ("Q1", 2020): ("WE147", "0000107815-20-000180"), ("Q2", 2020): ("WE148", "0000107815-20-000246"),
        ("Q3", 2020): ("WE149", "0000107815-20-000277"), ("Q1", 2021): ("WE150", "0000107815-21-000145"),
        ("Q2", 2021): ("WE151", "0000107815-21-000221"), ("Q3", 2021): ("WE152", "0000107815-21-000264")}
Q3_2017 = ("WE109", "0000107815-17-000262")          # the 2014-2017 sheet's Q3 2017 10-Q (Q4 2017's nine months)
assert old["sources"]["WE109"]["url"].endswith("0000107815-17-000262.txt")
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"WEC Energy Group {qtr} earnings (8-K exhibit 99)", f"the {qtr} print")
for (q, y), (sid, acc) in TENQ.items():
    src(sid, acc, f"WEC Energy Group, Inc. {q} {y} 10-Q (electric sales: MWh)",
        f"the {q} {y} quarter's electric MWh sales" + (f"; the first nine months of {y} (the Q4 {y} quarter's MWh)" if q == "Q3" else ""))

# ── the 10-Ks (the history vintages) ─────────────────────────────────────────────────────────────────────────────────────────────
_H0 = ("We are a diversified holding company with natural gas and electric utility operations (serving customers in Wisconsin, Illinois, "
       "Michigan, and Minnesota), an approximately 60% equity ownership interest in American Transmission Company LLC (ATC) (a for-profit "
       "electric transmission company regulated by the FERC and certain state regulatory commissions), and non-utility energy "
       "infrastructure operations through We Power")
WHY_HOLD = {2017: _H0 + " and Bluewater, which owns underground natural gas storage facilities in Michigan.",
            2018: _H0 + (" (which owns generation assets in Wisconsin), Bluewater (which owns underground natural gas storage facilities in "
                         "Michigan), and a 90% ownership interest in Bishop Hill III (a wind generating facility in Illinois)."),
            2019: _H0 + (" (which owns generation assets in Wisconsin), Bluewater (which owns underground natural gas storage facilities in "
                         "Michigan), and WEC Infrastructure LLC (WECI), which holds ownership interests in several wind generating facilities."),
            2020: _H0 + (" (which owns generation assets in Wisconsin), Bluewater (which owns underground natural gas storage facilities in "
                         "Michigan), and WEC Infrastructure LLC (WECI), which holds ownership interests in several wind generating facilities.")}
WHY_SEASON = {y: "Our electric utility sales are impacted by seasonal factors and varying weather conditions." for y in TENK}
WHY_FLUCT = {y: "As a result, our overall results may fluctuate substantially on a seasonal basis." for y in TENK}
GHG_OLD = "We may face significant costs to comply with the regulation of greenhouse gas emissions."
GHG_NEW = ("Our operations, capital expenditures, and financial results may be affected by the impact of greenhouse gas legislation, "
           "regulation, and emission reduction goals.")
GHG = {2017: GHG_OLD, 2018: GHG_OLD, 2019: GHG_OLD, 2020: GHG_NEW}
LISTING = 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."'
_B0 = ("an electric and natural gas utility holding company: Wisconsin Electric, Wisconsin Gas and Wisconsin Public Service in Wisconsin "
       "and Michigan's Upper Peninsula, Peoples Gas and North Shore Gas in Illinois, Michigan Gas Utilities and Minnesota Energy Resources, "
       "an approximately 60% interest in American Transmission Company, We Power, which leases its generating units to Wisconsin Electric, ")
BUSINESS = {2017: _B0 + "and Bluewater's natural gas storage in Michigan",
            2018: _B0 + "Bluewater's natural gas storage in Michigan and a 90% interest in the Bishop Hill III wind farm",
            2019: _B0 + "Bluewater's natural gas storage in Michigan and WEC Infrastructure's interests in wind generating facilities",
            2020: _B0 + "Bluewater's natural gas storage in Michigan and WEC Infrastructure's interests in wind generating facilities"}
KEY_TAIL_NEW = ("the regulated utilities carry nearly all of the revenues and earnings;\n"
                "  ATC's equity earnings, We Power's leases and the wind and storage investments the rest; the bear needs the regulated "
                "utilities to give way.")
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
               "STREAMING": ("streaming", "cord-cutting", "cord cutting"),
               "OFFSHORE": ("offshore",),
               "EV": ("electric vehicle", "electric-vehicle", "battery-electric", "plug-in"),
               "CRYPTO": ("crypto", "blockchain", "bitcoin", "digital currenc", "digital asset")}
# the 10-Ks' only 'cloud' words: an accounting standard's title (ASU 2018-15) and, from the FY2019 10-K, the company's own hosted cloud
# computing service contracts (it buys the service); asserted to be the only uses
CLOUD_ASU = ("In August 2018, the FASB issued ASU 2018-15, Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing "
             "Arrangement That Is a Service Contract")
CLOUD_OWN = {2019: ("(i) Cloud Computing Hosting Arrangements that are Service Contracts—We have entered into several cloud computing "
                    "arrangements that are hosted service contracts as part of projects related to the continuous transformation of "
                    "technology"),
             2020: ("(j) Cloud Computing Hosting Arrangements that are Service Contracts—We have entered into several cloud computing "
                    "arrangements that are hosted service contracts as part of projects related to the continuous transformation of "
                    "technology")}


def theme_reads(fy, p, low):
    """Each live theme read on the vintage's own 10-K (the D, AEP and ETR encoding, as in 2014-2017): the words searched; the cloud words
    quoted (an accounting standard's title, the company's own hosted service contracts); for the energy transition the 10-K's own
    greenhouse gas risk factor quoted (text only) and the absence of reserves or a refinery of its own."""
    for k, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"coal reserves|natural gas reserves|oil reserves|proved reserves|refiner(y|ies)|\bcoal mines?\b|"
                         r"mining operation", low), (fy, "reserves, a mine or a refinery of its own: read them first ('coal mined' is "
                                                     "the plants' fuel)")
    n_cloud = low.count("cloud")
    if fy == 2017:
        assert n_cloud == 0, fy
        cloud = f"out of scope: its scope names on-premise IT, and the FY{fy} 10-K contains no 'cloud' word"
    else:
        quote(p, CLOUD_ASU)
        sents = [s for s in re.split(r"(?<=[.|])\s", text(p)[0]) if "cloud" in s.lower()]
        own = CLOUD_OWN.get(fy)
        if own:
            quote(p, own)
        allowed = ("Cloud Computing", "cloud computing arrangements that are hosted service contracts",
                   "cloud computing service arrangement term", "Incurred in a Cloud Computing Arrangement That Is a Service Contract")
        assert all(any(a in s for a in allowed) for s in sents), (fy, [s[:160] for s in sents if not any(a in s for a in allowed)])
        cloud = (f"out of scope: its scope names on-premise IT, hardware and data-center outsourcing, and the FY{fy} 10-K's cloud words "
                 f"are an accounting standard's title, '{CLOUD_ASU}'" + (f", and its own hosted service contracts, '{own}' (a buyer of the "
                                                                          "service, not a provider)" if own else ""))
    return {"CLOUD": cloud,
            "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                          "e-commerce words"),
            "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, "
                                  "mine or refinery of the company's own (it buys the coal and natural gas its plants and customers use; its "
                                  f"wind and storage investments hold none); its risk factor '{GHG[fy]}' is a cost of its own generating fleet "
                                  "(text only; the PCG, EIX and AWK reading)"),
            "EV": (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K contains no "
                   "electric vehicle words (an electric utility would sell the power such vehicles use)"),
            "CRYPTO": (f"out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY{fy} 10-K contains no "
                       "crypto, blockchain or digital currency words")}, n_cloud


def statement_new(p):
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l == "B. CONSOLIDATED INCOME STATEMENTS")
    rv, rr, _ = row(p, "Operating revenues", start=ks)
    oi, ro, _ = row(p, "Operating income", start=ks)
    pt, rp, _ = row(p, "Income before income taxes", start=ks)
    tax, rtax, _ = row(p, "Income tax expense", start=ks)
    sh, rs, _ = row(p, "Diluted", start=ks, after=r"^Weighted average common shares outstanding$", n=3)
    assert len(rv) == len(oi) == len(pt) == 3, p
    kc = next(k for k, l in enumerate(lines) if l == "E. CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", start=kc)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc)
    buy, rbuy, _ = row(p, "Purchase of common stock", start=kc)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc)
    return dict(rv=rv, oi=oi, pt=pt, tax=tax, sh=sh, ocf=ocf, capex=capex, buy=buy, divp=divp,
                rows=[rr, ro, rp, rtax, rs, rocf, rcapex, rbuy, rdivp])


# the company's EPS excluding only listed one-offs (the ACN rule, as decided in 2008), from the release that first prints each year:
# the earlier years' as the 2014-2017 sheet carries them (2014 $2.65, 2015 $2.64, 2016 $2.97, each from its release), and 2017 $3.14
# (the Q4 2017 release, without the Tax Cuts and Jobs Act's deferred tax remeasurement); filled in below: {year: (eps, source id, why)}
ADJ = {}
_pv = old["history_vintages"][-1]
for y, s_ in _pv["eps_sources"].items():
    if int(y) >= 2014 and "10-K" not in old["sources"][s_]["title"]:
        ADJ[int(y)] = (_pv["eps_normalized"][y], s_, "carried")
assert {k: v[0] for k, v in ADJ.items()} == {2014: 2.65, 2015: 2.64, 2016: 2.97}, ADJ


def normalization(fy, eg):
    return ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's adjusted EPS for "
            "2004-2006 (the 2008 decision), 2014 (without the Integrys acquisition costs, $2.65 against GAAP $2.59), 2015 ($2.64 against GAAP "
            "$2.34) and 2016 ($2.97 against GAAP $2.96) (without the acquisition costs, the Q4 2016 release) and 2017 ($3.14 against GAAP "
            "$3.79, without the Tax Cuts and Jobs Act's $0.65 deferred tax remeasurement benefit, the Q4 2017 release): the ACN rule; "
            + ("2018 on GAAP (no release lists a one-off); " if fy >= 2018 else "")
            + "no year's listed one-offs come near the one-off tests"
            + (f"; 2011 at ${eg['2011']:.2f} on net income attributed to common shareholders, as the FY2015 and later 10-Ks' selected data "
               "print it (its continuing $2.18 in the earlier vintages: a seam, as published)" if "2011" in eg else "")
            + "; per-share figures published before the 2-for-1 split effective 2011-03-02 are restated by the builder")


def vintage(fy, prev):
    """One 10-K vintage: the five-year selected data, the income statement (three years), the cash flows, Item 1's and 1A's words.
    Years the selected data no longer prints are carried from the previous vintage with their own sources."""
    sid = TENK[fy][0]
    p = D[fy]
    lines = text(p)[1]
    k0 = next(k for k, l in enumerate(lines) if l == "COMPARATIVE FINANCIAL DATA AND OTHER STATISTICS")
    rev, rrev, _ = row(p, "Operating revenues", start=k0)
    sel_sh, rsel_sh, _ = row(p, "Diluted", start=k0, after=r"^Weighted average common shares outstanding$")
    eps, reps, _ = row(p, "Diluted", start=k0, after=r"^Earnings per share$")
    dps, rdps, _ = row(p, "Dividends per share of common stock", start=k0)
    st = statement_new(p)
    ug, rg, _ = row(p, r"Total utility operating revenues( \*)?")
    assert len(ug) == 3
    g_ut, g_ut_prev = ug[0], ug[1]
    assert len(sel_sh) == 5
    assert len(rev) == len(eps) == len(dps) == 5
    assert st["rv"][0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    for s_ in (WHY_HOLD[fy], WHY_SEASON[fy], WHY_FLUCT[fy], LISTING, GHG[fy]):
        quote(p, s_)
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: read it first")
    reads, n_cloud = theme_reads(fy, p, low)
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    sel = {str(fy - i): i for i in range(5)}
    stm = {str(fy - i): i for i in range(3)}
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    epub = {k: v for k, v in prev["eps_published"].items() if k in keep}
    spub = {k: v for k, v in prev["shares_published"].items() if k in keep}
    pubd = lambda s_: S[s_]["published"]
    for y, i in sel.items():
        eg[y] = eps[i]
        rv_[y] = round(rev[i] / 1000, 6)
        rs_[y] = sid
        if int(y) in ADJ and pubd(ADJ[int(y)][1]) <= pubd(sid):
            en[y], es[y] = ADJ[int(y)][0], ADJ[int(y)][1]
        else:
            en[y], es[y] = eps[i], sid
        epub[y] = pubd(es[y])
        sh_[y], ss_[y], spub[y] = sel_sh[i], sid, pubd(sid)
    for y, i in stm.items():
        assert sel_sh[i] == st["sh"][i], (fy, y, "the selected data's diluted shares equal the statement's")
        sh_[y], ss_[y], spub[y] = st["sh"][i], sid, pubd(sid)
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    assert eg["2011"] == en["2011"] == 2.24 and all(eg[y] == en[y] for y in ("2012", "2013")), (fy, "the selected data's net income EPS")
    rv, oi, pt, tax = st["rv"], st["oi"], st["pt"], st["tax"]
    other, other_prev = rev[0] - g_ut, rev[1] - g_ut_prev
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    tests.update({k: v for k, v in TESTS.items() if k in keep and k in sel})
    v = {"published": pubd(sid),
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "WEC Energy Group, Inc.", "exchange": "NYSE", "symbol": "WEC",
         "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_published": dict(sorted(epub.items())),
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_published": dict(sorted(spub.items())),
         "shares_note": ("weighted average diluted shares, millions (each year from the latest income statement or selected data that prints "
                         "it; the years before 2011 as the pre-split statements print them, doubled by the builder for the 2011 split; the "
                         "Integrys acquisition's shares from June 29, 2015, as published)"),
         "normalization": normalization(fy, eg),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M (the income statement)",
         "check_pretax_margin": mg(pt[0], rv[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes ${pt[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pt[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.1f}M / pre-tax income ${pt[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["ocf"][0] + st["capex"][0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${st['ocf'][0]:,.1f}M less capital expenditures ${-st['capex'][0]:,.1f}M"),
         "cash_return_text": (f"dividends paid on common stock ${-st['divp'][0]:,.1f}M in {fy} (${dps[0]:.4g} a share), purchase of "
                              f"common stock ${-st['buy'][0]:,.1f}M"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.4g} a share in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility operations", round(g_ut / 1000, 4), round((g_ut / g_ut_prev - 1) * 100, 1)],
                    ["We Power, non-utility energy infrastructure, corporate and other, with eliminations", round(other / 1000, 4),
                     round((other / other_prev - 1) * 100, 1) if other_prev > 0 else None]],
         "groups_basis": f"FY{fy % 100:02d} total utility operating revenues (Item 1's regulated rates table) and the rest of operating revenues",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": ("An electric and natural gas utility holding company (rate-regulated utilities in Wisconsin, Illinois, Michigan and "
                       "Minnesota, and an equity interest in ATC)"),
         "why": (f"'{WHY_HOLD[fy]}' '{WHY_SEASON[fy]}' '{WHY_FLUCT[fy]}' (the FY{fy} 10-K's own words; it does not use the word cyclical, "
                 "so DURABLE)"),
         "cloud_words": n_cloud,
         "theme_reads": reads,
         "rows": [rrev, reps, rdps, rsel_sh, rg] + st["rows"],
         "key_tail": KEY_TAIL_NEW}
    return v


# ── the earnings releases (the prints) and the 10-Qs' and 10-Ks' electric MWh tables ─────────────────────────────────────────────
MWH_TOTAL = r"Total sales in MWh( \*| \(1\))?"


def mwh_q(p, nine=False):
    """The quarter's (or the first nine months') total electric MWh sales (the Wisconsin segment's 'Electric Sales Volumes' table, its
    columns by header) and the row text; whether the total includes the Michigan customer-choice sales (starred)."""
    lines = text(p)[1]
    head = r"Nine Months Ended" if nine else r"Three Months Ended"
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Sales Volumes |") and
             any(re.match(head, x) for x in lines[max(0, i - 3):i]))
    hdr = cells_of(lines[k])
    v, r, kk = row(p, MWH_TOTAL, start=k)
    assert len(v) == 3 and kk < k + 14, (p, v)
    return v, hdr, [r], r != re.sub(r" (\*|\(1\)) \|", " |", r, count=1)


def mwh_cols(v, hdr, y):
    c = hdr[1:]
    return v[c.index(str(y))], v[c.index(str(y - 1))]


def mwh_quarter(p, y):
    v, hdr, rows, incl = mwh_q(p)
    assert incl, (p, "the 10-Q's total includes the customer-choice sales in both columns")
    m1, m0 = mwh_cols(v, hdr, y)
    return m1, m0, rows


def mwh_nine(p, y):
    v, hdr, rows, incl = mwh_q(p, nine=True)
    n1, n0 = mwh_cols(v, hdr, y)
    return n1, n0, rows, incl


def mwh_year(p, y):
    lines = text(p)[1]
    k = next(i for i, l in enumerate(lines) if l.startswith(f"Electric Sales Volumes | {y} | {y - 1} |"))
    v, r, kk = row(p, MWH_TOTAL, start=k)
    assert kk < k + 14
    incl = r != re.sub(r" (\*|\(1\)) \|", " |", r, count=1)
    return v[0], v[1], [r], incl


STMT = r"^(CONSOLIDATED CONDENSED|CONDENSED CONSOLIDATED|CONSOLIDATED) INCOME STATEMENTS"
END = r"^WEC ENERGY GROUP, INC\.$"
# the company's EPS excluding a listed one-off, where the release prints it: (the print's quarter, the year-ago quarter as the release
# shows it), each read from its own table row (the 2008 rule: "at the company's figure where the release prints one excluding a listed
# item ... each against the year-ago quarter as the release shows it"); 'prior' takes only the year-ago column (the quarter has no item)
ADJ_Q = {"Q4 2017": (r"WEC Energy Group adjusted EPS", None, r"^2017 Q4 \| 2016 Q4$"),
         "Q4 2018": (r"WEC Energy Group adjusted EPS", "prior", r"^2018 Q4 \| 2017 Q4$")}
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99*.rows.txt")
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(STMT, l))
    ke = next(k for k in range(ks + 1, len(lines)) if re.search(END, lines[k]))   # the next statement's heading
    rv, rrv, _ = row(p, NOCASE("Operating Revenues"), start=ks)
    oi, roi, _ = row(p, NOCASE("Operating Income"), start=ks)
    pt, rpt, kpt = row(p, NOCASE("Income Before Income Taxes"), start=ks)
    eg, reg, keg = row(p, "Diluted", start=ks, after=NOCASE(r"^Earnings Per Share$"))
    sh, rsh, ksh = row(p, "Diluted", start=ks, after=NOCASE(r"^Weighted Average Common"))
    dv, rdv, kdv = row(p, NOCASE("Dividends Per Share of Common Stock"), start=ks)
    dps = dv[0]
    assert max(kpt, keg, ksh, kdv) < ke and keg < ksh, (qtr, "the parent's own income statement")
    assert not any("Discontinued" in l or "discontinued" in l for l in lines[ks:ke]), qtr
    nc = 2 if qn == 1 else 4
    assert len(rv) == len(oi) == len(pt) == len(eg) == len(sh) == nc, (qtr, rv, eg)
    eq, eq0, adj_note = eg[0], eg[1], ""
    if qtr in ADJ_Q:
        what, val, anchor = ADJ_Q[qtr]
        av, ar, _ = row(p, what, after=anchor)
        assert len(av) == 2
        if val == "prior":
            assert av[0] == eg[0]
            eq0 = av[1]
            adj_note = (f"; the year-ago quarter at the release's adjusted EPS excluding the Tax Cuts and Jobs Act benefit ({usd(av[1])}, "
                        f"GAAP {usd(eg[1])}: '{ar}'); the quarter has no listed item")
        else:
            eq, eq0 = av
            adj_note = (f"; the release's adjusted EPS excluding the Tax Cuts and Jobs Act benefit, both quarters as it shows them: '{ar}' "
                        f"(GAAP {usd(eg[0])} vs {usd(eg[1])})")
    if qn != 4:
        qsid, qacc = TENQ[(f"Q{qn}", fy)]
        m1, m0, mrows = mwh_quarter(path(qacc, "10-Q__*.rows.txt"), fy)
        mnote = f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the Q{qn} {fy} 10-Q, the Wisconsin segment's electric sales volumes)"
        msrc = qsid
    else:
        y1, y0, yrows, incl = mwh_year(D[fy], fy)
        qsid3, qacc3 = TENQ[("Q3", fy)] if fy >= 2018 else Q3_2017
        n1, n0, nrows, nincl = mwh_nine(path(qacc3, "10-Q__*.rows.txt"), fy)
        assert incl and nincl, (qtr, "both totals include the customer-choice sales")
        m1, m0 = round(y1 - n1, 1), round(y0 - n0, 1)
        mnote = (f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the FY{fy} 10-K's year, {y1:,.1f} vs {y0:,.1f}, less the Q3 {fy} "
                 f"10-Q's nine months, {n1:,.1f} vs {n0:,.1f}; both totals include the Michigan customer-choice sales)")
        mrows, msrc = yrows + nrows, TENK[fy][0]
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": eq, "eps_q_prior": eq0, "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dps_q": dps}
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
        "release_time": S[sid]["filed"], "raw": raw,
        "rows": {"revenue": rrv, "op_income": roi, "pretax": rpt, "eps": reg, "shares": rsh, "dividend": rdv},
        "sales_b": round(rv[0] / 1000, 4), "sales_pct": g1(rv[1], rv[0]),
        "opm": mg(oi[0], rv[0]), "opm_bp": round((mg(oi[0], rv[0]) - mg(oi[1], rv[1])) * 100, 1),
        "ptm": mg(pt[0], rv[0]), "ptm_bp": round((mg(pt[0], rv[0]) - mg(pt[1], rv[1])) * 100, 1),
        "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g1(eq0, eq), "diluted_shares_m": sh[0],
        "sales_note": (f"operating revenues ${rv[0]:,.1f}M vs ${rv[1]:,.1f}M, operating income ${oi[0]:,.1f}M vs ${oi[1]:,.1f}M, pre-tax "
                       f"income ${pt[0]:,.1f}M vs ${pt[1]:,.1f}M (the release's income statement, each quarter as the release shows it)"),
        "eps_note": f"{usd(eq)} vs {usd(eq0)}, diluted (net income attributed to common shareholders; no discontinued operations){adj_note}",
        "next_print": nxt, "source_title": S[sid]["title"],
        "mwh": {"published": S[msrc]["published"], "source": msrc, "mwh_k": m1, "mwh_prior_k": m0, "mwh_pct": g1(m0, m1),
                "note": mnote, "rows": mrows}}
    assert pr["mwh"]["published"] >= pr["published"], (qtr, "the MWh table follows the release")
    assert "before the open" in pr["release_time"], (qtr, "every release of the range before the open")
    PRINTS.append(pr)

# the full years of the Q4 prints (until the 10-K, accepted weeks later) and the company's figures excluding only one-offs
R = {x[2]: (x[0], x[1]) for x in REL}
p17 = path(R["Q4 2017"][1], "EX-99*.rows.txt")
fv17, fr17, _ = row(p17, "WEC Energy Group adjusted EPS", after=r"^2017 Full Year \| 2016 Full Year$")
assert fv17 == [3.14, 2.97]
qa17 = quote(p17, "The 2017 results include earnings from recurring operations of $3.14 per share and the net impact of one-time, non-cash "
             "adjustments totaling 65 cents per share. These one-time adjustments reflect the application of the new tax law to the "
             "company's non-utility assets and to the assets of the parent company.")
p18 = path(R["Q4 2018"][1], "EX-99*.rows.txt")
qn18 = quote(p18, "While there were no adjustments made to GAAP earnings in 2018, these amounts have been included in the tables below for "
             "comparative purposes.")
ADJ[2017] = (3.14, R["Q4 2017"][0], qa17)
TESTS = {"2017": (f"the Tax Cuts and Jobs Act's deferred tax remeasurement, a listed one-off benefit ($0.65 a share, $206.7 million against "
                  f"$997.0 million of net income without it, under the mirror test): the company's $3.14 ('{qa17}', the Q4 2017 release; "
                  "the ACN rule)"),
         "2018": f"no item listed as a one-off: '{qn18}' (the Q4 2018 release): kept at GAAP",
         "2019": "no item listed as a one-off: the Q4 2019 release prints only GAAP figures: kept at GAAP",
         "2020": "no item listed as a one-off: the Q4 2020 release prints only GAAP figures: kept at GAAP"}
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    fy = pr["fy"]
    assert S[TENK[fy][0]]["published"] > pr["published"], (pr["quarter"], "the 10-K follows the release")
    p = path(R[pr["quarter"]][1], "EX-99*.rows.txt")
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(STMT, l))
    rv, _, _ = row(p, NOCASE("Operating Revenues"), start=ks)
    eg, _, _ = row(p, "Diluted", start=ks, after=NOCASE(r"^Earnings Per Share$"))
    sh, _, _ = row(p, "Diluted", start=ks, after=NOCASE(r"^Weighted Average Common"))
    adj = ADJ.get(fy)
    en_ = adj[0] if adj and adj[1] == pr["source"] else eg[2]
    note = (f"FY{fy % 100:02d} {usd(en_)}" + (f" (the company's figure excluding the Tax Cuts and Jobs Act benefit, '{adj[2]}'; GAAP "
                                             f"{usd(eg[2])})" if en_ != eg[2] else " diluted (the release lists no one-off for the year)")
            + f", operating revenues ${rv[2]:,.1f}M and {sh[2]} million diluted shares from the {pr['quarter']} release until the 10-K")
    pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en_, "eps_gaap": eg[2],
                       "revenue_usd_b": round(rv[2] / 1000, 6), "diluted_shares_m": sh[2],
                       "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1), "normalization_note": note}
assert [p_["fy_actual"]["eps_normalized"] for p_ in PRINTS if p_["q"] == 4] == [3.14, 3.34, 3.58, 3.79]
f["prints"] += PRINTS

V = []
prev = old["history_vintages"][-1]
for fy in (2017, 2018, 2019, 2020):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [3.14, 3.34, 3.58, 3.79]
assert all(v["eps_normalized"]["2017"] == 3.14 and v["eps_gaap"]["2017"] == 3.79 for v in V)
f["history_vintages"] += V

# ── EPS guides: each release's range or point for the year, and the investor presentations' (exhibit 99.1, filed) where one first states
# a new range ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDE = []
DK = {}
for sid_, acc_ in (("WE153", "0000107815-20-000304"), ("WE154", "0000107815-21-000296")):
    doc = f"investor presentation 8-K of {ROWS[acc_][0]} (Item 7.01, exhibit 99.1)"
    src(sid_, acc_, f"WEC Energy Group, Inc. {doc}", "EPS guidance")
    DK[sid_] = (acc_, doc)


def g_text(gsid, acc, doc, fy, rng, q_):
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(path(acc, "EX-99*.rows.txt"), q_)})


def g_deck(gsid, fy, rng, head, total, span=400):
    acc, doc = DK[gsid]
    p = path(acc, "EX-99*.rows.txt")
    t = text(p)[0]
    i = t.find(head)
    j = t.find(total, i)
    assert 0 <= i < j < i + span and t.count(head) >= 1, (acc, head, total)
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(p, t[i:j + len(total)])})


g_text(*R["Q4 2017"], "Q4 2017 release", 2018, [3.26, 3.30],
       "The company is introducing 2018 earnings guidance in the range of $3.26 to $3.30 per share - in line with our long-term goal of "
       "growing earnings at a rate of 5 to 7 percent per year,\" Klappa said.")
g_text(*R["Q1 2018"], "Q1 2018 release", 2018, [3.26, 3.30],
       "The company is reaffirming its earnings guidance of $3.26 to $3.30 per share, with an expectation of reaching the top end of the "
       "range, assuming normal weather for the remainder of the year.")
g_text(*R["Q2 2018"], "Q2 2018 release", 2018, [3.32, 3.32],
       "The company is raising its 2018 earnings guidance to $3.32 per share, from the original range of $3.26 to $3.30 per share.")
g_text(*R["Q3 2018"], "Q3 2018 release", 2018, [3.32, 3.32], "The company is reaffirming its 2018 earnings guidance of $3.32 per share.")
g_text(*R["Q4 2018"], "Q4 2018 release", 2019, [3.48, 3.52],
       "“The company is affirming its 2019 earnings guidance in the range of $3.48 to $3.52 per share - in line with our long-term "
       "objective of growing earnings at a rate of 5 to 7 percent annually,” Klappa said.")
g_text(*R["Q1 2019"], "Q1 2019 release", 2019, [3.48, 3.52],
       "The company is reaffirming its earnings guidance of $3.48 to $3.52 per share with an expectation of reaching the top end of the range.")
g_text(*R["Q2 2019"], "Q2 2019 release", 2019, [3.50, 3.53],
       "The company is raising its earnings guidance for 2019 to a range of $3.50 to $3.53 per share with an expectation of reaching the top "
       "end of the range.")
g_text(*R["Q3 2019"], "Q3 2019 release", 2019, [3.51, 3.53],
       "The company is tightening its 2019 earnings guidance to a range of $3.51 to $3.53 per share with an expectation of reaching the top "
       "end of the range.")
g_text(*R["Q4 2019"], "Q4 2019 release", 2020, [3.71, 3.75],
       "We expect earnings to be in a range of $3.71 to $3.75 per share - in line with our long-term objective of growing earnings at a rate "
       "of 5 to 7 percent annually,” Klappa said.")
g_text(*R["Q1 2020"], "Q1 2020 release", 2020, [3.71, 3.75],
       "The company is reaffirming its earnings guidance for 2020 in the range of $3.71 to $3.75 per share.")
g_text(*R["Q2 2020"], "Q2 2020 release", 2020, [3.71, 3.75],
       "The company is reaffirming its earnings guidance for 2020 in the range of $3.71 to $3.75 per share with an expectation of reaching "
       "the top end of the range.")
g_text(*R["Q3 2020"], "Q3 2020 release", 2020, [3.74, 3.76],
       "In light of its strong performance, the company is narrowing and raising its earnings guidance for 2020 to a range of $3.74 to $3.76 "
       "per share with an expectation of reaching the top end of the range.")
g_deck("WE153", 2021, [3.99, 4.03], "'21 $3.99 - $4.03 GAAP Adjusted** 2020 Guidance 2021 Guidance",
       "* Estimated based on 2021 guidance midpoint of $4.01 per share")
g_text(*R["Q4 2020"], "Q4 2020 release", 2021, [3.99, 4.03],
       "We expect earnings to be in a range of $3.99 to $4.03 per share – in line with our long-term objective of growing earnings at a rate "
       "of 5 to 7 percent annually,” Klappa said.")
g_text(*R["Q1 2021"], "Q1 2021 release", 2021, [3.99, 4.03],
       "\"The company expects to reach the top end of its earnings guidance for 2021 – which is in a range of $3.99 to $4.03 per share,\" "
       "Klappa said.")
g_text(*R["Q2 2021"], "Q2 2021 release", 2021, [4.02, 4.05],
       "The company is raising its earnings guidance for 2021 to a range of $4.02 to $4.05 per share with an expectation of reaching the top "
       "end of the range.")
g_text(*R["Q3 2021"], "Q3 2021 release", 2021, [4.05, 4.07],
       "In light of its strong performance, the company is raising its earnings guidance again for 2021, to a range of $4.05 to $4.07 per "
       "share, with an expectation of reaching the top end of the range.")
g_deck("WE154", 2022, [4.29, 4.33], "2021 Guidance 2022 Guidance * Estimated based on 2022 guidance midpoint of $4.31 per share.",
       "$4.29-$4.33", span=300)
GUIDE.sort(key=lambda g: (g["published"], g["fy"]))
f["eps_guides"] += GUIDE

# ── dividends: each new quarterly rate from the filing that first states it as set (an investor presentation's 'Annualized based on 1st
# quarter dividend'); the presentations' 'planning to raise' sentences are intentions, not encoded ──────────────────────────────────
DVS = []
for sid_, acc_, q_, rate in (
        ("WE155", "0000107815-18-000119", "**Annualized based on 1st quarter 2018 dividend of $0.5525", 0.5525),
        ("WE156", "0000107815-19-000107", "**Annualized based on 1st quarter 2019 dividend of $0.59", 0.59),
        ("WE157", "0000107815-20-000080", "**Annualized based on 1st quarter 2020 dividend of $0.6325", 0.6325),
        ("WE158", "0000107815-21-000073", "**Annualized based on 1st quarter 2021 dividend of $0.6775", 0.6775)):
    src(sid_, acc_, f"WEC Energy Group, Inc. investor presentation 8-K of {ROWS[acc_][0]} (Item 7.01, exhibit 99.1)",
        "the quarterly dividend rate")
    DVS.append((S[sid_]["published"], rate, sid_, quote(path(acc_, "EX-99*.rows.txt"), q_)))
INTENT = [("0000107815-18-000077", "**The board of directors announced December 7, 2017 that it is planning to raise the quarterly dividend "
           "on the company's common stock to 55.25 cents per share for the first quarter of 2018"),
          ("0000107815-19-000084", "**The board of directors announced December 6, 2018 that it is planning to raise the quarterly dividend "
           "on the company's common stock to 59 cents per share"),
          ("0000107815-20-000051", "**The board of directors announced December 5, 2019 that it is planning to raise the quarterly dividend "
           "on the company's common stock to 63.25 cents per share for the first quarter of 2020"),
          ("0000107815-20-000304", "**The board of directors announced December 3, 2020 that it is planning to raise the quarterly dividend "
           "on the company's common stock to 67.75 cents per share for the first quarter of 2021"),
          ("0000107815-21-000296", "**The board of directors announced Dec. 2, 2021 that it is planning to raise the quarterly dividend on the "
           "company's common stock to 72.75 cents per share for the first quarter of 2022")]
for acc_, q_ in INTENT:                   # read and asserted, not encoded (intentions: the SCHW, C and WFC rule)
    quote(path(acc_, "EX-99*.rows.txt"), q_)
OUT_DIV = []
prev_rate = old["dividends"][-1]["quarterly"]
cand = sorted([(d_, r_, s_, f"'{q_}' ({s_})", True) for d_, r_, s_, q_ in DVS]
              + [(pr["published"], pr["raw"]["dps_q"], pr["source"], f"the {pr['quarter']} release's dividends per share for the quarter", False)
                 for pr in PRINTS])
prev_decl = True
for d_, r_, s_, why, decl in cand:
    if abs(r_ - prev_rate) < 0.005:
        continue                  # the same rate restated: the first filing stands
    if r_ < prev_rate and prev_decl:
        continue                  # a release reporting the quarter's old rate after the next one was stated (the 2010-2013 rule)
    OUT_DIV.append({"published": d_, "quarterly": r_, "source": s_, "note": f"{dm(r_)} a quarter, {dm(r_ * 4)} a year: {why}",
                    **({"declared": True} if decl else {})})
    prev_rate, prev_decl = r_, decl
assert [(d["published"], d["quarterly"]) for d in OUT_DIV] == [("2018-02-13", 0.5525), ("2019-02-13", 0.59), ("2020-02-20", 0.6325),
                                                                ("2021-02-16", 0.6775)], OUT_DIV
assert all(d.get("declared") for d in OUT_DIV)
f["dividends"] += OUT_DIV

# ── the rest of the sheet ────────────────────────────────────────────────────────────────────────────────────────────────────────
f["_doc"] = old["_doc"].replace("and gen_wec_1417.py (2014-2017)", "gen_wec_1417.py (2014-2017) and gen_wec_1821.py (2018-2021)")
assert "gen_wec_1821.py" in f["_doc"], old["_doc"]

# every earlier fact unchanged
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
for k, v in old["sources"].items():
    assert f["sources"][k] == v, k
for k in ("guides", "events", "listings", "rule_t", "splits", "distributions", "price_basis", "company_names", "pending_deals",
          "deal_closings", "guide_basis_ends"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WEC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wec_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(f['sources'])} sources ({len(f['sources']) - len(old['sources'])} new), {len(V)} vintages, {len(PRINTS)} "
      f"prints, {len(GUIDE)} guides, {len(OUT_DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
