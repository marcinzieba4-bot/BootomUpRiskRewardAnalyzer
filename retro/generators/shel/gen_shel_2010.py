#!/usr/bin/env python3
"""
Extend retro/facts/SHEL.json (Royal Dutch Shell plc, NYSE: RDS.A, CIK 1306965) with 2010-2013 from the filings' converted rows.

    python3 -I retro/generators/shel/gen_shel_2010.py DIR [--check]

DIR is the download directory of gen_shel.py (its docstring lists the downloads) plus:
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2010-01-01 --to 2013-12-31 --forms 20-F 20-F/A 6-K 6-K/A
gen_shel.py is run in memory up to its output, so every fact of 2008-2009 is read again from its filing, and the result must be the
committed 2008-2009 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its own
labelled row, every rate computed, every quoted sentence asserted in its own filing, DIR/checklist_shel_2010.json written for
retro/tools/verbatim.py. No filing accepted after 2013-12-31 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "356700f66b3fe0ccbe984b42e54cbee180a33ac4d3371763f95dfa43bc4e42ad"
END = "2013-12-31"
with open(os.path.join(HERE, "gen_shel.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split('blob = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\\n"')
g = {"__file__": os.path.join(HERE, "gen_shel.py"), "__name__": "gen_shel"}
exec(compile(_head, g["__file__"], "exec"), g)
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
OLD = g["FACTS"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT, RATIO = g["D"], g["CHECK"], g["OUT"], g["RATIO"]
g["CHECKLIST"].clear()                            # the checklist of this range only (gen_shel.py writes its own)
g["SOURCES"].clear()                              # add() fills it with this range's sources
(dated, path, text, norm, quote, sentence, num, find, row, qrow, pct, usd, add, SH, NUM, MONTH, SOURCES, P20, K, EPSO, REV, SHO, PX, DAYS, hl, near, GAPS) = (g[k] for k in (
    "dated", "path", "text", "norm", "quote", "sentence", "num", "find", "row", "qrow", "pct", "usd", "add", "SH", "NUM", "MONTH", "SOURCES", "P20", "K", "EPSO", "REV",
    "SHO", "PX", "DAYS", "hl", "near", "GAPS"))
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]
pub = lambda sid: SOURCES[sid]["published"]
last = lambda v, n: v[-n:]                        # a statement row may carry a note number before its years

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
YEARS = (2009, 2010, 2011, 2012)
TWENTYF = {2009: ("RS33", "0000950123-10-024947"), 2010: ("RS44", "0000950123-11-025398"),
           2011: ("RS53", "0000950123-12-004791"), 2012: ("RS63", "0001193125-13-106084")}
# quarter: (results id, accession, file, dividend id, accession)
PRINT_SPEC = [("Q4 2009", "RS31", "0000950123-10-008569", "6-K", "RS32", "0001309014-10-000082"),
              ("Q1 2010", "RS35", "0000950123-10-039212", "6-K", "RS36", "0001309014-10-000289"),
              ("Q2 2010", "RS38", "0000950123-10-069492", "6-K", "RS39", "0001309014-10-000505"),
              ("Q3 2010", "RS40", "0000950123-10-097133", "6-K", "RS41", "0001309014-10-000672"),
              ("Q4 2010", "RS42", "0000950123-11-008526", "6-K", "RS43", "0001309014-11-000051"),
              ("Q1 2011", "RS45", "0000950123-11-040580", "EX-99.2", "RS46", "0001309014-11-000238"),
              ("Q2 2011", "RS47", "0001193125-11-199717", "EX-99.2", "RS48", "0001309014-11-000483"),
              ("Q3 2011", "RS49", "0001193125-11-282948", "6-K", "RS50", "0001309014-11-000683"),
              ("Q4 2011", "RS51", "0001193125-12-036012", "6-K", "RS52", "0001309014-12-000079"),
              ("Q1 2012", "RS54", "0001193125-12-183678", "EX-99.2", "RS55", "0001309014-12-000304"),
              ("Q2 2012", "RS56", "0001193125-12-315799", "6-K", "RS57", "0001309014-12-000459"),
              ("Q3 2012", "RS59", "0001193125-12-445622", "EX-99.2", "RS60", "0001309014-12-000682"),
              ("Q4 2012", "RS61", "0001193125-13-032050", "6-K", "RS62", "0001309014-13-000075"),
              ("Q1 2013", "RS65", "0001193125-13-194956", "EX-99.2", "RS66", "0001309014-13-000333"),
              ("Q2 2013", "RS67", "0001193125-13-314564", "6-K", "RS68", "0001309014-13-000537"),
              ("Q3 2013", "RS69", "0001193125-13-420129", "EX-99.2", "RS70", "0001309014-13-000727")]
NEWS = {"RS34": ("0001309014-10-000166", "discussions to acquire Arrow Energy (6-K)", "the first filing on Arrow Energy"),
        "RS37": ("0001309014-10-000367", "agreement to acquire East Resources (6-K)", "the first filing on East Resources"),
        "RS58": ("0001309014-12-000553", "acreage in Texas from Chesapeake Energy (6-K)", "the first filing on the Permian acreage"),
        "RS64": ("0001309014-13-000138", "agreement to acquire part of Repsol's LNG portfolio (6-K)", "the first filing on the Repsol LNG portfolio")}
for y, (sid, acc) in TWENTYF.items():
    P20[y], K[y] = path("shel", acc, "20-F__*.rows.txt"), sid
    add(sid, "shel", acc, f"{SH} FY{y} 20-F", P20[y], f"FY{y} history vintage: five-year data, statements, revenue by segment, production, risk factors; the production outlook")
PREL, PDIV, PNEWS = {}, {}, {}
for q, sid, acc, doc, dsid, dacc in PRINT_SPEC:
    PREL[q], PDIV[q] = path("shel", acc, f"{doc}__*.rows.txt"), path("shel", dacc, "6-K__*.rows.txt")
    add(sid, "shel", acc, f"{SH} {q} results (6-K{'' if doc == '6-K' else ', exhibit 99.2'})", PREL[q], f"{q} results, volumes, capital investment")
    add(dsid, "shel", dacc, f"{SH} {q} interim dividend (6-K)", PDIV[q], f"the {q} interim dividend per share")
    assert pub(sid) == pub(dsid), q               # results and dividend are announced the same day
for sid, (acc, title, sup) in NEWS.items():
    PNEWS[sid] = path("shel", acc, "6-K__*.rows.txt")
    add(sid, "shel", acc, f"{SH}, {title}", PNEWS[sid], sup)
assert all("2010-01-01" <= s["published"] <= END for s in SOURCES.values())

# ══════════════════════════════════════════════════════════════════
# 2. The listing and the prices, in each annual report's own tables
# ══════════════════════════════════════════════════════════════════
n0 = len(GAPS)
adr = {}
for y in YEARS:
    p = P20[y]
    assert "| RDS.A | RDS.B" in find(p, r"RDS\.A", r"^Ticker symbol Amsterdam")
    adr[y] = sentence(p, r"(One|Each) (Class )?A AD[RS] represents two (Class )?A (ordinary )?shares of €0\.07( each)?")
for y in YEARS:                                   # each year's range and year-end close from the latest report, each quarter from the report of its year
    v = last(row(P20[2012], str(y), 6, r"^ANNUAL SHARE PRICES"), 3)
    b = f"{y}-12-31"
    near((*hl(f"{y}-01-01", b), PX[max(d for d in DAYS if d <= b)][2]), v, y)
    if y > 2009:
        for k in range(4):
            v = row(P20[y], f"Q{k + 1}", 8, [r"^QUARTERLY SHARE PRICES", f"^{y}$"])[4:6]
            got = hl(f"{y}-{3 * k + 1:02d}-01", f"{y}-{3 * k + 3:02d}-31")
            if (y, k) == (2011, 3):               # the one range that differs, on one day (2011-10-27, the day of the Q3 2011 results)
                assert abs(got[1] - v[1]) < 0.055 and v[0] == 73.50 and round(got[0], 2) == 74.05
                assert [d for d in DAYS if "2011-10-01" <= d <= b and PX[d][0] > v[0] + 0.055] == ["2011-10-27"]
                continue
            near(got, v, (y, k))
gaps = GAPS[n0:]
F["ads_ratio"]["quotes_2010_2013"] = [{"source": K[y], "quote": adr[y]} for y in YEARS]
F["ads_ratio"]["price_checks_2010_2013"] = (f"{len(gaps)} annual and quarterly New York price ranges of the FY2010-FY2012 20-Fs (2009-2012) match Yahoo's highs, lows and year-end closes: "
                                            f"{sum(x < 0.011 for x in gaps)} within a cent, the widest gap ${max(gaps):.2f}; "
                                            "one more differs: Q4 2011, high $74.05 at Yahoo (one day, 2011-10-27, close $73.73) against $73.50 in the 20-F; Yahoo's bar is kept")

# ══════════════════════════════════════════════════════════════════
# 3. The annual figures of each new 20-F (IFRS, five years each)
# ══════════════════════════════════════════════════════════════════
SEL = r"^SELECTED FINANCIAL DATA$"
for y in YEARS:
    p, yrs = P20[y], range(y, y - 5, -1)
    e = (row(p, r"from continuing operations", 5, [SEL, r"^Diluted earnings per €0\.07 ordinary share"]) if y == 2009
         else row(p, r"Diluted earnings per €0\.07 ordinary share", 5, SEL))
    if y > 2009:
        sentence(p, r"All results are from continuing operations\.")
    for yy, a, b, c in zip(yrs, e, row(p, r"Revenue", 5, SEL), row(p, r"Diluted weighted average number of (Class )?A and B shares", 5, SEL)):
        EPSO[(y, yy, "IFRS")], REV[(y, yy, "IFRS")], SHO[(y, yy)] = a, b, c / 1e6

# ══════════════════════════════════════════════════════════════════
# 4. Prints: each results release (its own rows; per share on the ADR)
# ══════════════════════════════════════════════════════════════════
ORD = ["First", "Second", "Third", "Fourth"]
DIVS = r"Total (cash )?dividends (paid to shareholders|distributed)( during| in)? the {} quarter {} were (some )?\$\d+\.\d billion([^.]|\.\d)*\."
BOUGHT = r"(Some )?\d+\.\d million (Class [AB] )?shares(, equivalent to (some )?\$\d+\.\d billion,)? were bought back for cancellation([^.]|\.\d)*\."
PRINTS, DIVIDENDS, RAW_CAP = [], [], {}
for q, sid, acc, doc, dsid, dacc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    lines, t = text(p).split("\n"), norm(text(p))
    heads = [l for l in lines if re.fullmatch(r"(CONSOLIDATED )?STATEMENT OF INCOME\d?", l.strip())]
    assert heads, q
    after = "^" + re.escape(heads[-1].strip()) + "$"
    rev, pre, tax = (qrow(p, k, after) for k in (r"Revenue", r"Income before taxation", r"Taxation"))
    dil = [l for l in lines if re.fullmatch(r"DILUTED EARNINGS PER SHARE\d?", l.strip())]
    eps = (qrow(p, r"Earnings per share( \(\$\))?", "^" + re.escape(dil[-1].strip()) + "$") if dil
           else qrow(p, r"Diluted earnings per share( \(\$\))?", [after, r"^EARNINGS PER SHARE"]))
    ce = qrow(p, r"Basic CCS earnings per share \(\$\)")
    item = qrow(p, r"CCS earnings impact|Less: Identified items\d?")
    oil = qrow(p, r"Oil [Pp]roducts sales volumes \(thousand b/d\)")
    chem = qrow(p, r"Chemicals sales volumes \(thousand tonnes\)")
    dsh = qrow(p, r"Diluted earnings per share", r"^Weighted average number of shares as the basis for")
    cash = row(p, r"Cash and cash equivalents", (2, 3))
    o = ORD[nq - 1]
    prod_s = sentence(p, o + rf" quarter {fy} production was [\d,]+ thousand boe/d compared (to|with) [\d,]+ thousand boe/d a year ago(, an increase of \d+%)?\.")
    prod = [num(x) for x in re.findall(r"([\d,]+) thousand boe/d", prod_s)]
    pubd, filed = dated("shel", acc)
    d = dt.date.fromisoformat(pubd)
    relday = f"{MONTH[d.month]} {d.day}, {d.year}"
    if q != "Q1 2012":                            # that exhibit carries no date of its own; its cover does
        quote(p, relday)
    m1, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    no, ny = ORD[nq % 4], fy + (nq == 4)
    nx = re.search(rf"{no} quarter {ny} results and {no.lower()} quarter {ny} dividend,? are scheduled to be announced on ([A-Z][a-z]+ \d+, \d{{4}})", t)
    quote(p, nx.group(0))
    # the dividend per ordinary share, in the announcement of the same day; two to one ADR
    dq = re.search(r"interim dividend in respect of the (first|second|third|fourth) quarter (?:of )?(20\d\d) of US\$(0\.\d\d) per A (?:and B )?ordinary share", norm(text(PDIV[q])))
    quote(PDIV[q], dq.group(0))
    assert (dq.group(1), int(dq.group(2))) == (o.lower(), fy), q
    rate = round(float(dq.group(3)) * RATIO, 2)
    DIVIDENDS.append({"published": pub(dsid), "source": dsid, "quarterly": rate,
                      "note": f"${dq.group(3)} per ordinary share, ${rate:.2f} per ADR for {q} (interim dividend announcement of the same day as the results)"})
    cap = re.search(rf"Capital investment for the {o.lower()} quarter {fy} was (?:some )?(\$\d+\.\d billion)", t)
    if cap:
        quote(p, cap.group(0))
        cap_note = cap.group(1)
    else:                                         # the release gives the net figure by segment only
        up, dn = qrow(p, r"Upstream net capital investment"), qrow(p, r"Downstream net capital investment")
        cap_note = f"Upstream ${up[0]:,.0f}M vs ${up[1]:,.0f}M, Downstream ${dn[0]:,.0f}M vs ${dn[1]:,.0f}M"
    ret = sentence(p, DIVS.format(o.lower(), fy))
    b = re.search(BOUGHT, t)
    if b:
        ret += "' '" + quote(p, b.group(0))
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"announced {relday}; 6-K accepted {filed.split(' ', 1)[1]}", "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[nq - 1]}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": prod[0], "oe_prior_kbd": prod[1],
                 "pps_kbd": oil[0], "pps_prior_kbd": oil[1], "chem_kt": chem[0], "chem_prior_kt": chem[1]},
         "sales_note": f"revenue ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before taxation ${pre[0]:,.0f}M vs {'-' if pre[1] < 0 else ''}${abs(pre[1]):,.0f}M",
         "production_note": prod_s, "eps_q": round(eps[0] * RATIO, 2), "eps_q_prior": round(eps[1] * RATIO, 2),
         "eps_note": (f"diluted EPS {usd(eps[0])} vs {usd(eps[1])} per ordinary share, two to one ADR; shown only: on the company's current-cost-of-supplies basis "
                      f"{usd(ce[0])} vs {usd(ce[1])} (basic), and identified items of {'-' if item[0] < 0 else '+'}${abs(item[0]):,.0f}M in it"),
         "diluted_shares_m": round(dsh[0] / RATIO, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_note": cap_note,
         "next_print": f"Q{nq % 4 + 1} {ny} results (scheduled for {nx.group(1)})", "cash_return_text": f"'{ret}'",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m1, 2), "pretax_margin_bp": round((m1 - m0) * 100, 1),
         "production_pct": pct(prod[1], prod[0]), "product_sales_pct": pct(oil[1], oil[0]), "chemical_sales_pct": pct(chem[1], chem[0])}
    if not cap:                                   # the builder's own label is "Capital investment"
        P["capex_name"] = "Net capital investment"
    if nq == 4:
        fr, fp, ft, fe = rev[2], pre[2], tax[2], eps[2]
        fo_s = sentence(p, rf"Full year {fy} production (was|increased by \d+% to) [\d,]+ thousand boe/d (compared (to|with)|from) [\d,]+ thousand boe/d (a year ago|for \d{{4}})\.")
        fo = [num(x) for x in re.findall(r"([\d,]+) thousand boe/d", fo_s)]
        lab = f"FY{fy % 100:02d}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": lab, "eps_normalized": round(fe[0] * RATIO, 2), "revenue_usd_b": fr[0] / 1000, "diluted_shares_m": round(dsh[2][0] / RATIO, 3),
            "normalization_note": f"{lab} ${fe[0] * RATIO:.2f}, twice the {q} release's diluted ${fe[0]:.2f} per ordinary share",
            "pretax_margin": round(fp[0] / fr[0] * 100, 2),
            "pretax_margin_note": f"{lab} income before taxation ${fp[0]:,.0f}M / revenue ${fr[0]:,.0f}M ({q} release)",
            "sales_growth": pct(fr[1], fr[0]), "production_pct": pct(fo[1], fo[0]),
            "production_note": f"{fo[0]:,.0f} thousand boe a day vs {fo[1]:,.0f}, {q} release",
            "tax_rate": round(ft[0] / fp[0], 4),
            "tax_note": f"{lab} effective rate: taxation ${ft[0]:,.0f}M / income before taxation ${fp[0]:,.0f}M"}
    PRINTS.append(P)
# each year-ago column against the year-ago release's own figure: the differences are listed, and each print keeps its own two columns
RECAST, ALL = [], OLD["prints"] + PRINTS
for i, p in enumerate(ALL):
    for o in ALL[:i]:
        if (o["fy"], o["q"]) == (p["fy"] - 1, p["q"]) and p in PRINTS:
            for k in ("rev_m", "pretax_m", "oe_kbd", "pps_kbd", "chem_kt"):
                k0 = k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")
                if o["raw"][k] != p["raw"][k0]:
                    RECAST.append([p["quarter"], k, o["raw"][k], p["raw"][k0]])
F["recast_comparatives"] = {"note": "a release's year-ago column that differs from the year-ago release: [quarter, field, first reported, as compared]; each print keeps its own release's two columns",
                            "rows": RECAST}

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one
# ══════════════════════════════════════════════════════════════════
WHO = r"Shell is one of the world’s largest independent oil and gas companies in terms of market capitalisation, operating cash flow and oil and gas production\."
PRICES = {2009: r"Shell’s operating results and financial condition are exposed to fluctuating prices of crude oil, natural gas, oil products and chemicals\.",
          2010: r"Our operating results and financial condition are exposed to fluctuating prices of crude oil, natural gas, oil products and chemicals\.",
          2012: r"We are exposed to fluctuating prices of crude oil, natural gas, oil products and chemicals\."}
PRICES[2011] = PRICES[2010]
RIVALS = r"We face (significant )?competition in each of our businesses\. While we (try|seek) to differentiate our products, many of them are competing in commodity-type markets\."
CLIMATE = r"Rising climate change concerns could lead to additional regulatory measures that may result in project delays and higher costs\."
OUTLOOK = {2009: (r"Oil and gas production is expected to average 3\.5 million boe/d in 2012, compared to 3\.1 million boe/d in 2009, an increase of 11%, and with confidence of further growth to 2014\.", 2010),
           2010: (r"Oil and gas production is expected to average 3\.5 million boe/d in 2012, compared with 3\.3 million boe/d in 2010\.", 2011),
           2011: (r"In Upstream we have the potential to reach an average production of some 4\.0 million boe/d in 2017-2018, compared with 3\.2 million boe/d in 2011\.", 2012),
           2012: (r"In Upstream we have the potential to reach an average production of some 4\.0 million boe/d in 2017-2018, compared with 3\.3 million boe/d in 2012\.", 2013)}
VINTAGES, GUIDES = [], []
for v in YEARS:
    p, yrs = P20[v], range(v - 9, v + 1)
    assert not re.search(r"(?i)cyclical|commodity business|\bcloud\b", text(p)), (v, "a word the kind or the CLOUD reading rests on")
    e, r = {y: eps_of(y, v) for y in yrs}, {y: rev_of(y, v) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs if y >= 2001}
    stm, cfh = r"(?i)^CONSOLIDATED STATEMENT OF INCOME \| \$ million$", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS \| \$ million$"
    y3 = lambda lab, a: last(row(p, lab, (3, 4), a), 3)
    rv, pr, tx = y3(r"Revenue", stm), y3(r"Income before taxation", stm), y3(r"Taxation", stm)
    assert rv[0] == r[v][0]
    ocf, cap = y3(r"Net cash from operating activities", cfh)[0], -y3(r"Capital expenditure", cfh)[0]
    paid, bb = -y3(r"Royal Dutch Shell plc shareholders", cfh)[0], -y3(r"Repurchases of shares", cfh)[0]
    seg = []
    for nm in ("Upstream", "Downstream"):
        a, b, _ = row(p, r"Third parties", 3, [r"^REVENUE BY BUSINESS SEGMENT", f"^{nm}$"])
        seg.append([nm, a / 1000, pct(b, a)])
    if v == 2012:
        ps = sentence(p, r"In 2012, production was 3,262 thousand boe/d compared with 3,215 thousand boe/d in 2011\.")
        prod = [num(x) for x in re.findall(r"([\d,]+) thousand boe/d", ps)]
    else:
        prod = row(p, r"Oil and gas production available for sale \(thousand boe/d\)", 3)
    who, ck, rk, cl = (sentence(p, x) for x in (WHO, PRICES[v], RIVALS, CLIMATE))
    note = ("diluted EPS from continuing operations before accounting changes, on the Class A ADR (two ordinary shares; one Royal Dutch share before the 2005 "
            "unification), each year from the latest annual report that gives it: IFRS from 2004, US GAAP before; "
            + (f"2000 is 60% of the Group's income (${g['CONT04'][2000]:,.0f}M from continuing operations) over Royal Dutch's own diluted shares, as the filings give no dollar EPS on this basis; "
               if v == 2009 else "")
            + "current-cost-of-supplies figures are not used: they leave out the effect of price changes on inventory, which recurs")
    prev = [x for x in OLD["dividends"] + DIVIDENDS if x["published"] <= pub(K[v])][-1]
    lab = f"FY{v % 100:02d}"
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for dd in (e, r, s) for x in dd.values()} | ({"RS2"} if v == 2009 else set()), key=lambda x: -int(x[2:])))),
        "company": "Royal Dutch Shell plc", "exchange": "NYSE", "listed_symbol": "RDS.A", "fy_label": lab, "kind": "DURABLE",
        "why": (f"'{who}'; '{ck}' '{rk}'; and among its risk factors '{cl}' (its own FY{v} 20-F); the report calls neither the business cyclical nor itself a "
                "commodity business, though prices move its earnings; no disruption theme is live for an oil and gas producer, so the climate wording stays here"),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pr[0] / rv[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"{lab} income before taxation ${pr[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{v} 20-F)",
        "prev_fy_sales_growth": pct(rv[1], rv[0]), "prev_fy_production_pct": pct(prod[1], prod[0]),
        "prev_fy_production_note": f"{prod[0]:,.0f} thousand boe a day available for sale vs {prod[1]:,.0f}, FY{v} 20-F",
        "tax_rate": round(tx[0] / pr[0], 4),
        "tax_note": f"{lab} effective rate: taxation ${tx[0]:,.0f}M / income before taxation ${pr[0]:,.0f}M (FY{v} 20-F)",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": lab, "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditure ${cap:,.0f}M",
        "cash_return_text": f"{f'${bb:,.0f}M of' if bb else 'no'} share repurchases and ${paid:,.0f}M of dividends paid in {lab}",
        "business_line": "oil and gas exploration and production (Upstream), refining, marketing and chemicals (Downstream)", "normalization": note,
        "groups": seg, "groups_basis": f"{lab} revenue from third parties by segment (FY{v} 20-F; corporate not shown)",
        "dividend_annual": round(prev["quarterly"] * 4, 2), "dividend_note": prev["note"], "dividend_published": prev["published"]})
    oq, fy = OUTLOOK[v]
    GUIDES.append({"fy": fy, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "production_quote": sentence(p, oq),
                   "note": "a level for a later year; the report gives no figure for the current one"})

# ══════════════════════════════════════════════════════════════════
# 6. Company matters, text only: the first filing that states each, then the latest statement until the next annual report
# ══════════════════════════════════════════════════════════════════
S = {q: (sid, PREL[q], f"{q} release") for q, sid, *_ in PRINT_SPEC}
S.update({y: (K[y], P20[y], f"FY{y} 20-F") for y in YEARS})
S.update({sid: (sid, PNEWS[sid], f"6-K of {pub(sid)}") for sid in NEWS})
MATTERS = []
for key, src, rx in [
        ("Arrow Energy", "RS34", r"it is participating in discussions to acquire Arrow Energy Limited \(Arrow\), excluding its international assets\."),
        ("Arrow Energy", 2009, r"This excludes any impact of the indicative offer to acquire Arrow Energy Limited\."),
        ("Cosan joint venture", 2009, r"In early 2010 we announced our intention to form a \$12 billion joint venture with Cosan in Brazil for the production, supply, distribution and retailing of ethanol-based transport fuels\."),
        ("Arrow Energy", "Q1 2010", r"In Australia, Shell has entered into an agreement \(Shell share 50%\) with Arrow Energy Limited \(Arrow\) for the proposed acquisition, together with our partner PetroChina, of all of the shares in Arrow, representing a total consideration of some \$3\.2 billion\."),
        ("East Resources", "RS37", r"Shell has agreed to acquire subsidiaries which own substantially all of the business of East Resources, Inc \(“East Resources”\) for a cash consideration of \$4\.7 billion"),
        ("Arrow Energy", "Q3 2010", r"Shell and PetroChina announced the successful completion of their joint acquisition of the Australian coal seam gas company, Arrow Energy Limited\."),
        ("East Resources", "Q3 2010", r"Net capital investment for the quarter was \$10\.3 billion, including the business acquisition of East Resources, Inc\. in the USA and the joint acquisition of Arrow Energy Limited in Australia\."),
        ("East Resources", 2010, r"In the USA we acquired the majority of assets held by East Resources for a cash consideration of \$4\.5 billion\."),
        ("Cosan joint venture", 2010, r"We also signed binding agreements with Cosan to form a marketing and biofuels joint venture in Brazil\."),
        ("Cosan joint venture", "Q2 2011", r"In Brazil, Shell and Cosan launched a multi-billion dollar joint venture named Raízen \(Shell interest 50%\) for the production of ethanol, sugar and power, and the supply, distribution and retail of transportation fuels\."),
        ("Permian acreage", "RS58", r"it acquired acreage in Texas from Chesapeake Energy in a further step to build a leading portfolio of shale assets rich in oil and natural gas liquids\."),
        ("Permian acreage", "Q3 2012", r"In the United States, Shell agreed to acquire 618 thousand net acres \(equivalent to some 2,500 square kilometres\) in the Permian basin in West Texas from Chesapeake Energy for a consideration of some \$1\.9 billion\."),
        ("LNG portfolio of Repsol", "RS64", r"today agreeing to acquire part of Repsol S\.A’s \(“Repsol”\) LNG portfolio outside of North America, including supply positions in Peru and Trinidad & Tobago, for a cash consideration of \$4\.4 billion\."),
        ("LNG portfolio of Repsol", 2012, r"In February 2013, we agreed to acquire part of Repsol S\.A\.’s [^.]*\."),
        ("shale impairments", "Q2 2013", r"Upstream earnings included a net charge of \$1,845 million, including impairments of \$2,071 million, predominantly related to liquids-rich shales properties in North America, reflecting the latest insights from exploration and appraisal drilling results and production information\."),
        ("LNG portfolio of Repsol", "Q3 2013", r"These estimates include some \$10 billion of announced acquisitions, including the impact of the agreement to acquire part of Repsol’s LNG portfolio, our pre-emption for an additional interest in the BC-10 project and the entry into the Libra discovery, both in deepwater in Brazil\.")]:
    sid, p, doc = S[src]
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, rx)})
MATTERS.sort(key=lambda m: m["published"])
# the CLOUD reading: no filing downloaded for the range contains the word
read = [f for f in glob.glob(os.path.join(D, "shel", "other", "*", "*.rows.txt")) if "2010-01-01" <= g["ROWS"]["shel"][os.path.basename(os.path.dirname(f))][1][:10] <= "2013-12-31"]
assert read and not [f for f in read if re.search(r"(?i)\bcloud", text(f))]

SRC = {**OLD["sources"], **SOURCES}
assert len(SRC) == len(OLD["sources"]) + len(SOURCES)
F["sources"] = dict(sorted(SRC.items(), key=lambda kv: (kv[1]["published"], int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVIDENDS
F["company_matters"] = MATTERS
used = {x for h in VINTAGES for x in h["sources"]} | {x["source"] for k in ("prints", "dividends", "guides", "company_matters") for x in F[k]}
assert set(SOURCES) <= used, set(SOURCES) - used
for k in ("history_vintages", "prints", "guides", "dividends"):           # the older facts stand unchanged, in front
    assert F[k][:len(OLD[k])] == OLD[k] and all(a["published"] <= b["published"] for a, b in zip(F[k], F[k][1:])), k
assert F["rule_t"] == OLD["rule_t"] and all(F["sources"][k] == s for k, s in OLD["sources"].items())
blob = dump(F)
with open(os.path.join(D, "checklist_shel_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == blob
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(blob)
print(OUT, len(SOURCES), "new sources,", sum(map(len, g["CHECKLIST"].values())), "strings;", F["ads_ratio"]["price_checks_2010_2013"])
for x in RECAST:
    print("recast", *x)
