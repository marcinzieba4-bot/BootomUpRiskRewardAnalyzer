#!/usr/bin/env python3
"""
Extend retro/facts/SHEL.json (Royal Dutch Shell plc, NYSE: RDS.A, CIK 1306965) with 2014-2017 from the filings' converted rows.

    python3 -I retro/generators/shel/gen_shel_2014.py DIR [--check]

DIR is the download directory of gen_shel.py and gen_shel_2010.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2014-01-01 --to 2017-12-31 --forms 20-F 20-F/A 6-K 6-K/A
gen_shel_2010.py is run in memory up to its output, so every fact of 2008-2013 is read again from its filing, and the result must be the
committed 2008-2013 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its own
labelled row, every rate computed, every quoted sentence asserted in its own filing, DIR/checklist_shel_2014.json written for
retro/tools/verbatim.py. No filing accepted after 2017-12-31 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "341f3df822299f91f1ad52e7fe5ba6f73e2d7a7e685f8ffcc4d85e36a9c589eb"
END = "2017-12-31"
with open(os.path.join(HERE, "gen_shel_2010.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("blob = dump(F)\n")
g0 = {"__file__": os.path.join(HERE, "gen_shel_2010.py"), "__name__": "gen_shel_2010"}
exec(compile(_head, g0["__file__"], "exec"), g0)
g, dump, OLD = g0["g"], g0["dump"], g0["F"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT, RATIO = g["D"], g["CHECK"], g["OUT"], g["RATIO"]
g["CHECKLIST"].clear()                            # the checklist of this range only
SOURCES = {}
g["SOURCES"] = SOURCES                            # add() fills it with this range's sources
(dated, path, text, norm, quote, sentence, num, find, row, pct, usd, add, SH, MONTH, P20, K, EPSO, REV, SHO, PX, DAYS, hl, near, GAPS) = (g[k] for k in (
    "dated", "path", "text", "norm", "quote", "sentence", "num", "find", "row", "pct", "usd", "add", "SH", "MONTH", "P20", "K", "EPSO", "REV",
    "SHO", "PX", "DAYS", "hl", "near", "GAPS"))
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]


def qrow(p, label, after=None, nth=0):
    """gen_shel.py's reader of a release's row (quarter, year-ago quarter, year to date), without the definition column of 2017 ('B', 'Note 2')."""
    cs = [c.strip() for c in find(p, label, after, nth).split("|")]
    i = next(k for k, c in enumerate(cs) if re.fullmatch(label, c))
    cs = cs[:i + 1] + [c for c in cs[i + 1:] if not re.fullmatch(r"[A-Z]|Note \d+", c)]
    a = [num(c) for c in (cs[1:4] if i == 0 else cs[:3])]
    return a[0], a[2], [] if i == 0 else [num(c) for c in cs[i + 1:i + 3]]


last = lambda v, n: v[-n:]                        # a statement row may carry a note number before its years

# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered from RS71 by the day they became public
# ══════════════════════════════════════════════════════════════════
YEARS = (2013, 2014, 2015, 2016)
TWENTYF = {2013: "0001193125-14-096790", 2014: "0001193125-15-088212", 2015: "0001193125-16-499117", 2016: "0001564590-17-003822"}
# quarter: (results accession, file, dividend accession)
PRINT_SPEC = [("Q4 2013", "0001193125-14-027679", "6-K", "0001309014-14-000070"),
              ("Q1 2014", "0001193125-14-169372", "EX-99.2", "0001309014-14-000291"),
              ("Q2 2014", "0001193125-14-288443", "6-K", "0001309014-14-000499"),
              ("Q3 2014", "0001193125-14-388949", "EX-99.2", "0001309014-14-000700"),
              ("Q4 2014", "0001193125-15-024615", "6-K", "0001309014-15-000071"),
              ("Q1 2015", "0001193125-15-159945", "EX-99.2", "0001309014-15-000319"),
              ("Q2 2015", "0001193125-15-269426", "EX-99.2", "0001309014-15-000507"),
              ("Q3 2015", "0001193125-15-357517", "EX-99.2", "0001193125-15-357240"),
              ("Q4 2015", "0001193125-16-450121", "EX-99.2", "0001193125-16-450147"),
              ("Q1 2016", "0001193125-16-576437", "EX-99.2", "0001193125-16-576278"),
              ("Q2 2016", "0001193125-16-661659", "EX-99.2", "0001193125-16-661422"),
              ("Q3 2016", "0001193125-16-754811", "EX-99.2", "0001193125-16-754591"),
              ("Q4 2016", "0001193125-17-028501", "EX-99.2", "0001193125-17-028329"),
              ("Q1 2017", "0001193125-17-157813", "EX-99.2", "0001193125-17-157519"),
              ("Q2 2017", "0001193125-17-237776", "EX-99.2", "0001193125-17-237623"),
              ("Q3 2017", "0001193125-17-330541", "EX-99.2", "0001193125-17-330479")]
# the correction of the Q4 2014 results: the notice of 2015-01-30 (earnings per share only) and the amended report
NOTICE, AMENDED = "0001309014-15-000078", "0001193125-15-029170"
NEWS = {"repsol": ("0001309014-14-000008", "completion of the purchase of Repsol's LNG portfolio (6-K)"),
        "update13": ("0001309014-14-000039", "update on the fourth quarter 2013 results (6-K)"),
        "ceo14": ("0001309014-14-000072", "priorities of the new chief executive (6-K)"),
        "scrip14": ("0001309014-14-000355", "cancellation of the Scrip Dividend Programme (6-K)"),
        "woodside": ("0001309014-14-000417", "sale of shares in Woodside (6-K)"),
        "midstream": ("0001309014-14-000421", "registration of Shell Midstream Partners' offering (6-K)"),
        "woodside_vote": ("0001309014-14-000505", "Woodside shareholders' vote on the buy-back (6-K)"),
        "ceo15": ("0001309014-15-000072", "update on 2014 performance and 2015 priorities (6-K)"),
        "bg": ("0001309014-15-000261", "recommended cash and share offer for BG Group (6-K)"),
        "ceo15h": ("0001309014-15-000506", "planning for a prolonged downturn (6-K)"),
        "alaska": ("0001193125-15-330204", "update on Alaska exploration (6-K)"),
        "carmon": ("0001193125-15-355809", "halt of the Carmon Creek project (6-K)"),
        "day15": ("0001193125-15-365218", "management day of November 2015 (6-K)"),
        "mofcom": ("0001193125-15-402127", "Chinese clearance of the BG combination (6-K)"),
        "update15": ("0001193125-16-433086", "update on the fourth quarter and full year 2015 results (6-K)"),
        "bgdone": ("0001193125-16-463741", "scheme of arrangement for BG becomes effective (6-K)"),
        "day16": ("0001193125-16-614917", "strategy update of June 2016 (6-K)"),
        "sands": ("0001193125-17-075690", "sale of oil sands interests in Canada (6-K)"),
        "woodside17": ("0001193125-17-340386", "sale of part of the stake in Woodside (6-K)"),
        "day17": ("0001193125-17-353195", "management day of November 2017 (6-K)")}
want = []                                         # (acceptance time, accession, title, path, supports, keys)
acc_time = lambda acc: g["ROWS"]["shel"][acc][1]
PREL, PDIV, PNEWS, SID = {}, {}, {}, {}
for y, acc in TWENTYF.items():
    P20[y] = path("shel", acc, "20-F__*.rows.txt")
    want.append((acc, f"{SH} FY{y} 20-F", P20[y], f"FY{y} history vintage: five-year data, statements, revenue by segment, production, risk factors", ("20-F", y)))
for q, acc, doc, dacc in PRINT_SPEC:
    PREL[q], PDIV[q] = path("shel", acc, f"{doc}__*.rows.txt"), path("shel", dacc, "6-K__*.rows.txt")
    want.append((acc, f"{SH} {q} results (6-K{'' if doc == '6-K' else ', exhibit 99.2'})", PREL[q], f"{q} results, volumes, capital investment", ("results", q)))
    want.append((dacc, f"{SH} {q} interim dividend (6-K)", PDIV[q], f"the {q} interim dividend per share", ("dividend", q)))
P_NOTICE, P_AMENDED = path("shel", NOTICE, "6-K__*.rows.txt"), path("shel", AMENDED, "6-K_A__*.rows.txt")
want.append((NOTICE, f"{SH}, correction of the Q4 2014 results (6-K)", P_NOTICE, "corrected Q4 and full-year 2014 income and earnings per share", ("notice", 0)))
want.append((AMENDED, f"{SH} Q4 2014 results as amended (6-K/A)", P_AMENDED, "Q4 2014 results with the corrected statements", ("amended", 0)))
for k, (acc, title) in NEWS.items():
    PNEWS[k] = path("shel", acc, "6-K__*.rows.txt")
    want.append((acc, f"{SH}, {title}", PNEWS[k], "company matters, text only", ("news", k)))
want.sort(key=lambda w: (dated("shel", w[0])[0], acc_time(w[0])))
for i, (acc, title, p, sup, key) in enumerate(want):
    SID[key] = f"RS{71 + i}"
    add(SID[key], "shel", acc, title, p, sup)
pub = lambda sid: SOURCES[sid]["published"]
for y in YEARS:
    K[y] = SID[("20-F", y)]
for q, *_ in PRINT_SPEC:
    assert pub(SID[("results", q)]) == pub(SID[("dividend", q)]), q           # results and dividend are announced the same day
assert all("2014-01-01" <= s["published"] <= END for s in SOURCES.values())
assert (pub(SID[("results", "Q4 2014")]), pub(SID[("notice", 0)]), pub(SID[("amended", 0)])) == ("2015-01-29", "2015-01-30", "2015-02-02")

# ══════════════════════════════════════════════════════════════════
# 2. The listing and the prices, in each annual report's own tables
# ══════════════════════════════════════════════════════════════════
n0 = len(GAPS)
adr = {}
for y in YEARS:
    p = P20[y]
    assert "| RDS.A | RDS.B" in find(p, r"RDS\.A", r"^Ticker symbol Amsterdam")
    adr[y] = sentence(p, r"Each ADS represents two €0\.07 shares of Royal Dutch Shell plc deposited under the agreement\.")
DIFF = []
for y in YEARS:
    v = last(row(P20[2016], str(y), 6, r"(?i)^ANNUAL SHARE PRICES"), 3)
    b = f"{y}-12-31"
    near((*hl(f"{y}-01-01", b), PX[max(d for d in DAYS if d <= b)][2]), v, y)
    for k in range(4):
        v = row(P20[y], f"Q{k + 1}", 8, [r"(?i)^QUARTERLY SHARE PRICES", f"^{y}$"])[4:6]
        near(hl(f"{y}-{3 * k + 1:02d}-01", f"{y}-{3 * k + 3:02d}-31"), v, (y, k))
gaps = GAPS[n0:]
F["ads_ratio"]["quotes_2014_2017"] = [{"source": K[y], "quote": adr[y]} for y in YEARS]
F["ads_ratio"]["price_checks_2014_2017"] = (f"{len(gaps)} annual and quarterly New York price ranges of the FY2013-FY2016 20-Fs (2013-2016) match Yahoo's highs, lows and year-end closes: "
                                            f"{sum(x < 0.011 for x in gaps)} within a cent, the widest gap ${max(gaps):.2f}")

# ══════════════════════════════════════════════════════════════════
# 3. The annual figures of each new 20-F (IFRS, five years each)
# ══════════════════════════════════════════════════════════════════
SEL = r"^SELECTED FINANCIAL DATA$"
for y in YEARS:
    p, yrs = P20[y], range(y, y - 5, -1)
    for yy, a, b, c in zip(yrs, row(p, r"Diluted earnings per €0\.07 ordinary share", 5, SEL), row(p, r"Revenue", 5, SEL),
                           row(p, r"Diluted weighted average number of A and B shares", 5, SEL)):
        EPSO[(y, yy, "IFRS")], REV[(y, yy, "IFRS")], SHO[(y, yy)] = a, b, (c / 1e6 if y <= 2014 else c)
# the one restated year: 2012 on the revised IAS 19, first printed for the full year in the Q4 2013 release's and the FY2013 20-F's comparatives
RESTATED = [(y, yy, EPSO[(y - 1, yy, "IFRS")], EPSO[(y, yy, "IFRS")]) for y in YEARS for yy in range(y - 1, y - 5, -1)
            if EPSO[(y - 1, yy, "IFRS")] != EPSO[(y, yy, "IFRS")]]
assert RESTATED == [(2013, 2012, 4.24, 4.26), (2013, 2011, 4.97, 4.96)], RESTATED

# ══════════════════════════════════════════════════════════════════
# 4. Prints: each results release (its own rows; per share on the ADR)
# ══════════════════════════════════════════════════════════════════
ORD = ["First", "Second", "Third", "Fourth"]
DIVS = (r"(Total (cash )?dividends (paid to shareholders|distributed)|Cash dividends paid)( to Royal Dutch Shell plc shareholders| to shareholders)?( during| in)? the "
        r"({} quarter {}|quarter) (were|was) (some )?\$\d+\.\d billion([^.]|\.\d)*\.")
BOUGHT = r"(During the \w+ quarter )?(some )?\d+\.\d million (Class [AB] |[AB] )?shares were bought back for cancellation([^.]|\.\d)*\."
S0, C = r"(?i)^CONSOLIDATED STATEMENT OF INCOME$", {}


def read_print(q, p, sid, acc, dsid, pubd):
    nq, fy = int(q[1]), int(q[3:])
    t, o = norm(text(p)), ORD[nq - 1]
    rev, pre, tax = (qrow(p, k, S0) for k in (r"Revenue(1,2|1|2)?", r"Income(/\(loss\))? before taxation", r"Taxation( charge/\(credit\))?\d?"))
    eps = qrow(p, r"Diluted earnings per share( \(\$\))?\d?", S0)
    ce = qrow(p, r"Basic CCS earnings per share \(\$\)")
    item = qrow(p, r"(Less: |Of which: )?Identified items(\d(,\d)?)?")
    oil = qrow(p, r"Oil products sales volumes \(thousand b/d\)")
    chem = qrow(p, r"Chemicals sales volumes \(thousand tonnes\)")
    if (fy, nq) >= (2016, 1):
        dsh = qrow(p, r"Diluted earnings per share \(million\)")
    else:
        dsh = qrow(p, r"Diluted earnings per share", [S0, r"^Diluted earnings per share|\| Diluted earnings per share"])
    cash = row(p, r"Cash and cash equivalents\d?", (2, 3))
    PROD, own = r"Total production available for sale \(thousand boe/d\)", False
    if fy == 2016:                                # two production segments from the Q1 2016 release: the group figure stands in a sentence, the year-ago one is their sum
        a, b = qrow(p, PROD), qrow(p, PROD, nth=1)
        prod = (a[0] + b[0], a[1] + b[1])
        py = [x + y for x, y in zip(a[2], b[2])]
        prod_s = sentence(p, rf"Oil and gas production for the {o.lower()} quarter 2016 was {prod[0]:,.0f} thousand boe/d, an increase of \d+% compared with the {o.lower()} quarter 2015\.")
        assert round((prod[0] / prod[1] - 1) * 100) == int(re.search(r"increase of (\d+)%", prod_s).group(1)), q
        if nq == 4:
            fo_s = sentence(p, rf"Full year 2016 oil and gas production was {py[0]:,.0f} thousand boe/d, an increase of \d+% compared with 2015\.")
            assert round((py[0] / py[1] - 1) * 100) == int(re.search(r"increase of (\d+)%", fo_s).group(1))
            fo = py
    elif fy == 2017:                              # a group row again, no sentence
        a = qrow(p, PROD)
        prod, own = a[:2], True
        prod_s = f"{prod[0]:,.0f} thousand boe a day available for sale against {prod[1]:,.0f} a year earlier"
    else:
        prod_s = sentence(p, o + rf" quarter {fy} production was [\d,]+ thousand boe/d compared with [\d,]+ thousand boe/d a year ago\.")
        prod = [num(x) for x in re.findall(r"([\d,]+) thousand boe/d", prod_s)]
        assert tuple(prod) == qrow(p, PROD)[:2], q
        if nq == 4:
            fo_s = sentence(p, rf"Full year {fy} production was [\d,]+ thousand boe/d compared with [\d,]+ thousand boe/d in {fy - 1}\.")
            fo = [num(x) for x in re.findall(r"([\d,]+) thousand boe/d", fo_s)]
    d = dt.date.fromisoformat(pubd)
    relday = f"{MONTH[d.month]} {d.day}, {d.year}"
    m1, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    no, ny = ORD[nq % 4], fy + (nq == 4)
    nx = re.search(rf"{no} quarter {ny} results and (?:{no.lower()} quarter {ny} dividend,?|dividends) are scheduled to be announced on ([A-Z][a-z]+ \d+, \d{{4}})", t)
    assert nx or q in ("Q1 2017", "Q2 2017"), q       # those two releases name no date for the next one
    if nx:
        quote(p, nx.group(0))
    cap = re.search(rf"Capital investment (?:for the {o.lower()} quarter {fy} )?was (?:some )?(\$\d+\.\d billion)(?: for the {o.lower()} quarter {fy})?", t)
    if fy == 2017:
        c = qrow(p, r"Capital investment\d?")
        cap_note = f"${c[0]:,.0f}M vs ${c[1]:,.0f}M"
    else:
        quote(p, cap.group(0))
        assert str(fy) in cap.group(0), (q, cap.group(0))
        cap_note = cap.group(1)
        if q == "Q1 2016":
            quote(p, "including $52.9 billion related to the acquisition of BG Group plc")
            cap_note += " including $52.9 billion for BG Group"
    ret = sentence(p, DIVS.format(o.lower(), fy))
    b = re.search(BOUGHT, t)
    if b:
        ret += "' '" + quote(p, b.group(0))
    usdm = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"announced {relday}; 6-K accepted {dated('shel', acc)[1].split(' ', 1)[1]}",
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[nq - 1]}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": prod[0], "oe_prior_kbd": prod[1],
                 "pps_kbd": oil[0], "pps_prior_kbd": oil[1], "chem_kt": chem[0], "chem_prior_kt": chem[1]},
         "sales_note": f"revenue ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before taxation {usdm(pre[0])} vs {usdm(pre[1])}",
         "production_note": prod_s, "eps_q": round(eps[0] * RATIO, 2), "eps_q_prior": round(eps[1] * RATIO, 2),
         "eps_note": (f"diluted EPS {usd(eps[0])} vs {usd(eps[1])} per ordinary share, two to one ADR; shown only: on the company's current-cost-of-supplies basis "
                      f"{usd(ce[0])} vs {usd(ce[1])} (basic), and identified items of {'-' if item[0] < 0 else '+'}${abs(item[0]):,.0f}M in it"),
         "diluted_shares_m": round(dsh[0] / RATIO, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_note": cap_note,
         "next_print": f"Q{nq % 4 + 1} {ny} results" + (f" (scheduled for {nx.group(1)})" if nx else ""), "cash_return_text": f"'{ret}'",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m1, 2), "pretax_margin_bp": round((m1 - m0) * 100, 1),
         "production_pct": pct(prod[1], prod[0]), "product_sales_pct": pct(oil[1], oil[0]), "chemical_sales_pct": pct(chem[1], chem[0])}
    if own:
        P["production_own_words"] = True          # the builder prints it without quotation marks
    if nq == 4:
        fr, fp, ft, fe, fi = rev[2], pre[2], tax[2], eps[2], item[2]
        lab = f"FY{fy % 100:02d}"
        ni = qrow(p, r"(Income|CCS earnings)(/\(loss\))? attributable to (Royal Dutch Shell plc )?shareholders")[2]
        C[fy] = (ni[0], fi[0], fe[0], dsh[2][0])
        # the test of a distorted year (the AAPL FY2002 rule): listed one-offs above net income, reported EPS under half the figure without them
        out = -fi[0] > ni[0] and fe[0] < (ni[0] - fi[0]) / dsh[2][0] / 2
        assert out == (fy == 2015), (fy, C[fy])
        ccs_ex = qrow(p, r"Basic CCS earnings per share excl\. identified items\d? \(\$\)")[2][0]
        P["fy_actual"] = {
            "fy": fy, "fy_label": lab, "eps_normalized": None if out else round(fe[0] * RATIO, 2), "revenue_usd_b": fr[0] / 1000, "diluted_shares_m": round(dsh[2][0] / RATIO, 3),
            "normalization_note": (f"{lab} is excluded" if out else f"{lab} ${fe[0] * RATIO:.2f}, twice the {q} release's diluted ${fe[0]:.2f} per ordinary share"),
            "pretax_margin": round(fp[0] / fr[0] * 100, 2),
            "pretax_margin_note": f"{lab} income before taxation ${fp[0]:,.0f}M / revenue ${fr[0]:,.0f}M ({q} release)",
            "sales_growth": pct(fr[1], fr[0]), "production_pct": pct(fo[1], fo[0]),
            "production_note": f"{fo[0]:,.0f} thousand boe a day vs {fo[1]:,.0f}, {q} release",
            "tax_rate": round(ft[0] / fp[0], 4),
            "tax_note": f"{lab} effective rate: taxation {usdm(ft[0])} / income before taxation ${fp[0]:,.0f}M"}
        if q == "Q4 2013":                        # its 2012 column is the first full year on the revised IAS 19 (the XOM 2021-2023 encoding of a restated year)
            assert (fe[1], EPSO[(2012, 2012, "IFRS")]) == (4.26, 4.24) and "Revised IAS 19" in t
            P["fy_actual"]["restates"] = {"2012": round(fe[1] * RATIO, 2)}
            P["fy_actual"]["normalization_note"] += f"; 2012 ${fe[1] * RATIO:.2f}, as the same release restates it for the revised IAS 19"
        elif q != "Q4 2014":                      # no other release restates the year before (2014 against its corrected figure)
            assert fe[1] == EPSO[(fy - 1, fy - 1, "IFRS")], q
        if out:
            P["fy_actual"]["excluded_note"] = (
                f"distorted, reported ${fe[0] * RATIO:.2f} an ADR: the {q} release lists net charges of ${-fi[0]:,.0f}M in identified items against ${ni[0]:,.0f}M of income, "
                f"and gives no figure without only them (its ${ccs_ex:.2f} per ordinary share is on the current-cost-of-supplies basis)")
    return P


PRINTS, DIVIDENDS = [], []
for q, acc, doc, dacc in PRINT_SPEC:
    sid, dsid = SID[("results", q)], SID[("dividend", q)]
    P = read_print(q, PREL[q], sid, acc, dsid, pub(sid))
    # the dividend per ordinary share, in the announcement of the same day; two to one ADR
    dq = re.search(r"interim dividend in respect of the (first|second|third|fourth) quarter (?:of )?(20\d\d) of US\$(0\.\d\d) per A (?:and B )?ordinary share", norm(text(PDIV[q])))
    quote(PDIV[q], dq.group(0))
    assert (dq.group(1), int(dq.group(2))) == (ORD[P["q"] - 1].lower(), P["fy"]), q
    rate = round(float(dq.group(3)) * RATIO, 2)
    DIVIDENDS.append({"published": pub(dsid), "source": dsid, "quarterly": rate,
                      "note": f"${dq.group(3)} per ordinary share, ${rate:.2f} per ADR for {q} (interim dividend announcement of the same day as the results)"})
    PRINTS.append(P)
# the Q4 2014 results were corrected twice: earnings per share on 2015-01-30, every statement in the 6-K/A of 2015-02-02. Each correction is a fact
# of its own date nested in the print; the builder lays it over the print once it is public
P14 = next(p for p in PRINTS if p["quarter"] == "Q4 2014")
note = sentence(P_NOTICE, r"Basic earnings per share and diluted earnings per share both reduced from \$0\.12 per share to \$0\.09 per share in the fourth quarter 2014 and from \$2\.38 per share to \$2\.36 per share for the full year 2014\.")
sentence(P_NOTICE, r"a stock valuation error in its Downstream operations was discovered\.")
A14 = read_print("Q4 2014", P_AMENDED, SID[("amended", 0)], AMENDED, None, pub(SID[("amended", 0)]))
assert (P14["eps_q"], P14["fy_actual"]["eps_normalized"], A14["eps_q"], A14["fy_actual"]["eps_normalized"]) == (0.24, 4.76, 0.18, 4.72)
nsid, asid = SID[("notice", 0)], SID[("amended", 0)]
by = lambda s: f"; earnings per share as corrected on 2015-01-30 for a stock valuation error ({s})"
P14["corrected"] = [
    {"published": pub(nsid), "source": nsid, "eps_q": A14["eps_q"], "eps_note": A14["eps_note"] + by(nsid),
     "fy_actual": {"eps_normalized": A14["fy_actual"]["eps_normalized"], "normalization_note": "FY14 $4.72, twice the corrected diluted $2.36 per ordinary share (6-K of 2015-01-30)"}},
    {"published": pub(asid), "source": asid,
     **{k: A14[k] for k in A14 if k in ("raw", "eps_q", "sales_b", "sales_pct", "pretax_margin", "pretax_margin_bp", "production_pct",
                                                 "product_sales_pct", "chemical_sales_pct")},
     "pretax_margin_note": A14["pretax_margin_note"] + " (as amended on 2015-02-02)", "eps_note": A14["eps_note"] + by(asid),
     "fy_actual": {**{k: v for k, v in A14["fy_actual"].items() if v != P14["fy_actual"][k]},
                   "normalization_note": "FY14 $4.72, twice the amended Q4 2014 release's diluted $2.36 per ordinary share"}}]
same = {k for k in A14 if A14[k] == P14.get(k)}
assert set(A14) - same == {"published", "source", "release", "release_time", "raw", "pretax_margin_note", "eps_q", "eps_note", "pretax_margin", "pretax_margin_bp", "fy_actual"}, set(A14) - same

# each year-ago column against the year-ago release's own figure, the corrected one for Q4 2014: the differences are listed
RECAST, ALL = [], OLD["prints"] + PRINTS
for i, p in enumerate(ALL):
    for o in ALL[:i]:
        if (o["fy"], o["q"]) == (p["fy"] - 1, p["q"]) and p in PRINTS:
            o_raw = o["corrected"][-1]["raw"] if o.get("corrected") else o["raw"]
            for k in ("rev_m", "pretax_m", "oe_kbd", "pps_kbd", "chem_kt"):
                k0 = k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")
                if o_raw[k] != p["raw"][k0]:
                    RECAST.append([p["quarter"], k, o_raw[k], p["raw"][k0]])
F["recast_comparatives"]["rows"] += RECAST

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one; the energy-transition words of each report
# ══════════════════════════════════════════════════════════════════
WHO = {2013: r"Shell is one of the world’s largest independent oil and gas companies in terms of market capitalisation, operating cash flow and oil and gas production\.",
       2014: r"Shell is one of the world’s largest independent oil and gas companies in terms of market capitalisation, operating cash flow and production\.",
       2016: r"We explore for crude oil and natural gas worldwide, both in conventional fields and from sources such as tight rock, shale and coal formations\."}
WHO[2015] = WHO[2014]
PRICES = r"We are exposed to fluctuating prices of crude oil, natural gas, oil products and chemicals\."
RIVALS = r"We face competition in each of our businesses\. (While we|We) seek to differentiate our products[,;]( however,?)? many of them are competing in commodity-type markets\."
CLIMATE = {2013: r"Rising climate change concerns could lead to additional regulatory measures that may result in project delays and higher costs\.",
           2015: r"Rising climate change concerns have led and could lead to additional legal and/or regulatory measures which could result in project delays or cancellations, a decrease in demand for fossil fuels and additional compliance obligations, and therefore could adversely impact our costs and/or revenue\."}
CLIMATE[2014], CLIMATE[2016] = CLIMATE[2013], CLIMATE[2015]
RISK = {2014: r"If we are unable to find economically viable, as well as publicly acceptable, solutions that reduce our CO2 emissions for new and existing projects or products, we may experience additional costs, delayed projects, reduced production and reduced demand for hydrocarbons\.",
        2015: r"We also expect that GHG regulation will focus more on suppressing demand for fossil fuels\. This could result in lower revenue\."}
RISK[2016] = RISK[2015]
OFFER = {2014: r"Raízen, our joint venture in Brazil, produces ethanol from sugar cane, and manages a retail network\. With an annual production capacity of more than 2 billion litres, it is one of the largest biofuel producers in the world\.",
         2015: r"For example, we are now one of the world’s largest suppliers of low-carbon biofuel through our Raízen joint venture in Brazil, which produces ethanol from sugar cane\.",
         2016: r"We created a New Energies business in 2016 to further explore opportunities in alternative transport fuels, such as biofuels and hydrogen, along with new ways to connect energy producers and consumers[^.]*\."}
OFFER_S = {2014: "Raízen, its joint venture in Brazil, 'one of the largest biofuel producers in the world'", 2015: "low-carbon biofuel through Raízen, its joint venture in Brazil",
           2016: "the New Energies business created in 2016"}
WORDS = {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming"}
VINTAGES, EVENTS = [], []
for v in YEARS:
    p, yrs = P20[v], range(v - 9, v + 1)
    assert not re.search(r"(?i)cyclical|commodity business|commodity cycle|\bcloud|e-?commerce|online retail|\bamazon\b|\bstreaming\b", text(p)), (v, "a word the kind or a theme's reading rests on")
    gone = {2015: next(a["fy_actual"]["excluded_note"] for a in PRINTS if a["quarter"] == "Q4 2015")} if 2015 in yrs else {}
    e, r = {y: eps_of(y, v) for y in yrs if y not in gone}, {y: rev_of(y, v) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs}
    if v == 2016:                                 # the later report keeps the reported figure and names no other
        assert EPSO[(2016, 2015, "IFRS")] == EPSO[(2015, 2015, "IFRS")] == 0.30
    stm, cfh = r"(?i)^CONSOLIDATED STATEMENT OF INCOME \| \$ million$", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS \| \$ million$"
    y3 = lambda lab, a: last(row(p, lab, (3, 4), a), 3)
    rv, pr, tx = y3(r"Revenue", stm), y3(r"Income before taxation", stm), y3(r"Taxation( \(credit\)/charge| charge/\(credit\))?", stm)
    assert rv[0] == r[v][0]
    ocf = y3(r"(Net cash|Cash flow) from operating activities", cfh)[0]
    cap = -num(next(c for c in find(p, r"Capital expenditure( \[A\])?", cfh).split("|") if c.strip().startswith("(")))
    paid, bb = -y3(r"Royal Dutch Shell plc shareholders", cfh)[0], -y3(r"Repurchases of shares", cfh)[0]
    seg = []
    for nm in (("Upstream", "Downstream") if v < 2016 else ("Integrated Gas", "Upstream", "Downstream")):
        a, b, _ = row(p, r"Third parties", 3, [r"(?i)^REVENUE BY BUSINESS SEGMENT", f"^{nm}$"])
        seg.append([nm, a / 1000, pct(b, a)])
    prod = row(p, r"Oil and gas production( available for sale)? \(thousand boe/d\)", 3)
    who, ck, rk, cl = (sentence(p, x) for x in (WHO[v], PRICES, RIVALS, CLIMATE[v]))
    exc = f"; 2015 is excluded: {gone[2015]}" if gone else ""
    nt = ("diluted EPS from continuing operations before accounting changes, on the Class A ADS (two ordinary shares; one Royal Dutch share before the 2005 "
          "unification), each year from the latest annual report that gives it, all on IFRS; current-cost-of-supplies figures are not used: they leave out the "
          "effect of price changes on inventory, which recurs" + exc)
    prev = [x for x in OLD["dividends"] + DIVIDENDS if x["published"] <= pub(K[v])][-1]
    lab = f"FY{v % 100:02d}"
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for dd in (e, r, s) for x in dd.values()}, key=lambda x: -int(x[2:])))),
        "company": "Royal Dutch Shell plc", "exchange": "NYSE", "listed_symbol": "RDS.A", "fy_label": lab, "kind": "DURABLE",
        "why": (f"'{who}'; '{ck}' '{rk}'; and among its risk factors '{cl}' (its own FY{v} 20-F); the report calls neither the business cyclical nor itself a "
                "commodity business, though prices move its earnings"),
        "why_theme_tail": True, "theme_doc": f"FY{v} 20-F", "theme_words": WORDS,
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        **({"eps_excluded": {str(y): x for y, x in gone.items()}} if gone else {}),
        "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pr[0] / rv[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"{lab} income before taxation ${pr[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{v} 20-F)",
        "prev_fy_sales_growth": pct(rv[1], rv[0]), "prev_fy_production_pct": pct(prod[1], prod[0]),
        "prev_fy_production_note": f"{prod[0]:,.0f} thousand boe a day available for sale vs {prod[1]:,.0f}, FY{v} 20-F",
        "tax_rate": round(tx[0] / pr[0], 4),
        "tax_note": f"{lab} effective rate: taxation {'-' if tx[0] < 0 else ''}${abs(tx[0]):,.0f}M / income before taxation ${pr[0]:,.0f}M (FY{v} 20-F)",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": lab, "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditure ${cap:,.0f}M",
        "cash_return_text": f"{f'${bb:,.0f}M of' if bb else 'no'} share repurchases and ${paid:,.0f}M of dividends paid in {lab}",
        "business_line": ("oil and gas exploration and production (Upstream), refining, marketing and chemicals (Downstream)" if v < 2016 else
                          "liquefied natural gas (Integrated Gas), oil and gas exploration and production (Upstream), refining, marketing and chemicals (Downstream)"),
        "normalization": nt, "groups": seg, "groups_basis": f"{lab} revenue from third parties by segment (FY{v} 20-F; corporate not shown)",
        "dividend_annual": round(prev["quarterly"] * 4, 2), "dividend_note": prev["note"], "dividend_published": prev["published"]})
    if v >= 2014:                                 # the reports in force from the theme's live date (2015-12-12)
        EVENTS.append({"published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged",
                       "heading": cl, "risk_quote": sentence(p, RISK[v]), "risk_short": "'reduced demand for hydrocarbons'" if v == 2014 else "'a decrease in demand for fossil fuels'",
                       "offering": sentence(p, OFFER[v]), "offering_short": OFFER_S[v]})

# ══════════════════════════════════════════════════════════════════
# 6. Company matters, text only: the first filing that states each, then the latest statement until the next annual report
# ══════════════════════════════════════════════════════════════════
S = {q: (SID[("results", q)], PREL[q], f"{q} release") for q, *_ in PRINT_SPEC}
S.update({y: (K[y], P20[y], f"FY{y} 20-F") for y in YEARS})
S.update({k: (SID[("news", k)], PNEWS[k], f"6-K of {pub(SID[('news', k)])}") for k in NEWS})
X = r"([^.]|\.\d|U\.S\.|S\.A\.|L\.P\.)*\."          # the rest of a sentence
MATTERS = []
SPEC = [
    ("LNG portfolio of Repsol", "repsol", r"today announces the successful completion of the acquisition of Repsol S\.A\.'s \(\"Repsol\"\) liquefied natural gas" + X),
    ("LNG portfolio of Repsol", "Q4 2013", r"In January 2014, Shell completed the acquisition of Repsol S\.A\.’s LNG portfolio outside of North America" + X),
    ("LNG portfolio of Repsol", 2013, r"In January 2014, we completed the purchase from Repsol of new LNG positions" + X),
    ("results update", "update13", r"Shell’s fourth quarter 2013 earnings on a current cost of supplies \(“CCS”\) basis excluding identified items are expected to be approximately \$2\.9 billion" + X),
    ("results update", "Q4 2013", r"Fourth quarter 2013 CCS earnings excluding identified items \(see page 8\) were \$2\.9 billion" + X),
    ("asset sales", "ceo14", r"The company will increase the pace of asset sales, which are expected to be \$15 billion for 2014-15 combined in Upstream and Downstream\."),
    ("asset sales", 2013, r"In 2014 and 2015, our total divestments across the company could total some \$15 billion\."),
    ("asset sales", "ceo15", r"Increased asset sales – some \$15 billion in 2014" + X),
    ("asset sales", "bg", r"Shell expects asset sales to increase and to total \$30 billion for the period 2016 to 2018\."),
    ("asset sales", "update15", r"Asset sales for 2014 and 2015 now exceed \$20 billion" + X),
    ("asset sales", 2015, r"Divestments amounted to \$5\.5 billion in 2015, and to more than \$20 billion for 2014-2015\."),
    ("asset sales", "day16", r"Asset sales, as planned, are expected to be \$30 billion for 2016-18\."),
    ("asset sales", "Q4 2016", r"We are gaining momentum on divestments, with some \$15 billion completed in 2016, announced, or in progress" + X),
    ("asset sales", 2016, r"Our divestment drive gained momentum during the year and we plan to continue selling assets in 2017" + X),
    ("capital investment plan", "ceo14", r"In 2014, Shell expects total capital spending of around \$37 billion, including \$2 billion of previously announced acquisitions\."),
    ("capital investment plan", "ceo15", r"Organic capital investment in 2015 is expected to be lower than 2014 levels" + X),
    ("capital investment plan", 2014, r"We expect organic capital investment to be lower in 2015 than 2014 levels of around \$35 billion\."),
    ("capital investment plan", "Q1 2015", r"Organic capital investment for 2015 is expected to be \$33 billion or less" + X),
    ("capital investment plan", "ceo15h", r"2015 capital investment is expected to be around \$30 billion" + X),
    ("capital investment plan", "update15", r"Capital investment for Shell and BG combined in 2016 is currently expected to be \$33 billion" + X),
    ("capital investment plan", "Q4 2015", r"Capital investment for Shell and BG combined for the full year 2016 is expected to be \$33 billion" + X),
    ("capital investment plan", "Q2 2016", r"Organic capital investment for the full year 2016 is expected to be \$29 billion" + X),
    ("capital investment plan", "Q3 2016", r"Capital investment for 2017 is expected to be around \$25 billion which is at the low end of our \$25-\$30 billion range\."),
    ("capital investment plan", 2016, r"We will maintain strict capital discipline and expect capital investment to be around \$25 billion in 2017" + X),
    ("Alaska", "ceo14", r"As a result, Shell has decided to stop its exploration programme for Alaska in 2014\."),
    ("Alaska", 2013, r"In Alaska, we decided to suspend our exploration programme for 2014 following a court ruling against a government department\."),
    ("Alaska", "alaska", r"Shell will now cease further exploration activity in offshore Alaska for the foreseeable future\."),
    ("Carmon Creek", "carmon", r"today announces that the company will not continue construction of the 80,000 barrel per day Carmon Creek thermal in situ project located in Alberta, Canada\."),
    ("Alaska", "Q3 2015", r"We have halted exploration activities offshore Alaska" + X),
    ("Carmon Creek", "Q3 2015", r"This net charge included \$4,616 million related to impairments, redundancy and restructuring" + X),
    ("impairments", "Q1 2014", r"First quarter 2014 CCS earnings included an identified net charge of \$2\.9 billion after tax, mainly reflecting impairments related to refineries in Asia and Europe \(see page 11\)\."),
    ("impairments", "Q2 2014", r"Upstream earnings included a net charge of \$902 million, reflecting impairments of \$1,943 million, predominantly related to dry gas properties in the United States" + X),
    ("scrip dividend", "scrip14", r"As a result of the Programme cancellation, no scrip dividend will be offered for Shell's second quarter 2014 interim dividend, to be announced on 31 July 2014\."),
    ("scrip dividend", "Q2 2014", r"Shell has now cancelled the Scrip Dividend Programme and scrip dividends will not be offered for the second quarter 2014 dividend\."),
    ("scrip dividend", 2014, r"In March 2015, we announced that the Scrip Dividend Programme is being reintroduced with effect from the first quarter 2015 interim dividend onwards\."),
    ("scrip dividend", "day17", r"Scrip dividend programme to be cancelled with effect from the fourth quarter 2017 dividend\."),
    ("Woodside", "woodside", r"today announced the sale of a total of approximately 156\.5 million shares in Woodside Petroleum Limited" + X),
    ("Woodside", "Q2 2014", r"During the quarter Shell completed a sell-down of 78\.27 million shares in Woodside Petroleum Limited" + X),
    ("Woodside", "woodside_vote", r"acknowledges the outcome of Woodside Petroleum Limited’s \(“Woodside”\) shareholders’ negative vote on the selective buy-back proposal announced on the 17th of June 2014\."),
    ("Woodside", "woodside17", r"announces an agreement to sell part of its stake in Woodside Petroleum Limited \(“Woodside”\) to equity investors\."),
    ("Shell Midstream Partners", "midstream", r"announced today that its wholly-owned subsidiary, Shell Midstream Partners, L\.P\. \(“Shell Midstream Partners”\), has filed a Registration Statement on Form S-1" + X),
    ("Shell Midstream Partners", "Q3 2014", r"On October 28, 2014 Shell Midstream Partners, L\.P\., a limited partnership formed by Shell in the United States earlier this year, announced the pricing" + X),
    ("BG Group", "bg", r"The Boards of Shell and BG are pleased to announce that they have reached agreement on the terms of a recommended cash and share offer to be made by Shell for the entire issued and to be issued share capital of BG\."),
    ("BG Group", "Q3 2015", r"The BG deal, which remains on track for completion in early 2016, is a springboard" + X),
    ("BG Group", "mofcom", r"Following previously announced approvals in Brazil, the EU and Australia, MOFCOM clearance marks the final pre-conditional approval required for the combination\."),
    ("BG Group", "bgdone", r"is pleased to announce that the Scheme has become effective and that the entire issued ordinary share capital of BG" + X),
    ("BG Group", 2015, r"In January 2016, shareholders of both the Company and BG voted in favour of the transaction, which was completed on February 15, 2016\."),
    ("BG Group", "Q3 2016", r"The integration of Shell and BG is now essentially done and has been completed well ahead of plan\."),
    ("BG Group", 2016, r"The acquisition of BG Group plc \(BG\) was completed on February 15, 2016\."),
    ("share buybacks", "bg", r"Shell expects to commence a share buyback programme in 2017 of at least \$25 billion for the period 2017 to 2020, with the number of shares" + X),
    ("share buybacks", "day17", r"the company is confirming the plans for share buybacks of at least \$25 billion in the period 2017-2020" + X),
    ("job reductions", "ceo15h", r"We are anticipating some 6,500 staff and direct contractor reductions in 2015"),
    ("job reductions", "day15", r"We have now announced some 7,500 staff and direct contractor headcount reductions in Shell in 2015\."),
    ("job reductions", "Q4 2015", r"As we have previously indicated, this will include a reduction of some 10,000 staff and direct contractor positions in 2015-16 across both companies\."),
    ("upstream organisation", "day15", r"Shell is announcing a new, simpler upstream organisation" + X),
    ("upstream organisation", "Q1 2016", r"Integrated Gas is engaged in the liquefaction and transportation of gas" + X),
    ("results update", "update15", r"Income attributable to Royal Dutch Shell plc shareholders is expected to be in the region of \$0\.6 – 1\.0 billion for the fourth quarter 2015 and for the full year 2015 expected to be in the region of \$1\.6 – 2\.0 billion\."),
    ("results update", "Q4 2015", r"Fourth quarter 2015 CCS earnings excluding identified items \(see page 11\) were \$1\.8 billion" + X),
    ("Motiva", "Q1 2016", r"In the United States, Shell announced that it has signed a non-binding Letter of Intent to divide the assets of Motiva Enterprises LLC\."),
    ("Motiva", "Q1 2017", r"In April, Shell completed the sale of its interest in Vivo Energy in Africa, and in May Shell completed the separation of Motiva assets in the United States\."),
    ("UK North Sea", "Q4 2016", r"In January, Shell agreed to sell its interest in a package of United Kingdom North Sea assets for a total cash consideration of up to \$3\.8 billion" + X),
    ("UK North Sea", "Q3 2017", r"In November, Shell completed the divestments of its onshore assets in Gabon and the package of UK North Sea assets\."),
    ("Canadian oil sands", "sands", r"The combination of these transactions will result in a net consideration of \$7\.25 billion to Shell\."),
    ("Canadian oil sands", 2016, r"In March 2017, we agreed to sell, in a series of transactions, all of our in-situ and undeveloped oil sands interests in Canada" + X),
    ("Canadian oil sands", "Q1 2017", r"First quarter identified items primarily reflected the impact of the divestment of Shell’s oil sands interests in Canada" + X),
    ("Canadian oil sands", "Q2 2017", r"Upstream divestments completed during the quarter totalled \$8,084 million and included the sale of Shell’s oil sands and in-situ interests in Canada\."),
    ("net carbon footprint", "day17", r"“Shell aims to cut the net carbon footprint of its energy products" + X)]
for key, src, rx in SPEC:
    sid, p, doc = S[src]
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, rx)})
MATTERS.sort(key=lambda m: m["published"])
assert set(NEWS) == {src for _, src, _ in SPEC if src in NEWS}, "a news source without a matter"
# the readings of CLOUD, ECOMMERCE and STREAMING: no results release of the range uses the words
for q in PREL:
    assert not re.search(r"(?i)\bcloud|e-?commerce|online retail|\bstreaming\b", text(PREL[q])), q

SRC = {**OLD["sources"], **SOURCES}
assert len(SRC) == len(OLD["sources"]) + len(SOURCES)
F["sources"] = dict(sorted(SRC.items(), key=lambda kv: (kv[1]["published"], int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["dividends"] += DIVIDENDS
F["events"] += EVENTS
F["company_matters"] += MATTERS
used = ({x for h in VINTAGES for x in h["sources"]} | {x["source"] for k in ("prints", "dividends", "events", "company_matters") for x in F[k]} | {nsid, asid})
assert set(SOURCES) <= used, set(SOURCES) - used
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_matters"):           # the older facts stand unchanged, in front
    assert F[k][:len(OLD[k])] == OLD[k] and all(a["published"] <= b["published"] for a, b in zip(F[k], F[k][1:])), k
assert F["rule_t"] == OLD["rule_t"] and all(F["sources"][k] == s for k, s in OLD["sources"].items())
blob = dump(F)
with open(os.path.join(D, "checklist_shel_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == blob
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(blob)
print(OUT, len(SOURCES), "new sources,", sum(map(len, g["CHECKLIST"].values())), "strings;", F["ads_ratio"]["price_checks_2014_2017"])
for x in RECAST:
    print("recast", *x)
for y, c in C.items():
    print(y, "net income, identified items, diluted EPS, diluted shares:", *c, f"-> without the items ${(c[0] - c[1]) / c[3]:.2f}")
