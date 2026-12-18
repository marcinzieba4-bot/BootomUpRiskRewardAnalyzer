#!/usr/bin/env python3
"""Extend retro/facts/SYK.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_syk.py, gen_syk_1013.py, gen_syk_1417.py and gen_syk_1821.py: each raw figure is read from its own labelled row of a
named table of its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change
is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are
read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 310764 <dir>
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 2021-12-01 --to 2026-12-01 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/syk/gen_syk_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/SYK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_syk_2226.json

--facts-in is the 2008-2021 sheet gen_syk_1821.py writes (default: retro/facts/SYK.json, which must then hold 2008-2021 only).
(The fetch starts 2021-12-01 only so the listing is complete; nothing accepted before 2022-01-01 or after 2026-11-27 is read.)
What the batch reads and decides is in retro/README.md, "SYK 2022-2026".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-11-27"
CIK = 310764
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SYK")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SYK.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    if t == "nm":                            # 'nm' (not meaningful): a growth rate the release does not compute
        return None
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


FOOT = re.compile(r"^\([a-g]\)$")
NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*[\d,]*\.?\d+\)?%?$|^[—–-]+%?$|^nm$")


def cells(line):
    """A converted row's cells: footnote cells ('(g)') and markers dropped, '$ 1.05' joined, and a negative percentage the
    conversion split in two ('(2.9 | )%') joined again."""
    line = re.sub(r"\((\d[\d,]*\.?\d*) \| \)%", r"(\1)%", line)
    out = []
    for c in line.split("|"):
        c = c.strip()
        c = re.sub(r"^\$\s+(?=[.\d(])", "$", c)
        if FOOT.match(c):
            continue
        if c or not out:
            out.append(c)
    return out


def row(p, label, anchor=None, after=None, nth=1, flags=0):
    """The nth row whose first cell matches `label` (a regex), at or after the first line matching `anchor` (then `after`), whose
    other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k], flags))
    seen = 0
    for k in range(i, len(ls)):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0], flags) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            seen += 1
            if seen == nth:
                CHECK.setdefault(p, []).append(ls[k])
                return [num(c) for c in cs[1:] if c], ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert START <= day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    assert sid not in f["sources"], sid
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


S = f["sources"]
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
margin = lambda gp, s: round(gp / s * 100, 2)
eps_growth = lambda e0, e1: (pct1(e0, e1) if e0 > 0 else round((e1 - e0) / abs(e0) * 100 + 0.0, 1))   # the CAT rule on a year-ago loss

# ── sources: the 10-Ks (no 10-K of the range gives an outlook) and the releases (every other 8-K of the range gives no figure) ───
TK = {2021: ("SK101", "0000310764-22-000028", "10-K__syk-20211231.rows.txt"),
      2022: ("SK102", "0000310764-23-000017", "10-K__syk-20221231.rows.txt"),
      2023: ("SK103", "0000310764-24-000024", "10-K__syk-20231231.rows.txt"),
      2024: ("SK104", "0000310764-25-000023", "10-K__syk-20241231.rows.txt"),
      2025: ("SK105", "0000310764-26-000010", "10-K__syk-20251231.rows.txt")}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Stryker Corporation FY{y} 10-K",
                 f"history vintage FY{y} (Item 6, five years: net sales, diluted EPS, the repurchases; Item 8's diluted shares, "
                 f"three years); Item 7's reconciliation (the one-off test); the quarterly dividend declared; the business and "
                 f"risk-factor sentences")
REL = {"Q4 2021": ("SK106", "0000310764-22-000008"), "Q1 2022": ("SK107", "0000310764-22-000060"),
       "Q2 2022": ("SK108", "0000310764-22-000089"), "Q3 2022": ("SK109", "0000310764-22-000103"),
       "Q4 2022": ("SK110", "0000310764-23-000005"), "Q1 2023": ("SK111", "0000310764-23-000065"),
       "Q2 2023": ("SK112", "0000310764-23-000104"), "Q3 2023": ("SK113", "0000310764-23-000114"),
       "Q4 2023": ("SK114", "0000310764-24-000005"), "Q1 2024": ("SK115", "0000310764-24-000062"),
       "Q2 2024": ("SK116", "0000310764-24-000095"), "Q3 2024": ("SK117", "0000310764-24-000113"),
       "Q4 2024": ("SK118", "0000310764-25-000005"), "Q1 2025": ("SK119", "0000310764-25-000072"),
       "Q2 2025": ("SK120", "0000310764-25-000103"), "Q3 2025": ("SK121", "0000310764-25-000126"),
       "Q4 2025": ("SK122", "0000310764-26-000006"), "Q1 2026": ("SK123", "0000310764-26-000025"),
       "Q2 2026": ("SK124", "0000310764-26-000048"), "Q3 2026": ("SK125", "0000310764-26-000059")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation 8-K (Item 2.02): {q} operating results, exhibit 99.1",
        f"{q} print: net sales, gross profit, constant-currency growth, diluted EPS as reported, diluted shares, the outlook")

AMORT_WHY = ("the company's adjusted EPS also excludes the amortization of intangible assets from 2014 (SK57), a cost that recurs "
             "every year, so it is not a figure excluding only one-offs: GAAP (retro/README.md, 'SYK 2014-2017')")


# ── the history vintages: FY2021-FY2025, each year from the latest filing that reports it ─────────────────────────────────────────
def item6(y):
    """Item 6 of the FY y 10-K (Stryker keeps its five-year selected financial data): {year: {sales, gp, pretax, tax, ni, eps, rep}}
    (the diluted shares from Item 8's statement of earnings, three years), plus capex and operating cash. The FY2025 10-K's Item 6
    has no repurchase row (none in 2021-2025: the FY2021-FY2024 10-Ks print a dash for each of those years, asserted)."""
    p = D[y]
    ls = lines(p)
    a = max(k for k, l in enumerate(ls) if re.match(r"ITEM 6\. \| SELECTED FINANCIAL DATA", l))
    hdr = next(l for l in ls[a:a + 6] if re.search(r"(\d{4} \| ){4}\d{4}$", l.strip()))
    yrs = [int(c) for c in re.findall(r"\d{4}", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    anc = r"^ITEM 6\. \| SELECTED FINANCIAL DATA"
    out = {yy: {} for yy in yrs}
    put = lambda k, vals, ys=yrs: [out[yy].__setitem__(k, v) for yy, v in zip(ys, vals)]
    put("sales", row(p, r"Net sales", anc)[0])
    put("gp", row(p, r"Gross profit", anc)[0])
    put("pretax", row(p, r"Earnings before income taxes", anc)[0])
    put("tax", row(p, r"Income taxes", anc)[0])
    put("ni", row(p, r"Net earnings", anc)[0])
    put("capex", row(p, r"Purchases of property, plant and equipment", anc)[0])
    put("ocf", row(p, r"Net cash provided by operating activities", anc)[0])
    if y <= 2024:
        put("rep", row(p, r"Repurchase of common stock", anc)[0])
    else:
        assert not re.search(r"^Repurchases? of common stock", "\n".join(ls), re.M), y
        put("rep", [0.0] * 5)
    put("eps", row(p, r"Diluted( net earnings per share of common stock)?", anc)[0])
    put("sh", row(p, r"Diluted", r"^Weighted-average shares outstanding")[0], yrs[:3])
    return out


I6 = {y: item6(y) for y in TK}
GAAP = {y: I6[y][y]["eps"] for y in TK}
assert GAAP == {2021: 5.21, 2022: 6.17, 2023: 8.25, 2024: 7.76, 2025: 8.40}, GAAP
PREV = old["history_vintages"][-1]
for y in TK:                                  # every earlier year's diluted EPS as the earlier filings printed it (no restatement)
    for yy, r in I6[y].items():
        if yy < y:
            want = I6.get(yy, {}).get(yy, {}).get("eps") or PREV["eps_normalized"].get(str(yy))
            if want is None:                   # FY2017: excluded (distorted), as the earlier vintages hold it
                assert yy == 2017 and "2017" in PREV["eps_excluded"], (y, yy)
                continue
            assert r["eps"] == want, (y, yy, r["eps"], want)
            assert r["sales"] / 1000 == PREV["revenue_usd_b"].get(str(yy), r["sales"] / 1000) or yy >= 2021, (y, yy)
assert all(I6[y][yy]["rep"] == 0.0 for y in TK for yy in I6[y] if yy >= 2021), "no repurchase in 2021-2025"


def recon_items(p, n):
    """The nth reconciliation block's rows from Reported to Adjusted: {label: net earnings effect}, and the reported net earnings.
    The net earnings column is the third number from the end (net earnings, effective tax rate, diluted EPS)."""
    ls = lines(p)
    starts = [k for k, l in enumerate(ls) if re.match(r"^(AS REPORTED|Reported) \|", l) and ls[k - 1].endswith("| Diluted EPS")]
    k0 = starts[n - 1]
    rep = [num(c) for c in cells(ls[k0])[1:] if c]
    items, k = {}, k0 + 1
    while not re.match(r"^(ADJUSTED|Adjusted) \|", ls[k]):
        cs = cells(ls[k])
        vals = [c for c in cs[1:] if c]
        if vals and all(NUMCELL.match(c) for c in vals) and not cs[0].endswith("percent net sales"):   # (margins, not items)
            items[cs[0]] = num(vals[-3])
            CHECK.setdefault(p, []).append(ls[k])
        k += 1
    CHECK.setdefault(p, []).extend([ls[k0], ls[k]])
    return items, rep[-3]


# the one-off tests on each year at GAAP, from its 10-K's Item 7 reconciliation (net earnings column): every item but the
# amortization of intangible assets, which recurs, summed (charges and benefits alike, as listed). The AAPL FY2002 test: the sum
# exceeds net earnings (charges); its mirror: a net benefit exceeds net earnings without it.
TEST = {}
for y in TK:
    items, ne = recon_items(D[y], 1)
    one_offs = {k: v for k, v in items.items() if not k.startswith("Amortization")}
    TEST[y] = (round(sum(one_offs.values()), 1), ne, one_offs)
assert {y: TEST[y][:2] for y in TEST} == {2021: (991.0, 1994), 2022: (718.0, 2358), 2023: (398.0, 3165), 2024: (1212.0, 2993),
                                          2025: (1440.0, 3246)}, {y: TEST[y][:2] for y in TEST}
for y in TK:
    s, ne, _ = TEST[y]
    assert 0 < s < ne, y                                   # charges under net earnings, no net benefit: neither test is met
KEEP = {y: f"its listed one-offs, ${TEST[y][0]:,.0f} million after tax, are under its ${TEST[y][1]:,.0f} million of net earnings, so it is kept"
        for y in TK}

# the quarterly dividend each 10-K states as declared in the year's fourth quarter (the rate for the next year)
DIVQ = {}
for y in TK:
    v, r = row(D[y], r"Dividends declared per share of common stock", r"Quarterly [Ss]tock [Pp]rice|SUMMARY OF QUARTERLY DATA")
    assert len(v) == 4, (y, v)
    DIVQ[y] = (v[3], r)
assert {y: d[0] for y, d in DIVQ.items()} == {2021: 0.695, 2022: 0.75, 2023: 0.80, 2024: 0.84, 2025: 0.88}, DIVQ
REP = {y: I6[y][y]["rep"] for y in TK}
WHY_DESC = {2021: "Stryker Corporation (Stryker or the Company) is one of the world's leading medical technology companies and, together "
                  "with its customers, is driven to make healthcare better.",
            2022: "Stryker Corporation (Stryker or the Company) is one of the world's leading medical technology companies and, together "
                  "with our customers, we are driven to make healthcare better."}
for y in (2023, 2024, 2025):
    WHY_DESC[y] = ("Stryker Corporation (Stryker or the Company) is a global leader in medical technologies and, together with our "
                   "customers, we are driven to make healthcare better.")
RISK = {2021: "We are subject to cost containment measures in the United States and other countries resulting in pricing pressures",
        2022: "We are subject to cost containment measures in the United States and other countries resulting in pricing pressures",
        2023: "We are subject to pricing pressures as a result of cost containment measures in the United States and other countries "
              "and other factors",
        2024: "We are subject to pricing pressures as a result of cost containment measures in the United States and other countries "
              "and other factors, including changes in reimbursement practices and coverage policies and third-party payor cost "
              "containment measures",
        2025: "We are subject to pricing pressures as a result of cost containment measures in the United States and other countries "
              "and other factors, including changes in reimbursement practices and coverage policies and third- party payor cost "
              "containment measures"}
# the live themes' words, read in each 10-K: absent words listed (asserted), present ones quoted in a sentence with the reading
# (from 2022 each present word's occurrences are summarized by the quoted sentences, each occurrence read but not each quoted)
THEME_WORDS = {"CLOUD": ["cloud"], "ECOMMERCE": ["e-commerce", "ecommerce", "online retail"], "STREAMING": ["streaming"],
               "ENERGY_TRANSITION": ["climate", "greenhouse", "oil and gas", "fossil"],
               "EV": ["electric vehicle", "battery"], "CRYPTO": ["crypto", "bitcoin", "blockchain", "digital currenc"],
               "GENAI": ["generative", "artificial intelligence"], "GLP1": ["glp-1", "obesity", "weight loss", "weight-loss"]}
CLOUD_R = "the IT risk factor: cloud services Stryker relies on, not a market it sells into"
CLIM_R = "the human capital section's workplace 'climate', not climate change"
CLIMRISK_R = ("a risk factor on weather events and climate measures affecting Stryker's own operations; Stryker holds no oil, gas or "
              "coal reserves and refines nothing")
THEME_Q = {
    "CLOUD": [("we rely on networks and services, including internet sites, cloud and SaaS solutions", CLOUD_R),
              ("we rely on networks and services, including internet sites, cloud and software-as-a-service solutions", CLOUD_R)],
    "ENERGY_TRANSITION": [
        ("We supplement our annual engagement survey with targeted pulse surveys to gather feedback on topics relevant to the current "
         "climate", CLIM_R),
        ("Physical effects of climate change or legal, regulatory or market measures intended to address climate change could adversely "
         "affect our operations and operating results", CLIMRISK_R),
        ("Physical weather events, as well as legal, regulatory or market measures related to environmental, climate and other "
         "sustainability matters, could adversely affect our operations and operating results", CLIMRISK_R)],
    "EV": [("with improved visibility, cooling, and battery performance versus prior generations",
            "the battery of a Stryker product, the Steri-Shield 8 personal protection system, not an electric vehicle")],
    "GENAI": [
        ("Gauss is a medical device company that has developed Triton, an artificial intelligence-enabled platform for real-time "
         "monitoring of blood loss during surgery", "a feature of an acquired Stryker product"),
        ("Our existing competitors and new market entrants may respond more quickly to or integrate new or emerging technologies such "
         "as robotics, artificial intelligence and machine learning in their product offerings",
         "AI as a feature competitors may add to their devices, not a substitute for them"),
        ("Our existing competitors and new market entrants may respond more quickly to or integrate new or emerging technologies such "
         "as robotics, artificial intelligence (AI) and machine learning in their product offerings",
         "AI as a feature competitors may add to their devices, not a substitute for them"),
        ("Emerging technologies such as generative artificial intelligence (AI) may be used by malicious actors to create more targeted "
         "phishing narratives", "a cybersecurity risk"),
        ("Emerging technologies such as generative AI may be used by malicious actors to create more targeted phishing narratives",
         "a cybersecurity risk"),
        ("clinical communication and artificial intelligence-assisted virtual care platform technology",
         "a feature of Stryker's own Medical products"),
        ("Our use of AI and other emerging technologies could adversely impact our business and financial results",
         "Stryker's own use of AI")]}
SCOPE_R = {"ENERGY_TRANSITION": "out of scope", "GENAI": ("out of scope: the theme's scope names software, IT services, BPO, "
                                                          "professional information, search, education and mobility, no medical device")}


def present(w, low):
    return re.search(r"(?<![a-z])" + re.escape(w), low) is not None


TW_ABSENT, TW_Q = {}, {}
for y in TK:
    quote(D[y], WHY_DESC[y])
    quote(D[y], RISK[y])
    low = joined(D[y]).lower()
    assert "cyclical" not in low, y                  # no 10-K of FY2021-FY2025 calls the business cyclical
    TW_ABSENT[y], TW_Q[y] = {}, {}
    for t, ws in THEME_WORDS.items():
        pw = [w for w in ws if present(w, low)]
        absent = [w for w in ws if w not in pw]
        if absent:
            TW_ABSENT[y][t] = absent
        if pw:
            qs = [(q, why) for q, why in THEME_Q[t] if norm(q).lower() in low]
            for w in pw:
                assert any(w in q.lower() for q, _ in qs), (y, t, w)   # every present word is in a quoted sentence
            for q, _ in qs:
                quote(D[y], q)
            TW_Q[y][t] = (", ".join(f"'{w}'" for w in pw) + ": " + "; ".join(f"\"{q}\" ({why})" for q, why in qs))
assert {y: sorted(TW_Q[y]) for y in TK} == {2021: ["CLOUD", "ENERGY_TRANSITION", "GENAI"], 2022: ["CLOUD", "ENERGY_TRANSITION", "GENAI"],
                                            2023: ["CLOUD", "ENERGY_TRANSITION", "GENAI"], 2024: ["CLOUD", "ENERGY_TRANSITION", "GENAI"],
                                            2025: ["CLOUD", "ENERGY_TRANSITION", "EV", "GENAI"]}, TW_Q
assert all("GLP1" in TW_ABSENT[y] and len(TW_ABSENT[y]["GLP1"]) == 4 for y in TK)   # no 10-K names GLP-1 drugs or obesity
SEGN = {y: ("MedSurg and Neurotechnology", "Orthopaedics and Spine") if y <= 2023 else ("MedSurg and Neurotechnology", "Orthopaedics")
        for y in TK}
SEG = {}
for y in TK:
    SEG[y] = []
    for n in SEGN[y]:
        v, _ = row(D[y], re.escape(n), r"Geographic and [Ss]egment [Nn]et [Ss]ales", flags=0)
        SEG[y].append((n, v[0], v[1]))
    assert round(sum(a for _, a, _ in SEG[y])) == I6[y][y]["sales"], (y, SEG[y])
SEG_SENT = {2021: quote(D[2021], "Effective December 31, 2021 we changed our reportable business segments to (i) MedSurg and "
                                 "Neurotechnology and (ii) Orthopaedics and Spine to align to our new internal reporting structure.")}
for y in (2022, 2023, 2024, 2025):
    SEG_SENT[y] = quote(D[y], f"We segregate our operations into two reportable business segments: (i) MedSurg and Neurotechnology and "
                              f"(ii) {SEGN[y][1]}.")
COVID_Q = {y: quote(D[y], "The COVID-19 pandemic has materially adversely affected, and could continue to materially adversely affect, "
                          "our operations") for y in (2021, 2022)}
for y in (2023, 2024, 2025):
    COVID_Q[y] = quote(D[y], "The COVID-19 pandemic materially impacted us, and any future pandemic or public health emergency could "
                             "materially impact us")

prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY20"
CCQ = {y: f"Q4 {y}" for y in TK}


def overview(p, anchor):
    """The release's 'Net Sales Growth Overview' Total row (the first one after `anchor`): {column: value}, read by the header.
    Also whether the release adds a second group compared with 2019 (Q4 2021)."""
    ls = lines(p)
    i = next(k for k, l in enumerate(ls) if re.search(anchor, l))
    hdr = next(l for l in ls[i:i + 4] if l.startswith("Reported |"))
    cols = [c.strip() for c in hdr.split("|")]
    v, r = row(p, r"Total", anchor)
    CHECK.setdefault(p, []).append(hdr)
    out = {}
    for c, x in zip(cols, v):                # Q4 2021: a second group compares with 2019: the first (year-ago) group is kept
        out.setdefault(c, x)
    return out, r


def cc_of(o):
    return next(v for k, v in o.items() if k == "Constant Currency")


FYCC = {}
for y in TK:
    o, _ = overview(RP[f"Q4 {y}"], r"^Full Year Net Sales Growth Overview")
    FYCC[y] = cc_of(o)
FYORG = {y: overview(RP[f"Q4 {y}"], r"^Full Year Net Sales Growth Overview")[0]["Organic"] for y in TK}
NEW_V = []
for fy in TK:
    years = list(range(fy - 9, fy + 1))
    i6 = I6[fy]
    eps = {int(y): (e, prev["eps_sources"][y], prev["eps_published"][y]) for y, e in prev["eps_normalized"].items() if int(y) in years}
    excl = {y: t for y, t in prev.get("eps_excluded", {}).items() if int(y) in years}
    eps[fy] = (GAAP[fy], SID[fy], S[SID[fy]]["published"])
    rev = {int(y): b for y, b in prev["revenue_usd_b"].items() if int(y) in years}
    sh = {int(y): (s, prev["shares_published"][y]) for y, s in prev["diluted_shares_m"].items() if int(y) in years}
    for yy, r in i6.items():
        rev[yy] = round(r["sales"] / 1000, 4)
        if "sh" in r:
            sh[yy] = (r["sh"], S[SID[fy]]["published"])
    assert sorted(list(eps) + [int(y) for y in excl]) == sorted(rev) == sorted(sh) == years, (fy, sorted(eps), excl)
    cur, pre = i6[fy], i6[fy - 1]
    q = DIVQ[fy][0]
    segs = SEG[fy]
    ey = sorted(eps)
    srcs = sorted({SID[fy]} | {e[1] for e in eps.values()} | set(prev["sources"]), key=lambda s: int(s[2:]))
    gaap_txt = f"; FY{fy % 100:02d} at GAAP ${GAAP[fy]:.2f}: {AMORT_WHY}; {KEEP[fy]}"
    norm_txt = ("diluted EPS before the extraordinary item, from continuing operations where the filing reports them, at the "
                "company's adjusted figure excluding listed one-offs where a filing on the same basis prints it, each year from "
                "the latest filing that reports it (retro/README.md, 'SYK'): " +
                "; ".join(f"FY{y % 100:02d} ${eps[y][0]:.2f} ({eps[y][1]})" for y in ey) +
                ("; FY13 the FY2013 10-K's adjusted figure, the last on the one-offs basis (GAAP $2.63)" if 2013 in ey else "") +
                "; from FY15 GAAP" + gaap_txt)
    v = {"eps_normalized": {str(y): eps[y][0] for y in ey},
         "eps_published": {str(y): eps[y][2] for y in ey},
         "eps_sources": {str(y): eps[y][1] for y in ey},
         "revenue_usd_b": {str(y): rev[y] for y in years},
         "diluted_shares_m": {str(y): sh[y][0] for y in years},
         "shares_published": {str(y): sh[y][1] for y in years},
         "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "published": S[SID[fy]]["published"], "source": SID[fy], "sources": srcs,
         "company": "Stryker Corporation", "exchange": "NYSE",
         "business_line": ("Medical technology: MedSurg and Neurotechnology (instruments, endoscopy, medical and emergency care "
                           "equipment, neurovascular and neurosurgical products" +
                           (", peripheral vascular products from 2025" if fy >= 2025 else "") + ") and " + SEGN[fy][1] +
                           " (hip, knee and trauma and extremities implants" + (", spinal implants" if fy <= 2023 else "") +
                           ", Mako robotic-arm assisted surgery)"),
         "normalization": norm_txt,
         "fy_label": f"FY{fy % 100:02d}",
         "prev_fy_gross_margin": margin(cur["gp"], cur["sales"]),
         "prev_fy_gross_margin_note": f"FY{fy % 100:02d} gross profit on net sales, as reported ({SID[fy]})",
         "prev_fy_pretax_margin": margin(cur["pretax"], cur["sales"]),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before income taxes on net sales, as reported",
         "tax_rate": round(cur["tax"] / cur["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes on earnings before income taxes ({SID[fy]})",
         "prev_fy_sales_growth": pct1(pre["sales"], cur["sales"]),
         "dividend_annual": round(q * 4, 4),
         "dividend_note": (f"the quarterly dividend the FY{fy} 10-K states as declared in the fourth quarter of {fy}, ${q:g} a share "
                           f"(${q * 4:g} a year; '{DIVQ[fy][1]}')"),
         "ocf_b": round(cur["ocf"] / 1000, 4), "capex_b": round(cur["capex"] / 1000, 4),
         "fcf_b": round((cur["ocf"] - cur["capex"]) / 1000, 4), "fcf_label": f"FY{fy % 100:02d}",
         "cash_return_text": (f"a quarterly dividend of ${q:g} declared for the next quarter; " +
                              (f"${REP[fy]:,.1f} million of common stock repurchased in {fy}" if REP[fy] else f"no share repurchase in {fy}")),
         "groups": [[n, round(a / 1000, 4), pct1(b, a)] for n, a, b in segs],
         "groups_basis": f"{fy} net sales by segment ({segs[0][0]}, {segs[1][0]})",
         "why": (f"'{WHY_DESC[fy]}' ({SID[fy]}); the risk factors name pricing, not the economy's cycle: '{RISK[fy]}.' The business is "
                 f"called cyclical in no 10-K of FY2006-FY{fy}. The FY{fy} 10-K's pandemic risk factor: '{COVID_Q[fy]}' (a shock it "
                 f"names, not a cycle)."),
         "cloud_note": f"the FY{fy} 10-K's 'cloud' is in its IT risk factor (cloud services Stryker relies on), not a market",
         "theme_words_absent": TW_ABSENT[fy],
         "theme_note": f"the FY{fy} 10-K read whole",
         "theme_quotes": TW_Q[fy],
         "pe_window_start": None,
         "prev_fy_cc_growth": FYCC[fy],
         "prev_fy_cc_note": f"FY{fy % 100:02d} constant-currency net sales growth as the Q4 {fy} release states it ({REL[CCQ[fy]][0]})",
         "segment_note": SEG_SENT[fy]}
    if excl:
        v["eps_excluded"] = excl
    NEW_V.append(v)
    prev = v
f["history_vintages"] += NEW_V

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
NEXT["Q3 2026"] = "Q4 2026 print"
FY_NOTE = {y: f"FY{y % 100:02d} GAAP ${GAAP[y]:.2f} (the Q4 {y} release; {AMORT_WHY}; {KEEP[y]})" for y in TK}
SEGNOTE = ("Orthopaedic Implants is not reported (two segments from the Q4 2021 release: MedSurg and Neurotechnology, Orthopaedics and "
           "Spine{}), so that signal is n/r")
PRINTS = []
for q, (sid, acc) in REL.items():
    p = RP[q]
    yr, qn = int(q[3:]), int(q[1])
    s, rs = row(p, r"Net [Ss]ales", r"STATEMENTS OF EARNINGS")
    g, rg = row(p, r"(GROSS PROFIT|Gross [Pp]rofit)", r"STATEMENTS OF EARNINGS")
    rows_ = [rs, rg]
    o, rn = overview(p, r"Net Sales Growth Overview")
    cc = cc_of(o)
    # the stated rate on the release's unrounded figures: within 0.1 point of the rate on the printed millions (Q3 2025: 10.3%
    # stated, 10.2% on $6,057M and $5,494M); the models use the rate on the printed millions, as every earlier print
    assert abs(o["Reported"] - pct1(s[1], s[0])) <= 0.1 + 1e-9, (q, o["Reported"], s)
    rows_.append(rn)
    for n_ in range(1, 40):                  # the analysis's company total (from Q2 2026 the table opens with business subtotals)
        ct, rct = row(p, r"Total", r"^(STRYKER CORPORATION.*)?SALES GROWTH ANALYSIS$", nth=n_)
        if ct[0] == s[0]:
            break
    assert ct[0] == s[0] and cc in ct, (q, ct, cc)          # the sales growth analysis's constant-currency column agrees
    assert not re.search(r"^Orthopaedic Implants \|", "\n".join(lines(p)), re.M), q
    segrow = "Orthopaedics and Spine" if (yr, qn) < (2024, 4) else "Orthopaedics"
    assert re.search(rf"^{segrow} \|", "\n".join(lines(p)), re.M), (q, segrow)
    e, re_ = row(p, r"Diluted( net earnings per share of common stock)?", r"STATEMENTS OF EARNINGS", r"[Pp]er share of common stock:")
    eq, eqp = e[0], e[1]
    assert 0 < eq < 20 and 0 < eqp < 20, (q, e)                # no loss quarter in the range, none a year earlier
    rows_.append(re_)
    note = ("diluted EPS as reported (the year-ago quarter as this release shows it); the release's adjusted figure also excludes the "
            "amortization of intangible assets, which recurs, so it is not used (from 2014)")
    sh, rsh = row(p, r"Diluted", r"(Average|Weighted-average) shares outstanding")
    rows_.append(rsh)
    day, when = pub(acc)
    assert "after the close" in when, (q, when)
    m = re.search(r"conference call (?:on \w+, \w+ \d+, \d{4} )?at (\d:\d\d p\.m\.),? Eastern Time", joined(p))
    if m:
        quote(p, m.group(0))
    rel_line = next(l for l in lines(p)[:14] if re.search(r"(Kalamazoo|Portage), Michigan", l))
    rel_date = re.search(r"Michigan\s*[-–]+\s*([A-Z][a-z]+ \d{1,2}, \d{4})", rel_line).group(1)
    quote(p, rel_line)
    two = any(l.startswith("From 2020 | From 2019") for l in lines(p))
    basis = "; constant currency against the year-ago quarter (the release also compares with 2019)" if two else ""
    pr = {"quarter": q, "fy": yr, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {rel_date} after the close" + (f" (conference call {m.group(1)} ET)" if m else ""),
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "gp_m": g[0], "gp_prior_m": g[1], "cc_pct": cc, "ortho_cc_pct": None,
                  "eps_q": eq, "eps_q_prior": eqp, "dil_sh_m": sh[0]},
          "rows": rows_, "next_print": NEXT[q],
          "note": note + "; " + SEGNOTE.format("; Orthopaedics from this release" if (yr, qn) == (2024, 4) else
                                               "; Orthopaedics from the Q4 2024 release" if (yr, qn) > (2024, 4) else "") + basis}
    if qn == 4:
        pt, rpt = row(p, r"(EARNINGS BEFORE INCOME TAXES|Earnings before income taxes)", r"STATEMENTS OF EARNINGS")
        tx, rtx = row(p, r"Income [Tt]axes", r"STATEMENTS OF EARNINGS")
        assert len(sh) == 4, (q, sh)
        fy_eps = e[3]
        assert fy_eps == GAAP[yr], (q, e)
        items, ne = recon_items(p, 3)              # the release's own full-year reconciliation: the same test as the 10-K's
        oo = round(sum(v for k, v in items.items() if not k.startswith("Amortization")), 1)
        assert (oo, ne) == TEST[yr][:2], (q, oo, ne)
        assert s[3] == I6[yr][yr]["sales"] and pt[3] == I6[yr][yr]["pretax"], q
        a = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fy_eps, "revenue_usd_b": round(s[3] / 1000, 4),
             "diluted_shares_m": sh[2], "gross_margin": margin(g[3], s[3]), "pretax_margin": margin(pt[3], s[3]),
             "pretax_margin_note": f"FY{yr % 100:02d} earnings before income taxes on net sales, as reported",
             "tax_rate": round(tx[3] / pt[3], 4), "tax_note": f"FY{yr % 100:02d} income taxes on earnings before income taxes",
             "sales_growth": pct1(s[4], s[3]), "cc_growth": FYCC[yr], "normalization_note": FY_NOTE[yr], "rows": [rpt, rtx]}
        pr["fy_actual"] = a
    PRINTS.append(pr)
for p in PRINTS:     # every derived field
    r = p["raw"]
    m, m0 = margin(r["gp_m"], r["rev_m"]), margin(r["gp_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             ortho_cc_pct=None, gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=eps_growth(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
f["prints"] += PRINTS

# ── the guides: each release's outlook (the 10-Ks and every other 8-K of the range give none) ───────────────────────────────────
G = []
NO_RECON = ("We are unable to present a quantitative reconciliation of our expected net earnings per diluted share to expected "
            "adjusted net earnings per diluted share")
AMN = ("adjusted diluted EPS that also excludes the amortization of intangible assets, which recurs: no field (the SPGI and HON "
       "reading, `eps_guide_amort`); guide line only")
AMN_NR = AMN + "; the release gives no reported range ('" + NO_RECON + "')"
ORG = "organic (constant currency without acquisitions): the release's only sales range, read as the year's sales guide (the MMM organic rule)"


def guide(fy, sid, doc, q_cc=None, cc=None, q_fx=None, fx=None, amort=None, q_amort=None, **extra):
    p = RP[doc.split(" release")[0]]
    g = {"fy": fy, "published": S[sid]["published"], "source": sid, "doc": doc}
    quote(p, q_amort)
    quote(p, NO_RECON)
    g.update(eps_guide_amort=amort, eps_guide_amort_note=AMN_NR, eps_guide_amort_quote=q_amort)
    quote(p, q_cc)
    g.update(rev_guide_cc=cc, rev_quote=q_cc, rev_basis=ORG)
    if q_fx:
        quote(p, q_fx)
        g.update(fx_guide=fx, fx_quote=q_fx)
    for k, v in extra.items():
        if k.endswith("quote"):
            quote(p, v)
        g[k] = v
    G.append(g)


def rel(q):
    return REL[q][0], f"{q} release"


# FY2022 (current from the Q4 2021 print)
guide(2022, *rel("Q4 2021"), "We expect 2022 organic net sales growth to be in the range of 6% to 8%", [6, 8], amort=[9.60, 10.00],
      q_amort="expect adjusted net earnings per diluted share(2) to be in the range of $9.60 to $10.00",
      fx_words_quote="If foreign exchange rates hold near their current levels, we anticipate sales and EPS will be modestly unfavorably "
                     "impacted as compared to 2021")
guide(2022, *rel("Q1 2022"), "we now expect full year 2022 organic net sales growth towards the high end of our guidance range of 6% to 8%",
      [6, 8], "we expect net sales in the full year will be adversely impacted by approximately 1.2%", [-1.2, -1.2], [9.60, 10.00],
      "we expect adjusted net earnings per diluted share(2) at the lower end of our guidance range of $9.60 to $10.00 per share")
guide(2022, *rel("Q2 2022"), "we now expect full year 2022 organic net sales growth to be in the range of 8% to 9%", [8, 9],
      "we expect net sales in the full year will be adversely impacted by approximately 2% to 3%", [-3, -2], [9.30, 9.50],
      "we now expect adjusted net earnings per diluted share(2) in the range of $9.30 to $9.50 per share")
guide(2022, *rel("Q3 2022"), "we now expect full year 2022 organic net sales growth(2) to be in the range of 8.5% to 9.0%", [8.5, 9.0],
      "we now expect net sales in the full year to be adversely impacted by approximately 4%", [-4, -4], [9.15, 9.25],
      "we now expect adjusted net earnings per diluted share(2) in the range of $9.15 to $9.25 per share")
# FY2023 (current from the Q4 2022 print)
guide(2023, *rel("Q4 2022"), "We expect 2023 organic net sales growth(2) to be in the range of 7.0% to 8.5%", [7.0, 8.5],
      amort=[9.85, 10.15], q_amort="expect adjusted net earnings per diluted share(2) to be in the range of $9.85 to $10.15",
      fx_words_quote="If foreign exchange rates hold near their current levels, we anticipate sales and EPS will be modestly "
                     "unfavorably impacted as compared to 2022")
guide(2023, *rel("Q1 2023"), "we now expect full year 2023 organic net sales growth(2) to be in the range of 8.0% to 9.0%", [8.0, 9.0],
      amort=[10.05, 10.25], q_amort="expect adjusted net earnings per diluted share(2) to be in the range of $10.05 to $10.25",
      fx_words_quote="we anticipate full year sales and EPS will be modestly unfavorably impacted for the full year")
guide(2023, *rel("Q2 2023"), "we now expect full year 2023 organic net sales growth(2) to be in the range of 9.5% to 10.5%", [9.5, 10.5],
      "we anticipate net sales will be unfavorably impacted by 0.3%", [-0.3, -0.3], [10.25, 10.45],
      "we now expect adjusted net earnings per diluted share(2) to be in the range of $10.25 to $10.45")
guide(2023, *rel("Q3 2023"), "we now expect full year 2023 organic net sales growth(2) to be in the range of 10.0% to 10.5%", [10.0, 10.5],
      "we anticipate net sales will be unfavorably impacted by approximately 0.6%", [-0.6, -0.6], [10.35, 10.45],
      "we now expect adjusted net earnings per diluted share(2) to be in the range of $10.35 to $10.45")
# FY2024 (current from the Q4 2023 print)
guide(2024, *rel("Q4 2023"), "we expect 2024 organic net sales growth(2) to be in the range of 7.5% to 9.0%", [7.5, 9.0],
      amort=[11.70, 12.00], q_amort="expect adjusted net earnings per diluted share(2) to be in the range of $11.70 to $12.00",
      fx_words_quote="we anticipate sales will be modestly unfavorably impacted for the full year")
guide(2024, *rel("Q1 2024"), "we now expect full year 2024 organic net sales growth(2) to be in the range of 8.5% to 9.5%", [8.5, 9.5],
      amort=[11.85, 12.05], q_amort="we now expect adjusted net earnings per diluted share(2) to be in the range of $11.85 to $12.05",
      fx_words_quote="we anticipate net sales will be moderately unfavorably impacted for the full year")
guide(2024, *rel("Q2 2024"), "we now expect full year 2024 organic net sales growth(2) to be in the range of 9.0% to 10.0%", [9.0, 10.0],
      amort=[11.90, 12.10], q_amort="we now expect adjusted net earnings per diluted share(2) to be in the range of $11.90 to $12.10",
      fx_words_quote="we anticipate a moderately unfavorable impact on full year net sales")
guide(2024, *rel("Q3 2024"), "we now expect full year 2024 organic net sales growth(2) to be in the range of 9.5% to 10.0%", [9.5, 10.0],
      amort=[12.00, 12.10], q_amort="we now expect adjusted net earnings per diluted share(2) to be in the range of $12.00 to $12.10",
      fx_words_quote="we anticipate a slightly unfavorable impact on full year net sales")
# FY2025 (current from the Q4 2024 print); the Inari stub-period sales are an acquisition component (text only, the MSFT segment
# rule), outside the organic range
guide(2025, *rel("Q4 2024"), "we expect organic net sales growth(2) to be in the range of 8.0% to 9.0% for 2025", [8.0, 9.0],
      "full year net sales will be unfavorably impacted by approximately 1%", [-1, -1], [13.45, 13.70],
      "expect adjusted net earnings per diluted share(2) to be in the range of $13.45 to $13.70",
      acq_quote="Inari is expected to deliver approximately $590 million of sales in the 2025 stub period on a constant currency basis",
      acq_note="an acquisition's sales, outside the organic range: a component, text only (the MSFT segment rule)")
guide(2025, *rel("Q1 2025"), "we are raising our full year 2025 organic net sales growth(2) guidance range to 8.5% to 9.5%", [8.5, 9.5],
      amort=[13.20, 13.45], q_amort="We expect our adjusted net earnings per diluted share(2) to be the range of $13.20 to $13.45",
      fx_words_quote="a slightly unfavorable foreign exchange impact should foreign exchange rates hold near current levels")
guide(2025, *rel("Q2 2025"), "now expect organic net sales growth(2) of 9.5% to 10.0%", [9.5, 10.0], amort=[13.40, 13.60],
      q_amort="adjusted net earnings per diluted share(2) to be in the range of $13.40 to $13.60",
      fx_words_quote="foreign exchange is expected to have a slightly positive impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near current levels")
guide(2025, *rel("Q3 2025"), "now expect organic net sales growth(2) of 9.8% to 10.2%", [9.8, 10.2], amort=[13.50, 13.60],
      q_amort="adjusted net earnings per diluted share(2) to be in the range of $13.50 to $13.60",
      fx_words_quote="foreign exchange is expected to have a slightly positive impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near current levels")
# FY2026 (current from the Q4 2025 print)
guide(2026, *rel("Q4 2025"), "we expect 2026 organic net sales growth(2) to be in the range of 8.0% to 9.5%", [8.0, 9.5],
      amort=[14.90, 15.10], q_amort="adjusted net earnings per diluted share(2) to be in the range of $14.90 to $15.10",
      fx_words_quote="foreign exchange is expected to have a slightly positive impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near year-to-date levels")
guide(2026, *rel("Q1 2026"), "We are maintaining our full year 2026 guidance of organic net sales growth(2) in the range of 8.0% to 9.5%",
      [8.0, 9.5], amort=[14.90, 15.10], q_amort="adjusted net earnings per diluted share(2) in the range of $14.90 to $15.10",
      fx_words_quote="foreign exchange is expected to have a slightly favorable impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near current levels")
guide(2026, *rel("Q2 2026"), "now expect organic net sales growth(2) in the range of 8.3% to 9.3%", [8.3, 9.3], amort=[14.95, 15.10],
      q_amort="adjusted net earnings per diluted share(2) in the range of $14.95 to $15.10",
      fx_words_quote="foreign exchange is expected to have a slightly favorable impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near current levels")
guide(2026, *rel("Q3 2026"), "now expect organic net sales growth(2) in the range of 6.5% to 7.0%", [6.5, 7.0], amort=[14.80, 14.90],
      q_amort="adjusted net earnings per diluted share(2) to be in the range of $14.80 to $14.90",
      fx_words_quote="foreign exchange is expected to have a slightly favorable impact on both sales and adjusted net earnings per "
                     "diluted share(2) should rates hold near current levels")
assert [g["fy"] for g in G] == [2022] * 4 + [2023] * 4 + [2024] * 4 + [2025] * 4 + [2026] * 4
for fy in (2022, 2023, 2024, 2025, 2026):               # every year's first guide is in its Q4 release of the year before
    assert G[(fy - 2022) * 4]["doc"] == f"Q4 {fy - 1} release"
G.sort(key=lambda g: (g["published"], g["source"], g["fy"]))
f["guides"] += G

# ── nothing else: no split, listing or name change (NYSE: SYK on every release), no theme event ────────────────────────────────────
for q in REL:
    assert re.search(r"\(NYSE: ?SYK\)", joined(RP[q])), q
assert old["sources"] == {k: v for k, v in f["sources"].items() if k in old["sources"]}
for k in ("splits", "listings", "company_names", "events", "rule_t", "dividends"):
    assert f[k] == old[k], k
assert f["history_vintages"][:len(old["history_vintages"])] == old["history_vintages"]
assert f["prints"][:len(old["prints"])] == old["prints"] and f["guides"][:len(old["guides"])] == old["guides"]
f["_doc"] = ("Stryker Corporation (NYSE: SYK, CIK 310764): dated facts for the 2008-2026 retrospective, generated by "
             "retro/generators/syk/gen_syk.py (2008-2009), gen_syk_1013.py (2010-2013), gen_syk_1417.py (2014-2017), gen_syk_1821.py "
             "(2018-2021) and gen_syk_2226.py (2022-2026) from the company's own filings; every value carries its source and the "
             "source's publication date (EDGAR acceptance time, retro/README.md 'SYK', 'SYK 2010-2013', 'SYK 2014-2017', 'SYK "
             "2018-2021', 'SYK 2022-2026'). Read by retro/build_syk.py.")
out = A.out or os.path.join(REPO, "retro", "facts", "SYK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_syk_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: s for p, s in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(NEW_V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist {sum(len(v) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["cc_pct"], p["gross_margin_bp"], p["eps_q"], p["eps_q_prior"], p["eps_pct"],
          p["diluted_shares_m"])
for v in NEW_V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["dividend_annual"], v["groups"])
print({y: TEST[y][:2] for y in TEST}, FYCC, FYORG)
