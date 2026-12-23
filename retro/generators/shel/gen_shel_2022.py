#!/usr/bin/env python3
"""
Extend retro/facts/SHEL.json (Shell plc, until January 2022 Royal Dutch Shell plc, CIK 1306965) with 2022-2026 from the filings' converted rows.

    python3 -I retro/generators/shel/gen_shel_2022.py DIR [--check]

DIR is the download directory of the older generators (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2022-01-01 --to 2026-12-18 --forms 20-F 20-F/A 6-K 6-K/A
gen_shel_2018.py is run in memory up to its output, so every fact of 2008-2021 is read again from its filing, and the result must be the
committed 2008-2021 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its own
labelled row, every rate computed, every quoted sentence asserted in its own filing, DIR/checklist_shel_2022.json written for
retro/tools/verbatim.py. No filing accepted after 2026-12-18 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "6a512baebf7bca9f53eaf2ba46f31eb7e2c0fd8e85fe25c77863a41d10985de1"
END = "2026-12-18"
with open(os.path.join(HERE, "gen_shel_2018.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("blob = dump(F)\n")
g2 = {"__file__": os.path.join(HERE, "gen_shel_2018.py"), "__name__": "gen_shel_2018"}
exec(compile(_head, g2["__file__"], "exec"), g2)
g, dump, OLD = g2["g"], g2["dump"], g2["F"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT, RATIO = g["D"], g["CHECK"], g["OUT"], g["RATIO"]
g["CHECKLIST"].clear()                            # the checklist of this range only
SOURCES = {}
g["SOURCES"] = SOURCES                            # add() fills it with this range's sources
(dated, path, text, norm, quote, sentence, num, find, row, pct, usd, add, MONTH, P20, K, EPSO, REV, SHO, PX) = (g[k] for k in (
    "dated", "path", "text", "norm", "quote", "sentence", "num", "find", "row", "pct", "usd", "add", "MONTH", "P20", "K", "EPSO", "REV", "SHO", "PX"))
eps_of, rev_of, shares_of, last = g["eps_of"], g["rev_of"], g["shares_of"], g2["last"]
SH = "Shell"
FN = r"[\d,¹²³⁴⁵ ]*"                               # the footnote marks after a row's label


def qrow(p, label, after=None, nth=0):
    """A release's row (quarter, previous quarter, year-ago quarter, a change until 2025, the label, the reference, year to date) -> (quarter,
    year-ago quarter, [year to date, the year before])."""
    cs = [c.strip() for c in find(p, label, after, nth).split("|")]
    i = next(k for k, c in enumerate(cs) if re.fullmatch(label, c))
    post = [c for c in cs[i + 1:] if c and not re.fullmatch(r"[A-Z]\.?|Note \d+", c)]
    assert i in (3, 4), (p, label, cs)
    a = [num(c) for c in cs[:3]]
    return a[0], a[2], [num(c) for c in post[:2]]


# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered from RS182 by the day they became public
# ══════════════════════════════════════════════════════════════════
YEARS = (2021, 2022, 2023, 2024, 2025)
TWENTYF = {2021: "0001306965-22-000012", 2022: "0001306965-23-000007", 2023: "0001306965-24-000026", 2024: "0001306965-25-000007", 2025: "0001628280-26-017024"}
# quarter: (results accession, dividend accession, the dividend's document)
PRINT_SPEC = [("Q4 2021", "0001306965-22-000007", "0001171843-22-000724", "6-K"), ("Q1 2022", "0001306965-22-000020", "0001171843-22-003276", "6-K"),
              ("Q2 2022", "0001306965-22-000024", "0001171843-22-005077", "6-K"), ("Q3 2022", "0001306965-22-000027", "0001171843-22-006790", "6-K"),
              ("Q4 2022", "0001306965-23-000003", "0001171843-23-000604", "6-K"), ("Q1 2023", "0001306965-23-000015", "0001171843-23-002858", "6-K"),
              ("Q2 2023", "0001306965-23-000018", "0001171843-23-004701", "6-K"), ("Q3 2023", "0001306965-23-000022", "0001171843-23-006636", "6-K"),
              ("Q4 2023", "0001306965-24-000006", "0001171843-24-000499", "6-K"), ("Q1 2024", "0001306965-24-000037", "0001171843-24-002467", "EX-99.1"),
              ("Q2 2024", "0001306965-24-000043", "0001171843-24-004329", "EX-99.1"), ("Q3 2024", "0001306965-24-000046", "0001171843-24-005930", "EX-99.1"),
              ("Q4 2024", "0001306965-25-000003", "0001171843-25-000527", "EX-99.1"), ("Q1 2025", "0001306965-25-000013", "0001171843-25-002720", "EX-99.1"),
              ("Q2 2025", "0001306965-25-000031", "0001171843-25-004879", "EX-99.1"), ("Q3 2025", "0001628280-25-047312", "0001171843-25-006812", "EX-99.1"),
              ("Q4 2025", "0001628280-26-005600", "0001171843-26-000645", "EX-99.1"), ("Q1 2026", "0001628280-26-031628", "0001171843-26-003121", "EX-99.1"),
              ("Q2 2026", "0001628280-26-050763", "0001171843-26-005059", "EX-99.1"), ("Q3 2026", "0001628280-26-068044", "0001171843-26-006962", "EX-99.1")]
UPDATES = {"Q4 2021": "0001171843-22-000147", "Q1 2022": "0001171843-22-002442", "Q2 2022": "0001171843-22-004773", "Q3 2022": "0001171843-22-006476",
           "Q4 2022": "0001171843-23-000127", "Q1 2023": "0001171843-23-002178", "Q2 2023": "0001171843-23-004405", "Q3 2023": "0001171843-23-006126",
           "Q4 2023": "0001171843-24-000148", "Q1 2024": "0001171843-24-001853", "Q2 2024": "0001171843-24-003817", "Q3 2024": "0001171843-24-005537",
           "Q4 2024": "0001171843-25-000113", "Q1 2025": "0001171843-25-002072", "Q2 2025": "0001171843-25-004328", "Q3 2025": "0001171843-25-006323",
           "Q4 2025": "0001171843-26-000140", "Q1 2026": "0001171843-26-002320", "Q2 2026": "0001171843-26-004510", "Q3 2026": "0001171843-26-006483"}
WORD = ["first", "second", "third", "fourth"]
NEWS = {"name": ("0001171843-22-000405", "6-K", "change of the company's name to Shell plc (6-K)"),
        "line": ("0001171843-22-000621", "6-K", "first day of trading of the single line of shares (6-K)"),
        "gazprom": ("0001171843-22-001478", "6-K", "exit from the partnerships with Gazprom (6-K)"),
        "russia": ("0001171843-22-001698", "6-K", "withdrawal from Russian oil and gas (6-K)"),
        "day23": ("0001171843-23-003912", "6-K", "capital markets day of June 2023 (6-K)"),
        "appeal": ("0001171843-24-006202", "6-K", "ruling of the Court of Appeal of The Hague (6-K)"),
        "day25": ("0001171843-25-001679", "6-K", "capital markets day of March 2025 (6-K)"),
        "bp": ("0001171843-25-004117", "6-K", "statement on BP plc (6-K)"),
        "audit": ("0001171843-25-004269", "EX-99.1", "amendment of the 2023 and 2024 20-Fs (6-K, exhibit 99.1)"),
        "qatar": ("0001171843-26-001784", "6-K", "facilities in Qatar (6-K)"),
        "arc": ("0001171843-26-002729", "6-K", "agreement to acquire ARC Resources (6-K)"),
        "pause": ("0001171843-26-004117", "6-K", "pause in the share buyback programme (6-K)"),
        "arcdone": ("0001171843-26-005865", "6-K", "completion of the ARC Resources acquisition (6-K)"),
        **{f"update {q}": (acc, "6-K", f"update on the {WORD[int(q[1]) - 1]} quarter {q[3:]} results (6-K)") for q, acc in UPDATES.items()}}
want = []                                         # (accession, title, path, supports, key)
acc_time = lambda acc: g["ROWS"]["shel"][acc][1]
PREL, PDIV, PNEWS, SID = {}, {}, {}, {}
for y, acc in TWENTYF.items():
    P20[y] = path("shel", acc, "20-F__shel-*.rows.txt")
    want.append((acc, f"{SH} FY{y} 20-F", P20[y], f"FY{y} history vintage: statements, revenue by segment, production, risk factors", ("20-F", y)))
for q, acc, dacc, ddoc in PRINT_SPEC:
    PREL[q] = path("shel", acc, "EX-99.2__*.rows.txt")
    want.append((acc, f"{SH} {q} results (6-K, exhibit 99.2)", PREL[q], f"{q} results, volumes, capital expenditure", ("results", q)))
    PDIV[q] = path("shel", dacc, f"{ddoc}__*.rows.txt")
    want.append((dacc, f"{SH} {q} interim dividend (6-K{'' if ddoc == '6-K' else ', exhibit 99.1'})", PDIV[q], f"the {q} interim dividend per share", ("dividend", q)))
for k, (acc, doc, title) in NEWS.items():
    PNEWS[k] = path("shel", acc, f"{doc}__*.rows.txt")
    want.append((acc, f"{SH}, {title}", PNEWS[k], "the company's name" if k == "name" else "the listing" if k == "line" else "company matters, text only", ("news", k)))
want.sort(key=lambda w: (dated("shel", w[0])[0], acc_time(w[0])))
for i, (acc, title, p, sup, key) in enumerate(want):
    SID[key] = f"RS{182 + i}"
    add(SID[key], "shel", acc, title, p, sup)
pub = lambda sid: SOURCES[sid]["published"]
for y in YEARS:
    K[y] = SID[("20-F", y)]
for q, *_ in PRINT_SPEC:                          # results and dividend are announced the same day
    assert pub(SID[("results", q)]) == pub(SID[("dividend", q)]), q
assert all("2022-01-01" <= s["published"] <= END for s in SOURCES.values())

# ══════════════════════════════════════════════════════════════════
# 2. The name and the listing; the ratio of the ADS
# ══════════════════════════════════════════════════════════════════
F["company_names"] = [{
    "published": pub(SID[("news", "name")]), "source": SID[("news", "name")], "name": "Shell plc",
    "quote": quote(PNEWS["name"], "Shell plc (Shell) today confirmed its name has changed from Royal Dutch Shell plc to Shell plc.")}]
timetable = next(k for k, s in OLD["sources"].items() if "timetable of the share structure change" in s["title"])
F["listings"] = [{                                # the single line of ADSs, regular way from 2022-02-01 (the timetable of 2021-12-20, confirmed on 2022-01-31)
    "published": pub(SID[("news", "line")]), "effective": "2022-02-01", "source": SID[("news", "line")], "symbol_source": timetable, "exchange": "NYSE", "symbol": "SHEL",
    "quote": quote(PNEWS["line"], "Shell’s American Depositary Shares (“ADSs”) will today commence trading on the New York Stock Exchange as a single line of ADSs."),
    "symbol_quote": quote(g2["PNEWS"]["timetable"], "On Tuesday February 1, 2022 regular way trading in the single line of ADSs will commence at the New York Stock Exchange under ticker symbol SHEL.")}]
adr = {}
for y in YEARS:
    p = P20[y]
    assert re.search(r"(?m)^Ticker symbol \| SHELL \| SHEL \| SHEL", text(p)), y
    quote(p, "Ticker symbol | SHELL | SHEL | SHEL")
    assert re.search(r"(?m)^American Depositary Shares representing two ordinary shares.*\| SHEL \| New York Stock Exchange", text(p)), y
    adr[y] = sentence(p, r"Each ADS represents two ordinary shares( of € ?0\.07 each)?")
F["ads_ratio"]["quotes_2022_2026"] = [{"source": K[y], "quote": adr[y]} for y in YEARS]

# ══════════════════════════════════════════════════════════════════
# 3. The annual figures of each new 20-F: the three years of its statements (no five-year table since the FY2021 report)
# ══════════════════════════════════════════════════════════════════
SOI = r"(?i)^CONSOLIDATED STATEMENT OF INCOME$"
CFS = [SOI, r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS$"]
y3 = lambda p, lab, a: last(row(p, lab, (3, 4), a), 3)
for y in YEARS:
    p = P20[y]
    for yy, a, b, c in zip(range(y, y - 3, -1), y3(p, r"Diluted earnings per share \(\$\)", SOI), y3(p, r"Revenue", SOI),
                           row(p, r"Diluted earnings per share \(million of shares\)", 3)):
        EPSO[(y, yy, "IFRS")], REV[(y, yy, "IFRS")], SHO[(y, yy)] = a, b, c
RESTATED = [(y, yy, a, b) for D0 in (EPSO, REV) for y in YEARS for yy in range(y - 1, y - 3, -1) for a, b in [(D0[(y - 1, yy, "IFRS")], D0[(y, yy, "IFRS")])] if a != b]
assert RESTATED == [], RESTATED                   # no report of the range restates an earlier year's EPS or revenue; FY2020 stays a loss of $2.78

# ══════════════════════════════════════════════════════════════════
# 4. Prints: each results release (its own rows; per share on the ADR)
# ══════════════════════════════════════════════════════════════════
Y = r"([^.]|\.\d)*\."                              # the rest of a sentence
S0, C = r"(?i)^CONSOLIDATED STATEMENT OF INCOME$", {}
usdm = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
BOUGHT = {"Q4 2021": r"During the fourth quarter 2021, \$1\.7 billion of share buybacks were completed\. Share buybacks of \$8\.5 billion for the first half of 2022 were announced today" + Y,
          "Q1 2022": r"The remaining \$4\.5 billion of share buybacks pursuant to the programme are expected to be" + Y,
          "Q2 2026": r"comprising \$3\.0 billion of new share buybacks, plus \$1\.2 billion of share buybacks that were not undertaken during the previous programme\."}


def ccs_of(p, q):
    """The cost-of-supplies adjustment (quarter, year): attributable to shareholders to 2024; from the Q1 2025 release only the total, before tax and its tax."""
    fy, nq = int(q[3:]), int(q[1])
    if fy < 2025:
        lab = r"Add: Current cost of supplies adjustment attributable to Shell plc shareholders( \(Note 2\)|1)?"
        cs = [c.strip() for c in find(p, lab).split("|")]
        i = next(k for k, c in enumerate(cs) if re.fullmatch(lab, c))
        a = [num(c) for c in cs if re.fullmatch(g["NUM"], c)]
        return [a[0]] + ([a[3]] if nq == 4 else [])
    v = [[num(l.split("|")[1:][-1 if (fy, nq) != (2025, 1) else 0]) for l in text(p).split("\n") if re.match(r"(Add: )?" + k + r" \|", l)]
         for k in ("Current cost of supplies adjustment before taxation", "Tax on current cost of supplies adjustment")]
    both = [a + b for a, b in zip(*v)]
    return [both[0]] + ([both[3]] if nq == 4 else [])


def items_of(p, q, net, adj, ccs):
    """The identified items attributable to shareholders (quarter, year), as the release totals them; each total must be the difference between
    income, the cost-of-supplies adjustment and Adjusted Earnings."""
    fy, nq = int(q[3:]), int(q[1])
    if fy < 2024:
        a = qrow(p, r"Less: Identified items attributable to Shell plc shareholders")
        v = [a[0]] + ([a[2][0]] if nq == 4 else [])
    else:                                         # by segment, the total first or last: the cell that is the sum of the others
        v = []
        for l in [l for l in text(p).split("\n") if re.match(r"Impact on (CCS earnings|[Aa]djusted [Ee]arnings|Income/\(loss\)) attributable to Shell plc shareholders \|", l)]:
            quote(p, l)
            c = [num(x) for x in l.split("|")[1:]]
            assert len(c) == 7, l
            t = [x for x in (c[0], c[-1]) if abs(sum(c) - 2 * x) <= 6]
            assert t, l
            v.append(t[0])
        v = [v[0]] + ([v[3]] if nq == 4 else [])
    for x, n, e, k in zip(v, net, adj, ccs):
        assert abs(n + k - x - e) <= (3 if fy < 2025 else 120), (q,  # from 2025 the release does not print the part of non-controlling interest
             "income + cost of supplies adjustment - identified items is Adjusted Earnings", n, k, x, e)
    return v


def read_print(q, p, sid, acc, pubd):
    nq, fy = int(q[1]), int(q[3:])
    t = norm(text(p))
    rev, pre, tax = (qrow(p, k, S0) for k in ("Revenue" + FN, r"Income(/\(loss\))? before taxation" + FN, r"Taxation charge(/\(credit\))?" + FN))
    eps = qrow(p, r"Diluted earnings per share \(\$\)" + FN, S0)
    ni = qrow(p, r"Income/\(loss\) attributable to Shell plc shareholders" + FN, S0)
    ce = qrow(p, r"Adjusted Earnings per share \(\$\)")
    adj = qrow(p, "Adjusted Earnings" + FN, r"SUMMARY OF UNAUDITED RESULTS|^Quarters \|")
    dsh = qrow(p, r"Diluted earnings per share \(million\)")
    cash = row(p, "Cash and cash equivalents" + FN, (2, 3))
    prod = qrow(p, r"(Total|Oil and gas) production available for sale \(thousand boe/d\)")
    chem = qrow(p, r"Chemicals sales volumes \(thousand tonnes\)")
    d = dt.date.fromisoformat(pubd)
    m1, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    no, ny = WORD[nq % 4].capitalize(), fy + (nq == 4)
    nx = re.search(rf"{no} quarter {ny}( and (?:full|half) year(?: \d{{4}})?)? results and dividends are scheduled to be announced on ([A-Z][a-z]+ \d+, \d{{4}})", t)
    if nx:
        quote(p, nx.group(0))
        when = nx.group(2)
    else:                                         # from the Q4 2023 release a calendar, one row a date
        r = re.search(rf"(?m)^([A-Z][a-z]+ \d+, \d{{4}}) \| .*{no} quarter {ny} results and dividends", text(p))
        assert r and (fy, nq) >= (2023, 4), q
        quote(p, r.group(0))
        when = r.group(1)
    c = qrow(p, "Cash capital expenditure" + FN)
    if fy == 2021:
        ret = sentence(p, BOUGHT[q])
    else:
        ret = sentence(p, r"Total shareholder distributions in the quarter amounted to" + Y)
        more = BOUGHT.get(q) or r"Today, Shell announces .*? results announcement\."
        if re.search(more, t):
            ret += "' '" + sentence(p, more)
    out_s = sentence(p, r"Upstream production is expected to be" + Y)
    sentence(p, r"Corporate Adjusted Earnings\d? (are expected to be|were) a net expense" + Y)
    note = f"revenue {usdm(rev[0])} vs {usdm(rev[1])}"
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": prod[0], "oe_prior_kbd": prod[1]}
    if fy == 2021:
        oil = qrow(p, r"Oil [Pp]roducts sales volumes \(thousand b/d\)")
        raw.update(pps_kbd=oil[0], pps_prior_kbd=oil[1])
    elif fy < 2024:                               # the Oil Products segment is split from 2022: its volumes are the sum of the two lines the release prints
        a, b = qrow(p, r"Marketing sales volumes \(thousand b/d\)"), qrow(p, r"Refining & Trading sales volumes \(thousand b/d\)")
        raw.update(pps_kbd=a[0] + b[0], pps_prior_kbd=a[1] + b[1])
        note += (f"; oil products sales are the release's Marketing ({a[0]:,.0f} thousand b/d vs {a[1]:,.0f}) and Refining & Trading ({b[0]:,.0f} vs {b[1]:,.0f}) sales volumes")
    else:                                         # from the Q1 2024 release no volumes for Refining & Trading: no total of oil products sales
        assert not re.search(r"Refining & Trading sales volumes", t), q
        a = qrow(p, r"Marketing sales volumes \(thousand b/d\)" + FN)
        raw.update(pps_kbd=None, pps_prior_kbd=None)
        note += (f"; the release gives Marketing sales volumes ({a[0]:,.0f} thousand b/d vs {a[1]:,.0f}, {pct(a[1], a[0]):+.1f}%) and none for Refining & Trading, "
                 "so there is no total of oil products sales")
    raw.update(chem_kt=chem[0], chem_prior_kt=chem[1])
    prod_s = f"{prod[0]:,.0f} thousand boe a day available for sale against {prod[1]:,.0f} a year earlier"
    item = items_of(p, q, [ni[0]] + ([ni[2][0]] if nq == 4 else []), [adj[0]] + ([adj[2][0]] if nq == 4 else []), ccs_of(p, q))
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"6-K accepted {dated('shel', acc)[1]}",
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[nq - 1]}", "raw": raw, "sales_note": note,
         "pretax_margin_note": f"income before taxation {usdm(pre[0])} vs {usdm(pre[1])}",
         "production_note": prod_s, "production_own_words": True, "eps_q": round(eps[0] * RATIO, 2), "eps_q_prior": round(eps[1] * RATIO, 2),
         "eps_note": (f"diluted EPS {usd(eps[0])} vs {usd(eps[1])} per ordinary share, two to one {'ADR' if fy == 2021 else 'ADS'}; shown only: on the company's current-cost-of-supplies "
                      f"basis and without identified items {usd(ce[0])} vs {usd(ce[1])} (Adjusted Earnings, basic); identified items of {'-' if item[0] < 0 else '+'}${abs(item[0]):,.0f}M"),
         "diluted_shares_m": round(dsh[0] / RATIO, 3), "cash_b": round(cash[0] / 1000, 3), "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M",
         "capex_name": "Cash capital expenditure", "capex_note": f"${c[0]:,.0f}M vs ${c[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {ny} results (scheduled for {when})", "cash_return_text": f"'{ret}'", "outlook_quote": out_s,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m1, 2), "pretax_margin_bp": round((m1 - m0) * 100, 1),
         "production_pct": pct(prod[1], prod[0]), "product_sales_pct": pct(raw["pps_prior_kbd"], raw["pps_kbd"]) if raw["pps_kbd"] else None,
         "chemical_sales_pct": pct(chem[1], chem[0])}
    if nq == 4:
        fr, fp, ft, fe, fo = rev[2], pre[2], tax[2], eps[2], prod[2]
        lab, fi, fn = f"FY{fy % 100:02d}", item[1], ni[2][0]
        C[fy] = (fn, fi, fe[0], dsh[2][0])
        # the test of a distorted year (the AAPL FY2002 rule) and its mirror for benefits; no year of the range is a loss
        wo = (fn - fi) / dsh[2][0]
        assert fe[0] > 0 and -fi < fn and wo / 2 < fe[0] < wo * 2, (fy, C[fy])
        P["fy_actual"] = {
            "fy": fy, "fy_label": lab, "eps_normalized": round(fe[0] * RATIO, 2), "revenue_usd_b": fr[0] / 1000, "diluted_shares_m": round(dsh[2][0] / RATIO, 3),
            "normalization_note": f"{lab} ${fe[0] * RATIO:.2f}, twice the {q} release's diluted ${fe[0]:.2f} per ordinary share",
            "pretax_margin": round(fp[0] / fr[0] * 100, 2),
            "pretax_margin_note": f"{lab} income before taxation {usdm(fp[0])} / revenue ${fr[0]:,.0f}M ({q} release)",
            "sales_growth": pct(fr[1], fr[0]), "production_pct": pct(fo[1], fo[0]),
            "production_note": f"{fo[0]:,.0f} thousand boe a day vs {fo[1]:,.0f}, {q} release",
            "tax_rate": round(ft[0] / fp[0], 4),
            "tax_note": f"{lab} effective rate: taxation {usdm(ft[0])} / income before taxation {usdm(fp[0])}"}
        assert (fe[1], fr[1]) == (EPSO[(fy - 1, fy - 1, "IFRS")], REV[(fy - 1, fy - 1, "IFRS")]), q      # no release restates the year before
    return P


PRINTS, DIVIDENDS = [], []
for q, acc, dacc, ddoc in PRINT_SPEC:
    sid, dsid, p = SID[("results", q)], SID[("dividend", q)], PREL[q]
    P = read_print(q, p, sid, acc, pub(sid))
    # the dividend per ordinary share, in its own announcement; two to one ADS
    dq = re.search(r"interim dividend in respect of the (first|second|third|fourth) quarter (?:of )?(20\d\d) of US\$ ?(0\.\d+) per ordinary share", norm(text(PDIV[q])))
    quote(PDIV[q], dq.group(0))
    assert (dq.group(1), int(dq.group(2))) == (WORD[P["q"] - 1], P["fy"]), q
    per = dq.group(3)
    rate = round(float(per) * RATIO, 4)
    ads = num(re.search(r"(?m)^Shell ADSs \(US\$\)\d? \| (\d\.\d+)", text(PDIV[q])).group(1))
    assert ads == rate, (q, ads, rate)            # the announcement's own figure per ADS
    adr_s = f"{rate:.2f}" if round(rate, 2) == rate else f"{rate:g}"
    DIVIDENDS.append({"published": pub(dsid), "source": dsid, "quarterly": rate,
                      "note": f"${per} per ordinary share, ${adr_s} per {'ADR' if P['fy'] == 2021 else 'ADS'} for {q} (interim dividend announcement)"})
    PRINTS.append(P)

# each year-ago column against the year-ago release's own figure: the differences are listed
RECAST, ALL = [], OLD["prints"] + PRINTS
for i, p in enumerate(ALL):
    for o in ALL[:i]:
        if (o["fy"], o["q"]) == (p["fy"] - 1, p["q"]) and p in PRINTS:
            for k in ("rev_m", "pretax_m", "oe_kbd", "pps_kbd", "chem_kt"):
                k0 = k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")
                if p["raw"][k0] is not None and o["raw"][k] != p["raw"][k0]:
                    RECAST.append([p["quarter"], k, o["raw"][k], p["raw"][k0]])
F["recast_comparatives"]["rows"] += RECAST

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one; the words of each report on the live themes
# ══════════════════════════════════════════════════════════════════
WHO = {2021: r"Shell is an international energy company engaged in the principal aspects of the oil and gas industry and reports its business through segments: Integrated Gas, Upstream, Oil Products, Chemicals and Corporate, reflecting the way Shell reviews and assesses its performance\.",
       2022: r"Shell is an international energy company engaged in the principal aspects of the energy and petrochemicals industries and reports its business through segments\.",
       2023: r"Shell is an international energy company engaged in the principal aspects of the energy and petrochemicals industries and reports its business through segments: Integrated Gas, Upstream, Marketing, Chemicals and Products, Renewables and Energy Solutions, and Corporate\.",
       2024: r"Shell is an international energy company engaged in the principal aspects of the energy and petrochemical industries and reports its business through segments: Integrated Gas, Upstream, Marketing, Chemicals and Products, Renewables and Energy Solutions, and Corporate\.",
       2025: r"Shell is an international energy company engaged in the principal aspects of the energy and petrochemical industries and reports its business through the following segments: Integrated Gas, Upstream, Marketing, Chemicals and Products, Renewables and Energy Solutions, and Corporate\."}
PRICES = {2021: r"We are exposed to macroeconomic risks,? including fluctuating prices of crude oil, natural gas, oil products and chemicals\.",
          2024: r"We are exposed to fluctuating prices of crude oil, natural gas, oil products, chemicals and power\."}
PRICES[2022] = PRICES[2023] = PRICES[2021]
PRICES[2025] = PRICES[2024]
RIVALS = r"We seek to differentiate our services and products, though many of our products are competing in commodity-type markets\."
CLIMATE = {2021: r"Rising concerns about climate change and effects of the energy transition could (continue to )?lead to a fall in demand and potentially lower prices for fossil fuels\.",
           2024: r"Rising concerns about climate change and the effects of the energy transition pose multiple risks to Shell, including declines in the demand for and prices of our products" + Y,
           2025: r"Climate change and the energy transition pose multiple risks to Shell, including declines in the demand for and prices of our products" + Y}
CLIMATE[2022] = CLIMATE[2023] = CLIMATE[2021]
RISK = {2021: r"We also expect that actions by customers to reduce their emissions will (continue to )?lower demand and potentially affect prices for fossil fuels, as will " + Y,
        2024: r"Changing customer sentiment (in some markets )?favouring the use of renewable and sustainable energy products may reduce demand for our oil and gas products\."}
RISK[2022] = RISK[2023] = RISK[2021]
RISK[2025] = RISK[2024]
RISK_S = {2021: "'a fall in demand' and potentially lower prices for fossil fuels", 2024: "'declines in the demand for and prices of our products'"}
RISK_S[2022] = RISK_S[2023] = RISK_S[2021]
RISK_S[2025] = RISK_S[2024]
OFFER = {2021: r"Renewables and Energy Solutions includes Shell's production and marketing of hydrogen, nature and environmental solutions as well as our integrated power activities\.",
         2022: r"[Tt]he Renewables and Energy Solutions segment includes Shell’s Integrated Power activities" + Y,
         2023: r"[Tt]he Renewables and Energy Solutions segment includes renewable power generation" + Y,
         2024: r"[Tt]he Renewables and Energy Solutions segment includes activities such as renewable power generation" + Y,
         2025: r"[Tt]he Renewables and Energy Solutions segment includes renewable power generation" + Y}
OFFER_S = {y: "the Renewables and Energy Solutions segment" for y in YEARS}
OFFER_S[2021] = "Renewables and Energy Solutions, part of the Integrated Gas segment"
DIVEST = {2021: r"Certain investors have decided to divest their investments in fossil fuel companies\. If this were to continue, it could have a material adverse effect on the price of our securities and our ability to access capital markets\.",
          2024: r"Certain investors have decided to divest their interest in fossil fuel companies and, if this were (in )?to increase significantly, this could have a material adverse effect on the price of our securities and our ability to access capital markets\."}
DIVEST[2022] = DIVEST[2023] = DIVEST[2021]
DIVEST[2025] = DIVEST[2024]
EVS = {2021: r"Government actions may also affect the prices of crude oil, natural gas, oil products and chemicals\. This could happen, for example, if governments promote the sale of lower-carbon electric vehicles" + Y,
       2022: r"Government actions may (also )?affect the prices of crude oil, natural gas, oil products and chemicals\. These include price caps on gas, (tariffs, )?the promotion of electric vehicle sales" + Y,
       2025: r"We are helping customers across different sectors to decarbonise their use of energy, for example by substituting the use of coal with LNG, replacing internal combustion engine vehicles with electric vehicles" + Y}
EVS[2023] = EVS[2024] = EVS[2022]
EV_LEAD = {2025: "of its customers' move to other fuels"}
RETAIL = {2021: r"Shell is the world’s largest mobility retailer, by number of sites, with more than 46,000 service stations operating in more than 70 countries at the end of 2021\.",
          2022: r"Shell is one of the world’s largest mobility retailers, by number of sites, with more than 46,000 Shell-branded mobility locations in more than 80 markets at the end of 2022\.",
          2023: r"Shell is one of the world's largest mobility retailers by number of sites, with more than 47,000 Shell-branded mobility locations in more than 80 markets at the end of 2023\.",
          2024: r"Shell Mobility is one of the world's largest mobility retailers by number of sites, with more than 44,000 Shell-branded mobility sites, including service stations, in more than 80 markets at the end of 2024\.",
          2025: r"Shell Mobility is one of the world's largest mobility retailers by number of sites, with more than 40,000 Shell-branded mobility sites, including service stations, in more than 80 markets at the end of 2025\."}
WORDS = {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "cryptocurrency", "GENAI": "generative AI", "GLP1": "obesity"}
# a word of a theme that a report uses of something else: (word, quotation, of what)
DIRECTOR = ("e-commerce", r"the forefront of retailing and customer service, which extended in more recent years to ?e-commerce and the digital arena", "of a director's career")
AI = "artificial intelligence"
OWN = {2021: {"CLOUD": ("cloud", r"migration to the cloud", "only of the company's own computer systems"), "ECOMMERCE": (DIRECTOR[0], DIRECTOR[1], "only of a director's career")},
       2022: {"ECOMMERCE": (DIRECTOR[0], DIRECTOR[1], "only of a director's career"), "CRYPTO": ("blockchain", r"blockchain-powered digital sustainable aviation fuel book-and-claim solutions", "only of an aviation-fuel booking platform"),
              "GENAI": (AI, r"investing in new technologies to enhance IT capabilities such as data analytics, artificial intelligence, machine learning and virtual reality", "only of the company's own tools")},
       2023: {"ECOMMERCE": (DIRECTOR[0], DIRECTOR[1], "only of a director's career"), "CRYPTO": ("blockchain", r"blockchain-powered digital sustainable aviation fuel \(SAF\) book-and-claim solutions", "only of an aviation-fuel booking platform"),
              "GENAI": (f"{AI} (once 'generative')", r"We invest in new technologies, such as artificial intelligence and machine learning, to enhance our IT capabilities and bring value to the business\.", "of the company's own tools, training and security")},
       2024: {"ECOMMERCE": (DIRECTOR[0], r"continuous improvement of e-commerce platforms", "only of the company's own ordering platforms and a director's career"),
              "CRYPTO": ("blockchain", r"blockchain-powered sustainable aviation fuel \(SAF\) book-and-claim solutions", "only of an aviation-fuel booking platform"),
              "GENAI": (AI, r"Rapid advancements in digital technologies, including artificial intelligence \(AI\) and quantum computing, are ongoing\.", "of its own systems and the power that data centres use")},
       2025: {"CLOUD": ("cloud", r"cloud vapour ignition", "only of fire safety"),
              "ECOMMERCE": (DIRECTOR[0], r"continuous improvement of e-commerce platforms", "only of the company's own ordering platforms and a director's career"),
              "CRYPTO": ("blockchain", r"blockchain-powered sustainable aviation fuel \(SAF\) book-and-claim solutions", "only of an aviation-fuel booking platform"),
              "GENAI": ("generative AI", r"the mainstream arrival of generative AI has the ability to modify how companies improve efficiency and where they compete", "of how companies work, not as a substitute for fuels")}}
HITS = {2021: ["cloud", "e-commerce"], 2022: ["e-commerce", "blockchain"], 2023: ["cyclical", "generative", "e-commerce", "blockchain"], 2024: ["e-commerce", "blockchain"],
        2025: ["cyclical", "generative", "cloud", "e-commerce", "blockchain"]}
CYC = {2023: ("more cyclical and include the effects of sharp interest rate increases", "of economic trends"), 2025: ("counter-cyclical opportunities", "of its balance sheet")}
SEGS = {2021: ("Integrated Gas", "Upstream", "Oil Products", "Chemicals"), 2022: ("Integrated Gas", "Upstream", "Marketing", "Chemicals and Products", "Renewables and Energy Solutions")}
for y in (2023, 2024, 2025):
    SEGS[y] = SEGS[2022]
VINTAGES, EVENTS = [], []
for v in YEARS:
    p, yrs = P20[v], range(v - 9, v + 1)
    hits = {m.lower() for m in re.findall(r"(?i)cyclical|commodity business|commodity cycle|\bcloud|e-?commerce|online retail|\bstreaming\b|crypto|bitcoin|blockchain|\bgenerative\b|obesity|semaglutide|GLP-1", text(p))}
    assert hits == set(HITS[v]), (v, hits, "a word the kind or a theme's reading rests on")
    gone = {a["fy_actual"]["fy"]: a["fy_actual"]["excluded_note"] for a in ALL if a.get("fy_actual") and a["fy_actual"].get("excluded_note") and a["fy_actual"]["fy"] in yrs}
    assert set(gone) == ({2020} if v == 2025 else {2015, 2020}), v
    e, r = {y: eps_of(y, v) for y in yrs if y not in gone}, {y: rev_of(y, v) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs}
    rv, pr, tx = y3(p, r"Revenue", SOI), y3(p, r"Income(/\(loss\))? before taxation", SOI), y3(p, r"Taxation charge(/\(credit\))?", SOI)
    assert rv[0] == r[v][0]
    ocf = y3(p, r"Cash flow from operating activities", CFS)[0]
    cap = -y3(p, r"Capital expenditure", CFS)[0]
    paid, bb = -y3(p, r"(Royal Dutch )?Shell plc shareholders( \[[A-Z]\])?", CFS)[0], -y3(p, r"Repurchases of shares", CFS)[0]
    lines = []                                    # revenue from third parties by segment: this year's table, then the one of the year before
    for l in [l for l in text(p).split("\n") if re.match(r"Third-party \| [\d,]+ \|", l)][:2]:
        quote(p, l)
        lines.append([num(c) for c in l.split("|")[1:] if re.fullmatch(g["NUM"], c.strip())])
    n = len(SEGS[v])
    assert len(lines[0]) == len(lines[1]) == n + 2 and [x[-1] for x in lines] == rv[:2] and all(abs(sum(x[:-1]) - x[-1]) < 2 for x in lines), v
    quote(p, "\n".join([str(v), "$ million", " | ".join(SEGS[v] + ("Corporate", "Total")), "Revenue:", next(l for l in text(p).split("\n") if l.startswith("Third-party | "))]))
    seg = [[nm, a / 1000, pct(b, a)] for nm, a, b in zip(SEGS[v], lines[0], lines[1])]
    prod = row(p, r"Oil and gas production( available for sale)? \(thousand boe/d\)", 3)
    who, ck, rk, cl = sentence(p, WHO[v]), sentence(p, PRICES[v]), sentence(p, RIVALS), sentence(p, CLIMATE[v])
    exc = "".join(f"; {y} is excluded: {gone[y]}" for y in sorted(gone))
    nt = ("diluted EPS from continuing operations before accounting changes, on the ADS (two ordinary shares), each year from the latest annual "
          "report that gives it, all on IFRS; current-cost-of-supplies figures are not used: they leave out the effect of price changes on inventory, which "
          "recurs" + exc)
    prev = [x for x in OLD["dividends"] + DIVIDENDS if x["published"] <= pub(K[v])][-1]
    lab = f"FY{v % 100:02d}"
    cyc = f" (its one 'cyclical' is {CYC[v][1]}: '{quote(p, CYC[v][0])}')" if v in CYC else ""
    own = {k: [w, sentence(p, rx), of] for k, (w, rx, of) in OWN[v].items()}
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for dd in (e, r, s) for x in dd.values()}, key=lambda x: -int(x[2:])))),
        "company": "Shell plc", "exchange": "NYSE", "listed_symbol": "SHEL", "fy_label": lab, "kind": "DURABLE",
        "why": (f"'{who}'; '{ck}' '{rk}'; and among its risk factors '{cl}' (its own FY{v} 20-F); the report calls neither the business cyclical nor itself a "
                f"commodity business{cyc}, though prices move its earnings"),
        "why_theme_tail": True, "theme_doc": f"FY{v} 20-F", "theme_words": WORDS, "theme_own_words": own,
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_excluded": {str(y): x for y, x in sorted(gone.items())},
        "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pr[0] / rv[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"{lab} income before taxation {usdm(pr[0])} / revenue ${rv[0]:,.0f}M (FY{v} 20-F)",
        "prev_fy_sales_growth": pct(rv[1], rv[0]), "prev_fy_production_pct": pct(prod[1], prod[0]),
        "prev_fy_production_note": f"{prod[0]:,.0f} thousand boe a day available for sale vs {prod[1]:,.0f}, FY{v} 20-F",
        "tax_rate": round(tx[0] / pr[0], 4),
        "tax_note": f"{lab} effective rate: taxation {usdm(tx[0])} / income before taxation {usdm(pr[0])} (FY{v} 20-F)",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": lab, "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditure ${cap:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of share repurchases and ${paid:,.0f}M of dividends paid in {lab}",
        "business_line": "liquefied natural gas (Integrated Gas), oil and gas exploration and production (Upstream), " + (
            "refining and marketing (Oil Products), chemicals (Chemicals)" if v == 2021 else "fuel retail and lubricants (Marketing), refining, trading and chemicals (Chemicals and Products), power (Renewables and Energy Solutions)"),
        "normalization": nt, "groups": seg, "groups_basis": f"{lab} revenue from third parties by segment (FY{v} 20-F; corporate not shown)",
        "dividend_annual": round(prev["quarterly"] * 4, 4), "dividend_note": prev["note"], "dividend_published": prev["published"]})
    EVENTS.append({"published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged",
                   "heading": cl, "risk_quote": sentence(p, RISK[v]), "risk_short": RISK_S[v], "offering": sentence(p, OFFER[v]), "offering_short": OFFER_S[v],
                   "pricing_words": sentence(p, DIVEST[v])})
    EVENTS.append({"published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "theme": "EV", "kind": "ev_company_acknowledged",
                   "ev_quote": sentence(p, EVS[v]), "retail_quote": sentence(p, RETAIL[v]), **({"ev_lead": EV_LEAD[v]} if v in EV_LEAD else {})})

# ══════════════════════════════════════════════════════════════════
# 6. Company matters, text only: the first filing that states each, then the latest statement until the next annual report
# ══════════════════════════════════════════════════════════════════
S = {q: (SID[("results", q)], PREL[q], f"{q} release") for q, *_ in PRINT_SPEC}
S.update({y: (K[y], P20[y], f"FY{y} 20-F") for y in YEARS})
S.update({k: (SID[("news", k)], PNEWS[k], f"6-K of {pub(SID[('news', k)])}") for k in NEWS})
X = r"([^.]|\.\d|U\.S\.|L\.P\.)*\."                # the rest of a sentence
MATTERS = []
SPEC = []
for q in UPDATES:                                 # one rule for all: the note's sentence on gas trading, then the release's own first sentence on the quarter's income
    SPEC.append(("results update", f"update {q}", r"Trading (and optimisation results|& Optimisation( results)?:?) (in Integrated Gas |for Integrated Gas (\(including Renewables and Energy Solutions\) )?)?(is|are )?(is )?expected to be " + X))
    SPEC.append(("results update", q, r"Fourth quarter 2021 income attributable to Shell plc shareholders was " + X if q == "Q4 2021" else
                 r"Income attributable to Shell plc shareholders(, Adjusted Earnings, and Adjusted EBITDA)?(, compared with the \w+ quarter \d{4},| was driven) " + X))
SPEC += [
    ("share structure", "line", r"the assimilation of the A shares and B shares, the Simplification has now been implemented in full\."),
    ("Permian", "Q4 2021", r"In December 2021, we completed the sale of the Permian business in the USA\."),
    ("Russia", "gazprom", r"today announced its intention to exit its joint ventures with Gazprom and related entities" + X),
    ("Russia", "russia", r"today announced its intent to withdraw from its involvement in all Russian hydrocarbons" + X),
    ("Russia", 2021, r"On March 8, 2022, we announced our intention to withdraw from our involvement in all Russian hydrocarbons in a phased manner\."),
    ("Russia", "update Q1 2022", r"For the first quarter 2022 results, the post-tax impact from impairment of non-current assets and additional charges \(e\.g\. [^)]*\) relating to Russia activities are expected to be \$4 to \$5 billion\."),
    ("Russia", "Q1 2022", r"Income attributable to Shell plc shareholders also reflected post-tax charges of \$3\.9 billion related to the phased withdrawal from Russian oil and gas activities"),
    ("Russia", 2022, r"Shell announced in the first quarter 2022 its intent to withdraw from its ventures in Russia with Gazprom and related entities, and to end its involvement in the Nord Stream 2 pipeline project\."),
    ("Russia", "Q1 2023", r"In March 2023, we announced the completion of the withdrawal from our 50% interest in the Salym project in Russia" + X),
    ("reporting segments", "Q4 2021", r"With effect from 2022, our reporting segments will consist of Marketing, Renewables & Energy Solutions, Chemicals & Products, Integrated Gas, Upstream and Corporate" + X),
    ("reporting segments", 2021, r"We will integrate our electric mobility activities into Marketing, which is currently part of Oil Products, from 2022 onwards\."),
    ("reporting segments", "Q1 2022", r"With effect from 2022, our reporting segments consist of Integrated Gas, Upstream, Marketing, Chemicals and Products, Renewables and Energy Solutions, and Corporate" + X),
    ("reporting segments", "Q1 2024", r"From the first quarter 2024, Wholesale commercial fuels forms part of Mobility with inclusion in the Marketing segment \(previously Chemicals and Products segment\)\."),
    ("capital investment plan", 2021, r"For cash capital expenditure, the base capex to sustain our strategy is expected to be \$19-22 billion per annum\."),
    ("capital investment plan", 2022, r"For cash capital expenditure \(capex\), the 2023 outlook is in the \$23-27 billion range\."),
    ("capital investment plan", "day23", r"Capital spending reduced to \$22-25 billion per year for 2024 and 2025"),
    ("capital investment plan", 2025, r"We plan cash capital expenditure within the range of \$20--22 billion per year between 2025 and 2028, with \$21 billion in 2025\."),
    ("share buybacks", 2021, r"In February 2022, share buybacks of \$8\.5 billion for the first half of 2022 were announced\."),
    ("share buybacks", 2022, r"We completed our share buyback programmes in 2022 with a combined value of \$18\.4 billion\."),
    ("share buybacks", "day23", r"Shareholder distributions increased to 30-40% of cash flow from operations \(CFFO\) through the cycle"),
    ("share buybacks", 2023, r"Our target for shareholder distributions is 30-40% of cash flow from operations through the cycle\."),
    ("share buybacks", 2024, r"As announced as part of Capital Markets Day 2025, in total, Shell targets the distribution of 40-50% of cash flow from operations through the cycle to shareholders\."),
    ("share buybacks", "day25", r"Enhance shareholder distributions from 30-40% to 40-50% of cash flow from operations \(CFFO\) through the cycle"),
    ("share buybacks", 2025, r"We returned \$8\.5 billion to our shareholders through dividends and \$13\.9 billion through share buybacks in 2025\."),
    ("share buybacks", "pause", r"the programme is suspended from, and including, June 12, 2026 until, and including, market close on July 14, 2026, being the published date of the ARC shareholder meeting\."),
    ("share buybacks", "Q2 2026", r"comprising \$3\.0 billion of new share buybacks, plus \$1\.2 billion of share buybacks that were not undertaken during the previous programme\."),
    ("share buybacks", "Q3 2026", r"Today, Shell announces a share buyback programme of \$5\.0 billion which is expected to be completed by the fourth quarter 2026 results announcement\."),
    ("dividend", "day23", r"15% increase in dividend per share effective Q2 2023"),
    ("windfall taxes", "Q4 2022", r"Fourth quarter 2022 income attributable to Shell plc shareholders also included net gains of \$4\.2 billion due to the fair value accounting of commodity derivatives, partly offset by charges of \$1\.9 billion related to the EU solidarity contribution and the UK Energy Profits Levy" + X),
    ("Nigeria onshore", "Q4 2023", r"In January 2024, we reached an agreement to sell The Shell Petroleum Development Company of Nigeria Limited \(SPDC\) to Renaissance\."),
    ("Nigeria onshore", 2023, r"On January 16, 2024, Shell agreed to sell SPDC to Renaissance, subject to approvals by the Federal Government of Nigeria and other conditions\."),
    ("Nigeria onshore", 2024, r"On March 13, 2025, Shell completed the sale of SPDC to Renaissance\."),
    ("Singapore", "Q4 2023", r"Fourth quarter 2023 segment earnings also included net impairment charges and reversals of \$1,977 million mainly relating to the Chemicals assets in Singapore" + X),
    ("Singapore", "Q2 2024", r"In May 2024, we reached an agreement to sell our Energy and Chemicals Park in Singapore to CAPGC Pte\."),
    ("Singapore", "Q2 2025", r"In April 2025, we completed the previously announced sale of our Energy and Chemicals Park in Singapore to CAPGC Pte\."),
    ("Dutch climate case", "appeal", r"the Court of Appeal of The Hague overturned the District Court of The Hague’s 2021 ruling in the case brought against Shell plc by Milieudefensie" + X),
    ("UK North Sea", "Q4 2024", r"In December 2024, we, along with Equinor ASA, announced the combination of our UK offshore oil and gas assets and expertise to form a new company" + X),
    ("UK North Sea", 2024, r"On December 5, 2024, Shell and Equinor ASA, announced the combination of their UK offshore oil and gas assets and expertise to form a new company" + X),
    ("UK North Sea", "Q4 2025", r"Fourth quarter 2025 income attributable to Shell plc shareholders also included gains on disposal of assets, mainly related to the incorporation of the Adura joint venture in the UK"),
    ("UK North Sea", 2025, r"In December 2025, we and Equinor ASA completed a deal to combine our UK offshore oil and gas operations to form a new company Adura, which is a 50:50 joint venture\."),
    ("LNG Canada", "Q2 2025", r"In June 2025, we announced that the first cargo of liquefied natural gas \(LNG\) had left the LNG Canada facility on the west coast of Canada\."),
    ("LNG Canada", "Q3 2026", r"In September 2026, Shell took a final investment decision on LNG Canada Phase 2\."),
    ("BP", "bp", r"Shell wishes to clarify that it has not been actively considering making an offer for BP" + X),
    ("audit", "audit", r"EY was not in compliance with the SEC auditor independence rules\. As a result, Shell plc will today file an amendment to its filed Form 20-Fs for those years with new US audit opinions issued by EY\. The financial statements for 2023 and 2024 remain unchanged\."),
    ("Middle East", 2025, r"At the time of this Report's publication, world energy markets were being impacted by conflict in the Middle East\."),
    ("Middle East", "qatar", r"LNG production in Qatar has been shut down since early March\."),
    ("Middle East", "Q1 2026", r"Total oil and gas production, compared with the fourth quarter 2025, decreased by 4% mainly due to the impact of the Middle East conflict on Qatari volumes\."),
    ("Middle East", "Q3 2026", r"Total oil and gas production, compared with the first nine months 2025, decreased by 17%, mainly due to the impact of the Middle East conflict on Qatari volumes"),
    ("ARC Resources", "arc", r"has entered into a definitive agreement to acquire ARC Resources Ltd\. \(TSX: ARX\), an energy company focused on the Montney shale basin in British Columbia and Alberta, Canada\."),
    ("ARC Resources", "arcdone", r"The acquisition accelerates Shell's strategy by adding approximately 370 kboe/d immediately across liquids and gas" + X),
    ("ARC Resources", "Q3 2026", r"ARC’s shareholders received CAD 8\.20 in cash and 0\.40247 ordinary shares of Shell plc for each ARC share, resulting in an equity value of USD 14\.0 billion")]
bad = []
for key, src, rx in SPEC:
    sid, p, doc = S[src]
    try:
        MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, rx)})
    except AssertionError:
        bad.append((key, src, rx[:90]))
assert not bad, "\n".join(map(str, bad))
MATTERS.sort(key=lambda m: m["published"])
assert set(NEWS) - {"name"} == {src for _, src, _ in SPEC if src in NEWS}, "a news source without a matter"
for q in PREL:                                    # the out-of-scope readings: no results release of the range uses the words
    assert not re.search(r"(?i)\bcloud|e-?commerce|online retail|\bstreaming\b|crypto|bitcoin|generative|obesity", text(PREL[q])), q

SRC = {**OLD["sources"], **SOURCES}
assert len(SRC) == len(OLD["sources"]) + len(SOURCES)
F["sources"] = dict(sorted(SRC.items(), key=lambda kv: (kv[1]["published"], int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["dividends"] += DIVIDENDS
F["events"] += EVENTS
F["company_matters"] += MATTERS
used = {x for h in VINTAGES for x in h["sources"]} | {x["source"] for k in ("prints", "dividends", "events", "company_matters", "company_names", "listings") for x in F[k]}
assert set(SOURCES) <= used, set(SOURCES) - used
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_matters"):           # the older facts stand unchanged, in front
    assert F[k][:len(OLD[k])] == OLD[k] and all(a["published"] <= b["published"] for a, b in zip(F[k], F[k][1:])), k
assert F["rule_t"] == OLD["rule_t"] and all(F["sources"][k] == s for k, s in OLD["sources"].items())
blob = dump(F)
with open(os.path.join(D, "checklist_shel_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == blob
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(blob)
print(OUT, len(SOURCES), "new sources,", sum(map(len, g["CHECKLIST"].values())), "strings")
for x in RECAST:
    print("recast", *x)
for y, c in C.items():
    print(y, "net income, identified items, diluted EPS, diluted shares:", *c, f"-> without the items ${(c[0] - c[1]) / c[3]:.2f}")
