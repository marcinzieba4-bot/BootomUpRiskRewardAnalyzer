#!/usr/bin/env python3
"""Extend retro/facts/VST.json with 2024-2026 (retro/README.md, "VST 2024-2026"), from Vistra's own filings.

Reads the sheet gen_vst_2023.py wrote (2008-2023) and asserts every earlier fact unchanged (the FANG, TRGP, PYPL, MRNA and VST 2020-2023
pattern), then appends, from the filings accepted from 2023-11-07 to 2026-12-11:
  - the FY2023-FY2025 10-K vintages, each filed the evening of its Q4 release (after the close, so dated the next trading day, which is
    also the release week's model date), with the gate's periods and the model fields: GAAP diluted EPS (Vistra still publishes no
    per-share figure excluding one-offs), FY2023-FY2025 each kept by the one-off tests on the items its Q4 release's consolidated
    Adjusted EBITDA reconciliation lists, FY2021-FY2022 still excluded (losses), operating revenues, diluted shares, Retail's operating
    revenues from each 10-K's MD&A results by segment (the FY2025 10-K's segment note is in the ASU 2023-07 layout);
  - the 12 prints (Q4 2023 to Q3 2026): each earnings release's statements and Adjusted EBITDA summary, read by label (the releases print
    no EPS or share count: the TRGP rule), with the 10-Q (or 10-K) for EPS, diluted shares and the preferred dividends; from 2024 that
    filing comes the evening of the release or a day later (after the close), so its figures count from its own date (the builder
    reads `filing_source`'s date); the Q4 prints' statement lines are the year less the Q3 release's nine months on both sides, and so
    are the Q4 2023 print's Adjusted EBITDA lines (its summary gives the years only; the Q4 2022 encoding);
  - the GAAP earnings guides: each guidance reconciliation's consolidated net income range (the KMI, TRGP, VMC and OKE rule; `ni_guides`),
    less four times the quarterly cumulative preferred dividends of the latest print whose 10-Q or 10-K is public on the guide's date,
    over that print's diluted shares (the 2020-2023 rule; from 2024 the release comes before its own 10-Q, so the previous quarter's);
  - the declared quarterly dividends (from 2024 stated only in the 10-Qs and 10-Ks: the first filing that states each rate);
  - text-only events: the Energy Harbor completion (which closes the pending acquisition), the Vistra Vision minority interest purchase,
    the Lotus and Cogentrix acquisitions (pending, then completed), the repurchase authorizations;
  - the 10-Ks' own words for durability and the live themes (text only): the mines, climate, countercyclical, emerging technologies and
    cryptocurrency sentences, and the AI sentences (GENAI read as out of scope).

    python3 -I retro/generators/vst/gen_vst_2426.py --filings <dir> [--checklist <dir>/checklist_vst_2426.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vst_2426.json

<dir> is the edgar.py folder of gen_vst.py and gen_vst_2023.py with these added:
    edgar.py fetch 1692819 <dir> --from 2023-10-01 --to 2026-12-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "VST.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-11"
CIK = 1692819
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "–", "0"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def nums(cells):
    out = []
    for c in cells:
        if not c.strip():
            continue
        try:
            out.append(num(c))
        except ValueError:
            return None
    return out


def row(p, pattern, start=0, cols=None, nth=0, stop=None):
    """The nth row from line `start` whose first cell matches the regex `pattern` (full match) and whose other cells are all
    numbers; the row goes on the checklist. Returns (values, line index)."""
    k = 0
    for i, x in enumerate(lines(p)[start:stop], start):
        cells = [c.strip() for c in x.split("|")]
        if len(cells) > 1 and re.fullmatch(pattern, cells[0]):
            vals = nums(cells[1:])
            if not vals:
                continue
            if k < nth:
                k += 1
                continue
            assert cols is None or len(vals) == cols, (p, pattern, vals)
            CHECK.setdefault(p, []).append(x)
            return vals, i
    raise AssertionError((p, pattern, start))


def line_at(p, exact, start=0):
    for i, x in enumerate(lines(p)[start:], start):
        if x == exact:
            CHECK.setdefault(p, []).append(x)
            return i
    raise AssertionError((p, exact, start))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
OLD = copy.deepcopy(facts)
OLD_HASH = hashlib.sha256(json.dumps(OLD, sort_keys=True).encode()).hexdigest()
SOURCES = facts["sources"]
assert "_doc_2026" not in facts and all(v["fy_label"] != "FY23" for v in facts["history_vintages"]), \
    "the 2024-2026 facts are already in the sheet: regenerate from gen_vst.py and gen_vst_2023.py first"
NEXT = [max(int(k[2:]) for k in SOURCES) + 1]
assert NEXT[0] == 62, NEXT


def source(acc, p, title, supports):
    sid = f"VS{NEXT[0]}"
    NEXT[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return sid


def tenkp(acc):
    return path(acc, "10-K__*.rows.txt")


def tenqp(acc):
    return path(acc, "10-Q__*.rows.txt")


def relp(acc):
    hits = sorted(glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")))
    hits = [h for h in hits if os.path.basename(h).split("__")[0] in ("EX-99.1", "EX-99")]
    assert len(hits) == 1, (acc, hits)
    return hits[0]


# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {2023: "0001692819-24-000012", 2024: "0001692819-25-000013", 2025: "0001692819-26-000006"}
Q3REL = {2023: "0001193125-23-271904", 2024: "0001193125-24-252608", 2025: "0001193125-25-268033"}   # the nine months for each Q4
PRINTS = [  # quarter, release, 10-Q or 10-K
    ("Q4 2023", "0001193125-24-049124", K[2023]),
    ("Q1 2024", "0001193125-24-133760", "0001692819-24-000033"),
    ("Q2 2024", "0001193125-24-196470", "0001692819-24-000061"),
    ("Q3 2024", "0001193125-24-252608", "0001692819-24-000069"),
    ("Q4 2024", "0001193125-25-037636", K[2024]),
    ("Q1 2025", "0001193125-25-114425", "0001692819-25-000035"),
    ("Q2 2025", "0001193125-25-174942", "0001692819-25-000085"),
    ("Q3 2025", "0001193125-25-268033", "0001692819-25-000094"),
    ("Q4 2025", "0001193125-26-073364", K[2025]),
    ("Q1 2026", "0001692819-26-000011", "0001692819-26-000014"),
    ("Q2 2026", "0001692819-26-000017", "0001692819-26-000019"),
    ("Q3 2026", "0001692819-26-000023", "0001692819-26-000025"),
]
REV = r"Operating revenues(?: \(Note \d+\))?"
OI = r"Operating (?:income|loss|income \(loss\))"
PTI = (r"(?:Net income \(loss\) before income taxes|Net income before income taxes|Income \(loss\) before income taxes|"
       r"Income before income taxes|Loss before income taxes)")
ONGO = r"Ongoing [Oo]perations Adjusted EBITDA\d?"
RET = r"Retail\d?"
NAME = "Vistra Corp."


def preferred(p, st, stop, cols):
    """The cumulative preferred dividends of each column: the statement's row, else the EPS note's Series A, B and C rows summed."""
    try:
        v, _ = row(p, "Cumulative dividends attributable to preferred stock", st, cols=cols, stop=stop)
        return v
    except AssertionError:
        pass
    tot = [0.0] * cols
    for s in ("A", "B", "C"):
        try:
            v, _ = row(p, f"Less cumulative dividends attributable to Series {s} Preferred Stock", stop, cols=cols)
            tot = [x + y for x, y in zip(tot, v)]
        except AssertionError:
            pass
    return tot


# ── the 10-K vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────
KSRC, KYEARS = {}, {}
for fy, acc in K.items():
    p = tenkp(acc)
    KSRC[fy] = source(acc, p, f"Vistra FY{fy} 10-K",
                      "the statements of consolidated income (operating revenues, operating income, income before income taxes, income "
                      "tax, net income attributable to the company, the preferred dividends, diluted shares and diluted EPS), the MD&A "
                      "results by segment (Retail's operating revenues), Item 1A and Item 1 (the business's own words: the mines, climate "
                      "change, emerging technologies, artificial intelligence), Item 5 and the equity note (the dividend)")
    i = line_at(p, "Weighted average shares of common stock outstanding:")
    st = max(j for j in range(i) if lines(p)[j].startswith("Operating revenues") and len(nums(lines(p)[j].split("|")[1:]) or []) == 3)
    rev, _ = row(p, REV, st, cols=3)
    oi, _ = row(p, OI, st, cols=3)
    pti, _ = row(p, PTI, st, cols=3)
    tax, _ = row(p, r"Income tax .*", st, cols=3)
    nia, _ = row(p, r"Net (?:income|loss|income \(loss\)) attributable to Vistra(?: Energy)?", st, cols=3)
    dil, _ = row(p, "Diluted", i, cols=3)
    eps, _ = row(p, "Diluted", i, cols=3, nth=1)
    pref = preferred(p, st, i, 3)
    # Retail's operating revenues: the MD&A results by segment (a header row starting 'Retail |', then the 'Operating revenues' row
    # whose last cell is the consolidated total), for the year and the year before
    segs = {}
    for n, y in enumerate((fy, fy - 1)):
        for j, x in enumerate(lines(p)[:st]):
            c = [y_.strip() for y_ in x.split("|")]
            if c[0] == "Operating revenues" and len(c) > 4 and any(lines(p)[k].startswith("Retail |") for k in range(max(0, j - 4), j)):
                v = nums(c[1:])
                if v and v[-1] == rev[n]:
                    CHECK.setdefault(p, []).append(x)
                    segs[y] = (v[0], v[-1])
                    break
        assert y in segs, (fy, y, "Retail's operating revenues in the MD&A")
    KYEARS[fy] = {y: {"revenue_m": rev[n], "oi_m": oi[n], "pretax_m": pti[n], "tax_m": -tax[n], "ni_attrib_m": nia[n],
                      "pref_m": -pref[n], "diluted_shares_m": round(dil[n] / 1e6, 6), "eps_diluted": eps[n],
                      "retail_rev_m": segs.get(y, (None,))[0]}
                  for n, y in enumerate((fy, fy - 1, fy - 2))}
    for y, v in KYEARS[fy].items():
        assert abs(round((v["ni_attrib_m"] - v["pref_m"]) / v["diluted_shares_m"], 2) - v["eps_diluted"]) <= 0.02, (fy, y)

# the earlier years the later 10-Ks carry keep their first statement (no restatement): asserted, against the FY2022 vintage too
OLDY = {int(y): v for y, v in OLD["history_vintages"][-1]["years"].items()}
assert OLD["history_vintages"][-1]["fy_label"] == "FY22"
for fy in (2023, 2024, 2025):
    for y in (fy - 1, fy - 2):
        prev = KYEARS[fy - 1][y] if fy - 1 in KYEARS and y in KYEARS[fy - 1] else OLDY.get(y)
        for k in ("revenue_m", "pretax_m", "eps_diluted", "diluted_shares_m"):
            assert KYEARS[fy][y][k] == prev[k], (fy, y, k, KYEARS[fy][y][k], prev[k], "a restated year needs its encoding first")

# the one-off tests (the AAPL FY2002 test and its mirror) on the items each Q4 release's consolidated Adjusted EBITDA reconciliation
# lists as one-offs, against the year's income before income taxes, as in 2019-2022: plant retirements, transition and merger,
# impairments, the NELP disposal loss, COVID-19, Winter Storm Uri, and three lines the 2023-2025 reconciliations add: the PJM capacity
# performance default impacts (Winter Storm Elliott), the ERP system implementation expenses (a project's cost: the WM reading) and
# insurance income (the Martin Lake and Moss Landing incidents' insurance recoveries, a benefit); the recurring lines (unrealized
# hedging results, the Tax Receivable Agreement, non-cash compensation, purchase accounting impacts, decommissioning-related activities
# (NDT results and ARO accretion), other) are left out
ONE_OFF = ["Generation plant retirement expenses", "Transition and merger expenses", "Impairment of long-lived assets",
           "Loss on disposal of investment in NELP", "COVID-19-related expenses(?: \\(c\\))?", "Winter Storm Uri(?: impacts)?(?: \\(.\\))?",
           "Impairment of long-lived and other assets", "PJM capacity performance default impacts(?: \\(.\\))?",
           "ERP system implementation expenses", "Insurance income(?: \\(.\\))?"]
Q4REL = {2023: "0001193125-24-049124", 2024: "0001193125-25-037636", 2025: "0001193125-26-073364"}
TESTS = {}
for fy, rel in Q4REL.items():
    p = relp(rel)
    t = [i for i, x in enumerate(lines(p)) if re.fullmatch(r"FOR THE YEAR ENDED DECEMBER 31, " + str(fy) + r"1?", x)]
    assert t, (fy, "the year's reconciliation")
    s = t[0]
    e = next(i for i in range(s, len(lines(p))) if lines(p)[i].startswith("Adjusted EBITDA |"))
    items, used = 0.0, []
    for pat in ONE_OFF:
        try:
            v, _ = row(p, pat, s, stop=e)
        except AssertionError:
            continue
        items += v[-1]
        used.append(f"{lines(p)[[i for i in range(s, e) if re.fullmatch(pat, lines(p)[i].split('|')[0].strip())][0]].split('|')[0].strip()} "
                    f"{v[-1]:+,.0f}")
    pti = KYEARS[fy][fy]["pretax_m"]
    loss = KYEARS[fy][fy]["eps_diluted"] <= 0
    distorted = (not loss) and items > pti
    TESTS[fy] = {"pretax_m": pti, "listed_charges_m": items, "listed_benefits_m": 0.0, "loss": loss, "distorted": distorted,
                 "kept": not loss and not distorted, "source": None,
                 "lines": "; ".join(used) + " (pre-tax $M, net, the Q4 release's consolidated Adjusted EBITDA reconciliation for the year)"}
    assert TESTS[fy]["kept"] and abs(items) * 2 < pti, (fy, "a year near the one-off tests needs its own reading first", items, pti)


# ── the 10-Ks' own words (durability and the live themes; text only) ──────────────────────────────────────────────────────────────


def sentence(p, start, must=None):
    for x in lines(p):
        k = x.find(start)
        if k >= 0:
            s = x[k:]
            m = re.search(r"\.(\s|$)", s)
            s = s[:m.start() + 1] if m else s
            if must is None or must in s:
                return quote(p, s)
    raise AssertionError((p, start))


WORDS = {}
for fy, acc in K.items():
    p = tenkp(acc)
    has = lambda s: any(s in x for x in lines(p))
    w = {"countercyclical_quote": sentence(p, "Our wholesale and retail businesses are to some extent countercyclical in nature"),
         "mines_quote": sentence(p, "We currently own and operate, or are in the process of reclaiming,"),
         "climate_quote": sentence(p, "GHG emissions from the combustion of fossil fuels, primarily by our coal"),
         "ev_quote": (sentence(p, "Some of these emerging technologies are") if has("Some of these emerging technologies are")
                      else sentence(p, "Emerging technologies such as", must="electric vehicles")),
         "cloud_quote": None,
         "crypto_quote": sentence(p, "Additionally, large-scale cryptocurrency mining")}
    assert "electric vehicles" in w["ev_quote"], fy
    # the AI words: the demand sentence where the 10-K has one (FY2024, FY2025), else the adoption risk (FY2023); and the generative AI
    # sentence on competition and change
    w["ai_quote"] = (sentence(p, "Multiple demand drivers such as emergence of large load data centers, including in response to")
                     if has("Multiple demand drivers such as emergence of large load data centers, including in response to")
                     else sentence(p, "As we adopt new technologies, like artificial intelligence (AI)"))
    w["genai_quote"] = (sentence(p, "Competitors may also incorporate emerging technology like generative AI")
                        if has("Competitors may also incorporate emerging technology like generative AI")
                        else sentence(p, "To grow and remain competitive, we will need to adapt to changes in available technology like generative AI"))
    for word in ("cloud", "e-commerce", "streaming", "offshore", "GLP-1", "obesity", "weight-loss"):
        assert not any(word.lower() in x.lower() for x in lines(p)), (fy, word, "a theme word the reading has not considered")
    assert sum(x.lower().count("cyclical") for x in lines(p)) == sum(x.lower().count("countercyclical") for x in lines(p)), fy
    WORDS[fy] = w

# ── the prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
PSRC, prints = {}, []
nine, nine_e = {}, {}
for fy, acc in Q3REL.items():          # the Q3 releases' nine-month columns (the Q3 2023 release is VS54 in the sheet)
    rp = relp(acc)
    rev, i_rev = row(rp, REV)
    oi, _ = row(rp, OI, i_rev)
    pti, _ = row(rp, PTI, i_rev)
    assert len(rev) == len(oi) == len(pti) == 4, (fy, rev)
    nine[fy] = {"rev": (rev[2], rev[3]), "oi": (oi[2], oi[3]), "pti": (pti[2], pti[3])}
    o, i_o = row(rp, ONGO)
    r_, _ = row(rp, RET, i_o)
    assert len(o) == 4 and len(r_) == 4, (fy, o, r_)
    nine_e[fy] = {"ongoing": (o[2], o[3]), "retail": (r_[2], r_[3])}
OLD_PRINTS = OLD["prints"]
rel_src = {s["accession"]: k for k, s in SOURCES.items()}

for qtr, rel, filing in PRINTS:
    q, fy = int(qtr[1]), int(qtr[3:])
    fp = tenkp(filing) if q == 4 else tenqp(filing)
    rp = relp(rel)
    day, rtime = published(rel)
    rid = source(rel, rp, f"Vistra {qtr} release (8-K of {day}, exhibit 99.1)",
                 "the condensed statements of consolidated income, the summary of financial results (Ongoing Operations and Retail "
                 "Adjusted EBITDA), the liquidity paragraph (cash), the guidance and its net income reconciliation")
    rel_src[rel] = rid
    if q == 4:
        fid = KSRC[fy]
    else:
        fid = source(filing, fp, f"Vistra {qtr} 10-Q",
                     "the condensed statements of consolidated income (diluted shares, diluted EPS, the preferred dividends); the equity "
                     "note (the declared quarterly dividend)")
    raw = {}
    if q in (1, 2, 3):
        rev, i_rev = row(rp, REV)
        oi, _ = row(rp, OI, i_rev)
        pti, _ = row(rp, PTI, i_rev)
        ncol = 2 if q == 1 else 4
        assert len(rev) == len(oi) == len(pti) == ncol, (qtr, rev, oi, pti)
        raw.update(rev_m=rev[0], rev_prior_m=rev[1], oi_m=oi[0], oi_prior_m=oi[1], pti_m=pti[0], pti_prior_m=pti[1])
        o, i_o = row(rp, ONGO)
        r_, _ = row(rp, RET, i_o)
        assert len(o) == ncol and len(r_) == ncol, (qtr, o, r_)
        raw.update(ongoing_m=o[0], ongoing_prior_m=o[1], retail_m=r_[0], retail_prior_m=r_[1])
        w = line_at(fp, "Weighted average shares of common stock outstanding:")
        dil, _ = row(fp, "Diluted", w)
        eps, _ = row(fp, "Diluted", w, nth=1)
        raw.update(eps_q=eps[0], eps_q_prior=eps[1], dil_sh_m=round(dil[0] / 1e6, 6))
        st = max(j for j in range(w) if lines(fp)[j].startswith("Operating revenues"))
        pr = preferred(fp, st, w, len(eps))
        raw["pref_q_m"] = -pr[0] + 0.0
        if q == 3:
            raw["pref_ytd_m"] = -pr[2] + 0.0
    else:                   # Q4: the year less the Q3 release's nine months, on both sides
        Y = KYEARS[fy]
        n9 = nine[fy]
        rev, _ = row(rp, REV, 0)
        oi, _ = row(rp, OI, 0)
        pti, _ = row(rp, PTI, 0)
        assert (rev[0], rev[1]) == (Y[fy]["revenue_m"], Y[fy - 1]["revenue_m"]) and (pti[0], pti[1]) == (Y[fy]["pretax_m"], Y[fy - 1]["pretax_m"]), qtr
        raw.update(rev_m=rev[0] - n9["rev"][0], rev_prior_m=rev[1] - n9["rev"][1], oi_m=oi[0] - n9["oi"][0], oi_prior_m=oi[1] - n9["oi"][1],
                   pti_m=pti[0] - n9["pti"][0], pti_prior_m=pti[1] - n9["pti"][1],
                   year_m={"rev": rev[:2], "oi": oi[:2], "pti": pti[:2]}, nine_m={k: list(v) for k, v in n9.items()})
        o, i_o = row(rp, ONGO)
        r_, _ = row(rp, RET, i_o)
        if len(o) == 2:     # the summary gives the years only (Q4 2023): the year less the Q3 release's nine months
            assert len(r_) == 2, (qtr, o, r_)
            e9 = nine_e[fy]
            raw.update(ongoing_m=o[0] - e9["ongoing"][0], ongoing_prior_m=o[1] - e9["ongoing"][1],
                       retail_m=r_[0] - e9["retail"][0], retail_prior_m=r_[1] - e9["retail"][1],
                       ebitda_year_m={"ongoing": o, "retail": r_}, ebitda_nine_m={k: list(v) for k, v in e9.items()})
        else:
            assert len(o) == 4 and len(r_) == 4, (qtr, o, r_)
            raw.update(ongoing_m=o[0], ongoing_prior_m=o[1], retail_m=r_[0], retail_prior_m=r_[1])
        raw.update(eps_q=None, eps_q_prior=None, dil_sh_m=Y[fy]["diluted_shares_m"])
        q3 = [x for x in OLD_PRINTS + prints if x["quarter"] == f"Q3 {fy}"][0]
        raw["pref_q_m"] = round(Y[fy]["pref_m"] - q3["raw"].get("pref_ytd_m", 0.0), 1) + 0.0
    c = [m for x in lines(rp) for m in re.findall(r"cash and cash equivalents of \$([\d,]+) million", x)]
    assert c, qtr
    s = [x for x in lines(rp) if f"cash and cash equivalents of ${c[0]} million" in x][0]
    k = s.find("total available liquidity")
    quote(rp, s[max(0, s.rfind("As of", 0, k)):s.find(f"${c[0]} million") + len(f"${c[0]} million")])
    raw["cash_m"] = float(c[0].replace(",", ""))
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, r: x / r * 100
    p = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": rid, "filing_source": fid,
         "release": day, "release_time": rtime, "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_prior_m"], raw["rev_m"])}
    gr = lambda a, b: round(round((b - a) / abs(a) * 100, 2), 1) if a else None
    p["retail_pct"] = gr(raw["retail_prior_m"], raw["retail_m"])
    p["gen_pct"] = gr(raw["ongoing_prior_m"] - raw["retail_prior_m"], raw["ongoing_m"] - raw["retail_m"])
    p["op_margin"] = round(m(raw["oi_m"], raw["rev_m"]), 2)
    p["op_margin_bp"] = round((m(raw["oi_m"], raw["rev_m"]) - m(raw["oi_prior_m"], raw["rev_prior_m"])) * 100, 1)
    p["pretax_margin"] = round(m(raw["pti_m"], raw["rev_m"]), 2)
    p["pretax_margin_bp"] = round((m(raw["pti_m"], raw["rev_m"]) - m(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1)
    # (the 10-Q's or 10-K's own date and time are not in the note: the builder states them only on dates the filing is public)
    if q == 4:
        p["figures_note"] = (f"the release's statements give the years only, so the quarter's revenue, operating income and income before "
                             f"income taxes are the year less the Q3 {fy} release's nine months on both sides"
                             + ("; so are its Ongoing Operations and Retail Adjusted EBITDA (the summary gives the years only)"
                                if "ebitda_year_m" in raw else "") + "; diluted shares are the year's, from the 10-K; no quarterly EPS is "
                             "published")
    nq, ny = (q % 4 + 1, fy + (1 if q == 4 else 0))
    p["next_print"] = f"the Q{nq} {ny} results"
    prints.append(p)

# ── the GAAP earnings guides (the guidance net income reconciliations) ────────────────────────────────────────────────────────────
GUIDE_RELS = [  # accession, the year, the reconciliation's title line (the consolidated net income's low and high are its last two)
    ("0001193125-23-271904", 2024, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2024 GUIDANCE2"),
    ("0001193125-24-049124", 2024, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2024 GUIDANCE1"),
    ("0001193125-24-133760", 2024, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2024 GUIDANCE1"),
    ("0001193125-24-196470", 2024, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2024 GUIDANCE1"),
    ("0001193125-24-252608", 2024, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2024 GUIDANCE1"),
    ("0001193125-24-252608", 2025, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2025 GUIDANCE1"),
    ("0001193125-25-037636", 2025, "NON-GAAP RECONCILIATIONS - 2025 GUIDANCE"),
    ("0001193125-25-114425", 2025, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2025 GUIDANCE1"),
    ("0001193125-25-174942", 2025, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2025 GUIDANCE1"),
    ("0001193125-25-268033", 2025, "VISTRA CORP. – NON-GAAP RECONCILIATIONS 2025 GUIDANCE1"),
    ("0001193125-25-268033", 2026, "VISTRA CORP. – NON-GAAP RECONCILIATIONS 2026 GUIDANCE1"),
    ("0001193125-26-073364", 2026, "NON-GAAP RECONCILIATIONS - 2026 GUIDANCE"),
    ("0001692819-26-000011", 2026, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2026 GUIDANCE1"),
    ("0001692819-26-000017", 2026, "VISTRA CORP. - NON-GAAP RECONCILIATIONS 2026 GUIDANCE1"),
    ("0001692819-26-000023", 2026, "NON-GAAP RECONCILIATIONS - 2026 GUIDANCE1"),
    ("0001692819-26-000023", 2027, "NON-GAAP RECONCILIATIONS - 2027 GUIDANCE1"),
]
GUIDE_NOTES = {  # the guides' own footnotes on what they leave out (text only; the guides are used as published: the pending-deal rule)
    ("0001193125-23-271904", 2024): "Initiated 2024 guidance ranges are for Vistra standalone, without any estimated impacts of Energy Harbor performance.",
    ("0001193125-24-049124", 2024): "2024 guidance ranges are for Vistra standalone, without any estimated impacts of Energy Harbor performance.",
}
ALL = OLD_PRINTS + prints
ni_guides = []
for acc, gfy, title in GUIDE_RELS:
    rp = relp(acc)
    day, _ = published(acc)
    sid = rel_src[acc]
    t = line_at(rp, title)
    hdr = lines(rp)[t + 2] if lines(rp)[t + 1].startswith("(Unaudited)") else lines(rp)[t + 1]
    assert "Consolidated" in hdr.replace(" ", ""), (acc, hdr)
    v, i = row(rp, r"Net (?:I|i)ncome(?: \(loss\))?", t, cols=6, stop=t + 6)
    CHECK.setdefault(rp, []).append(hdr)
    # the latest print whose 10-Q or 10-K is public on the guide's date: its diluted shares and quarterly preferred dividends
    lp = [x for x in ALL if SOURCES[x["filing_source"]]["published"] <= day][-1]
    lo, hi = v[4], v[5]
    g = {"fy": gfy, "published": day, "source": sid, "title": title, "kind": "ni_range", "ni_m": [lo, hi],
         "row": lines(rp)[i], "shares_print": lp["quarter"], "shares_m": lp["raw"]["dil_sh_m"], "pref_q_m": lp["raw"]["pref_q_m"],
         "shares_note": (f"the {lp['quarter']} {'10-K year' if lp['q'] == 4 else '10-Q quarter'}'s diluted weighted average shares, "
                         f"{lp['raw']['dil_sh_m']:.1f}M ({lp['filing_source']}), the latest 10-Q or 10-K public on the guide's date"),
         "loss": (lo + hi) / 2 - 4 * lp["raw"]["pref_q_m"] <= 0}
    if (acc, gfy) in GUIDE_NOTES:
        g["note"] = quote(rp, GUIDE_NOTES[(acc, gfy)])
    ni_guides.append(g)

# ── dividends: from 2024 the releases state no rate; each new quarterly rate from the first 10-Q or 10-K that states its declaration ─
MON = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                                   "November", "December"), 1)}
DIV_FILINGS = [K[2023], "0001692819-24-000033", "0001692819-24-000061", "0001692819-24-000069", K[2024], "0001692819-25-000035",
               "0001692819-25-000085", "0001692819-25-000094", K[2025], "0001692819-26-000014", "0001692819-26-000019",
               "0001692819-26-000025"]
dividends, last_rate = [], OLD["dividends"][-1]["per_share_q"]
fsrc = {SOURCES[k]["accession"]: k for k in SOURCES}
for acc in DIV_FILINGS:
    p = tenkp(acc) if acc in K.values() else tenqp(acc)
    decl = []
    for x in lines(p):
        for mt in re.finditer(r"In (\w+) (\d{4}), the Board declared a quarterly dividend of \$([\d.]+) per share(?: of common stock)?"
                              r"(?: that (?:was|will be) paid in \w+ \d{4})?\.", x):
            decl.append(((int(mt.group(2)), MON[mt.group(1)]), float(mt.group(3)), mt.group(0)))
    assert decl, acc
    when, rate, s = max(decl)
    if rate != last_rate:
        dividends.append({"published": SOURCES[fsrc[acc]]["published"], "source": fsrc[acc], "per_share_q": rate, "quote": quote(p, s)})
        last_rate = rate

# ── events (text only) ──────────────────────────────────────────────────────────────────────────────────────────────────────────
EH_PENDING = [e for e in OLD["events"] if e["kind"] == "pending_acquisition"][0]["source"]
EV = [  # accession, kind, exhibit, sentence, closes (for a completion: the pending event's own key)
    ("0001193125-24-049124", "buyback", "99", "Vistra’s Board of Directors authorized an additional $1.5 billion of share repurchases.", None),
    ("0001193125-24-062246", "completed_acquisition", "99.1",
     "Today, Vistra (NYSE: VST) announced that it has completed the acquisition of Energy Harbor Corp., growing its leading integrated "
     "zero-carbon generation and retail electricity business with the addition of approximately 4,000", EH_PENDING),
    ("0001193125-24-224221", "pending_acquisition", "99.1",
     "Transaction, consisting of the acquisition of the entire 15% equity interest in Vistra Vision currently owned by affiliates of "
     "Nuveen and Avenue, is expected to close on Dec. 31, 2024.", None),
    ("0001193125-25-037636", "completed_acquisition", "99",
     "Growing its ownership interest in nuclear by closing on an agreement to acquire the entire 15% minority interest in its Vistra "
     "Vision subsidiary, making Vistra the sole owner of its highly valuable, carbon-free assets.", "0001193125-24-224221"),
    ("0001193125-25-123660", "pending_acquisition", "99.1",
     "Transaction includes approximately 2,600 megawatts of modern natural gas generation assets at an attractive price of approximately "
     "$743/kW of capacity.", None),
    ("0001193125-25-253608", "completed_acquisition", "99.1",
     "Vistra Completes Acquisition of Seven Natural Gas", "0001193125-25-123660"),
    ("0001193125-26-002589", "pending_acquisition", "99.1",
     "Acquisition of Cogentrix includes ~5,500 megawatts of modern natural gas generation assets at an attractive purchase price, net of "
     "expected tax benefits, of approximately $730/kW of capacity.", None),
    ("0001140361-26-042013", "completed_acquisition", "99.1",
     "Vistra Completes Acquisition of Cogentrix Energy, Expanding Diverse Generation Fleet", "0001193125-26-002589"),
]
NOTE = {"buyback": "a repurchase authorization: text only (repurchases reach BASE through the diluted share count)",
        "pending_acquisition": "a pending acquisition: text until it closes (not in any figure before its completion)",
        "completed_acquisition": "a completed acquisition: in the figures as the filings state them from its completion, pro forma unused"}
events, ev_key = [], {}
for acc, kind, ex, s, closes in EV:
    day, _ = published(acc)
    pth = relp(acc) if ex == "99" else path(acc, f"EX-{ex}__*.rows.txt")
    if acc not in rel_src:
        rel_src[acc] = source(acc, pth, f"Vistra 8-K of {day} (exhibit {ex if ex != '99' else '99.1'})", "the announcement (text only)")
    sid = rel_src[acc]
    ev_key[acc] = sid
    e = {"published": day, "source": sid, "kind": kind, "quote": quote(pth, s), "note": NOTE[kind]}
    if closes:
        e["closes"] = closes if closes.startswith("VS") else ev_key[closes]
    events.append(e)

# ── the vintages with their model fields ────────────────────────────────────────────────────────────────────────────────────────
EPS_BASIS = ("GAAP diluted net income (loss) per weighted average share of common stock outstanding (after the cumulative preferred "
             "dividends, from the 2021 statement); Vistra publishes no per-share figure excluding one-offs (its non-GAAP measures are "
             "Adjusted EBITDA, Net Income from Ongoing Operations, which leaves out the Asset Closure segment's own results, and free "
             "cash flow)")
ALLY = {**{y: dict(v) for y, v in OLDY.items()}}
vintages = []
OLD_TESTS = OLD["history_vintages"][-1]["one_off_tests"]
for fy in (2023, 2024, 2025):
    yrs = {}
    for f in range(2019, fy + 1):
        src_fy = max([k for k in KYEARS if f in KYEARS[k] and k <= fy] or [None], key=lambda k: -1 if k is None else k)
        yrs[f] = dict(KYEARS[src_fy][f], from_vintage=src_fy) if src_fy else dict(OLDY[f])
    per = {}
    for y in (fy, fy - 1, fy - 2):
        v = KYEARS[fy][y]
        per[str(y)] = {"issuer": "Vistra Energy Corp.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": v["revenue_m"],
                       "net_income_m": v["ni_attrib_m"], "eps_diluted": v["eps_diluted"], "diluted_shares_m": v["diluted_shares_m"],
                       "eps_pro_forma": None}
    tests = {**{y: OLD_TESTS[y] for y in OLD_TESTS},
             **{str(y): dict(TESTS[y], source=rel_src[Q4REL[y]]) for y in TESTS if y <= fy}}
    norm_ = {str(y): yrs[y]["eps_diluted"] for y in yrs if tests[str(y)]["kept"]}
    excl = dict(OLD["history_vintages"][-1]["eps_excluded"])
    last = max(int(y) for y in norm_)
    L_ = yrs[last]
    rv = {str(y): round(yrs[y]["revenue_m"] / 1000, 3) for y in yrs}
    ret_now, ret_prev = KYEARS[fy][fy]["retail_rev_m"], KYEARS[fy][fy - 1]["retail_rev_m"]
    tot_now, tot_prev = KYEARS[fy][fy]["revenue_m"], KYEARS[fy][fy - 1]["revenue_m"]
    v = {"published": SOURCES[KSRC[fy]]["published"], "source": KSRC[fy], "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": per, "history_start": 2019, "eps_basis": EPS_BASIS,
         "history_start_note": OLD["history_vintages"][-1]["history_start_note"],
         "eps_normalized": norm_, "eps_excluded": excl, "one_off_tests": tests,
         "revenue_usd_b": rv, "diluted_shares_m": {str(y): yrs[y]["diluted_shares_m"] for y in yrs},
         "prev_fy_pretax_margin": round(yrs[fy]["pretax_m"] / yrs[fy]["revenue_m"] * 100, 2),
         "check_year": last, "check_pretax_margin": round(L_["pretax_m"] / L_["revenue_m"] * 100, 2),
         "tax_rate": round(L_["tax_m"] / L_["pretax_m"], 4),
         "groups": [["Retail", round(ret_now / 1000, 3), round((ret_now / ret_prev - 1) * 100, 1)],
                    ["Generation, corporate and eliminations", round((tot_now - ret_now) / 1000, 3),
                     round(((tot_now - ret_now) / (tot_prev - ret_prev) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy} operating revenues by segment (the {KSRC[fy]} MD&A results by segment: Retail, and the generation "
                          "segments, Asset Closure, Corporate and Other and the eliminations together; the prior year as this 10-K recasts it)"),
         "normalization": "GAAP diluted EPS (" + EPS_BASIS.split("; ", 1)[1] + ")",
         "revenue_note": f"operating revenues from FY2019 (each year from the latest 10-K that reports it, the {KSRC[fy]} vintage)",
         "shares_note": "diluted weighted average shares (each year's statement of consolidated income)",
         "years": {str(y): yrs[y] for y in yrs},
         "cloud_note": "no 10-K from FY2023 uses the word 'cloud' (asserted)"}
    v.update(WORDS[fy])
    vintages.append(v)

# ── assemble; the earlier facts must be unchanged ──────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = OLD["history_vintages"] + vintages
facts["prints"] = OLD["prints"] + prints
facts["ni_guides"] = OLD["ni_guides"] + ni_guides
facts["dividends"] = OLD["dividends"] + dividends
facts["events"] = OLD["events"] + events
facts["_doc_2026"] = ("Extended by retro/generators/vst/gen_vst_2426.py with 2024-2026 (retro/README.md, \"VST 2024-2026\"): the FY2023-FY2025 "
                      "10-K vintages, the 12 prints from Q4 2023 (each release with its 10-Q or 10-K, whose figures count from its own "
                      "date), the GAAP earnings guides, the declared dividends from the 10-Qs and 10-Ks, and the text-only events; every "
                      "earlier fact unchanged.")
for k in OLD:
    if k not in ("history_vintages", "prints", "ni_guides", "dividends", "events", "sources"):
        assert facts[k] == OLD[k], k
for k, s in OLD["sources"].items():
    assert SOURCES[k] == s, k
for k in ("history_vintages", "prints", "ni_guides", "dividends", "events"):
    assert facts[k][:len(OLD[k])] == OLD[k], k
for k in ("prints", "ni_guides", "dividends", "events"):
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), (k, "facts out of date order")

with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vst_2426.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: {len(SOURCES)} sources, {len(vintages)} new vintages, {len(prints)} prints, {len(ni_guides)} earnings guides, "
      f"{len(dividends)} dividends, {len(events)} events; earlier facts unchanged (sha256 {OLD_HASH[:12]} of the old sheet); "
      f"checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
for y, t in TESTS.items():
    print(f"FY{y}: EPS {KYEARS[y][y]['eps_diluted']:+.2f}, listed items {t['listed_charges_m']:+,.0f} vs pre-tax {t['pretax_m']:,.0f}: {t['lines']}")
for g in ni_guides:
    print(f"  guide FY{g['fy']} {g['published']} NI {g['ni_m']} shares {g['shares_print']} {g['shares_m']:.1f}M pref {g['pref_q_m']}")
for d in dividends:
    print("  dividend", d["published"], d["per_share_q"])
