#!/usr/bin/env python3
"""Add scoped BAC earnings-call EPS evidence to seven filing-lag observations."""

import argparse
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo


def bridge_releases(facts, manifest, transcript_dir):
    with manifest.open(newline="", encoding="utf-8") as handle:
        calls = list(csv.DictReader(handle))
    existing_ranges = facts["provisional_ranges"] + facts["credit_unavailable_ranges"]
    by_date = {}
    for row in calls:
        year, quarter = int(row["fy"]), int(row["q"])
        call_date = dt.date.fromisoformat(row["call_date"])
        as_of_dates = row["as_of_dates"].split()
        credit_unavailable = row["prior_credit_unavailable"] == "true"
        path = transcript_dir / f"call-{year}Q{quarter}.txt"
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["transcript_sha256"]:
            raise ValueError(f"Transcript hash mismatch: {path}")
        text = raw.decode("utf-8")
        title = text.splitlines()[0]
        date_text = f"{call_date:%B} {call_date.day}, {call_date.year}"
        excerpt = row["eps_excerpt"]
        eps = re.findall(r"\$(\d+\.\d{2})\b", excerpt)
        if (f"Q{quarter} {year}" not in title or date_text not in title
                or "8:30 AM ET" not in title or row["call_time_et"] != "08:30"
                or len(eps) != 1 or text.count(excerpt) != 1):
            raise ValueError(f"Unexpected earnings call header or EPS excerpt: {path}")
        before_open = dt.datetime.fromisoformat(row["acceptance_utc"].replace("Z", "+00:00"))
        accepted_et = before_open.astimezone(ZoneInfo("America/New_York"))
        if accepted_et.date() != call_date or accepted_et.time() >= dt.time(8, 30):
            raise ValueError(f"Expected a same-morning earnings filing timestamp: {path}")
        source_id = f"BAC-CALL-EPS-{call_date:%Y%m%d}"
        if source_id in facts["sources"]:
            raise ValueError(f"Source already present: {source_id}")
        facts["sources"][source_id] = {
            "published": call_date.isoformat(),
            "url": row["pinned_transcript"],
            "title": title,
            "supports": f"Same-morning reported EPS of ${eps[0]} per share from the archived earnings call",
            "earnings_accession": row["accession"],
            "earnings_filing_accepted_utc": row["acceptance_utc"],
            "sha256": row["transcript_sha256"],
        }
        release = {
            "fy": year,
            "q": quarter,
            "quarter": f"Q{quarter} FY{year % 100:02d}",
            "published": call_date.isoformat(),
            "eps": float(eps[0]),
            "source": source_id,
            "source_kind": "earnings call",
            "prior_operating_quarter": row["prior_operating_quarter"],
        }
        range_key = "credit_unavailable_ranges" if credit_unavailable else "provisional_ranges"
        for date in as_of_dates:
            if date in by_date or any(lo <= date <= hi for lo, hi in existing_ranges):
                raise ValueError(f"EPS bridge date overlaps existing coverage: {date}")
            prior = next(p for p in reversed(facts["prints"])
                         if p["published"] <= date and (credit_unavailable or not p.get("credit_unavailable")))
            if (prior["quarter"] != release["prior_operating_quarter"]
                    or not prior["published"] < release["published"] <= date
                    or prior.get("credit_unavailable", False) != credit_unavailable):
                raise ValueError(f"Unexpected operating vintage for {date}: {prior['quarter']}")
            by_date[date] = release
            facts[range_key].append([date, date])
    if len(calls) != 5 or len(by_date) != 7:
        raise ValueError("Expected five earnings calls and seven previously open weeks")
    facts["filing_lag_releases"] = dict(sorted(by_date.items()))
    return facts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-facts", required=True, type=Path)
    parser.add_argument("--transcripts", required=True, type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("calls_eps_lag.csv"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    facts = json.loads(args.base_facts.read_text(encoding="utf-8"))
    combined = bridge_releases(facts, args.manifest, args.transcripts)
    args.output.write_text(json.dumps(combined, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(*combined["filing_lag_releases"])


if __name__ == "__main__":
    main()
