#!/usr/bin/env python3
"""
Extend retro/facts/ENI.json (Eni S.p.A., Borsa Italiana: ENI, CIK 1002242) with 2010-2013 from the filings' converted rows.

    python3 -I retro/generators/eni/gen_eni_2010.py DIR [--check]

DIR is the download directory of gen_eni.py (its docstring lists the downloads) plus:
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2010-01-01 --to 2013-12-31 --forms 20-F 20-F/A 6-K 6-K/A
    curl -o DIR/web/calendar2011.html https://www.eni.com/en-IT/media/press-release/2011/01/eni-financial-calendar-2011.html
    python3 -I retro/tools/html2rows.py DIR/web/calendar2011.html          # the one calendar that no 6-K carries; the hour only
gen_eni.py is run in memory up to its output, so every fact of 2008-2009 is read again from its document, and the result must be the
committed 2008-2009 sheet byte for byte (OLD_SHA). The new facts are only appended, with the same readers: each figure from its own
labelled row, every rate computed, every quotation asserted in its own document; DIR/checklist_eni_2010.json is written for verbatim.py.
No filing accepted after 2013-12-31 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "7e2b8a012ff7f0d8f3219a5fe022e05db1701e4311df3ce469c63c7a90a03042"
END = "2013-12-31"
with open(os.path.join(HERE, "gen_eni.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split('out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\\n"')
g = {"__file__": os.path.join(HERE, "gen_eni.py"), "__name__": "gen_eni"}
exec(compile(_head, g["__file__"], "exec"), g)
dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False) + "\n"
OLD = g["FACTS"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
g["CHECKLIST"].clear()                            # the checklist of this range only (gen_eni.py writes its own)
D, CHECK, OUT, A, K, P20, CLOSE, DAYS, MON, NEXT, SIXK = (g[k] for k in ("D", "CHECK", "OUT", "A", "K", "P20", "CLOSE", "DAYS", "MON", "NEXT", "SIXK"))
path, text, norm, quote, sentence, pct, at, split_row, row, quarter, url, accepted, latest = (g[k] for k in (
    "path", "text", "norm", "quote", "sentence", "pct", "at", "split_row", "row", "quarter", "url", "accepted", "latest"))
after = lambda day: next(d for d in DAYS if d > day)
X = "0001311435-"
six = lambda a: path(X + a, "6-K__*.rows.txt")

# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order of their dates
# ══════════════════════════════════════════════════════════════════
LINE = "Eni, the international oil and gas company, today announces "
REL = {"Q4 2009": ("EN22", "10-000003", "2010-02-12", "San Donato Milanese, February 12, 2010 - Yesterday evening, Eni’s Board of Directors reviewed the Group preliminary results for the fourth quarter and the full year 2009"),
       "Q1 2010": ("EN26", "10-000006", "2010-04-23", "Rome, April 23, 2010 - " + LINE + "its group results for the first quarter"),
       "Q2 2010": ("EN28", "10-000009", "2010-07-28", "San Donato Milanese, July 28, 2010 - " + LINE + "its group results for the second quarter"),
       "Q3 2010": ("EN29", "10-000013", "2010-10-28", "Rome, October 28, 2010 - " + LINE + "its group results for the third quarter"),
       "Q4 2010": ("EN30", "11-000002", "2011-02-16", "San Donato Milanese, February 16, 2011 - " + LINE + "the Group preliminary results for the fourth quarter"),
       "Q1 2011": ("EN34", "11-000009", "2011-04-27", "Rome, April 27, 2011 - " + LINE + "its group results for the first quarter"),
       "Q2 2011": ("EN36", "11-000012", "2011-07-29", "San Donato Milanese, July 29, 2011 - " + LINE + "its group results for the second quarter"),
       "Q3 2011": ("EN38", "11-000016", "2011-10-27", "Rome, October 27, 2011 - " + LINE + "its group results for the third quarter"),
       "Q4 2011": ("EN41", "12-000003", "2012-02-15", "San Donato Milanese, February 15, 2012 - " + LINE + "the Group preliminary results for the fourth quarter"),
       "Q1 2012": ("EN45", "12-000007", "2012-04-27", "Rome, April 27, 2012 - " + LINE + "its group results for the first quarter"),
       "Q2 2012": ("EN50", "12-000012", "2012-08-01", "San Donato Milanese, August 1, 2012 - " + LINE + "its group results for the second quarter"),
       "Q3 2012": ("EN53", "12-000018", "2012-10-30", "Rome, October 30, 2012 - " + LINE + "its group results for the third quarter"),
       "Q4 2012": ("EN54", "13-000002", "2013-02-15", "Rome, February 15, 2013 - " + LINE + "its group results for the fourth quarter"),
       "Q1 2013": ("EN58", "13-000006", "2013-04-24", "Rome, April 24, 2013 - " + LINE + "its group results for the first quarter"),
       "Q2 2013": ("EN60", "13-000010", "2013-08-01", "San Donato Milanese, August 1, 2013 - " + LINE + "its group results for the second quarter"),
       "Q3 2013": ("EN61", "13-000014", "2013-10-30", "San Donato Milanese, October 30, 2013 - " + LINE + "its group results for the third quarter")}
F20 = {2009: ("EN25", "10-000005"), 2010: ("EN33", "11-000006"), 2011: ("EN44", "12-000005"), 2012: ("EN57", "13-000004")}
# other press releases, none with an hour: from the next trading day (the strategic plans' rule). id: (6-K, date, dateline, title, supports)
PR = {"EN23": ("10-000004", "2010-03-11", "Rome, March 11, 2010 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2009", "FY2009 as approved by the Board"),
      "EN24": ("10-000004", "2010-03-12", "San Donato Milanese (Milan), March 12, 2010 - Paolo Scaroni, CEO of Eni, today presents the company's 2010-2013 strategic plan", "strategic plan", "the year's production target"),
      "EN27": ("10-000009", "2010-07-07", "San Donato Milanese (Milan), July 7, 2010 – Snamprogetti Netherlands BV", "agreement of Snamprogetti Netherlands BV with the U.S. Department of Justice", "the company's words on the matter"),
      "EN31": ("11-000002", "2011-02-22", "San Donato Milanese (Milan), February 22, 2011 - With reference to the current situation in Libya", "activities in Libya", "the company's words on the matter"),
      "EN32": ("11-000004", "2011-03-10", "San Donato Milanese, March 10, 2011 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2010", "FY2010 as approved by the Board"),
      "EN35": ("11-000011", "2011-06-10", "Rome, June 10, 2011 - Eni signed a purchase agreement with Cassa depositi e prestiti SpA (CDP)", "sale of Trans Gasleitung Austria", "the company's words on the matter"),
      "EN37": ("11-000015", "2011-09-22", "San Donato Milanese (Milan), September 22, 2011 - Eni and Fluxys G have signed purchase agreements", "sale of the Transitgas and TENP interests", "the company's words on the matter"),
      "EN39": ("11-000017", "2011-11-30", "San Donato Milanese (Milan), November 30, 2011 - Today, Eni has finalized the agreements signed with Fluxys G", "sale of the Transitgas and TENP interests completed", "the company's words on the matter"),
      "EN40": ("12-000001", "2011-12-22", "San Donato Milanese (Milan), December 22, 2011 - Today Eni has finalized the agreement signed with Cassa depositi e prestiti (CDP)", "sale of Trans Gasleitung Austria completed", "the company's words on the matter"),
      "EN42": ("12-000004", "2012-03-15", "Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2011", "FY2011 as approved by the Board"),
      "EN43": ("12-000004", "2012-03-29", "Lisbon, March 29, 2012 - Eni S.p.A. (\"Eni\") signed agreements today with Amorim Energia B.V.", "agreements on the interest in Galp Energia", "the company's words on the matter"),
      "EN46": ("12-000009", "2012-05-25", "San Donato Milanese (Milan), May 25, 2012 - Eni notes the Decree of the President of the Council of Ministers", "decree on the interest in Snam", "the company's words on the matter"),
      "EN47": ("12-000008", "2012-05-30", "Rome, May 30, 2012 - The Board of Directors of Eni SpA (\"Eni\") today approved the sale of 30% less one share", "sale of an interest in Snam", "the company's words on the matter"),
      "EN48": ("12-000008", "2012-05-30", "Rome, May 30, 2012 - Following the resolution on the sale of the stake in Snam", "cancellation of treasury shares and buyback program", "the company's words on the matter"),
      "EN49": ("12-000013", "2012-07-20", "San Donato Milanese (Milan), July 20, 2012 - Eni S.p.A. (\"Eni\") announces that it has concluded with Amorim Energia BV", "sale of 5% of Galp Energia", "the company's words on the matter"),
      "EN52": ("12-000018", "2012-10-15", "San Donato Milanese (Milan), October 15, 2012 - Eni S.p.A. (\"Eni\") has completed the sale of 1,013,619,522 shares of Snam S.p.A.", "sale of an interest in Snam completed", "the company's words on the matter"),
      "EN55": ("13-000003", "2013-03-14", "San Donato Milanese, March 14, 2013 - Today, the Board of Directors approved Eni’s consolidated financial statements", "consolidated financial statements for 2012", "FY2012 as approved by the Board"),
      "EN56": ("13-000003", "2013-03-14", "Beijing, March 14, 2013 - Eni CEO, Paolo Scaroni, and the CEO of Petrochina Company Limited", "sale of an interest in Area 4, Mozambique", "the company's words on the matter"),
      "EN59": ("13-000009", "2013-07-26", "San Donato Milanese (Milan), July 26, 2013 - Eni and China National Petroleum Corp (\"CNPC\") have today concluded", "sale of an interest in Area 4, Mozambique, completed", "the company's words on the matter"),
      "EN62": ("13-000015", "2013-11-20", "San Donato Milanese, November 20, 2013 - Today in Moscow Eni signed an agreement to sell its 60% stake in Arctic Russia", "sale of the interest in Arctic Russia", "the company's words on the matter")}
IR12 = "12-000014"                        # the 6-K with the interim consolidated report at June 30, 2012: no dateline, so its acceptance
S = {}
PREL, START = {}, {}
stamp = lambda a: accepted(X + a).strftime("%Y-%m-%d %H:%M") + " Milan time"
for q, (sid, a, day, line) in REL.items():
    PREL[q] = six(a)
    quote(PREL[q], line)
    START[q] = at(PREL[q], "^" + re.escape(line))
    S[sid] = {"published": day, "title": f"Eni {q} results (press release)", "url": url(X + a, PREL[q]), "filed": f"dated {day}", "supports": f"{q} results, operating data, outlook"}
    SIXK[sid] = stamp(a)
for sid, (a, day, line, what, sup) in PR.items():
    quote(six(a), line)
    S[sid] = {"published": after(day), "title": f"Eni, {what} (press release of {day})", "url": url(X + a, six(a)),
              "filed": f"dated {day}, no hour given: used from the next trading day", "supports": sup}
    SIXK[sid] = stamp(a)
for y, (sid, a) in F20.items():
    P20[y], K[y] = path(X + a, "20-F__*.rows.txt"), sid
    t = accepted(X + a)
    day, late = t.date().isoformat(), t.strftime("%H:%M") >= "17:30"
    S[sid] = {"published": after(day) if late else day, "title": f"Eni 20-F for FY{y}", "url": url(X + a, P20[y]),
              "filed": f"accepted by EDGAR {t:%Y-%m-%d %H:%M} Milan time, " + ("after the 17:30 close" if late else "before the close"),
              "supports": f"FY{y} history vintage: selected data, statements, segment sales, operating data, risk factors"}
t = accepted(X + IR12)
assert t.strftime("%H:%M") < "17:30"
S["EN51"] = {"published": t.date().isoformat(), "title": "Eni interim consolidated report at June 30, 2012 (6-K)", "url": url(X + IR12, six(IR12)),
             "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Milan time", "supports": "FY2011 with Snam as a discontinued operation"}
SIXK["EN51"] = stamp(IR12)
S = dict(sorted(S.items(), key=lambda kv: int(kv[0][2:])))
assert list(S) == [f"EN{i}" for i in range(22, 63)] and all(s["published"] <= END for s in S.values())
F["sources"].update(S)
F["sixk_accepted"] = {**OLD["sixk_accepted"], **{k: SIXK[k] for k in S if k in SIXK}}
pub = lambda sid: F["sources"][sid]["published"]

# the hours of the releases: Eni's financial calendars, published beforehand
CAL = {"2010": (six("10-000001"), "financial calendar of 2009-12-17"), "2011": (os.path.join(D, "web", "calendar2011.rows.txt"), "financial calendar of 2011-01-20"),
       "2012": (six("12-000001"), "financial calendar of 2011-12-22"), "2013": (six("13-000001"), "financial calendar of 2012-12-14")}
MORN, TRAD = "issued in the morning (non trading hours)", "meeting (trading hours)"
for q, s in {"Q4 2009": "** | February 12, 2010", "Q1 2010": "** | April 23, 2010", "Q2 2010": "* | July 28, 2010", "Q3 2010": "* | October 28, 2010",
             "Q4 2010": "* | February 16, 2011", "Q1 2011": "** | April 27, 2011", "Q2 2011": "* | July 29, 2011", "Q3 2011": "** | October 27, 2011",
             "Q4 2011": "* | February 15, 2012", "Q1 2012": "* | April 27, 2012", "Q2 2012": "* | August 1, 2012", "Q3 2012": "* | October 30, 2012",
             "Q4 2012": "* | February 15, 2013", "Q1 2013": " | April 24, 2013", "Q2 2013": "* | August 1, 2013", "Q3 2013": "* | October 30, 2013"}.items():
    p = CAL[REL[q][2][:4]][0]
    quote(p, ("conferencecall" if REL[q][2][:7] in ("2011-04", "2011-07", "2011-10") else "conference call") + s)
HOUR = {}
for q, (sid, a, day, _) in REL.items():
    p, doc = CAL[day[:4]]
    friday = after(day)[:10] > (dt.date.fromisoformat(day) + dt.timedelta(days=2)).isoformat()
    trading = q in ("Q2 2010", "Q3 2010", "Q1 2011", "Q3 2011")
    if q == "Q1 2013":
        HOUR[q] = f"no hour in the {doc}; used from the next trading day"
    elif trading:
        quote(p, TRAD)
        HOUR[q] = f"at the end of the Board's meeting, in trading hours ({doc}); used from the next trading day"
    else:
        quote(p, MORN)
        HOUR[q] = (f"public by that day's Milan close: '{MORN}' ({doc})" if friday else f"'{MORN}' ({doc}); used from the next trading day")
    assert not (friday and "used from" in HOUR[q]), q

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 20-F; from FY2012 the selected data and statements are those of continuing operations
# ══════════════════════════════════════════════════════════════════
SEL = r"^Selected (O|o)perating (I|i)nformation"
OP = {}
for v in F20:
    p, lo, ys = P20[v], at(P20[v], r"^CONSOLIDATED PROFIT (AND LOSS )?STATEMENT DATA"), range(v - 4, v + 1)
    co = v == 2012
    rev = row(p, r"Net sales from (continuing )?operations", 5, lo)
    net = row(p, r"Net profit attributable to Eni" + (" from continuing operations" if co else ""), 5, lo)
    e = row(p, r"Net profit attributable to Eni basic and diluted" + (" from continuing operations" if co else ""), 5, lo)
    sh = row(p, r"Weighted average number of ordinary shares outstanding \(fully diluted - shares million\)", 5, lo)
    A[(v, "IFRS")] = {y: {"rev": rev[i], "net": net[i], "eps": e[i], "shares": sh[i]} for i, y in enumerate(ys)}
    s = at(p, r"(?i)^Profit before income taxes \|")
    for i, y in enumerate(range(v - 2, v + 1)):
        A[(v, "IFRS")][y]["pretax"] = row(p, r"(?i)Profit before income taxes", 3, s)[i]
        A[(v, "IFRS")][y]["tax"] = -row(p, r"Income taxes", 3, s)[i]
    pr = row(p, r"Average daily production of hydrocarbons ?available for sale \(k?K?BOE/d\) \(3\)", 5, at(p, SEL))
    OP[v] = dict(zip(ys, pr))
    if co:                    # the total with the discontinued operations: for the sensitivity test and the notes
        TOTAL = dict(zip(ys, row(p, r"Net profit attributable to Eni basic and diluted", 5, lo)))
        TOTNET = dict(zip(ys, row(p, r"Net profit attributable to Eni", 5, lo)))
assert TOTAL == {y: latest(y, 2011, "eps")[0] for y in range(2008, 2012)} | {2012: 2.15}, TOTAL

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the encoding of 2008-2009). From the Q2 2012 release sales, profit and EPS are those of continuing operations
# ══════════════════════════════════════════════════════════════════
OILNET = r"Production of oil and natural gas net of updating the natural gas conversion (rate|factor)"
OILALL = r"(Production of oil and natural gas|Production of hydrocarbons)( \(a\))?"
PRINTS = []


def first(p, rxs, nq, s):
    for rx in rxs:
        try:
            return quarter(p, rx, nq, s), rx
        except (AssertionError, IndexError):
            pass
    raise AssertionError((p, rxs))


def print_facts(q):
    sid, a, day, _ = REL[q]
    p, s, nq, fy = PREL[q], START[q], int(q[1]), int(q[3:])
    co = (fy, nq) >= (2012, 2)
    of = " of continuing operations" if co else ""
    rev = quarter(p, r"Net sales from operations( - continuing operations)?", nq, s)
    pre = quarter(p, r"(?i)Profit before income taxes", nq, s)
    RX = r"per (ordinary )?share( \(euro\))?"
    e, ea = quarter(p, RX, nq, s), quarter(p, RX, nq, s, 1)
    oe, rx = first(p, (OILNET, OILALL), nq, s)
    comp = rx == OILNET
    rep = quarter(p, OILALL, nq, s)[0]
    gs = quarter(p, r"Worldwide gas sales", nq, s)
    try:
        it, ab = (quarter(p, r"Refining throughputs on own account " + z, nq, s) for z in ("Italy", "Rest of Europe"))
        ref = [round(it[i] + ab[i], 2) for i in (0, 1)]
    except AssertionError:                        # from the Q2 2011 release the total only
        ref = list(quarter(p, r"Refining throughputs on own account", nq, s))
    sh = quarter(p, r"Weighted average number of outstanding shares.*", nq, s)[0]
    cap = quarter(p, r"Capital expenditures?( - continuing operations)?", nq, s)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    note = f"{rep:,.0f} vs {oe[1]:,.0f} thousand barrels of oil equivalent a day"
    if comp:
        note += f"; {oe[0]:,.0f} net of updating the natural gas conversion rate, the basis of the change"
        quote(p, "conversion rate" if "conversion rate" in text(p) else "conversion factor")
    d = dt.date.fromisoformat(day)
    P = {"quarter": q, "fy": fy, "q": nq, "published": day, "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": HOUR[q],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "gas_bcm": gs[0], "gas_prior_bcm": gs[1], "ref_mt": ref[0], "ref_prior_mt": ref[1]},
         "sales_note": f"net sales from operations €{rev[0]:,.0f}M vs €{rev[1]:,.0f}M" + (" (continuing operations: Snam is a discontinued operation)" if co else ""),
         "pretax_margin_note": f"profit before income taxes €{pre[0]:,.0f}M vs €{pre[1]:,.0f}M", "production_note": note,
         "eps_q": e[0], "eps_q_prior": e[1],
         "eps_note": f"the company's adjusted net profit per share{of} (before inventory holding gains or losses and special items) €{ea[0]:.2f} vs €{ea[1]:.2f}, shown only",
         "diluted_shares_m": sh, "capex_note": f"€{cap[0]:,.0f}M vs €{cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "gas_pct": pct(gs[1], gs[0]), "refining_pct": pct(ref[1], ref[0])}
    if co:                                        # the total, with Snam, from the profit and loss account
        st = at(p, r"^GROUP PROFIT AND LOSS ACCOUNT", s)
        tot = quarter(p, r"- diluted", nq, st)
        cont = quarter(p, r"- diluted", nq, st, 1)
        assert cont == e, (q, cont, e)
        if tot != e:
            P["eps_note"] += f"; €{tot[0]:.2f} vs €{tot[1]:.2f} with the discontinued operations"
    if nq == 4:
        Y = lambda lab, nth=0: split_row(p, lab, s, nth)[1][:2]
        r, t, x, w, o, ye = (Y(z) for z in (r"Net sales from operations( - continuing operations)?", r"(?i)Profit before income taxes", r"Income taxes",
                                            r"Weighted average number of outstanding shares.*", rx, RX))
        rel = f"{q} release"
        P["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[1], "revenue_eur_b": r[1] / 1000, "diluted_shares_m": w[1],
            "normalization_note": f"FY{fy % 100:02d} €{ye[1]:.2f} net profit per share{' from continuing operations' if co else ''}, fully diluted, from the {rel}",
            "pretax_margin": round(t[1] / r[1] * 100, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} profit before income taxes €{t[1]:,.0f}M / net sales from operations €{r[1]:,.0f}M ({rel})",
            "sales_growth": pct(r[0], r[1]), "production_pct": pct(o[0], o[1]),
            "production_note": f"{o[1]:,.0f} thousand barrels of oil equivalent a day vs {o[0]:,.0f}" + (", net of updating the natural gas conversion rate" if comp else "") + f", {rel}",
            "tax_rate": round(abs(x[1]) / t[1], 4),
            "tax_note": f"FY{fy % 100:02d} effective rate: income taxes €{abs(x[1]):,.0f}M / profit before income taxes €{t[1]:,.0f}M"}
        if co:                                    # the year before, in the same release, without the discontinued operations
            P["fy_actual"]["normalization_note"] += f"; FY{(fy - 1) % 100:02d} €{ye[0]:.2f} on the same basis"
            P["fy_actual"]["eps_basis"] = "from continuing operations"
            P["fy_actual"]["restates"] = {str(fy - 1): {"eps_normalized": ye[0], "revenue_eur_b": r[0] / 1000, "diluted_shares_m": w[0]}}
    return P


PRINTS = [print_facts(q) for q in REL]
F["prints"] += PRINTS
BY = {p["quarter"]: p for p in PRINTS}

# ══════════════════════════════════════════════════════════════════
# 4. The year as a later filing changes it, before the 20-F: the statements the Board approves in March, and FY2011 without Snam
# ══════════════════════════════════════════════════════════════════
RECASTS = []


def recast(sid, fy, eps, r, t, x, why, basis=""):
    y = f"FY{fy % 100:02d}"
    src = F["sources"][sid]["title"].split(" (")[0].replace("Eni, ", "").replace("Eni ", "")
    RECASTS.append({"fy": fy, "published": pub(sid), "source": sid, "eps_normalized": eps, "revenue_eur_b": r / 1000,
                    "normalization_note": f"{y} €{eps:.2f} {why} ({src})", "pretax_margin": round(t / r * 100, 2),
                    "pretax_margin_note": f"{y} profit before income taxes €{t:,.0f}M / net sales from operations €{r:,.0f}M ({src})",
                    "tax_rate": round(abs(x) / t, 4), "tax_note": f"{y} effective rate: income taxes €{abs(x):,.0f}M / profit before income taxes €{t:,.0f}M ({src})", "eps_basis": basis})


for sid, fy, lo_rx in (("EN23", 2009, r"^ENI 2009 CONSOLIDATED FINANCIAL STATEMENTS"), ("EN32", 2010, r"^ENI 2010 CONSOLIDATED FINANCIAL STATEMENTS AND"),
                       ("EN42", 2011, r"^Eni: 2011 Consolidated Financial Statements and Draft"), ("EN55", 2012, r"^Eni: 2012 Consolidated Financial Statements and Draft")):
    p = six(PR[sid][0])
    lo = at(p, lo_rx)
    c = lambda lab, nth=0: split_row(p, lab, lo, nth)[1][:2]
    r, t, x = c(r"Net sales from operations"), c(r"(?i)Profit before income taxes"), c(r"Income taxes")
    c0 = A[(fy, "IFRS")][fy]
    if fy == 2009:         # the 2009 Annual Report, released together with the statement, prints the per-share figure
        e2 = [2.43, 1.21]
        quote(p, "Diluted | 2.73 | 2.43 | 1.21")
    else:
        nth = 1 if fy == 2012 else 0
        e2 = c(r"(?i)(- )?basic", nth)
        assert e2 == c(r"(?i)(- )?diluted", nth)
    assert (e2[1], r[1], t[1], abs(x[1])) == (c0["eps"], c0["rev"], c0["pretax"], c0["tax"]), (fy, e2, r, t, x, c0)
    recast(sid, fy, e2[1], r[1], t[1], x[1], "net profit per share" + (" from continuing operations" if fy == 2012 else "") + ", as approved by the Board",
           "from continuing operations" if fy == 2012 else "")
p = six(IR12)
s0 = at(p, r"^Profit and loss account1?$")
v = lambda rx, nth=0: split_row(p, rx, s0, nth)[0][0]
r11, t11, x11 = v(r"Net sales from operations"), v(r"Profit before income taxes"), v(r"Income taxes")
k = at(p, r"^Net profit - continuing operations$")
e11 = split_row(p, r"- per share \(a\)", k)[0][0]
assert (r11, t11, abs(x11), e11) == (107690, 17780, 9903, 1.91), (r11, t11, x11, e11)
quote(p, "Following the announced divestment plan of the Regulated Businesses in Italy, results of Snam are represented as discontinued operations throughout this Interim Consolidated Report.")
recast("EN51", 2011, e11, r11, t11, x11, "net profit per share from continuing operations, Snam a discontinued operation", "from continuing operations")
RECASTS.sort(key=lambda z: z["published"])
F["recasts"] = RECASTS

# ══════════════════════════════════════════════════════════════════
# 5. Production outlooks, display only
# ══════════════════════════════════════════════════════════════════
G = [("Q4 2009", 2010, None, r"Production of liquids and natural gas is forecast to achieve a level no less than in 2009"),
     (None, 2010, "EN24", r"in 2010 hydrocarbon production will be in line with 2009 \(assuming the same level of OPEC cuts and planned disposals\)"),
     ("Q1 2010", 2010, None, r"Production of liquids and natural gas is forecast to slightly increase compared to 2009 \(production in 2009 was 1\.769 million boe/d\)"),
     ("Q2 2010", 2010, None, r"Production of liquids and natural gas is forecast to be in line with 2009 \(production in 2009 was 1\.769 million boe/d\)"),
     ("Q3 2010", 2010, None, r"Production of liquids and natural gas is forecast to be in line with 2009 \(production in 2009 was 1\.769 million boe/d\)"),
     ("Q4 2010", 2011, None, r"Production of liquids and natural gas is forecast to slightly increase compared to 2010 \(1\.815 million boe/d was the actual level in 2010\)"),
     ("Q1 2011", 2011, None, r"Production of liquids and natural gas is forecast to decline from 2010 \(1\.815 million boe/d was the actual level in 2010 at 80 \$/bbl\)"),
     ("Q2 2011", 2011, None, r"Production of liquids and natural gas is forecast to decline from 2010 \(1\.815 million boe/d was the actual level in 2010 at 80 \$/bbl\)"),
     ("Q3 2011", 2011, None, r"Production of liquids and natural gas: is forecast to decline from the level achieved in 2010 \(1\.815 million boe/d at 80 \$/bbl\)"),
     ("Q4 2011", 2012, None, r"production is expected to grow compared to 2011 \(in 2011 hydrocarbons production was reported at 1\.58 million boe/d\)"),
     ("Q1 2012", 2012, None, r"production is expected to grow compared to 2011 \(in 2011 hydrocarbons production was reported at 1\.58 million boe/d\)"),
     ("Q2 2012", 2012, None, r"production is expected to grow compared to 2011 \(in 2011 hydrocarbons production was reported at 1\.58 million boe/d\)"),
     ("Q3 2012", 2012, None, r"production is expected to grow compared to 2011 \(in 2011 hydrocarbons production was reported at 1\.58 million boe/d\)"),
     ("Q4 2012", 2013, None, r"production is expected to grow compared to 2012 \(1\.701 million boe/day for 2012\)"),
     ("Q1 2013", 2013, None, r"yearly average production is expected to grow compared to 2012"),
     ("Q2 2013", 2013, None, r"full-year production is expected to remain in line with 2012"),
     ("Q3 2013", 2013, None, r"full-year production is expected to be lower compared to 2012 due to the impact of geopolitical factors, in particular in Nigeria and Libya")]
for q, fy, sid, rx in G:
    src = sid or REL[q][0]
    f = six(PR[sid][0]) if sid else PREL[q]
    F["guides"].append({"fy": fy, "published": pub(src), "source": src, "doc": f"strategic plan of {PR[sid][1]}" if sid else f"{q} release",
                        "production_quote": sentence(f, rx, 0 if sid else START[q])})

# ══════════════════════════════════════════════════════════════════
# 6. History vintages, the ten fiscal years to the latest one
# ══════════════════════════════════════════════════════════════════
BIZ = {2009: "is engaged in the oil and gas, power generation, petrochemicals, oilfield services and engineering industries",
       2010: "is engaged in the oil and gas exploration and production, gas marketing operations, management of gas infrastructures, power generation, petrochemicals, oil field services and engineering industries",
       2011: "engages in the oil and gas exploration and production, gas marketing operations, management of gas infrastructures, power generation, petrochemicals, oilfield services and engineering industries",
       2012: "engages in the oil and gas exploration and production, gas marketing operations, power generation, chemicals, oilfield services and engineering industries"}
PRICE = "xploration and production of oil and gas is a commodity business with a history of price volatility. The single largest variable that affects the Company’s results of operations and financial condition is crude oil prices."
COMP = {2009: g["COMP"], 2010: "Eni faces strong competition in each of its business segments.", 2011: g["COMP"], 2012: "Eni faces strong competition in each of its business segments."}
GHG = g["GHG"]
DIV = {2009: 1.00, 2010: 1.00, 2011: 1.04, 2012: 1.08}
for v in F20:
    p, ys, co = P20[v], range(v - 9, v + 1), v == 2012
    e, r, s = ({y: latest(y, v, k) for y in ys} for k in ("eps", "rev", "shares"))
    c = A[(v, "IFRS")][v]
    cf = at(p, r"^Dividends paid to Eni[’']s shareholders \|")
    dv = abs(row(p, r"Dividends paid to Eni[’']s shareholders", 3, cf)[2])
    cash = row(p, r"Cash and cash equivalents - end of (the )?year", 3, cf)[2]
    op = at(p, r"^Net cash provided by operating activities \|")
    ocf = row(p, r"Net cash provided by operating activities", 3, op)[2]
    cap = abs(row(p, r"Capital expenditures", 3, op)[2])
    seg0 = at(p, r"^Exploration & Production( \(1\))? \| [\d,]+ \| [\d,]+ \| [\d,]+$", at(p, r"^The table below sets forth, for the periods indicated, the net sales from operations"))
    names = ("Exploration & Production", "Gas & Power", "Refining & Marketing", "Chemicals" if co else "Petrochemicals", "Engineering & Construction")
    groups = []
    for name in names:
        x = [z for z in row(p, re.escape(name) + r"( \(\d\))?", 3, seg0)]
        groups.append([name, x[2] / 1000, pct(x[1], x[2])])
    dps = row(p, r"Dividend per share \(euro\)( \(1\))?", 5)
    assert dps[4] == DIV[v], (v, dps)
    first_y, yy = v - 9, f"FY{v % 100:02d}"
    pl = next(z + PRICE for z in ("The e", "E") if norm(z + PRICE) in norm(text(p)))
    basis = f"Italian GAAP for {first_y}-2003 and IFRS from 2004, as published (a seam)" if first_y < 2003 else "Italian GAAP for 2003 and IFRS from 2004, as published (a seam)"
    snam = (f"; {v - 4}-{v} from continuing operations (€{e[v][0]:.2f} for {v}; €{TOTAL[v]:.2f} with the discontinued operations, Snam and the gains on it), 2004-{v - 5} before Snam was a discontinued operation"
            if co else "")
    old_sh = "; years before 2001 on the shares after the grouping of two into one of 2001-06-18" if first_y < 2001 else ""
    F["history_vintages"].append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()}, key=lambda t: -int(t[2:])))),
        "company": "Eni S.p.A.", "exchange": "Borsa Italiana", "listed_symbol": "ENI", "fy_label": yy,
        "why": (f"Eni '{quote(p, BIZ[v])}'; '{quote(p, pl)}'; '{quote(p, COMP[v])}'; and among the factors its risk factors name for oil and gas "
                f"prices, '{quote(p, GHG)}' (its own 20-F for FY{v}): earnings that move with the commodity cycle, by the company's own account; no "
                "disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here"),
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "revenue_eur_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        **({"eps_basis": "from continuing operations"} if co else {}), "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(c["pretax"] / c["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{yy} profit before income taxes €{c['pretax']:,.0f}M / net sales from operations €{c['rev']:,.0f}M (20-F for FY{v})",
        "prev_fy_sales_growth": pct(A[(v, "IFRS")][v - 1]["rev"], c["rev"]), "prev_fy_production_pct": pct(OP[v][v - 1], OP[v][v]),
        "prev_fy_production_note": f"{OP[v][v]:,.0f} thousand barrels of oil equivalent a day available for sale vs {OP[v][v - 1]:,.0f}, 20-F for FY{v}",
        "tax_rate": round(c["tax"] / c["pretax"], 4),
        "tax_note": f"{yy} effective rate: income taxes €{c['tax']:,.0f}M / profit before income taxes €{c['pretax']:,.0f}M (20-F for FY{v})",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": yy, "fcf_note": f"operating cash flow €{ocf:,.0f}M less capital expenditures €{cap:,.0f}M" + (", discontinued operations included" if co else ""),
        "cash_b": round(cash / 1000, 3), "cash_return_text": f"no net purchase of treasury shares and €{dv:,.0f}M of dividends paid to Eni's shareholders in {yy}",
        "business_line": ", ".join(names),
        "normalization": (f"reported net profit per share, basic and diluted, each year from the latest 20-F that reports it: {basis}{old_sh}{snam}; the company's adjusted net profit also "
                          "leaves out inventory holding gains and losses, which recur every year, so it is not used; no year is excluded"),
        "groups": groups, "groups_basis": f"{yy} net sales from operations, inter-segment sales included (20-F for FY{v}; other activities, corporate and eliminations not shown)",
        "dividend_annual": DIV[v], "dividend_note": f"the FY{v} dividend, €{DIV[v]:.2f} (20-F for FY{v})"})
    tr = [z for z in text(p).split("\n") if re.match(r"Net purchase of treasury shares \|", z)]
    assert v > 2010 or tr, v
    if tr:
        assert tr[0].split("|")[-1].strip() == "(768)", tr      # the last purchases are 2008's

for q, x in (("Q4 2009", "1.00"), ("Q4 2010", "1.00"), ("Q4 2011", "1.04"), ("Q4 2012", "1.08")):
    F["dividends"].append({"published": pub(REL[q][0]), "source": REL[q][0], "annual": float(x),
                           "note": f"the FY{q[3:]} dividend the Board proposes ({q} release: '{sentence(PREL[q], 'distributing a cash dividend of euro ' + re.escape(x) + ' per share', START[q])}')"})
for q, x in (("Q2 2010", 0.50), ("Q2 2011", 0.52), ("Q2 2012", 0.54), ("Q2 2013", 0.55)):
    F["interim_dividends"].append({"published": pub(REL[q][0]), "source": REL[q][0], "fy": int(q[3:]), "interim": x,
                                   "quote": sentence(PREL[q], rf"Interim dividend proposal of euro {x:.2f} per share", START[q])})
assert "1.10/sh" in quote(six("13-000003"), "the Eni board intends to propose a dividend of euro 1.10/sh")      # an intention for 2013: recorded in the README, not used

# the one-off test: the company's own net sum of special items after tax, as first published for the year and, for 2009, as revised
SPEC = {}
for q, y in (("Q4 2009", 2009), ("Q4 2010", 2010), ("Q4 2011", 2011), ("Q4 2012", 2012)):
    adj = at(PREL[q], r"\| Exclusion of special items", at(PREL[q], r"\| Net profit (attributable to Eni’s shareholders|pertaining to Eni)", START[q]))
    SPEC[y] = -split_row(PREL[q], r"Exclusion of special items", adj)[1][1]
assert SPEC == {2009: -781, 2010: -1161, 2011: -802, 2012: -2953}, SPEC
for y, x in SPEC.items():                         # neither test is met: the items stay below the year's profit
    n = A[(y, "IFRS")][y]["net"]
    assert 0 < -x < n, (y, x, n)
F["one_off_after_tax_m"].update({str(y): x for y, x in SPEC.items()})
F["total_eps"] = {str(y): x for y, x in TOTAL.items()}               # with the discontinued operations; for the sensitivity test only

# ══════════════════════════════════════════════════════════════════
# 7. Company matters, text only: from the first Eni document used that states them until the next 20-F, the latest statement of each
# ══════════════════════════════════════════════════════════════════
PIPE, LIB, SN, GA, MOZ, BB = "international gas pipelines", "Libya", "Snam", "Galp Energia", "Mozambique, Area 4", "share buyback"
M = [(PIPE, "Q4 2009", r"With prior agreement from its partners, Eni has committed to dispose of its interests in both the German TENP gas pipeline and in Switzerland’s Transitgas pipeline"),
     (PIPE, 2009, r"With prior agreement from its partners, Eni committed to dispose of its interests in the German TENP, the Swiss Transitgas and the Austrian TAG gas pipelines"),
     ("Bonny Island, Nigeria", "EN27", r"Snamprogetti Netherlands BV will pay a criminal penalty of \$240 million"),
     (LIB, "EN31", r"certain oil and gas activities in the country have been temporarily suspended in precautionary way"),
     (PIPE, 2010, r"Procedures for divesting Eni’s interests in the German TENP, the Swiss Transitgas and the Austrian TAG gas transport pipelines and carrier companies are progressing and the Company targets to finalize the divestiture in 2011"),
     (LIB, 2010, r"Eni’s production in Libya as of end of March 2011, was flowing at a rate ranging from 70 to 75 KBOE/d compared to an expected level for 2011 of approximately 280 KBOE/d"),
     (LIB, "Q1 2011", r"From April 2011, Eni production in Libya has been flowing at a level of 50-55 kboe/d"),
     (PIPE, "EN35", r"Eni signed a purchase agreement with Cassa depositi e prestiti SpA \(CDP\) for the sale of 89% of the existing shares, corresponding to 94% of the economic rights held in Trans Gasleitung Austria GmbH"),
     (PIPE, "EN37", r"Eni and Fluxys G have signed purchase agreements involving the sale to Fluxys Europe of Eni’s participations in the Transitgas \(Switzerland\) and TENP \(Germany\) gas pipelines"),
     (PIPE, "EN39", r"Eni has finalized the agreements signed with Fluxys G and announced on September 22 for the sale of its participations in Transitgas and TENP gas pipelines"),
     (PIPE, "EN40", r"Today Eni has finalized the agreement signed with Cassa depositi e prestiti \(CDP\) and announced on June 10, 2011 for the sale of 89% of the existing shares in Trans Gasleitung Austria GmbH"),
     (GA, "EN43", r"it will sell 5% of Galp Energia SGPS, S\.A\. \(\"Galp Energia\"\) to Amorim Energia and, following the sale, will cease to be bound by the shareholders agreement currently in place between the three companies"),
     (LIB, 2011, r"Currently, Eni’s production in Libya is flowing near pre-crisis levels"),
     (GA, 2011, r"Amorim Energia has agreed to purchase the 5% interest in Galp Energia within 150 days"),
     (SN, "EN46", r"Eni notes the Decree of the President of the Council of Ministers issued today which sets out the guidelines for the divestment of its stake in Snam"),
     (SN, "EN47", r"The Board of Directors of Eni SpA \(\"Eni\"\) today approved the sale of 30% less one share of the outstanding shares of Snam SpA \(\"Snam\"\) to Cassa Depositi e Prestiti SpA"),
     (BB, "EN48", r"the Board has introduced a new share buyback program"),
     (GA, "EN49", r"it has concluded with Amorim Energia BV \(\"Amorim Energia\"\) the sale of 41,462,532 shares, at the price of 14\.25 euro per share, equal to 5% of the share capital of Galp Energia"),
     (SN, "EN52", r"has completed the sale of 1,013,619,522 shares of Snam S\.p\.A\. \(\"Snam\"\), equal to a 30% minus one share of the voting share capital of the company, to Cassa Depositi e Prestiti"),
     (MOZ, "EN56", r"signed an agreement in Beijing for Eni’s sale to CNPC of 28\.57% of Eni East Africa’s shares, owner of the 70% interest in Area 4, in Mozambique"),
     (SN, 2012, r"Eni lost control over the entity in October 2012 as part of a transaction to divest 30% interest less one share in Snam to an Italian entity, Cassa Depositi e Prestiti"),
     (GA, 2012, r"we sold a 5% interest in Galp Energia to Amorim Energia"),
     (MOZ, 2012, r"Eni signed an agreement with CNPC/Petrochina to sell 28\.57% of the share capital of the subsidiary Eni East Africa SpA, which currently owns 70% interest in Area 4 for an agreed price equal to \$4,210 million"),
     (BB, 2012, r"In 2013, management would consider the activation of the buyback program, provided oil prices remain at current levels and Eni makes good progress on its business and cash flow targets"),
     (MOZ, "EN59", r"have today concluded Eni’s sale to CNPC of 28\.57% of Eni East Africa’s shares, owner of a 70% interest in Area 4, located off the coast of Mozambique"),
     (BB, "Q3 2013", r"The Board of Directors has approved the measures to carry out the program of share repurchases by designating certain financial intermediaries in order to commence the purchases over the next weeks"),
     ("Arctic Russia", "EN62", r"Eni signed an agreement to sell its 60% stake in Arctic Russia to Yamal Development, a joint venture equally owned by Novatek and GazpromNeft")]
F["company_matters"] = []
for key, w, rx in M:
    if isinstance(w, int):
        sid, f, doc, lo = K[w], P20[w], f"20-F for FY{w}", 0
    elif w in REL:
        sid, f, doc, lo = REL[w][0], PREL[w], f"{w} release", 0 if w == "Q4 2009" else START[w]
    else:
        sid, f, doc, lo = w, six(PR[w][0]), f"press release of {PR[w][1]}", 0
    F["company_matters"].append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(f, rx, lo)})
assert [m["published"] for m in F["company_matters"]] == sorted(m["published"] for m in F["company_matters"])
for q, line in (("Q4 2009", "San Donato Milanese (Milan), February 4, 2010 - Eni has formally presented to the Directorate General for Competition"),):
    quote(PREL[q], line)                          # the remedies of 2010-02-04 arrive in the 6-K of the Q4 release and count from that release

# CLOUD: no 20-F or 6-K of the range contains the word
for y, (sid, a) in F20.items():
    assert not re.search(r"(?i)\bcloud\b", text(P20[y])), y
for q in REL:
    assert not re.search(r"(?i)\bcloud\b", text(PREL[q])), q

# ══════════════════════════════════════════════════════════════════
# 8. The closes as traded against the reference prices the 20-Fs print
# ══════════════════════════════════════════════════════════════════
for v in F20:
    p = P20[v]
    l = next(z for z in text(p).split("\n")[at(p, r"^\(euro per [sS]hare\) \| "):] if re.match(rf"{v} \| [\d.]+ \| [\d.]+ \|", z))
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
with open(os.path.join(D, "checklist_eni_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
