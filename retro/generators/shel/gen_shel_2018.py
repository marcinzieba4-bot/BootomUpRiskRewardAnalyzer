#!/usr/bin/env python3
"""
Extend retro/facts/SHEL.json (Royal Dutch Shell plc, NYSE: RDS.A, CIK 1306965) with 2018-2021 from the filings' converted rows.

    python3 -I retro/generators/shel/gen_shel_2018.py DIR [--check]

DIR is the download directory of the older generators (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2018-01-01 --to 2021-12-31 --forms 20-F 20-F/A 6-K 6-K/A
gen_shel_2014.py is run in memory up to its output, so every fact of 2008-2017 is read again from its filing, and the result must be the
committed 2008-2017 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its own
labelled row, every rate computed, every quoted sentence asserted in its own filing, DIR/checklist_shel_2018.json written for
retro/tools/verbatim.py. No filing accepted after 2021-12-31 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "9817e65687be38a90e7589ece33da48b534c0e8bef087d38d2753668a8374c48"
END = "2021-12-31"
with open(os.path.join(HERE, "gen_shel_2014.py"), encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("blob = dump(F)\n")
g1 = {"__file__": os.path.join(HERE, "gen_shel_2014.py"), "__name__": "gen_shel_2014"}
exec(compile(_head, g1["__file__"], "exec"), g1)
g, dump, OLD = g1["g"], g1["dump"], g1["F"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT, RATIO = g["D"], g["CHECK"], g["OUT"], g["RATIO"]
g["CHECKLIST"].clear()                            # the checklist of this range only
SOURCES = {}
g["SOURCES"] = SOURCES                            # add() fills it with this range's sources
(dated, path, text, norm, quote, sentence, num, find, row, pct, usd, add, SH, MONTH, P20, K, EPSO, REV, SHO, PX, DAYS, hl, near, GAPS) = (g[k] for k in (
    "dated", "path", "text", "norm", "quote", "sentence", "num", "find", "row", "pct", "usd", "add", "SH", "MONTH", "P20", "K", "EPSO", "REV",
    "SHO", "PX", "DAYS", "hl", "near", "GAPS"))
eps_of, rev_of, shares_of, last = g["eps_of"], g["rev_of"], g["shares_of"], g1["last"]
FN = r"[\d,¹²³⁴⁵]*"                                # the footnote marks after a row's label


def qrow(p, label, after=None, nth=0):
    """A release's row (quarter, year-ago quarter, year to date): the definition column ('C') and the footnote marks of 2020 ('³', as a cell or
    after a figure) are left out."""
    cs = [c.strip() for c in find(p, label, after, nth).split("|")]
    i = next(k for k, c in enumerate(cs) if re.fullmatch(label, c))
    cs = [c if k == i else c.rstrip("¹²³⁴⁵") for k, c in enumerate(cs)]
    pre, post = ([c for c in part if c and not re.fullmatch(r"[A-Z]|Note \d+", c)] for part in (cs[:i], cs[i + 1:]))
    a = [num(c) for c in (post[:3] if not pre else pre[:3])]
    assert len(a) == 3, (p, label)
    return a[0], a[2], [] if not pre else [num(c) for c in post[:2]]


# ══════════════════════════════════════════════════════════════════
# 1. Sources, numbered from RS129 by the day they became public
# ══════════════════════════════════════════════════════════════════
YEARS = (2017, 2018, 2019, 2020)
TWENTYF = {2017: "0001564590-18-005735", 2018: "0001564590-19-007740", 2019: "0001306965-20-000014", 2020: "0001306965-21-000025"}
# quarter: (results accession, file, dividend accession; none where the results release is the first filing that declares the dividend)
PRINT_SPEC = [("Q4 2017", "0001193125-18-028656", "EX-99.2", "0001193125-18-028666"),
              ("Q1 2018", "0001193125-18-133274", "EX-99.2", "0001193125-18-133075"),
              ("Q2 2018", "0001193125-18-226958", "EX-99.2", "0001193125-18-226713"),
              ("Q3 2018", "0001193125-18-315511", "EX-99.2", "0001193125-18-314891"),
              ("Q4 2018", "0001193125-19-023413", "EX-99.2", "0001193125-19-023268"),
              ("Q1 2019", "0001193125-19-134271", "EX-99.2", "0001193125-19-134093"),
              ("Q2 2019", "0001564590-19-028411", "6-K", "0001193125-19-209714"),
              ("Q3 2019", "0001193125-19-280010", "EX-99.2", "0001193125-19-279838"),
              ("Q4 2019", "0001171843-20-000590", "EX-99.2", "0001171843-20-000589"),
              ("Q1 2020", "0001171843-20-003086", "6-K", "0001171843-20-003095"),
              ("Q2 2020", "0001306965-20-000020", "EX-99.2", "0001171843-20-005386"),
              ("Q3 2020", "0001306965-20-000029", "EX-99.2", "0001171843-20-007359"),
              ("Q4 2020", "0001306965-21-000004", "EX-99.2", "0001171843-21-000732"),
              ("Q1 2021", "0001306965-21-000032", "EX-99.2", None),
              ("Q2 2021", "0001306965-21-000043", "EX-99.2", "0001171843-21-005233"),
              ("Q3 2021", "0001306965-21-000047", "EX-99.2", "0001171843-21-007236")]
NEWS = {"tax": ("0001193125-18-002517", "6-K", "implications of the United States tax reform legislation (6-K)"),
        "buyback18": ("0001193125-18-226728", "6-K", "start of a share buyback programme (6-K)"),
        "lngcanada": ("0001193125-18-292936", "6-K", "investment decision on LNG Canada (6-K)"),
        "day19": ("0001193125-19-164775", "6-K", "management day of June 2019 (6-K)"),
        "update1q20": ("0001171843-20-002186", "EX-99.1", "update on the first quarter 2020 results (6-K, exhibit 99.1)"),
        "resilience": ("0001171843-20-002186", "EX-99.2", "measures of March 2020 (6-K, exhibit 99.2)"),
        "press3q20": ("0001171843-20-007363", "6-K", "strategic direction and cash allocation of October 2020 (6-K)"),
        "update4q20": ("0001171843-20-008667", "6-K", "update on the fourth quarter 2020 results (6-K)"),
        "update1q21": ("0001171843-21-002354", "6-K", "update on the first quarter 2021 results (6-K)"),
        "update2q21": ("0001171843-21-004764", "6-K", "update on the second quarter 2021 results (6-K)"),
        "update3q21": ("0001171843-21-006891", "6-K", "update on the third quarter 2021 results (6-K)"),
        "permian": ("0001171843-21-007034", "6-K", "agreement to sell the Permian business (6-K)"),
        "target21": ("0001171843-21-007235", "6-K", "emissions target of October 2021 (6-K)"),
        "thirdpoint": ("0001171843-21-007249", "6-K", "statement on the letter of Third Point LLC (6-K)"),
        "circular": ("0001171843-21-007928", "EX-99.1", "circular on the share structure (6-K, exhibit 99.1)"),
        "buyback21": ("0001171843-21-008275", "6-K", "share buybacks from the Permian proceeds (6-K)"),
        "vote21": ("0001171843-21-008452", "6-K", "result of the general meeting of December 2021 (6-K)"),
        "timetable": ("0001171843-21-008633", "6-K", "timetable of the share structure change (6-K)")}
want = []                                         # (accession, title, path, supports, key)
acc_time = lambda acc: g["ROWS"]["shel"][acc][1]
PREL, PDIV, PNEWS, SID = {}, {}, {}, {}
for y, acc in TWENTYF.items():
    P20[y] = path("shel", acc, "20-F__*.rows.txt")
    want.append((acc, f"{SH} FY{y} 20-F", P20[y], f"FY{y} history vintage: five-year data, statements, revenue by segment, production, risk factors", ("20-F", y)))
for q, acc, doc, dacc in PRINT_SPEC:
    PREL[q] = path("shel", acc, f"{doc}__*.rows.txt")
    want.append((acc, f"{SH} {q} results (6-K{'' if doc == '6-K' else ', exhibit 99.2'})", PREL[q], f"{q} results, volumes, capital investment" + ("" if dacc else ", interim dividend"), ("results", q)))
    if dacc:
        PDIV[q] = path("shel", dacc, "6-K__*.rows.txt")
        want.append((dacc, f"{SH} {q} interim dividend (6-K)", PDIV[q], f"the {q} interim dividend per share", ("dividend", q)))
for k, (acc, doc, title) in NEWS.items():
    PNEWS[k] = path("shel", acc, f"{doc}__*.rows.txt")
    want.append((acc, f"{SH}, {title}", PNEWS[k], "company matters, text only", ("news", k)))
want.sort(key=lambda w: (dated("shel", w[0])[0], acc_time(w[0])))
for i, (acc, title, p, sup, key) in enumerate(want):
    SID[key] = f"RS{129 + i}"
    add(SID[key], "shel", acc, title, p, sup)
pub = lambda sid: SOURCES[sid]["published"]
for y in YEARS:
    K[y] = SID[("20-F", y)]
for q, *_ in PRINT_SPEC:                          # results and dividend are announced the same day; the Q2 2019 report was filed a day later, after the close
    if ("dividend", q) in SID:
        assert (pub(SID[("results", q)]), pub(SID[("dividend", q)])) == ("2019-08-05", "2019-08-01") if q == "Q2 2019" else \
            pub(SID[("results", q)]) == pub(SID[("dividend", q)]), q
assert all("2018-01-01" <= s["published"] <= END for s in SOURCES.values())

# ══════════════════════════════════════════════════════════════════
# 2. The listing and the prices (the New York price tables end with the FY2017 20-F)
# ══════════════════════════════════════════════════════════════════
n0 = len(GAPS)
adr = {}
for y in YEARS:
    p = P20[y]
    assert "| RDS.A | RDS.B" in find(p, r"RDS\.A", r"^Ticker symbol Amsterdam")
    adr[y] = sentence(p, r"Each ADS represents two €0\.07 shares of Royal Dutch Shell plc deposited under the agreement\.")
    assert bool(re.search(r"(?im)^ANNUAL SHARE PRICES", text(p))) == (y == 2017), y
near((*hl("2017-01-01", "2017-12-31"), PX[max(d for d in DAYS if d <= "2017-12-31")][2]), last(row(P20[2017], "2017", 6, r"(?i)^ANNUAL SHARE PRICES"), 3), 2017)
for k in range(4):
    v = row(P20[2017], f"Q{k + 1}", 8, [r"(?i)^QUARTERLY SHARE PRICES", "^2017$"])[4:6]
    near(hl(f"2017-{3 * k + 1:02d}-01", f"2017-{3 * k + 3:02d}-31"), v, (2017, k))
gaps = GAPS[n0:]
F["ads_ratio"]["quotes_2018_2021"] = [{"source": K[y], "quote": adr[y]} for y in YEARS]
F["ads_ratio"]["price_checks_2018_2021"] = (f"{len(gaps)} annual and quarterly New York price ranges of 2017 in the FY2017 20-F match Yahoo's highs, lows and year-end close: "
                                            f"{sum(x < 0.011 for x in gaps)} within a cent, the widest gap ${max(gaps):.2f}; the later 20-Fs print no price table")

# ══════════════════════════════════════════════════════════════════
# 3. The annual figures of each new 20-F (IFRS, five years each)
# ══════════════════════════════════════════════════════════════════
SEL = r"(?i)^SELECTED FINANCIAL DATA$"
for y in YEARS:
    p, yrs = P20[y], range(y, y - 5, -1)
    for yy, a, b, c in zip(yrs, row(p, r"Diluted earnings per €0\.07 ordinary share", 5, SEL), row(p, r"Revenue", 5, SEL),
                           row(p, r"Diluted weighted average number of A and B shares", 5, SEL)):
        EPSO[(y, yy, "IFRS")], REV[(y, yy, "IFRS")], SHO[(y, yy)] = a, b, c
RESTATED = [(y, yy, a, b) for D0 in (EPSO, REV) for y in YEARS for yy in range(y - 1, y - 5, -1) for a, b in [(D0[(y - 1, yy, "IFRS")], D0[(y, yy, "IFRS")])] if a != b]
assert RESTATED == [], RESTATED                   # no report of the range restates an earlier year's EPS or revenue

# ══════════════════════════════════════════════════════════════════
# 4. Prints: each results release (its own rows; per share on the ADR)
# ══════════════════════════════════════════════════════════════════
ORD = ["First", "Second", "Third", "Fourth"]
Y = r"([^.]|\.\d)*\."                              # the rest of a sentence
DIVS = r"Total dividends distributed to (Royal Dutch Shell plc )?shareholders in the quarter were \$\d+\.\d billion" + Y
CASHDIV = r"Cash dividends paid to Royal Dutch Shell plc shareholders were \$\d+\.\d billion in the {} quarter {} compared with" + Y
BOUGHT = {"Q3 2018": r"In October, the first tranche of the share buyback programme was completed" + Y, "Q4 2018": r"In January 2019, the second tranche of the share buyback programme was completed" + Y,
          "Q1 2019": r"In aggregate, since the launch of the share buyback programme, 215\.7 million" + Y,
          "Q2 2019": r"In aggregate, since the launch of the share buyback programme, almost 294 million A ordinary shares have been bought back for cancellation for a consideration of \$9\.25 billion",
          "Q3 2019": r"Since the launch of the programme, Shell has bought back" + Y, "Q4 2019": r"Since the launch of the programme, Shell has bought back" + Y,
          "Q1 2020": r"Since the launch of the programme, Shell has bought back" + Y, "Q2 2021": r"Share buybacks of \$2 billion launched today" + Y,
          "Q3 2021": r"During the quarter, \$1\.0 billion of share buybacks were completed" + Y}
OUTLOOK = {"Q4 2017": r"Compared with the first quarter 2017, Upstream earnings are expected to be negatively impacted by a reduction of some 270 thousand boe/d" + Y}
NETTED = r"The effect on revenue for the {} quarter 2020 is a reduction of \$[\d,]+ million"
NO_DATE = ("Q1 2018", "Q2 2018", "Q1 2019", "Q2 2019", "Q1 2020", "Q2 2020", "Q1 2021", "Q2 2021")   # releases that name no date for the next one
S0, C = r"(?i)^CONSOLIDATED STATEMENT OF INCOME$", {}
usdm = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
NETREV = {}


def read_print(q, p, sid, acc, pubd):
    nq, fy = int(q[1]), int(q[3:])
    t, o = norm(text(p)), ORD[nq - 1]
    rev, pre, tax = (qrow(p, k, S0) for k in ("Revenue" + FN, r"Income(/\(loss\))? before taxation" + FN, r"Taxation charge(/\(credit\))?" + FN))
    eps = qrow(p, r"Diluted earnings per share( \(\$\))?" + FN, S0)
    new = (fy, nq) >= (2020, 2)                    # Adjusted Earnings in the summary, the current-cost figure a share only without identified items
    ce = (qrow(p, r"Basic CCS earnings per share \(\$\)") if not new else qrow(p, r"Adjusted Earnings per share \(\$\)") if (fy, nq) >= (2020, 4) else
          qrow(p, "Adjusted Earnings" + FN, r"SUMMARY OF UNAUDITED RESULTS"))       # Q2 and Q3 2020: in dollars only
    item = qrow(p, r"Less: Identified items attributable to Royal Dutch Shell plc shareholders" if new else "Of which: Identified items" + FN)
    oil = qrow(p, r"Oil [Pp]roducts sales volumes \(thousand b/d\)")
    chem = qrow(p, r"Chemicals sales volumes \(thousand tonnes\)")
    dsh = qrow(p, r"Diluted earnings per share \(million\)")
    cash = row(p, "Cash and cash equivalents" + FN, (2, 3))
    prod = qrow(p, r"Total production available for sale \(thousand boe/d\)")
    d = dt.date.fromisoformat(pubd)
    m1, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    no, ny = ORD[nq % 4], fy + (nq == 4)
    nx = re.search(rf"{no} quarter {ny}( and (?:full|half) year)? results and dividends are scheduled to be announced on ([A-Z][a-z]+ \d+, \d{{4}})", t)
    assert bool(nx) == (q not in NO_DATE), q
    if nx:
        quote(p, nx.group(0))
    cap_name = "Capital investment" if fy < 2020 else "Cash capital expenditure"
    c = qrow(p, cap_name + FN)
    ret = sentence(p, DIVS if fy < 2021 else CASHDIV.format(o.lower(), fy))
    if q in BOUGHT:
        ret += "' '" + sentence(p, BOUGHT[q])
    out_s = sentence(p, OUTLOOK.get(q, r"(Compared with the \w+ quarter \d{4}, )?Upstream production is expected to be" + Y))
    sentence(p, r"Corporate[^.]{0,130}expected to be a net (charge|expense) of (approximately )?\$" + Y)
    note = f"revenue {usdm(rev[0])} vs {usdm(rev[1])}"
    if fy == 2020:                                # contracts reported net from 2020-01-01, the comparatives left gross: the release's own words, no figure changed
        net = sentence(p, NETTED.format(o.lower()))
        NETREV[q] = num(re.search(r"\$([\d,]+) million", net).group(1))
        sentence(p, r"With effect from January 1, 2020, additional contracts are classified as held for trading purposes and consequently revenue is reported on a net rather than gross basis\.")
        note += (f"; additional trading contracts are reported net from 2020-01-01 and the year-ago figure is not restated: '{net}'")
        basis = sentence(p, r"Sales volumes would be [\d,]+ thousand b/d in the \w+ quarter 2020 on a comparable basis with 2019\.")
        note += f"; of oil products: '{basis}'"
    prod_s = f"{prod[0]:,.0f} thousand boe a day available for sale against {prod[1]:,.0f} a year earlier"
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"6-K accepted {dated('shel', acc)[1]}",
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[nq - 1]}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": prod[0], "oe_prior_kbd": prod[1],
                 "pps_kbd": oil[0], "pps_prior_kbd": oil[1], "chem_kt": chem[0], "chem_prior_kt": chem[1]},
         "sales_note": note,
         "pretax_margin_note": f"income before taxation {usdm(pre[0])} vs {usdm(pre[1])}",
         "production_note": prod_s, "production_own_words": True, "eps_q": round(eps[0] * RATIO, 2), "eps_q_prior": round(eps[1] * RATIO, 2),
         "eps_note": (f"diluted EPS {usd(eps[0])} vs {usd(eps[1])} per ordinary share, two to one ADR; shown only: on the company's current-cost-of-supplies basis "
                      + (f"and without identified items {f'{usd(ce[0])} vs {usd(ce[1])} (Adjusted Earnings, basic)' if (fy, nq) >= (2020, 4) else f'{usdm(ce[0])} vs {usdm(ce[1])} (Adjusted Earnings)'}; identified items" if new else
                         f"{usd(ce[0])} vs {usd(ce[1])} (basic), and identified items")
                      + f" of {'-' if item[0] < 0 else '+'}${abs(item[0]):,.0f}M" + ("" if new else " in it")),
         "diluted_shares_m": round(dsh[0] / RATIO, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", **({"capex_name": cap_name} if fy >= 2020 else {}), "capex_note": f"${c[0]:,.0f}M vs ${c[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {ny} results" + (f" (scheduled for {nx.group(2)})" if nx else ""), "cash_return_text": f"'{ret}'", "outlook_quote": out_s,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m1, 2), "pretax_margin_bp": round((m1 - m0) * 100, 1),
         "production_pct": pct(prod[1], prod[0]), "product_sales_pct": pct(oil[1], oil[0]), "chemical_sales_pct": pct(chem[1], chem[0])}
    if nq == 4:
        fr, fp, ft, fe, fi, fo = rev[2], pre[2], tax[2], eps[2], item[2], prod[2]
        lab = f"FY{fy % 100:02d}"
        ni = qrow(p, r"Income/\(loss\) attributable to Royal Dutch Shell plc shareholders", S0)[2]
        C[fy] = (ni[0], fi[0], fe[0], dsh[2][0])
        # the test of a distorted year (the AAPL FY2002 rule): listed one-offs above net income, reported EPS under half the figure without them;
        # its mirror for benefits; and a loss year, which has no P/E and no published figure without only its one-offs
        wo = (ni[0] - fi[0]) / dsh[2][0]
        loss = fe[0] <= 0
        assert loss == (fy == 2020) and (loss or (-fi[0] < ni[0] and wo / 2 < fe[0] < wo * 2)), (fy, C[fy])
        ccs_ex = qrow(p, r"Adjusted Earnings per share \(\$\)" if new else r"Basic CCS earnings per share excl\. identified items" + FN + r" \(\$\)")[2][0]
        P["fy_actual"] = {
            "fy": fy, "fy_label": lab, "eps_normalized": None if loss else round(fe[0] * RATIO, 2), "revenue_usd_b": fr[0] / 1000, "diluted_shares_m": round(dsh[2][0] / RATIO, 3),
            "normalization_note": (f"{lab} is excluded" if loss else f"{lab} ${fe[0] * RATIO:.2f}, twice the {q} release's diluted ${fe[0]:.2f} per ordinary share"),
            "pretax_margin": round(fp[0] / fr[0] * 100, 2),
            "pretax_margin_note": f"{lab} income before taxation {usdm(fp[0])} / revenue ${fr[0]:,.0f}M ({q} release)",
            "sales_growth": pct(fr[1], fr[0]), "production_pct": pct(fo[1], fo[0]),
            "production_note": f"{fo[0]:,.0f} thousand boe a day vs {fo[1]:,.0f}, {q} release",
            "tax_rate": round(ft[0] / fp[0], 4),
            "tax_note": f"{lab} effective rate: taxation {usdm(ft[0])} / income before taxation {usdm(fp[0])}"}
        assert (fe[1], fr[1]) == (EPSO[(fy - 1, fy - 1, "IFRS")], REV[(fy - 1, fy - 1, "IFRS")]), q      # no release restates the year before
        if loss:
            P["fy_actual"]["excluded_note"] = (
                f"a loss, reported -${-fe[0] * RATIO:.2f} an ADR: the {q} release lists net charges of ${-fi[0]:,.0f}M in identified items against a loss of ${-ni[0]:,.0f}M, "
                f"and gives no figure without only them (its ${ccs_ex:.2f} per ordinary share is on the current-cost-of-supplies basis)")
    return P


PRINTS, DIVIDENDS = [], []
for q, acc, doc, dacc in PRINT_SPEC:
    sid = SID[("results", q)]
    P = read_print(q, PREL[q], sid, acc, pub(sid))
    if dacc:                                      # the dividend per ordinary share, in its own announcement; two to one ADR
        dsid, by = SID[("dividend", q)], "interim dividend announcement"
        dq = re.search(r"interim dividend in respect of the (first|second|third|fourth) quarter (?:of )?(20\d\d) of US\$ ?(0\.\d+) per A (?:and B )?ordinary share", norm(text(PDIV[q])))
        quote(PDIV[q], dq.group(0))
        assert (dq.group(1), int(dq.group(2))) == (ORD[P["q"] - 1].lower(), P["fy"]), q
        per = dq.group(3)
    else:                                         # the separate announcement was accepted after the close of the release's day
        dsid, by = sid, "results release"
        per = re.search(r"\$(0\.\d+)", sentence(PREL[q], r"Dividends declared to Royal Dutch Shell plc shareholders for the quarter amount to \$0\.\d+ per share")).group(1)
    rate = round(float(per) * RATIO, 4)
    adr_s = f"{rate:.2f}" if round(rate, 2) == rate else f"{rate:g}"
    DIVIDENDS.append({"published": pub(dsid), "source": dsid, "quarterly": rate, "note": f"${per} per ordinary share, ${adr_s} per ADR for {q} ({by})"})
    PRINTS.append(P)

# each year-ago column against the year-ago release's own figure: the differences are listed
RECAST, ALL = [], OLD["prints"] + PRINTS
for i, p in enumerate(ALL):
    for o in ALL[:i]:
        if (o["fy"], o["q"]) == (p["fy"] - 1, p["q"]) and p in PRINTS:
            for k in ("rev_m", "pretax_m", "oe_kbd", "pps_kbd", "chem_kt"):
                k0 = k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")
                if o["raw"][k] != p["raw"][k0]:
                    RECAST.append([p["quarter"], k, o["raw"][k], p["raw"][k0]])
F["recast_comparatives"]["rows"] += RECAST

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one; the words of each report on the energy transition and on electric vehicles
# ══════════════════════════════════════════════════════════════════
WHO = {2017: r"We are one of the world’s largest independent energy companies in terms of market capitalisation, cash flow from operating activities, and production levels\.",
       2019: r"Shell is an international energy company engaged in the principal aspects of the oil and gas industry and reports its business through the segments: Integrated Gas, Upstream, Downstream, and Corporate\.",
       2020: r"Shell is an international energy company engaged in the principal aspects of the oil and gas industry and reports its business through segments\."}
WHO[2018] = WHO[2017]
PRICES = {2017: r"We are exposed to fluctuating prices of crude oil, natural gas, oil products and chemicals\.",
          2019: r"We are exposed to macroeconomic risks including fluctuating prices of crude oil, natural gas, oil products and chemicals\."}
PRICES[2018], PRICES[2020] = PRICES[2017], PRICES[2019]
RIVALS = {2017: r"We face competition in each of our businesses\. We seek to differentiate our products; however, many of them are competing in commodity-type markets\.",
          2020: r"In the crude oil, natural gas, Oil Products and Chemicals businesses we seek to differentiate our products, but many of them are competing in commodity-type markets\."}
RIVALS[2018] = RIVALS[2019] = RIVALS[2017]
CLIMATE = {2017: r"Rising climate change concerns have led and could lead to additional legal and/or regulatory measures which could result in project delays or cancellations, a decrease in demand for fossil fuels, potential litigation and additional compliance obligations\.",
           2020: r"Rising climate change concerns and the effects of the energy transition have led and could lead to a decrease in demand and potentially affect prices for fossil fuels\."}
CLIMATE[2018] = CLIMATE[2019] = CLIMATE[2017]
LOWER = r" This could result in lower revenue and, in the long term, potential impairment of certain assets\."
RISK = {2017: r"We also expect that GHG regulation will focus more on suppressing demand for fossil fuels" + Y + LOWER,
        2018: r"We also expect that GHG regulation, as well as emission reduction actions by customers, will continue to focus more on suppressing demand for fossil fuels" + Y + LOWER,
        2019: r"We also expect that GHG regulation, as well as emission reduction actions by customers, will continue to result in suppression of demand for fossil fuels" + Y + LOWER,
        2020: r"We also expect that actions by customers to reduce their emissions will continue to lower demand and potentially affect prices for fossil fuels, as will GHG emissions regulation" + Y}
RISK_S = {2017: "'a decrease in demand for fossil fuels'", 2020: "'a decrease in demand' for fossil fuels"}
RISK_S[2018] = RISK_S[2019] = RISK_S[2017]
OFFER = {2017: r"Our New Energies unit, which we created in 2016, invested in commercial opportunities linked to the energy transition in 2017\.",
         2018: r"Our New Energies business explores emerging opportunities linked to the energy transition and invests in those where we believe sufficient value is available\.",
         2019: r"Our New Energies business explores emerging opportunities linked to the energy transition and invests in those where we see sufficient value\.",
         2020: r"In New Energies, which was rebranded to Renewables and Energy Solutions in 2021, we are exploring emerging opportunities and investing in those where we believe sufficient commercial value is available\."}
OFFER_S = {2017: "the New Energies unit created in 2016", 2018: "the New Energies business", 2019: "the New Energies business", 2020: "New Energies, rebranded to Renewables and Energy Solutions in 2021"}
DIVEST = {2017: r"some groups are pressuring certain investors to divest their investments in fossil fuel companies\. If this were to continue, it could have a material adverse effect on the price of our securities",
          2020: r"Some groups are putting pressure on certain investors to divest their investments in fossil fuel companies\. If this were to continue, it could have a material adverse effect on the price of our securities"}
DIVEST[2018] = DIVEST[2019] = DIVEST[2017]
GOVT = r"Government actions may also affect the prices of crude oil, natural gas, oil products and chemicals\. This could happen, for example, {} lower-carbon electric vehicles" + Y
EVS = {2018: RISK[2018], 2019: GOVT.format("by promoting the sale of"), 2020: GOVT.format("if governments promote the sale of")}
RETAIL = {2018: r"There were more than 44,000 Shell-branded retail stations operating in over 75 countries at the end of 2018\.",
          2019: r"Shell is the world’s largest mobility retailer, by number of sites, with 45,000 service stations operating in close to 80 countries at the end of 2019\.",
          2020: r"Shell is the world’s largest mobility retailer, by number of sites, with almost 46,000 service stations operating in nearly 80 countries at the end of 2020\."}
WORDS = {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "cryptocurrency"}
SEGS = {2017: ("Integrated Gas", "Upstream", "Downstream"), 2020: ("Integrated Gas", "Upstream", "Oil Products", "Chemicals")}
SEGS[2018] = SEGS[2019] = SEGS[2017]
CYC = {2019: ("stronger than expected cyclical recoveries", "of economic growth in some regions"), 2020: ("balancing cyclical performance", "of executive pay")}
VINTAGES, EVENTS = [], []
for v in YEARS:
    p, yrs = P20[v], range(v - 9, v + 1)
    hits = [m.lower() for m in re.findall(r"(?i)cyclical|commodity business|commodity cycle|\bcloud|e-?commerce|online retail|\bstreaming\b|crypto|bitcoin|blockchain", text(p))]
    assert hits == {2019: ["cyclical"], 2020: ["e-commerce", "cyclical"]}.get(v, []), (v, hits, "a word the kind or a theme's reading rests on")
    gone = {a["fy_actual"]["fy"]: a["fy_actual"]["excluded_note"] for a in ALL if a.get("fy_actual") and a["fy_actual"].get("excluded_note") and a["fy_actual"]["fy"] in yrs}
    assert set(gone) == ({2015, 2020} if v == 2020 else {2015}), v
    e, r = {y: eps_of(y, v) for y in yrs if y not in gone}, {y: rev_of(y, v) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs}
    stm, cfh = r"(?i)^CONSOLIDATED STATEMENT OF INCOME \| \$ million$", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS \| \$ million$"
    y3 = lambda lab, a: last(row(p, lab, (3, 4), a), 3)
    rv, pr, tx = y3(r"Revenue", stm), y3(r"(Income|\(Loss\)/income) before taxation", stm), y3(r"Taxation( charge(/\(credit\))?| \(credit\)/charge)", stm)
    assert rv[0] == r[v][0]
    ocf = y3(r"Cash flow from operating activities", cfh)[0]
    cap = -y3(r"Capital expenditure", cfh)[0]
    paid, bb = -y3(r"Royal Dutch Shell plc shareholders", cfh)[0], -y3(r"Repurchases of shares", cfh)[0]
    seg = []
    for nm in SEGS[v]:
        a, b, _ = row(p, r"Third parties", 3, [r"(?i)^REVENUE BY BUSINESS SEGMENT", f"^{nm}$"])
        seg.append([nm, a / 1000, pct(b, a)])
    prod = row(p, r"Oil and gas production \(thousand boe/d\)", 3)
    who, ck, rk, cl = (sentence(p, x[v]) for x in (WHO, PRICES, RIVALS, CLIMATE))
    exc = "".join(f"; {y} is excluded: {gone[y]}" for y in sorted(gone))
    nt = ("diluted EPS from continuing operations before accounting changes, on the Class A ADS (two ordinary shares), each year from the latest annual "
          "report that gives it, all on IFRS; current-cost-of-supplies figures are not used: they leave out the effect of price changes on inventory, which "
          "recurs" + exc)
    prev = [x for x in OLD["dividends"] + DIVIDENDS if x["published"] <= pub(K[v])][-1]
    lab = f"FY{v % 100:02d}"
    cyc = f" (its one 'cyclical' is {CYC[v][1]}: '{quote(p, CYC[v][0])}')" if v in CYC else ""
    own = {"ECOMMERCE": ["e-commerce", quote(p, "the forefront of retailing and customer service, which extended in more recent years to e-commerce and the digital arena"), "only of a director's career"]} if v == 2020 else {}
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for dd in (e, r, s) for x in dd.values()}, key=lambda x: -int(x[2:])))),
        "company": "Royal Dutch Shell plc", "exchange": "NYSE", "listed_symbol": "RDS.A", "fy_label": lab, "kind": "DURABLE",
        "why": (f"'{who}'; '{ck}' '{rk}'; and among its risk factors '{cl}' (its own FY{v} 20-F); the report calls neither the business cyclical nor itself a "
                f"commodity business{cyc}, though prices move its earnings"),
        "why_theme_tail": True, "theme_doc": f"FY{v} 20-F", "theme_words": WORDS, **({"theme_own_words": own} if own else {}),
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
        "cash_return_text": f"{f'${bb:,.0f}M of' if bb else 'no'} share repurchases and ${paid:,.0f}M of dividends paid in {lab}",
        "business_line": "liquefied natural gas (Integrated Gas), oil and gas exploration and production (Upstream), refining" + (
            ", marketing and chemicals (Downstream)" if v < 2020 else " and marketing (Oil Products), chemicals (Chemicals)"),
        "normalization": nt, "groups": seg, "groups_basis": f"{lab} revenue from third parties by segment (FY{v} 20-F; corporate not shown)",
        "dividend_annual": round(prev["quarterly"] * 4, 4), "dividend_note": prev["note"], "dividend_published": prev["published"]})
    EVENTS.append({"published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged",
                   "heading": cl, "risk_quote": sentence(p, RISK[v]), "risk_short": RISK_S[v], "offering": sentence(p, OFFER[v]), "offering_short": OFFER_S[v],
                   "pricing_words": sentence(p, DIVEST[v])})
    if v >= 2018:                                 # the reports in force from EV's live date (2020-01-01)
        EVENTS.append({"published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "theme": "EV", "kind": "ev_company_acknowledged",
                       "ev_quote": sentence(p, EVS[v]), "retail_quote": sentence(p, RETAIL[v])})

# ══════════════════════════════════════════════════════════════════
# 6. Company matters, text only: the first filing that states each, then the latest statement until the next annual report
# ══════════════════════════════════════════════════════════════════
S = {q: (SID[("results", q)], PREL[q], f"{q} release") for q, *_ in PRINT_SPEC}
S.update({y: (K[y], P20[y], f"FY{y} 20-F") for y in YEARS})
S.update({k: (SID[("news", k)], PNEWS[k], f"6-K of {pub(SID[('news', k)])}") for k in NEWS})
X = r"([^.]|\.\d|U\.S\.|L\.P\.)*\."                # the rest of a sentence
MATTERS = []
SPEC = [
    ("US tax law", "tax", r"on the basis of the third quarter 2017 financial statements, Shell would have incurred an estimated charge to earnings of \$2\.0 to 2\.5 billion" + X),
    ("US tax law", "Q4 2017", r"Fourth quarter 2017 includes a non-cash charge of \$2,014 million related to the impact of the US tax reform legislation\."),
    ("US tax law", 2017, r"There was also a charge in 2017 as a result of US tax reform legislation\."),
    ("scrip dividend", "Q4 2017", r"In November, Shell announced the cancellation of the Scrip Dividend Programme from the fourth quarter 2017\."),
    ("asset sales", 2017, r"Our \$30 billion divestment programme for 2016-18 made good progress in 2017\."),
    ("asset sales", "Q4 2018", r"We delivered on our promises for the year, including the completion of the \$30 billion divestment programme" + X),
    ("asset sales", 2018, r"We delivered on our promises for the year, including completing our \$30-billion divestment programme" + X),
    ("asset sales", 2019, r"Following the successful delivery of our \$30 billion divestment programme during 2016-18, divestments are expected to amount to more than \$10 billion over the 2019-2020 period\."),
    ("asset sales", 2020, r"In addition, we expect operating costs to be no higher than \$35 billion and to deliver a divestment programme totalling around \$4 billion a year in this period\."),
    ("capital investment plan", 2017, r"We expect our annual organic capital investment to remain between \$25 billion and \$30 billion until 2020" + X),
    ("capital investment plan", 2018, r"Our capital investment outlook remains between \$25 billion and \$30 billion a year until 2020\."),
    ("capital investment plan", 2019, r"Our cash capital expenditure is expected to be at the lower end of the \$24 billion to \$29 billion range in 2020\."),
    ("capital investment plan", "resilience", r"reduction of cash capital expenditure to \$20 billion or below for 2020 from a planned level of around \$25 billion"),
    ("capital investment plan", "press3q20", r"Shell will continue with its strong capital discipline, including annual Cash capex of between \$19 and \$22 billion in the near term" + X),
    ("capital investment plan", 2020, r"For cash capital expenditure, we plan to spend between \$19 and 22 billion per annum in the near term\."),
    ("capital investment plan", "Q3 2021", r"Cash capital expenditure was \$13\.2 billion for the first nine months 2021 and is expected to be around \$20 billion for the full year 2021\."),
    ("share buybacks", 2017, r"we confirmed our intention to undertake a share buyback programme of at least \$25 billion in the period 2017 to 2020" + X),
    ("share buybacks", "buyback18", r"today announces the immediate start of a share buyback programme in accordance with authority granted by shareholders" + X),
    ("share buybacks", 2018, r"our healthy free cash flow outlook and stronger balance sheet gave us the confidence to start our share buyback programme in mid-2018\."),
    ("share buybacks", "Q3 2019", r"The prevailing weak macroeconomic conditions and challenging outlook inevitably create uncertainty about the pace of reducing gearing to 25% and completing the share buyback programme within the 2020 timeframe\."),
    ("share buybacks", "Q4 2019", r"Our intention to complete the \$25 billion share buyback programme is unchanged, but the pace remains subject to macro conditions and further debt reduction\."),
    ("share buybacks", 2019, r"We launched our \$25 billion share buyback programme in 2018, and we have completed about \$15 billion of buybacks as of February 20, 2020\."),
    ("share buybacks", "Q1 2020", r"Shell has decided not to continue with the next tranche of the share buyback programme following the completion of the most recent tranche\."),
    ("share buybacks", 2020, r"Once our net debt level has reached \$65 billion, we will target the distribution of 20-30% of cash flow from operations to shareholders" + X),
    ("share buybacks", "update2q21", r"Shell will move to the next phase of its capital allocation framework and, subject to final Board approval, increase total shareholder distributions to within the range of 20-30% of CFFO" + X),
    ("share buybacks", "Q2 2021", r"Share buybacks of \$2 billion launched today which is targeted to be completed by the end of 2021\."),
    ("share buybacks", "buyback21", r"announces the commencement of up to \$1\.5 billion of share buybacks today, being the first tranche of the \$7 billion shareholder distributions" + X),
    ("LNG Canada", "lngcanada", r"today announced it has taken a final investment decision \(FID\) on LNG Canada" + X),
    ("LNG Canada", 2018, r"This is one of the driving forces behind our taking the final investment decision in 2018 on LNG Canada, a major project in which Shell has a 40% interest\."),
    ("lease accounting", "Q1 2019", r"As a result of the implementation of IFRS 16, net debt increased by \$16,170 million\."),
    ("lease accounting", 2019, r"IFRS 16 was adopted as from January 1, 2019\."),
    ("outlook to 2025", "day19", r"The company is on track to deliver on its 2020 commitments; now increases organic free cash flow outlook to around \$35 billion for 2025 at \$60 per barrel \(real terms, 2016\)"),
    ("COVID-19", 2019, r"As a result of COVID-19, we have seen macro-economic uncertainty with regards to prices and demand for oil, gas and products\."),
    ("COVID-19", "resilience", r"we have embarked on a series of operational and financial initiatives that are expected to result in: reduction of underlying operating costs by \$3-4 billion per annum over the next 12 months compared to 2019 levels"),
    ("COVID-19", "Q1 2020", r"As a result of COVID-19, there is significant uncertainty in the expected macroeconomic conditions with an expected negative impact on demand for oil, gas and related products\."),
    ("COVID-19", 2020, r"As a result of COVID-19, there continues to be significant uncertainty in the macroeconomic conditions with an expected negative impact on demand for oil, gas and related products\."),
    ("results update", "update1q20", r"Based on changes to our oil price outlook for 2020, post-tax impairment charges in the range of \$400-800 million are expected for the" + X),
    ("results update", "Q1 2020", r"CCS earnings attributable to shareholders excluding identified items were \$2\.9 billion" + X),
    ("results update", "update4q20", r"UPSTREAM Adjusted Earnings are expected to show a loss in the current price environment\."),
    ("results update", "Q4 2020", r"Adjusted Earnings were \$0\.4 billion for the fourth quarter 2020" + X),
    ("results update", "update1q21", r"The Texas winter storm had an impact on our operations and is expected to have an aggregate adverse impact of up to \$200 million on Adjusted Earnings" + X),
    ("results update", "Q1 2021", r"Adjusted Earnings for the quarter were \$3\.2 billion\."),
    ("results update", "update2q21", r"In the second quarter, Shell expects to have further reduced its net debt" + X),
    ("results update", "Q2 2021", r"Adjusted Earnings for the quarter were \$5\.5 billion\."),
    ("results update", "update3q21", r"Hurricane Ida in the US Gulf of Mexico had an impact on our operations and is expected to have an aggregate adverse impact of around \$400 million on Adjusted Earnings and CFFO" + X),
    ("results update", "Q3 2021", r"Adjusted Earnings for the quarter were \$4\.1 billion\."),
    ("dividend", "Q1 2020", r"the Board has also decided to reduce the first quarter 2020 dividend and reset to 16 US cents per share\."),
    ("dividend", "press3q20", r"In confirming its progressive dividend policy, Shell announces a dividend per share growth by around 4% to 16\.65 US cents for the third quarter 2020 and annually thereafter, subject to Board approval\."),
    ("reporting segments", "Q1 2020", r"With effect from 2020, Shell's reporting segments consist of Integrated Gas, Upstream, Oil Products, Chemicals and Corporate" + X),
    ("impairments", "Q2 2020", r"Income attributable to Royal Dutch Shell plc shareholders was a loss of \$18\.1 billion for the second quarter 2020, which included an impairment charge of \$16\.8 billion post-tax" + X),
    ("impairments", "Q4 2020", r"Income attributable to Royal Dutch Shell plc shareholders amounted to a loss of \$4\.0 billion for the fourth quarter 2020, which included post-tax impairment charges of \$2\.7 billion" + X),
    ("refining portfolio", "press3q20", r"Transform the Refining portfolio from the current fourteen sites into six high-value energy and chemicals parks, integrated with Chemicals\."),
    ("refining portfolio", 2020, r"This is part of our strategy to integrate our refining portfolio with Chemicals, resulting in approximately six high-value energy and chemicals parks" + X),
    ("refining portfolio", "Q2 2021", r"In May 2021, Shell Oil Company reached an agreement for the sale of its interest in Deer Park Refining Limited Partnership"),
    ("emissions target", "press3q20", r"Ambition to be a net-zero emissions energy business by 2050 or sooner, in step with society and its customers\."),
    ("emissions target", 2020, r"That is why we have set a target to become a net-zero emissions energy business by 2050, in step with society\."),
    ("emissions target", "target21", r"today announces an absolute emissions reduction target of 50% by 2030, compared to 2016 levels on a net basis\."),
    ("Dutch climate case", "Q2 2021", r"In May 2021 the District Court in The Hague delivered its ruling in the climate change case filed against Royal Dutch Shell plc" + X),
    ("Dutch climate case", "target21", r"It is also an important step as we rise to meet the challenge of the Dutch Court’s ruling for our scope 1 and 2 emissions, which Shell expects to meet by 2030\."),
    ("Permian", "permian", r"has reached an agreement for the sale of its Permian business to ConocoPhillips, a leading shales developer in the basin, for \$9\.5 billion in cash\."),
    ("Permian", "Q3 2021", r"Additional shareholder distributions of \$7 billion related to the Permian sale to start in 2022, post deal completion\."),
    ("investor letter", "thirdpoint", r"notes the Third Quarter 2021 Investor letter published today, 27 October 2021, by Third Point LLC"),
    ("share structure", "circular", r"establishing a single line of shares to eliminate the complexity of Shell’s A/B Share Structure; and ■ aligning Shell’s tax residence with its country of incorporation in the UK by relocating Board and Executive Committee" + X),
    ("share structure", "vote21", r"A final Board decision will be taken following completion of the consultation with the relevant Shell staff councils\."),
    ("share structure", "timetable", r"has today decided to proceed with its proposal to simplify the company’s share structure and align its tax residence with its country of incorporation in the UK\. As a result, the Board has also decided to change the company’s name to Shell plc which will be implemented in January 2022" + X)]
for key, src, rx in SPEC:
    sid, p, doc = S[src]
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, rx)})
MATTERS.sort(key=lambda m: m["published"])
assert set(NEWS) == {src for _, src, _ in SPEC if src in NEWS}, "a news source without a matter"
for q in PREL:                                    # the out-of-scope readings: no results release of the range uses the words
    assert not re.search(r"(?i)\bcloud|e-?commerce|online retail|\bstreaming\b|crypto|bitcoin", text(PREL[q])), q

SRC = {**OLD["sources"], **SOURCES}
assert len(SRC) == len(OLD["sources"]) + len(SOURCES)
F["sources"] = dict(sorted(SRC.items(), key=lambda kv: (kv[1]["published"], int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["dividends"] += DIVIDENDS
F["events"] += EVENTS
F["company_matters"] += MATTERS
used = {x for h in VINTAGES for x in h["sources"]} | {x["source"] for k in ("prints", "dividends", "events", "company_matters") for x in F[k]}
assert set(SOURCES) <= used, set(SOURCES) - used
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_matters"):           # the older facts stand unchanged, in front
    assert F[k][:len(OLD[k])] == OLD[k] and all(a["published"] <= b["published"] for a, b in zip(F[k], F[k][1:])), k
assert F["rule_t"] == OLD["rule_t"] and all(F["sources"][k] == s for k, s in OLD["sources"].items())
blob = dump(F)
with open(os.path.join(D, "checklist_shel_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == blob
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(blob)
print(OUT, len(SOURCES), "new sources,", sum(map(len, g["CHECKLIST"].values())), "strings;", F["ads_ratio"]["price_checks_2018_2021"])
for x in RECAST:
    print("recast", *x)
for y, c in C.items():
    print(y, "net income, identified items, diluted EPS, diluted shares:", *c, f"-> without the items ${(c[0] - c[1]) / c[3]:.2f}")
print("revenue reported net from 2020:", NETREV)
