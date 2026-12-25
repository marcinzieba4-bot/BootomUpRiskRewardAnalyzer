import json, os, random, re, sys, glob, time
sys.path[:0] = [os.environ["SCRATCH"]]; import fastrun as f; rt = f.rt
tax = json.load(open("retro/taxonomy_eras.json")); T = tax["anachronisms"]["terms"]; random.seed(int(sys.argv[1])); n = hits = 0; a = b = 0
for p in random.sample(sorted(glob.glob("staging/retrospective/*/20*/model.py")), 7):
    src = open(p, encoding="utf-8").read(); r = rt.load_model(os.path.dirname(p)); g = next(v for v in (r if isinstance(r, tuple) else (r,)) if isinstance(v, dict))
    for k in range(3):
        s = src
        if k: # plant six later names as written, in capitals, inside a longer word, in brackets
            for t in random.sample(T, 6): s += "\n# " + random.choice(["{}", "({})", "x{}", "{}s", "-{}", "'{}'"]).format(random.choice([str, str.upper, str.lower])(t["term"]))
        t0 = time.time(); x = f.full(g, s, tax); t1 = time.time(); y = f.quick(g, s, tax); a += t1 - t0; b += time.time() - t1
        assert x == y, (p, x, y); n += 1; hits += len(x[0])
print(n, "comparisons equal,", hits, f"errors found by both; full {a:.1f}s, quick {b:.2f}s")
