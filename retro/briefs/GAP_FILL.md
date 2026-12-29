# Gap fill to 2026-12-24, fifth batch: rules for the ten sessions (twenty stocks)

Temporary file of the coordinating session session_01XUZFMi7JdbHP9SLPwE6k2G (branch claude/kind-wright-3xdvsf); it leaves the repository
at the end. Your first message names your two tickers and your branch (`claude/gap5-<...>`). Treat each ticker on its own, one after the other: nothing
from one enters another. T below is the ticker you are working on.

**The task.** T's weekly retrospective stops at 2026-11-27. Extend it, unbroken, to 2026-12-24, the last trading day of the last complete week (BMW: to
2026-12-23, because Xetra is closed on the 24th), with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold,
window, EPS basis or engine changes. Fifty stocks were done the same way (all to 2026-12-24); use them as worked examples, for the method and the write-up only:
- no new fact: README parts "TMO 2026 (gap fill)" (line 43799), "AMD" (49239), "INTC" (48276);
- a new print: "ADBE 2026 (gap fill)" (50131, retro/generators/adbe/gen_adbe_fy26q4.py), "CRM" (28654);
- a dividend or a guide in an 8-K: "LLY" (26353), "UNH" (27566), "PFE" (12624), "LMT" (19368: a dividend an earlier build had missed).

Last built for all twenty: 2026-11-27. First Monday to build: 2026-11-30. Dates expected: 4 (2026-12-04, 12-11, 12-18, 12-24; BMW 12-23), unless T's own
earnings-week rule moves one. Times are ET.

| Session | T | EDGAR CIK | README section | Newest part from | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|
| 1 | AMGN | 318154 | 43839-44699 | 44517 | 8-K 12-21 09:04 (1.01, 7.01) |
| 1 | DOW | 1751788 | 51067-51419 | 51289 | none of 8-K, 10-Q, 10-K |
| 2 | AWK | 1410636 | 54389-55168 | 55016 | 8-K 11-30 16:27 (8.01) and 8-K/A 12-01 08:39; 425 12-16 16:47; 8-K 12-22 16:29 (8.01) |
| 2 | ETR | 65984 | 55169-56173 | 55971 | none of 8-K, 10-Q, 10-K |
| 3 | AXP | 4962 | 40591-41419 | 41247 | 8-Ks 12-03 08:32 (5.02, 7.01), 12-10 17:03 (5.04), 12-15 12:11 (7.01) |
| 3 | OKE | 1039684 | 34073-34949 | 34795 | none of 8-K, 10-Q, 10-K |
| 4 | TRGP | 1389170 | 33370-34072 | 33891 | 8-K 11-30 09:19 (1.01, 7.01, 8.01); 8-K 12-21 06:09 (1.01, 2.03); three 425s (11-30 twice, 12-21) |
| 4 | MMM | 66740 | 37488-38400 | 38232 | none at all |
| 5 | FANG | 1539838 | 32742-33369 | 33221 | 8-K accepted 12-11 18:58 (1.01, 2.03); 8-Ks 12-21 17:14 and 17:50 (8.01); 424B7 12-21; 13D/A 12-23 |
| 5 | WFC | 72971 | 41420-42491 | 42306 | none of 8-K, 10-Q, 10-K (many 424B2 and FWP) |
| 6 | HON | 773840 | 35707-36641 | 36407 | 8-K 11-30 07:09 (5.02, 7.01) |
| 6 | NEM | 1164727 | 30619-31407 | 31223 | none of 8-K, 10-Q, 10-K |
| 7 | EIX | 827052 | 56174-57089 | 56927 | 8-K 12-10 15:59 (5.02, 7.01) |
| 7 | PYPL | 1633917 | 38401-38931 | 38758 | none of 8-K, 10-Q, 10-K |
| 8 | VMC | 1396009 | 57090-57882 | 57737 | 8-K 12-11 07:05 (5.02, 7.01) |
| 8 | SBUX | 829224 | 53065-53976 | 53802 | none of 8-K, 10-Q, 10-K |
| 9 | IBM | 51143 | 46540-47380 | 47203 | S-3ASR 12-21 16:44 |
| 9 | WM | 823768 | 36642-37487 | 37310 | 8-K/A 12-11 16:01 (5.02) |
| 10 | BMW | none | 53977-54388 | 54259 | no SEC filer: its frozen source rule reads the reports only, never ad hoc or press releases; no report is due before 2027 |
| 10 | MRNA | 1682852 | 42492-42791 | 42640 | none of 8-K, 10-Q, 10-K |

The table points to filings to check; it is never a source. List every filing from the last built date (those accepted after its close) to
today, on every CIK T uses, and read each one except Forms 3, 4, 5, 144, 13F/G and structured-note supplements (424B2, FWP). If something in the
table is wrong, follow the README rule and say so. A filing that states no fact the model takes is recorded as "adds nothing", with the reason.
Also check that the last print in force was entered completely, its declared dividend included (LMT's was missed once).
**A merger, an acquisition, a spin-off or a large sale of shares** (AMGN, AWK, FANG, HON and TRGP may each have one in the gap): apply only what T's own section and method
r2 already say about deals, pro forma figures and guides. Pro forma statements are never a history. If the frozen rules say nothing for the case, keep the
reported figures, disclose it, and tell the coordinator; refuse the dates only where the rules require it.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding
dates" (from 133029), one or two of the gap-fill parts named above, and T's own section with its newest part in full; T's lines in
retro/TICKERS.md (`grep -n "\bT\b"`, cut to a readable width: some lines are very long).

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if no filing adds a fact). Then `build_<t>.py --weekly 2026-11-30 2026-12-27`.
Every earlier model must rebuild byte for byte; a change limited to a source description is allowed when a new vintage needs it (the AAPL case): say how
many files and why. If a `--weekly` range over the whole history gives other dates than the archive, rebuild from the folder dates instead. A new fact counts from
its acceptance time by the existing rules. If a frozen rule cannot carry a new filing, refuse the dates, record why and tell the coordinator. Never invent a rule.
Read one new model.py and report.txt per ticker from top to bottom: a fixed sentence in the builder can contradict a new quotation or the new prices.
Correct such words through a field on the new fact, so no other date changes; if the contradiction is in earlier models too, leave it and tell the
coordinator. A quotation must be a whole clause. Company events that change no reported figure or guided number (an executive's exit, a control
weakness, a lawsuit) are not inputs: record them under "adds nothing" and name the serious ones in the hand-over.
If T has a GATE.md that lists its dates or names its last one, extend it with the builder's own `--gate-md`.

**The one rule.** Nothing dated after an as-of date reaches that date's model. News you know from anywhere else than a fact's own dated filing is not
an input: not a web page, not the 2026 live models (`*_signal_model.py`), not data/business_profiles.json, not reports/. Do not open T's outcome.json,
SERIES.md or FINDINGS.md, or any other ticker's, before your models are built, checked and committed.

**Checks, all of them, none skipped:** verbatim.py; regression rebuild of every earlier date; `retro_tool.py run` on every new date (`--no-index`);
controls (alter one value of each new print, guide or vintage: exactly the dates from its release on change); firewall.py at the first day of the gap, at the day of
every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; a grep of earlier dates for the new figures. Read every hit.
If the gap has no new fact, there is nothing to control or verify word for word: say that instead of reporting a pass. If a tool does not support T's
builder, use the check its own section names and say so.
**Speed.** Cache T's symbol, ^GSPC and SPY with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts, and run the scans beside them. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies (a copy needs retro/, data/, scripts/ and T's folder).
Wait for running work in the foreground, a few minutes at a time; do not end your turn while something runs.

**Then, and only then, hindsight:** `retro_tool.py outcome` on the new dates, and on the former last date if it has no outcome.json, with completed closes to
2026-12-24 only (BMW 2026-12-23; drop any later or unfinished bar from the cache first; a date with no later close gets no file), and `retro_tool.py series T`.
Leave FINDINGS.md and all other earlier outcomes as they are.

**Files you may change:** T's facts, generator, builder (only where the new fact needs a field), models, GATE.md and SERIES.md; retro/README.md, one part
"### T 2026 (gap fill): ..." at the end of T's own section, with the section's status line, coverage table or last date if it names one; retro/taxonomy_eras.json only
if a new product or company name first appears (insert it beside T's existing entries, not at the end of the list). Not retro/TICKERS.md (put a note of
at most four lines per ticker in the body of that ticker's last commit under "TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared
tools or another ticker's files. Before each commit and each firewall run:
`git checkout -- staging/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or any branch but your own; claude/friendly-gauss-6izrjj is used by a daily job. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 1` (ten sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, your tickers' folders). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each ticker. No one is watching live: make judgement calls by the frozen rules and disclose them. Each ticker's last commit has the
subject "T gap fill DONE: ..." with the ticker in place of T (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). When both tickers are done,
send one message with send_message to session_01XUZFMi7JdbHP9SLPwE6k2G: last commit; then per ticker: dates built and refused; what each new filing added; price, class, tier and
Ratio B on each new date, and the EPP floor on 2026-12-24; what changed in the class or tier over the gap and why; the next dated event that will move the inputs; every
check with its result as printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
