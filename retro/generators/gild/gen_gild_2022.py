#!/usr/bin/env python3
"""
Extend retro/facts/GILD.json (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from Gilead's own filings.

    for s in gen_gild gen_gild_2010 gen_gild_2014 gen_gild_2018; do python3 -I retro/generators/gild/$s.py GILD_DIR; done   # the base
    python3 -I retro/generators/gild/gen_gild_2022.py GILD_DIR [--check]
    python3 -I retro/tools/verbatim.py GILD_DIR/checklist_gild_2022.json

GILD_DIR is gen_gild.py's edgar.py download directory (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2022-01-01 --to 2026-12-22 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2010-01-01 --to 2021-12-31 --forms 10-K
The base is retro/facts/GILD.json as gen_gild_2018.py writes it (the committed sheet of 2021-12-31): every earlier fact is asserted
unchanged and this script only appends. The reading helpers are gen_gild.py's own, executed from its text. Only filings accepted on or
before 2026-12-18 enter the sheet. --check compares the output with the committed sheet, cut back to the base first. Every figure is
carried in thousands, as in the base (the filings print whole millions).
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_gild.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_gild.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

_NORM = {}


def quote(p, s):                                    # gen_gild.py's check, with each file's collapsed text kept (the 10-Ks are long)
    if p not in _NORM:
        _NORM[p] = norm(text(p))
    assert norm(s) in _NORM[p], (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def sentence(p, regex):
    if p not in _NORM:
        _NORM[p] = norm(text(p))
    m = re.search(regex, _NORM[p])
    assert m, (p, regex)
    return quote(p, m.group(0))


LAST_BASE = 87                                      # GD1-GD87 are the 2008-2021 sheet's sources
START, CUTOFF = "2022-01-01", "2026-12-18"
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names")
NEW_READINGS = ("GENAI", "GLP1")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or "_doc_2022_2026" in BASE:              # cut the committed sheet back to the 2008-2021 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in LISTS},
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k not in NEW_READINGS}}
    BASE.pop("_doc_2022_2026", None)
assert all(x["published"] < START for k in LISTS for x in BASE[k]) and len(BASE["splits"]) == 5, "start from gen_gild_2018.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE
assert (len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (58, 15, 35, 7)
BASE0 = copy.deepcopy(BASE)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2021: ("0000882095-22-000007", "GD88"), 2022: ("0000882095-23-000007", "GD89"), 2023: ("0000882095-24-000007", "GD90"),
        2024: ("0000882095-25-000006", "GD91"), 2025: ("0000882095-26-000006", "GD92")}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Gilead Sciences, Inc. FY{fy} 10-K",
                   "statements of income, revenues by product and region, cash flows, risk factors, the dividend program")
        for fy, (acc, sid) in TENK.items()}
REL = [("Q4 2021", "0000882095-22-000003"), ("Q1 2022", "0000882095-22-000010"), ("Q2 2022", "0000882095-22-000016"), ("Q3 2022", "0000882095-22-000022"),
       ("Q4 2022", "0000882095-23-000003"), ("Q1 2023", "0000882095-23-000014"), ("Q2 2023", "0000882095-23-000022"), ("Q3 2023", "0000882095-23-000029"),
       ("Q4 2023", "0000882095-24-000003"), ("Q1 2024", "0000882095-24-000010"), ("Q2 2024", "0000882095-24-000020"), ("Q3 2024", "0000882095-24-000025"),
       ("Q4 2024", "0000882095-25-000003"), ("Q1 2025", "0000882095-25-000009"), ("Q2 2025", "0000882095-25-000030"), ("Q3 2025", "0000882095-25-000044"),
       ("Q4 2025", "0000882095-26-000003"), ("Q1 2026", "0000882095-26-000022"), ("Q2 2026", "0000882095-26-000028"), ("Q3 2026", "0000882095-26-000037")]
REL = [(q, acc, f"GD{93 + n}") for n, (q, acc) in enumerate(REL)]
SID = {q: sid for q, _, sid in REL}
PREL = {q: source(sid, acc, "eightk", "EX-99*__*.rows.txt", f"Gilead Sciences, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of income, non-GAAP reconciliation, product sales by region, the full-year guidance")
        for q, acc, sid in REL}

QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
near = lambda a, b, tol=2000: abs(a - b) <= tol     # rounded millions may miss their total by 1 or 2
K = 1000                                            # millions -> the thousands every figure is carried in

# ══════════════════════════════════════════════════════════════════
# 2. The earnings releases, all accepted after the close
# ══════════════════════════════════════════════════════════════════
LOSSY = r"(?:\(loss\) income|income \(loss\)|income|\(loss\) earnings|earnings \(loss\)|earnings)"
PRETAX = rf"(?i){LOSSY} before income taxes"
TAX = r"(?i)Income tax (expense|benefit|\(benefit\) expense|expense \(benefit\)|benefit \(expense\)|\(expense\) benefit)"
NET = rf"(?i)Net {LOSSY}"
EPS_D = rf"(?i)(Net income per share attributable to Gilead common stockholders - diluted|Diluted {LOSSY} per share( attributable to Gilead)?)"
SHS_D = rf"(?i)(Shares used in per share calculation - diluted|Shares used in diluted {LOSSY} per share( attributable to Gilead)? calculation)"
NONGAAP = rf"(?i)Non-GAAP diluted (EPS|{LOSSY} per share) ?(\(\d\))?"
REGION = {"U.S.": "us", "Europe": "eu", "Other International": "row", "Rest of World": "row"}


def regional(p, j):
    """{product line: {region: cells}} of the release's product sales summary. The releases to Q4 2025 print 'Product – Region | ...', those
    from Q1 2026 'Product | U.S. | ...' with the other regions on rows of their own; footnote marks are dropped."""
    out, name = {}, None
    clean = lambda s: re.sub(r"\s*\(\d\)", "", s).strip()
    for l in text(p).split("\n")[j:]:
        if "|" not in l:
            continue
        a = l.split("|")[0].strip()
        m = re.fullmatch(r"(.+?) ?[–-] ?(U\.S\.|Europe|Other International|Rest of World)", clean(a))
        if m:
            name, reg, c = m.group(1).strip(), m.group(2), cells(l)
        elif l.split("|")[1].strip() == "U.S.":
            name, reg, c = clean(a), "U.S.", cells(l.split("|", 1)[1])
        elif a in REGION and name:
            reg, c = a, cells(l)
        else:
            continue
        if REGION[reg] not in out.setdefault(name, {}):
            out[name][REGION[reg]] = (c, l)
    return out


def antivirals(p, n, j, q):
    """U.S. and international antiviral product sales, the named antiviral lines of the summary added up (the encoding of the base from Q2
    2018): HIV, hepatitis C and hepatitis B/D (their totals to Q4 2023, one 'Total Liver Disease' from Q1 2024) and Veklury. Livdelzi, for a
    liver disease no virus causes, sits inside the liver total from Q3 2024 and leaves it from Q1 2026, when it gets a line of its own."""
    t = regional(p, j)
    plus = ["Total HIV"] + (["Total Liver Disease"] if "Total HCV" not in t else ["Total HCV", "Total HBV/HDV"]) + ["Veklury"]
    minus = ["Livdelzi"] if "Livdelzi" in t else []
    assert ("Total HCV" not in t) == (int(q[3:]) >= 2024) and (minus != []) == (int(q[3:]) >= 2026), (q, sorted(t))
    out = {"us": [0.0] * n, "intl": [0.0] * n}
    for part in plus + minus:
        assert set(t[part]) == {"us", "eu", "row"}, (q, part, t[part])
        for reg, (c, l) in t[part].items():
            quote(p, l)
            assert len(c) == n, (q, l)
            k = "us" if reg == "us" else "intl"
            out[k] = [a + (-b if part in minus else b) * K for a, b in zip(out[k], c)]
    mixed = "Livdelzi" in next(l for l in text(p).split("\n") if re.match(r"\(4\) Includes ledipasvir", l)) if int(q[3:]) >= 2024 else False
    how = ("HIV, liver disease and COVID-19 products" if "Total Liver Disease" in plus else "HIV, hepatitis C, hepatitis B/D and COVID-19 products")
    how += " of the release's product sales summary, added up"
    if minus:
        how += ", without Livdelzi, no antiviral, which has its own line"
    elif mixed:
        how += "; the liver line holds some Livdelzi, no antiviral, which the release does not state apart"
    assert mixed == (q in ("Q3 2024", "Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025")), (q, mixed)
    tot = {k: t["Total product sales"][k][0] for k in t["Total product sales"]} if "Total product sales" in t else None
    return out["us"], out["intl"], how, tot


def release(q):
    """The release's figures (thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^(GAAP )?CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    assert re.search(r"\(in millions", "\n".join(text(p).split("\n")[i:i + 6])), q
    out, i0 = {}, i
    for k, rx in (("product", r"Product sales"), ("other", r"Royalty, contract and other revenues"), ("total", r"Total revenues"),
                  ("cos", r"Cost of goods sold"), ("ipr", r"Acquired in-process research and development expenses"), ("pretax", PRETAX), ("taxes", TAX), ("net", NET),
                  ("eps", EPS_D), ("shares", SHS_D)):
        v, i = row(p, rx, 0, i0, i0 + 34)
        out[k] = v if k == "eps" else [x * K for x in v]
    # the releases of 2021-2023 show the tax expense as a deduction, those from 2024 as an expense: carried as an expense
    if not near(out["pretax"][0] - out["taxes"][0], out["net"][0]):
        out["taxes"] = [-x for x in out["taxes"]]
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    assert all(near(a - b, c) for a, b, c in zip(out["pretax"], out["taxes"], out["net"])), q
    assert all(near(a + b, c) for a, b, c in zip(out["product"], out["other"], out["total"])), q
    out["dps"] = row(p, r"Cash dividends declared per share", 0, i0, i0 + 34)[0][0]
    out["nongaap"] = row(p, NONGAAP, 0, i)[0]
    assert len(out["nongaap"]) == n, q
    j = line_index(p, r"^PRODUCT SALES SUMMARY", 0, i)
    out["us"], out["intl"], out["how"], tot = antivirals(p, n, j, q)
    if tot:
        assert set(tot) == {"us", "eu", "row"} and all(near(sum(tot[k][c] for k in tot) * K, out["product"][c]) for c in range(n)), (q, tot)
    return out


R = {q: release(q) for q, *_ in REL}
for q in R:                                         # the year-ago column of each release: the figure of a year before, but for the recasts it names
    prior = f"{q[:2]} {int(q[3:]) - 1}"
    if prior in R:
        assert R[q]["total"][1] == R[prior]["total"][0] and R[q]["pretax"][1] == R[prior]["pretax"][0] and R[q]["eps"][1] == R[prior]["eps"][0], q
        if q[3:] != "2026":                          # (from 2026 Livdelzi is out of both columns)
            assert near(R[q]["us"][1], R[prior]["us"][0], 3000) and near(R[q]["intl"][1], R[prior]["intl"][0], 4000), (q, R[q]["us"], R[prior]["us"])
PUB = {**{p["quarter"]: p["published"] for p in BASE["prints"]}, **{q: SOURCES[sid]["published"] for q, _, sid in REL}}


def next_print(q):
    """the next release, timed by the same quarter's release a year earlier"""
    fy, n = int(q[3:]), int(q[1])
    nq, prior = (f"Q{n + 1} {fy}", f"Q{n + 1} {fy - 1}") if n < 4 else (f"Q1 {fy + 1}", f"Q1 {fy}")
    d = dt.date.fromisoformat(PUB[prior])
    assert PUB[prior] < PUB[q], (q, prior)
    return f"{nq} print ({'early' if d.day <= 10 else 'mid' if d.day <= 20 else 'late'}-{d:%B})".replace("early-", "early ").replace("late-", "late ")


# ── the one-off tests (the AAPL FY2002 test and its AVGO FY2018 mirror) on each Q4 release's own lines. Amortization of purchased intangibles
#    recurs and stays out. From 2022 the company no longer lists acquired research after tax, so the income statement's figure before tax is
#    taken (an upper bound, as part of it is deductible), and so are the settlements, terminations and opt-in payments the text names
ONE_OFFS = {
    2021: (("Acquired IPR&D expenses", "acquired research"), ("Acquisition-related and other costs(1)(3)", "acquisition and other costs"),
           ("(Gain) loss from equity securities, net", "equity losses"), ("Discrete and related tax charges(4)", "discrete tax charges")),
    2022: (("IPR&D impairment", "research impairments"), ("Acquisition-related – other costs(2)", "other acquisition costs"), ("Other(1)", "other items"),
           ("Loss (gain) from equity securities, net", "equity losses"), ("Discrete and related tax charges(3)", "discrete tax charges")),
    2023: (("Restructuring", "restructuring"), ("IPR&D impairment", "research impairments"), ("Acquisition-related – other costs(4)", "other acquisition costs"),
           ("(Gain) loss from equity securities, net", "equity losses"), ("Discrete and related tax charges(5)", "discrete tax charges"), ("Other(2)(3)", "other items")),
    2024: (("IPR&D impairment", "research impairments"), ("Restructuring", "restructuring"), ("Acquisition-related – other costs(3)", "other acquisition costs"),
           ("Loss (gain) from equity securities, net", "equity losses"), ("Discrete and related tax charges(4)", "a discrete tax benefit")),
    2025: (("IPR&D impairment", "research impairments"), ("Restructuring", "restructuring"), ("Acquisition-related – other costs(2)", "other acquisition costs"),
           ("Other(3)", "other items"), ("(Gain) loss from equity securities, net", "equity gains"), ("Discrete and related tax charges(4)", "a discrete tax benefit"))}
NAMED = {                                           # before tax, from the release's text: (its words, $ millions, what it is)
    2021: ((r"The decrease was primarily driven by a \$1\.25 billion charge related to a legal settlement and a charge of \$625 million related to the Arcus "
            r"Biosciences, Inc\. \(“Arcus”\) collaboration opt-in", ((1250.0, "a legal settlement"), (625.0, "a collaboration opt-in payment"))),),
    2022: ((r"SG&A expenses increased primarily due to the charge of \$406 million associated with the termination of the Trodelvy collaboration agreement with "
            r"Everest", ((406.0, "a collaboration's termination"),)),),
    2023: ((r"primarily due to a \$525 million litigation settlement with certain plaintiffs in the HIV antitrust litigation", ((525.0, "a litigation settlement"),)),),
    2025: ((r"Total full year 2025 royalty, contract and other revenues increased by approximately \$383 million compared to 2024, primarily driven by revenue "
            r"related to a previous sale of intellectual property not expected to reoccur\.", ((-383.0, "a sale of intellectual property"),)),)}


def one_off_test(fy):
    p = PREL[f"Q4 {fy}"]
    net, i = row(p, r"GAAP net income (\(loss\) )?attributable to Gilead")
    net = net[2]
    items = []
    for lab, words in ONE_OFFS[fy]:
        v, _ = row(p, re.escape(lab), 0, i, i + 10)
        assert len(v) == 4, (fy, lab, v)
        items.append((words, v[2]))
    if fy >= 2022:
        items.append(("acquired research before tax", R[f"Q4 {fy}"]["ipr"][2] / K))
    for rx, named in NAMED.get(fy, ()):
        sentence(p, rx)
        items += [(f"{w} before tax", v) for v, w in named]
    ch, be = sum(v for _, v in items if v > 0), -sum(v for _, v in items if v < 0)
    s = ch - be
    fails = s > net or -s > net + s or ch > net or be > net - be        # net of each other, and each side alone
    say = ", ".join(f"{w} ${v:,.0f}M" if v >= 0 else f"{w} $({-v:,.0f}M)" for w, v in items)
    return {"net_income_m": net, "items_m": [[w, v] for w, v in items], "charges_m": ch, "benefits_m": be, "net_m": s, "distorted": fails,
            "eps_ratio": round(net / (net + s), 3), "words": say}


TEST = {fy: one_off_test(fy) for fy in ONE_OFFS}
assert {fy: t["distorted"] for fy, t in TEST.items()} == {2021: False, 2022: False, 2023: False, 2024: True, 2025: False}, TEST
assert {fy: (t["charges_m"], t["benefits_m"]) for fy, t in TEST.items()} == {
    2021: (3090.0, 0.0), 2022: (4318.0, 12.0), 2023: (2692.0, 29.0), 2024: (8390.0, 243.0), 2025: (1696.0, 1167.0)}, TEST


def excluded_note(fy):
    t, y = TEST[fy], f"FY{fy % 100:02d}"
    return (f"GAAP ${R[f'Q4 {fy}']['eps'][2]:.2f}; the Q4 {fy} release lists one-off items of ${t['charges_m']:,.0f}M ({t['words']}) against "
            f"${t['net_income_m']:,.0f}M of net income, and its non-GAAP ${R[f'Q4 {fy}']['nongaap'][2]:.2f} also removes recurring amortization and keeps the "
            "acquired research, so no published figure excludes only them: a distorted year, excluded with its own days (method r2)")


def money_range(l):
    """the last '$a - $b' range of a guidance row (a loss in parentheses)"""
    r = re.findall(r"\$ ?(\(?[\d,.]+\)?)\s*[–-]\s*\$ ?(\(?[\d,.]+\)?)", l)
    assert r, l
    return [num(x) for x in r[-1]]


RECUR = {}                                          # what the year's first guide leaves out, before any acquisition: the recurring part


def guide_of(q, pub, sid, gfy):
    """The full-year guide of a release: total product sales and a GAAP diluted EPS range."""
    p, r = PREL[q], R[q]
    lines = text(p).split("\n")
    find = lambda rx, lo=0: next(l for l in lines[lo:] if re.match(rx, l))
    if int(q[3:]) <= 2023:                          # 'Total product sales between $23.8 billion and $24.3 billion' to the Q4 2023 release
        l = quote(p, find(r"•Total product sales between \$"))
        m = re.match(r"•(Total product sales between \$([\d.]+) billion (?:and|to) \$([\d.]+) billion)", l)
        words, sales = m.group(1), [round(float(x) * 1000, 1) for x in m.groups()[1:]]
    else:                                           # then a table: low end, high end
        at = lines.index("Guidance and Outlook") if "Guidance and Outlook" in lines else 0
        l = quote(p, find(r"Product sales \| \d", at))
        assert "Low End | High End" in "\n".join(lines[at:at + 5]), (q, lines[at:at + 5])
        sales, words = [num(x) for x in l.split("|")[1:3]], " ".join(x.strip() for x in l.split("|")[:3])
    assert len(sales) == 2 and 20000 < sales[0] < sales[1] < 35000, (q, l)
    gm = quote(p, find(r"Non-GAAP projected product gross margin \|"))
    eps = quote(p, find(rf"(?i)GAAP projected diluted (EPS|{LOSSY} per share) \|"))
    adj, non = [quote(p, lines[lines.index(eps) + n]) for n in (1, 2)]
    assert re.match(r"(IPR&D impairment, a|A)cquisition-related", adj) and re.match(r"Non-GAAP projected diluted", non), (q, adj, non)
    adj_ps = float(re.search(r"([\d.]+)\s*$", adj).group(1))
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release", "product_sales_guide_m": sales, "product_sales_quote": words,
         "gross_margin_words": gm.split("|")[-1].strip(), "prior_fy": gfy - 1, "eps_guide": money_range(eps),
         "eps_quote": eps.split("|")[0].strip() + " " + eps.split("|")[-1].strip(), "eps_adj": money_range(non), "eps_impact": f"${adj_ps:.2f}", "excluded_per_share": adj_ps}
    mid = sum(g["eps_guide"]) / 2
    assert abs(mid + adj_ps - sum(g["eps_adj"]) / 2) < 0.051, (q, g)
    if q[1] == "4":
        RECUR[gfy] = adj_ps
    # the one-off test on the guide: what the non-GAAP range leaves out beyond the recurring part, plus the acquired research already booked in
    # the guided year (before tax; in both ranges since 2022), against the GAAP midpoint; a loss midpoint has no P/E whatever it holds
    ytd = 0.0 if q[1] == "4" else r["ipr"][0 if q[1] == "1" else 2] / r["shares"][0 if q[1] == "1" else 2]
    extra = max(0.0, adj_ps - RECUR[gfy])
    g["one_offs_per_share"] = round(extra + ytd, 2)
    if mid > 0 and extra + ytd > mid:
        g["distorted"] = (f"the range leaves in about ${extra + ytd:.2f} a share of one-off charges (${adj_ps:.2f} left out of the non-GAAP range less the "
                          f"${RECUR[gfy]:.2f} the year's first guide left out, and ${ytd:.2f} before tax of acquired research booked so far), more than its "
                          f"${mid:.2f} midpoint")
    return g


# the first filing that states each rate: the 10-K for 2022 and 2023, the Q4 release from 2024
RATE = {2021: (0.73, "10-K"), 2022: (0.75, "10-K"), 2023: (0.77, "release"), 2024: (0.79, "release"), 2025: (0.82, "release")}
PRINTS, GUIDES, DIVIDENDS = [], [], []
for q, acc, sid in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "after the close" in filed and START <= pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    t, t0 = r["total"][:2]
    assert not re.search(r"net foreign currency exchange impact|constant currency", text(p), re.I), (q, "the releases of 2022-2026 state no currency effect")
    rep = pct(t, t0)
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    bullets = [l for l in text(p).split("\n") if l.startswith("•") and re.search(r"repurchase", l)]
    cash = next((l for l in bullets if re.search(r"paid (cash )?dividends of", l)), None) or next(l for l in bullets if "dividend payments" in l)
    cash = quote(p, cash.lstrip("•").strip()).rstrip(".") + "."
    cash = next((s for s in re.split(r"(?<=\w)\. (?=[A-Z])", cash.rstrip(".")) if "repurchase" in s and "dividend" in s)) + "."
    quote(p, cash)
    note = (f"royalty, contract and other revenues ${r['other'][0] / K:,.1f}M against ${r['other'][1] / K:,.1f}M a year earlier, in total revenues as published; "
            f"acquired in-process research and development ${r['ipr'][0] / K:,.1f}M against ${r['ipr'][1] / K:,.1f}M, in the pre-tax margin as published; "
            "the release prints whole millions")
    if q == "Q4 2021":
        note += f"; the quarter carries '{sentence(p, NAMED[2021][0][0]).split('driven by ')[1]}', in the margins as published"
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}; public before the open of {pub}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "us_m": M(r["us"][0]), "us_prior_m": M(r["us"][1]), "intl_m": M(r["intl"][0]), "intl_prior_m": M(r["intl"][1]),
                   "fx_m": None, "fx_on": None, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": rep, "us_pct": pct(*r["us"][:2]), "intl_pct": pct(*r["intl"][:2]),
           "geo_note": (f"U.S. antiviral product sales ${r['us'][0] / K:,.1f}M {pct(*r['us'][:2]):+.1f}%, Europe and other international"
                        f" ${r['intl'][0] / K:,.1f}M {pct(*r['intl'][:2]):+.1f}% ({r['how']})"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": rep, "lc_stated": False,
           "lc_note": f"total revenues {rep:+.1f}% as reported (the release states no currency effect)",
           "cash_return_text": f"cash dividends declared ${r['dps']:.2f} a share in the quarter; '{cash}'",
           "next_print": next_print(q),
           "eps_note": (f"GAAP diluted EPS {usd(r['eps'][0])} against {usd(r['eps'][1])}; the company's non-GAAP {usd(r['nongaap'][0])} is shown only "
                        "(it removes the amortization of purchased intangibles, which recurs)"),
           "note": note}
    if qn == 4:
        c = {k: r[k][2:] for k in ("product", "other", "total", "cos", "pretax", "taxes", "eps", "shares", "us", "intl", "nongaap")}
        y = f"FY{fy % 100:02d}"
        prior = {p["fy"]: p["fy_actual"]["eps_gaap"] for p in BASE["prints"] + PRINTS if p.get("fy_actual")}[fy - 1]
        assert c["eps"][1] == prior, (q, "the Q4 release restates no earlier year")
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes ${c['pretax'][0] / K:,.1f}M / total revenues ${c['total'][0] / K:,.1f}M ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "us_pct": pct(*c["us"]), "intl_pct": pct(*c["intl"]), "geo_basis": "antiviral product sales",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4),
            "tax_note": f"{y} provision ${c['taxes'][0] / K:,.1f}M / pre-tax ${c['pretax'][0] / K:,.1f}M",
            "one_off_test": TEST[fy],
            "normalization_note": (f"{y} is excluded" if TEST[fy]["distorted"] else
                                   f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's non-GAAP ${c['nongaap'][0]:.2f} "
                                   "also removes amortization, which recurs: shown only)")}
        assert c["taxes"][0] > 0, q
        if TEST[fy]["distorted"]:
            rec["fy_actual"]["excluded"] = excluded_note(fy)
        rate, where = RATE[fy]
        stated = re.search(r"dividend[^.\n]{0,80}\$" + re.escape(f"{rate:.2f}"), text(p))
        assert bool(stated) == (where == "release"), (q, "which filing states the rate first")
        if stated:
            dq = sentence(p, rf"declared a quarterly dividend of \${rate:.2f} per share of common stock for the first quarter of {fy + 1}\.")
            DIVIDENDS.append({"published": pub, "source": sid, "quarterly": rate,
                              "note": f"${rate:.2f} a quarter, annualized: the Board '{dq}' ({q} release, the first filing that states the rate)"})
    PRINTS.append(rec)
    gfy = fy + 1 if qn == 4 else fy
    g = guide_of(q, pub, sid, gfy)
    if qn == 4:                                           # the 10-K is not public yet: the release's own full year is the base
        g.update(prior_source=sid, prior_product_sales_m=M(r["product"][2]))
    else:
        g.update(prior_source=TENK_ID[gfy - 1])
    GUIDES.append(g)
SAY = [(g["doc"], g["fy"], *(int(x) for x in g["product_sales_guide_m"]), *g["eps_guide"], bool(g.get("distorted"))) for g in GUIDES]
assert SAY == [("Q4 2021 release", 2022, 23800, 24300, 4.70, 5.20, False), ("Q1 2022 release", 2022, 23800, 24300, 3.00, 3.50, False),
               ("Q2 2022 release", 2022, 24500, 25000, 2.90, 3.30, False), ("Q3 2022 release", 2022, 25900, 26200, 3.35, 3.55, False),
               ("Q4 2022 release", 2023, 26000, 26500, 5.30, 5.70, False), ("Q1 2023 release", 2023, 26000, 26500, 4.75, 5.15, False),
               ("Q2 2023 release", 2023, 26300, 26700, 4.50, 4.85, False), ("Q3 2023 release", 2023, 26700, 26900, 4.55, 4.75, False),
               ("Q4 2023 release", 2024, 27100, 27500, 5.15, 5.55, False), ("Q1 2024 release", 2024, 27100, 27500, 0.10, 0.50, True),
               ("Q2 2024 release", 2024, 27100, 27500, 0.00, 0.30, True), ("Q3 2024 release", 2024, 27800, 28100, 0.05, 0.25, True),
               ("Q4 2024 release", 2025, 28200, 28600, 5.95, 6.35, False), ("Q1 2025 release", 2025, 28200, 28600, 5.65, 6.05, False),
               ("Q2 2025 release", 2025, 28300, 28700, 5.85, 6.15, False), ("Q3 2025 release", 2025, 28400, 28700, 6.65, 6.85, False),
               ("Q4 2025 release", 2026, 29600, 30000, 6.75, 7.15, False), ("Q1 2026 release", 2026, 30000, 30400, -3.25, -2.85, False),
               ("Q2 2026 release", 2026, 30100, 30400, -3.75, -3.40, False), ("Q3 2026 release", 2026, 31000, 31300, -4.40, -4.05, False)], SAY
assert RECUR == {2022: 1.50, 2023: 1.30, 2024: 1.70, 2025: 1.75, 2026: 1.70}, RECUR

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages (FY2021-FY2025 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that reports it.
#    These 10-Ks print no five-year table (Item 6 is gone), so each gives the three years of its statements of income
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    i0 = next(i for i in (line_index(p, r"(?i)^Consolidated Statements of (Income|Operations)$|^\(in millions, except per share amounts\)", n) for n in range(9))
              if rows_in(p, i, i + 12, r"Product sales") and rows_in(p, i, i + 40, SHS_D))
    out = {}
    for k, rx in (("product", r"Product sales"), ("total", r"Total revenues"), ("cos", r"Cost of goods sold"), ("pretax", PRETAX), ("taxes", TAX), ("net", NET),
                  ("eps", EPS_D), ("shares", SHS_D)):
        v, _ = row(p, rx, 0, i0, i0 + 40)
        assert len(v) == 3, (fy, k, v)
        out[k] = v if k == "eps" else [x * K for x in v]
    if not near(out["pretax"][0] - out["taxes"][0], out["net"][0]):
        out["taxes"] = [-x for x in out["taxes"]]
    assert all(near(a - b, c) for a, b, c in zip(out["pretax"], out["taxes"], out["net"])), (fy, out)
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate(years)}


def geography(fy):
    """{year: (U.S. revenues, total revenues)} from the one table by product and region, four columns a year"""
    p = P10K[fy]
    c = next(cells(quote(p, l)) for _, l in rows_in(p, 0, 10 ** 9, r"Total revenues") if len(cells(l)) == 12)
    assert all(near((c[k] + c[k + 1] + c[k + 2]) * K, c[k + 3] * K) for k in (0, 4, 8)), (fy, c)
    us, tot = c[0::4], c[3::4]
    assert all(tot[k] * K == ST[fy][fy - k]["total"] for k in range(3)), (fy, us, tot)
    return {fy - k: (us[k] * K, tot[k] * K) for k in range(3)}


ST = {fy: statement(fy) for fy in TENK}
GEO = {fy: geography(fy) for fy in TENK}
for fy in range(2022, 2026):                          # no 10-K restates a year of the one before
    assert all(ST[fy][y][k] == ST[fy - 1][y][k] for y in (fy - 1, fy - 2) for k in ("product", "total", "pretax", "eps", "shares")), fy
B20 = BASE["history_vintages"][-1]                       # the FY2020 10-K's vintage: 2012-2018 are carried from it
ITEM = {y: re.search(rf"FY{y % 100}'s (listed item|largest one-off) stays in: '.*?'(?=; FY|$)", B20["normalization"]).group(0) for y in (2012, 2016)}
OLD = {y: re.search(rf"FY{y % 100}'s listed one-offs stay in \(.*?of net income\)", B20["normalization"]).group(0) for y in (2018, 2019)}


def product_table(fy):
    """[(product, year, prior year)] of the 10-K's revenue table, thousands; its 'Other' lines go into the rest"""
    p = P10K[fy]
    lines = text(p).split("\n")
    i = line_index(p, r"^HIV$", 0, line_index(p, r"^Disaggregation of Revenues"))
    j = next(k for k in range(i, len(lines)) if lines[k].startswith("Total product sales |"))
    tot = cells(quote(p, lines[j]))
    named, seen = [], 0.0
    for l in lines[i:j]:
        name = re.sub(r" ?\(\d\)$", "", l.split("|")[0].strip())
        c = cells(l)
        if "|" not in l or len(c) != 12 or name.startswith("Total"):
            continue
        quote(p, l)
        seen += c[3] * K
        if not name.startswith("Other"):
            named.append((re.sub(r"^(Revenue share [-–] Symtuza|Symtuza [-–] Revenue share)", "Symtuza revenue share", name), c[3] * K, c[7] * K))
    assert near(seen, tot[3] * K, 6000) and [tot[k] * K for k in (3, 7)] == [ST[fy][fy]["product"], ST[fy][fy - 1]["product"]], (fy, seen, tot)
    return named


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    pub, sid = SOURCES[TENK_ID[fy]]["published"], TENK_ID[fy]
    src_of = {**BASE["sources"], **SOURCES}
    eps, epub, esrc, gaap, rev, rsrc, sh, spub, ssrc = ({} for _ in range(9))
    gone = {**{int(k): v for k, v in B20["eps_excluded"].items()}, **{y: excluded_note(y) for y, t in TEST.items() if t["distorted"]}}
    out_years = [y for y in sorted(gone) if fy - 9 <= y <= fy]
    for y in range(fy - 9, fy + 1):
        k = str(y)
        f = max((x for x in ST if x <= fy and y in ST[x]), default=None)
        if f:
            rev[k], gaap[k], sh[k] = BN(ST[f][y]["total"]), ST[f][y]["eps"], M(ST[f][y]["shares"])
            rsrc[k] = ssrc[k] = src = TENK_ID[f]
        else:                                             # carried from the base's last vintage
            rev[k], rsrc[k], gaap[k] = B20["revenue_usd_b"][k], B20["revenue_sources"][k], B20["eps_gaap"][k]
            src, sh[k], ssrc[k] = B20["revenue_sources"][k], B20["diluted_shares_m"][k], B20["shares_sources"][k]
        spub[k] = src_of[ssrc[k]]["published"]
        if y not in out_years:
            eps[k], esrc[k], epub[k] = gaap[k], src, src_of[src]["published"]
            assert f or (B20["eps_sources"][k], B20["eps_normalized"][k]) == (src, gaap[k]), (fy, y)
    c, c0 = s[fy], s[fy - 1]
    i = next(k for k, l in enumerate(text(p).split("\n")) if l.startswith("Net cash provided by operating activities |") and
             any(re.match(r"(Capital expenditures|Purchases of property, plant and equipment) \|", x) for x in text(p).split("\n")[k:k + 12]))
    ocf, capex, buy, paid = [row(p, rx, 0, i, i + 26)[0][0] * K for rx in (r"Net cash provided by operating activities",
                             r"Capital expenditures|Purchases of property, plant and equipment",
                             r"Repurchases of common stock( under repurchase programs)?", r"Payments? of dividends")]
    y = f"FY{fy % 100:02d}"
    named = product_table(fy)
    grp = [[n, BN(a), pct(a, b) if b else None] for n, a, b in named]
    rest, rest0 = c["product"] - sum(a for _, a, _ in named), c0["product"] - sum(b for _, _, b in named)
    grp.append(["Other products", BN(rest), pct(rest, rest0)])
    grp.append(["Royalty, contract and other", BN(c["total"] - c["product"]), pct(c["total"] - c["product"], c0["total"] - c0["product"])])
    grp.sort(key=lambda g: -g[1])
    assert abs(sum(g[1] for g in grp) - c["total"] / 1e6) < 1e-6 and all(g[1] > 0 for g in grp) and len(grp) >= 11, (fy, grp)
    g = GEO[fy]
    who = r"Gilead Sciences, Inc\. \(“Gilead,” “we,” “our” or “us”\)" if fy < 2023 else \
        r"Gilead Sciences, Inc\. \(including its consolidated subsidiaries, referred to as “Gilead,” the “company,” “we,” “our” or “us”\)"
    opening = sentence(p, who + r" is a biopharmaceutical company that has pursued and achieved breakthroughs in medicine for more than three decades, with the "
                       r"goal of creating a healthier world for all people\.")
    r1 = sentence(p, r"We receive a substantial portion of our revenue from sales of our products for the treatment and prevention of HIV infection\.")
    r2 = sentence(p, r"New branded or generic products entering major markets affects? our ability to maintain pricing and market share\.")
    low = text(p).lower()
    assert "cyclical" not in low, fy
    rate, where = RATE[fy]
    dq = sentence(p, r"([Oo]n February \d+, 20\d\d|In February 20\d\d), we announced that our Board of Directors declared a quarterly (cash )?dividend( increase of [\d.]+% from \$[\d.]+ to| of) \$" + f"{rate:.2f}".replace(".", r"\.") +
                  r" per share of our common stock")
    dnote = f"${rate:.2f} a quarter, annualized: '{dq}' (FY{fy} 10-K" + (", the first filing that states the rate)" if where == "10-K" else ")")
    if where == "10-K":
        DIVIDENDS.append({"published": pub, "source": sid, "quarterly": rate, "note": dnote})
    norm_ = ("diluted EPS, each figure as its filing prints it and put on the AS_OF share basis; the company's non-GAAP EPS also removes amortization of purchased "
             "intangibles, which recurs, and to 2019 stock-based compensation, so it is shown only, and GAAP stands: ")
    norm_ += "; ".join(f"FY{int(k) % 100:02d} ${v:.2f}" for k, v in eps.items())
    norm_ += "".join("; " + x[k] for x in (ITEM, OLD) for k in x if str(k) in eps)
    norm_ += "".join(f"; FY{k % 100:02d}'s listed one-offs stay in ({TEST[k]['words']}, the rest after tax, against ${TEST[k]['net_income_m']:,.0f}M of net income)"
                     for k in TEST if str(k) in eps and k <= fy)
    qsrc = [s_ for k, s_ in ((2017, "GD71"), (2018, "GD75"), (2019, "GD79"), (2020, "GD84")) if fy - 9 <= k] + [SID[f"Q4 {k}"] for k in TEST if k <= fy]
    ids = sorted({*rsrc.values(), *esrc.values(), *ssrc.values()}, key=lambda x: int(x[2:])) + qsrc
    pq = PREL[f"Q4 {fy}"]
    csh, _ = row(pq, r"Cash, cash equivalents and marketable (debt )?securities")
    return {"published": pub, "sources": ids, "company": "Gilead Sciences, Inc.", "exchange": "Nasdaq", "fy_label": y,
            "business_line": "biopharmaceuticals (antivirals for HIV, viral hepatitis and COVID-19, cell therapy and oncology products, AmBisome, royalties on partners' products)",
            "eps_gaap": gaap, "eps_normalized": eps, "eps_published": epub, "eps_sources": esrc,
            "eps_excluded": {str(k): gone[k] for k in out_years}, "revenue_usd_b": rev, "revenue_sources": rsrc,
            "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": spub, "shares_sources": ssrc,
            "shares_note": "diluted shares used in the per-share calculation, millions",
            "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2),
            "prev_fy_pretax_margin_note": f"{y} income before taxes ${c['pretax'] / K:,.1f}M / total revenues ${c['total'] / K:,.1f}M (FY{fy} 10-K)",
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_us_pct": pct(g[fy][0], g[fy - 1][0]), "prev_fy_intl_pct": pct(g[fy][1] - g[fy][0], g[fy - 1][1] - g[fy - 1][0]),
            "geo_basis": "revenues by geography", "product_sales_m": M(c["product"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
            "tax_note": f"{y} provision ${c['taxes'] / K:,.1f}M / pre-tax ${c['pretax'] / K:,.1f}M (FY{fy} 10-K)",
            "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash provided by operating activities ${ocf / K:,.1f}M less capital expenditures ${-capex / K:,.1f}M",
            "cash_b": round(csh[0] / 1000, 2),
            "cash_note": f"cash, cash equivalents and marketable {'debt ' if fy > 2022 else ''}securities ${csh[0]:,.1f}M at year-end (Q4 {fy} release)",
            "dividend_annual": round(rate * 4, 2), "dividend_note": dnote,
            "cash_return_text": f"dividends paid ${-paid / K:,.1f}M and repurchases of common stock ${-buy / K:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
            "groups": grp, "groups_basis": f"{y} product sales by product and other revenues (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
            "pe_window_start": f"{fy - 9}-01-01", "eps_first_excluded": {}, "normalization": norm_, "key_tail": B20["key_tail"]}


VINTAGES = [vintage(fy) for fy in TENK]
DIVIDENDS.sort(key=lambda d: d["published"])
assert [v["published"] for v in VINTAGES] == ["2022-02-24", "2023-02-23", "2024-02-26", "2025-03-03", "2026-02-25"], [v["published"] for v in VINTAGES]
assert [(d["published"], d["quarterly"]) for d in DIVIDENDS] == [("2022-02-24", 0.73), ("2023-02-23", 0.75), ("2024-02-07", 0.77), ("2025-02-12", 0.79), ("2026-02-11", 0.82)]
for v in VINTAGES:                                    # each Q4 release's year equals the 10-K that follows
    k = max(v["eps_gaap"], key=int)
    a = next(p["fy_actual"] for p in PRINTS if p.get("fy_actual") and str(p["fy"]) == k)
    assert (a["eps_gaap"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_gaap"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k]), k
    assert (k in v["eps_excluded"]) == bool(a.get("excluded")) and len(v["eps_normalized"]) + len(v["eps_excluded"]) == 10, k
for gd in GUIDES:                                     # the guide's base year: the same product sales in the release and in the 10-K
    v = next(v for v in VINTAGES if v["fy_label"] == f"FY{gd['prior_fy'] % 100:02d}")
    if "prior_product_sales_m" in gd:
        assert v["product_sales_m"] == gd["prior_product_sales_m"]
    else:
        assert v["published"] <= gd["published"]
        gd["prior_product_sales_m"] = v["product_sales_m"]

# the 10-Ks public when each new theme went live hold none of its words (FY2009-FY2021 for GENAI, FY2009-FY2022 for GLP1)
OLD10K = {2009: "0001193125-10-044753", 2010: "0001193125-11-050041", 2011: "0001193125-12-075335", 2012: "0000882095-13-000015",
          2013: "0000882095-14-000013", 2014: "0000882095-15-000008", 2015: "0000882095-16-000039", 2016: "0000882095-17-000006",
          2017: "0000882095-18-000008", 2018: "0000882095-19-000006", 2019: "0000882095-20-000006", 2020: "0000882095-21-000008"}
for fy in range(2009, 2023):
    low = text(P10K[fy] if fy in P10K else path("tenk", OLD10K[fy], "10-K__*.rows.txt")).lower()
    assert not [w for w in (("artificial intelligence", "generative ai", "chatbot") if fy < 2022 else ()) + ("semaglutide", "glp-1") if w in low], fy
READINGS = {**BASE["theme_readings"],
            "GENAI": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2021 contains the words 'artificial intelligence'",
            "GLP1": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2022 contains 'GLP-1' or 'semaglutide'"}

# ══════════════════════════════════════════════════════════════════
# 4. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2022_2026"] = (
    "Gilead Sciences, Inc. 2022-2026, appended by retro/generators/gild/gen_gild_2022.py (retro/README.md, 'GILD 2022-2026'). Vintages: the FY2021-FY2025 "
    "10-Ks. FY2024 (acquired research and a research impairment) fails the one-off test and is excluded with its own days, and so are the three EPS ranges "
    "of 2024 that hold those charges; the ranges of May to October 2026 have a loss at their midpoint. Liver disease is one line from Q1 2024.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["dividends"] = BASE["dividends"] + DIVIDENDS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "_doc_2022_2026", "ticker", "sources", "history_vintages", "prints",
         "guides", "dividends", "events", "company_names", "splits", "theme_readings", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k in ("sources", "theme_readings"):
        assert all(FACTS[k][s] == v for s, v in BASE0[k].items()), k
    else:
        assert FACTS[k] == BASE0[k], k
assert all(s["published"] <= CUTOFF for s in FACTS["sources"].values())
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("GILD.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, {len(FACTS['sources'])} sources")
for fy, t in TEST.items():
    print(fy, {k: t[k] for k in ("net_income_m", "charges_m", "benefits_m", "net_m", "eps_ratio", "distorted")})
print("guides:", [(g["doc"][:7], g["one_offs_per_share"], round(sum(g["eps_guide"]) / 2, 3)) for g in GUIDES])
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_gild_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
