"""final_index.py REF BASE_REF OUT T...: the collection's index (BASE_REF) with every dated folder of the named tickers at REF, in retro_tool's own row
format and order. Existing entries of other tickers stay byte for byte. Prints counts, classes, tiers per ticker and the status lines."""
import collections, io, json, os, subprocess, sys, tarfile, tempfile
sys.path.insert(0, "retro"); import retro_tool as rt
ref, base, out, ts = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
raw = subprocess.run(["git", "archive", ref] + [f"staging/retrospective/{t}" for t in ts], capture_output=True, check=True).stdout
tarfile.open(fileobj=io.BytesIO(raw)).extractall(tmp, filter="data")
got = []; keep = rt.write_index
rt.ARCHIVE, rt.ROOT, rt.write_index = os.path.join(tmp, "staging/retrospective"), tmp, lambda r: got.extend(r)
rt.cmd_index()
old = json.loads(subprocess.run(["git", "show", f"{base}:staging/retrospective/index.json"], capture_output=True, check=True).stdout)["entries"]
rest = [e for e in old if e["ticker"] not in ts]; rows = sorted(rest + got, key=lambda e: e["path"])
assert [e for e in rows if e["ticker"] not in ts] == rest, "order of the existing entries would change"
rt.INDEX = out; keep(rows)
chk = json.load(open(out))["entries"]; assert chk == json.loads(json.dumps(rows))
print(f"{len(old)} entries before, {len(got)} new, {len(rows)} in all, {len({e['ticker'] for e in rows})} tickers, {os.path.getsize(out):,} bytes")
for t in ts:
    r = [e for e in got if e["ticker"] == t]; c = collections.Counter(e["price_state"] for e in r); k = collections.Counter(e["legacy_tier"] for e in r)
    if r: print(f"  *Status:* {t} {len(r)} weekly dates, {r[0]['as_of']} to {r[-1]['as_of']}. " + ", ".join(f"{x} {c[x]}" for x in ("CHEAP", "FAIR", "RICH")) + f" | {dict(k)} | no outcome {sum(e['outcome'] is None for e in r)}")
