# Batch BA, ETN, RTX, SIE, SU, AIR, RHM, ORLY, ADS, MBG: state of the coordinating session

Coordinator: session_01XUZFMhcTYeLeDyuxfFpUks, branch claude/loving-bell-8m4dqh. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **The owner's condition** (start once the other coordinators have finished): met on 2026-12-24 01:35 UTC, pull request 22, collection 1850d3ac7f, 155 stocks
  with models. DSV's place (151st) is empty until the owner answers a source question in the other chat.
- **Each finished range:** SCRATCH=<dir> chk.sh T RANGE BASE_REF, read its log, terms.sh T, then fin.sh (merge and push). Next range from the finished branch,
  with LATER_RANGES.md, T's LATER_POINTERS and the closing notes of the session before.
- **Index:** 100,911,642 bytes for 140,289 entries; GitHub refuses more than 104,857,600. This batch needs one entry per line instead of indented JSON
  (same content): one change to rebuild_index in retro/retro_tool.py at the final merge. Told to the owner on 2026-12-23.
- **Final step:** all_years_summary --check for the ten, index, remove retro/briefs, merge the collection branch if it moved, pull request into
  claude/peaceful-feynman-bldrsl, merge.

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|
| BA | 2008-2009 | session_01XUZFMnFeJFx619FtUstU8R | 12-24 01:36 | running |
| ETN | 2008-2009 | session_01XUZFMnJ5QHVaHYDBEug34S | 12-24 01:36 | running |
| RTX | 2008-2009 | session_01XUZFMkpK2KmGWYZNvQw6FU | 12-24 01:36 | running |
| SIE | 2008-2009 | session_01XUZFMmXvJnnBSCDGtbwY5R | 12-24 01:36 | running |
| SU | 2008-2009 | session_01XUZFMjTU7aoHanQ6Bgwyvt | 12-24 01:37 | running |
| AIR | 2008-2009 | session_01XUZFMjxnyjhCeY4ALoUT6X | 12-24 01:37 | running |
| RHM | 2008-2009 | session_01XUZFMisnZw2mph1rMqgzv8 | 12-24 01:37 | running |
| ORLY | 2008-2009 | session_01XUZFMkVkokJbs1Z4zqKVss | 12-24 01:37 | running |
| ADS | 2008-2009 | session_01XUZFMmxPEVXvMpkB7NBqC6 | 12-24 01:37 | running |
| MBG | 2008-2009 | session_01XUZFMhwfTcLkFQcTMokD68 | 12-24 01:37 | running |

## Decisions given to sessions

- 2026-12-24, SU (and AIR): the French register is not used. Read first-hand on 2026-12-24: fr.ftp.opendatasoft.com/robots.txt closes the whole
  host to every robot, and www.info-financiere.gouv.fr/robots.txt closes `/api/`. My briefs had named the register, and I had queried its `/api/`
  twice on 2026-12-23 before reading that line; both briefs are corrected. SU made one listing query and downloaded no file. Only the owner can
  make an exception; asked in the chat. SU reports the count of refused dates if it passes about 30 of 105. The merged SGO and OR series used the
  same file host: reported to the owner, not changed here.
