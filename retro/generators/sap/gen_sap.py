#!/usr/bin/env python3
"""
Generate retro/facts/SAP.json (SAP AG, Xetra: SAP; SEC CIK 1000184) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/sap/gen_sap.py DIR [--check]        (--urls prints the documents)

DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1000184 DIR
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 1998-06-01 --to 2006-10-01 --forms 20-F
    python3 retro/tools/edgar.py fetch 1000184 DIR --from 2006-10-02 --to 2010-04-01 --forms 6-K 6-K/A 20-F
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own filing, and
DIR/checklist_sap.json is written for retro/tools/verbatim.py. A release's date is its own dateline (never a later 6-K); a 20-F counts from
EDGAR's acceptance time converted to German time (after the 17:30 close, the next trading day). --check compares the output with the
committed fact sheet. Later ranges append to this sheet, so keep it byte-stable.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SAP.json")
BERLIN = ZoneInfo("Europe/Berlin")
# id: (accession, form, title, main document, exhibit read: "" the form itself)
DOCS = {
    "SA1": ("0000950123-01-002748", "20-F", "SAP FY2000 20-F", "y99519e20-f.txt", ""),
    "SA2": ("0000893220-02-000372", "20-F", "SAP FY2001 20-F", "w58561e20-f.txt", ""),
    "SA3": ("0001156973-03-000399", "20-F", "SAP FY2002 20-F", "f00507e20vf.htm", ""),
    "SA4": ("0001156973-04-000314", "20-F", "SAP FY2003 20-F", "f00725e20vf.htm", ""),
    "SA5": ("0001156973-05-000351", "20-F", "SAP FY2004 20-F", "f00929e20vf.htm", ""),
    "SA6": ("0001326932-06-000103", "20-F", "SAP FY2005 20-F", "f01197e20vf.htm", ""),
    "SA7": ("0001326932-07-000138", "20-F", "SAP FY2006 20-F", "f01557e20vf.htm", ""),
    "SA8": ("0001326932-08-000133", "20-F", "SAP FY2007 20-F", "f01936e20vf.htm", ""),
    "SA9": ("0001326932-09-000072", "20-F", "SAP FY2008 20-F", "f03049e20vf.htm", ""),
    "SA10": ("0001326932-07-000315", "6-K", "SAP Q2 2007 results release", "f01721exhibit99w1.htm", "EX-99.1"),
    "SA11": ("0001326932-07-000443", "6-K", "SAP Q3 2007 results release", "f01818exv99w1.htm", "EX-99.1"),
    "SA12": ("0001326932-08-000016", "6-K", "SAP release on its preliminary 2007 results", "f01883exhibit99w1.htm", "EX-99.1"),
    "SA13": ("0001326932-08-000028", "6-K", "SAP Q4 2007 results release", "f01894e6vk.htm", ""),
    "SA14": ("0001326932-08-000177", "6-K", "SAP Q1 2008 results release", "f01991exv99w1.htm", "EX-99.1"),
    "SA15": ("0001326932-08-000256", "6-K", "SAP Q2 2008 results release", "f02045exv99w1.htm", "EX-99.1"),
    "SA16": ("0001326932-08-000284", "6-K", "SAP release on its preliminary third quarter 2008 revenue", "f02070exv99w1.htm", "EX-99.1"),
    "SA17": ("0001326932-08-000297", "6-K", "SAP Q3 2008 results release", "f02083exv99w2.htm", "EX-99.2"),
    "SA18": ("0001326932-09-000023", "6-K", "SAP Q4 2008 results release", "f03028exv99w1.htm", "EX-99.1"),
    "SA19": ("0001326932-09-000100", "6-K", "SAP Q1 2009 results release", "f03080exv99w1.htm", "EX-99.1"),
    "SA20": ("0000950123-09-027568", "6-K", "SAP Q2 2009 results release", "f03140exv99w1.htm", "EX-99.1"),
    "SA21": ("0000950123-09-054129", "6-K", "SAP Q3 2009 results release", "f03183exv99w1.htm", "EX-99.1"),
    "SA22": ("0001326932-06-000397", "6-K", "SAP announcement of its bonus shares", "f01501e6vk.htm", ""),
}
url = lambda sid: f"https://www.sec.gov/Archives/edgar/data/1000184/{DOCS[sid][0].replace('-', '')}/{DOCS[sid][3]}"
if "--urls" in sys.argv:
    for sid in DOCS:
        print(f"{sid:<5} {url(sid)}")
    sys.exit()
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAP.DE")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
CLOSE = {_day(t): c for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
DAYS = sorted(CLOSE)
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def accepted(acc):
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(BERLIN)


def dated(acc):
    """(published, filed text) by the acceptance time in Germany. EDGAR gives only the day for the oldest filings (midnight in New York)."""
    if re.search(r"T0[45]:00:00\.000Z$", ALLROWS[acc][1]):
        return ALLROWS[acc][0], f"filed {ALLROWS[acc][0]} (EDGAR gives no hour)"
    t = accepted(acc)
    day, hm, txt = t.date().isoformat(), t.strftime("%H:%M"), t.strftime("%Y-%m-%d %H:%M")
    if hm >= "17:30":
        return next(d for d in DAYS if d > day), f"accepted {txt} German time, after the close"
    return day, f"accepted {txt} German time, {'before the open' if hm < '09:00' else 'during the session'}"


norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def path(sid):
    acc, form, _, doc, ex = DOCS[sid]
    stem = f"{ex or form}__{doc.rsplit('.', 1)[0]}"
    ps = [p for p in (os.path.join(D, "other", acc, stem + e) for e in (".rows.txt", ".txt")) if os.path.exists(p)]
    if doc.endswith(".txt"):                                          # the two oldest reports are plain text: the original keeps its columns
        ps = [p for p in ps if not p.endswith(".rows.txt")]
    assert ps, (sid, stem)
    return ps[0]


def text(sid):
    if sid not in _TXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            _TXT[sid] = fh.read()
    return _TXT[sid]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the document; record it for verbatim.py."""
    assert norm(s) in norm(text(sid)), (sid, s[:200])
    if s not in CHECKLIST.setdefault(path(sid), []):
        CHECKLIST[path(sid)].append(s)
    return s


def num(tok):
    t = tok.strip().replace("€", "").replace(",", "").replace("−", "-").strip()
    if t in ("—", "-", "–"):
        return 0.0
    return -float(t.strip("()-+")) if t.startswith(("(", "-")) else float(t.strip("()-+"))


def cells(r):
    """The numeric cells of a converted row after its label ('(1 | )%' rejoined; note references '(5)' left out)."""
    r = re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\(\d\d?\)", c):
            continue
        if re.fullmatch(r"€?\s*[(+\-−]?[\d,]+(\.\d+)?\)?%?(pp)?|—|-", c):
            out.append(num(c.replace("%", "").replace("pp", "")))
    return out


def row(sid, regex, nth=0, lo=0, hi=None):
    """(cells, line index) of the nth row with figures whose label matches regex between lines lo and hi."""
    lines = text(sid).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip()) and cells(l)]
    assert len(hits) > nth, (sid, regex, nth, len(hits))
    i, l = hits[nth]
    quote(sid, l)
    return cells(l), i


def dotted(sid, label, lo):
    """The figures of a plain-text row ('Label.....  1  2  3'), without its note reference."""
    lines = text(sid).split("\n")
    l = next(x for x in lines[lo:lo + 60] if re.match(rf"\s*{label}\.*\s", x))
    quote(sid, l)
    return [num(t) for t in re.findall(r"(?<=\s)\(?[\d,]+(?:\.\d+)?\)?(?=\s|$)", l) if not re.fullmatch(r"\(\d\d?\)", t)]


def line_index(sid, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(sid).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (sid, regex, nth)
    return hits[nth]


def sentence(sid, regex):
    m = re.search(regex, norm(text(sid)))
    assert m, (sid, regex)
    quote(sid, m.group(0))
    return m


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
yy = lambda y: f"{int(y) % 100:02d}"

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs: selected data (EPS, revenue, diluted shares), income statements
# ══════════════════════════════════════════════════════════════════
FY = {"SA1": 2000, "SA2": 2001, "SA3": 2002, "SA4": 2003, "SA5": 2004, "SA6": 2005, "SA7": 2006, "SA8": 2007, "SA9": 2008}
BONUS = 4          # the shares issued on 2006-12-15 (three for each one held): figures per share printed before it are divided by four
for sid, (acc, form, title, doc, _) in DOCS.items():
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url(sid), "supports": ""}
SEL = {}                                                               # {sid: {eps, sales, shares}: {year: value}}, on today's share count of its own date
for sid, fy in FY.items():
    if sid == "SA1":
        continue
    years = [str(fy - i) for i in range(5)]
    conv = BONUS if fy < 2006 else 1
    if sid == "SA2":                                                   # 1997 comes from this report only
        lo = line_index(sid, r"^INCOME STATEMENT DATA:")
        s, e, w = (dotted(sid, x, lo) for x in ("Total revenue", r"Diluted\(3\)", "  Diluted"))
        s, e, w = s[-5:], e[-5:], w[-5:]
    else:
        lo = line_index(sid, r"^Income Statement Data")
        s = row(sid, "Total revenue", 0, lo, lo + 40)[0][-5:]
        i_c = [i for i, l in enumerate(text(sid).split("\n")[lo:lo + 30], lo) if re.match(r"Earnings per share based on [Ii]ncome from continuing operations", l)]
        e = row(sid, "Diluted", 0, i_c[0] if i_c else lo, lo + 40)[0][-5:]
        w = row(sid, "Diluted", 0, line_index(sid, r"^Weighted.average number of shares outstanding", lo=lo), lo + 40)[0][-5:]
    k = 1e6 if fy <= 2006 else 1e3                                     # EUR thousands to FY2006, EUR millions after
    n = 1e3 if fy <= 2006 else 1
    assert len(s) == len(e) == len(w) == 5 and all(0.2 < x < 6 for x in e) and all(300 < x / n < 1300 for x in w), (sid, s, e, w)
    SEL[sid] = {"sales": {y: v / k for y, v in zip(years, s)}, "eps_printed": dict(zip(years, e)), "conv": conv, "continuing": bool(sid in ("SA8", "SA9")),
                "eps": {y: v / conv for y, v in zip(years, e)}, "shares": {y: v / n * conv for y, v in zip(years, w)}}
assert SEL["SA2"]["eps_printed"] == {"2001": 1.85, "2000": 1.95, "1999": 1.90, "1998": 1.67, "1997": 1.41}, SEL["SA2"]["eps_printed"]


def stmt(sid):
    """{year: {software, support, services, sales, op, pretax, tax}} of the consolidated income statement (three years, EUR millions)"""
    y0, out = FY[sid], {}
    if sid in ("SA1", "SA2"):
        lo = next(i for i, l in enumerate(text(sid).split("\n")) if re.match(r"\s*Software revenue\.{5}", l) and len(re.findall(r"\d,\d{3},\d{3}", l)) == 4)
        lab = {"software": "Software revenue", "support": "Maintenance revenue", "services": "Service revenue", "sales": "Total revenue", "op": "Operating income"}
        v = {k: [x / 1000 for x in dotted(sid, l, lo)[-3:]] for k, l in lab.items()}
        return {str(y0 - k): {n: v[n][k] for n in v} for k in range(3)}
    lines = text(sid).split("\n")
    lo = next(i for i, l in enumerate(lines) if l.startswith("Software revenue |") and len(cells(l)) == 4 and any(x.startswith("Total operating expense") for x in lines[i:i + 24]))
    lab = {"software": "Software revenue", "support": "(Maintenance|Support) revenue", "services": r"Service revenue|Professional services and other service revenue",
           "sales": "Total revenue", "op": "Operating income", "pretax": r"Income (from continuing operations )?before income taxes.*", "tax": "Income taxes"}
    d = 1000 if y0 <= 2006 else 1
    v = {k: [x / d for x in row(sid, l, 0, lo, lo + 30)[0][-3:]] for k, l in lab.items()}
    return {str(y0 - k): {n: v[n][k] for n in v} for k in range(3)}


ST = {s: stmt(s) for s in FY}
RANK = list(FY)[1:]


def history(fy):
    """EPS, revenue and diluted shares of the ten fiscal years to fy, each from the latest 20-F public with the FY20xx one that prints it."""
    last = [s for s in RANK if FY[s] <= fy]
    eps, printed, src, sales, shs = {}, {}, {}, {}, {}
    for y in map(str, range(fy - 9, fy + 1)):
        s = next(x for x in reversed(last) if y in SEL[x]["eps"])
        g = SEL[s]
        eps[y], printed[y], src[y], sales[y], shs[y] = round(g["eps"][y], 4), g["eps_printed"][y], s, round(g["sales"][y], 3), round(g["shares"][y], 3)
    return eps, printed, src, sales, shs


# ── rule T: annual changes, each from the last 20-F public on 2008-01-04 that prints both years ──
PAIR = {1999: "SA1", 2000: "SA2", 2001: "SA3", 2002: "SA4", 2003: "SA5", 2004: "SA6", 2005: "SA7", 2006: "SA7"}
assert all(str(y) in ST[s] and str(y - 1) in ST[s] for y, s in PAIR.items())


def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


two = lambda y, k: [round(ST[PAIR[y]][str(y - 1)][k], 3), round(ST[PAIR[y]][str(y)][k], 3)]
RULE_T = {}
for k in ("software", "support", "sales", "services", "op_margin"):
    unit = 10 if k == "op_margin" else 1
    raw = {str(y): ({"sales_m": two(y, "sales"), "profit_m": two(y, "op")} if unit == 10 else {k + "_m": two(y, k)}) for y in PAIR}
    vals = {y: (round((r["profit_m"][1] / r["sales_m"][1] - r["profit_m"][0] / r["sales_m"][0]) * 10000, 1) if unit == 10
                else round((r[k + "_m"][1] / r[k + "_m"][0] - 1) * 100, 2)) for y, r in raw.items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": {y: {**r, "source": PAIR[int(y)]} for y, r in raw.items()},
                 "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2006, FY2007 and FY2008 20-Fs)
# ══════════════════════════════════════════════════════════════════
imp = sentence("SA3", r"For the years ended December 31, 2002 and 2001, we recognized impairment charges pertaining to these investments of € 428\.8 million \(of which "
                      r"€ 297\.6 million was for our investment in Commerce One\) and € 83\.1 million, respectively")
sentence("SA3", r"Excluding expenses for the TopTier acquisition and the impact of the Commerce One interest on financial income, basic earnings per share were € 2\.53 in 2001 "
                r"compared to € 2\.02 in 2000")
sentence("SA13", r"positively impacted by a non-recurring extraordinary tax benefit of approximately €85 million")
assert 428.8 < 508.614
ONE_OFF = {
    "2001": "impairment charges of €83.1M on investments against net income of €581.1M: kept. The report's own €2.53 a share (before the bonus shares) also leaves out the yearly "
            "charges of the TopTier acquisition and the share in Commerce One's losses, so it does not exclude only one-offs",
    "2002": "impairment charges of €428.8M on investments (€297.6M on Commerce One) against net income of €508.6M: kept, a near case (reported income is 54% of the income without "
            "them; the line is 50%); no report prints an EPS without them",
    "2006": "a tax benefit of about €85M against €1,881M: kept"}
G = {"SA7": [("Software", "Software revenue"), ("Maintenance", "Maintenance revenue"), ("Consulting", "Consulting revenue"), ("Training", "Training revenue")],
     "SA8": [("Software", "Software revenue"), ("Support", "Support revenue"), ("Consulting", "Consulting revenue"), ("Training", "Training revenue")]}
G["SA9"] = G["SA8"]
CORE = {"SA7": "Our core business is developing and licensing business software solutions.", "SA8": "Our core business is developing and licensing business software solutions.",
        "SA9": "Our core business is selling licenses for software solutions and related support services."}
DIVQ = {"SA7": r"propose a distribution in 2007 of €(0\.46) per share as a dividend"}


def vintage(sid):
    fy = FY[sid]
    eps, printed, src, sales, shs = history(fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    lines = text(sid).split("\n")
    lo = next(i for i, l in enumerate(lines) if l.startswith("Software revenue |") and len(cells(l)) == 4 and any(x.startswith("Total operating expense") for x in lines[i:i + 24]))
    d = 1e6 if fy <= 2006 else 1e3
    groups = [[n, round(v[1] / d, 3), pct(v[1], v[2])] for n, lab in G[sid] for v in [row(sid, lab, 0, lo, lo + 20)[0]]]
    rest = [st["sales"] / 1000 - sum(x[1] for x in groups), st0["sales"] / 1000 - sum(row(sid, lab, 0, lo, lo + 20)[0][2] / d for _, lab in G[sid])]
    groups.append(["Other", round(rest[0], 3), pct(*rest)])
    m = 1000 if fy <= 2006 else 1
    i_cf = line_index(sid, r"^Net cash provided by operating activities( from continuing operations)? \| (\(\d+\) \| )?[\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
    cfo = row(sid, r"Net cash provided by operating activities( from continuing operations)?", 0, i_cf)[0][1] / m
    capex = row(sid, "Purchase of intangible assets and property, plant, and equipment", 0, i_cf)[0][1] / m
    buy = -row(sid, "Purchase of treasury stock", 0, i_cf)[0][1] / m
    cash = row(sid, "Cash and cash equivalents at the end of the period", 0, i_cf)[0][1] / m
    if sid in DIVQ:
        div = float(sentence(sid, DIVQ[sid]).group(1))
    else:
        div = float(sentence(sid, DIVR[sid]).group(1))
    quote(sid, CORE[sid])
    assert not re.search(r"\bcyclical", text(sid), re.I) and not re.search(r"\boff-?shore", text(sid), re.I), (sid, "read the wording first")
    svc = st["services"] / st["sales"] * 100
    per = lambda a, b: round(b / a * 100, 2)
    conv = sorted(y for y in src if SEL[src[y]]["conv"] == BONUS)
    cont = sorted(y for y in src if SEL[src[y]]["continuing"])
    norm_ = ("U.S. GAAP diluted earnings per share, each year from the latest 20-F that prints it" + (f", from continuing operations for FY{yy(cont[0])}-FY{yy(cont[-1])}" if cont else "")
             + (f"; FY{yy(conv[0])}-FY{yy(conv[-1])} were printed before the bonus shares of December 2006 and are divided by four" if conv else ""))
    return {"published": SOURCES[sid]["published"], "sources": sorted({*src.values(), sid}, key=lambda s: int(s[2:])), "company": "SAP AG", "exchange": "Xetra",
            "listed_symbol": "SAP", "fy_label": f"FY{yy(fy)}", "business_line": "business software, support, consulting and training", "eps_normalized": eps, "eps_sources": src,
            "eps_as_published": printed, "excluded_years": {}, "revenue_eur_b": sales, "revenue_label": "total revenue (U.S. GAAP), as the latest 20-F prints it",
            "shares_m": shs, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": per(st["sales"], st["op"]),
            "prev_fy_op_margin_note": f"FY{yy(fy)} U.S. GAAP operating income €{st['op']:,.0f}M / total revenue €{st['sales']:,.0f}M ({DOCS[sid][2]})",
            "prev_fy_pretax_margin": per(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} income before income taxes €{st['pretax']:,.0f}M / total revenue €{st['sales']:,.0f}M ({DOCS[sid][2]})",
            "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_software_pct": pct(st["software"], st0["software"]),
            "prev_fy_support_pct": pct(st["support"], st0["support"]), "tax_rate": round(-st["tax"] / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income taxes €{-st['tax']:,.0f}M / €{st['pretax']:,.0f}M ({DOCS[sid][2]})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash provided by operating activities €{cfo:,.0f}M less purchases of intangible assets and property, plant and equipment €{-capex:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": f"the FY{yy(fy)} dividend proposed to the annual meeting ({DOCS[sid][2]})",
            "cash_return_text": f"SAP bought back shares for €{buy / 1000:.2f} billion in {fy}", "groups": groups, "groups_basis": f"FY{yy(fy)} revenue by line ({DOCS[sid][2]})",
            "kind": "DURABLE", "why": f"'{CORE[sid]}' (FY{fy} 20-F); the report does not call its business cyclical", "services_share": round(svc, 1), "theme_reads": {},
            "pe_window_start": None, "normalization": norm_}


# the notes to the FY2007 accounts say €0.49; the report's dividend table and the release of 2008-04-02 say €0.50
DIVR = {"SA8": r"2007 \(proposed\) \| (0\.50) \| \(2\)", "SA9": r"propose a dividend distribution in 2009 of €(0\.50) per share"}
VINTAGES = [vintage(s) for s in ("SA7", "SA8", "SA9")]

# ══════════════════════════════════════════════════════════════════
# 3. The prints (quarterly results releases)
# ══════════════════════════════════════════════════════════════════
PR = {"SA10": (2007, 2, "July 19, 2007"), "SA11": (2007, 3, "October 18, 2007"), "SA13": (2007, 4, "January 30, 2008"), "SA14": (2008, 1, "April 30, 2008"),
      "SA15": (2008, 2, "July 29, 2008"), "SA17": (2008, 3, "October 28, 2008"), "SA18": (2008, 4, "January 28, 2009"), "SA19": (2009, 1, "April 29, 2009"),
      "SA20": (2009, 2, "July 29, 2009"), "SA21": (2009, 3, "October 28, 2009")}
iso = lambda s: dt.datetime.strptime(s, "%B %d, %Y").date().isoformat()


def released(sid, date):
    assert re.search(rf"WALLDORF [—–] {date} [—–] SAP AG", norm(text(sid)), re.I), (sid, date)
    quote(sid, date)
    assert 0 <= (accepted(DOCS[sid][0]).date() - dt.date.fromisoformat(iso(date))).days <= 1, (sid, "the 6-K came later")
    SOURCES[sid].update(published=iso(date), filed=f"released {iso(date)}, before the 6-K")
    return iso(date)


HOURS = {"SA10": r"presentation in London today at 1:00 PM \(CET\)", "SA11": r"conference call today at 2:00 pm \(CET\)", "SA13": r"press conference in Frankfurt today at 10:00 AM \(CET\)",
         "SA14": r"conference call today at 3:00 pm \(CEDT\)", "SA15": r"conference call today at 3:00 pm \(CEDT\)", "SA17": r"conference call on Tuesday, October 28th at 3:00 pm \(CET\)",
         "SA18": r"press conference in Frankfurt today at 10:00 AM \(CET\)", "SA19": r"conference call today at 3:00 PM \(CET\)", "SA20": r"conference call today at 3:00 PM \(CET\)",
         "SA21": r"conference call today at 3:00 PM \(CET\)"}
PRINTS = []
for sid, (fy, q, date) in PR.items():
    d = released(sid, date)
    hour = sentence(sid, HOURS[sid]).group(0)
    lines = text(sid).split("\n")
    # the quarter's U.S. GAAP income statement: the first software line followed by the operating expenses
    lo = next(i for i, l in enumerate(lines) if l.startswith("Software revenue |") and any(x.startswith("Total operating expenses |") for x in lines[i:i + 20]))
    wide = len(cells(lines[lo])) > 8                                   # two releases put the non-GAAP columns beside it
    get = lambda lab, j=0, n=0: row(sid, lab, n, lo, lo + 40)[0]
    pair = lambda lab: [get(lab)[0], get(lab)[5 if wide else 1]]
    raw = {"software_m": pair("Software revenue"), "support_m": pair("Support revenue"), "ssrs_m": pair(r"Software and software.related service revenue"),
           "services_m": pair("Professional services and other service revenue"), "sales_m": pair("Total revenue"), "op_m": pair("Operating income")}
    p = next(cells(l) for l in lines[lo:lo + 30] if re.match(r"(Income (from continuing operations )?before income taxes( and minority interests)?|Basic earnings per share \(in €\)) \|", l))
    raw["pretax_m"] = [p[0], p[3 if wide else 1]]
    e_lab = [r"EPS from continuing operations [–—] diluted in €", r"Earnings per share — basic in € from continuing operations", r"Earnings per share — basic in €", r"Basic earnings per share \(in €\)"]
    for n, lab in enumerate(e_lab):
        hit = [l for l in lines[lo:lo + 45] if re.fullmatch(lab, l.split("|")[0].strip()) and abs(cells(l)[0]) < 5]
        if hit:
            break
    quote(sid, hit[0])
    ev = cells(hit[0])
    eps = [ev[0], ev[2 if wide else 1]]
    ebasis = ["diluted, continuing operations", "basic, continuing operations", "basic, net income", "basic, net income"][n]
    sh = next(cells(l) for l in lines[lo:lo + 45] if l.startswith("Weighted average number of shares"))[0]
    sh = sh / 1000 if sh > 10000 else sh
    # software and software-related service revenue at constant currencies, as the release prints it
    if sid == "SA10":
        cc = cells(next(l for l in lines[lo + 100:] if re.match(r"Software and software related service revenue \| 16 \| 19 \|", l)))[1]
    elif sid in ("SA11", "SA13"):
        cc = get(r"Software and software related service revenue")[3]
    else:
        l = next(x for x in lines if re.match(r"Software and software- ?related service revenues \|", x) and cells(x)[:2] == raw["ssrs_m"])
        quote(sid, l)
        v = cells(l)
        assert v[:2] == raw["ssrs_m"] and len(v) == 7, (sid, v, raw["ssrs_m"])
        cc = v[6]
    g = lambda k: pct(*raw[k])
    om = [raw["op_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    pm = [raw["pretax_m"][k] / raw["sales_m"][k] * 100 for k in (0, 1)]
    k = row(sid, r"Operating margin( from continuing operations| in %)?", 0, lo, lo + 45)[0][0] if sid != "SA10" else round(om[0], 1)
    assert abs(k - om[0]) < 0.12, (sid, k, om)
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    basis_cc = "non-GAAP, " if fy >= 2008 else ""
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}", "release_time": f"hour of the release not stated; {hour}",
          "raw": raw, "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": g("sales_m"), "software_pct": g("software_m"), "support_pct": g("support_m"),
          "services_pct": g("services_m"), "ssrs_pct": g("ssrs_m"), "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "pretax_margin": round(pm[0], 2),
          "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": ebasis, "shares_m": sh,
          "shares_basis": f"weighted average of the quarter, treasury stock excluded ({DOCS[sid][2]})", "ssrs_cc_pct": cc,
          "ssrs_note": f"software and software-related service revenue {cc:+g}% ({basis_cc}at constant currencies), as the release prints it ({g('ssrs_m'):+.1f}% as reported)",
          "factors_note": f"software €{raw['software_m'][0]:,.0f}M against €{raw['software_m'][1]:,.0f}M, support €{raw['support_m'][0]:,.0f}M against €{raw['support_m'][1]:,.0f}M, "
                          f"professional services €{raw['services_m'][0]:,.0f}M against €{raw['services_m'][1]:,.0f}M",
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)"}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        y2 = next(i for i, l in enumerate(lines) if i > lo + 20 and l.startswith("Software revenue |") and any(x.startswith("Total operating expenses |") for x in lines[i:i + 20]))
        yr = lambda lab: row(sid, lab, 0, y2, y2 + 40)[0][:2]
        ys, yo, yp, yt, yw = yr("Total revenue"), yr("Operating income"), yr("Income from continuing operations before income taxes"), yr("Income taxes"), yr("Software revenue")
        yu = yr("Support revenue")
        ye = yr([r"Earnings per share — basic in € from continuing operations", r"EPS from continuing operations — diluted in €"][fy - 2007])
        kind = ["basic", "diluted"][fy - 2007]
        yn = yr(r"Weighted average number of shares.*")[0]
        yn = yn / 1000 if yn > 10000 else yn
        t = DOCS[sid][2]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": None,
                           "normalization_note": f"FY{yy(fy)} €{ye[0]:.2f} {kind}, from continuing operations, as the release prints it",
                           "revenue_eur_b": round(ys[0] / 1000, 3), "shares_m": round(yn, 3), "op_margin": round(yo[0] / ys[0] * 100, 2),
                           "op_margin_note": f"FY{yy(fy)} U.S. GAAP operating income €{yo[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} income from continuing operations before income taxes €{yp[0]:,.0f}M / total revenue €{ys[0]:,.0f}M ({t})",
                           "sales_growth": pct(*ys), "software_pct": pct(*yw), "support_pct": pct(*yu), "tax_rate": round(-yt[0] / yp[0], 4),
                           "tax_note": f"FY{yy(fy)} income taxes €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M"}
    PRINTS.append(pr)

# ══════════════════════════════════════════════════════════════════
# 4. The outlooks for the year: software and software-related service revenue at constant currencies, and the operating margin
# ══════════════════════════════════════════════════════════════════
released("SA12", "January 14, 2008")
released("SA16", "October 6, 2008")
RNG = r"(\d+(?:\.\d+)?)%? ?(?:to|–|—|-) ?(\d+(?:\.\d+)?)%"
GUIDES = []


def guide(fy, sid, words, growth=None, margin=None, base=None, item=0.0, note=None):
    """words: the sentence the models print; growth and margin: (regex with the figures, sign); base: the margin the guide is measured against."""
    quote(sid, words)
    name = next((f"Q{x['q']} FY{yy(x['fy'])} release" for x in PRINTS if x["source"] == sid), f"release of {SOURCES[sid]['published']}")
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": name, "words": words}
    if growth:
        m = sentence(sid, growth[0])
        lo, hi = float(m.group(1)), float(m.group(2) if m.lastindex > 1 else m.group(1))
        g["growth"] = sorted([lo * growth[1] + 0.0, hi * growth[2] + 0.0])
        g["growth_quote"] = m.group(0)
    if margin:
        m = sentence(sid, margin)
        g["margin"] = [float(m.group(1)), float(m.group(2) if m.lastindex > 1 else m.group(1))]
        g["margin_quote"] = m.group(0)
        g["margin_base"] = base[0]
        g["margin_base_note"] = base[1]
        if base[2]:
            sentence(sid, base[2])
        g["margin_item_pp"] = item
    if note:
        g["reading"] = note
    GUIDES.append(g)


B06 = (27.3, "the 2006 operating margin the outlook names, U.S. GAAP", r"compared to the 2006 operating margin of 27\.3%")
B07 = (27.3, "the 2007 non-GAAP operating margin the outlook names", r"\(2007 [Nn]on-GAAP operating margin: 27\.3%\)")
B08 = (28.2, "the 2008 non-GAAP operating margin", None)
G07 = rf"increase in a range of {RNG} at constant currencies\d compared to 2006 growth of 12% at constant currencies"
M07 = rf"full-year 2007 operating margin to be in the range of {RNG}"
for sid in ("SA10", "SA11"):
    guide(2007, sid, {"SA10": "The Company expects full-year 2007 software and software related service revenues to increase in a range of 12% — 14% at constant currencies",
                      "SA11": "refined its expectations by indicating that it now expects to reach the upper end of the range"}[sid], (G07, 1, 1), M07, B06,
          note=None if sid == "SA10" else "the 12% to 14% range for software and software-related service revenue at constant currencies stands, as the words give no new figure")
guide(2007, "SA12", "SAP expects its full-year 2007 operating margin to be around 26.5% (2006: 27.3%) which is in the middle of the previously published outlook range",
      (r"Full-year 2007 software and software related service revenues1 are expected to be approximately €7\.44 billion \(2006: €6\.61 billion\), representing an increase of around 13% "
       r"\(around (17)% at constant currencies", 1, 1), r"full-year 2007 operating margin to be around (26\.5)%", (27.3, "the 2006 operating margin the release names, U.S. GAAP", r"\(2006: 27\.3%\)"),
      note="preliminary figures for the year: software and software-related service revenue about +17% at constant currencies")
G08 = rf"to increase in a range of {RNG} at constant currencies\d? \(2007: €7\.428 billion\)"
guide(2008, "SA13", "SAP’s business, excluding the contribution from Business Objects, is expected to contribute 12 – 14 percentage points to this growth.", (G08, 1, 1),
      rf"which excludes a non-recurring deferred support revenue write-down from the acquisition of Business Objects and acquisition related charges, to be in the range of {RNG}", B07,
      note="software and software-related service revenue +24% to +27% at constant currencies, non-GAAP, Business Objects included")
guide(2008, "SA14", "The change is the result of the Company’s decision to reduce accelerated investments around SAP Business By Design by approximately €100 million in 2008.", (G08, 1, 1),
      rf"which excludes a non-recurring deferred support revenue write-down from the acquisition of Business Objects and acquisition-related charges, to be in the range of {RNG}", B07,
      note="software and software-related service revenue +24% to +27% at constant currencies, non-GAAP, Business Objects included")
guide(2008, "SA15", "the Company now expects to reach the upper end of the range", (G08, 1, 1),
      rf"which excludes a non-recurring deferred support revenue write-down from the acquisition of Business Objects and acquisition-related charges, to be in the range of {RNG}", B07,
      note="the +24% to +27% range for software and software-related service revenue at constant currencies and the margin range stand, as the words give no new figure")
guide(2008, "SA16", "total revenues and operating income are not yet available and will be provided along with further details on October 28th, including an update of its 2008 outlook",
      note="preliminary revenue of one quarter: the July outlook for the year stands until its update")
guide(2008, "SA17", "the Company decided to no longer provide a specific outlook for Non-GAAP software and software-related service revenues for the full-year 2008",
      (rf"excluding a non-recurring deferred support revenue write-down from the acquisition of Business Objects, in a range between {RNG} at constant currencies for the full year 2008", 1, 1),
      r"to be around (28)% at constant currencies", (27.3, "the 2007 non-GAAP operating margin", None),
      note="the margin outlook of around 28% rests on software and software-related service revenue growth of 20% to 22% at constant currencies, the only figure for the year")
A09 = r"which exclude a non-recurring deferred support revenue write-down from the acquisition of Business Objects, will be flat to a decline of (1)% at constant currencies"
M09 = rf"acquisition-related charges, to be in the range of {RNG} at constant currencies"
R25 = "restructuring charges of €200 million to €300 million that the outlook puts at approximately 2-3 points of margin"
R20 = "restructuring charges of €200 million that the outlook puts at approximately 2 points of margin"
for sid in ("SA18", "SA19"):
    guide(2009, sid, "will not provide a specific outlook for software and software-related service revenues for the full-year 2009", (A09, 0, -1), M09, B08, 2.5,
          note="the margin outlook rests on software and software-related service revenue between flat and -1% at constant currencies, the only figure for the year; the margin includes " + R25)
    sentence(sid, r"negatively impacts the Non-GAAP operating margin outlook by approximately 2 — 3 percentage points")
guide(2009, "SA20", "The updated 2009 Non-GAAP operating margin outlook is based on the assumption that 2009 Non-GAAP software and software-related service revenues",
      (r"will be in a range of a decline of (4)% — (6)% at constant currencies", -1, -1), M09, B08, 2.0,
      note="the margin outlook rests on software and software-related service revenue between -4% and -6% at constant currencies; the margin includes " + R20)
guide(2009, "SA21", "The 2009 Non-GAAP operating margin outlook is now based on the assumption that 2009 Non-GAAP software and software-related service revenues",
      (r"will decline in a range of (6)% — (8)% at constant currencies", -1, -1), M09, B08, 2.0,
      note="the margin outlook rests on software and software-related service revenue between -6% and -8% at constant currencies; the margin includes " + R20)
for sid in ("SA20", "SA21"):
    sentence(sid, r"negatively impacts? the Non-GAAP operating margin outlook by approximately 2 percentage points")
sentence("SA18", r"The full-year Non-GAAP operating margin was 28\.2% \(2007: 27\.3%\)")

# ══════════════════════════════════════════════════════════════════
# 5. The price basis: the ordinary share's highest and lowest close of each calendar year, and single closes, against the price series
# ══════════════════════════════════════════════════════════════════
b = sentence("SA22", r"As of this date, price determination for the old 316,884,312 no-par value ordinary shares will be effected “ex bonus shares”")
sentence("SA22", r"As of 21 December 2006, the 950,652,936 bonus shares")
sentence("SA1", r"three-for-one stock split")
FIX = {"before": "2000-01-03", "factor": 0.75,
       "note": ("Yahoo's SAP.DE closes before 2000-01-03 are the closes as traded divided by nine (the 3-for-1 split of June 2000 twice); every later close carries the split once and the "
                "bonus shares of December 2006 (divided by twelve to June 2000, by four to 2006-12-20). Times 0.75, the early closes are on the same basis")}
for a_, b_ in zip(DAYS, DAYS[1:]):
    if a_ < FIX["before"] <= b_:
        assert (a_, b_) == ("1999-12-31", "2000-01-03")
cent = lambda v, eps: sum(abs(x * 100 - round(x * 100)) < eps for x in v)
early = [CLOSE[d] * 9 for d in DAYS if "1999-01-04" <= d < FIX["before"]]
assert cent(early, 0.15) == len(early), "the euro closes of 1999, times nine, are whole cents"
marks = [CLOSE[d] * 9 * 1.95583 for d in DAYS if d < "1999-01-01"]
assert all(abs(x * 20 - round(x * 20)) < 0.08 for x in marks), "the closes of 1998, times nine and in marks, are whole steps of five pfennigs"
FIXED = {d: c * (FIX["factor"] if d < FIX["before"] else 1) for d, c in CLOSE.items()}
YEARLY = {}
i3 = line_index("SA3", r"^Annual Highs and Lows")
i8, i9 = line_index("SA8", r"^Annual Highs and Lows"), line_index("SA9", r"^Annual Highs and Lows")
i7_ = line_index("SA7", r"^Annual Highs and Lows")
for y, sid, i0, conv, tol in ((1998, "SA3", i3, 4, 0.07), (1999, "SA3", i3, 4, 0.035), (2000, "SA3", i3, 4, 0.0), (2001, "SA3", i3, 4, 0.006), (2002, "SA7", i7_, 1, 0.01),
                              (2003, "SA8", i8, 1, 0.0), (2004, "SA8", i8, 1, 0.0), (2005, "SA8", i8, 1, 0.0), (2006, "SA8", i8, 1, 0.0), (2007, "SA8", i8, 1, 0.0), (2008, "SA9", i9, 1, 0.0)):
    if y == 2008:                                                      # this row prints decimal commas
        l = next(x for x in text(sid).split("\n")[i0:i0 + 8] if x.startswith("2008 |"))
        quote(sid, l)
        v = [float(x.replace(",", ".")) for x in l.split(" | ")[1:3]]
    else:
        l = next(x for x in text(sid).split("\n")[i0:i0 + 8] if re.match(rf"{y}(\(4\))? \|", x))
        quote(sid, l)
        v = cells(l)[:2]
    c = [x for d, x in FIXED.items() if d[:4] == str(y)]
    for x, z in zip((max(c), min(c)), v):
        assert abs(x - z / conv) <= max(0.0061, tol * z / conv), (y, x, z / conv, "the SAP.DE closes do not follow the ordinary share")
    YEARLY[str(y)] = {"high": round(v[0] / conv, 4), "low": round(v[1] / conv, 4), "printed": v, "tolerance": tol, "source": sid}
assert abs(CLOSE["1999-12-22"] * 9 / 3 - 166.00) < 0.005, "the high of 1999 as printed (166.00 after the 2000 split)"
SINGLE = {}
for sid, conv, rx in (("SA3", 4, r"On (March 7, 2003), the closing sales price per ordinary share on the Frankfurt Stock Exchange was € ([\d.]+)"),
                      ("SA4", 4, r"On (March 9, 2004), the closing sales price per ordinary share on the Frankfurt Stock Exchange was €([\d.]+)"),
                      ("SA7", 1, r"On (March 14, 2007), the closing sales price per ordinary share on the Frankfurt Stock Exchange was €([\d.]+)"),
                      ("SA8", 1, r"On (March 14, 2008), the closing sales price per ordinary share on the Frankfurt Stock Exchange was €([\d.]+)"),
                      ("SA9", 1, r"On (March 9, 2009), the closing sales price per ordinary share on the Frankfurt Stock Exchange was €([\d.]+)")):
    m = sentence(sid, rx)
    d, v = iso(m.group(1)), float(m.group(2))
    if abs(FIXED[d] - v / conv) > 0.006:
        print("note:", d, "printed", v / conv, "series", round(FIXED[d], 4))
        continue
    SINGLE[d] = {"close": round(v / conv, 4), "source": sid}
assert len(SINGLE) >= 3, SINGLE

for sid in SOURCES:
    SOURCES[sid]["supports"] = ("selected financial data, income statement, cash flow statement, share prices" if sid in FY else "income statement of the quarter, outlook"
                                if sid in PR else {"SA12": "preliminary figures for 2007", "SA16": "preliminary revenue of the third quarter of 2008", "SA22": "bonus shares"}[sid])
FACTS = {"_doc_2008_2009": ("SAP AG (Xetra: SAP) 2008-2009, generated by retro/generators/sap/gen_sap.py from the company's 20-F and 6-K filings (retro/README.md, 'SAP'). "
                            "Later ranges append."), "ticker": "SAP", "listed_on": "1998-04-09 (first day of the price series)", "sources": SOURCES, "history_vintages": VINTAGES,
         "prints": PRINTS, "guides": GUIDES, "dividends": [], "events": [], "company_names": [],
         "splits": [{"published": "2000-06-26", "effective": "2000-06-26", "ratio": 3, "source": "SA1", "in_price_series": True, "note": "3-for-1 split; the price series lists it"},
                    {"published": "2006-12-21", "effective": "2006-12-21", "ratio": 4, "source": "SA22", "in_price_series": False,
                     "note": "bonus shares, three for each one held; the price series does not list the event, but its closes from 2000 to 2006 are divided by it"}],
         "distributions": [], "one_off_tests": ONE_OFF, "rule_t": RULE_T, "price_series_fix": FIX, "price_basis": {"yearly_close_high_low": YEARLY, "single_closes": SINGLE}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sap.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} outlooks, {sum(map(len, CHECKLIST.values()))} quoted lines")
