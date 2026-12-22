#!/usr/bin/env python3
"""Extend retro/facts/WEC.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_wec.py, gen_wec_1013.py, gen_wec_1417.py and gen_wec_1821.py: WEC Energy Group, Inc.'s consolidated
figures and per-share data only (each income statement located by its heading, the subsidiaries' statements never read); each raw figure is
read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is
computed, never typed; every quoted sentence or table fragment is asserted present in its own filing word for word. Only filings accepted on
or before 2026-12-11 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 783325 <dir>
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 2022-01-01 --to 2026-12-11 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 783325 <dir> --acc 0000107815-21-000264          # the Q3 2021 10-Q (Q4 2021's nine months)

    python3 -I retro/generators/wec/gen_wec_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/WEC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wec_2226.json

--facts-in is the 2008-2021 sheet gen_wec_1821.py writes (default: retro/facts/WEC.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "WEC 2022-2026". The FY2021-FY2025 10-Ks reserve Item 6, so each vintage takes its income
statement's three years and carries the rest from the latest earlier vintage with their own sources.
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
START, CUT = "2022-01-01", "2026-12-11"
CIK = 783325
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WEC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WEC.json"), encoding="utf-8"))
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

# ── sources: the 10-Ks, the earnings releases, the 10-Qs (MWh), the 8-Ks and investor presentations with a new guide ───────────────
TENK = {2021: ("WE159", "0000107815-22-000116"), 2022: ("WE160", "0000107815-23-000100"), 2023: ("WE161", "0000107815-24-000095"),
        2024: ("WE162", "0000107815-25-000103"), 2025: ("WE163", "0000783325-26-000018")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"WEC Energy Group, Inc. FY{fy} 10-K",
        f"history vintage FY{fy} (income statement, three years; cash flows; statement of equity's dividends per share); the Q4 {fy} "
        "quarter's electric MWh (the year's electric sales table less the nine months); the 'why' and the live themes' reading")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}
REL = [("WE164", "0000107815-22-000108", "Q4 2021", 2021, 4, "Feb 3", "Q1 print (early May)"),
       ("WE165", "0000107815-22-000180", "Q1 2022", 2022, 1, "May 2", "Q2 print (early August)"),
       ("WE166", "0000107815-22-000259", "Q2 2022", 2022, 2, "Aug 2", "Q3 print (early November)"),
       ("WE167", "0000107815-22-000302", "Q3 2022", 2022, 3, "Nov 1", "Q4 print (early February)"),
       ("WE168", "0000107815-23-000092", "Q4 2022", 2022, 4, "Feb 2", "Q1 print (early May)"),
       ("WE169", "0000107815-23-000142", "Q1 2023", 2023, 1, "May 1", "Q2 print (early August)"),
       ("WE170", "0000107815-23-000191", "Q2 2023", 2023, 2, "Aug 1", "Q3 print (late October)"),
       ("WE171", "0000107815-23-000221", "Q3 2023", 2023, 3, "Oct 31", "Q4 print (early February)"),
       ("WE172", "0000107815-24-000085", "Q4 2023", 2023, 4, "Feb 1", "Q1 print (early May)"),
       ("WE173", "0000107815-24-000150", "Q1 2024", 2024, 1, "May 1", "Q2 print (late July)"),
       ("WE174", "0000107815-24-000198", "Q2 2024", 2024, 2, "Jul 31", "Q3 print (late October)"),
       ("WE175", "0000107815-24-000243", "Q3 2024", 2024, 3, "Oct 31", "Q4 print (early February)"),
       ("WE176", "0000107815-25-000095", "Q4 2024", 2024, 4, "Feb 4", "Q1 print (early May)"),
       ("WE177", "0000107815-25-000175", "Q1 2025", 2025, 1, "May 6", "Q2 print (late July)"),
       ("WE178", "0000783325-25-000027", "Q2 2025", 2025, 2, "Jul 30", "Q3 print (late October)"),
       ("WE179", "0000783325-25-000057", "Q3 2025", 2025, 3, "Oct 30", "Q4 print (early February)"),
       ("WE180", "0000783325-26-000011", "Q4 2025", 2025, 4, "Feb 5", "Q1 print (early May)"),
       ("WE181", "0000783325-26-000049", "Q1 2026", 2026, 1, "May 5", "Q2 print (late July)"),
       ("WE182", "0000783325-26-000080", "Q2 2026", 2026, 2, "Jul 29", "Q3 print (late October)"),
       ("WE183", "0000783325-26-000104", "Q3 2026", 2026, 3, "Oct 29", "Q4 print (early February)")]
TENQ = {("Q1", 2022): ("WE184", "0000107815-22-000185"), ("Q2", 2022): ("WE185", "0000107815-22-000269"),
        ("Q3", 2022): ("WE186", "0000107815-22-000307"), ("Q1", 2023): ("WE187", "0000107815-23-000148"),
        ("Q2", 2023): ("WE188", "0000107815-23-000196"), ("Q3", 2023): ("WE189", "0000107815-23-000226"),
        ("Q1", 2024): ("WE190", "0000107815-24-000155"), ("Q2", 2024): ("WE191", "0000107815-24-000203"),
        ("Q3", 2024): ("WE192", "0000107815-24-000248"), ("Q1", 2025): ("WE193", "0000107815-25-000182"),
        ("Q2", 2025): ("WE194", "0000783325-25-000030"), ("Q3", 2025): ("WE195", "0000783325-25-000060"),
        ("Q1", 2026): ("WE196", "0000783325-26-000052"), ("Q2", 2026): ("WE197", "0000783325-26-000087"),
        ("Q3", 2026): ("WE198", "0000783325-26-000107")}
Q3_2021 = ("WE152", "0000107815-21-000264")          # the 2018-2021 sheet's Q3 2021 10-Q (Q4 2021's nine months)
assert old["sources"]["WE152"]["url"].endswith("0000107815-21-000264.txt")
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"WEC Energy Group {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print")
for (q, y), (sid, acc) in TENQ.items():
    src(sid, acc, f"WEC Energy Group, Inc. {q} {y} 10-Q (electric sales: MWh)",
        f"the {q} {y} quarter's electric MWh sales" + (f"; the first nine months of {y} (the Q4 {y} quarter's MWh)" if q == "Q3" else ""))

# ── the 10-Ks (the history vintages): Item 6 is reserved, so three statement years each, the rest carried ─────────────────────────
WHY_SEASON = "Our electric utility sales are impacted by seasonal factors and varying weather conditions."
WHY_FLUCT = {y: "As a result, our overall results may fluctuate substantially on a seasonal basis." for y in range(2021, 2025)}
WHY_FLUCT[2025] = ("As a result, our overall results may fluctuate on a seasonal basis and could be negatively impacted by milder "
                   "temperatures during the summer cooling season and winter heating season.")
GHG = {y: ("Our operations, capital expenditures, and financial results may be affected by the impact of greenhouse gas legislation, "
           "regulation, and emission reduction goals.") for y in range(2021, 2025)}
GHG[2025] = ("Our operations, capital expenditures, and financial results may be affected by the impact of greenhouse gas legislation, "
             "regulation, and our emission reduction goal.")
LISTING = 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."'
_B0 = ("an electric and natural gas utility holding company: Wisconsin Electric, Wisconsin Gas and Wisconsin Public Service in Wisconsin "
       "and Michigan's Upper Peninsula, Peoples Gas and North Shore Gas in Illinois, Michigan Gas Utilities, Minnesota Energy Resources and "
       "Upper Michigan Energy Resources, an approximately 60% interest in American Transmission Company, We Power, which leases its "
       "generating units to Wisconsin Electric, Bluewater's natural gas storage in Michigan and WEC Infrastructure's interests in ")
BUSINESS = {2021: _B0 + "wind generating facilities"}
BUSINESS.update({y: _B0 + "renewable generating facilities" for y in range(2022, 2026)})
KEY_TAIL_NEW = ("the regulated utilities carry nearly all of the revenues and earnings;\n"
                "  ATC's equity earnings, We Power's leases and the renewable and storage investments the rest; the bear needs the regulated "
                "utilities to give way.")
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
               "STREAMING": ("streaming", "cord-cutting", "cord cutting"),
               "CRYPTO": ("crypto", "blockchain", "bitcoin", "digital currenc", "digital asset"),
               "GLP1": ("glp-1", "glp1", "obesity", "weight-loss", "weight loss", "semaglutide")}
# the words a vintage's 10-K does contain, each read and quoted: the EV charging pilots of WE and WPS (FY2021-FY2022) and the glossary's
# "EV | Electric Vehicle"; the FY2022 10-K's one "offshore" (natural gas supply infrastructure); the FY2024-FY2025 10-Ks' AI words
EV_PILOT = ("In August 2021, the PSCW approved pilot programs for WE and WPS to install and maintain electric vehicle (EV) charging equipment "
            "for customers at their homes or businesses.")
OFFSHORE_2022 = ("Moreover, if additional natural gas infrastructure, including, but not limited to, exploration and drilling rigs and "
                 "platforms, processing and gathering systems, offshore pipelines, interstate pipelines and storage, cannot be built at a "
                 "pace that meets demand, then growth opportunities could be limited.")
AI_OWN = ("We are using AI primarily through services provided by our third party vendors. In addition, we are exploring the use of AI, "
          "including generative AI, and its ability to enhance the services we offer.")
AI_LOAD = ("We are engaged in discussions with a small number of customers to provide power to large-scale data centers being constructed "
           "to support AI and other technology capabilities.")
AI_LOAD_2024 = ("The growth of data centers and development of associated technology may make it more difficult to accurately forecast "
                "customer demand or to recover additional costs.")
CLOUD_OWN = ("Cloud Computing Hosting Arrangements that are Service Contracts—We have entered into several cloud computing arrangements that "
             "are hosted service contracts as part of projects related to the continuous transformation of technology")
CLOUDY = "With regards to weather, solar panels will still work on cloudy and rainy days, but solar system output will be lower than on clear, sunny days."


def theme_reads(fy, p, low):
    """Each live theme read on the vintage's own 10-K (the D, AEP and ETR encoding, as in 2014-2021): the words searched, and the words
    a 10-K does contain quoted (text only): the cloud words (the company's own hosted service contracts; from the FY2023 10-K the solar
    panels' 'cloudy' days), the EV charging pilots and the glossary's 'EV | Electric Vehicle', the FY2022 10-K's offshore pipelines, the
    FY2024-FY2025 10-Ks' AI words (a technology the company adopts; from the FY2025 10-K data centers as load); for the energy transition
    the 10-K's own greenhouse gas risk factor and the absence of reserves or a refinery of its own."""
    for k, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"coal reserves|natural gas reserves|oil reserves|proved reserves|refiner(y|ies)|\bcoal mines?\b|"
                         r"mining operation", low), (fy, "reserves, a mine or a refinery of its own: read them first")
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: read it first")
    sents = [s for s in re.split(r"(?<=[.|])\s", text(p)[0]) if "cloud" in s.lower()]
    quote(p, CLOUD_OWN)
    allowed = ("cloud computing arrangements that are hosted service contracts", "cloud computing service arrangement term",
               "Cloud Computing Hosting Arrangements") + ((CLOUDY,) if fy >= 2023 else ())
    assert all(any(a in s for a in allowed) for s in sents), (fy, [s[:160] for s in sents if not any(a in s for a in allowed)])
    if fy >= 2023:
        quote(p, CLOUDY)
    n_cloud = low.count("cloud")
    cloud = (f"out of scope: its scope names on-premise IT, hardware and data-center outsourcing, and the FY{fy} 10-K's cloud words are its "
             f"own hosted service contracts, '{CLOUD_OWN}' (a buyer of the service, not a provider)"
             + (f", and the solar panels' weather, '{CLOUDY}'" if fy >= 2023 else ""))
    n_ev = len(re.findall(r"electric vehicle|electric-vehicle|battery-electric|plug-in", low))
    if n_ev:
        quote(p, "EV | Electric Vehicle")
    if fy <= 2022:
        quote(p, EV_PILOT)
        assert n_ev == 2, (fy, n_ev)
        ev = (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K's electric "
              f"vehicle words are its own utilities' charging pilots, '{EV_PILOT}', and its glossary's 'EV | Electric Vehicle': an electric "
              "utility sells the power such vehicles use (the EIX, AEP and D reading)")
    elif n_ev == 0:
        ev = (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K contains no "
              "electric vehicle words (an electric utility would sell the power such vehicles use)")
    else:
        assert n_ev == 1, (fy, n_ev)
        ev = (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K's only electric "
              "vehicle words are its glossary's 'EV | Electric Vehicle' (an electric utility would sell the power such vehicles use)")
    n_off = low.count("offshore")
    if fy == 2022:
        assert n_off == 1, n_off
        quote(p, OFFSHORE_2022)
        offshore = (f"its scope names Western IT consulting, systems integration and outsourcing, and the FY{fy} 10-K's one 'offshore' is "
                    f"natural gas supply infrastructure, '{OFFSHORE_2022}'")
    else:
        assert n_off == 0, (fy, n_off)
        offshore = f"its scope names Western IT consulting, systems integration and outsourcing, and the FY{fy} 10-K contains no 'offshore'"
    n_ai = len(re.findall(r"artificial intelligence|generative|machine learning|\bai\b", low))
    if fy <= 2023:
        assert n_ai == 0, (fy, n_ai)
        genai = (f"out of scope: its scope names software seats, IT services and BPO hours, professional information, search and "
                 f"education content, and the FY{fy} 10-K contains no artificial intelligence words")
    else:
        quote(p, AI_OWN)
        genai = (f"out of scope: its scope names software seats, IT services and BPO hours, professional information, search and "
                 f"education content, and the FY{fy} 10-K's AI words are a technology the company adopts and its risks, '{AI_OWN}'")
        if fy >= 2025:
            quote(p, AI_LOAD)
            genai += f", and data centers as load its utilities would serve, '{AI_LOAD}' (the ETR, AEP and PCG reading)"
        else:
            quote(p, AI_LOAD_2024)
            genai += f", and data centers as load its utilities forecast, '{AI_LOAD_2024}' (the ETR, AEP and PCG reading)"
    return {"OFFSHORE": offshore, "CLOUD": cloud,
            "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                          "e-commerce words"),
            "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, "
                                  "mine or refinery of the company's own (it buys the coal and natural gas its plants and customers use; its "
                                  f"renewable and storage investments hold none); its risk factor '{GHG[fy]}' is a cost of its own generating "
                                  "fleet (text only; the PCG, EIX and AWK reading)"),
            "EV": ev,
            "CRYPTO": (f"out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY{fy} 10-K contains no "
                       "crypto, blockchain or digital currency words"),
            "GENAI": genai,
            "GLP1": (f"out of scope: its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, and the FY{fy} 10-K "
                     "contains no GLP-1, obesity or weight-loss words")}, n_cloud


def statement_new(p, fy):
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l == "B. CONSOLIDATED INCOME STATEMENTS")
    assert lines[ks + 2] == f"(in millions, except per share amounts) | {fy} | {fy - 1} | {fy - 2}", (fy, lines[ks + 2])
    rv, rr, _ = row(p, "Operating revenues", start=ks)
    oi, ro, _ = row(p, "Operating income", start=ks)
    pt, rp, _ = row(p, "Income before income taxes", start=ks)
    tax, rtax, _ = row(p, "Income tax expense", start=ks)
    eps, reps, _ = row(p, "Diluted", start=ks, after=r"^(Earnings per share|EPS)$", n=3)
    sh, rs, _ = row(p, "Diluted", start=ks, after=r"^Weighted average common shares outstanding$", n=3)
    assert len(rv) == len(oi) == len(pt) == 3, p
    kc = next(k for k, l in enumerate(lines) if l == "E. CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", start=kc)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc)
    buy, rbuy, _ = row(p, "Purchase of common stock", start=kc)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc)
    t = text(p)[0]
    dl = re.findall(r"Common stock dividends of \$([\d.]+) per share", t)
    assert len(dl) == 3, (fy, dl)
    dps = float(dl[-1])                      # the statement of equity runs oldest to latest
    quote(p, f"Common stock dividends of ${dl[-1]} per share")
    return dict(rv=rv, oi=oi, pt=pt, tax=tax, eps=eps, sh=sh, ocf=ocf, capex=capex, buy=buy, divp=divp, dps=dps,
                rows=[rr, ro, rp, rtax, reps, rs, rocf, rcapex, rbuy, rdivp])


# the company's EPS excluding only listed one-offs (the ACN rule, as decided in 2008), from the release that first prints each year:
# the earlier years' as the 2018-2021 sheet carries them (2014 $2.65, 2015 $2.64, 2016 $2.97, 2017 $3.14), then 2023 $4.63, 2024 $4.88
# and 2025 $5.27 (the Illinois disallowances and the QIP and UEA riders settlement), filled in below: {year: (eps, source id, why)}
ADJ = {}
_pv = old["history_vintages"][-1]
for y, s_ in _pv["eps_sources"].items():
    if int(y) >= 2014 and "10-K" not in old["sources"][s_]["title"]:
        ADJ[int(y)] = (_pv["eps_normalized"][y], s_, "carried")
assert {k: v[0] for k, v in ADJ.items()} == {2014: 2.65, 2015: 2.64, 2016: 2.97, 2017: 3.14}, ADJ


def normalization(fy, eg):
    return ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's adjusted EPS for "
            "2014-2016 (without the Integrys acquisition costs), 2017 ($3.14 against GAAP $3.79, without the Tax Cuts and Jobs Act's deferred "
            "tax remeasurement benefit)"
            + (", 2023 ($4.63 against GAAP $4.22, without the $0.41 impairment of the Illinois capital costs the ICC disallowed)" if fy >= 2023 else "")
            + (", 2024 ($4.88 against GAAP $4.83, without the $0.06 QIP rider disallowance)" if fy >= 2024 else "")
            + (", 2025 ($5.27 against GAAP $4.81, without the $0.46 charge of the QIP and UEA riders settlement)" if fy >= 2025 else "")
            + ", each from the Q4 release that first prints it: the ACN rule; the other years from 2018 GAAP (no release lists a one-off); no "
            "year's listed one-offs come near the one-off tests; the FY2021 and later 10-Ks reserve Item 6, so each vintage takes its income "
            "statement's three years and carries the earlier years from the latest earlier vintage")


def vintage(fy, prev):
    """One 10-K vintage: the income statement's three years (Item 6 reserved), the cash flows, the statement of equity's dividends per
    share, Item 1's and 1A's words. Years before the statement's three are carried from the previous vintage with their own sources."""
    sid = TENK[fy][0]
    p = D[fy]
    st = statement_new(p, fy)
    ug, rg, _ = row(p, r"Total utility operating revenues( \*)?")
    assert len(ug) == 3
    g_ut, g_ut_prev = ug[0], ug[1]
    lines = text(p)[1]
    hold = [l for l in lines if l.startswith("We are a diversified holding company with natural gas and electric utility operations")]
    assert len(hold) == 1, (fy, len(hold))
    why_hold = quote(p, hold[0])
    for s_ in (WHY_SEASON, WHY_FLUCT[fy], LISTING, GHG[fy]):
        quote(p, s_)
    low = text(p)[0].lower()
    reads, n_cloud = theme_reads(fy, p, low)
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    stm = {str(fy - i): i for i in range(3)}
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    epub = {k: v for k, v in prev["eps_published"].items() if k in keep}
    spub = {k: v for k, v in prev["shares_published"].items() if k in keep}
    pubd = lambda s_: S[s_]["published"]
    for y, i in stm.items():
        eg[y] = st["eps"][i]
        rv_[y] = round(st["rv"][i] / 1000, 6)
        rs_[y] = sid
        if int(y) in ADJ and pubd(ADJ[int(y)][1]) <= pubd(sid):
            en[y], es[y] = ADJ[int(y)][0], ADJ[int(y)][1]
        else:
            en[y], es[y] = st["eps"][i], sid
        epub[y] = pubd(es[y])
        sh_[y], ss_[y], spub[y] = st["sh"][i], sid, pubd(sid)
    for y in keep:                          # a carried year keeps the earlier vintage's figure: assert the statement agrees where it overlaps
        if y in prev["eps_gaap"] and y in stm:
            assert abs(prev["eps_gaap"][y] - eg[y]) < 1e-9, (fy, y, "a restated EPS: decide its reading first")
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    rv, oi, pt, tax = st["rv"], st["oi"], st["pt"], st["tax"]
    other, other_prev = rv[0] - g_ut, rv[1] - g_ut_prev
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    tests.update({k: v for k, v in TESTS.items() if k in keep and k in stm})
    carried = sorted({y for y in keep if y not in stm})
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
                         "it; the FY2021 and later 10-Ks print three years, the earlier years carried; the years before 2011 as the pre-split "
                         "statements print them, doubled by the builder for the 2011 split)"),
         "normalization": normalization(fy, eg) + f"; {carried[0]}-{carried[-1]} carried from the earlier vintages",
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M (the income statement)",
         "check_pretax_margin": mg(pt[0], rv[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes ${pt[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pt[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.1f}M / pre-tax income ${pt[0]:,.1f}M",
         "prev_fy_sales_growth": round((rv[0] / rv[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["ocf"][0] + st["capex"][0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${st['ocf'][0]:,.1f}M less capital expenditures ${-st['capex'][0]:,.1f}M"),
         "cash_return_text": (f"dividends paid on common stock ${-st['divp'][0]:,.1f}M in {fy} (${st['dps']:.4g} a share), purchase of "
                              f"common stock ${-st['buy'][0]:,.1f}M"),
         "dividend_annual": st["dps"],
         "dividend_note": f"${st['dps']:.4g} a share in {fy} (the FY{fy % 100:02d} 10-K's statement of equity)",
         "groups": [["Utility operations", round(g_ut / 1000, 4), round((g_ut / g_ut_prev - 1) * 100, 1)],
                    ["We Power, non-utility energy infrastructure, corporate and other, with eliminations", round(other / 1000, 4),
                     round((other / other_prev - 1) * 100, 1) if other_prev > 0 else None]],
         "groups_basis": f"FY{fy % 100:02d} total utility operating revenues (Item 1's regulated rates table) and the rest of operating revenues",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": ("An electric and natural gas utility holding company (rate-regulated utilities in Wisconsin, Illinois, Michigan and "
                       "Minnesota, and an equity interest in ATC)"),
         "why": (f"'{why_hold}' '{WHY_SEASON}' '{WHY_FLUCT[fy]}' (the FY{fy} 10-K's own words; it does not use the word cyclical, "
                 "so DURABLE)"),
         "cloud_words": n_cloud,
         "theme_reads": reads,
         "rows": [rg] + st["rows"],
         "key_tail": KEY_TAIL_NEW,
         "statement_years": sorted(stm), "carried_from": {y: prev["published"] if y in prev["eps_gaap"] else None for y in carried}}
    return v


# ── the earnings releases (the prints) and the 10-Qs' and 10-Ks' electric MWh tables ─────────────────────────────────────────────
MWH_TOTAL = r"Total sales in MWh( \*| \(1\))?"
MWH_HEAD = r"^Electric Sales Volumes( \(MWh - in thousands\))? \|"


def mwh_q(p, nine=False):
    """The quarter's (or the first nine months') total electric MWh sales (the Wisconsin segment's 'Electric Sales Volumes' table, its
    columns by header) and the row text; whether the total includes the Michigan customer-choice sales (footnoted)."""
    lines = text(p)[1]
    head = r"Nine Months Ended" if nine else r"Three Months Ended"
    k = next(i for i, l in enumerate(lines) if re.match(MWH_HEAD, l) and any(re.match(head, x) for x in lines[max(0, i - 3):i]))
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
    k = next(i for i, l in enumerate(lines) if re.match(MWH_HEAD + f" {y} \\| {y - 1} \\|", l))
    v, r, kk = row(p, MWH_TOTAL, start=k)
    assert kk < k + 14
    incl = r != re.sub(r" (\*|\(1\)) \|", " |", r, count=1)
    return v[0], v[1], [r], incl


STMT = r"^(CONSOLIDATED CONDENSED|CONDENSED CONSOLIDATED|CONSOLIDATED) INCOME STATEMENTS"
END = r"^WEC ENERGY GROUP, INC\.$"
# the company's EPS excluding a listed one-off, where the release prints it: (label, anchor, column, which): 'q' takes the quarter's
# column, 'prior' the year-ago quarter as the release shows it (the 2008 rule: "at the company's figure where the release prints one
# excluding a listed item ... each against the year-ago quarter as the release shows it")
ADJ_Q = {"Q4 2023": (r"WEC Energy Group [Aa]djusted earnings per share", r"^2023 Full Year \| 2023 Q4$", 1, "q",
                     "the impairment of the Illinois capital costs the ICC disallowed"),
         "Q3 2024": (r"WEC Energy Group adjusted earnings per share \(1\)", r"^Three Months Ended \| Nine Months Ended$", 0, "q",
                     "the QIP rider disallowance"),
         "Q4 2024": (r"WEC Energy Group [Aa]djusted earnings per share", r"^2023 Full Year \| 2023 Q4$", 1, "prior",
                     "the impairment of the Illinois capital costs the ICC disallowed"),
         "Q3 2025": (r"WEC Energy Group adjusted earnings per share \(1\)", r"^Three Months Ended \| Nine Months Ended$", 0, "prior",
                     "the QIP rider disallowance"),
         "Q4 2025": (r"WEC Energy Group adjusted earnings per share", r"^2025 Full Year \| 2025 Q4$", 1, "q",
                     "the charge of the QIP and UEA riders settlement")}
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
        what, anchor, col, which, item = ADJ_Q[qtr]
        av, ar, _ = row(p, what, after=anchor)
        assert len(av) == 2
        if which == "prior":
            eq0 = av[col]
            adj_note = (f"; the year-ago quarter at the release's adjusted EPS excluding {item} ({usd(av[col])}, GAAP {usd(eg[1])}: "
                        f"'{ar}'); the quarter has no listed item")
        else:
            eq = av[col]
            adj_note = (f"; the quarter at the release's adjusted EPS excluding {item}, {usd(av[col])} (GAAP {usd(eg[0])}: '{ar}'), against "
                        f"the year-ago quarter as the release shows it")
    if qn != 4:
        qsid, qacc = TENQ[(f"Q{qn}", fy)]
        m1, m0, mrows = mwh_quarter(path(qacc, "10-Q__*.rows.txt"), fy)
        mnote = f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the Q{qn} {fy} 10-Q, the Wisconsin segment's electric sales volumes)"
        msrc = qsid
    else:
        y1, y0, yrows, incl = mwh_year(D[fy], fy)
        qsid3, qacc3 = TENQ[("Q3", fy)] if fy >= 2022 else Q3_2021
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
p21 = path(R["Q4 2021"][1], "EX-99*.rows.txt")
p22 = path(R["Q4 2022"][1], "EX-99*.rows.txt")
p23 = path(R["Q4 2023"][1], "EX-99*.rows.txt")
p24 = path(R["Q4 2024"][1], "EX-99*.rows.txt")
p25 = path(R["Q4 2025"][1], "EX-99*.rows.txt")
for p_ in (p21, p22):
    assert "adjusted" not in text(p_)[0].lower(), (p_, "a Q4 release that prints an adjusted figure: read it first")
qn22 = quote(p23, "There were no adjustments to GAAP net income or earnings per share in 2022.")   # the README's; not in the FY2022
# vintage, which precedes this release (the forward-reference scan's catch in the first draft)
qa23 = quote(p23, "Full-year 2023 earnings include a non-cash charge of 41 cents per share related to previous capital investments that were "
             "disallowed by the Illinois Commerce Commission. Excluding this charge, WEC Energy Group's adjusted earnings for 2023 rose to "
             "$4.63 per share – an increase of 4 percent over earnings in 2022.")
fv23, _, _ = row(p23, r"WEC Energy Group [Aa]djusted earnings per share", after=r"^2023 Full Year \| 2023 Q4$")
nv23, _, _ = row(p23, r"WEC Energy Group [Aa]djusted net income", after=r"^\(in millions\) \| 2023 Full Year \| 2023 Q4$")
it23, _, _ = row(p23, r"Impairment related to ICC disallowances pre-tax", after=r"^\(in millions\) \| 2023 Full Year \| 2023 Q4$")
tx23, _, _ = row(p23, r"Tax impact", after=r"^\(in millions\) \| 2023 Full Year \| 2023 Q4$")
assert fv23 == [4.63, 1.10] and nv23[0] == 1461.5 and it23[0] == 178.9 and tx23[0] == -49.1
qa24 = quote(p24, "Excluding these charges, WEC Energy Group's adjusted earnings for 2024 rose to $4.88 per share – an increase of 5.4 percent "
             "over 2023 adjusted earnings of $4.63 per share.")
fv24, _, _ = row(p24, r"WEC Energy Group adjusted earnings per share \(1\)", after=r"^2024 Full Year$")
nv24, _, _ = row(p24, r"WEC Energy Group adjusted net income", after=r"^\(in millions\) \| 2024 Full Year$")
it24, _, _ = row(p24, r"Loss related to ICC disallowances pre-tax", after=r"^\(in millions\) \| 2024 Full Year$")
tx24, _, _ = row(p24, r"Tax impact", after=r"^\(in millions\) \| 2024 Full Year$")
assert fv24 == [4.88] and nv24 == [1545.6] and it24 == [25.3] and tx24 == [-6.9]
qa25 = quote(p25, "Excluding these charges, WEC Energy Group's adjusted earnings for 2025 rose to $5.27 per share – an increase of 8.0 percent "
             "over 2024 adjusted earnings of $4.88 per share.")
qc25 = quote(p25, "Full-year 2025 earnings include a charge of 46 cents per share, reflecting an agreement on the terms of a proposed settlement "
             "the company reached with the Illinois Attorney General that would resolve all open proceedings in Illinois related to the "
             "Qualifying Infrastructure Plant (QIP) rider and the Uncollectible Expense Adjustment (UEA) rider.")
fv25, _, _ = row(p25, r"WEC Energy Group adjusted earnings per share", after=r"^2025 Full Year \| 2025 Q4$")
nv25, _, _ = row(p25, r"WEC Energy Group adjusted net income", after=r"^\(in millions\) \| 2025 Full Year \| 2025 Q4$")
it25, _, _ = row(p25, r"Pre-tax loss related to QIP and UEA riders settlement", after=r"^\(in millions\) \| 2025 Full Year \| 2025 Q4$")
tx25, _, _ = row(p25, r"Tax impact", after=r"^\(in millions\) \| 2025 Full Year \| 2025 Q4$")
assert fv25 == [5.27, 1.42] and nv25[0] == 1706.2 and it25[0] == 205.0 and tx25[0] == -56.3
ADJ[2023] = (4.63, R["Q4 2023"][0], qa23)
ADJ[2024] = (4.88, R["Q4 2024"][0], qa24)
ADJ[2025] = (5.27, R["Q4 2025"][0], qa25)
aft = lambda it, tx: round(it[0] + tx[0], 1)
TESTS = {"2021": "no item listed as a one-off: the Q4 2021 release prints only GAAP figures: kept at GAAP",
         "2022": "no item listed as a one-off: the Q4 2022 release prints only GAAP figures: kept at GAAP",
         "2023": (f"the impairment of the Illinois capital costs the ICC disallowed, a listed one-off charge ($0.41 a share, ${aft(it23, tx23)} "
                  f"million after tax against ${nv23[0]:,.1f} million of net income without it, under the AAPL FY2002 test): the company's "
                  f"$4.63 ('{qa23}', the Q4 2023 release; the ACN rule)"),
         "2024": (f"the QIP rider disallowance, a listed one-off charge ($0.06 a share, ${aft(it24, tx24)} million after tax against "
                  f"${nv24[0]:,.1f} million without it): the company's $4.88 ('{qa24}', the Q4 2024 release; the ACN rule)"),
         "2025": (f"the charge of the QIP and UEA riders settlement, a listed one-off ($0.46 a share, ${aft(it25, tx25)} million after tax "
                  f"against ${nv25[0]:,.1f} million without it, under the AAPL FY2002 test): the company's $5.27 ('{qc25}' '{qa25}', the Q4 "
                  "2025 release; the ACN rule)")}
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
    note = (f"FY{fy % 100:02d} {usd(en_)}" + (f" (the company's figure excluding only a listed one-off, '{adj[2]}'; GAAP {usd(eg[2])})"
                                             if en_ != eg[2] else " diluted (the release lists no one-off for the year)")
            + f", operating revenues ${rv[2]:,.1f}M and {sh[2]} million diluted shares from the {pr['quarter']} release until the 10-K")
    pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en_, "eps_gaap": eg[2],
                       "revenue_usd_b": round(rv[2] / 1000, 6), "diluted_shares_m": sh[2],
                       "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1), "normalization_note": note}
assert [p_["fy_actual"]["eps_normalized"] for p_ in PRINTS if p_["q"] == 4] == [4.11, 4.45, 4.63, 4.88, 5.27]
assert [p_["fy_actual"]["eps_gaap"] for p_ in PRINTS if p_["q"] == 4] == [4.11, 4.45, 4.22, 4.83, 4.81]
f["prints"] += PRINTS

V = []
prev = old["history_vintages"][-1]
for fy in (2021, 2022, 2023, 2024, 2025):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [4.11, 4.45, 4.63, 4.88, 5.27]
assert all(v["eps_normalized"]["2017"] == 3.14 for v in V[:4])
f["history_vintages"] += V

# ── EPS guides: each release's range for the year, the 8-Ks that restate it on two bases, and the investor presentations (exhibit 99.1,
# filed) where one first states a new range ──────────────────────────────────────────────────────────────────────────────────────
GUIDE = []
DK = {}
for sid_, acc_, kind in (("WE199", "0000107815-23-000077", "investor presentation"), ("WE200", "0000107815-24-000047", "text"),
                         ("WE201", "0000107815-24-000090", "investor presentation"), ("WE202", "0000107815-24-000273", "investor presentation"),
                         ("WE203", "0000783325-25-000068", "investor presentation"), ("WE204", "0000783325-26-000003", "text"),
                         ("WE205", "0000783325-26-000117", "investor presentation")):
    doc = (f"investor presentation 8-K of {ROWS[acc_][0]} (Item 7.01, exhibit 99.1)" if kind != "text" else
           f"8-K of {ROWS[acc_][0]} (Item 2.02)")
    src(sid_, acc_, f"WEC Energy Group, Inc. {doc}", "EPS guidance")
    DK[sid_] = (acc_, doc, kind)
ADJ_BASIS = {
    2023: ("adjusted (non-GAAP), excluding only the listed $0.41 impairment of the Illinois capital costs the ICC disallowed; the GAAP range "
           "$4.17-4.21 shown (the ACN rule for a guide given with and without an announced one-off)"),
    2024: ("adjusted (non-GAAP), excluding only the listed $0.06 QIP rider disallowance; the GAAP range $4.74-4.84 shown (the ACN rule for a "
           "guide given with and without an announced one-off)"),
    2025: ("adjusted (non-GAAP), excluding only the listed $0.34 Illinois rider reserve increase; the GAAP range $4.83-4.93 shown (the ACN "
           "rule for a guide given with and without an announced one-off)")}


def g_text(gsid, acc, doc, fy, rng, q_, basis=None):
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(path(acc, "EX-99*.rows.txt" if "release" in doc else "8-K__*.rows.txt"), q_),
                  **({"basis": basis} if basis else {})})


def g_deck(gsid, fy, rng, head, total, span=400, basis=None):
    acc, doc, _ = DK[gsid]
    p = path(acc, "EX-99*.rows.txt")
    t = text(p)[0]
    i = t.find(head)
    j = t.find(total, i)
    assert 0 <= i < j < i + span, (acc, head, total)
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(p, t[i:j + len(total)]), **({"basis": basis} if basis else {})})


g_text(*R["Q4 2021"], "Q4 2021 release", 2022, [4.29, 4.33],
       "The company reaffirmed its earnings guidance for 2022. Calendar year 2022 earnings are expected to be in a range of $4.29 to $4.33 "
       "per share.")
g_text(*R["Q1 2022"], "Q1 2022 release", 2022, [4.34, 4.38],
       "In light of its strong performance, the company is raising its earnings guidance for 2022, to a range of $4.34 to $4.38 per share, "
       "with an expectation of reaching the top end of the new range.")
g_text(*R["Q2 2022"], "Q2 2022 release", 2022, [4.36, 4.40],
       "In light of its strong performance, the company is raising its earnings guidance for 2022, to a range of $4.36 to $4.40 per share.")
g_text(*R["Q3 2022"], "Q3 2022 release", 2022, [4.38, 4.40],
       "The company is narrowing its 2022 earnings guidance to $4.38 to $4.40 per share, with an expectation of reaching the top end of the "
       "range.")
g_deck("WE199", 2023, [4.58, 4.62], "2022 Guidance 2023 Guidance * Estimated based on 2023 guidance midpoint of $4.60 per share.",
       "$4.58-$4.62", span=300)
g_text(*R["Q4 2022"], "Q4 2022 release", 2023, [4.58, 4.62],
       "“Today, we are also reaffirming the company’s 2023 earnings guidance. We expect earnings to be in a range of $4.58 to $4.62 per share.")
for q_ in ("Q1 2023", "Q2 2023"):
    g_text(*R[q_], f"{q_} release", 2023, [4.58, 4.62],
           "The company is reaffirming its 2023 annual earnings guidance of $4.58 to $4.62 per share, assuming normal weather for the "
           "remainder of the year.")
g_text(*R["Q3 2023"], "Q3 2023 release", 2023, [4.58, 4.62],
       "The company is reaffirming its 2023 annual earnings guidance of $4.58 to $4.62 per share, with an expectation of completing the year "
       "in the upper half of the range.")
g_text("WE200", DK["WE200"][0], DK["WE200"][1], 2023, [4.58, 4.62],
       "As a result of this charge, WEC’s earnings guidance on a GAAP basis for 2023 is $4.17 to $4.21 per share. Excluding the impact of the "
       "$0.41 per share charge, WEC’s earnings guidance on an adjusted basis (non-GAAP) for 2023 is $4.58 to $4.62 per share, with an "
       "expectation of reaching the upper end of the range.", basis=ADJ_BASIS[2023])
g_deck("WE201", 2024, [4.80, 4.90], "2024 Guidance * Estimated based on 2024 guidance midpoint of $4.85 per share.", "$4.80-$4.90", span=200)
for q_ in ("Q1 2024", "Q2 2024"):
    g_text(*R[q_], f"{q_} release", 2024, [4.80, 4.90],
           "The company is reaffirming its 2024 earnings guidance of $4.80 to $4.90 per share.")
g_text(*R["Q3 2024"], "Q3 2024 release", 2024, [4.80, 4.90],
       "The company is affirming its 2024 earnings guidance range of $4.74 to $4.84 per share on a GAAP basis, and $4.80 to $4.90 per share on "
       "an adjusted basis.", basis=ADJ_BASIS[2024])
g_deck("WE202", 2025, [5.17, 5.27], "* Estimated based on 2025 guidance midpoint of $5.22 per share.", "2025 Guidance $5.17-$5.27", span=400)
g_text(*R["Q4 2024"], "Q4 2024 release", 2025, [5.17, 5.27],
       "The company reaffirmed its earnings guidance for 2025. Calendar year 2025 earnings are expected to be in a range of $5.17 to $5.27 "
       "per share.")
for q_ in ("Q1 2025", "Q2 2025", "Q3 2025"):
    g_text(*R[q_], f"{q_} release", 2025, [5.17, 5.27], "The company is reaffirming its 2025 earnings guidance of $5.17 to $5.27 per share.")
g_deck("WE203", 2026, [5.51, 5.61], "1. Estimated based on 2026 guidance midpoint of $5.56 per share.", "$5.51-$5.61", span=400)
g_text("WE204", DK["WE204"][0], DK["WE204"][1], 2025, [5.17, 5.27],
       "As a result of the charge, WEC Energy Group, Inc.’s (“WEC”) earnings guidance on a GAAP basis for 2025 is $4.83 to $4.93 per share. "
       "Consistent with prior guidance, excluding the impact of the $0.34 per share charge, WEC’s earnings guidance on an adjusted basis "
       "(non-GAAP) for 2025 remains at $5.17 to $5.27 per share, with an expectation of reaching the upper end of the range.",
       basis=ADJ_BASIS[2025])
g_text(*R["Q4 2025"], "Q4 2025 release", 2026, [5.51, 5.61],
       "The company reaffirmed its earnings guidance for 2026. Calendar year 2026 earnings are expected to be in a range of $5.51 to $5.61 "
       "per share, which is consistent with the company’s short-term projected EPS growth guidance.")
for q_ in ("Q1 2026", "Q2 2026"):
    g_text(*R[q_], f"{q_} release", 2026, [5.51, 5.61], "The company is reaffirming its 2026 earnings guidance of $5.51 to $5.61 per share.")
g_text(*R["Q3 2026"], "Q3 2026 release", 2026, [5.60, 5.64],
       "Largely due to favorable weather and capital investment supported by the VLCs, the company is raising and narrowing its earnings "
       "guidance for 2026 to a range of $5.60 to $5.64 per share.")
g_deck("WE205", 2027, [5.97, 6.07], "1. Estimate based on 2027 guidance midpoint of $6.02 per share.", "$5.97-$6.07", span=300)
GUIDE.sort(key=lambda g: (g["published"], g["fy"]))
f["eps_guides"] += GUIDE

# ── dividends: each new quarterly rate from the filing that first states it as set: from 2022 the Q4 releases' "On Jan. NN, the board of
# directors declared a quarterly cash dividend of ..." (each before any presentation stating the rate); the December presentations'
# "planning to raise" sentences are intentions, not encoded ─────────────────────────────────────────────────────────────────────
DECL = {"Q4 2021": ("On Jan. 20, the board of directors declared a quarterly cash dividend of 72.75 cents per share on the company's common "
                    "stock, an increase of 7.4 percent over the previous year's quarterly dividend.", 0.7275),
        "Q4 2022": ("On Jan. 19, the board of directors declared a quarterly cash dividend of 78 cents per share on the company's common "
                    "stock, an increase of 7.2 percent over the previous year's quarterly dividend.", 0.78),
        "Q4 2023": ("On Jan. 18, the board of directors declared a quarterly cash dividend of 83.5 cents per share on the company's common "
                    "stock, an increase of 7 percent over the previous dividend rate.", 0.835),
        "Q4 2024": ("On Jan. 16, the board of directors declared a quarterly cash dividend of 89.25 cents per share on the company's common "
                    "stock, an increase of 6.9 percent over the previous dividend rate.", 0.8925),
        "Q4 2025": ("On Jan. 22, the board of directors declared a quarterly cash dividend of 95.25 cents per share on the company's common "
                    "stock, an increase of 6.7 percent over the previous dividend rate.", 0.9525)}
DVS = []
for q_, (s_, rate) in DECL.items():
    sid_, acc_ = R[q_]
    DVS.append((S[sid_]["published"], rate, sid_, quote(path(acc_, "EX-99*.rows.txt"), s_)))
INTENT = [("0000107815-21-000296", "**The board of directors announced Dec. 2, 2021 that it is planning to raise the quarterly dividend on the "
           "company's common stock to 72.75 cents per share for the first quarter of 2022"),
          ("0000783325-25-000068", "The board of directors announced Dec. 4, 2025 that it is planning to raise the quarterly dividend on the "
           "company’s common stock to 95.25"),
          ("0000783325-26-000117", "The board of directors announced on Dec. 3, 2026 that it is planning to raise the quarterly dividend on "
           "the company’s common stock to $1.02 per share for the first quarter of 2027")]
for acc_, q_ in INTENT:                   # read and asserted, not encoded (intentions: the SCHW, C and WFC rule)
    quote(path(acc_, "EX-99*.rows.txt"), q_)
for acc_ in ("0000107815-22-000094", "0000107815-23-000077", "0000107815-24-000070", "0000107815-24-000273", "0000107815-25-000007",
             "0000783325-26-000003"):         # the other December-January presentations: the same intentions, before each declaration
    assert "planning to raise the quarterly dividend" in text(path(acc_, "EX-99*.rows.txt"))[0], acc_
OUT_DIV = []
prev_rate = old["dividends"][-1]["quarterly"]
cand = sorted([(d_, r_, s_, f"'{q_}' ({s_})", True) for d_, r_, s_, q_ in DVS]
              + [(pr["published"], pr["raw"]["dps_q"], pr["source"], f"the {pr['quarter']} release's dividends per share for the quarter", False)
                 for pr in PRINTS], key=lambda x: (x[0], not x[4]))
prev_decl = True
for d_, r_, s_, why, decl in cand:
    if abs(r_ - prev_rate) < 0.005:
        continue                  # the same rate restated: the first filing stands
    if r_ < prev_rate and prev_decl:
        continue                  # a release reporting the quarter's old rate after the next one was stated (the 2010-2013 rule)
    OUT_DIV.append({"published": d_, "quarterly": r_, "source": s_, "note": f"{dm(r_)} a quarter, {dm(r_ * 4)} a year: {why}",
                    **({"declared": True} if decl else {})})
    prev_rate, prev_decl = r_, decl
assert [(d["published"], d["quarterly"]) for d in OUT_DIV] == [("2022-02-03", 0.7275), ("2023-02-02", 0.78), ("2024-02-01", 0.835),
                                                                ("2025-02-04", 0.8925), ("2026-02-05", 0.9525)], OUT_DIV
assert all(d.get("declared") for d in OUT_DIV)
f["dividends"] += OUT_DIV

# ── the rest of the sheet ────────────────────────────────────────────────────────────────────────────────────────────────────────
f["_doc"] = old["_doc"].replace("gen_wec_1417.py (2014-2017) and gen_wec_1821.py (2018-2021)",
                                "gen_wec_1417.py (2014-2017), gen_wec_1821.py (2018-2021) and gen_wec_2226.py (2022-2026)")
assert "gen_wec_2226.py" in f["_doc"], old["_doc"]

# every earlier fact unchanged
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
for k, v in old["sources"].items():
    assert f["sources"][k] == v, k
for k in ("guides", "events", "listings", "rule_t", "splits", "distributions", "price_basis", "company_names", "pending_deals",
          "deal_closings", "guide_basis_ends", "eps_guide_basis"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WEC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wec_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(f['sources'])} sources ({len(f['sources']) - len(old['sources'])} new), {len(V)} vintages, {len(PRINTS)} "
      f"prints, {len(GUIDE)} guides, {len(OUT_DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
