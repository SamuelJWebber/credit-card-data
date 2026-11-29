# carddash handoff

Rewritten **2026-11-29** (Claude Code, WO-CREDIT-CARD-DATA-1). Read `CLAUDE.md` first for the rules, then this for
what is true now. **Rewrite this file at the end of every session, never append.** Under 150 lines.

## State

- The repo is `SamuelJWebber/credit-card-data` (public) and the site https://samueljwebber.github.io/credit-card-data/.
- **All 14 sources are `ok` again.** BEA was `golden_mismatch` (amber) from the 2026-11-26 04:07Z run (`6160e89`)
  through the 11-29 03:01Z run (`1c93497`). The live golden `bea_dpi_change_2026_04` expected +12.7; BEA's
  2026-11-25 release revised April's DPI change to -1.156 when it took in the Q2 wage census.
- **PR #4 and PR #5 (ChatGPT Codex, 11-28) were merged on 2026-11-29 with the owner's yes in session:**
  - #4 (`9cc43bf`): April is now fixture-only, and the live BEA golden is `bea_dpi_change_2026_01` = 217.8 (the October
    Historical Comparisons workbook, `pi1026-hist.xlsx`). `MIN_LIVE_AGE_MONTHS[("bea","M")]` went from 4 to 7. Its
    push run 46320428484 (`af3f8cd`, 22:59Z) recorded all 14 sources `ok`.
  - #5 (`a8a2a64`): the page and `docs/latest.txt` share one thesis verdict. A missing reading gives
    "insufficient data" (amber), never "Holds". All three readings exist today, so the page still says Holds.
- Before the merges, the merged tree passed 501 tests, `carddash check` gave 45 passed and 0 failed, and both replays
  (`checks/replays/bea_2026_11_25/replay.py`, `checks/replays/thesis_2026_11_28/replay.py`) exited 0.
- **FDIC 2026 Q3** (`2026-09-30`) loaded on 2026-11-25 (`362f444`).
- **The laptop branch `wip/paused-2026-11-10` is already on main.** Its 16 commits were rebased onto main on 11-21 as
  `cb42b47` to `0580507`, including the fail-closed `verify_g19.py` (`e307c1e`) and the no-run watchdog `watch.yml`
  (`f6c6f42`). Once the laptop is back, `git range-diff` it against main and delete it. Nothing waits on it.
- Review findings (`REVIEW.md`): every non-thesis finding is fixed on main. The owner rejected `credit-A-1` on
  2026-11-22 (no history rewrite). The thesis notes (`credit-B-5`, `B-6`, `B-7`) are dated analysis and stay as written.

## Not yet seen

- **The first SCHEDULED run after the merges** (cron 22:00 UTC; GitHub starts it late, usually 01:00-04:00 UTC).
  `git fetch origin main && git show origin/main:data/health.json` should show all 14 sources `ok`. Push runs do
  not count toward the two-green-runs measure. If BEA had stayed amber past 2026-12-03 04:07Z, the nightly would
  have opened a `source-attention` issue (`src/carddash/alerts.py`). Check on 12-04 that none is open.

## The G.19 routine (next release about Mon 2026-12-07, October data; the page says "around 2026-12-08")

1. Start only once the release has loaded: the newest `revolving_credit_sa,ALL_HOLDERS` row in `data/facts.csv` must
   read 2026-10-31 (it reads 2026-09-30 today).
2. `uv run python checks/verify_g19.py`: every G.19 golden against the Fed's current page. Expect about 12 checked,
   with May 2026 aged off.
3. `uv run python checks/verify_g19.py --provenance`: every G.19 golden against the dated page it cites (13 PASS).
4. For a FAIL on a live entry, `uv run python checks/verify_g19.py --rebase` prints a re-based candidate. It writes
   nothing. Read the number on the dated release page before pasting. There is no dry-run flag, and `--rebase`
   cannot be combined with `--provenance` (both exit 2).
- On main today, the default mode still prints FAIL for a revised fixture-only entry (`g19_revolving_sa_2026_05`,
  `_2026_06`, `g19_revolving_depository_2026_06`) and exits 1. That is an expected revision, not a broken golden.
  `carddash check --all` calls it REVISED. Branch `claude/work-orders-2026-11-29` fixes this (below).

## On the branch, waiting for the owner (WO-CREDIT-CARD-DATA-3)

`claude/work-orders-2026-11-29` holds: `verify_g19.py` grading a moved fixture-only entry as REVISED (exit 0, no
candidate, still counted as compared); `.github/workflows/g19.yml` (21:23 UTC on the 3rd to the 12th, `--rebase`
against the current page, one `g19-revision` issue while a live golden fails, writes nothing to the repo); tests for
both; AGENTS.md and CLAUDE.md updated for four workflows. It needs the owner's yes before it goes to main, then a
manual run with `open_issue=false`.

## Next, in order

1. Grade the first scheduled run after the merges (above).
2. WO-CREDIT-CARD-DATA-3: merge the branch with the owner's yes, then a manual g19.yml run.
3. WO-CREDIT-CARD-DATA-2: the G.19 routine above, after the December release.
4. Optional: a new dated thesis note superseding the 2026-09-11 note. That is the owner's call, not before Dec 14.

## Traps that have already cost time

- **`checks/verify_releases.py` runs `git fetch origin main` itself** (unless `--no-fetch`), then reads the local
  `origin/main`. It needs `gh` with Actions read.
- **Do not push while a refresh run is in flight.** Check the newest runs of `refresh.yml` first. A push to main that
  touches only `*.md`, `data/` or `docs/` starts no run; anything else does.
- Amber ends "success" in the Actions UI. Read `data/health.json`, not the green tick.
- Do not commit local `data/` CRLF churn or `docs/` PNGs on Windows; leave both directories to the Actions runner.
- Push as SamuelJWebber with `GH_TOKEN=$(gh auth token --user SamuelJWebber)` per command. Never `gh auth switch`.
- Never create anything under `User5017` (it would break the old redirects).
