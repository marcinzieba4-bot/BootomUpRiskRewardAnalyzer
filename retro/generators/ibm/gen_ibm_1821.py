#!/usr/bin/env python3
"""Extend retro/facts/IBM.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ibm.py, gen_ibm_1013.py and gen_ibm_1417.py (whose row readers it imports): each raw figure is read
from its own labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read.
From the FY2019 10-K and the Q3 2019 release the converted tables carry empty zero-width cells ('| ​'): rows are matched on the
line without them and recorded as the filing prints them. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py fetch 51143 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 10-K 10-K/A 8-K/A 10-Q

    python3 -I retro/generators/ibm/gen_ibm_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/IBM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ibm_1821.json

--facts-in is the 2008-2017 sheet gen_ibm_1417.py writes (default: retro/facts/IBM.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "IBM 2018-2021".
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "retro"))
import gen_ibm as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("IBM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "IBM.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
g1, mg = G.g1, (lambda x, r: round(x / r * 100 + 0.0, 2))
usd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
ZW = "​"


def clean(ln):
    """A row without the converter's empty zero-width cells (for matching and reading; the row is recorded as printed)."""
    return re.sub(r"\s*\|\s*" + ZW + r"(?=\s*\||\s*$)", "", ln).replace(ZW, "").strip()


class F(G.Filing):
    def __init__(self, acc, pattern="*.rows.txt", drop_xml=True):
        super().__init__(R, acc, pattern)
        if drop_xml:
            self.files = [x for x in self.files if "/XML__" not in x]
            self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in self.files)
            self.lines = self.text.split("\n")
        self.clines = [clean(x) for x in self.lines]

    def crow(self, regex, start=0, nth=0, stop=None):
        """The nth row at or after line `start` whose cleaned text matches; returns (raw row, cleaned row, numbers)."""
        hits = [i for i in range(start, stop or len(self.lines)) if re.match(regex, self.clines[i])]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        i = hits[nth]
        G.record(self.files, self.lines[i])
        return self.lines[i], self.clines[i], G.nums(self.clines[i])

    def cindex(self, regex, start=0):
        for i in range(start, len(self.clines)):
            if re.match(regex, self.clines[i]):
                return i
        raise AssertionError((self.acc, "marker not found", regex))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when, f"{t:%Y-%m-%d %H:%M}"


sources = {}
sid = {}


def add_source(key, acc, title, supports):
    n = f"IB{len(old['sources']) + len(sources) + 1}"
    day, when, _ = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title, "url": G.acc_url(acc), "supports": supports}
    sid[key] = n
    return n


# ── the 10-Ks (Exhibit 13, the annual report; Items 1 and 1A in the 10-K document) ───────────────────────────────────────────────
TENK = {2017: "0001047469-18-001117", 2018: "0001047469-19-000712", 2019: "0001558370-20-001334", 2020: "0001558370-21-001489"}
K = {fy: F(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
W = {fy: F(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"IBM FY{fy} 10-K (Exhibit 13, the annual report; Items 1 and 1A)",
               "history vintage: the " + ("five-year comparison of selected financial data, the " if fy < 2020 else "")
               + "statement of earnings, the segment reconciliation, the statement of cash flows; the 'why', the competitors, the "
               "cloud words and the live themes' words")


def five_year(fy):
    """{year: (diluted EPS from continuing operations, revenue $M, [header, revenue row, EPS row])} from the 10-K's five-year
    comparison (FY2017-FY2019; the FY2020 10-K has none)."""
    f = K[fy]
    i0 = max(i for i, c in enumerate(f.clines) if re.fullmatch(rf"For the year ended December 31: \| {fy}\*? \| {fy - 1} \| {fy - 2} \| "
                                                              rf"{fy - 3} \| {fy - 4}", c)
             and re.match(r"^Revenue( \| [\d,]+){5}$", f.clines[i + 1]))
    assert "Five-Year Comparison of Selected Financial Data" in "\n".join(f.clines[i0 - 12:i0]), fy
    hdr = f.lines[i0]
    G.record(f.files, hdr)
    rl, _, rv = f.crow(r"^Revenue( \| [\d,]+){5}$", i0)
    ia = f.cindex(r"^Assuming dilution:", i0)
    el, _, ev = f.crow(r"^Continuing operations \| \d", ia)
    assert len(ev) == 5 and len(rv) == 5, (fy, rl, el)
    return {fy - i: (ev[i], rv[i], [hdr, rl, el]) for i in range(5)}


FIVE = {fy: five_year(fy) for fy in TENK if fy < 2020}


def statement(fy):
    """The 10-K's consolidated statement of earnings (from FY2019 'Consolidated Income Statement'): {line: (row, [fy, fy-1, fy-2])}."""
    f = K[fy]
    i0 = max(i for i, c in enumerate(f.clines) if re.fullmatch(r"(\d+)?Consolidated (Statement of Earnings|Income Statement)", c))
    ih = f.cindex(rf"^For the year ended December 31: \|( Notes \|)? {fy} \| {fy - 1} \| {fy - 2}$", i0)
    assert ih - i0 < 10, fy
    G.record(f.files, f.lines[ih])
    out = {}
    for k, rx in {"rev": r"^Total revenue \|", "gp": r"^Gross profit \|",
                  "pti": r"^Income (from continuing operations )?before income taxes \|",
                  "tax": r"^Provision for( income taxes|/\(benefit from\) income taxes) \|", "eps": r"^Continuing operations \|",
                  "shares": r"^Assuming dilution \| [\d,]{11,}"}.items():
        ln, _, v = f.crow(rx, ih)
        assert len(v) == 3, (fy, k, ln)
        out[k] = (ln, v if k != "shares" else [x / 1e6 for x in v])
    return out


ST = {fy: statement(fy) for fy in TENK}
for fy in FIVE:                                     # the statement's revenue and EPS equal the five-year comparison's
    assert ST[fy]["rev"][1][0] == FIVE[fy][fy][1] and ST[fy]["eps"][1][0] == FIVE[fy][fy][0], fy
for fy in (2018, 2019):                             # each year as the earlier 10-K reports it, where they overlap
    for y, (e, r, _) in FIVE[fy].items():
        if y in FIVE[fy - 1]:
            assert (e, r) == FIVE[fy - 1][y][:2], (fy, y, e, r, FIVE[fy - 1][y])
for j, y in enumerate((2020, 2019, 2018)):          # the FY2020 statement's 2019 and 2018 equal the FY2019 10-K's
    if y < 2020:
        assert (ST[2020]["eps"][1][j], ST[2020]["rev"][1][j]) == FIVE[2019][y][:2], y
old_v = old["history_vintages"][-1]
assert old_v["fy_label"] == "FY16"
for y in range(2013, 2017):                         # the FY2017 10-K's earlier years equal the FY2016 vintage's
    assert FIVE[2017][y][0] == old_v["eps_normalized"][str(y)] and round(FIVE[2017][y][1] / 1000, 3) == old_v["revenue_usd_b"][str(y)], y


def cash(fy):
    f = K[fy]
    i0 = min(i for i, c in enumerate(f.clines) if re.match(r"^(\d+)?Consolidated Statement of Cash Flows($|International)", c))
    ol, _, ov = f.crow(r"^Net cash provided by operating activities( from continuing operations)? \| [\d,]+ \|", i0)
    pl, _, pv = f.crow(r"^Payments for (plant, rental machines and other property|property, plant and equipment) \|", i0)
    sl, _, sv = f.crow(r"^Investment in software \|", i0)
    bl, bc, _ = f.crow(r"^Common stock repurchases \|", i0)
    bv = G.nums(re.sub(r"\| —(?= \||$)", "| 0", bc))         # 2020: none (a dash is nil)
    return ol, ov, pl, pv, sl, sv, bl, bv


SEGS = {2017: ["Cognitive Solutions", "Global Business Services", "Technology Services & Cloud Platforms", "Systems", "Global Financing"],
        2018: ["Cognitive Solutions", "Global Business Services", "Technology Services & Cloud Platforms", "Systems", "Global Financing"],
        2019: ["Cloud & Cognitive Software", "Global Business Services", "Global Technology Services", "Systems", "Global Financing"],
        2020: ["Cloud & Cognitive Software", "Global Business Services", "Global Technology Services", "Systems", "Global Financing"]}


def groups(fy):
    """Segment revenues from the 10-K's segment revenue table ('Revenue | ...' under 'For the year ended December 31: ... Change')."""
    f = K[fy]
    out, rws = [], []
    for nm in SEGS[fy]:
        hits = [i for i, c in enumerate(f.clines) if re.match(rf"^{re.escape(nm)} \| \$?[\d,]{{5,}} \| \$?[\d,]{{5,}} \|", c)]
        assert hits, (fy, nm)
        i = hits[0]
        v = G.nums(f.clines[i])
        G.record(f.files, f.lines[i])
        out.append([nm, round(v[0] / 1000, 3), g1(v[1], v[0])])
        rws.append(f.lines[i])
    tot = sum(x[1] for x in out)
    assert 0.97 < tot / (ST[fy]["rev"][1][0] / 1000) < 1.01, (fy, tot, "the segment revenues are not the revenue table")
    return out, rws


# ── the one-off check (the AAPL FY2002 test and its mirror), each year from the latest 10-K by the vintage's date ──────────────────
# (a) the items the segment reconciliation shows outside the segments, net, the elimination of internal transactions left out (as the
# 2008-2017 batches read them), against the year's pre-tax income: from 2017 they run 24-87% of it, as the recurring amortization of
# acquired intangible assets and non-operating retirement-related costs grow, and never exceed it;
# (b) the items the filings list as one-time, after tax, against income from continuing operations: the U.S. tax reform charge ($5,475M
# in 2017, $5.84 a share; $2,037M in 2018, $2.23; 2019's $146M), and 2020's structural actions ($2.0 billion pre-tax, $1.84 a share,
# inside the segments) with the tax reform impacts' $(110)M; no year's listed one-offs exceed its income ──
MID = {2017: K[2017], 2018: K[2018], 2019: K[2019], 2020: K[2020]}
recons, recon_rows = [], {}
for fy, f in MID.items():
    i = max(i for i, c in enumerate(f.clines) if re.match(r"(?i)^pre-tax income( from continuing operations)?:?$", c))
    tl, tc, tv = f.crow(r"^Total (IBM [Cc]onsolidated [Pp]re-tax [Ii]ncome[^|]*|income from continuing operations, before tax|pre-tax income from "
                        r"continuing operations) \|", i)
    j = f.lines.index(tl, i)
    items = [0.0, 0.0, 0.0]
    rws = []
    for k in range(i + 1, j):
        c = f.clines[k]
        if not c or re.match(r"^(Total reportable segments|Elimination of internal transactions) \|", c):
            continue
        v = G.nums(re.sub(r"\| —(?= \||$)", "| 0", c))      # a dash is nil
        assert len(v) == 3, (fy, c)
        G.record(f.files, f.lines[k])
        rws.append(f.lines[k])
        items = [a + b for a, b in zip(items, v)]
    recon_rows[fy] = rws + [tl]
    recons += [(fy, str(fy - k), items[k], tv[k]) for k in range(3)]
for fy, y, items, pti in recons:
    assert abs(items) < pti, (y, items, pti)        # even every item outside the segments is under the year's pre-tax income
TAXK = {2017: (K[2017], "U.S. tax reform one-time charge | 5,475 | — | NM", 5475, 5.84),
        2018: (K[2018], "U.S. tax reform charge | 2,037 | 5,475 | NM", 2037, 2.23),
        2019: (K[2019], None, 146, None),
        2020: (K[2020], None, -110, 1.84)}
k17 = K[2017].quote("**Includes a one-time charge of $5.5 billion associated with the enactment of U.S. tax reform, or $5.84 of diluted "
                    "earnings per share in 2017.")
G.record(K[2017].files, [ln for ln in K[2017].lines if clean(ln) == "U.S. tax reform one-time charge | 5,475 | — | NM"][0])
k18 = K[2018].quote("Includes charges of $2.0 billion or $2.23 of diluted earnings per share in 2018 and $5.5 billion or $5.84 of diluted "
                    "earnings per share in 2017 associated with U.S. tax reform.")
k19 = [ln for ln in K[2019].lines if clean(ln) == "U.S. tax reform charge | 146 | 2,037 | (92.8)"]
assert k19
G.record(K[2019].files, k19[0])
k20 = K[2020].quote("Includes a $2.0 billion pre-tax charge for structural actions in the fourth quarter resulting in an impact to diluted "
                    "earnings per share from continuing operations of ($1.84).")
k20t = [ln for ln in K[2020].lines if clean(ln) == "U.S. tax reform impacts | (110) | 146 | NM"]
assert k20t
G.record(K[2020].files, k20t[0])
INC = {2017: 5758, 2018: 8723, 2019: 9435, 2020: 5501}     # income from continuing operations, $M (asserted below on the statements)
for y, inc in INC.items():
    assert round(ST[2020 if y >= 2018 else 2017]["pti"][1][2020 - y if y >= 2018 else 0] - ST[2020 if y >= 2018 else 2017]["tax"][1][2020 - y if y >= 2018 else 0]) == inc, y
EPS_CONT = {2017: 6.14, 2018: 9.51, 2019: 10.57, 2020: 6.13}
assert 5475 < INC[2017] and INC[2017] - 5475 == 283   # 2017: $283M short of the test
assert EPS_CONT[2017] / (EPS_CONT[2017] + 5.84) > 0.5 and EPS_CONT[2020] / (EPS_CONT[2020] + 1.84) > 0.5


def one_off_note(vfy):
    best = {}
    for fy, y, items, pti in recons:
        if fy <= vfy and int(y) >= 2015 and (y not in best or best[y][0] < fy):
            best[y] = (fy, items, pti)
    listed = {2017: "the U.S. tax reform one-time charge, $5,475M or $5.84 a share, against $5,758M of income from continuing "
                    "operations ($6.14 a share is 51% of the $11.98 without it; no filing prints that figure): $283M short of the test",
              2018: "the U.S. tax reform charge, $2,037M or $2.23 a share, against $8,723M",
              2019: "the U.S. tax reform charge, $146M, against $9,435M",
              2020: "the $2.0 billion pre-tax charge for structural actions (inside the segments), $1.84 a share, against $6.13 (77% of "
                    "the $7.97 without it), and the U.S. tax reform impacts' $(110)M"}
    return (f"no year of the history meets the AAPL FY2002 test or its mirror. The items each year's filings list as one-time: "
            + "; ".join(f"{y} {listed[y]}" for y in sorted(listed) if y <= vfy)
            + ". Every item each 10-K's segment reconciliation shows outside the segments (the amortization of acquired intangible "
            "assets, acquisition-related charges, non-operating retirement-related costs"
            + (", unallocated corporate amounts and, from the FY2019 10-K, other divested businesses and spin-off charges" if vfy >= 2019
               else " and unallocated corporate amounts") + "), net, is also under the year's pre-tax income ("
            + "; ".join(f"{y} {usd(best[y][1])} of {usd(best[y][2])}" for y in sorted(best)) + "), the amortization and "
            "retirement costs recurring every year")


# ── the vintages' words: the 'why' (no 10-K of FY2017-FY2020 calls a business cyclical), the competitors (OFFSHORE), the cloud, and
# the out-of-scope themes (ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV from 2020-01-01, CRYPTO from 2020-10-21) on the 10-K's words ──
model = {fy: ("The business model is dynamic, adapting to the continuously changing industry and economic environment, including the "
              "company's transformation into cloud and as-a-Service delivery models.") for fy in (2017, 2018)}
model[2019] = ("The business model is dynamic, adapting to the continuously changing industry and economic environment, including our "
               "shift to cloud delivery models.")
model[2020] = ("We are redefining our future as a hybrid cloud and AI company and have been making investments, both organic and "
               "inorganic, as well as shifting resources, embedding AI and cloud into our offerings while building new solutions and "
               "modernizing our existing platforms.")
risk = {2017: "Downturn in Economic Environment and Client Spending Budgets could impact the Company's Business: If overall demand for "
              "IBM's products and solutions decreases, whether due to general economic conditions or a shift in client buying patterns, "
              "the company's revenue and profit could be impacted.",
        2018: "Downturn in Economic Environment and Client Spending Budgets Could Impact the Company's Business: If overall demand for "
              "IBM's products and solutions decreases, whether due to general economic conditions or a shift in client buying patterns, "
              "the company's revenue and profit could be impacted.",
        2019: "Downturn in Economic Environment and Client Spending Budgets Could Impact the Company’s Business: If overall demand for "
              "IBM’s products and solutions decreases, whether due to general economic conditions or a shift in client buying "
              "patterns, the company’s revenue and profit could be impacted.",
        2020: "Downturn in Economic Environment and Client Spending Budgets Could Impact the Company’s Business: If overall demand for "
              "IBM’s products and solutions decreases, whether due to general economic conditions, including those associated with "
              "the COVID-19 pandemic, or a shift in client buying patterns, the company’s revenue and profit could be impacted."}
competitors = {
    2017: "The company competes with broad based competitors including: Accenture, Capgemini, DXC Technology (DXC), Fujitsu, Google and "
          "Microsoft; India-based service providers; the consulting practices of public accounting firms; and many companies that "
          "primarily focus on local markets or niche service areas.",
    2019: "We compete with broad based competitors including: Accenture, Capgemini, DXC Technology (DXC), Fujitsu; cloud services "
          "providers, such as Google and Microsoft; India-based service providers; the consulting practices of public accounting firms; "
          "and many companies that primarily focus on local markets or niche service areas.",
    2020: "We compete with broad-based competitors including: Accenture, Capgemini, DXC Technology (DXC), Fujitsu; cloud services "
          "providers; India-based service providers; the consulting practices of public accounting firms; and many companies that "
          "primarily focus on local markets or niche service areas."}
competitors[2018] = competitors[2017]
own = {2017: "The company's competitive advantages in these businesses comes from its ability to deliver integrated solutions that "
             "address clients' needs, leveraging cloud, automation and AI, its global reach and scale, a global delivery model, "
             "best-of-breed process and industry skills, extensive expertise in technology and innovation, services assets, and a strong "
             "set of relationships with clients and strategic business partners worldwide.",
       2018: "The company's competitive advantages in these businesses comes from its ability to design, implement, manage and support "
             "integrated solutions that address complex client needs across hybrid cloud environments, leveraging automation, AI, "
             "extensive expertise in technology and innovation, services assets, and a strong set of relationships with clients and "
             "strategic business partners worldwide.",
       2019: "Our competitive advantages in these businesses comes from our ability to design, implement, manage and support integrated "
             "solutions that address complex client needs across hybrid cloud environments.",
       2020: "The market contains a diverse set of competitors, with GTS the share leader. In Infrastructure & Cloud Services, our "
             "competitors include: Atos, DXC, Fujitsu, HCL, Infosys,Tata Consulting Services, Wipro and many companies that primarily "
             "focus on local markets or niche service areas."}
own_factor = {2017: "the global delivery model among IBM's services advantages: IBM runs global delivery itself",
              2018: "integrated solutions across hybrid cloud environments among IBM's services advantages",
              2019: "integrated solutions across hybrid cloud environments among IBM's services advantages",
              2020: "GTS the share leader in its market, by the 10-K's own words"}
rival_factor = {2017: "India-based service providers named among the services competitors",
                2018: "India-based service providers named among the services competitors",
                2019: "India-based service providers named among the services competitors",
                2020: "India-based service providers, and Infosys, Tata Consulting Services, Wipro and HCL by name, among the services "
                      "competitors"}
delivery = {2017: "Client adoption rates and viable economic models are less certain in the high-value, highly competitive, and "
                  "rapidly-growing segments, and new delivery models may unfavorably impact demand and profitability for our other "
                  "products or services."}
for fy in (2018, 2019, 2020):
    delivery[fy] = "Additionally, emerging business and delivery models may unfavorably impact demand and profitability for our other products or services."
alt = {fy: ("Also, alternative as-a-service providers are leveraging innovation in technology and service delivery both to compete with "
            "traditional providers and to offer new routes to market for server and storage systems. These alternative providers include "
            "Amazon, Google, Microsoft, and IBM's own cloud-based services.") for fy in (2017, 2018)}
for fy in (2019, 2020):
    alt[fy] = ("Also, alternative as-a-Service providers are leveraging innovation in technology and service delivery both to compete with "
               "traditional providers and to offer new routes to market for server and storage systems. These alternative providers "
               "include Amazon, Google, Microsoft, and IBM’s own cloud-based services.")
offering = {2017: "The IBM Cloud Platform offers leading-edge services to developers and IBM's Cloud Infrastructure-as-a-Service covers a "
                  "wide variety of workloads with high-quality performance.",
            2018: "IBM helps clients harness the power of their data through technologies like AI, analytics and blockchain; on a hybrid "
                  "cloud that connects data across traditional and new environments; with services that put a client's data and insight "
                  "to use in and for their business.",
            2019: "Red Hat, which provides the leading Linux operating system — Red Hat Enterprise Linux — and the leading hybrid "
                  "cloud platform — Red Hat OpenShift — is at the center of this transformational shift among clients.",
            2020: "Our hybrid cloud platform and AI technology and services capabilities support clients’ digital transformations and "
                  "help them engage with their customers and employees in new ways."}
climate = {2017: None}
for fy in (2018, 2019, 2020):
    climate[fy] = ("In addition, any widespread outbreak of an illness, pandemic or other local or global health issue, natural "
                   "disasters, climate change impacts, or uncertain political climates, international hostilities, or any terrorist "
                   "activities, could adversely affect customer demand, the company" + ("'s" if fy == 2018 else "’s")
                   + " operations and supply chain, and its ability to source and deliver products and services to its customers.")
blockchain = {2017: "Blockchain Solutions: IBM is working with clients and developers across multiple industries to use blockchain to "
                    "transform how business is done in areas such as banking and financial services and supply chain.",
              2018: "IBM helps clients harness the power of their data through technologies like AI, analytics and blockchain; on a hybrid "
                    "cloud that connects data across traditional and new environments; with services that put a client's data and insight "
                    "to use in and for their business.",
              2019: "It also includes product areas such as Cloud Paks, WebSphere distributed, analytics platform software such as DB2 "
                    "distributed, information integration, and enterprise content management, as well as IoT, Blockchain and AI/Watson "
                    "platforms.",
              2020: "IBM has been moving into areas, including those that incorporate or utilize hybrid cloud, artificial intelligence, "
                    "blockchain, IoT, quantum and other disruptive technologies"}
crypto = {2019: "the loss of access to critical data or systems through ransomware, crypto mining, destructive attacks or other means",
          2020: "the loss of access to critical data or systems through ransomware, crypto mining, destructive attacks or other means"}
theme_words = {}
for fy in TENK:
    w = W[fy]
    lo = w.text.lower()
    assert "cyclical" not in lo, (fy, "a 10-K that calls a business cyclical")
    for s in [model[fy], risk[fy], competitors[fy], own[fy], delivery[fy], alt[fy], offering[fy], blockchain[fy]] + \
             [x for x in (climate[fy], crypto.get(fy)) if x]:
        w.quote(s)
    for word in ("offshore", "off-shore", "e-commerce", "ecommerce", "streaming", "fossil", "oil and gas", "greenhouse",
                 "electric vehicle", "bitcoin", "digital currenc", "cryptocurrenc"):
        assert word not in lo, (fy, word)
    assert lo.count("climate change") == (0 if fy == 2017 else 1), fy
    assert lo.count("crypto") == (1 if fy >= 2019 else 0), fy
    theme_words[fy] = {
        "ECOMMERCE": f"the FY{fy} 10-K never uses the word e-commerce, and IBM sells no goods through physical retail, malls, grocery "
                     "or distribution",
        "STREAMING": f"the FY{fy} 10-K never uses the word streaming, and IBM owns no linear TV network or pay-TV bundle",
        "ENERGY_TRANSITION": (f"the FY{fy} 10-K names no greenhouse gas limit, fossil fuel or oil and gas"
                              + (f"; its one 'climate change' is a disruption to its own operations: '{climate[fy]}'" if climate[fy] else
                                 " and no climate change")
                              + "; IBM holds no oil, gas or coal reserves and no refining"),
        "EV": f"the FY{fy} 10-K never names electric vehicles, and IBM makes no ICE powertrains or auto parts and sells no fuel",
        "CRYPTO": (f"the FY{fy} 10-K names no digital currency or cryptocurrency"
                   + (f" (its one 'crypto' is a means of attack on IBM's systems: '{crypto[fy]}')" if fy in crypto else "")
                   + f", and its blockchain is IBM's own offering ('{blockchain[fy]}'); IBM runs no payments network, bank, exchange "
                     "or remittance business")}

# ── history vintages: each year from the latest filing by the vintage's 10-K that reports it, the ten fiscal years to the latest one;
# the years before the 10-K's five (FY2020: its statement's three) come from the latest earlier vintage ──
prev = copy.deepcopy(old["history_vintages"][-1])
vintages = []
for fy in TENK:
    src = sid[("10-K", fy)]
    yrs = FIVE[fy] if fy in FIVE else {fy - j: (ST[fy]["eps"][1][j], ST[fy]["rev"][1][j], None) for j in range(3)}
    eps, rev, esrc, sh, ssrc = {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        k = str(y)
        if y in yrs:
            eps[k], rev[k], esrc[k] = yrs[y][0], round(yrs[y][1] / 1000, 3), src
        else:
            eps[k], rev[k], esrc[k] = prev["eps_normalized"][k], prev["revenue_usd_b"][k], prev["eps_sources"][k]
        if fy - y <= 2:
            sh[k], ssrc[k] = round(ST[fy]["shares"][1][fy - y], 3), src
        else:
            sh[k], ssrc[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = ST[fy]
    rv, gv, ptv, tv = st["rev"][1], st["gp"][1], st["pti"][1], st["tax"][1]
    ol, ov, pl, pv, sl, sv, bl, bv = cash(fy)
    gr, grows = groups(fy)
    spans = []
    allsrc = {**old["sources"], **sources}
    for y in sorted(esrc):
        t = allsrc[esrc[y]]["title"].split(" (")[0].replace("IBM ", "the ")
        if spans and spans[-1][2] == t:
            spans[-1][1] = y
        else:
            spans.append([y, y, t])
    seam = ("; 2010-2014 from continuing operations as the FY2014 10-K restates them (the Microelectronics business discontinued), the "
            "years before with it, a seam as published; the revenue recognition standard of 2018 applied without restating earlier "
            "years, a seam as published" if fy >= 2018 else
            "; 2010-2014 from continuing operations as the FY2014 10-K restates them (the Microelectronics business discontinued), the "
            "years before with it, a seam as published")
    if fy == 2020:
        seam += "; the FY2020 10-K has no five-year comparison, so 2018-2020 come from its statement of earnings"
    v = {
        "published": sources[src]["published"], "sources": [src], "company": "International Business Machines Corporation",
        "exchange": "NYSE", "symbol": "IBM",
        "business_line": ("cognitive solutions (software), IT services (Global Business Services, Technology Services & Cloud "
                          "Platforms), systems and IT financing" if fy <= 2018 else
                          "cloud and cognitive software (Red Hat included), IT services (Global Business Services, Global Technology "
                          "Services), systems and IT financing"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": dict(eps), "eps_sources": esrc, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(esrc), "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": round(ptv[0] / rv[0] * 100, 2),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes "
                                  f"${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": round(ptv[0] / rv[0] * 100, 2),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${ptv[0]:,.0f}M / revenue ${rv[0]:,.0f}M",
        "tax_rate": round(tv[0] / ptv[0], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tv[0]:,.0f}M / pre-tax income ${ptv[0]:,.0f}M",
        "prev_fy_sales_growth": g1(rv[1], rv[0]), "gross_margin": round(gv[0] / rv[0] * 100, 2),
        "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                         + "; ".join(f"{a}-{b} {t}" if a != b else f"{a} {t}" for a, b, t in spans)
                         + seam + "); " + one_off_note(fy),
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE",
        "kind_text": "An IT services, software and systems company",
        "why": (f"'{model[fy]}' '{risk[fy]}' (the FY{fy} 10-K); no 10-K of FY2009-FY{fy} calls a business cyclical (the FY2008 10-K's "
                "'commoditizing and cyclical businesses' and the earlier 'cyclical transaction-based sales' are gone), so the kind is "
                "DURABLE (label only; the HON and UPS rule)"),
        "offshore": {"competitors": competitors[fy], "own_delivery": own[fy], "own_factor": own_factor[fy],
                     "rival_factor": rival_factor[fy], "doc": f"FY{fy} 10-K"},
        "cloud": {"risk_quote": delivery[fy], "competitor_quote": alt[fy], "offering": offering[fy], "competitor_name": "Amazon",
                  "doc": f"FY{fy} 10-K"},
        "theme_words": theme_words[fy],
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the 10-K's segment table)", "group_rows": grows,
        "fcf_b": round((ov[0] + pv[0] + sv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less payments for "
                    + ("plant, rental machines and other property" if "plant, rental" in pl else "property, plant and equipment")
                    + f" ${-pv[0]:,.0f}M and investment in software ${-sv[0]:,.0f}M (the statement of cash flows)",
        "cash_return_text": (f"common stock repurchases ${-bv[0]:,.0f}M in {fy} (the statement of cash flows)" if bv[0] else
                             f"no common stock repurchases in {fy} (the statement of cash flows; suspended at the Red Hat acquisition)"),
        "rows": {"revenue": st["rev"][0], "gross_profit": st["gp"][0], "pretax": st["pti"][0], "tax": st["tax"][0], "cfo": ol,
                 "capex": pl, "software": sl, "buyback": bl, "shares": st["shares"][0],
                 "five_year": FIVE[fy][fy][2] if fy in FIVE else [st["eps"][0]], "reconciliation": recon_rows[fy]},
    }
    vintages.append(v)
    prev = v

# ── the quarterly releases (8-K Item 2.02, the release with its comparative financial results); the revenue growth adjusting for
# currency (and, where the release states it only so, the divested businesses) as the release's highlights state it. Where a release
# states both (Q4 2019), the currency-only figure (the Q1 2014 reading). From Q1 2019 the releases report Global Technology Services and
# Global Business Services again (the year-ago quarter recast): Global Services is read on them; Software stays n/r ──
CUR, DIV = "currency", "currency and the divested businesses"
REL = [("Q4 2017", 2017, 4, "0001104659-18-002862", 4, 1, CUR, "Fourth-quarter revenue of $22.5 billion, up 4 percent (up 1 percent adjusting for currency)"),
       ("Q1 2018", 2018, 1, "0001104659-18-024512", 5, 0, CUR, "Revenue of $19.1 billion, up 5 percent (flat adjusting for currency)"),
       ("Q2 2018", 2018, 2, "0001104659-18-045757", 4, 2, CUR, "Revenue of $20.0 billion, up 4 percent (up 2 percent adjusting for currency)"),
       ("Q3 2018", 2018, 3, "0001104659-18-062295", -2, 0, CUR, "Revenue of $18.8 billion, down 2 percent (flat adjusting for currency)"),
       ("Q4 2018", 2018, 4, "0001104659-19-002755", -3, -1, CUR, "Revenue of $21.8 billion, down 3 percent (down 1 percent adjusting for currency)"),
       ("Q1 2019", 2019, 1, "0001104659-19-021671", -4.7, -0.9, CUR,
        "Revenue of $18.2 billion, down 4.7 percent (down 0.9 percent adjusting for currency)"),
       ("Q2 2019", 2019, 2, "0001558370-19-006130", -4.2, -1.6, CUR,
        "Revenue of $19.2 billion, down 4.2 percent (down 1.6 percent adjusting for currency)"),
       ("Q3 2019", 2019, 3, "0001558370-19-008923", -3.9, -0.6, DIV,
        "Revenue of $18.0 billion, down 3.9 percent (down 0.6 percent adjusting for divested businesses and currency)"),
       ("Q4 2019", 2019, 4, "0001558370-20-000200", 0.1, 1, CUR, "-- up 1 percent adjusting for currency"),
       ("Q1 2020", 2020, 1, "0001558370-20-004062", -3.4, 0.1, DIV,
        "Revenue of $17.6 billion, down 3.4 percent (up 0.1 percent adjusting for divested businesses and currency)"),
       ("Q2 2020", 2020, 2, "0001558370-20-008241", -5.4, -1.9, DIV,
        "Revenue of $18.1 billion, down 5.4 percent (down 1.9 percent adjusting for divested businesses and currency)"),
       ("Q3 2020", 2020, 3, "0001558370-20-011556", -2.6, -3.1, DIV,
        "Revenue of $17.6 billion, down 2.6 percent (down 3.1 percent adjusting for divested businesses and currency)"),
       ("Q4 2020", 2020, 4, "0001558370-21-000327", -6, -8, DIV,
        "Revenue of $20.4 billion, down 6 percent (down 8 percent adjusting for divested businesses and currency)"),
       ("Q1 2021", 2021, 1, "0001558370-21-004470", 1, -2, CUR, "Revenue of $17.7 billion, up 1 percent (down 2 percent adjusting for currency)"),
       ("Q2 2021", 2021, 2, "0001558370-21-009005", 3, 0, DIV,
        "Revenue of $18.7 billion, up 3 percent (flat adjusting for divested businesses and currency)"),
       ("Q3 2021", 2021, 3, "0001558370-21-013312", 0.3, -0.2, DIV,
        "Revenue of $17.6 billion, up 0.3 percent (down 0.2 percent adjusting for divested businesses and currency)")]
Q4_19_REV = "Revenue of $21.8 billion, up 0.1 percent"
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (mid-January)", 4: "Q1 print (mid-April)"}
GS_FROM = (2019, 1)
prints = []
for quarter, fy, q, acc, rep, cc, basis, sentence in REL:
    f = F(acc)
    day, when, acc_t = pub(acc)
    gs = (fy, q) >= GS_FROM
    src = add_source(("rel", quarter), acc, f"IBM {quarter} results (8-K Item 2.02, the release)",
                     f"{quarter}: revenue (and its growth adjusting for {basis}), "
                     + ("Global Technology Services and Global Business Services revenues, " if gs else "")
                     + "gross profit, income from continuing operations before income taxes, diluted EPS and shares"
                     + (", the full year" if q == 4 else "") + "; the full-year EPS expectation")
    i0 = f.cindex(r"^COMPARATIVE FINANCIAL RESULTS")
    i1 = min(i for i, c in enumerate(f.clines) if i > i0 and ("STATEMENT OF FINANCIAL POSITION" in c or "BALANCE SHEET" in c))
    rows, v = {}, {}
    keys = {"rev": r"^TOTAL REVENUE \|", "gp": r"^GROSS PROFIT \|"}
    if gs:
        keys.update({"gts": r"^Global Technology Services \| [\d,]+ \|", "gbs": r"^Global Business Services \| [\d,]+ \|"})
    else:
        assert not [c for c in f.clines[i0:i1] if re.match(r"^(Global Technology Services|Software) \| [\d,]+", c)], quarter
    for k, rx in keys.items():
        rows[k], _, v[k] = f.crow(rx, i0, stop=i1)
    # income before income taxes: one row, or the label split over two lines (from Q4 2019 'INCOME/(LOSS) FROM CONTINUING OPERATIONS')
    hit = [i for i in range(i0, i1) if re.match(r"^INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|", f.clines[i])]
    if hit:
        rows["pti"], _, v["pti"] = f.crow(r"^INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|", i0, stop=i1)
    else:
        j = next(i for i in range(i0, i1) if re.match(r"^BEFORE INCOME TAXES \| \(?[\d,]+\)? \|", f.clines[i]))
        assert re.fullmatch(r"INCOME(/\(LOSS\))? FROM CONTINUING OPERATIONS", f.clines[j - 1]), quarter
        rows["pti"] = f.lines[j - 1].strip() + " " + f.lines[j]
        G.record(f.files, f.lines[j - 1])
        G.record(f.files, f.lines[j])
        v["pti"] = G.nums(f.clines[j])
    rows["tax"], _, v["tax"] = f.crow(r"(?i)^Provision for[^|]*income taxes \|", i0, stop=i1)
    ie = next(i for i in range(i0, i1) if f.clines[i].upper().startswith("EARNINGS"))
    rows["eps"], ec, v["eps"] = f.crow(r"(?i)^(ASSUMING DILUTION |CONTINUING OPERATIONS )\| \(?\$?\(?\d+\.\d\d\)? \|", ie, stop=i1)
    if ec.upper().startswith("CONTINUING"):
        ix = f.clines.index(ec, ie)
        assert f.clines[ix - 1].upper().startswith("ASSUMING DILUTION"), quarter
    iw = next(i for i in range(i0, i1) if f.clines[i].upper().startswith("WEIGHTED-AVERAGE NUMBER"))
    rows["shares"], _, v["shares"] = f.crow(r"(?i)^ASSUMING DILUTION \| [\d,]+\.\d", iw, stop=i1)
    sentence = f.quote(sentence)
    if quarter == "Q4 2019":
        f.quote(Q4_19_REV)
        f.quote("-- up 3 percent adjusting for divested businesses and currency")
        sentence = f"{Q4_19_REV}; {sentence}"
    ccs = f"{abs(cc):g}"
    assert (cc == 0 and "flat" in sentence) or re.search(rf"(?<![\d.]){re.escape(ccs)}( percent|%|\))", sentence), (quarter, cc)
    raw = {"rev_m": v["rev"][0], "rev_prior_m": v["rev"][1],
           "gs_m": v["gts"][0] + v["gbs"][0] if gs else None, "gs_prior_m": v["gts"][1] + v["gbs"][1] if gs else None,
           "sw_m": None, "sw_prior_m": None,
           "gp_m": v["gp"][0], "gp_prior_m": v["gp"][1], "pti_m": v["pti"][0],
           "pti_prior_m": v["pti"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0],
           "rev_cc_pct": cc, "rev_pct_stated": rep}
    nd = 0 if float(rep).is_integer() else 1
    assert round(raw["rev_m"] / raw["rev_prior_m"] * 100 - 100, nd) == rep, (quarter, "the stated growth and the table differ")
    rel_time = (f"8-K accepted {acc_t} ET, after the close: counts from {day}, public before its open" if "after the close" in when
                else f"8-K accepted {acc_t} ET, before the open: counts from {day}")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": rel_time, "raw": raw,
         "rows": {k: rows[k] for k in ("gts", "gbs", "rev", "gp", "pti", "eps", "shares") if k in rows}, "rev_sentence": sentence,
         "cc_basis": basis,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": g1(raw["rev_prior_m"], raw["rev_m"]), "sales_cc_pct": float(cc),
         "gs_pct": g1(raw["gs_prior_m"], raw["gs_m"]) if gs else None, "sw_pct": None,
         "gm": mg(raw["gp_m"], raw["rev_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["rev_m"]) - mg(raw["gp_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["rev_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["rev_m"]) - mg(raw["pti_prior_m"], raw["rev_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"], "next_print": NEXT[q]}
    cc_txt = "flat" if cc == 0 else f"{cc:+g}%"
    p["sales_note"] = (f"revenue from continuing operations ${raw['rev_m']:,.0f}M vs ${raw['rev_prior_m']:,.0f}M a year earlier "
                       f"({rep:+g}% as reported, {cc_txt} adjusting for {basis}, the release)")
    p["seg_note"] = (f"Global Services (Global Technology Services plus Global Business Services, the year-ago quarter as the release "
                     f"recasts it) ${raw['gs_m']:,.0f}M vs ${raw['gs_prior_m']:,.0f}M; Software not reported (Cloud & Cognitive "
                     "Software is not the Software segment)" if gs else
                     "Global Services and Software not reported: the release's segments are Cognitive Solutions, Global Business "
                     "Services, Technology Services & Cloud Platforms, Systems and Global Financing")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), income before income taxes ${raw['pti_m']:,.0f}M, a "
                        f"{p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = (f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}" if raw["eps_q"] >= 0 else
                     f"diluted $({-raw['eps_q']:.2f}) vs ${raw['eps_q_prior']:.2f}") + " (continuing operations)"
    if q == 4:
        yr = {k: v[k][2] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
        yrp = {k: v[k][3] for k in ("rev", "gp", "pti", "tax", "eps", "shares")}
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["rev"] / 1000, 3),
            "diluted_shares_m": yr["shares"], "margin": mg(yr["pti"], yr["rev"]),
            "margin_note": f"FY{fy % 100:02d} income before income taxes ${yr['pti']:,.0f}M / revenue ${yr['rev']:,.0f}M ({quarter} release), "
                           "the pre-tax margin",
            "gross_margin": mg(yr["gp"], yr["rev"]), "tax_rate": round(yr["tax"] / yr["pti"], 4),
            "tax_note": f"FY{fy % 100:02d} provision for income taxes ${yr['tax']:,.0f}M / pre-tax income ${yr['pti']:,.0f}M ({quarter} release)",
            "sales_growth": g1(yrp["rev"], yr["rev"]),
            "note": f"the {quarter} release's full year: diluted EPS ${yr['eps']:.2f} from continuing operations, revenue "
                    f"${yr['rev']:,.0f}M, {yr['shares']:,.1f}M diluted shares (GAAP; the 10-K replaces them)"}
        if fy in FIVE:                                # the release's year equals its 10-K's
            assert (yr["eps"], yr["rev"]) == FIVE[fy][fy][:2], (quarter, yr, FIVE[fy][fy])
        else:
            assert (yr["eps"], yr["rev"]) == (ST[fy]["eps"][1][0], ST[fy]["rev"][1][0]), quarter
    prints.append(p)
yago = []
by_q = {p["quarter"]: p for p in old["prints"] + prints}
for p in prints:                     # the year-ago column against the year-ago release's own quarter (display)
    ya = by_q.get(f"Q{p['q']} {p['fy'] - 1}")
    if ya and abs(ya["raw"]["rev_m"] - p["raw"]["rev_prior_m"]) > 1:
        yago.append((p["quarter"], ya["raw"]["rev_m"], p["raw"]["rev_prior_m"]))

# ── EPS: no numeric GAAP figure for 2018-2021 in any filing (every GAAP expectation is 'at least' a figure, a one-sided bound, display
# only; the operating figures are never used). Two filings withdraw the year's expectation: the 7.01 8-K of 2019-08-02 (Red Hat: 'unable
# to provide ... diluted earnings per share') and the Q1 2020 release (COVID-19) ──
rel_acc = {x[0]: x[3] for x in REL}
B = [("cfo", "Q4 2017", "0001104659-18-003059", 2018, 11.70, "Q4 2017 CFO prepared remarks",
      "The company expects GAAP earnings per share from continuing operations for 2018 to be at least $11.70"),
     ("rel", "Q1 2018", None, 2018, 11.58, None, "The company expects GAAP diluted earnings per share of at least $11.58"),
     ("rel", "Q2 2018", None, 2018, 11.60, None, "and GAAP diluted earnings per share of at least $11.60"),
     ("rel", "Q3 2018", None, 2018, 11.60, None, "and GAAP diluted earnings per share of at least $11.60"),
     ("rel", "Q4 2018", None, 2019, 12.45, None, "The company expects GAAP diluted earnings per share of at least $12.45"),
     ("rel", "Q1 2019", None, 2019, 12.45, None, "The company continues to expect GAAP diluted earnings per share of at least $12.45"),
     ("rel", "Q2 2019", None, 2019, 12.45, None,
      "Through the second quarter, IBM remains on track to achieve GAAP diluted earnings per share of at least $12.45"),
     ("rel", "Q3 2019", None, 2019, 10.58, None, "IBM expects GAAP diluted earnings per share for the full year to be at least $10.58"),
     ("rel", "Q4 2019", None, 2020, 10.57, None, "The company expects GAAP diluted earnings per share of at least $10.57")]
add_source(("cfo", "Q4 2017"), "0001104659-18-003059", "IBM Q4 2017 CFO prepared remarks and 2018 expectations (8-K Item 7.01)",
           "the 2018 GAAP EPS expectation, 'at least $11.70' (a one-sided bound)")
bound_guides = []
for kind, quarter, acc, fy, b, doc, qt in B:
    s = sid[(kind, quarter)]
    t = F(acc or rel_acc[quarter])
    assert f"at least ${b:.2f}" in qt, (quarter, b)
    bound_guides.append({"fy": fy, "published": sources[s]["published"], "source": s, "doc": doc or f"{quarter} release", "bound": b,
                         "quote": t.quote(qt)})
wd19 = "0001558370-19-006914"
add_source(("wd", 2019), wd19, "IBM investor briefing on the Red Hat acquisition (8-K Item 7.01)",
           "the 2019 GAAP EPS expectation withdrawn: IBM is unable to provide it")
bound_withdrawals = [
    {"fy": 2019, "published": sources[sid[("wd", 2019)]]["published"], "source": sid[("wd", 2019)],
     "doc": "8-K of 2019-08-02 (Item 7.01, the Red Hat investor briefing)",
     "quote": F(wd19).quote("The company is unable to provide, without unreasonable efforts, certain forward-looking information as "
                            "determined by GAAP, including expectations for gross profit margin, pre-tax income, tax rate, net income, and "
                            "diluted earnings per share.")},
    {"fy": 2020, "published": sources[sid[("rel", "Q1 2020")]]["published"], "source": sid[("rel", "Q1 2020")],
     "doc": "Q1 2020 release",
     "quote": F(rel_acc["Q1 2020"]).quote("IBM is withdrawing its full-year 2020 guidance in light of the current COVID-19 crisis.")}]
# words, display only: 2021's revenue growth expectation ('expects to grow revenue'), no number (the ACN words rule)
revenue_words = []
for quarter, qt in [("Q4 2020", "The company expects to grow revenue for the full year 2021 based on the current foreign exchange rates."),
                    ("Q1 2021", "The company expects to grow revenue for the full year 2021 based on mid-April 2021 foreign exchange rates."),
                    ("Q2 2021", "The company expects to grow revenue for the full year 2021 based on mid-July 2021 foreign exchange rates.")]:
    s = sid[("rel", quarter)]
    revenue_words.append({"fy": 2021, "published": sources[s]["published"], "source": s, "doc": f"{quarter} release",
                          "quote": F(rel_acc[quarter]).quote(qt)})

# ── dividends: the quarterly rate from the first filing that states it (each Q1 10-Q's Subsequent Events note or its dividend note) ──
dividends = []
for acc, rate, qt in [
        ("0001104659-18-026178", 1.57, "Subsequent Events: On April 24, 2018, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.57 per common share"),
        ("0001104659-19-025328", 1.62, "Subsequent Events: On April 30, 2019, the company announced that the Board of Directors approved a "
                                       "quarterly dividend of $1.62 per common share"),
        ("0001558370-20-004491", 1.63, "On April 28, 2020, the company announced that the Board of Directors approved an increase in the "
                                       "quarterly dividend to $1.63 per common share."),
        ("0001558370-21-004922", 1.64, "On April 27, 2021, the company announced that the Board of Directors approved an increase in the "
                                       "quarterly dividend to $1.64 per common share.")]:
    t = F(acc)
    y = pub(acc)[0][:4]
    s = add_source(("div", acc), acc, f"IBM Q1 {y} 10-Q", "the quarterly dividend rate (Subsequent Events)")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t.quote(qt)}'"})

# ── the Kyndryl spin-off: one Kyndryl share for every five IBM shares (record date 2021-10-25, distributed after the close on
# 2021-11-03); Yahoo books it as a 1046:1000 split on 2021-11-04. It is a distribution, not a split (the SO, OKE, HON and WMB rule):
# from that date its factor is undone for the days before it and prices stay as traded; per-share facts are not restated, and the
# history keeps Kyndryl until a filing restates it. The 8-K of 2021-12-27 (Items 2.02 and 7.01, furnished: an investor relations article
# with unaudited recast 2019-2021 results) is not a vintage (text only) ──
kd = "0001104659-21-125064"
add_source(("kd", 2021), kd, "IBM 8-K (Item 8.01): the board's approval of the Kyndryl separation, its record and distribution dates",
           "the Kyndryl distribution: one Kyndryl share for every five IBM shares, record date 2021-10-25")
kdq = F(kd).quote("Once distributed, each holder of IBM common stock will receive one share of Kyndryl common stock for every five shares "
                  "of IBM common stock held on October 25, 2021, the record date for the distribution.")
kdq2 = F(kd).quote("The distribution is expected to occur after close of market on November 3, 2021.")
done = "0001558370-21-014643"
kdq3 = F(done).quote("The distribution was made in the amount of one share of Kyndryl common stock for every five shares of IBM common "
                     "stock (the “Distribution”) owned by IBM’s stockholders of record as of the close of business on "
                     "October 25, 2021.")
add_source(("kd", "done"), done, "IBM 8-K (Item 2.01): the completion of the Kyndryl spin-off",
           "the distribution made on 2021-11-03 (its unaudited pro forma statements unused)")
rec = "0001558370-21-017039"
F(rec).quote("Exhibit 7 of Exhibit 99.1 to this Form 8-K contains information that the Company has posted to its Investor Relations "
             "website (www.ibm.com/investor/) including recast historical financial data as adjusted for discontinued operations as well "
             "as recast segment data under the new segment structure.")
assert pub(rec)[0] == "2021-12-28"
distributions = [{
    "effective": "2021-11-04", "yahoo_factor": 1.046, "source": sid[("kd", 2021)], "kind": "spin-off",
    "note": (f"the spin-off of Kyndryl Holdings, Inc. (NYSE: KD): '{kdq}' '{kdq2}' (8-K accepted {pub(kd)[2]} ET, before the open, "
             f"{sid[('kd', 2021)]}); Yahoo books it as a 1046:1000 split on 2021-11-04, the first day the stock traded without Kyndryl; "
             "it is not a split, so from that date its factor is undone for the days before it and prices stay as traded (the window's "
             "days before it with Kyndryl, the SO Mirant, OKE ONE Gas, HON and WMB reading); per-share facts are not restated, and the "
             "history keeps Kyndryl until a filing restates it (none by the last built date: the 8-K of 2021-12-27's recast results "
             "are an unaudited investor relations article, furnished, not a vintage)")}]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for IBM retrospectives (retro/build_ibm.py): International Business Machines Corporation (NYSE: IBM). "
               "Generated by retro/generators/ibm/gen_ibm.py (2008-2009), gen_ibm_1013.py (2010-2013), gen_ibm_1417.py (2014-2017) and "
               "gen_ibm_1821.py (2018-2021) from the company's SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["bound_guides"] += bound_guides
new["bound_withdrawals"] = bound_withdrawals
new["revenue_words"] = revenue_words
new["dividends"] += dividends
new["distributions"] = distributions
new["price_basis"] = (old["price_basis"] + "; (IBM 2018-2021) that factor is now the 'distributions' record (the Kyndryl spin-off): "
                      "from 2021-11-04 it is undone for the days before it, so every price is as traded")
for k, v in old.items():
    if k in ("_doc", "price_basis"):
        continue
    if isinstance(v, list):
        if k == "distributions":
            assert v == [], k
            continue
        assert all(x in new[k] for x in v), (k, "an earlier fact changed")
    elif isinstance(v, dict) and k == "sources":
        assert all(new[k][i] == x for i, x in v.items()), k
    else:
        assert new[k] == v, k
for k in ("prints", "history_vintages", "bound_guides", "dividends", "restatements", "eps_guides"):
    assert new[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "IBM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_ibm_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(bound_guides)} bounds, +{len(bound_withdrawals)} withdrawals, "
      f"+{len(revenue_words)} revenue words, +{len(dividends)} dividends, +{len(distributions)} distribution, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["sales_cc_pct"], p["gs_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p["diluted_shares_m"], p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"], v["groups"])
for fy, y, items, pti in recons:
    print("recon", fy, y, items, pti, round(items / pti * 100, 1))
print("year-ago columns restated:", yago)
