#!/usr/bin/env python3
"""Independent check only. Never supply XBRL or later filing data to the weekly builder."""
import argparse
from collections import Counter
import json
from pathlib import Path


FIELDS = dict(
    revenue=(1_000_000, ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues"]),
    op=(1_000_000, ["OperatingIncomeLoss"]),
    shares=(1_000_000, ["WeightedAverageNumberOfDilutedSharesOutstanding"]),
    diluted_eps=(1, ["IncomeLossFromContinuingOperationsPerDilutedShare", "EarningsPerShareDiluted"]),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("companyfacts", type=Path)
    parser.add_argument("--facts", type=Path, default=Path(__file__).resolve().parents[2] / "facts" / "TMUS.json")
    args = parser.parse_args()
    facts, sec = json.loads(args.facts.read_text()), json.loads(args.companyfacts.read_text())
    assert int(sec["cik"]) == 1283699
    gaap = sec["facts"]["us-gaap"]
    checked = Counter()
    for p in facts["prints"]:
        fy, q = p["fy"], p["q"]
        form = "10-K" if q == 4 else "10-Q"
        # The 2020 Q1 and Q2 10-Qs have 'FY' in the SEC fiscal-period field.
        # Match the issuer's first filing of this year's exact period, then
        # use its accession for both the current and prior columns throughout.
        end = f"{fy}-{q*3:02d}-{31 if q in (1, 4) else 30}"
        anchors = [row for row in gaap["OperatingIncomeLoss"]["units"]["USD"]
                   if row["end"] == end and row["form"] == form and row["fy"] == fy]
        accession = min(anchors, key=lambda x: x["filed"])["accn"]
        for prior, key in enumerate(("annual", "annual_prior") if q == 4 else ("current", "prior")):
            y = fy-prior
            start = f"{y}-01-01" if q == 4 else f"{y}-{q*3-2:02d}-01"
            for field, (scale, tags) in FIELDS.items():
                values = set()
                for tag in tags:
                    rows = next(iter(gaap[tag]["units"].values()))
                    values.update(row["val"]/scale for row in rows
                                  if (row.get("start"), row["end"], row["accn"]) ==
                                  (start, str(y) + end[4:], accession))
                    if values:
                        break
                assert values == {p[key][field]}, (p["quarter"], accession, key, field, p[key][field], values)
                checked[form] += 1
    print("Matched by original accession and period:", dict(checked))


if __name__ == "__main__":
    main()
