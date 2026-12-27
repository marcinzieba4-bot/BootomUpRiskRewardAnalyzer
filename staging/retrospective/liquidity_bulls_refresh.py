#!/usr/bin/env python3
"""
LiquidityBulls' daily refresh: new data, the signal, the backtest, the live journal and the site, in one command.

    python3 staging/retrospective/liquidity_bulls_refresh.py [--no-deploy]

Steps (each prints one line; the last line is the status the scheduled task reports):
  1. journal  restore staging/retrospective/live/liquiditybulls/ from the site's S3 copy if that copy is ahead
              (a previous run deployed but could not push); stop if the two disagree.
  2. fed      append new H.4.1 weeks and H.15 days (fed_data_update.py, run isolated on a fresh download folder);
              a failed download is reported and the run goes on with the data it has.
  3. engine   liquidity_bulls_state.py compute (prices from Yahoo, the v2 picks, the frozen monthly picks, the live
              book; about 10 minutes) and assemble (state.json, the CSVs, the append-only journal).
  4. site     liquidity_bulls_site.py --deploy (backs up every replaced object, uploads, invalidates CloudFront).
  5. check    the live feed must show the new market date.
  6. runs     one line in the journal's runs.csv, then that file is published on its own.
Last line: "LIQUIDITYBULLS OK — ..." or "FAILED: <step>: <error>". Nothing here changes a rule, a parameter or a
recorded journal line. AWS keys: AWS_Key / AWS_Pass. HINDSIGHT applies to the backtest (LIQUIDITY_BULLS.md).
"""
import csv
import datetime
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
JDIR = os.path.join(HERE, "live", "liquiditybulls")
JFILES = ("picks.csv", "nav.csv", "revisions.csv", "runs.csv")
BUCKET, KEY = "s3bucketmz", "veerock-site/static/discretionary-ai/liquiditybulls/data/journal"
FEED = "https://zembihf.xyz/data/discretionary-ai/liquiditybulls.json"
RUN_COLS = ["run_utc", "market_date", "h41_week", "position", "liquidity", "trend", "journal_days", "journal_new",
            "revisions", "picks_added", "models_newest", "models_fresh14", "fed", "status"]


class Fail(Exception):
    pass


def s3():
    import boto3
    return boto3.Session(aws_access_key_id=os.environ["AWS_Key"],
                         aws_secret_access_key=os.environ["AWS_Pass"]).client("s3")


def data_lines(text):
    return [l for l in text.splitlines() if l and not l.startswith("#")]


def restore():
    """Take the S3 copy of a journal file when the local one is a strict prefix of it; fail if they disagree."""
    c, took = s3(), []
    os.makedirs(JDIR, exist_ok=True)
    for f in ("picks.csv", "nav.csv", "revisions.csv"):
        try:
            remote = c.get_object(Bucket=BUCKET, Key=f"{KEY}/{f}")["Body"].read().decode()
        except c.exceptions.NoSuchKey:
            continue
        path = os.path.join(JDIR, f)
        local = open(path).read() if os.path.exists(path) else ""
        lr, rr = data_lines(local), data_lines(remote)
        if len(rr) > len(lr):
            if rr[:len(lr)] != lr:
                raise Fail(f"journal: {f} on S3 and in the checkout disagree before line {len(lr)}; nothing restored")
            open(path, "w").write(remote)
            took.append(f"{f} (+{len(rr) - len(lr)} lines)")
        elif lr[:len(rr)] != rr:
            raise Fail(f"journal: {f} in the checkout does not extend the S3 copy; check before running")
    return "journal: restored " + ", ".join(took) if took else "journal: checkout is current"


def run(cmd, timeout, label):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        tail = (p.stderr or p.stdout).strip().splitlines()[-6:]
        raise Fail(f"{label}: exit {p.returncode}: " + " | ".join(tail))
    return p.stdout.strip()


def publish_runs():
    """runs.csv is written after the site upload, so send it on its own (and refresh its CloudFront path)."""
    import boto3
    sess = boto3.Session(aws_access_key_id=os.environ["AWS_Key"], aws_secret_access_key=os.environ["AWS_Pass"])
    sess.client("s3").put_object(Bucket=BUCKET, Key=f"{KEY}/runs.csv", Body=open(os.path.join(JDIR, "runs.csv"), "rb").read(),
                                 ContentType="text/csv; charset=utf-8", CacheControl="public, max-age=300")
    sess.client("cloudfront").create_invalidation(DistributionId="E15IJW4438D21G", InvalidationBatch={
        "Paths": {"Quantity": 1, "Items": ["/discretionary-ai/liquiditybulls/data/journal/runs.csv"]},
        "CallerReference": f"lb-runs-{time.time():.0f}"})


def live_check(market):
    for _ in range(12):
        try:
            req = urllib.request.Request(f"{FEED}?t={int(time.time())}", headers={"User-Agent": "research-script/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                got = json.load(r)["asof"]["market"]
            if got == market:
                return f"check: live feed shows {market}"
        except Exception as ex:  # noqa: BLE001
            got = f"error {ex}"
        time.sleep(10)
    raise Fail(f"check: live feed shows {got}, expected {market}")


def main():
    deploy = "--no-deploy" not in sys.argv
    out = tempfile.mkdtemp(prefix="lb_refresh_")
    fed_msg, step = "not run", "start"
    try:
        step = "journal"
        print(restore() if deploy else "journal: not restored (--no-deploy)", flush=True)
        step = "fed"
        try:
            fed_msg = run([sys.executable, "-I", os.path.join(HERE, "fed_data_update.py"), tempfile.mkdtemp(prefix="fed_dl_")],
                          900, "fed")
        except (Fail, subprocess.TimeoutExpired) as ex:
            fed_msg = f"fed: not refreshed ({ex}); using the data on file"
        print(fed_msg, flush=True)
        step = "engine"
        run([sys.executable, os.path.join(HERE, "liquidity_bulls_state.py"), "compute", out], 3600, "engine compute")
        msg = run([sys.executable, os.path.join(HERE, "liquidity_bulls_state.py"), "assemble", out], 600, "engine assemble")
        print("engine: " + " / ".join(msg.splitlines()), flush=True)
        S = json.load(open(os.path.join(out, "state.json")))
        step = "site"
        msg = run([sys.executable, os.path.join(HERE, "liquidity_bulls_site.py"), out] + (["--deploy"] if deploy else []),
                  900, "site")
        print("site: " + msg.splitlines()[-1], flush=True)
        step = "check"
        print(live_check(S["asof"]["market"]) if deploy else "check: skipped (--no-deploy)", flush=True)
        status = "ok"
    except subprocess.TimeoutExpired as ex:
        status = f"FAILED: {step}: timeout after {ex.timeout} s"
    except Fail as ex:
        status = f"FAILED: {ex}"
    except Exception as ex:  # noqa: BLE001
        status = f"FAILED: {step}: {type(ex).__name__}: {ex}"
    S = json.load(open(os.path.join(out, "state.json"))) if os.path.exists(os.path.join(out, "state.json")) else None
    if S and S.get("live") is not None:
        G, L, M = S["signals"], S["live"], S.get("models") or {}
        new_runs = not os.path.exists(os.path.join(JDIR, "runs.csv"))
        with open(os.path.join(JDIR, "runs.csv"), "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=RUN_COLS)
            if new_runs:
                fh.write("# One line per refresh run (append-only).\n")
                w.writeheader()
            w.writerow({"run_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                        "market_date": S["asof"]["market"], "h41_week": S["asof"]["h41_week"], "position": G["position"],
                        "liquidity": G["liquidity"]["state"], "trend": G["trend"]["state"], "journal_days": L["days"],
                        "journal_new": L["new"], "revisions": L["revisions"], "picks_added": " ".join(L["added"]),
                        "models_newest": M.get("newest"), "models_fresh14": M.get("fresh14"), "fed": fed_msg[:160],
                        "status": "ok" if status == "ok" else status[:160]})
        if deploy:
            try:
                publish_runs()
            except Exception as ex:  # noqa: BLE001
                print(f"runs: runs.csv not published ({type(ex).__name__})")
    if status != "ok":
        print(status)
        sys.exit(1)
    G, L, M, T = S["signals"], S["live"], S["models"], S["signals"]["trend"]
    picks = ", ".join(x[0] for x in S["picks_today"])
    print(f"LIQUIDITYBULLS OK — market {S['asof']['market']}: {'IN the market' if G['position'] == 'IN' else 'in cash'} "
          f"(liquidity {G['liquidity']['state']}, c20 {G['liquidity']['c20']:+.2f}%; SPY {T['dist']:+.1f}% vs its 200-day); "
          f"live since {L['from']}: {L['since']:+.2f}% over {L['days']} days (+{L['new']} today, {L['revisions']} revisions); "
          f"picks added: {', '.join(L['added']) or 'none'}; book {S['live']['book_month']} bought {S['live']['book_entry']}; "
          f"models newest {M['newest']} ({M['fresh14']}/{M['n']} within 14 days); next picks from today's models: {picks}")


if __name__ == "__main__":
    main()
