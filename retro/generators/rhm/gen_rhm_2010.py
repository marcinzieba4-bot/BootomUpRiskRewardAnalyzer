#!/usr/bin/env python3
"""
Extend retro/facts/RHM.json (Rheinmetall AG; Xetra: RHM) with 2010-2013, from Rheinmetall's own reports.

    python3 -I retro/generators/rhm/gen_rhm_2010.py DIR [--check]

DIR holds the documents and their text (fetch_rhm.py). gen_rhm.py is run first, in memory, and its 2008-2009 facts must be byte for byte the
committed ones (BASE_SHA); this file only appends to them. Every figure is read from its own labelled row, every rate is computed, every
quotation is asserted in its own document. Writes DIR/checklist_rhm.json for both parts. Later ranges append to this sheet (a
gen_rhm_2014.py): keep it byte-stable.
"""
import contextlib
import hashlib
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "4acd918aa10b46cd3053152caa0b12dc8db78b133bd53967a958125b365b3a99"      # sha256 of the sheet gen_rhm.py writes
g = {"__name__": "gen_rhm", "__file__": os.path.join(HERE, "gen_rhm.py")}
CHECK, argv = "--check" in sys.argv, sys.argv
sys.argv = [g["__file__"], argv[1], "--check"]                       # the base generator, writing nothing
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode()).hexdigest() == BASE_SHA, "the 2008-2009 facts differ from the committed ones"
F = json.loads(g["out"])
quote, said, text, pct, yy, next_day, one, URLS, CLOSES, PUB, FLOW = (g[k] for k in (
    "quote", "said", "text", "pct", "yy", "next_day", "one", "URLS", "CLOSES", "PUB", "FLOW"))

own = "This report was published on {}."
ADD = {     # id: (file, title, day, (file, words that give the day), supports)
    "RM20": ("ar2009", "Rheinmetall Annual Report 2009", "2010-03-23", ("ar2009", own.format("March 23, 2010")),
             "the year 2009, group and sectors; the five-year table 2005-2009 with 2008 restated; the proposed dividend; the 2010 forecast"),
    "RM21": ("q1-2010", "Rheinmetall report on Q1/2010", "2010-05-07", ("q1-2010", "May 7, 2010 Report on Q1 2010"),
             "three months of 2010 and 2009, group and sectors; the 2010 forecast"),
    "RM22": ("q2-2010", "Rheinmetall report on H1/2010", "2010-08-11", ("q2-2010", "August 11, 2010 Report on Q2 2010"),
             "six months of 2010 and 2009, group and sectors; the raised 2010 forecast"),
    "RM23": ("q3-2010", "Rheinmetall report on 3Q/2010", "2010-11-15", ("q3-2010", "November 15, 2010 Report on Q3 2010"),
             "nine months of 2010 and 2009, group and sectors; the 2010 forecast"),
    "RM24": ("ar2010", "Rheinmetall Annual Report 2010", "2011-03-23", ("ar2010", own.format("March 23, 2011")),
             "the year 2010, group and sectors; the five-year table 2006-2010; the proposed dividend; the 2011 forecast"),
    "RM25": ("q1-2011", "Rheinmetall report on Q1/2011", "2011-05-06", ("q1-2011", "May 6, 2011 Report on Q1 2011"),
             "three months of 2011 and 2010, group and sectors; the 2011 forecast"),
    "RM26": ("adhoc_1047854", "Rheinmetall ad hoc release of 2011-07-28: the two-pillar strategy analysed", "2011-07-28",
             ("adhoc_1047854", "28/07/2011 | Ad-hoc news"), "the possible initial public offering of Kolbenschmidt Pierburg AG"),
    "RM27": ("q2-2011", "Rheinmetall report on H1/2011", "2011-07-29", ("q2-2011", "July 29, 2011 Report on H1/2011"),
             "six months of 2011 and 2010, group and sectors; the raised 2011 forecast"),
    "RM28": ("q3-2011", "Rheinmetall report on 3Q/2011", "2011-11-03", ("q3-2011", "November 3, 2011 Report on Q3/2011"),
             "nine months of 2011 and 2010, group and sectors; the 2011 forecast"),
    "RM29": ("ar2011", "Rheinmetall Annual Report 2011", "2012-03-21", ("ar2011", own.format("March 21, 2012")),
             "the year 2011, group and sectors; the five-year table 2007-2011; the proposed dividend; the 2012 forecast"),
    "RM30": ("q1-2012", "Rheinmetall report on Q1/2012", "2012-04-27", ("q1-2012", "April 27, 2012 Report on Q1/2012"),
             "three months of 2012 and 2011, group and sectors; the 2012 forecast"),
    "RM31": ("adhoc_1047851", "Rheinmetall ad hoc release of 2012-05-07: IPO of the Automotive division planned", "2012-05-07",
             ("adhoc_1047851", "07/05/2012 | Ad-hoc news"), "the planned listing of KSPG AG"),
    "RM32": ("q2-2012", "Rheinmetall report on H1/2012", "2012-08-10", ("q1-2012", "August 10, 2012 Report on Q2/2012"),
             "six months of 2012 and 2011, group and sectors; the 2012 forecast"),
    "RM33": ("q3-2012", "Rheinmetall report on 3Q/2012", "2012-11-09", ("q3-2012", "November 9, 2012 Report on Q3/2012"),
             "nine months of 2012 and 2011, group and sectors; the lowered 2012 forecast"),
    "RM34": ("ar2012", "Rheinmetall Annual Report 2012", "2013-03-20", ("ar2012", own.format("March 20, 2013")),
             "the year 2012, group and sectors; the five-year table 2008-2012; the proposed dividend; the 2013 forecast"),
    "RM35": ("q1-2013", "Rheinmetall report on Q1/2013", "2013-05-08", ("q1-2013", "May 8, 2013 Report on Q1/2013"),
             "three months of 2013 and 2012, group and sectors; the 2013 forecast"),
    "RM36": ("adhoc_1047848", "Rheinmetall ad hoc release of 2013-07-29: the forecast for Defence lowered", "2013-07-29",
             ("adhoc_1047848", "29/07/2013 | Ad-hoc news"), "the lowered 2013 forecast"),
    "RM37": ("q2-2013", "Rheinmetall report on H1/2013", "2013-08-09", ("q1-2013", "August 9, 2013 Report on Q2/2013"),
             "six months of 2013 and 2012, group and sectors; the 2013 forecast"),
    "RM38": ("q3-2013", "Rheinmetall report on 3Q/2013", "2013-11-08", ("q2-2013", "November 8, 2013 Report on Q3/2013"),
             "nine months of 2013 and 2012, group and sectors; the 2013 forecast"),
}
for sid, (f, title, day, ev, sup) in ADD.items():
    g["DOCS"][sid] = ADD[sid]
for sid, (f, title, day, ev, sup) in ADD.items():
    quote(*ev)
    how = "its own date" if f == ev[0] else f"as the report {ev[0][:2].upper()}/{ev[0][3:]} says"
    hour = "no hour is stated"
    if f.startswith("adhoc"):
        hhmm = re.search(r"\d\d\.\d\d\.20\d\d (\d\d:\d\d) Dissemination", text(sid)).group(1)
        assert hhmm > "17:35"
        hour = f"sent at {hhmm}, after the close"
        quote(sid, f"{hhmm} Dissemination of an Ad hoc announcement")
    F["sources"][sid] = {"published": next_day(day), "release_time": f"released {day} ({how}); {hour}; it counts from the next Xetra trading day",
                         "title": title, "url": URLS[next(k for k in URLS if k.startswith(f + "."))], "supports": sup, "file": f + ".txt"}
    PUB[sid] = F["sources"][sid]["published"]

# ══ reading: a line that starts with a label, and its numbers (a dash alone is no number) ══
TOK = r"(?<!\S)\(?[-–]?\d[\d,]*(?:\.\d+)?\)?(?!\S)"


def val(t):
    v = float(t.strip("()-–").replace(",", ""))
    return -v if t[0] in "(-–" else v


def lines(sid, label, first=0, last=None):
    out = []
    for i, l in enumerate(text(sid).splitlines()[first:last], first):
        m = re.match(rf"\s*(?:{label})(?=\s)", l)
        if m:
            v = [val(t) for t in re.findall(TOK, re.sub(r"€ ?", "", re.sub(r"\(€ ?", "(", l[m.end():])))]
            if v:
                out.append((i, l, v))
    return out


def take(sid, label, n, k=0, **kw):
    """The numbers of the k-th line that starts with label and holds n of them; the line is recorded."""
    l, v = [(l, v) for _, l, v in lines(sid, label, **kw) if len(v) == n][k]
    quote(sid, l.strip())
    return v


swap = lambda v: [v[1], v[0]]

# ══ the four annual reports: the five-year table and the segment report ══
YEAR = {"RM20": 2009, "RM24": 2010, "RM29": 2011, "RM34": 2012}
T, ANN = {}, {}
for sid, y in YEAR.items():
    ys = [str(k) for k in range(y - 4, y + 1)]
    r = {}
    for k, lab in (("sales", "Sales"), ("ebit", r"EBIT(?: 2\)|   1\))?"), ("ebt", r"EBT(?: [12]\))?"), ("net", r"Net income(?: [12]\))?"),
                   ("eps", r"Earnings per share \(EpS\)(?: [12]\))?"), ("dps", "Dividend per share")):
        v = take(sid, lab + r"\s+(?:million)?", 5, first=7, last=45) if k in ("sales", "ebit", "ebt", "net") else take(sid, lab, 5, first=7, last=45)
        r[k] = dict(zip(ys, v))
    T[sid] = r
    seg = lines(sid, "External sales")
    i0 = seg[-1][0]
    pair = {}
    for k, lab, skip in (("sales", "External sales", 0), ("ebit", "EBIT", 1), ("bl", r"Order backlog December 31", 0)):
        i, l, v = lines(sid, lab, first=i0, last=i0 + 32)[0]
        quote(sid, l.strip())
        v = v[skip:]
        pair[k] = (swap(v[0:2]), swap(v[2:4]), swap(v[-2:]))
    i, l, v = lines(sid, "EBT", first=i0, last=i0 + 32)[0]
    quote(sid, l.strip())
    y1, y0 = str(y), str(y - 1)
    assert pair["sales"][2] == [r["sales"][y1], r["sales"][y0]] and pair["ebit"][2] == [r["ebit"][y1], r["ebit"][y0]] and swap(v[-2:]) == [r["ebt"][y1], r["ebt"][y0]]
    assert all(abs(pair["bl"][0][i] + pair["bl"][1][i] - pair["bl"][2][i]) <= 1 for i in (0, 1)), sid
    ANN[sid] = {**{k + "_m": [r[k][y1], r[k][y0]] for k in ("sales", "ebit", "ebt", "net")}, "eps": [r["eps"][y1], r["eps"][y0]],
                "df_sales_m": pair["sales"][0], "df_ebit_m": pair["ebit"][0], "au_sales_m": pair["sales"][1], "au_ebit_m": pair["ebit"][1],
                "backlog_m": pair["bl"][0], "au_backlog_m": pair["bl"][1]}
# what a report restates of an earlier one
RESTATED = {}
allT = {**g["T"], **T}
for a, b in zip(list(allT), list(allT)[1:]):
    for k in ("sales", "ebit", "ebt", "net", "eps", "dps"):
        for y in set(allT[a][k]) & set(allT[b][k]):
            if allT[a][k][y] != allT[b][k][y]:
                RESTATED[f"{b} {k} {y}"] = [allT[a][k][y], allT[b][k][y]]
assert RESTATED == {"RM9 sales 2006": [3629.0, 3626.0], "RM20 ebit 2008": [246.0, 245.0], "RM20 ebt 2008": [184.0, 193.0], "RM20 net 2008": [135.0, 142.0],
                    "RM20 eps 2008": [3.89, 4.09]}, RESTATED                 # nothing of 2009-2012 is restated in a report of this range

# ══ the twelve interim reports ══
P_ = {**g["P_"], **ANN}
WORDS = {"RM21": ("Q1 2010", 2010, 1), "RM22": ("Q2 2010", 2010, 2), "RM23": ("Q3 2010", 2010, 3), "RM25": ("Q1 2011", 2011, 1), "RM27": ("Q2 2011", 2011, 2),
         "RM28": ("Q3 2011", 2011, 3), "RM30": ("Q1 2012", 2012, 1), "RM32": ("Q2 2012", 2012, 2), "RM33": ("Q3 2012", 2012, 3), "RM35": ("Q1 2013", 2013, 1),
         "RM37": ("Q2 2013", 2013, 2), "RM38": ("Q3 2013", 2013, 3)}
for sid in WORDS:
    head = lambda lab: swap(next(v for i, l, v in lines(sid, lab, first=8, last=40) if len(v) >= 2 and not quote(sid, l.strip()) == "")[:2])
    tot = {"sales_m": head("Sales"), "ebit_m": head("EBIT"), "ebt_m": head("EBT"),
           "net_m": head(r"(?:Net loss/income|Net income/loss|Net income|Earnings after taxes)"), "eps": head(r"Earnings per Share \(EpS\)(?: in)?")}
    seg = {}
    i, l, v = lines(sid, "External sales")[-1]
    quote(sid, l.strip())
    s = v
    i, l, v = lines(sid, "EBIT", first=i, last=i + 12)[0]
    quote(sid, l.strip())
    if len(v) == 7:                                    # H1/2013: a dash for the others' EBIT is a zero (the sums below hold)
        v = [0.0 if t == "-" else val(t) for t in l.split()[1:]]
    assert len(v) == 8 and swap(v[6:8]) == tot["ebit_m"] and swap(s[-2:]) == tot["sales_m"], (sid, s, v, tot)
    assert abs(s[0] + s[2] - s[-2]) <= 1 and abs(s[1] + s[3] - s[-1]) <= 1, (sid, s)
    assert abs(v[0] + v[2] + v[4] - v[6]) <= 1 and abs(v[1] + v[3] + v[5] - v[7]) <= 1, (sid, v)
    bl = [(l, v[:2]) for i, l, v in lines(sid, r"Order backlog \([A-Z][a-z]+\.? \d\d\)")]
    assert len(bl) == 3, (sid, bl)
    for l, _ in bl:
        quote(sid, l.strip())
    assert all(abs(bl[1][1][i] + bl[2][1][i] - bl[0][1][i]) <= 1 for i in (0, 1)) and min(bl[1][1]) > 3000 > 500 > max(bl[2][1]), (sid, bl)
    P_[sid] = {**tot, "df_sales_m": swap(s[0:2]), "df_ebit_m": swap(v[0:2]), "au_sales_m": swap(s[2:4]), "au_ebit_m": swap(v[2:4]), "backlog_m": swap(bl[1][1])}

NEXT = {"RM20": ("Q1 2010 print (May 7, 2010)", "ar2009", "May 7, 2010 Report on Q1 2010"), "RM21": ("Q2 2010 print (August 11, 2010)", "q1-2010", "August 11, 2010 Report on Q2 2010"),
        "RM22": ("Q3 2010 print (November 15, 2010)", "q2-2010", "November 15, 2010 Report on Q3 2010"), "RM23": ("Q4 2010 print (March 23, 2011)", "q3-2010", "March 23, 2011 2010 annual report"),
        "RM24": ("Q1 2011 print (May 6, 2011)", "ar2010", "06. Mai 2011"), "RM25": ("Q2 2011 print (July 29, 2011)", "q1-2011", "July 29, 2011 Report on Q2 2011"),
        "RM27": ("Q3 2011 print (November 11, 2011)", "q2-2011", "November 11, 2011 Report on Q3/2011"), "RM28": ("Q4 2011 print (March 21, 2012)", "q3-2011", "March 21, 2012 Annual Report 2011"),
        "RM29": ("Q1 2012 print (May 11, 2012)", "q3-2011", "May 11, 2012 Report on Q1/2012"), "RM30": ("Q2 2012 print (August 10, 2012)", "q1-2012", "August 10, 2012 Report on Q2/2012"),
        "RM32": ("Q3 2012 print (November 9, 2012)", "q2-2012", "November 9, 2012 Report on Q3/2012"), "RM33": ("Q4 2012 print (March 20, 2013)", "q3-2012", "March 20, 2013 Annual Financial Report 2012"),
        "RM34": ("Q1 2013 print (May 8, 2013)", "q3-2012", "May 8, 2013 Report on Q1/2013"), "RM35": ("Q2 2013 print (August 9, 2013)", "q1-2013", "August 9, 2013 Report on Q2/2013"),
        "RM37": ("Q3 2013 print (November 8, 2013)", "q2-2013", "November 8, 2013 Report on Q3/2013"), "RM38": ("Q4 2013 print (March 19, 2014)", "q3-2013", "March 19, 2014 2013 Annual Report")}
LESS = {"RM20": "RM19", "RM22": "RM21", "RM23": "RM22", "RM24": "RM23", "RM27": "RM25", "RM28": "RM27", "RM29": "RM28", "RM32": "RM30", "RM33": "RM32", "RM34": "RM33",
        "RM37": "RM35", "RM38": "RM37"}
PER = {2: "six months", 3: "nine months", 4: "year"}
NEW = {}
for sid in NEXT:
    q, fy, n = WORDS.get(sid) or (f"Q4 {YEAR[sid]}", YEAR[sid], 4)
    less, (nxt, nf, nw) = LESS.get(sid), NEXT[sid]
    quote(nf, nw)
    c, l = P_[sid], P_[less] if less else None
    raw = {k: [c[k][i] - (l[k][i] if l else 0.0) for i in (0, 1)] for k in FLOW}
    raw["backlog_m"] = c["backlog_m"]
    raw["period"] = {k: c[k] for k in FLOW}
    raw["less"] = {k: l[k] for k in FLOW} if l else None
    eps, how = [round(c["eps"][i] - (l["eps"][i] if l else 0.0), 2) for i in (0, 1)], "as printed"
    if n in (2, 3):                                    # the report prints the quarter's own column: sales agree to EUR 1M, EPS is taken from it
        s_ = [(l_, v) for _, l_, v in lines(sid, "Sales") if len(v) == 2 and abs(v[1] - raw["sales_m"][0]) <= 1 and abs(v[0] - raw["sales_m"][1]) <= 1]
        e_ = [(l_, v) for _, l_, v in lines(sid, r"Earnings per [sS]hare(?: \(EpS\)| \(€\))?") if len(v) == 2 and swap(v) != c["eps"]
              and abs(v[1] - eps[0]) <= 0.021 and abs(v[0] - eps[1]) <= 0.081]        # 0.08: the new shares of July 2009 in Q3 2009
        assert s_ and e_, (q, raw["sales_m"], eps, lines(sid, "Earnings per share"))
        quote(sid, s_[0][0].strip()), quote(sid, e_[0][0].strip())
        eps = swap(e_[0][1])
    elif n == 4:
        how = "the year less nine months"
    w = take(sid, "Weighted number of shares million", 4 if n in (2, 3) else 2)
    m = [raw["ebit_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    t = [raw["ebt_m"][i] / raw["sales_m"][i] * 100 for i in (0, 1)]
    gr = pct(*raw["sales_m"])
    NEW[sid] = {
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "less_source": less, "release": f"released {ADD[sid][2]}",
        "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
        "sales_b": round(raw["sales_m"][0] / 1000, 3), "sales_pct": gr, "df_pct": pct(*raw["df_ebit_m"]), "au_pct": pct(*raw["au_ebit_m"]),
        "bl_pct": pct(*raw["backlog_m"]), "ebit_margin": round(m[0], 2), "ebit_margin_bp": round((m[0] - m[1]) * 100, 1),
        "pretax_margin": round(t[0], 2), "pretax_margin_bp": round((t[0] - t[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "eps_how": how,
        "shares_m": round(w[1], 3), "shares_basis": "weighted average of the " + ("year" if n == 4 else "quarter"), "lc_pct": gr,
        "lc_note": f"sales {gr:+.1f}% as reported (the report states no currency effect for the group)",
        "factors_note": (f"Defence sales {pct(*raw['df_sales_m']):+.1f}%, Automotive {pct(*raw['au_sales_m']):+.1f}%"
                         + (f"; the quarter is the {PER[n]} less the {'nine' if n == 4 else 'six' if n == 3 else 'three'} months before" if less else "")),
        "next_print": nxt}
F["prints"] += list(NEW.values())

# ══ FY2009: a loss, and no figure per share without its one-offs ══
quote("RM20", "Operating EBIT of the Rheinmetall Group before crisis management measures was €153 million.")
assert take("RM20", "Operating EBIT", 2, k=0) == [257, 153]
LOSS = ("€-1.60 as reported, a loss; the Annual Report 2009's one figure without the €138 million of crisis management measures is an operating EBIT of €153 million, "
        "and none is given per share or after tax, so the year has no usable EPS")
F["one_off_tests_2010_2013"] = {}
for y, sid in (("2009", "RM20"), ("2010", "RM24"), ("2011", "RM29"), ("2012", "RM34")):
    a = T[sid]["ebit"][y]
    b = 153.0 if y == "2009" else take(sid, r"EBIT \(adjusted\)", 2)[1]
    net = T[sid]["net"][y]
    F["one_off_tests_2010_2013"][y] = {"ebit_m": a, "adjusted_ebit_m": b, "net_items_m": a - b, "net_income_m": net, "source": sid, "kept": y != "2009"}
    assert net < 0 if y == "2009" else abs(a - b) < 0.5 * net          # 2010-2012: neither the AAPL FY2002 test nor its mirror is met

# ══ the annual vintages ══
SH = {**g["SHARES"], **{str(y): take(sid, "Weighted number of shares million", 2)[1] for sid, y in YEAR.items()}}
assert take("RM20", "Weighted number of shares million", 2)[0] == SH["2008"]
DEF = {s: "'" + said(s, "Defence’s business areas are not directly dependent on the state of the economy.") + "'" for s in YEAR}
for sid in ("RM20", "RM24", "RM29"):
    assert not re.search(r"cyclic", text(sid), re.I), sid
assert len(re.findall(r"cyclic", text("RM34"), re.I)) == 1
WHY = {
    "RM20": DEF["RM20"] + " '" + said("RM20", "The economic climate in the automotive industry and technological development in this sector have a|major impact on the Kolbenschmidt Pierburg Group, its sales and earnings.")
    + "' (Annual Report 2009)" + g["DUR"],
    "RM24": DEF["RM24"] + " For Automotive, '" + said("RM24", "Kolbenschmidt Pierburg Group can therefore benefit from the recovery in the automotive industry through|increasing sales and profits.")
    + "' (Annual Report 2010)" + g["DUR"],
    "RM29": DEF["RM29"] + " '" + said("RM29", "the Automotive sector is confronted with a volatile market environment of varying severity in|different regions, which is characterized by both opportunities and risks.")
    + "' (Annual Report 2011)" + g["DUR"],
    "RM34": DEF["RM34"] + " '" + said("RM34", "The Automotive sector operates in an industry that is subject to sharp cyclical fluctuations.") + "' (Annual Report 2012); DURABLE: the report says "
    "cyclical of the market of one sector, half of the group's sales, and not of the group or of Defence (CYCLICAL needs the company's own word for its own business), so the kind is the label only"}
READ = "read as out of scope: its registered scope names no defence or automotive supply business, and the Annual Report {} nowhere contains the word cloud"
for sid in ("RM29", "RM34"):
    assert not re.search(r"\bcloud", text(sid), re.I), sid
quote("RM20", "The proportion of own shares held as treasury stocks was 3.5% (1,393,536 shares) at the end of the 2009")
quote("RM17", "gross proceeds of approx. EUR 104.4 million")
assert take("RM20", "Rheinmetall AG capital increase", 1) == [102]
quote("RM24", "The proportion of own shares held as treasury stocks was 3.3 % (1,293,198 shares) at the end of the 2010 fiscal")
quote("RM29", "The proportion of own shares held as treasury stock was 3.4 % (1,350,842 shares) at the end of the 2011")
quote("RM29", "purchased 333,025 shares, of which")
quote("RM34", "date for 2012, compared with 3.4 % or 1,350,842 shares at the end of 2011. In 2012, the Company")
quote("RM34", "purchased 800,319 shares (2011: 333,025), of which")
CASH = {"RM20": "Rheinmetall raised €102 million with 3,599,000 new shares in 2009 and held 1,393,536 treasury shares at the end of the year",
        "RM24": "Rheinmetall held 1,293,198 treasury shares at the end of 2010, 1,393,536 a year earlier",
        "RM29": "Rheinmetall bought 333,025 of its own shares in 2011 and held 1,350,842 at the end of the year",
        "RM34": "Rheinmetall bought 800,319 of its own shares in 2012 and held 1,881,647 at the end of the year"}
quote("RM34", "date for 2012, compared with")
quote("RM34", "treasury shares held by Rheinmetall AG as treasury stock (as at December 31, 2012: 1,881,647)")
DIV = {"RM20": (0.30, "the distribution of a dividend of €0.30 per share"), "RM24": (1.50, "dividend of €1.50 per share for the year under review."),
       "RM29": (1.80, "the distribution of a dividend of €1.80 per share for the year under review."), "RM34": (1.80, "the distribution of a dividend of €1.80 per share for the year under review.")}
BASE_NORM = F["history_vintages"][-1]["normalization"]
LINE = list(g["T"]) + list(T)
for sid, y in YEAR.items():
    t, y1, y0, c = T[sid], str(y), str(y - 1), ANN[sid]
    ys = [str(k) for k in range(2003, y + 1)]
    pick = lambda k: {q: next(allT[s][k][q] for s in reversed(LINE[:LINE.index(sid) + 1]) if q in allT[s][k]) for q in ys}      # from the latest report that prints the year
    ocf = take(sid, "Cash flows from operating activities", 2)[1]
    i = lines(sid, "Cash flows from operating activities")[0][0]
    j, l, v = next(x for x in lines(sid, r"(?:and investment )?property", first=i, last=i + 6) if len(x[2]) == 2)
    quote(sid, l.strip())
    add = v[1]
    l, cash = next((l, v) for _, l, v in lines(sid, "Cash and cash equivalents") if v[0] in (-14, -15))       # the balance sheet: the note's number, then the years, the latest last
    quote(sid, l.strip())
    tax = abs(take(sid, "Income taxes", 2)[1])
    assert add < 0 and quote(sid, DIV[sid][1]) and T[sid]["dps"][y1] == DIV[sid][0]
    n = f"Annual Report {y}"
    eps = {k: v for k, v in pick("eps").items() if k != "2009"}
    assert all(v > 0 for v in eps.values())
    d, a, ds, as_ = c["df_ebit_m"], c["au_ebit_m"], c["df_sales_m"], c["au_sales_m"]
    v = {"published": PUB[sid], "sources": ["RM2", "RM3"] + [s for s in LINE[:LINE.index(sid) + 1]], "company": "Rheinmetall Aktiengesellschaft",
         "exchange": "Xetra", "listed_symbol": "RHM", "fy_label": f"FY{yy(y)}", "business_line": "defence technology and automotive components",
         "eps_normalized": eps, "excluded_years": {"2009": {"source": "RM20", "note": LOSS}}, "history_start": "2003", "excluded_before_start": g["EXCLUDED"],
         "revenue_eur_b": {k: round(x / 1000, 3) for k, x in pick("sales").items()}, "revenue_label": "sales", "shares_m": {k: SH[k] for k in ys},
         "prev_fy_pretax_margin": round(t["ebt"][y1] / t["sales"][y1] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{yy(y)} EBT €{t['ebt'][y1]:,.0f}M / sales €{t['sales'][y1]:,.0f}M ({n})",
         "prev_fy_ebit_margin": round(t["ebit"][y1] / t["sales"][y1] * 100, 2), "prev_fy_sales_growth": pct(t["sales"][y1], t["sales"][y0]),
         "prev_fy_df_pct": pct(*d), "prev_fy_au_pct": pct(*a), "prev_fy_bl_pct": pct(*c["backlog_m"]),
         "tax_rate": round(tax / t["ebt"][y1], 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / EBT €{t['ebt'][y1]:,.0f}M ({n})",
         "fcf_label": f"FY{yy(y)}", "fcf_m": ocf + add,
         "fcf_note": f"cash flows from operating activities €{ocf:,.0f}M less investments in property, plant and equipment, intangible assets and investment property €{-add:,.0f}M",
         "cash_m": cash[-1], "dividend_annual": DIV[sid][0], "dividend_note": f"the FY{y} dividend proposed to the annual general meeting ({n})", "cash_return_text": CASH[sid],
         "groups": sorted([["Automotive", as_[0] / 1000, pct(*as_)], ["Defence", ds[0] / 1000, pct(*ds)]], key=lambda x: -x[1]),
         "groups_basis": f"FY{yy(y)} sales by sector ({n})", "why": WHY[sid], "pe_window_start": "2003-01-01",
         "normalization": BASE_NORM + ("; 2009 is excluded with its own days: " + LOSS)}
    if y == 2009:
        v["normalization"] += "; 2008 is €4.09 as this report restates it (actuarial gains and losses recognized in equity), €3.89 before"
    if y >= 2011:
        v["theme_reads"] = {"CLOUD": READ.format(y)}
    F["history_vintages"].append(v)
quote("RM20", "From 2008, recognition in equity of actuarial gains/losses")

# ══ outlooks: from the Annual Report 2009 each gives group sales, a point or a range; the EBIT figures stay text ══
base = {2010: T["RM20"]["sales"]["2009"], 2011: T["RM24"]["sales"]["2010"], 2012: T["RM29"]["sales"]["2011"], 2013: T["RM34"]["sales"]["2012"]}


def G(fy, sid, doc, sales, lo, hi, word, words):
    k = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "words": words, "sales_b": round((lo + hi) / 2, 3),
         "sales_growth": pct((lo + hi) / 2 * 1000, base[fy]), "sales_quote": sales, "sales_word": word}
    if hi > lo:
        k["sales_range_b"] = [lo, hi]
        k["sales_growth_range"] = [pct(lo * 1000, base[fy]), pct(hi * 1000, base[fy])]
    for x in {lo, hi}:
        assert re.search(rf"(?:€|EUR ){x:.1f} billion", sales), (sid, x, sales)
    return k


S = said
F["guides"] += [
    G(2010, "RM20", "Annual Report 2009", S("RM20", "Rheinmetall|expects an increase in sales to around €3.7 billion"), 3.7, 3.7, "around",
      S("RM20", "an improvement in EBIT from €15 million in 2009 to|between €220 million and €250 million in 2010.")),
    G(2010, "RM21", "report on Q1/2010", S("RM21", "expects an increase in sales to approximately €3.7 billion|in the current financial year."), 3.7, 3.7, "approximately",
      S("RM21", "a considerable improvement in consolidated|EBIT to between €220 million and €250 million. From today’s perspective, Rheinmetall is expecting EBIT at the|upper end of this range")),
    G(2010, "RM22", "report on H1/2010", S("RM22", "Rheinmetall expects sales of around €3.9 billion for the current fiscal year, compared with previous forecasts|of €3.7 billion."), 3.9, 3.9, "around",
      S("RM22", "Rheinmetall is increasing the EBIT|forecast in 2010 from €260 million to €280 million. Up to now, €220 million to €250 million had been forecast.")),
    G(2010, "RM23", "report on 3Q/2010", S("RM23", "Rheinmetall still expects sales of|around €3.9 billion for the Group"), 3.9, 3.9, "around",
      S("RM23", "Rheinmetall anticipates that EBIT will be within a range of €270 million to €280|million.")),
    G(2011, "RM24", "Annual Report 2010", S("RM24", "Rheinmetall predicts consolidated sales of around €4.3 billion for the current fiscal year, which|represents growth of 8 %."), 4.3, 4.3, "around",
      S("RM24", "predicting EBIT of between|€330 million and €360 million in 2011.")),
    G(2011, "RM25", "report on Q1/2011", S("RM25", "Rheinmetall forecasts consolidated sales of around €4.3 billion for the current fiscal year,|which represents growth of 8 %."), 4.3, 4.3, "around",
      S("RM25", "predicting EBIT of between|€330 million and €360 million in 2011.")),
    G(2011, "RM27", "report on H1/2011", S("RM27", "Rheinmetall anticipates Group sales for the current fiscal year to amount to roughly €4.4 billion to|€4.5 billion; the previous forecast was €4.3 billion."), 4.4, 4.5, "roughly",
      S("RM27", "Rheinmetall expects to record earnings before interest and taxes (EBIT) between €350 million and €370 million|for the Group in fiscal year 2011.")),
    G(2011, "RM28", "report on 3Q/2011", S("RM28", "Rheinmetall is forecasting consolidated sales|for the current fiscal year of approximately €4.4 billion."), 4.4, 4.4, "approximately",
      S("RM28", "Rheinmetall is now predicting consolidated EBIT|for the 2011 fiscal year to be between €340 million and €360 million.")),
    G(2012, "RM29", "Annual Report 2011", S("RM29", "Rheinmetall expects consolidated|sales of approximately €4.9 billion, following €4.5 billion in the past fiscal year."), 4.9, 4.9, "approximately",
      S("RM29", "Rheinmetall anticipates consolidated earnings before interest and taxes|(EBIT) around the same level as the previous year, when the best result in the history of the Company|was achieved with €354 million.")),
    G(2012, "RM30", "report on Q1/2012", S("RM30", "Rheinmetall is expecting consolidated sales of around €4.9 billion for the current fiscal year, which|represents growth of 8%."), 4.9, 4.9, "around",
      S("RM30", "Rheinmetall expects consolidated earnings before interest and taxes (EBIT) to remain unchanged year=|on-year in fiscal 2012.").replace("yearon-year", "year-on-year")),
    G(2012, "RM32", "report on H1/2012", S("RM32", "Rheinmetall is expecting consolidated sales of around €4.9 billion for the current fiscal year, which|represents growth of 8%."), 4.9, 4.9, "around",
      S("RM32", "Rheinmetall expects consolidated earnings before interest and taxes (EBIT) to remain unchanged year=|on-year in fiscal 2012.").replace("yearon-year", "year-on-year")),
    G(2012, "RM33", "report on 3Q/2012", S("RM33", "For the Rheinmetall Group, a new sales forecast of €4.8 billion"), 4.8, 4.8, "about",
      S("RM33", "an earnings forecast (EBIT) of approximately €300 million")),
    G(2013, "RM34", "Annual Report 2012", S("RM34", "the Rheinmetall Group expects to achieve sales of between €4.8 billion and €4.9 billion,|following €4.7 billion in the previous fiscal year."), 4.8, 4.9, "between",
      S("RM34", "Prior to restructuring expenditure, the Rheinmetall Group expects to achieve EBIT in 2013 of between|€240 million and €260 million.") + " "
      + S("RM34", "Accordingly, Group EBIT for 2013 is forecast at between €170 million and €190 million.")),
    G(2013, "RM35", "report on Q1/2013", S("RM35", "Rheinmetall still expects Group sales of between €4.8 billion and €4.9 billion"), 4.8, 4.9, "between",
      S("RM35", "an|operating result of between €240 million and €260 million.") + " " + S("RM35", "Rheinmetall continues to expect restructuring|costs to total €60 million to €80 million.")),
    G(2013, "RM36", "ad hoc release of 2013-07-29", S("RM36", "Rheinmetall expects annual sales of between EUR 4.7 billion and EUR 4.8 billion"), 4.7, 4.8, "between",
      S("RM36", "EBIT before restructuring measures of between EUR 180 million and EUR 200 million. The original forecast was EUR 240 million to EUR 260 million.")),
    G(2013, "RM37", "report on H1/2013", S("RM37", "annual sales of between €4.7 billion and €4.8 billion."), 4.7, 4.8, "between",
      S("RM37", "Rheinmetall now expects an operating result (EBIT before special items) of between|€180 million and €200 million") + ". " + S("RM37", "Rheinmetall expects|restructuring costs to total €75 million to €85 million.")),
    G(2013, "RM38", "report on 3Q/2013", S("RM38", "annual sales of between €4.7 billion and €4.8 billion."), 4.7, 4.8, "between",
      S("RM38", "Rheinmetall still expects an operating result (EBIT before special items) of between|€180 million and €200 million") + ". " + S("RM38", "Rheinmetall expects|restructuring costs to total €75 million to €85 million.")),
]

# ══ the plans for the Automotive sector: text only, from each release until the next annual report ══
quote("RM26", "Rheinmetall is exploring the possibility of an IPO of Kolbenschmidt Pierburg AG, which represents the Automotive division of the Group.")
quote("RM26", "keep the option open to maintain its current two-pillar strategy.")
quote("RM31", "the IPO should be completed in the first half of 2012.")
quote("RM31", "it intends to give up control in steps.")
F["strategy_events"] = [
    {"published": PUB["RM26"], "source": "RM26", "text": ("said on July 28, 2011 that it is exploring an initial public offering of Kolbenschmidt Pierburg AG, its Automotive division, and keeps "
                                                          "the option of its two-pillar strategy")},
    {"published": PUB["RM31"], "source": "RM31", "text": ("said on May 7, 2012 that it plans to list KSPG AG, the parent of its Automotive division, in the first half of 2012, stays majority "
                                                          "shareholder at first and intends to give up control in steps")}]

# ══ prices: each report's yearly high, low and last close are Yahoo's ══
PX_RAW = {str(y): (lambda c: [max(c), min(c), c[-1]])([c for d, c in CLOSES.items() if d[:4] == str(y)]) for y in range(2005, 2013)}
PX = {y: [math.floor(x * 100 + 0.5001) / 100 for x in c] for y, c in PX_RAW.items()}      # rounded half up: 2011's low is 30.345, printed as 30.35
for sid, y in YEAR.items():
    v = [take(sid, rf"Stock price, annual {k}", 5) for k in ("high", "low", "closing")]
    for i, q in enumerate(range(y - 4, y + 1)):
        assert all(abs(a - b) < 0.0051 for a, b in zip(PX_RAW[str(q)], [x[i] for x in v])), (sid, q, PX_RAW[str(q)], [x[i] for x in v])
F["price_basis_2010_2013"] = {"sources": {sid: [str(q) for q in range(y - 4, y + 1)] for sid, y in YEAR.items()}, "yearly_close_high_low_last": PX,
                              "note": "each year's highest, lowest and last Xetra close as the annual reports 2009 to 2012 print them; Yahoo's closes on the days with volume give them to the cent (rounded half up)"}

DOC = ("Rheinmetall (Xetra: RHM) 2010-2013, appended by retro/generators/rhm/gen_rhm_2010.py from Rheinmetall's own reports (retro/README.md, 'RHM 2010-2013'). "
       "Method r2. The 2008-2009 facts are unchanged. Do not edit by hand.")
F = {"_doc_2008_2009": F.pop("_doc_2008_2009"), "_doc_2010_2013": DOC, **F}
B = json.loads(g["out"])                               # nothing before this range changed
for k, v in B.items():
    if isinstance(v, list):
        assert F[k][:len(v)] == v, k
    elif k == "sources":
        assert {s: F[k][s] for s in v} == v, k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in g["CHECKLIST"].values())
if CHECK:
    print("identical" if open(g["OUT"], encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(g["OUT"], "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(argv[1], "checklist_rhm.json"), "w", encoding="utf-8") as fh:
        json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
    print(g["OUT"], len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings; restated:", RESTATED)
    for p in NEW.values():
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "eps_q", "eps_q_prior", "shares_m")))
    for v in F["history_vintages"][3:]:
        print(v["published"], v["eps_normalized"], v["fcf_m"], v["cash_m"], v["tax_rate"], v["prev_fy_df_pct"], v["prev_fy_au_pct"], v["groups"])
    for x in F["guides"][10:]:
        print(x["published"], x["fy"], x["sales_b"], x["sales_growth"], x.get("sales_growth_range"), "|", x["sales_quote"], "|", x["words"])
