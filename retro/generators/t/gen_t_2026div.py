#!/usr/bin/env python3
"""
Append AT&T's dividend declaration of 2026-12-14 to retro/facts/T.json (the T gap fill of 2026-12-29; retro/README.md, "T 2026 (gap fill)").

    python3 -I retro/generators/t/gen_t_2026div.py RELEASE_ROWS ACTIONS_ROWS CHECKLIST_OUT

RELEASE_ROWS   AT&T's release on PR Newswire (the page in RELEASE below), saved and converted with html2rows.py
ACTIONS_ROWS   the declaration history dividends.py reads (its RECORD page), saved and converted the same way
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

No 8-K carries the declaration. The rate, the payment date and the record date are read from the release's own sentences and must agree with the
row of the declaration history. The rate counts from the next session after the announcement, as in dividends.py. gen_t.py stops at
2026-12-11 and is unchanged: run this script after it. It refuses to run twice.
"""
from datetime import datetime
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from build_acn import load_series
from dividends import RECORD, date

FACTS = HERE.parents[1] / "facts" / "T.json"
RELEASE = "https://www.prnewswire.com/news-releases/att-declares-dividends-on-common-and-preferred-shares-302966829.html"
release_path, actions_path, check_out = sys.argv[1:4]


def lines(path):
    return [re.sub(r"\s+", " ", x).strip() for x in Path(path).read_text(encoding="utf-8").splitlines()]


def one(rows, pattern):
    hit = [m for m in (re.match(pattern, x) for x in rows) if m]
    assert len(hit) == 1, (pattern, len(hit))
    return hit[0]


R, A = lines(release_path), lines(actions_path)
stamp = one(R, r"(Dec 14, 2026), (\d\d):(\d\d) ET$")
told = one(R, r"DALLAS, (Dec\. 14, 2026) /PRNewswire/ -- (The board of directors of AT&T \(NYSE:T\) declared a quarterly dividend of "
              r"\$(\d\.\d{4}) per share on the Company's common shares\.)$")
paid = one(R, r"Dividends on the common stock and Series A and Series C preferred stock are payable on (Feb\. 1, 2027), to stockholders of "
              r"record of the respective shares at the close of business on (Jan\. 11, 2027)\.$")
one(R, "SOURCE AT&T$")
declared = date(told[1], "%b. %d, %Y")
rate = float(told[3])
row = one(A, r"(Declared|Paid) \| Quarterly \| 14 Dec 2026 \| ")
fields = row.string.split(" | ")[:8]
assert (date(fields[2]), date(fields[4])) == (declared, date(paid[1], "%b. %d, %Y")) == ("2026-12-14", "2027-02-01")
assert date(fields[3]) == date(paid[2], "%b. %d, %Y"), "ex-date and record date are one day under T+1 settlement"
assert float(fields[7].removesuffix("c")) / 100 == rate and fields[5] == "USD"
published = next(d for d in sorted(load_series("T")) if d > declared)
assert published == "2026-12-15"

raw = FACTS.read_text(encoding="utf-8")
F = json.loads(raw)
assert json.dumps(F, ensure_ascii=False, indent=2) + "\n" == raw, "the ledger's format differs"
sid = "Cash" + declared
if sid in F["sources"]:
    raise SystemExit(f"the declaration of {declared} is already in the ledger")
last = F["dividends"][-1]
assert last["declared"] == "2026-09-24" and last["quarterly"] == rate, "the rate differs from the one in force"

F["sources"][sid] = dict(
    title=f"AT&T common cash dividend declared {declared}", url=RECORD, published=published, cash_url=RELEASE,
    filed=f"released {declared} {stamp[2]}:{stamp[3]} ET (after the close)",
    supports="Common quarterly rate, next session after announcement. Rate, record date and payment date independently matched to AT&T's own release.")
F["dividends"].append(dict(published=published, source=sid, quarterly=rate, declared=declared, when="declared",
                           rows=[" | ".join(fields)], quote=told[2]))
FACTS.write_text(json.dumps(F, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
Path(check_out).write_text(json.dumps({release_path: [stamp[0], told[0], told[2], paid[0]], actions_path: [" | ".join(fields)]},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{sid}: ${rate} quarterly, counts from {published}")
