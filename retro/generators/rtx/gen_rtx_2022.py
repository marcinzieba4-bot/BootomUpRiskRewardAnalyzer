#!/usr/bin/env python3
"""
Extend retro/facts/RTX.json with 2022-2026 (retro/README.md, "RTX 2022-2026"). It runs gen_rtx_2018.py first (which runs the three older
generators), appends the filings accepted from 2022-01-25 to 2026-10-20, and asserts that each earlier fact is unchanged.

    the downloads of gen_rtx_2018.py, then
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2022-01-01 --to 2026-12-24 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/rtx/gen_rtx_2022.py DIR     # -> retro/facts/RTX.json, DIR/checklist.json, DIR/adjusted_margins_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run an older gen_rtx*.py by itself any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- EPS stays as reported, continuing operations. Every guide of the range is on the company's adjusted EPS, which also leaves out acquisition
  accounting adjustments, so each is text ('adj_only') and the last full year's reported EPS stands as the current year's;
- the one-off test runs on each Q4 release with acquisition accounting read as recurring. 2023, with the powder-metal charge at Pratt & Whitney,
  is 0.56 of its EPS without the items: above one half, so it stays in;
- the company's name changes on 2023-07-17 (a 'company_names' record);
- the 8-K of 2023-07-25 recasts the segments into three (a vintage: its groups and segment margin; the 8-K of 2023-06-20 is the source of the
  year before). The Q3 2023 release is the first print on them, and it moves state income taxes on U.S. government contracts to income tax;
- the 2023 sales guide comes reported and adjusted from 2023-09-11: the reported one is used. From July 2024 the sales ranges are 'adjusted',
  without items that do not recur: the only figure, used as published.

Extending: write the next range's generator the same way, on top of this one.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_rtx_2018.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")'
assert _src.count("\n" + _out) == 1
P2 = {"__file__": os.path.join(HERE, "gen_rtx_2018.py"), "__name__": "gen_rtx_2018"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace("\n" + _out, '\nOUT = os.path.join(DIR, "RTX_2008_2021.json")'), "gen_rtx_2018.py", "exec"), P2)
sys.argv = ARGS
old = json.loads(json.dumps(P2["facts"]))
G = P2["G"]
OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX"))
load, need, row, num, norm, pub, pct, mg, r4 = (G[k] for k in ("load", "need", "row", "num", "norm", "pub", "pct", "mg", "r4"))
MON, NEXT, QEND = (G[k] for k in ("MON", "NEXT", "QEND"))
CONT, WO, REC, recast_off, AERO, OUT_WO, OUT20, V106, CRYP, RIS, RMD, PW = (P2[k] for k in (
    "CONT", "WO", "REC", "recast_off", "AERO", "OUT_WO", "OUT20", "V106", "CRYP", "RIS", "RMD", "PW"))
dt, ET = G["dt"], G["ET"]
RTC, NEWCO = "Raytheon Technologies Corporation", "RTX Corporation"

U = "0000101829-"
QTR = [("Q4 2021", "UT112", "22-000002"), ("Q1 2022", "UT114", "22-000014"), ("Q2 2022", "UT116", "22-000038"), ("Q3 2022", "UT118", "22-000053"), ("Q4 2022", "UT119", "23-000005"),
       ("Q1 2023", "UT121", "23-000013"), ("Q2 2023", "UT125", "23-000030"), ("Q3 2023", "UT128", "23-000034"), ("Q4 2023", "UT129", "24-000005"), ("Q1 2024", "UT131", "24-000011"),
       ("Q2 2024", "UT132", "24-000026"), ("Q3 2024", "UT134", "24-000036"), ("Q4 2024", "UT135", "25-000002"), ("Q1 2025", "UT137", "25-000014"), ("Q2 2025", "UT138", "25-000030"),
       ("Q3 2025", "UT140", "25-000040"), ("Q4 2025", "UT141", "26-000003"), ("Q1 2026", "UT143", "26-000009"), ("Q2 2026", "UT144", "26-000025"), ("Q3 2026", "UT146", "26-000030")]
PRINTS = [(q, s) for q, s, _ in QTR]
NEW = {}
for q, s, a in QTR:
    y = int(q[-4:])
    NEW[s] = (U + a, "eightk", "EX-99.1" if s == "UT125" else "EX-99", (f"Q4 and full-year {y}" if q[1] == "4" else q) + " results (8-K exhibit 99" + (".1)" if s == "UT125" else ")"),
              f"the {q} print, the {y} figures and the {y + 1} guide" if q[1] == "4" else f"the {q} print and the {y} guide")
NEW.update({
    "UT113": (U + "22-000005", "tenk", "10-K", "FY2021 Form 10-K", "the FY2021 history vintage; the business and risk-factor sentences"),
    "UT115": (U + "22-000018", "tenq", "10-Q", "Q1 2022 Form 10-Q", "the $0.55 quarterly dividend"),
    "UT117": (U + "22-000043", "eightk", "EX-99", "2022 outlook of September 13, 2022 (8-K exhibit 99)", "the 2022 guide, reaffirmed"),
    "UT120": (U + "23-000009", "tenk", "10-K", "FY2022 Form 10-K", "the FY2022 history vintage; the business and risk-factor sentences"),
    "UT122": (U + "23-000015", "tenq", "10-Q", "Q1 2023 Form 10-Q", "the $0.59 quarterly dividend"),
    "UT123": (U + "23-000019", "eightk", "EX-99.1", "investor day of June 19, 2023 (8-K exhibit 99.1)", "the 2023 guide, reaffirmed"),
    "UT123S": (U + "23-000019", "eightk", "EX-99.2", "2021 and 2022 segment results on the structure planned from July 1, 2023 (8-K exhibit 99.2)", "2021 segment sales on that structure"),
    "UT124": ("0001193125-23-187728", "eightk", "8-K", "change of name (8-K, item 5.03)", "the name RTX Corporation from July 17, 2023"),
    "UT126": (U + "23-000030", "eightk", "EX-99.2", "quarterly segment results recast into three segments (8-K exhibit 99.2)", "2022 segment sales and operating profit on the structure of July 1, 2023"),
    "UT127": ("0000898822-23-000025", "eightk", "EX-99.1", "update on the Pratt & Whitney GTF fleet (8-K exhibit 99.1)", "the 2023 guide with the powder-metal charge"),
    "UT130": (U + "24-000008", "tenk", "10-K", "FY2023 Form 10-K", "the FY2023 history vintage; the business and risk-factor sentences"),
    "UT133": (U + "24-000027", "tenq", "10-Q", "Q2 2024 Form 10-Q", "the $0.63 quarterly dividend"),
    "UT136": (U + "25-000005", "tenk", "10-K", "FY2024 Form 10-K", "the FY2024 history vintage; the business and risk-factor sentences"),
    "UT139": (U + "25-000032", "tenq", "10-Q", "Q2 2025 Form 10-Q", "the $0.68 quarterly dividend"),
    "UT142": (U + "26-000006", "tenk", "10-K", "FY2025 Form 10-K", "the FY2025 history vintage; the business and risk-factor sentences"),
    "UT145": (U + "26-000027", "tenq", "10-Q", "Q2 2026 Form 10-Q", "the $0.73 quarterly dividend"),
})
NEW = dict(sorted(NEW.items(), key=lambda x: (int(re.sub(r"\D", "", x[0])), x[0])))
assert not set(NEW) & set(SRC)
SRC.update(NEW)
late = []
for sid, (acc, folder, typ, title, supports) in NEW.items():
    r = G["ACC"][acc]
    assert not re.search(r"T0[45]:00:00", r[1]), (sid, "no acceptance time")
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
        late.append(sid)
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert "2022-01-25" <= day <= "2026-12-18", (sid, day)
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{RTC if day < '2023-07-17' else NEWCO}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/101829/{acc.replace('-', '')}/{r[4]}", "supports": supports}
assert late == ["UT113", "UT115", "UT117", "UT120", "UT122", "UT130", "UT133", "UT136", "UT139", "UT142", "UT145"], late
assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW)

# ── one-off tests, each year on its own Q4 release. The company's adjusted figure also leaves out acquisition accounting adjustments (amortization of
#    acquired intangibles), which recur: they stay in. From 2024 the release gives each part per share; before, the part is taxed at the rate of the
#    release's own line on the tax effect of all the items ──
one_off = copy.deepcopy(V106["one_off_test"])
RATIO = {}
for y, sid in ((2021, "UT112"), (2022, "UT119"), (2023, "UT129")):
    at = r"^Adjusted Income from Continuing Operations, Earnings Per Share"
    v = lambda lab: row(sid, lab, 4, at)[2]
    i = next(i for i, l in enumerate(ROWS[load(sid)]) if re.search(at, norm(l)))
    j = next(k for k in range(i, i + 60) if ROWS[sid][k].startswith("Tax effect of restructuring"))
    k0 = next(k for k in range(i, j) if ROWS[sid][k].startswith("Total Restructuring |"))
    pre = 0.0                                         # every pre-tax item above the line on their tax effect
    for l in ROWS[sid][k0:j]:
        if "|" in l:
            pre += [num(c) for c in l.split("|")[1:]][2]
            need(sid, l)
    tax, aaa, tot = v("Tax effect of restructuring and (?:net )?significant.*? items above"), v("Total Acquisition accounting adjustments"), v("Less: Impact on net income(?: \\(loss\\))? attributable to common shareowners")
    ni = v(r"Income (?:\(loss\) )?from continuing operations attributable to common shareowners")
    rate = tax / -pre
    one = -(tot - aaa * (1 - rate))                   # the items that do not recur, after tax
    e = v("Diluted Earnings(?: \\(Loss\\))? Per Share")
    RATIO[y] = round(ni / (ni + one), 3)
    assert RATIO[y] > 0.5 and one < ni, (y, RATIO[y], one)
    one_off[str(y)] = {"source": sid, "items_m": round(one), "eps": e, "ratio": RATIO[y],
                       "note": f"the Q4 {y} release's items come to ${-tot:,.0f}M after tax. Of these, acquisition accounting adjustments (${-aaa:,.0f}M before tax, amortization of acquired intangibles among them) recur and stay in; taxed at the "
                               f"{rate * 100:.1f}% the release gives for the items together, they leave ${one:,.0f}M of others against ${ni:,.0f}M of income: ${e:.2f} is {RATIO[y]:.2f} of the EPS without those, not a distorted year; "
                               "no filing to date prints an EPS without them alone, so none is derived"}
for y, sid, q, amt in ((2024, "UT135", "GAAP EPS was $3.55 and included $1.20 of acquisition accounting adjustments and $0.98 of restructuring and other net significant and/or non-recurring charges", 0.98),
                       (2025, "UT141", "GAAP EPS of $4.96, including $1.15 of acquisition accounting adjustments, $0.14 of restructuring, and $0.04 of other net significant and/or non-recurring items", 0.18)):
    need(sid, q)
    e = row(sid, "Diluted Earnings Per Share", 4)[2]
    RATIO[y] = round(e / (e + amt), 3)
    assert RATIO[y] > 0.5
    one_off[str(y)] = {"source": sid, "eps_effect": -amt, "eps": e, "ratio": RATIO[y],
                       "note": f"'{q}': acquisition accounting recurs and stays in; ${e:.2f} is {RATIO[y]:.2f} of the EPS without the others, not a distorted year; no filing to date prints an EPS without them alone, so none is derived"}
print("one-off ratios:", RATIO, {y: one_off[str(y)].get("items_m") for y in RATIO})

# ── prints ──
prints, by = copy.deepcopy(old["prints"]), {p["quarter"]: p for p in old["prints"]}
ST, SG = r"^(?:Condensed )?Consolidated Statement of Operations$", r"^Segment Net Sales and Operating Profit(?: \(Loss\))?$"
PT_L = r"Income (?:\(loss\) )?(?:from continuing operations )?before income taxes"
COLL = r"Collins Aerospace(?: Systems)?"
ORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
ADJM, DIFF = {}, []
nine = P2["nine"]                                     # nine months of 2021, from the Q3 2021 release
eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
for qn, sid in PRINTS:
    q, fy, n = int(qn[1]), int(qn[-4:]), 2 if qn[1] == "1" else 4
    rows = {}
    load(sid)
    T_ = TXT[sid]

    def g(label, after, key=None, ops=False, col=0, name=False):
        a = next(i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l)))
        if ops:
            a = next(i for i in range(a + 1, len(ROWS[sid])) if re.fullmatch(r"Operating Profit(?: \(Loss\))?", norm(ROWS[sid][i])))
        for l in ROWS[sid][a + 1:]:
            m = re.match(rf"(?:{label}) \|", l)
            if m:
                v = [num(c) for c in l[m.end():].split("|")]
                lab = norm(m[0]).rstrip(" |")
                if key != "":
                    rows[(key + lab if name else key) if key else lab.lower()] = need(sid, l)
                if len(v) == 2 * n:
                    v = v[col::2]
                assert len(v) == n, (sid, l)
                return (lab, v) if name else v
        raise SystemExit(f"{sid}: no row {label!r} after {after!r}")

    disc = fy < 2024                                  # a release that prints continuing and discontinued operations
    three = (fy, q) >= (2023, 3)                      # Collins Aerospace, Pratt & Whitney, Raytheon
    rev, pti = g("Net [Ss]ales", ST), g(PT_L, ST, "pretax")
    if disc:
        eps = g(r"(?:Income|Loss|Income \(loss\)) from continuing operations", r"(?i)Per Share .*[-–—] ?Diluted:$", "diluted eps, continuing operations")
    else:
        i = next(i for i, l in enumerate(ROWS[sid]) if re.search(ST, norm(l)))
        assert "iscontinued operations" not in "".join(ROWS[sid][i:i + 32]), sid
        eps = g("Diluted", r"(?i)^Earnings (?:\(loss\) )?Per Share attributable to common shareowners.*:$", "diluted eps")
    sh = g("Diluted shares", r"(?i)^weighted average shares outstanding", "diluted shares")
    labs = [COLL, "Pratt & Whitney"] + (["Raytheon"] if three else [re.escape(RIS), re.escape(RMD)])
    seg = dict(g(x, SG, "sales: ", name=True) for x in labs)
    so = dict(g(x, SG, "operating profit: ", ops=True, name=True) for x in labs)
    assert list(seg) == list(so)
    names = list(seg)
    st, sop = g("Total segments", SG, "segment sales"), g("Total segments", SG, "segment operating profit", ops=True)
    assert g("Consolidated", SG)[0] == rev[0]
    for k in range(n):
        assert abs(sum(v[k] for v in seg.values()) - st[k]) <= 1 and abs(sum(v[k] for v in so.values()) - sop[k]) <= 1, (sid, "segments", k)
    as_, ao = g("Total segments", SG, "", col=1), g("Total segments", SG, "", ops=True, col=1)
    ADJM[qn] = {"sales": as_[:2], "profit": ao[:2], "bp": round((mg(ao[0], as_[0]) - mg(ao[1], as_[1])) * 100 + 0.0, 1)}
    p = seg[PW]
    ADJM[qn]["pw_pct"] = pct(*reversed(g("Pratt & Whitney", SG, "", col=1)[:2]))
    cash = row(sid, r"Cash and cash equivalents", 2, r"^(?:Condensed )?Consolidated Balance Sheet$")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "carrier_m": None, "carrier_prior_m": None, "pw_m": p[0], "pw_prior_m": p[1], "segrev_m": st[0], "segrev_prior_m": st[1],
           "sp_m": sop[0], "sp_prior_m": sop[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    segm, ptm = mg(sop[0], st[0]), mg(pti[0], rev[0])
    # the release's own sentences: the first on the quarter's sales, the first on its GAAP EPS after it, and the backlog
    s1 = re.search(rf"(?:Raytheon Technologies|RTX) (?:reported {ORD[q].lower()} quarter sales of|{ORD[q].lower()} quarter reported and adjusted sales\*? were) .*?\.\*?(?= (?:GAAP|On an adjusted|Adjusted))", T_)
    s2 = re.compile(r"GAAP EPS (?:from continuing operations )?(?:of|was) .*?\.(?= [A-Z])").search(T_, s1.end())
    org, item = norm(s1[0]).rstrip("*"), s2[0]
    if qn == "Q1 2024":                               # a page break with footnotes cuts the sentence: its first part
        item = re.match(r"GAAP EPS of \$1\.28 was up 32 percent versus the prior year", item)[0]
    b = re.search(r"Backlog at the end of the \w+ quarter was \$[^.]*\.", T_) or re.search(r"Company backlog of \$\d+ billion[;,] including \$\d+ billion of commercial and \$\d+ billion of defense", T_)
    order = b[0]
    for t in (item, org, order):
        need(sid, t)
        assert len(t) < 420, (sid, t)
    up = re.search(r"(up|down) (\d+) percent over the prior year", org) if "reported and adjusted" in org or "djusted" not in org else None
    stated = (1 if up[1] == "up" else -1) * int(up[2]) if up else None
    sg = {nm: pct(v[1], v[0]) for nm, v in seg.items()}
    d = dt.date.fromisoformat(pub(sid))
    ptl = "income from continuing operations before income taxes" if disc else "income before income taxes"
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "carrier_pct": None, "pw_pct": pct(p[1], p[0]),
         "segm": segm, "segm_bp": round((segm - mg(sop[1], st[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
         "sales_note": f"net sales ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{org.rstrip('.')}')" + (f"; {CONT}" if disc else ""),
         "seg_note": ", ".join(f"{nm} {sg[nm]:+.1f}%" for nm in names if nm != PW) + ("; three segments from July 1, 2023, the year-ago quarter recast by the release" if (fy, q) in ((2023, 3), (2023, 4)) else ""),
         "margin_note": f"segment operating profit {usd(sop[0])} vs {usd(sop[1])}, {ptl} {usd(pti[0])} vs {usd(pti[1])}",
         "eps_note": f"diluted{', continuing operations,' if disc else ''} {eps_t(eps[0])} vs {eps_t(eps[1])} as reported ('{item.rstrip('.,')}')", "orders_note": f"'{order.rstrip('.,')}'",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3], "carrier_name": "Carrier",
         "carrier_gone": "distributed to the shareowners on 2020-04-03, so no longer reported here"}
    assert stated is None or abs(P["sales_pct"] - stated) <= 0.6, (sid, stated, P["sales_pct"])
    ago = by[f"Q{q} {fy - 1}"]
    for k in ("rev_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q"):
        x = raw[k + "_prior" if k == "eps_q" else k[:-2] + "_prior_m"]
        if ago["raw"][k] != x:
            DIFF.append((qn, k, ago["raw"][k], x))
    if q == 3:
        nine = (rev[2], sop[2], pti[2])
    if q == 4:
        tx = row(sid, r"Income tax expense", 4, "^" + PT_L)
        gap = (nine[0] + rev[0] - rev[2], nine[1] + sop[0] - sop[2], nine[2] + pti[0] - pti[2])
        assert max(map(abs, gap)) <= 1, (qn, gap)
        L = f"FY{fy % 100:02d}"
        assert one_off[str(fy)]["eps"] == eps[2]
        P["fy_actual"] = {"fy": fy, "fy_label": L, "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "op_margin": mg(sop[2], st[2]), "op_margin_note": f"{L} segment operating profit ${sop[2]:,.0f}M / segment sales ${st[2]:,.0f}M, as reported ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{L} {ptl} {usd(pti[2])} / net sales ${rev[2]:,.0f}M, as reported ({qn} release)",
                          "tax_rate": r4(tx[2] / pti[2]), "tax_note": f"{L} income taxes ${tx[2]:,.0f}M / {ptl} {usd(pti[2])}", "sales_growth": pct(rev[3], rev[2]),
                          "groups": [[nm, round(seg[nm][2] / 1000, 3), pct(seg[nm][3], seg[nm][2])] for nm in names], "groups_basis": f"{L} segment sales ({qn} release)",
                          "normalization_note": f"{L} ${eps[2]:.2f} as reported ({RATIO[fy]:.2f} of the EPS without the items that do not recur, not a distorted year), from the {qn} release, until the 10-K"}
        P["_prior"] = (eps[3], round(rev[3] / 1000, 4))
    by[qn] = P
    prints.append(P)
for x in DIFF:
    print("  the year-ago quarter differs from its own release:", x)
KNOWN = {(q_, k) for q_ in ("Q3 2023", "Q4 2023", "Q1 2024", "Q2 2024") for k in ("segrev_m", "sp_m", "pti_m")} | {("Q4 2021", "segrev_m"), ("Q4 2021", "sp_m")}      # three segments and the state income taxes; two segments redrawn on 2021-01-01
assert {x[:2] for x in DIFF} <= KNOWN, sorted({x[:2] for x in DIFF} - KNOWN)

# ── vintages: a 10-K gives three years; an earlier year stands as the latest filing that reported it has it ──
TK = {"UT113": 2021, "UT120": 2022, "UT130": 2023, "UT136": 2024, "UT142": 2025}
ELEC = r"(?i)electric vehicle|electrification|hybrid[- ]electric|\bEVs\b"
AIW = r"(?i)artificial intelligence|machine learning|generative"
AI_Q = {"UT120": "industry-leading machine learning based predictive analytics",
        "UT130": "we are investing in the integration of artificial intelligence technologies into our processes and business operations",
        "UT136": "we continue to invest in the integration of artificial intelligence technologies into our processes and business operations",
        "UT142": "we continue to invest in the integration of artificial intelligence technologies into our processes and business operations"}
EL_Q = {"UT130": "The Hybrid Electric Flight Demonstrator program, targeting a 30% fuel efficiency improvement and CO2 emissions reduction compared to existing advanced regional turboprops",
        "UT136": "Pratt & Whitney Canada continues to progress testing of the propulsion system for the RTX Hybrid Electric Flight Demonstrator program",
        "UT142": "Pratt & Whitney Canada will lead the development of a hybrid-electric PW127XT-derivative engine"}


def themes(sid, doc):
    t = TXT[load(sid)]
    assert not re.search(r"(?i)e-commerce|ecommerce|streaming|cable television|pay-?tv", t), (doc, "names retail or television themes")
    assert not re.search(CRYP, t) and not re.search(r"(?i)GLP-?1|obesity|weight[- ]loss|semaglutide", t), (doc, "names crypto or obesity drugs")
    assert bool(re.search(ELEC, t)) == (sid in EL_Q) and bool(re.search(AIW, t)) == (sid in AI_Q), (doc, "electric or AI words")
    clim = need(sid, re.search(r"Changes in (?:environmental and )?climate[- ][^.]*greenhouse gas emissions[^.]*\.", t)[0])
    return {"ECOMMERCE": f"the {doc} does not mention e-commerce", "STREAMING": f"the {doc} does not mention streaming",
            "ENERGY_TRANSITION": f"the company holds no oil, gas or coal reserves, and of climate rules the {doc} says '{clim.rstrip('.')}'",
            "EV": "the company makes no road vehicles or parts for them, and the " + (f"{doc} names electric power for aircraft only, '{need(sid, EL_Q[sid])}'" if sid in EL_Q else f"{doc} does not mention electric vehicles"),
            "CRYPTO": f"the {doc} does not mention cryptocurrencies or blockchain",
            "GENAI": (f"the {doc} names the technology as a tool of the company, '{need(sid, AI_Q[sid])}', and no product or service of the company as one that it replaces" if sid in AI_Q else f"the {doc} does not mention artificial intelligence"),
            "GLP1": f"the {doc} does not mention obesity drugs"}


cur = {"eps": {int(y): (e, V106["eps_detail"][y]["source"]) for y, e in V106["eps_normalized"].items()}, "rev": {int(y): x for y, x in V106["revenue_usd_b"].items()},
       "sh": {int(y): (x, V106["shares_detail"][y]["source"]) for y, x in V106["diluted_shares_m"].items()}}
NEWV, DOC = [], {}
for sid, y in TK.items():
    k, doc = f"FY{y % 100:02d}", f"FY{y} 10-K"
    co = RTC if y < 2023 else NEWCO
    e3 = row(sid, r"Diluted earnings(?: \(loss\))? per share from continuing operations", 3) if y < 2024 else None
    if y >= 2024:                                     # no discontinued operations in the year: the income statement's own line
        i = next(i for i, l in enumerate(ROWS[load(sid)]) if re.search(r"(?i)^consolidated statement of operations$", norm(l)))
        l = next(l for l in ROWS[sid][i:i + 60] if re.match(r"(?:Diluted|Income from continuing operations attributable to common shareowners) \|", l) and re.search(r"\| \d\.\d\d \|", l) and num(l.split("|")[1]) == one_off[str(y)]["eps"])
        e3 = [num(x) for x in need(sid, l).split("|")[1:4]]
    R3 = row(sid, "Total [Nn]et [Ss]ales", 3, r"(?i)^consolidated statement of operations$")
    S3 = row(sid, "Diluted shares", 3, r"(?i)^consolidated statement of operations$")
    for i in range(3):
        yy = y - i
        assert yy == y or (cur["rev"][yy] == r4(R3[i] / 1000) and cur["sh"][yy][0] == S3[i]), (sid, yy, "restated")
        cur["rev"][yy], cur["sh"][yy] = r4(R3[i] / 1000), (S3[i], sid)
        if yy == 2020:
            assert e3[i] == -2.29
            continue
        assert yy == y or cur["eps"][yy][0] == e3[i], (sid, yy, e3[i], cur["eps"][yy])
        cur["eps"][yy] = (e3[i], sid)
    ys = range(y - 9, y + 1)
    E = {str(x): cur["eps"][x][0] for x in sorted(cur["eps"]) if x in ys}
    H = {str(x): cur["sh"][x][0] for x in sorted(cur["sh"]) if x in ys}
    i = next(i for i, l in enumerate(ROWS[sid]) if l.startswith("Total segment |") and len(l.split("|")) == 4)
    j = next(m for m in range(i + 1, i + 14) if ROWS[sid][m].startswith("Total segment |"))
    lines = lambda b: {re.sub(r" \(\d\)$", "", norm(l.split("|")[0])): [num(x) for x in need(sid, l).split("|")[1:4]] for l in ROWS[sid][b:b + 1] + [x for x in ROWS[sid][b - 4:b] if re.match(r"(?:Collins|Pratt|Raytheon)[^|]*\|", x)]}
    s, o = lines(i), lines(j)
    names = [x for x in s if x != "Total segment"]
    assert list(s) == list(o) and all(abs(sum(d_[x][m] for x in names) - d_["Total segment"][m]) <= 1 for d_ in (s, o) for m in range(3)), (sid, "segments do not add")
    pt, tx = row(sid, PT_L, 3, r"(?i)^consolidated statement of operations$")[0], row(sid, "Income tax expense", 3, r"(?i)^consolidated statement of operations$")[0]
    cf = row(sid, "Net cash flows provided by operating activities(?: from continuing operations)?", 3)[0]
    cx, rp = abs(row(sid, r"Capital expenditures(?= \| \()", 3)[0]), abs(row(sid, "Repurchase of [Cc]ommon [Ss]tock", 3)[0])
    assert 2000 < cx < 3000, (sid, cx)
    biz = need(sid, re.search(rf"{co} is an aerospace and defense company that provides [^.]*\.", TXT[sid])[0])
    cyc = need(sid, re.search(r"the performance of those businesses is directly tied to (?:the )?economic conditions in the commercial aerospace industry, which is cyclical in nature", TXT[sid])[0])
    dq = need(sid, re.search(r"declared a dividend of \$0\.\d+ per share payable [^.;]*", TXT[sid])[0].strip())
    dr = float(re.search(r"\$(0\.\d+)", dq)[1])
    cl = re.findall(r"(?i)[^.]*\bcloud\b[^.]*\.", TXT[sid])
    assert len(cl) == 1
    atk = need(sid, re.search(r"(?:attacks on the IT infrastructure of|may have an impact on) our customers, suppliers, [^.]*? in the cloud", cl[0])[0])
    outw = {**{yy: t for yy, t in OUT_WO.items() if int(yy) in ys}, "2020": OUT20}
    N = ("diluted EPS from continuing operations, without Carrier and Otis, as reported: " + ", ".join(f"{yy} ${e:.2f}" for yy, e in E.items())
         + "".join(f"; FY{yy % 100:02d} (${REC[yy]['eps']:.2f}) is left out, distorted on this basis: {recast_off[yy]['note']}" for yy in (2015, 2018) if yy in ys)
         + (". The company's adjusted EPS of 2014-2019 is on the accounts with Carrier and Otis" if y < 2025 else "")
         + f"; FY20 excluded: {OUT20}. The year and its days leave the EPS history and the P/E window; its sales and shares stay"
         + (f"; FY23 stays in: {one_off['2023']['note']}" if y >= 2023 else ""))
    V = {"published": pub(sid), "doc": doc, "sources": [sid] + list(dict.fromkeys([cur["eps"][int(x)][1] for x in E if cur["eps"][int(x)][1] != sid] + [cur["sh"][int(x)][1] for x in H if cur["sh"][int(x)][1] != sid])),
         "company": co, "exchange": "NYSE", "symbol": "RTX", "business_line": AERO, "fy_label": k, "fiscal_year_ends": {str(x): f"{x}-12-31" for x in ys if x >= 2015}, "eps_normalized": E, "basis": WO,
         "revenue_usd_b": {str(x): cur["rev"][x] for x in sorted(cur["rev"]) if x in ys}, "diluted_shares_m": H,
         "eps_detail": {x: {"printed": e, "source": cur["eps"][int(x)][1], "divided_by": 1} for x, e in E.items()}, "shares_detail": {x: {"printed_m": m, "source": cur["sh"][int(x)][1], "times": 1} for x, m in H.items()},
         "eps_excluded": outw, "shares_note": "average diluted shares, millions", "normalization": N, "one_off_test": {yy: x for yy, x in one_off.items() if not yy.isdigit() or int(yy) <= y}, "pe_window_start": f"{y - 9}-01-01",
         "prev_fy_op_margin": mg(o["Total segment"][0], s["Total segment"][0]), "prev_fy_op_margin_note": f"{k} segment operating profit ${o['Total segment'][0]:,.0f}M / segment sales ${s['Total segment'][0]:,.0f}M, as reported ({doc})",
         "check_pretax_margin": mg(pt, R3[0]), "check_pretax_note": f"{k} income {'from continuing operations ' if y < 2025 else ''}before income taxes ${pt:,.0f}M / net sales ${R3[0]:,.0f}M, as reported ({doc})",
         "tax_rate": r4(tx / pt), "tax_note": f"{k} income taxes ${tx:,.0f}M / income {'from continuing operations ' if y < 2025 else ''}before income taxes ${pt:,.0f}M ({doc})",
         "prev_fy_sales_growth": pct(R3[1], R3[0]), "dividend_annual": round(dr * 4, 4), "dividend_note": f"${dr:.2f} a quarter: '{dq}' ({doc})",
         "fcf_label": k, "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"cash flow from {'continuing ' if y < 2025 else ''}operations ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({doc})",
         "cash_return_text": f"share repurchase ${rp:,.0f}M in {y}", "groups": [[x, round(s[x][0] / 1000, 3), pct(s[x][1], s[x][0])] for x in names], "groups_basis": f"{k} segment sales ({doc})",
         "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "An aerospace and defense company", "why": f"'{biz}' '{cyc}' (the {doc}'s own word, so CYCLICAL; the kind changes the class label only)",
         "revenue_note": "net sales, USD bn, without Carrier and Otis; Raytheon Company is in from April 3, 2020, so in nine months of 2020" + ("; 2023 after a $5.4 billion charge for the Pratt & Whitney powder-metal matter" if y >= 2023 else ""),
         "cloud_reading": f"the {doc} names the cloud only as a place of cyber attacks, '{atk}'", "theme_readings": themes(sid, doc)}
    NEWV.append(V)
    DOC[y] = V

# the 8-K of 2023-07-25: 2022 in three segments, four quarters that add to the year the 8-K of 2023-06-20 gives, whose 2021 is the year before
X = lambda lab, after: row("UT126", lab, 6, after)
SA, OA, D22 = r"^Net Sales - as Recasted$", r"^Operating Profit - as Recasted$", DOC[2022]
g22 = {}
for nm, c in (("Collins Aerospace", 0), (PW, 1), ("Raytheon", 2)):
    y22, y21 = (row("UT123S", "Net Sales - As Recasted", 5, rf"^FY {y_}$") for y_ in (2022, 2021))      # a dash is a zero: Collins, P&W, RIS, RMD, Raytheon
    c = {0: 0, 1: 1, 2: 4}[c]
    v = sum(X(re.escape(nm), SA)[2:])
    assert v == y22[c], (nm, v, y22)
    g22[nm] = [round(v / 1000, 3), pct(y21[c], v)]
s22, o22 = sum(X("Total segments", SA)[2:]), sum(X("Total segments", OA)[2:])
assert row("UT123S", "Operating Profit - As Recasted", 6, r"^FY 2022$")[5] == o22 and row("UT123S", "Net Sales - As Recasted", 6, r"^FY 2022$")[5] == s22
Q59 = need("UT122", re.search(r"declared a dividend of \$0\.59 per share payable [^.;]*", TXT[load("UT122")])[0].strip())
SEGQ = need("UT126", "Effective July 1, 2023, the RTX Corporation (“RTX” or “the Company”) streamlined the structure of its core businesses into three principal business segments: Collins Aerospace, Pratt & Whitney, and Raytheon.")
D8 = "8-K of July 25, 2023"
VJ = {**copy.deepcopy(D22), "published": pub("UT126"), "sources": ["UT126", "UT123S"] + D22["sources"] + ["UT122"], "company": NEWCO, "doc": f"FY2022 10-K, its segments as the {D8} recasts them",
      "prev_fy_op_margin": mg(o22, s22), "prev_fy_op_margin_note": f"FY22 segment operating profit ${o22:,.0f}M / segment sales ${s22:,.0f}M, recast into three segments ({D8}: '{SEGQ.rstrip('.')}')",
      "groups": [[nm, *x] for nm, x in g22.items()], "groups_basis": f"FY22 segment sales recast into three segments ({D8})", "dividend_annual": 2.36, "dividend_note": f"$0.59 a quarter: '{Q59}' (Q1 2023 10-Q)"}
NEWV.insert(2, VJ)
VINT = copy.deepcopy(old["history_vintages"]) + NEWV
assert [x["published"] for x in VINT] == sorted(x["published"] for x in VINT)
for p in prints:
    prior = p.pop("_prior", None)
    if not prior:
        continue
    a, y, y0 = p["fy_actual"], str(p["fy"]), str(p["fy"] - 1)
    v = DOC[p["fy"]]
    assert v["eps_normalized"].get(y) == a["eps_normalized"] and v["revenue_usd_b"][y] == a["revenue_usd_b"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], p["quarter"]
    assert v["prev_fy_op_margin"] == a["op_margin"] and v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (p["quarter"], v["groups"], a["groups"])
    h = [x for x in VINT if x["published"] < p["published"]][-1]
    assert (h["eps_normalized"].get(y0, -2.29), h["revenue_usd_b"][y0]) == prior, (p["quarter"], prior)

# ── guides: every EPS range is on the company's adjusted definition, so text; sales in dollars ──
ADJN = "the company's adjusted EPS range is on the definition that also leaves out acquisition accounting adjustments, so it is text and no EPS figure"
ADJS = ADJN + "; the sales range is the company's adjusted sales, without items that do not recur"
GUIDES = [
    ("UT112", 2022, "Q4 2021 release", [68.5, 69.5], [4.60, 4.80], "Sales of $68.5 - $69.5 billion", ["Adjusted EPS of $4.60 - $4.80"], ADJN),
    ("UT114", 2022, "Q1 2022 release", [67.75, 68.75], [4.60, 4.80], "Sales of $67.75 - $68.75 billion, down from $68.5 - $69.5 billion. Driven by global sanctions on Russia.", ["Confirms adjusted EPS of $4.60 - $4.80"], ADJN),
    ("UT116", 2022, "Q2 2022 release", [67.75, 68.75], [4.60, 4.80], "Confirms sales of $67.75 - $68.75 billion", ["Confirms adjusted EPS to $4.60 - $4.80"], ADJN),
    ("UT117", 2022, "8-K of September 13, 2022", [67.75, 68.75], [4.60, 4.80], "The company reaffirms its full year outlook for sales of $67.75 - $68.75 billion, adjusted earnings per share of $4.60 - $4.80", [], ADJN),
    ("UT118", 2022, "Q3 2022 release", [67.0, 67.3], [4.70, 4.80], "Sales of $67.0 - $67.3 billion, down from $67.75 - $68.75 billion", ["Adjusted EPS of $4.70 - $4.80, up from $4.60 - $4.80"], ADJN),
    ("UT119", 2023, "Q4 2022 release", [72.0, 73.0], [4.90, 5.05], "Sales of $72.0 - $73.0 billion", ["Adjusted EPS of $4.90 - $5.05"], ADJN),
    ("UT121", 2023, "Q1 2023 release", [72.0, 73.0], [4.90, 5.05], "Sales of $72.0 - $73.0 billion", ["Reaffirms outlook for full year 2023", "Adjusted EPS of $4.90 - $5.05"], ADJN),
    ("UT123", 2023, "8-K of June 20, 2023", [72.0, 73.0], [4.90, 5.05], "Sales of $72.0 to $73.0 billion", ["Adjusted EPS* of $4.90 to $5.05"], ADJN),
    ("UT125", 2023, "Q2 2023 release", [73.0, 74.0], [4.95, 5.05], "Sales of $73.0 - $74.0 billion, up from $72.0 - $73.0 billion", ["Adjusted EPS* of $4.95 - $5.05, up from $4.90 - $5.05"], ADJN),
    ("UT127", 2023, "8-K of September 11, 2023", [67.5, 68.5], [4.95, 5.05], None, [], ADJN + "; the sales range is as reported, after the powder-metal charge, and the release also gives adjusted sales of $73.0-74.0 billion without it"),
    ("UT128", 2023, "Q3 2023 release", [68.5, 68.5], [4.98, 5.02], "Reported sales of approximately $68.5 billion, up from $67.5 - $68.5 billion", ["Adjusted sales* of approximately $74.0 billion, up from $73.0 - $74.0 billion", "Adjusted EPS* of $4.98 - $5.02 from $4.95 - $5.05"],
     ADJN + "; the sales figure is as reported, after the powder-metal charge, and the release also gives adjusted sales of about $74.0 billion without it"),
    ("UT129", 2024, "Q4 2023 release", [78.0, 79.0], [5.25, 5.40], "Sales of $78.0 - $79.0 billion", ["Adjusted EPS* of $5.25 - $5.40"], ADJN + "; the growth is on 2023's sales as reported, after the powder-metal charge ($74.3 billion without it)"),
    ("UT131", 2024, "Q1 2024 release", [78.0, 79.0], [5.25, 5.40], "Sales of $78.0 - $79.0 billion", ["Reaffirms outlook for full year 2024", "Adjusted EPS* of $5.25 - $5.40"], ADJN + "; the growth is on 2023's sales as reported, after the powder-metal charge ($74.3 billion without it)"),
    ("UT132", 2024, "Q2 2024 release", [78.75, 79.5], [5.35, 5.45], "Adjusted sales* of $78.75 - $79.5 billion, up from $78.0 - $79.0 billion", ["Adjusted EPS* of $5.35 - $5.45, up from $5.25 - $5.40"], ADJS + "; the growth is on 2023's sales as reported, after the powder-metal charge ($74.3 billion without it)"),
    ("UT134", 2024, "Q3 2024 release", [79.25, 79.75], [5.50, 5.58], "Adjusted sales* of $79.25 - $79.75 billion, up from $78.75 - $79.5 billion", ["Adjusted EPS* of $5.50 - $5.58, up from $5.35 - $5.45"], ADJS + "; the growth is on 2023's sales as reported, after the powder-metal charge ($74.3 billion without it)"),
    ("UT135", 2025, "Q4 2024 release", [83.0, 84.0], [6.00, 6.15], "Adjusted sales* of $83.0 - $84.0 billion, including 4 to 6 percent organic growth*", ["Adjusted EPS* of $6.00 - $6.15"], ADJS),
    ("UT137", 2025, "Q1 2025 release", [83.0, 84.0], [6.00, 6.15], "Adjusted sales* of $83.0 - $84.0 billion, including 4 to 6 percent organic growth*", ["Adjusted EPS* of $6.00 - $6.15", "Outlook does not incorporate the impact of the recently enacted incremental U.S. and non-U.S. tariffs"],
     ADJS + "; tariffs enacted that spring are outside the figures"),
    ("UT138", 2025, "Q2 2025 release", [84.75, 85.5], [5.80, 5.95], "Adjusted sales* of $84.75 - $85.5 billion, up from $83.0 - $84.0 billion", ["Adjusted EPS* of $5.80 - $5.95, down from $6.00 - $6.15"], ADJS),
    ("UT140", 2025, "Q3 2025 release", [86.5, 87.0], [6.10, 6.20], "Adjusted sales* of $86.5 - $87.0 billion, up from $84.75 - $85.5 billion", ["Adjusted EPS* of $6.10 - $6.20, up from $5.80 - $5.95"], ADJS),
    ("UT141", 2026, "Q4 2025 release", [92.0, 93.0], [6.60, 6.80], "Adjusted sales* of $92.0 to $93.0 billion", ["Adjusted EPS* of $6.60 - $6.80"], ADJS),
    ("UT143", 2026, "Q1 2026 release", [92.5, 93.5], [6.70, 6.90], "Adjusted sales* of $92.5 - $93.5 billion, up from $92.0 - $93.0 billion", ["Adjusted EPS* of $6.70 - $6.90, up from $6.60 - $6.80"], ADJS),
    ("UT144", 2026, "Q2 2026 release", [95.0, 96.0], [7.10, 7.25], "Adjusted sales* of $95.0 - $96.0 billion, up from $92.5 - $93.5 billion", ["Adjusted EPS* of $7.10 - $7.25, up from $6.70 - $6.90"], ADJS),
    ("UT146", 2026, "Q3 2026 release", [97.0, 97.5], [7.65, 7.75], "Adjusted sales* of $97.0 - $97.5 billion, up from $95.0 - $96.0 billion", ["Adjusted EPS* of $7.65 - $7.75, up from $7.10 - $7.25"], ADJS),
]
guides = copy.deepcopy(old["guides"])
for sid, fy, doc, rev_, adj, quote, more, note in GUIDES:
    load(sid)
    if sid == "UT127":                                # a bulleted table: marks and footnote numbers inside the cells
        quote = need(sid, re.search(r"Reported sales2? of \$67\.5 - \$68\.5 billion", TXT[sid])[0])
        more = [need(sid, re.search(r"Confirms adjusted sales[\d,]* of \$73\.0 - \$74\.0 billion", TXT[sid])[0]), need(sid, re.search(r"Confirms adjusted EPS[\d,]* of \$4\.95 - \$5\.05", TXT[sid])[0])]
    for t in [quote] + more:
        need(sid, t)
    nums = [float(x) for x in re.findall(r"\$(\d+(?:\.\d+)?)(?= (?:-|to) \$| billion|$|,)", quote.split(", up from")[0].split(", down from")[0])]
    assert sorted(set(rev_)) == sorted(set(nums))[-len(set(rev_)):] or sid == "UT117", (sid, nums, rev_)
    guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": quote, "more_quotes": more, "eps_guide": None, "eps_guide_note": None, "rev_guide_usd_b": rev_, "note": note, "adj_only": adj})
assert [g["published"] for g in guides] == sorted(g["published"] for g in guides)
need("UT129", "Adjusted sales* of $74.3 billion, up 11 percent versus prior year")
for sid in list(NEW):                                 # no filing of the range guides reported EPS in numbers
    assert not re.search(r"(?i)(?:outlook|expects?|guidance)[^.]{0,80}\bGAAP EPS (?:of|to be) \$", TXT[load(sid)]), sid

# ── dividends ──
DIV = copy.deepcopy(old["dividends"])
for sid, r in (("UT115", 0.55), ("UT122", 0.59), ("UT133", 0.63), ("UT139", 0.68), ("UT145", 0.73)):
    t = need(sid, re.search(rf"declared a dividend of \${r:.2f} per share payable [^.;]*", TXT[load(sid)])[0].strip())
    for s in NEW:
        if pub(s) < pub(sid):
            assert not re.search(rf"\${r:.2f} per share payable", TXT[load(s)]), (s, r)
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:g} a quarter: '{t}'"})

Q_N = need("UT124", "Effective July 17, 2023, Raytheon Technologies Corporation (the “Company”) changed its name to RTX Corporation")
NAMES = copy.deepcopy(old["company_names"]) + [{"effective": "2023-07-17", "published": pub("UT124"), "source": "UT124", "company": NEWCO, "note": f"'{Q_N}'"}]
assert pub("UT124") == "2023-07-17"

facts = {**old, "_doc": old["_doc"].replace("Raytheon Technologies Corporation after)", "Raytheon Technologies Corporation to 2023-07-16, RTX Corporation after)").replace(
             "gen_rtx_2018.py (2008-2009: gen_rtx.py, 2010-2013: gen_rtx_2010.py, 2014-2017: gen_rtx_2014.py)",
             "gen_rtx_2022.py (2008-2009: gen_rtx.py, 2010-2013: gen_rtx_2010.py, 2014-2017: gen_rtx_2014.py, 2018-2021: gen_rtx_2018.py)"),
         "sources": json.loads(json.dumps(SOURCES)), "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV, "company_names": NAMES}
assert "gen_rtx_2022" in facts["_doc"] and "2023-07-16" in facts["_doc"]
for k in old:                                    # every earlier fact unchanged, in place
    if isinstance(old[k], list):
        assert json.loads(json.dumps(facts[k]))[:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
for path, x in ((OUT, facts), (os.path.join(DIR, "checklist.json"), G["CHECK"]), (os.path.join(DIR, "adjusted_margins_2022.json"), ADJM)):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(x, fh, ensure_ascii=False, indent=1)
        if path == OUT:
            fh.write("\n")
print(f"{len(facts['sources'])} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
