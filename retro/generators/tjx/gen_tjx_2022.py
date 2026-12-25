#!/usr/bin/env python3
"""Extend retro/facts/TJX.json (The TJX Companies, Inc., NYSE: TJX, CIK 109198) with 2022-2026 from the company's own filings.

The committed 2008-2021 sheet is the base: every fact published by 2021-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tjx_2018.py writes, so no earlier fact can change. The new facts are only appended, with gen_tjx.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_tjx_2022.json. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 109198 <dir>
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/tjx/gen_tjx_2022.py --filings <dir> [--out retro/facts/TJX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tjx_2022.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "f0a77fe36862f488479132e8e8d0e79ee10b84d2421beafbaa5076730b66f1a5"
START, END = "2022-01-01", "2026-12-18"
with open(os.path.join(HERE, "gen_tjx.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── the annual reports: fiscal 1998 (filed 1998)")[0]
g = {"__file__": os.path.join(HERE, "gen_tjx.py"), "__name__": "gen_tjx", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, note, quote, num, NUM, src, SOURCES, CHECK, chart, off, pct1, usdm, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "note", "quote", "num", "NUM", "src", "SOURCES", "CHECK", "chart", "off", "pct1", "usdm", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = " 2022-2026 (gen_tjx_2022.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TJX.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2021-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        o[k] = x
    return o

OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
_ys = [dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() for v in chart["events"]["splits"].values()]
assert not [d for d in _ys if d >= START], "Yahoo books a split in the range"
SPLIT_DAY = "2018-11-07"

# ── readers: a statement of income in a release or a 10-K, in thousands to Q3 fiscal 2023 and in millions after ──
INT = r"Interest (?:expense|\(income\) expense), net"
ONE = {"debt": "Loss on early extinguishment of debt", "stake": "Impairment on equity investment"}        # one-off charges with a line of their own
WHAT = {"debt": "loss on early extinguishment of debt", "stake": "write-down of a minority investment"}
ROWS_ = {"rev": "Net sales", "cogs": "Cost of sales, including buying and occupancy costs", "sga": "Selling, general and administrative expenses", "int": INT,
         "ebt": "Income before income taxes", "tax": r"(?:Provision|\(Provision\)|\(Provision\) benefit|Provision \(benefit\)) for income taxes", "eps": "Diluted earnings per share",
         "sh": "Weighted average common shares – diluted", **ONE}


def cells(rest):
    """the figures of a table row after its label, one a column; (1) in a column of its own is minus one here, not a footnote mark"""
    t = [x.strip() for x in rest.replace("$", " ").strip().strip("|").split("|")]
    return [num(x) for x in t] if all(NUM.fullmatch(x) for x in t) else None


def statements(p):
    """every statement of income of a filing: a 'Net sales' row in dollars with the cost of sales on the next line. Money in thousands of dollars."""
    lines, out = text(p)[1], []
    for i, x in enumerate(lines[:-1]):
        v = cells(x[len("Net sales"):]) if re.match(r"Net sales \|", x) else None
        if not v or len(v) < 2 or min(v) < 9000 or not lines[i + 1].startswith("Cost of sales, including buying and occupancy costs |"):
            continue
        u, n, q, used = 1 if min(v) > 1e6 else 1000, len(v), {}, []
        for y in lines[i:i + 18]:
            y = re.sub(r"\s+", " ", y).strip()
            for k, lab in ROWS_.items():
                m = re.match(rf"(?:{lab})(?=[\s|$(]|$)", y)
                c = cells(y[m.end():]) if m and k not in q else None
                if c is not None and len(c) == n:
                    q[k] = [z * (1 if k == "eps" else u) + 0.0 for z in c]
                    if k == "tax" and re.match(r"\(Provision\)", y):             # printed as a negative figure
                        q[k] = [-z + 0.0 for z in q[k]]
                    used.append(note(p, y))
        for k in ONE:                              # a line exists in the statement or it does not: nothing is assumed
            q.setdefault(k, [0.0] * n)
        assert set(q) == set(ROWS_), (os.path.basename(p), i, set(ROWS_) - set(q))
        q["one"] = [q["debt"][k] + q["stake"][k] for k in range(n)]
        for k in range(n):
            assert abs(q["rev"][k] - q["cogs"][k] - q["sga"][k] - q["int"][k] - q["one"][k] - q["ebt"][k]) < (1.5 if u == 1 else 2100), (os.path.basename(p), i, k)
        out.append((n, u, q, used))
    return out


def lead(p, label, sizes, used=None):
    """the figures of the first row with this label and one of these lengths"""
    for x in text(p)[1]:
        x = re.sub(r"\s+", " ", x).strip()
        m = re.match(rf"(?:{label})(?=[\s|$(]|$)", x)
        v = cells(x[m.end():]) if m else None
        if v is not None and len(v) in sizes:
            note(p, x)
            if used is not None:
                used.append(x)
            return v
    raise AssertionError((os.path.basename(p), label))


DIVS = r"(Marmaxx|HomeGoods|TJX Canada|TJX International)"


def divisions(p, u, used):
    """the divisions' net sales in the segment table: rows under 'Net sales:', or a 'Net sales' row under each division's own line"""
    lines, out = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]], []
    heads = [k for k, x in enumerate(lines) if re.match(r"Net sales:$", x)]
    if heads:
        for x in lines[heads[0] + 1:heads[0] + 9]:
            m = re.match(DIVS + r" \|", x)
            v = cells(x[m.end() - 1:]) if m else None
            if v:
                used.append(note(p, x))
                out.append((m.group(1), v[0] * u, v[1] * u))
    else:
        for k, x in enumerate(lines[:-2]):
            if re.fullmatch(DIVS, x) and re.match(r"Net sales \|", lines[k + 1]) and lines[k + 2].startswith("Segment expenses"):
                v = cells(lines[k + 1][len("Net sales"):])
                note(p, lines[k + 1])
                used.append(f"{x}: {lines[k + 1]}")
                out.append((x, v[0] * u, v[1] * u))
    assert [d[0] for d in out] == ["Marmaxx", "HomeGoods", "TJX Canada", "TJX International"], (os.path.basename(p), out)
    return out


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR, ACCS = [], {}
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-May)"}
MON = "January February March April May June July August September October November December".split()


def prt(sid, acc, q, fy, end, comps, capital, eps=None, gain=None, gm=None, year=None, extra=()):
    """comps: (figure, the release's words, a note, 'U.S.' where only U.S. stores count). eps: (this quarter's, the year-ago quarter's company EPS without
    the one-offs, note, quotes). gain: a one-off without a line of its own that the release sizes: (thousands of dollars, benefit positive; what; quote).
    gm: the release's own gross margins without it, in percent. year: the full year of a Q4 release."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2, quarter = f"{fy % 100:02d}", f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, cost of sales, pre-tax income, comparable store sales, divisional sales, inventories, diluted EPS, the outlook" + (", the full year" if q == 4 else ""))
    ACCS[sid] = acc
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, quarter
    st = statements(p)
    three = st[0][0] == 3                          # the Q4 FY22 release: this quarter, the year-ago one and fiscal 2020's; the year in a table of its own
    assert st[0][0] == (3 if (q, fy) == (4, 2022) else 2 if q == 1 else 4) and len(st) == (2 if three else 1), (quarter, [x[0] for x in st])
    n, u, G, used = st[0]
    used = list(used)
    one = [G["one"][k] - (gain[0] if gain and k == 0 else 0) for k in (0, 1)]
    iv, ca, dv = lead(p, "Merchandise inventories", (2, 3), used), lead(p, "Cash and cash equivalents", (2, 3), used), lead(p, "Cash dividends declared per share", (n,), used)
    op = [G["ebt"][k] + G["int"][k] + one[k] for k in (0, 1)]
    raw = {"rev_k": G["rev"][0], "rev_prior_k": G["rev"][1], "cogs_k": G["cogs"][0], "cogs_prior_k": G["cogs"][1], "pretax_k": G["ebt"][:2], "interest_k": G["int"][:2], "intrusion_k": [0.0, 0.0],
           "impairment_k": [0.0, 0.0], "op_k": op[0], "op_prior_k": op[1], "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": round(G["sh"][0] / 1000, 3)}
    if any(one):
        raw["one_offs_k"] = one
    m, m0 = ((1 - G["cogs"][k] / G["rev"][k]) * 100 for k in (0, 1))
    if gm:
        raw["gross_margin_published"] = list(gm[:2])
        assert abs(m0 - gm[1]) < 0.051, quarter    # the year-ago margin is the reported one, to a decimal
        m, m0 = gm[:2]
        quote(p, gm[2])
    o, o0 = (op[k] / G["rev"][k] * 100 for k in (0, 1))
    div = divisions(p, u, used)
    assert abs(sum(d[1] for d in div) - G["rev"][0]) < 1.5 * u and abs(sum(d[2] for d in div) - G["rev"][1]) < 1.5 * u, (quarter, div)
    gr, ip = pct1(raw["rev_prior_k"], raw["rev_k"]), pct1(iv[1], iv[0])
    quote(p, comps[1])
    e = eps or (G["eps"][0], G["eps"][1], None, [])
    sc = comps[3] + " " if len(comps) > 3 else ""
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end, "raw": raw,
         "sales_b": round(raw["rev_k"] / 1e6, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2),
         "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps[0],
         "comps_note": (f"{sc}comparable {'store ' if fy < 2026 else ''}sales {format(comps[0], '+d') + '%' if comps[0] else 'flat'} ({comps[2]})" if comps[0] is not None else f"comparable store sales not reported ({comps[2]})"),
         "volumes": ", ".join(f"{x} ${a / 1e6:.2f}B {pct1(c, a):+.1f}%" for x, a, c in div), "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": G["eps"][:2],
         "diluted_shares_m": raw["diluted_shares_m"], "cash_b": round(ca[0] / 1000, 3), "dividend_q": dv[0], "cash_return_text": capital[0], "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}")}
    mn = []
    if any(G["one"][:2]):
        mn.append(("the year-ago" if not G["one"][0] else "the") + f" operating margin leaves out the {' and '.join(w for k, w in WHAT.items() if any(G[k][:2]))}, a line of its own")
    if gain:
        quote(p, gain[2])
        mn.append(f"both margins leave out {gain[1]} (${gain[0] / 1000:.0f} million before tax), the gross margin as the release gives it, to a decimal")
    if mn:
        d["margin_note"] = "; ".join(mn)
    if e[2]:
        d["eps_note"] = e[2]
    d["rows"], d["quotes"] = used, [quote(p, s) for s in [*capital[1:], *e[3], *extra]]
    if q == 4:
        if three:
            Y, Y0 = ({k: v[j] for k, v in st[1][2].items()} for j in (0, 1))
        else:
            Y, Y0 = ({k: v[j] for k, v in G.items()} for j in (2, 3))
        fl, yone = f"FY{f2}", Y["one"] - (gain[0] if gain else 0)
        oy = Y["ebt"] + Y["int"] + yone
        quote(p, f"to a total of {year['n']} stores")
        for s in year["quotes"]:
            quote(p, s)
        line = " and ".join("the " + w for k, w in WHAT.items() if Y[k]) or (gain[1] if gain else "")
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_reported": Y["eps"], "eps_normalized": year["eps"], "revenue_usd_b": round(Y["rev"] / 1e6, 3), "diluted_shares_m": round(Y["sh"] / 1000, 3),
                          "normalization_note": (f"{fl} is the company's ${year['eps']:.2f} without {year['what']} (${Y['eps']:.2f} reported), from the {quarter} release" if year["eps"] != Y["eps"] else
                                                 f"{fl} is ${Y['eps']:.2f} as reported, from the {quarter} release") + (f"; {year['note']}" if year.get("note") else ""),
                          "op_margin": round(oy / Y["rev"] * 100, 2), "op_margin_note": f"{fl} pre-tax income plus net interest{', without ' + line + ',' if line else ''} {usdm(oy)} / net sales {usdm(Y['rev'])} ({quarter} release)",
                          "gross_margin": round((1 - Y["cogs"] / Y["rev"]) * 100, 2), "sales_growth": pct1(Y0["rev"], Y["rev"]), "comps_pct": year["comps"], **({"comps_scope": year["scope"]} if "scope" in year else {}),
                          "stores": f"{year['n']} stores", "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(Y['tax'])} / pre-tax income {usdm(Y['ebt'])}", "net_interest_b": round(Y["int"] / 1e6, 3)}
        assert (year["eps"] == Y["eps"]) == (not line), quarter
        # the release restates no figure of the year before (in millions from fiscal 2023)
        prev = next((x["fy_actual"] for x in PR if x.get("fy_actual") and x["fy"] == fy - 1), None) or {"revenue_usd_b": OLD["history_vintages"][-1]["revenue_usd_b"][str(fy - 1)],
                                                                                                          "eps_reported": OLD["history_vintages"][-1]["eps_gaap"][str(fy - 1)]}
        assert abs(Y0["rev"] / 1e6 - prev["revenue_usd_b"]) < 0.00061 and Y0["eps"] == prev["eps_reported"], (quarter, Y0["rev"], Y0["eps"], prev)
    PR.append(d)


CC, US, US_ = "all divisions", "U.S. stores only, the company's one measure for the year", "U.S."
RUSS = "the write-down of a minority investment in a Russian retailer"


def cap(acc, spent, plan, sq, pq):
    """what was bought back in the quarter (or year) and the year's plan, each figure in the release's own sentence"""
    return (f"{spent}, {plan}", sq, pq)

R = lambda x: f"The Company repurchased a total of {x} of TJX stock"
B = lambda sh, x: f"The Company repurchased {sh} million shares of TJX stock for a total of {x}"
CE = "The Company continues to expect to repurchase approximately {} of TJX stock"
NE = "The Company now expects to repurchase approximately {} of TJX stock"
AN = "its plan to repurchase approximately {} of TJX stock during the fiscal year ending {}"
prt("TJX87", "0001157523-22-000235", 4, 2022, "2022-01-29",
    (None, "the Company’s historical definition of comp store sales is not applicable for the fourth quarter and full year Fiscal 2022", "open-only comparable store sales +10% and net sales +14% against the fourth quarter of fiscal 2020"),
    ("$2.2 billion of shares repurchased in fiscal 2022, approximately $2.25 to $2.50 billion planned in fiscal 2023", "In Fiscal 2022, the Company repurchased a total of $2.2 billion of TJX stock", AN.format("$2.25 to $2.50 billion", "January 28, 2023")),
    eps=(0.78, 0.27, "as reported; the year-ago quarter with a debt extinguishment charge of $0.18", []),
    year={"n": "4,689", "comps": None, "eps": 2.85, "what": "a debt extinguishment charge",
          "quotes": ["Full year Fiscal 2022 adjusted diluted earnings per share were $2.85, which excludes the negative impact of a second quarter debt extinguishment charge of $.15 per share."]},
    extra=["Overall open-only comp store sales increased 10% over a 6% increase in the fourth quarter of Fiscal 2020.", "Net sales for the fourth quarter of Fiscal 2022 increased 14% versus the fourth quarter of Fiscal 2020.",
           "Stores were closed for approximately 13% of the fourth quarter of Fiscal 2021."])
P23 = "approximately $2.25 to $2.50 billion expected in fiscal 2023"
prt("TJX90", "0001157523-22-000655", 1, 2023, "2022-04-30", (0, "U.S. comp store sales (defined below) growth rounded down to flat", US, US_),
    cap(0, "$600 million of shares repurchased in the quarter", P23, R("$600 million"), CE.format("$2.25 to $2.50 billion")),
    eps=(0.68, 0.44, f"without {RUSS} ($0.49 reported)", ["Excluding a charge of $.19 related to a write-down of the Company’s minority investment in Familia (see below), adjusted diluted earnings per share were $.68."]),
    extra=["adjusted consolidated pretax margin was 9.4%, compared to 7.2% in the first quarter of Fiscal 2022"])
prt("TJX91", "0001157523-22-001130", 2, 2023, "2022-07-30", (-5, "U.S. comp store sales (defined below) decreased 5%", US, US_),
    cap(0, "$700 million of shares repurchased in the quarter", P23, R("$700 million"), CE.format("$2.25 to $2.50 billion")),
    eps=(0.69, 0.64, "as reported; the year-ago quarter with a debt extinguishment charge of $0.15, for which no quarter's figure without it is given",
         ["diluted earnings per share were $.69 versus $.64 per share in the second quarter of Fiscal 2022, which included a debt extinguishment charge of $.15 per share"]))
prt("TJX92", "0001157523-22-001633", 3, 2023, "2022-10-29", (-2, "U.S. comp store sales (defined below) decreased 2%", US, US_),
    cap(0, "$500 million of shares repurchased in the quarter", P23, R("$500 million"), CE.format("$2.25 to $2.50 billion")),
    eps=(0.86, 0.84, "without a tax benefit from the sale of a minority investment in a Russian retailer ($0.91 reported)",
         ["Excluding a tax benefit of $.05 related to the divestiture of the Company’s minority investment in Familia (see below), adjusted diluted earnings per share were $.86."]))
prt("TJX93", "0001157523-23-000327", 4, 2023, "2023-01-28", (4, "U.S. comp store sales (defined below) increased 4%", US, US_),
    ("$2.25 billion of shares repurchased in fiscal 2023, approximately $2.0 to $2.5 billion planned in fiscal 2024", "In Fiscal 2023, the Company returned a total of $3.6 billion to shareholders, which includes repurchasing a total of $2.25 billion of TJX stock", AN.format("$2.0 to $2.5 billion", "February 3, 2024")),
    year={"n": "4,835", "comps": 0, "scope": "U.S.", "eps": 3.11, "what": RUSS + " and the tax benefit of its sale", "quotes": []})
P24 = "approximately $2.0 to $2.5 billion expected in fiscal 2024"
prt("TJX95", "0001157523-23-000869", 1, 2024, "2023-04-29", (3, "Overall comp store sales increased 3%.", CC),
    cap(0, "$500 million of shares repurchased in the quarter", P24, R("$500 million"), CE.format("$2.0 to $2.5 billion")),
    eps=(0.76, 0.68, f"the year-ago quarter without {RUSS}; $0.49 reported", ["up 12% versus last year’s first quarter adjusted diluted earnings per share of $.68, which excluded a $.19 charge related to a write-down of the Company’s minority investment in Familia"]))
prt("TJX96", "0001157523-23-001335", 2, 2024, "2023-07-29", (6, "Overall comp store sales increased 6%.", CC),
    cap(0, "$550 million of shares repurchased in the quarter", P24, R("$550 million"), CE.format("$2.0 to $2.5 billion")))
prt("TJX97", "0001157523-23-001738", 3, 2024, "2023-10-28", (6, "Overall comp store sales increased 6%.", CC),
    cap(0, "$650 million of shares repurchased in the quarter", "approximately $2.25 to $2.5 billion expected in fiscal 2024", R("$650 million"), NE.format("$2.25 to $2.5 billion")),
    eps=(1.03, 0.86, "with about $0.03 for the closing of an online store, for which the company gives no figure without it; the year-ago quarter without a tax benefit ($0.91 reported)",
         ["the Company closed its HomeGoods e-commerce business, which was not contemplated in the Company’s guidance and negatively impacted diluted earnings per share by approximately $.03",
          "up 20% versus last year’s third quarter adjusted diluted earnings per share of $.86, which excluded a $.05 tax benefit related to the divestiture of the Company’s minority investment in Familia"]))
WEEK = "the company's adjusted $3.76 leaves out the 53rd week, no one-off, and is not used"
prt("TJX98", "0000109198-24-000010", 4, 2024, "2024-02-03", (5, "Consolidated comparable store sales increased 5%.", CC),
    ("$2.5 billion of shares repurchased in fiscal 2024, approximately $2.0 to $2.5 billion planned in fiscal 2025", "In Fiscal 2024, the Company returned a total of $4.0 billion to shareholders, which includes repurchasing a total of $2.5 billion of TJX stock", AN.format("$2.0 to $2.5 billion", "February 1, 2025")),
    eps=(1.22, 0.89, "as reported, 14 weeks against 13; the company's adjusted $1.12 leaves out the extra week's $0.10, no one-off, and is not used",
         ["Excluding an estimated benefit of $.10 from the extra week in the fourth quarter, adjusted diluted earnings per share on a 13-week basis were $1.12"]),
    year={"n": "4,954", "comps": 5, "eps": 3.86, "what": None, "note": WEEK, "quotes": ["Excluding an estimated benefit of $.10 from the extra week in Fiscal 2024, adjusted diluted earnings per share were $3.76."]},
    extra=["Net sales for the 14-week fourth quarter of Fiscal 2024 were $16.4 billion, an increase of 13% versus the 13-week fourth quarter of Fiscal 2023."])
P25 = "approximately $2.0 to $2.5 billion expected in fiscal 2025"
prt("TJX100", "0000109198-24-000031", 1, 2025, "2024-05-04", (3, "Consolidated comparable store sales increased 3%.", CC),
    cap(0, "$509 million of shares repurchased in the quarter", P25, "The Company repurchased $509 million of TJX stock", CE.format("$2.0 to $2.5 billion")))
prt("TJX101", "0000109198-24-000044", 2, 2025, "2024-08-03", (4, "Second quarter Fiscal 2025 consolidated comparable store sales increased 4%.", CC),
    cap(0, "$559 million of shares repurchased in the quarter", P25, "The Company repurchased $559 million of TJX stock", CE.format("$2.0 to $2.5 billion")))
prt("TJX102", "0000109198-24-000056", 3, 2025, "2024-11-02", (3, "Third quarter Fiscal 2025 consolidated comparable store sales increased 3%.", CC),
    cap(0, "$574 million of shares repurchased in the quarter", "approximately $2.25 to $2.5 billion expected in fiscal 2025", "The Company repurchased $574 million of TJX stock", NE.format("$2.25 to $2.5 billion")))
prt("TJX103", "0000109198-25-000006", 4, 2025, "2025-02-01", (5, "Fourth quarter Fiscal 2025 consolidated comparable store sales increased 5%.", CC),
    ("$2.5 billion of shares repurchased in fiscal 2025, approximately $2.0 to $2.5 billion planned in fiscal 2026", "The Company repurchased and retired 22.3 million shares of its common stock at a cost of $2.5 billion", AN.format("$2.0 to $2.5 billion", "January 31, 2026")),
    eps=(1.23, 1.22, "as reported, 13 weeks against 14", ["diluted earnings per share were $1.23, up 1% versus $1.22 in the 14-week fourth quarter of Fiscal 2024"]),
    year={"n": "5,085", "comps": 4, "eps": 4.26, "what": None, "quotes": ["Fiscal 2025 consolidated comparable store sales increased 4%."]},
    extra=["Net sales for the 13-week fourth quarter of Fiscal 2025 were $16.4 billion, flat versus the 14-week fourth quarter of Fiscal 2024."])
P26 = "approximately $2.0 to $2.5 billion expected in fiscal 2026"
prt("TJX105", "0000109198-25-000037", 1, 2026, "2025-05-03", (3, "First quarter Fiscal 2026 consolidated comparable sales increased 3%.", CC),
    cap(0, "$613 million of shares repurchased in the quarter", P26, B("5.1", "$613 million"), CE.format("$2.0 to $2.5 billion")))
prt("TJX106", "0000109198-25-000051", 2, 2026, "2025-08-02", (4, "Second quarter Fiscal 2026 consolidated comparable sales increased 4%.", CC),
    cap(0, "$515 million of shares repurchased in the quarter", P26, B("4.1", "$515 million"), CE.format("$2.0 to $2.5 billion")))
prt("TJX107", "0000109198-25-000058", 3, 2026, "2025-11-01", (5, "Third quarter Fiscal 2026 consolidated comparable sales increased 5%.", CC),
    cap(0, "$594 million of shares repurchased in the quarter", "approximately $2.5 billion expected in fiscal 2026", B("4.2", "$594 million"), NE.format("$2.5 billion")))
SETT = "the net gain of a litigation settlement over card fees"
prt("TJX108", "0000109198-26-000004", 4, 2026, "2026-01-31", (5, "Fourth quarter Fiscal 2026 consolidated comparable sales increased 5%.", CC),
    ("$2.5 billion of shares repurchased in fiscal 2026, approximately $2.50 to $2.75 billion planned in fiscal 2027", "The Company repurchased and retired 18.5 million shares of its common stock at a cost of $2.5 billion", AN.format("$2.50 to $2.75 billion", "January 30, 2027")),
    eps=(1.43, 1.23, f"without {SETT} ($1.58 reported)", ["Excluding a net benefit of $.15 from the litigation settlement and related expenses, adjusted diluted earnings per share for the fourth quarter were $1.43"]),
    gain=(221000.0, SETT, "The net benefit of this gain from the settlement and related expenses was approximately $221 million for the Company’s fourth quarter and full year Fiscal 2026 pretax profit."),
    gm=(31.1, 30.5, "adjusted gross profit margin was 31.1%, up 0.6 percentage points versus the prior year"),
    year={"n": "5,214", "comps": 5, "eps": 4.73, "what": SETT, "quotes": ["adjusted diluted earnings per share for the full year Fiscal 2026 were $4.73", "Fiscal 2026 consolidated comparable sales increased 5%."]})
prt("TJX110", "0000109198-26-000023", 1, 2027, "2026-05-02", (6, "First quarter Fiscal 2027 consolidated comparable sales increased 6%.", CC),
    ("$604 million of shares repurchased in the quarter, $2.75 to $3.0 billion expected in fiscal 2027", B("3.8", "$604 million"), "share buyback range to $2.75 to $3.0 billion"))
REF = "the net benefit of tariff refunds"
prt("TJX111", "0000109198-26-000045", 2, 2027, "2026-08-01", (4, "Second quarter Fiscal 2027 consolidated comparable sales increased 4%.", CC),
    cap(0, "$798 million of shares repurchased in the quarter", "approximately $2.75 to $3.0 billion expected in fiscal 2027", B("5.1", "$798 million"), CE.format("$2.75 to $3.0 billion")),
    eps=(1.22, 1.10, f"without {REF} ($1.36 reported)", ["Excluding a $.14 net benefit from tariff refunds, second quarter Fiscal 2027 adjusted diluted earnings per share were $1.22"]),
    gain=(219000.0, REF, "The net benefit of tariff refunds was $219 million for the Company’s second quarter Fiscal 2027 pretax profit."),
    gm=(31.4, 30.7, "adjusted gross profit margin was 31.4%, up 0.7 percentage points versus the prior year"))
prt("TJX112", "0000109198-26-000058", 3, 2027, "2026-10-31", (4, "Third quarter Fiscal 2027 consolidated comparable sales increased 4%.", CC),
    cap(0, "$1.0 billion of shares repurchased in the quarter", "approximately $3.0 billion expected in fiscal 2027", B("7.3", "$1.0 billion"), NE.format("$3.0 billion")),
    eps=(1.34, 1.28, f"without {REF} ($1.39 reported)", ["Excluding a $.05 net benefit from tariff refunds, third quarter Fiscal 2027 adjusted diluted earnings per share were $1.34"]),
    gain=(77000.0, REF, "The net benefit of tariff refunds was $77 million and $296 million, respectively, for the Company’s pretax profit in the third quarter and first nine months of Fiscal 2027."),
    gm=(32.1, 32.6, "adjusted gross profit margin was 32.1%, down 0.5 percentage points versus the prior year"))
PRS, PRSY = {p["source"]: p for p in PR}, {p["fy"]: p for p in PR if "fy_actual" in p}

# ── history vintages: the FY2022 to FY2026 10-Ks. Each year from the latest 10-K public at the vintage that reports it ──
K, P = {}, {}
AI = "our competitors are more effective than we are in their use and integration of rapidly evolving technologies, including artificial intelligence or other emerging technologies"
for y, sid, acc in ((2022, "TJX89", "0000109198-22-000008"), (2023, "TJX94", "0000109198-23-000004"), (2024, "TJX99", "0000109198-24-000014"), (2025, "TJX104", "0000109198-25-000010"),
                    (2026, "TJX109", "0000109198-26-000008")):
    K[y] = src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage fiscal {y} ({y - 2}-{y}); the 'why'; competition through e-commerce; the dividend")
    P[y] = path(acc, "10-K__*.rows.txt")
    # the theme readings (retro/README.md, "TJX 2022-2026"): generative AI and weight-loss drugs are never named, artificial intelligence as one of rivals' tools from the FY2025 10-K
    for w in ("Amazon", "electric vehicle", "Electric vehicle", "cryptocurrenc", "bitcoin", "enerative", "GLP-1", "obesity", "weight loss", "weight-loss"):
        assert w not in text(P[y])[0], (y, w)
    assert ("rtificial intelligence" in text(P[y])[0]) == (y >= 2025), y
    if y >= 2025:
        quote(P[y], AI)
V = [copy.deepcopy(OLD["history_vintages"][-1])]                                      # each new vintage starts from the one before it
# the company's figure without the one-offs, the reported one, each on the shares of its own filing (from 2019 after the split of 2018)
ADJ = {"2014": ("$2.83", "$2.94", "in 2014 a tax benefit"), "2015": ("$3.16", "$3.15", "in 2015 a loss on early extinguishment of debt"),
       "2017": ("$3.53", "$3.46", "in 2017 a debt extinguishment charge and a pension settlement charge"), "2019": ("$2.45", "$2.43", "in 2019 a pension settlement charge"),
       "2022": ("$2.85", "$2.70", "in 2022 a debt extinguishment charge"), "2023": ("$3.11", "$2.97", f"in 2023 {RUSS} and the tax benefit of its sale"), "2026": ("$4.73", "$4.87", f"in 2026 {SETT}")}
join = lambda x: " and ".join(filter(None, (", ".join(x[:-1]), x[-1])))
dol = lambda x: f"{x:.2f}" if round(x, 2) == round(x, 6) else f"{x:.4f}".rstrip("0")
W0 = "the leading off-price apparel and home fashions retailer in the United States and worldwide."
W1 = "The retail apparel and home fashion business is highly competitive."
W4 = "may adversely affect consumer confidence and discretionary spending, which could affect our financial performance"


def vint(last, capital, repo, comps, ends, divq):
    p, sid, day = P[last], K[last], SOURCES[K[last]]["published"]
    y, fl, k10, prev, q4 = str(last), f"FY{last % 100:02d}", f"FY{last} 10-K", V[-1], PRSY[last]
    st = [x for x in statements(p) if x[0] == 3]
    assert len(st) == 1, (last, len(st))
    _, u, q, _ = st[0]
    ys, cols = [str(k) for k in range(last - 9, last + 1)], [str(last - k) for k in range(3)]
    g3, r3, s3 = dict(zip(cols, q["eps"])), dict(zip(cols, q["rev"])), dict(zip(cols, q["sh"]))
    for k in cols[1:]:                                                                # no restatement; millions from the FY2023 10-K on
        assert abs(r3[k] / 1e6 - prev["revenue_usd_b"][k]) < 0.00061 and g3[k] == prev["eps_gaap"][k] and abs(s3[k] / 1000 - prev["diluted_shares_m"][k]) < 0.51, (last, k, r3[k], g3[k], s3[k])
    take = lambda key, new: {k: new[k] if k in new else prev[key][k] for k in ys if k in new or k in prev[key]}
    gaap, revs, shs = take("eps_gaap", g3), take("revenue_usd_b", {k: round(v / 1e6, 3) for k, v in r3.items()}), take("diluted_shares_m", {k: round(v / 1000, 3) for k, v in s3.items()})
    assert len(gaap) == len(revs) == len(shs) == 10
    shp, gp = take("shares_published", {k: day for k in g3}), take("eps_gaap_published", {k: day for k in g3})
    srcs, nrm, epp = take("eps_sources", {k: sid for k in g3}), take("eps_normalized", g3), take("eps_published", {k: day for k in g3})
    given = {k: (prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]) for k in ADJ if k in ys and k != y and k in prev["eps_normalized"]}
    if y in ADJ:
        given[y] = (q4["fy_actual"]["eps_normalized"], q4["source"], q4["published"])
    for k, x in given.items():
        nrm[k], srcs[k], epp[k] = x
        r_ = gaap[k] * (2 if x[2] < SPLIT_DAY <= gp[k] else 1)                       # the reported figure on the shares of the adjusted one's filing
        assert f"${nrm[k]:.2f}" == ADJ[k][0] and abs(r_ - float(ADJ[k][1][1:])) < 0.0101, (last, k, nrm[k], gaap[k])
    gone = {k: x for k, x in prev["eps_excluded"].items() if k in ys}                 # fiscal 2021 stays out until it leaves the ten years
    for k in gone:
        for x in (nrm, srcs, epp):
            x.pop(k, None)
    assert len(nrm) == 9 and all(nrm[k] == gaap[k] for k in nrm if k not in given) and q4["fy_actual"]["eps_reported"] == gaap[y]
    note(p, "the Saturday nearest to the last day of January of each year")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    v1 = {k: x[0] for k, x in q.items()}
    gain = -(q4["raw"]["one_offs_k"][0]) if last == 2026 else 0                       # sized in the Q4 release, no line of its own
    op = v1["ebt"] + v1["int"] + v1["one"] - gain
    what = " and ".join("the " + w for k, w in WHAT.items() if v1[k]) or (SETT if gain else "")
    cf, cx = lead(p, "Net cash provided by operating activities", (3,))[0] * u, -lead(p, "Property additions", (3,))[0] * u
    grp = divisions(p, u, [])
    assert abs(sum(z[1] for z in grp) - v1["rev"]) < 1.5 * u and abs(sum(z[2] for z in grp) - q["rev"][1]) < 1.5 * u, (sid, grp)
    quote(p, comps[1])
    n = lead(p, r"TJX Total(?:\(b\))?", (3,))[1]
    assert f"{n:,.0f}" == q4["fy_actual"]["stores"].split()[0], (last, n)
    quote(p, divq[1])
    dq = divq[0]
    others = sorted({s for s in srcs.values() if s != sid} | ({q4["source"]} if gain else set()), key=lambda s: -int(s[3:]))
    base = ["diluted EPS from continuing operations, each year from the latest 10-K that reports it"]
    A_ = [k for k in ADJ if k in ys]
    old = [k for k in A_ if epp[k] < SPLIT_DAY]
    base.append(f"{join(A_)} are the company's {join([ADJ[k][0] for k in A_])} without one-offs ({join([ADJ[k][1] for k in A_])} reported): " + ", ".join(ADJ[k][2] for k in A_)
                + (f"; {join(old)} in the shares before the split of 2018" if old else ""))
    if "2018" in ys:
        base.append("2018 is as reported: the company's adjusted $3.85 (before the split of 2018) also leaves out the 53rd week, which is no one-off")
    if "2024" in ys:
        base.append("2024 is as reported: the company's adjusted $3.76 leaves out the 53rd week, which is no one-off")
    base += [f"{k} is excluded: {x}" for k, x in gone.items()]
    base.append(join([k for k in ("2013", "2018", "2024") if k in ys]) + " had 53 weeks")
    r = {"published": day, "sources": [sid] + others, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "TJX: " + "; ".join(f"'{quote(p, s)}'" for s in (W0, W1, W4)) + f" (the {k10}'s own words): an off-price retailer of apparel and home fashions whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": nrm, "eps_excluded": gone, "eps_sources": srcs, "revenue_usd_b": revs, "diluted_shares_m": shs, "normalization": "; ".join(base),
         "pe_window_start": None, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": round(op / v1["rev"] * 100, 2),
         "prev_fy_op_margin_note": f"{fl} pre-tax income plus net interest{', without ' + what + ',' if what else ''} {usdm(op)} / net sales {usdm(v1['rev'])} ({k10})",
         "prev_fy_gross_margin": round((1 - v1["cogs"] / v1["rev"]) * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][1], v1["rev"]), "prev_fy_comps": comps[0], **({"prev_fy_comps_scope": comps[2]} if len(comps) > 2 else {}),
         "prev_fy_stores": f"{n:,.0f} stores", "tax_rate": round(v1["tax"] / v1["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(v1['tax'])} / pre-tax income {usdm(v1['ebt'])} ({k10})",
         "net_interest_b": round(v1["int"] / 1e6, 3), "net_interest_note": f"{fl} net interest ({k10})", "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl,
         "fcf_note": f"net cash provided by operating activities {usdm(cf)} less property additions {usdm(cx)}", "cash_return_text": capital, "capital_quote": quote(p, repo),
         "business_line": "off-price apparel and home fashions stores", "groups": [[x, round(a / 1e6, 3), pct1(b, a)] for x, a, b in grp], "groups_basis": f"{fl} divisions ({k10})",
         "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dol(dq * 4)} a year: ${dol(dq)} declared each quarter of {fl} ({k10})", "eps_published": epp, "shares_published": shp, "eps_gaap_published": gp}
    assert r["prev_fy_op_margin"] == q4["fy_actual"]["op_margin"], last               # the guides step from it
    V.append(r)

vint(2022, "$2.2 billion of shares repurchased in fiscal 2022", "TJX repurchased and retired 32 million shares of its common stock at a cost of approximately $2.2 billion during fiscal 2022",
     (None, "we had no stores classified as comp stores at the end of fiscal 2022 and fiscal 2021"), {"2020": "2020-02-01", "2021": "2021-01-30", "2022": "2022-01-29"},
     (0.26, "We declared quarterly dividends on our common stock of $0.26 per share for each of the quarters in fiscal 2022 which totaled $1.04 per share in fiscal 2022."))
vint(2023, "$2.3 billion of shares repurchased in fiscal 2023", "TJX repurchased and retired 35 million shares of its common stock at a cost of approximately $2.3 billion during fiscal 2023",
     (0, "U.S. comp store sales were flat in fiscal 2023.", "U.S."), {"2021": "2021-01-30", "2022": "2022-01-29", "2023": "2023-01-28", "2024": "2024-02-03"},
     (0.295, "We declared quarterly dividends on our common stock of $0.295 per share for each of the quarters in fiscal 2023 which totaled $1.18 per share in fiscal 2023."))
REPO = {y: f"we paid $2.5 billion to repurchase and retire {n} million shares of our stock in fiscal {y}" for y, n in ((2024, "29.0"), (2025, "22.3"), (2026, "18.5"))}
vint(2024, "$2.5 billion of shares repurchased in fiscal 2024", REPO[2024], (5, "Comp store sales increased 5% for fiscal 2024."), {"2022": "2022-01-29", "2023": "2023-01-28", "2024": "2024-02-03"},
     (0.3325, "We declared quarterly dividends on our common stock which totaled $1.33 per share in fiscal 2024"))
vint(2025, "$2.5 billion of shares repurchased in fiscal 2025", REPO[2025], (4, "Comp store sales increased 4% for fiscal 2025"), {"2023": "2023-01-28", "2024": "2024-02-03", "2025": "2025-02-01"},
     (0.375, "We declared quarterly dividends on our common stock which totaled $1.50 per share in fiscal 2025"))
vint(2026, "$2.5 billion of shares repurchased in fiscal 2026", REPO[2026], (5, "Comp sales increased 5% for fiscal 2026"), {"2024": "2024-02-03", "2025": "2025-02-01", "2026": "2026-01-31"},
     (0.425, "We declared quarterly dividends on our common stock which totaled $1.70 per share in fiscal 2026"))
V = V[1:]

# ── ECOMMERCE: each 10-K's risk factor on competition, and its own words on its online sales (the WMT and TGT encoding) ──
EVENTS = []
NET = "We compete with local, regional, national and international retailers that sell apparel, home fashions and other merchandise that we {} retailers that operate through stores, e-commerce and/or other media, as well as omnichannel retailers."
OMNI = "rivals are 'retailers that operate through stores, e-commerce and/or other media, as well as omnichannel retailers'"
OWN = "Net sales from our e-commerce sites combined amounted to {}."
for y, rq, rs, own, short in (
        (2022, "Consumer e-commerce spending has been increasing over the past few years. E-commerce may continue to increase, while our business is primarily in brick and mortar stores.",
         "'E-commerce may continue to increase, while our business is primarily in brick and mortar stores'", "less than 3% of total sales for each of fiscal 2022, fiscal 2021 and fiscal 2020", "less than 3%"),
        (2023, NET.format("sell, including"), OMNI, "less than 3% of total sales for each of fiscal 2023 and fiscal 2022", "less than 3%"),
        (2024, NET.format("may carry including"), OMNI, "less than 2% of total sales for both fiscal 2024 and fiscal 2023", "less than 2%"),
        (2025, NET.format("may carry, including"), OMNI, "less than 2% of total sales for both fiscal 2025 and fiscal 2024", "less than 2%"),
        (2026, NET.format("may carry, including"), OMNI, "approximately 2% of total sales for both fiscal 2026 and fiscal 2025", "about 2%")):
    EVENTS.append({"id": K[y], "published": SOURCES[K[y]]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K", "risk_quote": quote(P[y], rq),
                   "risk_short": rs, "offering": f"it sells online itself: '{quote(P[y], OWN.format(own)).rstrip('.')}'", "offering_short": f"{short} of fiscal {y} net sales"})

# ── guides: one per release. The year's EPS and pretax profit margin as ranges, without one-offs where the release gives them that way ──
GUIDES = []
MB = {}                                          # the year's pretax profit margin the guide steps from: the company's own figure, without one-offs, the 53rd week in
for fy, sid, v, s in ((2022, "TJX87", 9.6, "full year Fiscal 2022 adjusted pretax profit margin was 9.6%"), (2023, "TJX93", 9.7, "the Company’s adjusted pretax profit margin was 9.7%, which excludes a 0.4 percentage point charge"),
                      (2024, "TJX98", 11.0, "For the 53-week Fiscal 2024 year, the Company’s pretax profit margin was 11.0%"), (2025, "TJX103", 11.5, "For the 52-week Fiscal 2025 year, the Company’s pretax profit margin was 11.5%"),
                      (2026, "TJX108", 11.7, "full year Fiscal 2026 adjusted pretax profit margin was 11.7%")):
    MB[fy] = v
    quote(path(ACCS[sid], "EX-99.1__*.rows.txt"), s)
    f_ = next(p for p in PR if p["source"] == sid)["fy_actual"]
    assert abs(f_["op_margin"] - f_["net_interest_b"] / f_["revenue_usd_b"] * 100 - v) < 0.051, (fy, "the stated margin differs from the statement's")


def guide(sid, fy, eps, pm, comp, qs, nq, nqq, note_):
    """eps, pm: the year's range of EPS and of the pretax profit margin (percent); comp: the comparable store sales outlook in words; nq: the next quarter's EPS range"""
    p, q0 = path(ACCS[sid], "EX-99.1__*.rows.txt"), PRS[sid]
    al = " ".join(quote(p, s) for s in qs)
    for z in eps:
        assert f"${z:.2f}" in al, (sid, z)
    for z in pm:
        assert f"{z:.1f}%" in al, (sid, z)
    quote(p, nqq)
    for z in nq:
        assert f"${z:.2f}".replace("$0.", "$.") in nqq, (sid, z)
    b, bp = MB[fy - 1], [int(round((z - MB[fy - 1]) * 100)) for z in pm]
    pf = PRSY[fy - 1]["fy_actual"]
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q0['quarter']} release", "quotes": [*qs, nqq], "eps_guide": list(eps), "eps_guide_note": note_,
                   "op_margin_guide_bp": bp, "fy_margin_guide_base": pf["op_margin"], "margin_note": f"the pretax profit margin's step: {pm[0]:.1f}{'-' + format(pm[1], '.1f') if pm[0] != pm[1] else ''}% guided against {b:.1f}% in fiscal {fy - 1}",
                   "fy_margin_guide_note": f"{pf['fy_label']} pre-tax income plus net interest over net sales, one-offs left out; the guide is a pretax profit margin, so its step from {b:.1f}% is added", "pretax_margin_guide_pct": list(pm),
                   "rev_words": comp, "q_eps_guide": {"quarter": f"Q{q0['q'] % 4 + 1} FY{(q0['fy'] + (q0['q'] == 4)) % 100:02d}", "range": list(nq)}})


# fiscal 2023: no EPS range at first
_p = path(ACCS["TJX87"], "EX-99.1__*.rows.txt")
NOEPS = "the Company is not providing full year Fiscal 2023 diluted earnings per share guidance given the current uncertainty around how long elevated expense pressures may persist"
UP = "For the full year Fiscal 2023, the Company is planning U.S. comparable store sales to be up 3% to 4%"
Q1 = "For the first quarter of Fiscal 2023, the Company expects diluted earnings per share to be in the range of $.58 to $.61"
GUIDES.append({"fy": 2023, "published": SOURCES["TJX87"]["published"], "source": "TJX87", "doc": "Q4 FY22 release", "quotes": [quote(_p, s) for s in (NOEPS, UP, Q1)],
               "fy_words": f"'{NOEPS[4:]}'", "rev_words": "U.S. comparable store sales up 3% to 4%", "q_eps_guide": {"quarter": "Q1 FY23", "range": [0.58, 0.61]}})
FA = "0000109198-22-000004"
src("TJX88", FA, f"{NAME} 8-K, Item 8.01", "the sale of a minority investment in a Russian retailer planned; a loss or an impairment charge possible")
_f = path(FA, "8-K__*.rows.txt")
GUIDES.append({"fy": 2023, "published": SOURCES["TJX88"]["published"], "source": "TJX88", "doc": "8-K of March 3, 2022",
               "quotes": [quote(_f, s) for s in ("has committed to divesting its equity ownership in Familia in support of the people of Ukraine", "TJX invested $225 million for a 25% non-controlling, minority interest in privately held Familia in November of 2019.",
                                                 "TJX may be required to record an impairment charge if the fair value of its Familia investment declines below its carrying value on the balance sheet", "the carrying value of TJX’s investment in Familia was $186 million")],
               "fy_words": "a 25% stake in a Russian off-price retailer, $186 million on the balance sheet, to be sold; a write-down or a loss possible"})
FY, EX = "For the full year Fiscal {}", "without the write-down of a stake in a Russian retailer"
guide("TJX90", 2023, (3.13, 3.20), (9.6, 9.8), "U.S. comparable store sales up 1% to 2%",
      ["adjusted diluted earnings per share in the range of $3.13 to $3.20", "is increasing its outlook for adjusted pretax margin to a range of 9.6% to 9.8%", "the Company now expects U.S. comparable store sales to be up 1% to 2%"],
      (0.65, 0.69), "For the second quarter of Fiscal 2023, the Company expects diluted earnings per share to be in the range of $.65 to $.69.", EX)
guide("TJX91", 2023, (3.05, 3.13), (9.7, 9.9), "U.S. comparable store sales down 2% to 3%",
      ["adjusted diluted earnings per share to $3.05 to $3.13", "adjusted pretax profit margin to be 9.7% to 9.9%", "updating its expectation for U.S. comparable store sales to a decrease of 2% to 3%"],
      (0.77, 0.81), "diluted earnings per share to be $.77 to $.81", "lowered, " + EX)
guide("TJX92", 2023, (3.07, 3.11), (9.8, 9.9), "U.S. comparable store sales down 1% to 2%", ["adjusted diluted earnings per share to be $3.07 to $3.11", "adjusted pretax profit margin to be 9.8% to 9.9%", "the Company is increasing its outlook for U.S. comparable store sales and is now planning a decrease of 1% to 2%"],
      (0.85, 0.89), "diluted earnings per share to be $.85 to $.89", EX + " and the tax benefit of its sale")
W53 = "53 weeks, the extra one worth about $0.10"
OV = "overall comparable store sales up {}"
guide("TJX93", 2024, (3.39, 3.51), (10.1, 10.3), OV.format("2% to 3%"),
      ["For the 53-week fiscal year ending February 3, 2024, the Company expects pretax profit margin to be in the range of 10.1% to 10.3% and diluted earnings per share to be in the range of $3.39 to $3.51.",
       "For the fiscal year ending February 3, 2024, the Company is planning overall comparable store sales to be up 2% to 3%.", "a diluted earnings per share benefit of approximately $.10 due to the 53rd week"],
      (0.68, 0.71), "diluted earnings per share to be in the range of $.68 to $.71", W53)
guide("TJX95", 2024, (3.49, 3.58), (10.3, 10.5), OV.format("2% to 3%"),
      ["increasing its expectations for pretax profit margin to a range of 10.3% to 10.5% and diluted earnings per share to be in the range of $3.49 to $3.58", "the Company continues to plan overall comparable store sales to be up 2% to 3%"],
      (0.72, 0.75), "diluted earnings per share to be in the range of $.72 to $.75", "raised; " + W53)
guide("TJX96", 2024, (3.66, 3.72), (10.7, 10.8), OV.format("3% to 4%"),
      ["increasing its expectations for pretax profit margin to a range of 10.7% to 10.8% and diluted earnings per share to be in the range of $3.66 to $3.72", "the Company is now planning overall comparable store sales to be up 3% to 4%"],
      (0.95, 0.98), "diluted earnings per share to be in the range of $.95 to $.98", "raised; " + W53)
guide("TJX97", 2024, (3.71, 3.74), (10.8, 10.8), OV.format("4% to 5%"),
      ["the Company expects pretax profit margin to be approximately 10.8% and is increasing its outlook for diluted earnings per share to be in the range of $3.71 to $3.74", "the Company is now expecting overall comparable store sales to be up 4% to 5%"],
      (1.07, 1.10), "diluted earnings per share to be in the range of $1.07 to $1.10", "raised; " + W53)
CO = "consolidated comparable store sales up {}"
guide("TJX98", 2025, (3.94, 4.02), (10.9, 11.0), CO.format("2% to 3%"),
      ["For full year Fiscal 2025, the Company is planning consolidated comparable store sales to be up 2% to 3%, pretax profit margin to be in the range of 10.9% to 11.0%, and diluted earnings per share to be in the range of $3.94 to $4.02."],
      (0.84, 0.86), "diluted earnings per share to be in the range of $.84 to $.86", "52 weeks")
guide("TJX100", 2025, (4.03, 4.09), (11.0, 11.1), CO.format("2% to 3%"),
      ["the Company continues to plan consolidated comparable store sales to be up 2% to 3%", "pretax profit margin to be in the range of 11.0% to 11.1% and increasing its diluted earnings per share outlook to be in the range of $4.03 to $4.09"],
      (0.88, 0.90), "diluted earnings per share to be in the range of $.88 to $.90", "raised")
guide("TJX101", 2025, (4.09, 4.13), (11.2, 11.2), CO.format("about 3%"),
      ["the Company is now planning consolidated comparable store sales to be up approximately 3%", "pretax profit margin to be approximately 11.2% and increasing its diluted earnings per share outlook to be in the range of $4.09 to $4.13"],
      (1.06, 1.08), "diluted earnings per share to be in the range of $1.06 to $1.08", "raised")
guide("TJX102", 2025, (4.15, 4.17), (11.3, 11.3), CO.format("3%"),
      ["the Company continues to expect consolidated comparable store sales to be up 3%", "pretax profit margin to be 11.3% and raising its diluted earnings per share outlook to be in the range of $4.15 to $4.17"],
      (1.12, 1.14), "diluted earnings per share to be in the range of $1.12 to $1.14", "raised")
FX = "exchange rates taken to cost about 3% of EPS growth"
guide("TJX103", 2026, (4.34, 4.43), (11.3, 11.4), CO.format("2% to 3%"),
      ["the Company is planning consolidated comparable store sales to be up 2% to 3%", "pretax profit margin to be in the range of 11.3% to 11.4%", "diluted earnings per share to be in the range of $4.34 to $4.43", "an approximately 3% negative impact to earnings per share growth"],
      (0.87, 0.89), "diluted earnings per share to be in the range of $.87 to $.89", FX)
guide("TJX105", 2026, (4.34, 4.43), (11.3, 11.4), "consolidated comparable sales up 2% to 3%",
      ["the Company continues to expect consolidated comparable sales to be up 2% to 3%", "pretax profit margin to be in the range of 11.3% to 11.4%", "diluted earnings per share to be in the range of $4.34 to $4.43",
       "The Company’s full year Fiscal 2026 guidance assumes that it can offset the significant incremental pressure it has experienced and continues to expect from tariffs."],
      (0.97, 1.00), "diluted earnings per share to be in the range of $.97 to $1.00", f"maintained; assumes that tariffs at their level of May 21, 2025 can be offset; {FX}")
guide("TJX106", 2026, (4.52, 4.57), (11.4, 11.5), "consolidated comparable sales up 3%",
      ["the Company now expects consolidated comparable sales to be up 3%", "pretax profit margin to be in the range of 11.4% to 11.5%", "raising its diluted earnings per share outlook to be in the range of $4.52 to $4.57"],
      (1.17, 1.19), "diluted earnings per share to be in the range of $1.17 to $1.19", "raised")
guide("TJX107", 2026, (4.63, 4.66), (11.6, 11.6), "consolidated comparable sales up 4%",
      ["the Company is now expecting its consolidated comparable sales to be up 4%", "increasing its pretax profit margin outlook to 11.6%", "raising its diluted earnings per share outlook to be in the range of $4.63 to $4.66",
       "The Company’s guidance assumes that it can continue to offset the pressure it expects from tariffs in the fourth quarter of Fiscal 2026."],
      (1.33, 1.36), "diluted earnings per share to be in the range of $1.33 to $1.36", "raised; assumes that tariffs can still be offset")
guide("TJX108", 2027, (4.93, 5.02), (11.7, 11.8), "consolidated comparable sales up 2% to 3%",
      ["For the full year Fiscal 2027, the Company is planning consolidated comparable sales to be up 2% to 3%, pretax profit margin to be in the range of 11.7% to 11.8%, and diluted earnings per share to be in the range of $4.93 to $5.02."],
      (0.97, 0.99), "diluted earnings per share to be in the range of $.97 to $.99", "52 weeks")
guide("TJX110", 2027, (5.08, 5.15), (11.9, 12.0), "consolidated comparable sales up 3% to 4%",
      ["the Company is raising its consolidated comparable sales outlook to be up 3% to 4%", "pretax profit margin outlook to be in the range of 11.9% to 12.0% and raising its diluted earnings per share outlook to be in the range of $5.08 to $5.15"],
      (1.15, 1.17), "diluted earnings per share to be in the range of $1.15 to $1.17", "raised; assumes higher fuel costs for the rest of the year")
guide("TJX111", 2027, (5.15, 5.20), (12.0, 12.1), "consolidated comparable sales up 3% to 4%",
      ["the Company continues to expect consolidated comparable sales to be up 3% to 4%", "adjusted pretax profit margin outlook to be in the range of 12.0% to 12.1%", "adjusted diluted earnings per share to be in the range of $5.15 to $5.20"],
      (1.30, 1.32), "adjusted diluted earnings per share to be in the range of $1.30 to $1.32", f"raised, without {REF} ($5.31-5.36 with it)")
guide("TJX112", 2027, (5.17, 5.20), (12.0, 12.1), "consolidated comparable sales up 4%",
      ["the Company now expects consolidated comparable sales to be up 4%", "full-year adjusted pretax profit margin to be in the range of 12.0% to 12.1%", "adjusted diluted earnings per share to be in the range of $5.17 to $5.20"],
      (1.42, 1.45), "adjusted diluted earnings per share to be in the range of $1.42 to $1.45", f"narrowed, without {REF} ($5.33-5.36 with it)")
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: the first release that states the new rate as declared ──
DIV, last_q = [], OLD["dividends"][-1]["quarterly"]
for p in PR:
    if abs(p["dividend_q"] - last_q) > 1e-9:
        last_q = p["dividend_q"]
        DIV.append({"published": p["published"], "source": p["source"], "quarterly": last_q, "note": f"${dol(last_q * 4)} a year: ${dol(last_q)} declared in the quarter ({p['quarter']} release)"})
assert [d["quarterly"] for d in DIV] == [0.295, 0.3325, 0.375, 0.425, 0.48]

F["_doc"] += DOC
F["sources"].update(sorted(SOURCES.items(), key=lambda x: int(x[0][3:])))
F["history_vintages"] += V
F["prints"] += PR
F["guides"] += GUIDES
F["dividends"] += DIV
F["events"] += EVENTS
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tjx_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_reported"], p["diluted_shares_m"], p["cash_b"], p["dividend_q"], "|", p.get("margin_note"))
    if "fy_actual" in p:
        print("   ", {k: p["fy_actual"][k] for k in ("eps_normalized", "eps_reported", "op_margin", "sales_growth", "tax_rate", "net_interest_b")})
for x in GUIDES:
    print(x["published"], x["fy"], x.get("eps_guide"), x.get("op_margin_guide_bp"), x.get("fy_margin_guide_base"), x.get("rev_words"), x.get("q_eps_guide"))
for v in V:
    print(v["published"], v["sources"], v["eps_normalized"], v["prev_fy_op_margin"], v["fcf_b"], v["groups"])
print(DIV)
