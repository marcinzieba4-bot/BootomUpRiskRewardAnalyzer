#!/usr/bin/env python3
"""Extend retro/facts/HON.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_hon.py, gen_hon_1013.py, gen_hon_1417.py and gen_hon_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quoted sentence is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27
(the last weekly date) are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 773840 <dir>
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 2021-12-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/hon/gen_hon_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/HON.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hon_2226.json

--facts-in is the 2008-2021 sheet gen_hon_1821.py writes (default: retro/facts/HON.json, which must then hold 2008-2021 only).
What the batch reads and decides is in retro/README.md, "HON 2022-2026".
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
START, CUT = "2022-01-01", "2026-11-27"
CIK = 773840
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HON")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
YAHOO = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): (v["numerator"], v["denominator"])
         for v in chart.get("events", {}).get("splits", {}).values()}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "HON.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return norm(s)


def num(t):
    t = t.replace(",", "").replace("$", "").replace("~", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?(?=[\d.])(\d[\d,]*)?(\.\d+)?\)?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None, lead=False):
    """The first row whose label matches `label` (a regex on the first cell), at or after the first line matching `anchor` (and then
    `after`), whose other cells are numbers (lead=True: its leading cells, a guide column after them allowed); returns (numbers, the
    row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        if not re.fullmatch(label, cells[0]) or len(cells) < 2:
            continue
        body = [c for c in cells[1:] if c]
        if lead:
            m = 0
            while m < len(body) and NUMCELL.match(body[m]):
                m += 1
            body = body[:m]
        if body and all(NUMCELL.match(c) for c in body):
            vals = [num(c) for c in body]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has_row(p, label, anchor):
    try:
        ls = lines(p)
        i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
        return any(re.fullmatch(label, ls[k].split("|")[0].strip()) for k in range(i, min(i + 40, len(ls))))
    except StopIteration:
        return False


def pub(acc):
    """The date a filing counts from: EDGAR's UTC acceptance time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in f["sources"], sid
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
fe = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {"F2021": "0000773840-22-000018", "F2022": "0000773840-23-000013", "F2023": "0000773840-24-000014",
     "F2024": "0000773840-25-000010", "F2025": "0000773840-26-000013"}
D = {k: path(a, "10-K__*.rows.txt") for k, a in K.items()}
SID = {}
for i, k in enumerate(K):
    SID[k] = src(f"HN{105 + i}", K[k], f"Honeywell International {k[1:]} 10-K", f"history vintage {k[1:]}; the 'why'")
# the builder's theme readings, from each 10-K's own words (counts asserted, lower case; 'online' as a word): e-commerce, streaming,
# crypto, blockchain, GLP-1 and obesity never; cyclical never (DURABLE, as from the FY2019 10-K); the other words are quoted below
WORDS = ("e-commerce", "online", "cloud", "streaming", "electric vehicle", "electrification", "crypto", "blockchain", "cyclical",
         "artificial intelligence", "generative", "glp-1", "obesity")
COUNTS = {"F2021": (0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), "F2022": (0, 0, 5, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0),
          "F2023": (0, 1, 6, 0, 1, 0, 0, 0, 0, 5, 0, 0, 0), "F2024": (0, 2, 4, 0, 0, 0, 0, 0, 0, 11, 2, 0, 0),
          "F2025": (0, 2, 4, 0, 0, 0, 0, 0, 0, 19, 2, 0, 0)}
for _k in D:
    _t = joined(D[_k]).lower()
    got = tuple(len(re.findall(r"\b" + re.escape(w) if w == "online" else re.escape(w), _t)) for w in WORDS)
    assert got == COUNTS[_k], (_k, got)
for _k in ("F2022", "F2023", "F2024", "F2025"):          # Item 6 reserved from the FY2022 10-K; the FY2021 10-K still prints it
    quote(D[_k], "ITEM 6 | [Reserved]")

I6 = r"^(Item 6\.( \|)? Selected Financial Data|SELECTED FINANCIAL DATA)$"
SEGNOTE = r"(?i)^Note \d+\.?\s*[—.-]*\s*Segment Financial Data"
STMT = r"(?i)^Consolidated Statement of Operations$"
CFS = r"(?i)^Consolidated Statement of Cash Flows$"
EPSNOTE = r"(?i)^Note \d+\.?\s*[—.-]*\s*Earnings (\(Loss\) )?Per Share"


def stmt(fk, label, n=3):
    return row(D[fk], label, STMT, n=n)


OLDSEG = ("Aerospace", "Honeywell Building Technologies", "Performance Materials and Technologies", "Safety and Productivity Solutions")
NEWSEG = ("Aerospace Technologies", "Industrial Automation", "Building Automation", "Energy and Sustainability Solutions")


def seg_sales(fk):
    """Each segment's net sales, the last two years, from the segment note: the segment's 'Total' or 'Net ... sales' row under its
    product and service lines (FY2021-FY2023), or the 'Total Net sales' row of each year's table (FY2024-FY2025, ASU 2023-07)."""
    p, ls = D[fk], lines(D[fk])
    i0 = next(k for k in range(len(ls)) if re.search(SEGNOTE, ls[k]))
    out = []
    if fk in ("F2021", "F2022", "F2023"):
        for lab in OLDSEG:
            k = next(k for k in range(i0, len(ls)) if ls[k].split("|")[0].strip() == lab)
            k = next(j for j in range(k + 1, k + 6) if re.match(r"(Total|Net .* sales) \|", ls[j]))
            v = [num(c) for c in ls[k].split("|")[1:] if c.strip()]
            assert len(v) == 3, (fk, lab, ls[k])
            CHECK.setdefault(p, []).append(ls[k])
            out.append([lab, round(v[0] / 1000, 3), round((v[0] / v[1] - 1) * 100 + 0.0, 1)])
        return out
    y = int(fk[1:])
    tabs = {}
    for yy in (y, y - 1):
        k = next(k for k in range(i0, len(ls)) if ls[k].startswith(f"Year Ended December 31, {yy} | Aerospace Technologies |"))
        j = next(j for j in range(k, k + 6) if ls[j].startswith("Total Net sales |"))
        CHECK.setdefault(p, []).append(ls[k])
        CHECK.setdefault(p, []).append(ls[j])
        tabs[yy] = [num(c) for c in ls[j].split("|")[1:] if c.strip()]
        assert [c.strip() for c in ls[k].split("|")][1:5] == list(NEWSEG), ls[k]
    for i, lab in enumerate(NEWSEG):
        out.append([lab, round(tabs[y][i] / 1000, 3), round((tabs[y][i] / tabs[y - 1][i] - 1) * 100 + 0.0, 1)])
    return out


def seg_profit(fk):
    """Total segment profit, the last year: the reconciliation's 'Segment profit' row (FY2023-FY2025), or the segment note's
    segment rows summed with Corporate and All Other (FY2021-FY2022, whose total row has no label; the sum is asserted against it)."""
    p, ls = D[fk], lines(D[fk])
    if fk in ("F2021", "F2022"):
        i0 = next(k for k in range(len(ls)) if re.search(SEGNOTE, ls[k]))
        k = next(k for k in range(i0, len(ls)) if re.fullmatch(r"Segment [Pp]rofit", ls[k].strip()))
        tot = [0.0, 0.0, 0.0]
        for lab in OLDSEG + ("Corporate and All Other",):
            j = next(j for j in range(k, k + 8) if ls[j].split("|")[0].strip() == lab)
            v = [num(c) for c in ls[j].split("|")[1:] if c.strip()]
            CHECK.setdefault(p, []).append(ls[j])
            tot = [a + b for a, b in zip(tot, v)]
        j = next(j for j in range(k, k + 9) if re.fullmatch(r"[\d,]+ \| [\d,]+ \| [\d,]+", ls[j].strip()))
        assert [num(c) for c in ls[j].split("|")] == tot, (fk, tot, ls[j])
        CHECK.setdefault(p, []).append(ls[j])
        return tot
    v, t = row(p, r"(Total )?[Ss]egment profit", SEGNOTE, r"^Segment profit \|", n=3)
    return v


def eps_note_shares(fk):
    v, t = row(D[fk], r"Total (weighted )?average (number of common |diluted )?shares( outstanding)?", EPSNOTE, r"(?i)^Assuming Dilution", n=3)
    return v


LEADS = {
    "F2021": ("Honeywell International Inc. (Honeywell or the Company) invents and commercializes technologies that address some of the "
              "world’s most critical challenges around energy, safety, security, air travel, productivity, and global urbanization."),
    "F2023": ("Honeywell International Inc. (Honeywell, we, us, our, or the Company) is an integrated operating company serving a broad "
              "range of industries and geographies around the world."),
}
LEADS["F2022"] = LEADS["F2021"]
LEADS["F2024"] = LEADS["F2023"]
LEADS["F2025"] = ("Honeywell International Inc. (Honeywell, we, us, our, or the Company) is an integrated operating company serving a broad "
                  "range of industries and geographies around the world, with a portfolio that is underpinned by our Honeywell Accelerator "
                  "operating system and Honeywell Forge platform.")
UNIQUE = {k: ("Each of our businesses is subject to unique industry and economic conditions that may adversely affect the markets and "
              "operating conditions of our customers, which in turn can affect demand for our products and services and our results of "
              "operations.") for k in ("F2021", "F2022", "F2023", "F2024")}
UNIQUE["F2025"] = ("The Company and each of our businesses is subject to unique industry and economic conditions that may adversely affect "
                   "the markets and operating conditions of our customers, which in turn can affect demand for our products and services "
                   "and our results of operations.")
AERO = {"F2021": "Aerospace—Our Aerospace business is impacted by customer buying patterns of aftermarket parts, supplier stability, "
                 "factory transitions, and global supply chain capacity constraints that may lead to shortages of crucial components.",
        "F2024": "Aerospace Technologies—Our Aerospace business is impacted by customer buying patterns of aftermarket parts, supplier "
                 "stability, factory transitions, and global supply chain capacity constraints that may lead to shortages of crucial "
                 "components."}
AERO["F2022"] = AERO["F2023"] = AERO["F2021"]
AERO["F2025"] = AERO["F2024"]
CLIMATE = {}
for _k in D:                       # each 10-K's climate sentence, found by its opening words (asserted once per 10-K)
    _m = re.findall(r"We do not believe that [Ff]ederal, [Ss]tate,? and local provisions regulating the discharge of materials into the "
                    r"environment[^.]*\.", joined(D[_k]))
    assert len(_m) == 1, (_k, _m)
    CLIMATE[_k] = _m[0]
CLOUD_RISK = {"F2021": "directed at the Company, its products, its customers and/or its third party service providers, including cloud providers",
              "F2022": "directed at the Company, its products, its customers, and/or its third party service providers, including cloud providers",
              "F2023": "directed at the Company, its products, its customers, and/or its third party software and service providers, including cloud providers"}
CLOUD_IT = {"F2021": "including disruptions at our cloud computing, server, systems and other third party IT service providers",
            "F2022": "including disruptions at our cloud computing, server, systems and other third party IT service providers",
            "F2023": "including disruptions at our cloud computing, server, systems, and other third party IT service providers",
            "F2024": "including disruptions at our cloud computing, server, systems, and other third party IT service providers",
            "F2025": "including disruptions at our cloud computing, server, systems, and other third party IT service providers"}
CLOUD_SPS = {"F2021": "gas detection technology; and cloud-based notification and emergency messaging",
             "F2022": "custom-engineered sensors, switches, and controls for sensing and productivity solutions; and cloud-based "
                      "notification and emergency messaging",
             "F2023": "custom-engineered sensors, switches, and controls for sensing and productivity solutions; and cloud-based "
                      "notification and emergency messaging"}
CLOUD_GOV = {k: "the security of data on the cloud, persistent threats, and cybersecurity risks" for k in ("F2023", "F2024", "F2025")}
AI = {"F2022": ("Leveraging the Honeywell Forge enterprise performance management software solution’s artificial intelligence and machine "
                "learning algorithms"),
      "F2023": ("including technologies such as artificial intelligence and machine learning in our target end markets"),
      "F2024": ("These products and services are combined with proprietary machine learning and artificial intelligence algorithms in "
                "products and projects which are digitally enabled through our industry leading industrial IoT platform, Honeywell Forge."),
      "F2025": ("These products and services are combined with proprietary machine learning and artificial intelligence algorithms in "
                "products and projects which are digitally enabled through our industry leading industrial Internet of Things (IoT) "
                "platform")}
AI_RISK = {k: "including technologies such as artificial intelligence and machine learning in our target end markets"
           for k in ("F2023", "F2024", "F2025")}
EV = {"F2022": "Fleet Electrification. We developed a strategy to further improve our fleet’s fuel economy through a plan to electrify our "
               "global fleet",
      "F2023": "We provide ready-now solutions for more-electric aircraft, electric vehicles, and advanced energy storage systems, including "
               "a broad array of sensors for use in battery management systems"}
ONLINE = {"F2023": "Training is administered and tracked through online learning modules."}
ONLINE["F2024"] = ONLINE["F2025"] = ONLINE["F2023"]
ONLINE2 = {k: "to gain unauthorized access to IT, operational technology, and online services infrastructure" for k in ("F2024", "F2025")}


def why(fk, y):
    lead, un, ae = quote(D[fk], LEADS[fk]), quote(D[fk], UNIQUE[fk]), quote(D[fk], AERO[fk])
    return (f"'{lead}' (the FY{y} 10-K's own words); its risk factors call no business cyclical: '{un}' '{ae}' (the word cyclical is "
            "not in the 10-K, asserted), so DURABLE, as from the FY2019 10-K (the CAT, CB and NEM rule read from each 10-K's own words); "
            "the kind changes the class label only")


def cloud_text(fk):
    bits = []
    if fk in CLOUD_RISK:
        bits.append(f"a cybersecurity risk ('{quote(D[fk], CLOUD_RISK[fk])}')")
    bits.append(f"an IT risk ('{quote(D[fk], CLOUD_IT[fk])}')")
    if fk in CLOUD_GOV:
        bits.append(f"the board's cybersecurity oversight ('{quote(D[fk], CLOUD_GOV[fk])}')")
    if fk in CLOUD_SPS:
        bits.append(f"a Safety and Productivity Solutions offering ('{quote(D[fk], CLOUD_SPS[fk])}'), Honeywell's own product on the "
                    "cloud")
    n = COUNTS[fk][2]
    return f"the 10-K uses the word cloud {n} times, among them: " + "; ".join(bits) + " (text only)"


def theme_text(fk):
    """(HON 2022-2026) the 10-K's own words for the themes live by its date: the AI words (GENAI), the electric-vehicle and
    electrification words (EV), the online words (ECOMMERCE); each quoted, text only."""
    t = {}
    if fk in AI:
        a = [quote(D[fk], AI[fk])] + ([quote(D[fk], AI_RISK[fk])] if fk in AI_RISK and AI_RISK[fk] != AI[fk] else [])
        t["ai"] = a
    if fk in EV:
        t["ev"] = quote(D[fk], EV[fk])
    if fk in ONLINE:
        t["online"] = [quote(D[fk], ONLINE[fk])] + ([quote(D[fk], ONLINE2[fk])] if fk in ONLINE2 else [])
    return t


DIVQ = {"F2021": ("we increased our quarterly dividend rate by 5% to $0.98 per share of common stock effective with the fourth quarter 2021 "
                  "dividend", 0.98),
        "F2022": ("we increased our quarterly dividend rate by 5% to $1.03 per share of common stock effective with the fourth quarter 2022 "
                  "dividend", 1.03),
        "F2023": ("we increased our quarterly dividend rate by 5% to $1.08 per share of common stock effective with the fourth quarter 2023 "
                  "dividend", 1.08),
        "F2024": ("we increased our quarterly dividend rate by 5% to $1.13 per share of common stock effective with the fourth quarter 2024 "
                  "dividend", 1.13),
        "F2025": ("we increased our quarterly dividend rate by 5% to $1.19 per share of common stock effective with the fourth quarter 2025 "
                  "dividend", 1.19)}


def divq(fk, y):
    s, q = DIVQ[fk]
    return q, (f"${q:g} a quarter (the FY{y} 10-K: '{quote(D[fk], s)}'; a rate counts from the first filing that states it)")


def vintage(fk, fy, eps, eps_src, rev, rev_src, sh, sh_src, normalization, first_excl, pe_start):
    rv = stmt(fk, r"Net sales")[0]
    sp = seg_profit(fk)
    pti = stmt(fk, r"Income (from continuing operations )?before taxes")[0]
    tax = stmt(fk, r"Tax expense( \(benefit\))?")[0]
    cfo = row(D[fk], r"Net cash provided by( \(used for\))? operating activities( from continuing operations)?", CFS, n=3)[0]
    cx = row(D[fk], r"(Expenditures for property, plant and equipment|Capital expenditures)", CFS, n=3)[0]
    rp = row(D[fk], r"Repurchases of common stock", CFS, n=3)[0]
    dq, dnote = divq(fk, fy)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    cont = " from continuing operations" if fk == "F2025" else ""
    v = {
        "published": f["sources"][SID[fk]]["published"],
        "sources": sorted({SID[fk]} | set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()), key=lambda s: -int(s[2:])),
        "company": "Honeywell International Inc.", "exchange": "Nasdaq", "symbol": "HON",
        "business_line": "; ".join(s.lower() for s in (OLDSEG if fk in ("F2021", "F2022", "F2023") else NEWSEG)),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps},
        "eps_normalized": {str(y): v for y, v in sorted(eps.items())}, "eps_sources": {str(y): s for y, s in sorted(eps_src.items())},
        "eps_excluded": {}, "eps_first_excluded": first_excl,
        "revenue_usd_b": {str(y): round(v / 1000, 6) for y, v in sorted(rev.items())},
        "revenue_sources": {str(y): s for y, s in sorted(rev_src.items())},
        "diluted_shares_m": {str(y): round(v, 3) for y, v in sorted(sh.items())},
        "shares_sources": {str(y): s for y, s in sorted(sh_src.items())},
        "shares_note": "diluted average shares, millions (each 10-K's earnings per share note, total average shares assuming dilution)",
        "normalization": normalization, "pe_window_start": pe_start,
        "prev_fy_op_margin": m(sp[0], rv[0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} total segment profit ${sp[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K{cont}), "
                                   "the segment margin, Honeywell's own measure"),
        "check_pretax_margin": m(pti[0], rv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} income{cont} before taxes ${pti[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} tax expense ${tax[0]:,.0f}M / income{cont} before taxes ${pti[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": round((rv[0] / rv[1] - 1) * 100 + 0.0, 1),
        "dividend_annual": round(dq * 4, 4), "dividend_note": dnote,
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities{cont} ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"repurchases of common stock ${-rp[0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": seg_sales(fk), "groups_basis": f"FY{fy % 100:02d} segment net sales (FY{fy} 10-K segment note)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": "A diversified industrial whose 10-K calls no business cyclical",
        "why": why(fk, fy),
        "climate_words": quote(D[fk], CLIMATE[fk]),
        "cloud_text": cloud_text(fk),
        "theme_words": dict(zip(WORDS, COUNTS[fk])),
        "theme_text": theme_text(fk),
    }
    assert abs(rv[0] / 1000 - v["revenue_usd_b"][str(fy)]) < 1e-9, (fk, "the statement's net sales against the history")
    return v


OLDV = old["history_vintages"]
P20 = OLDV[-1]                                                      # the FY2020 vintage: 2011-2020 carried from it
assert P20["fy_label"] == "FY20" and P20["eps_first_excluded"] == {}
CO = {int(y): (v, P20["eps_sources"][y]) for y, v in P20["eps_normalized"].items()}

# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the release shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
RST = r"^Consolidated Statement of Operations"
SEG = r"^(Honeywell International Inc\. )?Segment Data"
PR = []
OLDP = {p["quarter"]: p for p in old["prints"]}
REALIGN = re.search(r"'(Honeywell also announced today that it is realigning its ACS business segment[^']*)'",
                    OLDP["Q3 2021"]["seg_note"]).group(1)
SPINS = re.search(r"'(the spin-offs of the former Transportation Systems business[^']*)'", OLDP["Q3 2021"]["seg_note"]).group(1)
VICTOR = None            # the 8-K of 2023-10-10 (the realignment into four segments, from Q1 2024), quoted from Q1 2024 on
PAT = None               # the Q4 2025 release's words on Process Automation and Technology, quoted from Q1 2026 on
EPSROW = r"(Total )?[Ee]arnings (\(loss\) )?per share of common stock( from continuing operations)?\s?[—-]\s?assuming dilution"
PTIROW = r"Income (\(loss\) )?(from continuing operations )?before taxes( and equity losses)?"
SHROW = r"Weighted average number of shares outstanding [-–—] assuming dilution"


def rel_path(acc):
    """The earnings release: exhibit 99, or 99.1 where the 8-K files supplemental schedules beside it (99.2, 99.3: segment recasts,
    disaggregated revenue, the 2025 separation announcement; read by no model)."""
    p = glob.glob(os.path.join(SP, "*", acc, "EX-99__*.rows.txt")) + glob.glob(os.path.join(SP, "*", acc, "EX-99.1__*.rows.txt"))
    assert len(p) == 1, (acc, p)
    return p[0]


def prt(sid, acc, quarter, fy, q, release):
    global VICTOR, PAT
    p = rel_path(acc)
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} results (8-K exhibit 99)",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"{quarter}: net sales, the Aerospace and Automation and Control Solutions segments' net sales "
                                     "(SUCCESSORS), total segment profit, income before taxes, diluted EPS and diluted shares, against "
                                     "the year-ago quarter; the outlook"}
    rv, t_rv = row(p, r"Net sales", RST, lead=True)
    pti, t_pt = row(p, PTIROW, RST, lead=True)
    ep, t_e = row(p, EPSROW, RST, lead=True)
    sh, t_s = row(p, SHROW, RST, lead=True)
    new = has_row(p, r"Building Automation", SEG)
    aero_lab = "Aerospace Technologies" if new else "Aerospace"
    aero_in = has_row(p, aero_lab, SEG)
    ae, t_a = row(p, aero_lab, SEG, lead=True) if aero_in else (None, None)
    if new:
        a1, t_h = row(p, r"Building Automation", SEG, lead=True)
        a2, t_x = row(p, r"Industrial Automation", SEG, lead=True)
        if VICTOR is None:
            pv = path("0000773840-23-000076", "EX-99*.rows.txt")
            VICTOR = quote(pv, "The new segmentation will take effect beginning first quarter 2024.")
            quote(pv, "Honeywell enables process industry operations, creates world-class sensor technologies, automates supply chains, "
                      "makes warehouses smarter, and improves worker safety")
        succ = "Building Automation and Industrial Automation"
        acs_note = ("Building Automation plus Industrial Automation {now} vs {prior} (the automation successors of the realigned "
                    "Automation and Control Solutions, Honeywell Building Technologies and Safety and Productivity Solutions, in the "
                    "four segments of the 8-K of 2023-10-10: '" + VICTOR + "')")
        if fy >= 2026:
            if PAT is None:
                PAT = quote(path("0000773840-26-000006", "EX-99.1*.rows.txt"),
                            "Beginning in 2026, the core Process Solutions business will be reported as part of Process Automation and "
                            "Technology (PA&T).")
            acs_note = acs_note[:-1] + "; '" + PAT + "')"
    else:
        a1, t_h = row(p, r"Honeywell Building Technologies", SEG, lead=True)
        a2, t_x = row(p, r"Safety and Productivity Solutions", SEG, lead=True)
        succ = "Honeywell Building Technologies and Safety and Productivity Solutions"
        acs_note = ("Honeywell Building Technologies plus Safety and Productivity Solutions {now} vs {prior} (the realigned Automation "
                    "and Control Solutions: '" + REALIGN + "'; Home and Building Technologies without the Homes business is Honeywell "
                    "Building Technologies: '" + SPINS + "')")
    ac = [a + b for a, b in zip(a1, a2)]
    sup = f" (as {succ})"
    if not aero_in:
        sup += "; Aerospace in discontinued operations, not reported"
    f["sources"][sid]["supports"] = f["sources"][sid]["supports"].replace(" (SUCCESSORS)", sup)
    sp, t_p = row(p, r"Total [Ss]egment [Pp]rofit( from continuing operations)?", SEG, lead=True)
    cash, t_k = row(p, r"Cash and cash equivalents", r"^Consolidated Balance Sheet", lead=True)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "aero_m": ae[0] if ae else None, "aero_prior_m": ae[1] if ae else None,
                 "acs_m": ac[0], "acs_prior_m": ac[1], "sp_m": sp[0], "sp_prior_m": sp[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                 "eps_q": ep[0], "eps_q_prior": ep[1], "dil_sh_m": sh[0]},
         "rows": {"net_sales": t_rv, "pretax": t_pt, "eps": t_e, "shares": t_s, "aerospace": t_a, "acs": f"{t_h} + {t_x}",
                  "segment_profit": t_p, "cash": t_k, "acs_1": t_h, "acs_2": t_x}}
    r = d["raw"]
    disc = ""
    if fy >= 2026 and q >= 3:
        disc = "; Aerospace Technologies in discontinued operations (the Aerospace spin-off of 2026-06-29), the year-ago quarter recast"
    elif (fy, q) >= (2025, 4):
        disc = "; the Advanced Materials business in discontinued operations (the Solstice spin-off of 2025-10-30), the year-ago quarter recast"
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "aero_pct": g1(r["aero_prior_m"], r["aero_m"]) if ae else None, "acs_pct": g1(r["acs_prior_m"], r["acs_m"]),
              "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"net sales {fm(r['rev_m'])} vs {fm(r['rev_prior_m'])} a year earlier" + disc,
              "seg_note": ((f"{aero_lab} {fm(r['aero_m'])} vs {fm(r['aero_prior_m'])}, " if ae else "Aerospace not reported (discontinued), ")
                           + acs_note.format(now=fm(r["acs_m"]), prior=fm(r["acs_prior_m"]))),
              "margin_note": (f"total segment profit {fm(r['sp_m'])} vs {fm(r['sp_prior_m'])}, income before taxes {fm(r['pti_m'])} vs "
                              f"{fm(r['pti_prior_m'])}"),
              "eps_note": f"diluted {fe(r['eps_q'])} vs {fe(r['eps_q_prior'])}" + (" (from continuing operations)" if (fy, q) >= (2025, 4) else ""),
              "cash_note": f"cash and cash equivalents {fm(cash[0])} at the quarter's end",
              "next_print": NEXT[q], "source_title": f["sources"][sid]["title"]})
    if q == 4:                         # the Q4 release's twelve-month columns: the full year, until the 10-K (the UNH and CB builders)
        assert len(rv) == 4 and len(pti) == 4 and len(ep) == 4 and len(sh) == 4, quarter
        tax, _ = row(p, r"Tax expense( \(benefit\))?", RST, lead=True)
        if fy <= 2023:                 # the company's adjusted EPS (pension MTM and the listed one-offs out): the reconciliation's row
            x, tx = row(p, r"Adjusted earnings per share of common stock - diluted", r"^Reconciliation of Earnings per Share to Adjusted",
                        lead=True)
            g, tg = row(p, r"Earnings per share of common stock - diluted ?(\(1\)|1)?", r"^Reconciliation of Earnings per Share to Adjusted",
                        lead=True)
            assert g[2] == ep[2], (quarter, g, ep)
            eps_y, eps_text = x[2], (f"the company's diluted EPS excluding the pension mark-to-market adjustment and the one-off items "
                                     f"the release lists ('{tx}'; GAAP {fe(g[2])})")
            d["_prior_company"] = x[3]
        else:                          # GAAP from FY2024 (the adjusted EPS also removes the recurring amortization: decided below)
            eps_y, eps_text = ep[2], f"GAAP diluted EPS{' from continuing operations' if fy >= 2025 else ''} ('{t_e}')"
        CO[fy] = (eps_y, sid)
        note = f"FY{fy % 100:02d} ${eps_y:.2f}, {eps_text}, from the {quarter} release's twelve months, until the 10-K"
        d["fy_actual_gaap_eps"] = ep[2]
        d["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y, "revenue_usd_b": round(rv[2] / 1000, 6),
            "diluted_shares_m": sh[2], "op_margin": mg(sp[2], rv[2]),
            "op_margin_note": f"FY{fy % 100:02d} total segment profit {fm(sp[2])} / net sales {fm(rv[2])} ({quarter} release), the segment margin",
            "pretax_margin": mg(pti[2], rv[2]),
            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {fm(pti[2])} / net sales {fm(rv[2])} ({quarter} release)",
            "tax_rate": round(tax[2] / pti[2], 4),
            "tax_note": f"FY{fy % 100:02d} tax expense {fm(tax[2])} / income before taxes {fm(pti[2])}",
            "sales_growth": round((rv[2] / rv[3] - 1) * 100 + 0.0, 1),
            "normalization_note": note}
        if fy == 2025:                 # the release restates FY2024 for the Advanced Materials discontinued operations, until the 10-K
            d["fy_actual"]["restates"] = {"2024": {
                "eps": ep[3], "revenue_usd_b": round(rv[3] / 1000, 6),
                "note": (f"FY24 ${ep[3]:.2f} and net sales {fm(rv[3])} from continuing operations ('{t_e}'; '{t_rv}': the Advanced "
                         "Materials business in discontinued operations after the Solstice spin-off)")}}
    PR.append(d)
    return p


RL = {}
REL = (("HN110", "0000773840-22-000009", "Q4 2021", 2021, 4, "Feb 3"), ("HN111", "0000773840-22-000035", "Q1 2022", 2022, 1, "Apr 29"),
       ("HN112", "0000773840-22-000052", "Q2 2022", 2022, 2, "Jul 28"), ("HN113", "0000773840-22-000069", "Q3 2022", 2022, 3, "Oct 27"),
       ("HN114", "0000773840-23-000004", "Q4 2022", 2022, 4, "Feb 2"), ("HN115", "0000773840-23-000035", "Q1 2023", 2023, 1, "Apr 27"),
       ("HN116", "0000773840-23-000070", "Q2 2023", 2023, 2, "Jul 27"), ("HN117", "0000773840-23-000083", "Q3 2023", 2023, 3, "Oct 26"),
       ("HN118", "0000773840-24-000007", "Q4 2023", 2023, 4, "Feb 1"), ("HN119", "0000773840-24-000045", "Q1 2024", 2024, 1, "Apr 25"),
       ("HN120", "0000773840-24-000081", "Q2 2024", 2024, 2, "Jul 25"), ("HN121", "0000773840-24-000097", "Q3 2024", 2024, 3, "Oct 24"),
       ("HN122", "0000773840-25-000005", "Q4 2024", 2024, 4, "Feb 6"), ("HN123", "0000773840-25-000035", "Q1 2025", 2025, 1, "Apr 29"),
       ("HN124", "0000773840-25-000062", "Q2 2025", 2025, 2, "Jul 24"), ("HN125", "0000773840-25-000104", "Q3 2025", 2025, 3, "Oct 23"),
       ("HN126", "0000773840-26-000006", "Q4 2025", 2025, 4, "Jan 29"), ("HN127", "0000773840-26-000055", "Q1 2026", 2026, 1, "Apr 23"),
       ("HN128", "0000773840-26-000120", "Q2 2026", 2026, 2, "Jul 23"), ("HN129", "0000773840-26-000141", "Q3 2026", 2026, 3, "Oct 22"))
for sid, acc, qq, fy, q, rel in REL:
    RL[qq] = prt(sid, acc, qq, fy, q, rel)
assert [CO[y][0] for y in (2021, 2022, 2023, 2024, 2025)] == [8.06, 8.76, 9.16, 8.71, 7.57], CO
PRIOR = {p["quarter"]: p.pop("_prior_company") for p in PR if "_prior_company" in p}
assert PRIOR == {"Q4 2021": 7.10, "Q4 2022": 8.06, "Q4 2023": 8.76}, PRIOR
# the Q4 releases' year-ago adjusted EPS: from the Q4 2024 release it is the amended measure (FY2023 $9.52, which also removes the
# recurring amortization of acquired intangibles); FY2023 keeps the company's $9.16 as first printed (asserted, display only)
assert row(RL["Q4 2024"], r"Adjusted earnings per share of common stock - diluted", r"^Reconciliation of Earnings per Share to Adjusted",
           lead=True)[0][3] == 9.52
AMORT = quote(path("0000773840-24-000075", "EX-99*.rows.txt"),
              "For periods beginning on or after April 1, 2024, Honeywell began excluding the impact of amortization expense for "
              "acquisition-related intangible assets and certain acquisition-related costs, including the related tax effects, from "
              "segment profit and adjusted earnings per share.")
src("HN130", "0000773840-24-000075", "Honeywell 8-K (Items 2.02, 7.01): recast of segment profit and adjusted earnings per share "
    "(exhibit 99)", "the amended non-GAAP measures from the second quarter of 2024: segment profit and adjusted EPS also exclude the "
    "amortization of acquisition-related intangibles and acquisition-related costs (no model reads its recast figures)")
SOLQ = quote(RL["Q4 2025"], "The advanced materials (AM) business is excluded from the ESS reportable business segment in the fourth "
                            "quarter and full-year 2025 results following the spin-off of Solstice Advanced Materials and subsequent "
                            "classification of AM as discontinued operations.")

# ── the five 10-K vintages: EPS the company's figures (2011-2023) and GAAP (2024 on), net sales from Item 6 (FY2021, five years) or
# the statement of operations (three years), earlier years from the latest earlier vintage, diluted shares from the earnings per share
# note (three years); the ten fiscal years to the latest one ──
V = []
GAAP = {}
prev = P20
for fk, fy in (("F2021", 2021), ("F2022", 2022), ("F2023", 2023), ("F2024", 2024), ("F2025", 2025)):
    if fk == "F2021":
        rv5, _ = row(D[fk], r"Net sales", I6, n=5)
        ep5, _ = row(D[fk], r"Assuming dilution", I6, r"^Earnings from (continuing )?operations:$", n=5)
        assert ep5 == [7.91, 6.72, 8.41, 8.98, 2.00], ep5
        rvn = 5
        rvs = rv5
        gaap_y = {fy - i: ep5[i] for i in range(5)}
    else:
        rvs = stmt(fk, r"Net sales")[0]
        rvn = 3
        ep3 = stmt(fk, EPSROW)[0]
        gaap_y = {fy - i: ep3[i] for i in range(3)}
    GAAP.update({k: v for k, v in gaap_y.items() if k not in GAAP or fk == "F2025"})
    sh = eps_note_shares(fk)
    first = fy - 9
    years = list(range(first, fy + 1))
    if fk == "F2024":
        CO[2024] = (gaap_y[2024], SID[fk])
    if fk == "F2025":                  # GAAP from continuing operations: the 10-K's FY2024 (restated, Advanced Materials discontinued)
        CO[2024] = (gaap_y[2024], SID[fk])        # and FY2025 (after the impairment the 8-K of 2026-02-17 announces)
        CO[2025] = (gaap_y[2025], SID[fk])
    rev = {y: prev["revenue_usd_b"][str(y)] * 1000 for y in years if y <= fy - rvn}
    rev.update({fy - i: rvs[i] for i in range(rvn)})
    rev_src = {y: prev["revenue_sources"][str(y)] for y in years if y <= fy - rvn}
    rev_src.update({fy - i: SID[fk] for i in range(rvn)})
    shs = {y: prev["diluted_shares_m"][str(y)] for y in years if y <= fy - 3}
    shs.update({fy - i: sh[i] for i in range(3)})
    sh_src = {y: prev["shares_sources"][str(y)] for y in years if y <= fy - 3}
    sh_src.update({fy - i: SID[fk] for i in range(3)})
    for y in years:                    # an overlapping year agrees with the earlier vintage, but the FY2025 10-K's 2023-2024 (restated
        restated = fk == "F2025" and y in (2023, 2024)     # for the Advanced Materials discontinued operations, as published)
        if str(y) in prev["revenue_usd_b"] and not restated:
            assert abs(rev[y] / 1000 - prev["revenue_usd_b"][str(y)]) < 1e-6, (fk, y, "net sales restated")
        if str(y) in prev["diluted_shares_m"]:
            assert abs(shs[y] - prev["diluted_shares_m"][str(y)]) < 0.05, (fk, y, "shares restated", shs[y], prev["diluted_shares_m"][str(y)])
    bits = []
    for y in years:
        e, s_ = CO[y]
        if y <= 2023:
            bits.append(f"FY{y % 100:02d} ${e:.2f} ({s_})")
        else:
            bits.append(f"FY{y % 100:02d} ${e:.2f} GAAP{' from continuing operations' if fk == 'F2025' else ''} ({s_})")
    tail = ""
    if 2021 in years:
        tail += "; FY21's also excludes the UOP matters expense, the retail footwear gain and the Garrett items the release lists"
    if 2022 in years:
        tail += "; FY22's also excludes the Russian-related charges and the NARCO Buyout and HWI Sale expense"
    if 2023 in years:
        tail += "; FY23's also excludes the Bendix liability adjustment (the company's figure as first printed, $9.16, before the 2024 amendment)"
    if 2024 in years:
        tail += ("; from FY2024 GAAP, as the company's adjusted EPS also excludes the amortization of acquired intangibles from the "
                 f"second quarter of 2024 ('{AMORT}'), which recurs, and no filing prints FY2024 or later excluding only the one-offs")
    if fk == "F2025":
        tail += (f"; FY24 and FY25 from continuing operations, the Advanced Materials business discontinued ('{SOLQ}'), while FY2023 "
                 "and earlier keep it (a seam, as published)")
    normalization = ("the company's diluted EPS excluding the pension mark-to-market adjustment and the one-off items each Q4 release "
                     "lists (to FY2023), from the Q4 release that first prints each year, in every later vintage (the CAT 2014-2017 and "
                     "ACN rules), on the company's basis, net income attributable to Honeywell: " + "; ".join(bits) + tail)
    v = vintage(fk, fy, {y: CO[y][0] for y in years}, {y: CO[y][1] for y in years}, rev, rev_src, shs, sh_src, normalization, {},
                f"{first}-01-01")
    V.append(v)
    prev = v
for v in V:
    assert all(x > 0 for x in v["eps_normalized"].values()) and len(v["eps_normalized"]) == 10
assert V[-1]["eps_normalized"]["2024"] == 7.58 and V[-1]["eps_normalized"]["2025"] == 6.94
# each Q4 release's full year agrees with the 10-K that follows it (net sales; shares within 0.6M; GAAP EPS), but FY2025's EPS: the
# 10-K's $6.94 against the release's $7.57 (the further impairment of the businesses held for sale, the 8-K of 2026-02-17)
for q, v in (("Q4 2021", V[0]), ("Q4 2022", V[1]), ("Q4 2023", V[2]), ("Q4 2024", V[3]), ("Q4 2025", V[4])):
    a = next(x for x in PR if x["quarter"] == q)
    y = str(a["fy_actual"]["fy"])
    assert a["fy_actual"]["revenue_usd_b"] == v["revenue_usd_b"][y], q
    assert abs(a["fy_actual"]["diluted_shares_m"] - v["diluted_shares_m"][y]) < 0.6, (q, a["fy_actual"]["diluted_shares_m"])
    assert a["fy_actual"]["eps_normalized"] == v["eps_normalized"][y] or q == "Q4 2025", q
    assert a["published"] < v["published"], q
IMP26 = quote(path("0000773840-26-000015", "EX-99.1*.rows.txt"),
              "Subsequent to the Earnings Release, the Company received incremental information that resulted in additional impairment "
              "charges")
V[-1]["normalization"] += f"; FY25's $6.94 is the 10-K's, after a further impairment ('{IMP26}', the 8-K of 2026-02-17): the release's $7.57 until the 10-K"
src("HN131", "0000773840-26-000015", "Honeywell 8-K (Item 7.01): additional impairment of the businesses held for sale after the Q4 2025 "
    "release (exhibit 99.1)", "the FY2025 10-K's lower income from continuing operations (no model reads the 8-K itself)")
V[-1]["sources"] = sorted(set(V[-1]["sources"]) | {"HN131"}, key=lambda s: -int(s[2:]))

# ── guides: each release's guidance table (the fiscal-year sales in dollars, the segment margin and its stated expansion) and EPS: the
# company's adjusted range (pension MTM and the listed one-offs out) to the 8-K of 2024-06-03, the GAAP range of the reconciliation
# (continuing operations from FY2026) from the Q2 2024 release, when the adjusted range also removes the recurring amortization ──
GD = []


def acc_of(sid):
    return next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))


RNG = re.compile(r"[~$]*\s?(\d+(?:\.\d+)?)\s?[%B]?\s?-\s?\$?\s?(\d+(?:\.\d+)?)|~\s?\$?(\d+(?:\.\d+)?)")


def rng(s):
    m = RNG.search(s.replace("$", ""))
    assert m, s
    return [float(m.group(1)), float(m.group(2))] if m.group(1) else [float(m.group(3))] * 2


def bps(s):
    """'Up 30 - 60 bps' -> [30, 60]; 'Down 20 - Flat bps' -> [-20, 0]; 'Up ~290 bps' -> [290, 290]."""
    s = s.replace("~", "").strip()
    m = re.fullmatch(r"(Up|Down) (\d+|Flat) - (\d+|Flat) bps", s) or re.fullmatch(r"(Up|Down) (\d+) bps", s)
    assert m, s
    sg = 1 if m.group(1) == "Up" else -1
    vals = [0 if x == "Flat" else sg * int(x) for x in m.groups()[1:]]
    return sorted(vals * (2 if len(vals) == 1 else 1))


def table_guide(sid, doc, fy, eps_basis, step=False, label_fy=None):
    p = rel_path(acc_of(sid))
    ls = lines(p)
    i0 = next(k for k in range(len(ls)) if re.search(r"(?i)^TABLE \d: .*FULL-YEAR \d{4} GUIDANCE", ls[k]))
    assert str(label_fy or fy) in ls[i0], (sid, ls[i0])
    tab = {}
    for k in range(i0 + 1, i0 + 16):
        cells = [c.strip() for c in ls[k].split("|")]
        lab = re.sub(r"[\d,]+$", "", cells[0]).strip()
        key = {"Sales": "sales", "Segment Margin": "segm", "Expansion": "exp", "Adjusted Earnings Per Share": "adj",
               "Earnings Per Share": "adj"}.get(lab)       # the Q4 2021 table: 'Earnings Per Share3', the company's adjusted figure
        if key and len(cells) > 1:
            tab.setdefault(key, (cells, ls[k]))
    cur = lambda cells: cells[-1]
    sl_cells, sl_line = tab["sales"]
    sm_cells, sm_line = tab["segm"]
    rv_g, segm = rng(cur(sl_cells)), rng(cur(sm_cells))
    for x in (sl_line, sm_line):
        quote(p, x)
    rec = r"^Reconciliation of Earnings per Share to Adjusted Earnings per Share"
    if eps_basis == "adjusted":
        e_cells, e_line = tab["adj"]
        ep_g = rng(cur(e_cells))
        quote(p, e_line)
        qline = e_line
        basis = ("the company's adjusted range, which excludes any pension mark-to-market adjustment and the one-offs it lists, its only "
                 "guided basis since 2010 (the GAAP range of the reconciliation is display only)")
    else:                              # the GAAP range: the reconciliation's EPS row, its last cell
        k = next(k for k in range(len(ls)) if re.search(rec, ls[k]))
        j = next(j for j in range(k, len(ls)) if re.match(r"Earnings per share of common stock( from continuing operations)? ?- diluted", ls[j])
                 and re.search(r"\$\d+\.\d+ - \$\d+\.\d+", ls[j]))
        cells = [c.strip() for c in ls[j].split("|")]
        ep_g = rng(cells[-1])
        quote(p, ls[j])
        qline = ls[j]
        e_cells, e_line = tab["adj"]
        quote(p, e_line)
        basis = ("the GAAP range" + (" from continuing operations" if fy >= 2026 else "") + " of the release's reconciliation (the "
                 f"company's adjusted range, '{norm(e_line)}', also excludes the recurring amortization of acquired intangibles"
                 + (" and the recurring pension income" if fy >= 2026 and sid in ("HN128", "HN129") else "") + ")")
    note = "sales: '" + norm(sl_line) + "'; segment margin: '" + norm(sm_line) + "'"
    g = {"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": norm(qline),
         "eps_guide": ep_g, "eps_guide_note": basis, "rev_guide_usd_b": rv_g, "note": note, "seg_margin_guide": segm}
    if step:                           # (HON 2022-2026) the table's own stated expansion: the guided step on the company's new basis
        x_cells, x_line = tab["exp"]
        quote(p, x_line)
        g["seg_margin_step_bp"] = bps(cur(x_cells))
        g["note"] += ("; expansion: '" + norm(x_line) + "' (the guided step as the table states it, its segment margin being on a basis "
                      "the vintage does not print)")
    GD.append(g)
    return p


table_guide("HN110", "Q4 2021 release", 2022, "adjusted")
table_guide("HN111", "Q1 2022 release", 2022, "adjusted")
table_guide("HN112", "Q2 2022 release", 2022, "adjusted")
table_guide("HN113", "Q3 2022 release", 2022, "adjusted")
table_guide("HN114", "Q4 2022 release", 2023, "adjusted")
table_guide("HN115", "Q1 2023 release", 2023, "adjusted")
table_guide("HN116", "Q2 2023 release", 2023, "adjusted")
table_guide("HN117", "Q3 2023 release", 2023, "adjusted")
# the Q4 2023 release's table is titled 'FULL-YEAR 2023 GUIDANCE' though it guides 2024 (its headline: 'Expect 2024 Adjusted Earnings
# Per Share2,3 of $9.80 - $10.10'), as published
table_guide("HN118", "Q4 2023 release", 2024, "adjusted", label_fy=2023)
quote(RL["Q4 2023"], "Expect 2024 Adjusted Earnings Per Share2,3 of $9.80 - $10.10, Up 7% - 10%")
table_guide("HN119", "Q1 2024 release", 2024, "adjusted")
# the 8-K of 2024-06-03 (the Global Access Solutions acquisition): the guide on the earlier basis after the acquisition (the column
# 'Guidance After the Acquisition'; the 'Updated Guidance' column also excludes the amortization, display only)
CA = "0000773840-24-000066"
src("HN132", CA, "Honeywell 8-K (Items 2.02, 7.01): the Global Access Solutions acquisition completed and the 2024 outlook updated "
    "(exhibit 99)", "the FY2024 guide after the acquisition, on the earlier basis and on the amended one")
pca = path(CA, "EX-99*.rows.txt")
_hdr = quote(pca, "Previous Guidance | Impact of Acquisition | Guidance After the Acquisition | Impact of Non-GAAP Reporting Change | "
                  "UpdatedGuidance")
_sl = quote(pca, "Sales | $38.1B - $38.9B | ~$0.4B | $38.5B - $39.3B | — | $38.5B - $39.3B")
_sm = quote(pca, "Segment Margin2 | 23.0% - 23.3% | (0.2)% | 22.8% - 23.1% | 1.0% | 23.8% - 24.1%")
_ep = quote(pca, "Adjusted Earnings Per Share2,3 | $9.80 - $10.10 | ($0.15) | $9.65 - $9.95 | $0.50 | $10.15 - $10.45")
_rc = quote(pca, "Adjusted earnings per share of common stock - diluted (before impact of non-GAAP reporting change) | 2.23 | $2.21 - $2.31 "
                 "| 9.16 | $9.65 - $9.95")
GD.append({"fy": 2024, "published": f["sources"]["HN132"]["published"], "source": "HN132", "doc": "8-K of 2024-06-03",
           "quote": _ep, "eps_guide": [9.65, 9.95],
           "eps_guide_note": ("the company's range on its earlier basis after the acquisition, the column 'Guidance After the Acquisition' "
                              f"('{_hdr}'; '{_rc}'): pension MTM and the listed one-offs out; the updated $10.15-10.45 also excludes "
                              "the amortization of acquired intangibles, which recurs, display only"),
           "rev_guide_usd_b": [38.5, 39.3], "seg_margin_guide": [22.8, 23.1],
           "note": f"sales: '{_sl}'; segment margin: '{_sm}' (the earlier basis, 22.8-23.1%; 23.8-24.1% on the amended one, display only)"})
table_guide("HN120", "Q2 2024 release", 2024, "gaap", step=True)
table_guide("HN121", "Q3 2024 release", 2024, "gaap", step=True)
table_guide("HN122", "Q4 2024 release", 2025, "gaap", step=True)
table_guide("HN123", "Q1 2025 release", 2025, "gaap", step=True)
table_guide("HN124", "Q2 2025 release", 2025, "gaap", step=True)
table_guide("HN125", "Q3 2025 release", 2025, "gaap", step=True)
table_guide("HN126", "Q4 2025 release", 2026, "gaap", step=True)
table_guide("HN127", "Q1 2026 release", 2026, "gaap", step=True)
table_guide("HN128", "Q2 2026 release", 2026, "gaap", step=True)
table_guide("HN129", "Q3 2026 release", 2026, "gaap", step=True)
# the Q2 and Q3 2026 guides are Honeywell Technologies' (Aerospace out), per share after the reverse split, and their GAAP range
# carries the gain on the deconsolidation of Quantinuum (no range without it is published; the LMT rule: as published)
GDQ = quote(RL["Q2 2026"], "Earnings per share (EPS) of $17.83, which reflects the impact of a one-time gain on deconsolidation of "
                           "Quantinuum, and adjusted EPS1 of $4.52")
for g in GD:
    if g["source"] in ("HN128", "HN129"):
        g["eps_guide_note"] += (f"; Honeywell Technologies' range, after the Aerospace spin-off and per share after the 1-for-2 reverse "
                                f"split, with the one-time gain on the deconsolidation of Quantinuum in ('{GDQ}'): as published")
    if g["source"] == "HN126":
        g["eps_guide_note"] += "; from continuing operations, the Advanced Materials business out"
GX = [(g["fy"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide"), g.get("seg_margin_step_bp")) for g in GD]
for x in GX:
    print(x)

# ── distributions: the Solstice Advanced Materials spin-off (2025-10-30) and the Honeywell Aerospace spin-off with the 1-for-2
# reverse split (2026-06-29) ──
DS = []
SO = "0000773840-25-000090"
src("HN133", SO, "Honeywell 8-K (Items 7.01, 8.01): record date and timing of the Solstice Advanced Materials spin-off (exhibit 99.1)",
    "the distribution of Solstice shares to Honeywell shareowners, one for every four, effective 2025-10-30")
pso = path(SO, "EX-99.1*.rows.txt")
s1 = quote(pso, "To execute the spin-off, Honeywell will distribute all of the issued and outstanding shares of Solstice common stock pro "
                "rata to Honeywell shareowners of record on the Record Date.")
s2 = quote(pso, "Distribution expected to occur on October 30, 2025, with shareowners of record expected to receive one share of "
                "Solstice common stock for every four shares of Honeywell common stock owned")
assert YAHOO["2025-10-30"] == (1061, 1000)
src("HN134", "0000773840-25-000109", "Honeywell 8-K (Item 8.01): the Solstice Advanced Materials spin-off completed (exhibit 99.1)",
    "the spin-off completed, effective 12:01 a.m. on 2025-10-30; Solstice trading regular-way from 2025-10-30")
s3 = quote(path("0000773840-25-000109", "EX-99.1*.rows.txt"),
           "Shares of Solstice common stock will begin trading “regular way” on the Nasdaq Stock Market under the ticker symbol “SOLS,” "
           "effective at the market opening today.")
DS.append({"effective": "2025-10-30", "yahoo_factor": 1.061, "yahoo_ratio": [1061, 1000], "published": "2025-10-30", "source": "HN134",
           "kind": "spin-off", "name": "Solstice Advanced Materials",
           "note": (f"the spin-off of Solstice Advanced Materials: '{s1}' '{s2}' (HN133) '{s3}' (HN134); Yahoo books it as a 1061:1000 "
                    "split on 2025-10-30, the first day the stock traded without it; it is not a split, so from that date its factor is "
                    "undone for the days before it and prices stay as traded (the AdvanSix, Garrett and Resideo 'distributions' rule; "
                    "the window's earlier days with the spun business); per-share facts are not restated, and the history keeps the "
                    "business as each filing publishes it (in the results through the spin-off; no filing by this date presents it "
                    "as discontinued operations)")})
AE = "0000773840-26-000084"
src("HN135", AE, "Honeywell 8-K (Items 1.01, 2.01, 2.02, 3.03, 5.03, 7.01): the Honeywell Aerospace spin-off and the 1-for-2 reverse "
    "stock split completed", "the distribution of Honeywell Aerospace shares, one for every two Honeywell shares, effective 12:01 a.m. on "
    "2026-06-29, and the 1-for-2 reverse stock split effective 12:02 a.m. the same day; Aerospace in discontinued operations")
pae = path(AE, "8-K__*.rows.txt")
a1 = quote(pae, "Effective as of 12:01 a.m., New York City time, on June 29, 2026, the Company completed the Spin-Off through a pro rata "
                "distribution (the “Distribution”) of all of the issued and outstanding shares of common stock of Honeywell Aerospace")
a2 = quote(pae, "on the basis of one share of Aerospace Common Stock for every two shares of Company Common Stock held by such Company "
                "shareowners as of the close of business on June 15, 2026, which is the record date for the Distribution.")
a3 = quote(pae, "At 12:02 a.m., New York City time, on June 29, 2026, the previously announced reverse stock split of Company Common Stock "
                "became effective.")
a4 = quote(pae, "every two shares of Company Common Stock issued and outstanding or held by Honeywell as treasury shares were "
                "automatically combined into one share of Company Common Stock")
a5 = quote(pae, "The Company Common Stock will be trading on a split-adjusted basis on Nasdaq at the commencement of trading on June 29, "
                "2026 under the Company’s existing trading symbol “HON”.")
a6 = quote(pae, "The supplemental unaudited historical business segment information contained in Exhibit 99.2 does not represent a "
                "restatement or reissuance of previously issued financial statements and does not revise or update the Company’s "
                "previously reported consolidated results.")
pdec = path("0000773840-26-000072", "EX-99.1*.rows.txt")
src("HN136", "0000773840-26-000072", "Honeywell 8-K (Items 7.01, 8.01): record date and timing of the Honeywell Aerospace spin-off and the "
    "reverse stock split (exhibit 99.1)", "one Honeywell Aerospace share for every two Honeywell shares and a 1-for-2 reverse split, "
    "expected on 2026-06-29")
a0 = quote(pdec, "Honeywell reverse stock split expected to occur on June 29, 2026")
assert YAHOO["2026-06-29"] == (1907, 2000)
DS.append({"effective": "2026-06-29", "yahoo_factor": 0.9535, "yahoo_ratio": [1907, 2000], "split_ratio": 0.5, "published": "2026-06-29",
           "source": "HN135", "kind": "spin-off", "name": "Honeywell Aerospace",
           "note": (f"the spin-off of Honeywell Aerospace: '{a1}' '{a2}' (HN135); Yahoo books it together with the 1-for-2 reverse split "
                    f"('{a3}' '{a0}', HN136) as one 1907:2000 split on 2026-06-29, which is the reverse split (2000:1000 the other way, "
                    "x0.5) times the distribution (x1.907); the reverse split is a split ('splits', every per-share fact published "
                    "before it doubled), the distribution is not, so from that date the distribution's x1.907 is undone for the days "
                    "before it and each earlier price is the price as traded, doubled for the reverse split (the AdvanSix, Garrett, "
                    "Resideo and Solstice 'distributions' rule; the window's earlier days with the spun business); the history keeps "
                    f"Aerospace until a filing restates it ('{a6}'; the pro forma statements of exhibit 99.3 unused)")})
SPLIT = {"effective": "2026-06-29", "ratio": 0.5, "published": "2026-06-29", "source": "HN135",
         "note": (f"the 1-for-2 reverse stock split: '{a3}' '{a4}' '{a5}' (HN135): every per-share figure published before 2026-06-29 is "
                  "doubled and every share count halved from that date (the shared on_basis rule, a ratio of 0.5)")}

# ── dividends: each 10-K's sentence on the fourth-quarter increase (the vintages, above), the Q1 10-Qs agreeing, and the Q3 2026 10-Q's
# rate after the Aerospace spin-off and the reverse split ──
for acc, qv in (("0000773840-22-000037", 0.98), ("0000773840-23-000038", 1.03), ("0000773840-24-000051", 1.08),
                ("0000773840-25-000037", 1.13), ("0000773840-26-000057", 1.19)):
    assert row(path(acc, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock", RST, lead=True)[0][0] == qv, acc
DV = []
Q3 = "0000773840-26-000143"
day, when = pub(Q3)
f["sources"]["HN137"] = {"published": day, "filed": when, "title": "Honeywell Q3 2026 10-Q",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{Q3.replace('-', '')}/{Q3}.txt",
                         "supports": "the quarterly dividend rate after the Aerospace spin-off and the reverse split, $0.70 a share"}
v_, t_ = row(path(Q3, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock1?", RST, lead=True)
assert v_[:2] == [0.70, 2.26], v_
DV.append({"published": day, "quarterly": 0.70, "source": "HN137",
           "note": f"$0.70 a quarter, $2.80 a year: '{t_}' (the Q3 2026 10-Q's statement of operations, {day}, the first filing that states it; "
                   "per share after the reverse split, the year-ago $2.26 being $1.13 doubled)"})
# the Q2 2026 10-Q states the second quarter's $2.38, the $1.19 doubled for the reverse split (asserted; no new rate)
assert row(path("0000773840-26-000124", "10-Q__*.rows.txt"), r"Cash dividends per share of common stock1?", RST, lead=True)[0][0] == 2.38

# ── assemble: the 2008-2021 facts unchanged, the new ones appended ──
for k in ("prints", "guides", "dividends", "history_vintages", "distributions"):
    assert all(x["published"] <= "2021-12-31" for x in old[k])
assert old["splits"] == [] and old["events"] == [] and old["company_names"] == []
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + GD
f["dividends"] = old["dividends"] + DV
f["distributions"] = old["distributions"] + DS
f["splits"] = [SPLIT]
f["_doc"] = old["_doc"].replace("gen_hon_1417.py (2014-2017) and gen_hon_1821.py (2018-2021)",
                                "gen_hon_1417.py (2014-2017), gen_hon_1821.py (2018-2021) and gen_hon_2226.py (2022-2026)")
assert "gen_hon_2226.py" in f["_doc"]
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
for k in old:
    if k not in ("sources", "prints", "guides", "dividends", "history_vintages", "_doc", "distributions", "splits"):
        assert f[k] == old[k], k
for k, s in old["sources"].items():
    assert f["sources"][k] == s, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "HON.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hon_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(GD)} guides, +{len(DV)} dividends, +{len(DS)} distributions, +1 split; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-40:], p["sales_pct"], p["aero_pct"], p["acs_pct"], p["segm_bp"], p["ptm_bp"],
          p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["kind"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"],
          v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["groups"])
for g in GD:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide"), g.get("seg_margin_step_bp"))
