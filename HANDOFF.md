# carddash handoff

Rewritten **2026-12-08** (Claude Code, cloud session). Read `CLAUDE.md` first for the rules, then this for what is true now.
**Rewrite this file at the end of every session, never append.** Under 150 lines.

## State

- The repo is `SamuelJWebber/credit-card-data` (public) and the site https://samueljwebber.github.io/credit-card-data/.
- **All 14 sources `ok`** on every scheduled run since the PR merges of 2026-11-29 (the newest read: run 47741057938,
  2026-12-07 03:18Z). No issue is open. The weekly provenance run passed on 2026-12-08 01:55Z (GitHub started the
  Monday 12:17Z cron about 14 hours late).
- **BEA's amber is over.** It was `golden_mismatch` from 2026-11-26 04:07Z (BEA's 11-25 release revised April's DPI
  change from +12.7 to −1.16). PR #4 (`codex/bea-vintage-anchor`, merge `9cc43bf`, 11-29 22:55Z) made April
  fixture-only and put the live check on January 2026 (217.8, October workbook); the next run (`af3f8cd`, 22:59Z) had
  BEA `ok`. PR #5 (`a8a2a64`) gives the page and `latest.txt` one thesis verdict, and "insufficient data" when a
  reading is missing. Both were merged by the owner.
- FDIC 2026 Q3 loaded 11-25. The 16 commits of the laptop's `wip/paused-2026-11-10` have been on main since 11-21
  (`cb42b47` to `0580507`); that branch is not needed.
- All non-thesis Fable review findings (`REVIEW.md`) are fixed on main; `credit-A-1` (no history rewrite) was
  rejected by the owner 2026-11-22; the dated thesis notes (`credit-B-5`, `B-6`, `B-7`) are untouched by design.

## December 2026 G.19 (released 2026-12-07, data through October 2026)

Graded 2026-12-08 ~02:00Z from a cloud session against the Fed's pages (User-Agent `carddash/0.1.0`):

- `verify_g19.py` (current page, "December 7, 2026"): **12 checked (12 PASS, 0 FAIL), 1 aged off, 0 missing**,
  exit 0. The aged-off entry is `g19_revolving_sa_2026_05` (fixture-only; the page now starts at Aug 2026).
  PASS: revolving SA 2024 1297.0, Q4 2025 1324.3, Q1 2026 1338.2, Q2 2026 1354.4; card APR all accounts Q1 21.0,
  Q2 20.94; assessed interest Q1 21.52, Q2 22.15; revolving by holder Q4 2025 depository 1219.7, credit unions 88.3,
  finance companies 16.3; depository Jun 2026 1206.0.
- `verify_g19.py --provenance`: **13 checked (13 PASS, 0 FAIL)**, exit 0.
- So **no golden moved and nothing was re-based**; `checks/golden.yaml` is unchanged.
- Not yet seen at the time of writing: the first nightly run that loads October (the marker is the newest
  `revolving_credit_sa,ALL_HOLDERS` row in `data/facts.csv`, 2026-09-30 before it). Its `fred` status should stay
  `ok`, since FRED carries the same numbers; check `git show origin/main:data/health.json` after it.

## On branch `ccr-e080e833-vx3z9t` (not on main; waits for the owner's yes)

TASKS.md row 60 (workspace work order WO-CREDIT-CARD-DATA-3):

- `checks/verify_g19.py`: in the default and `--rebase` modes, a `check_live: false` entry the current page no longer
  matches prints `REVISED` (as `carddash check --all` does). It counts as compared, gets no re-based candidate, and
  does not fail the run. Count line: `N checked (P PASS, F FAIL, R REVISED), A aged off the page, M missing`.
  `--provenance` is unchanged (no REVISED: a cited page must state its number).
- `.github/workflows/g19.yml`: runs `verify_g19.py --rebase` at 21:23 UTC on the 3rd to the 12th of each month (G.19
  is out at 3 PM ET on about the fifth business day), opens or rewrites one `g19-revision` issue on failure with the
  candidates fenced in it, mentions the owner once, and closes it on the first passing run. Contents: read. Manual
  runs take `open_issue` (default true). Shaped and pinned like `provenance.yml`.
- Tests: three in `tests/test_verify_g19.py` (REVISED in both modes; the same entry live fails with one candidate;
  no REVISED under `--provenance`), one in `tests/test_workflow.py` for g19.yml, and `tests/test_docs.py` now refuses
  the old dry-run command anywhere in the docs, HANDOFF.md included.
- AGENTS.md says four workflows; CLAUDE.md lists the default mode beside `--provenance`.
- **To land it:** the owner's yes, then push to main when no refresh run is in flight (the push starts one), then
  `gh workflow run g19.yml -f open_issue=false` and read the log: 0 FAIL, 0 missing, exit 0.

## The G.19 routine (until g19.yml is on main)

After each release: `uv run python checks/verify_g19.py`, then `--provenance`. For a FAIL on a live entry,
`--rebase` prints a candidate (it writes nothing); read the number on the dated page it cites before pasting it, and
follow "G.19 revisions" under "Open items" in TASKS.md (fixture refresh, re-pinned newest-month strings). An entry
inside the revision window (`golden.MIN_LIVE_AGE_MONTHS`) becomes fixture-only instead. The script has no dry-run flag
(asking for one exits 2); `--rebase` only prints.

## Next, in order

1. Confirm the first nightly run after 2026-12-07 loads October G.19 data with `fred` `ok`.
2. The owner's call on the branch above (WO-CREDIT-CARD-DATA-3). The next release (about 2027-01-08) falls while the
   laptop is off; with g19.yml on main it is checked with no session.
3. Optional: a new dated thesis note superseding the 2026-09-11 note (`credit-B-5`, `B-6`, `B-7`).

## Needs the user

- A yes or no on landing g19.yml and the REVISED change (branch `ccr-e080e833-vx3z9t`).
- `credit-A-1`: decided 2026-11-22, no history rewrite.

## Reading the thesis watch

The HTML and text export use the same verdict. Any observed threshold failure breaks the thesis. A missing reading
makes the verdict "insufficient data" when every available reading passes.

## Traps that have already cost time

- **`checks/verify_releases.py` reads the LOCAL clone.** `git fetch` first.
- **Do not push while a run is in flight** (`gh run list -R SamuelJWebber/credit-card-data --limit 3`).
- Do not commit local `data/` CRLF churn or `docs/` PNGs on Windows; leave both directories to the Actions runner.
- Push as SamuelJWebber with `GH_TOKEN=$(gh auth token --user SamuelJWebber)` per command. Never `gh auth switch`.
- GitHub starts scheduled workflows late (the Monday provenance cron ran 14 hours late on 2026-12-07/08).
