# AGENTS.md — carddash (credit-card-data)

**Read `CLAUDE.md` in this directory before doing anything, and follow it.** It is the working agreement for
this project regardless of which assistant is running: the start/end ritual, the scope rule, the data
contracts, the fetcher contract, and the commands. `PLAN.md` holds the design; `TASKS.md` is the board.

Nothing here replaces CLAUDE.md. These few are repeated because they are the ones that cost a day when missed.

## The ritual

- **Start:** read `HANDOFF.md`, run `python -m uv run pytest`, report status before doing anything else.
  Open `TASKS.md` only for the task you are actually doing — at over 750 lines it is the archive as much as
  the board, and reading it end to end costs about 29,000 tokens before any work starts.
- **One bounded task per session**, with its pass condition written into `TASKS.md` before work starts.
- **End:** tests green, `git commit` with a plain message, `TASKS.md` updated, one-paragraph handoff.

## Scope

v1 scope only, as listed in `TASKS.md`. Do not add charts, sources, filters or features that are not on the
board — suggest them in the handoff instead. The board already carries 30-plus tasks queued past v1; this
rule is what stops the drift.

## Traps that have already cost time

- **Do not push while a scheduled run is in flight.** A push mid-run makes the runner's own `git push` a
  non-fast-forward. On 2026-09-12 that failed the job *after* tests and all fourteen sources had passed, threw
  the refresh commit away, and reset the two-green-runs count. Task 48 made the job rebase and retry, but still
  check `gh run list --limit 3` before pushing.
- **`checks/verify_releases.py` grades each run by the commit THAT run made**: since 2026-11-10 the bot commit
  carries `Run-Id` and `Run-Attempt` trailers, and older commits are matched by the refresh job's own window
  (REVIEW.md R2-1; the old 5-minute window credited a run with the next run's commit). It runs
  `git fetch origin main` itself, because a clone one commit behind reported a green run as "no bot commit found"
  and misled a reading twice.
- **The cron is `0 22 * * *` but GitHub runs scheduled jobs late** — from late October to 2026-11-09 they
  started between 00:55 and 03:25 UTC, most between 01:15 and 02:11. A run is usually not gradable until about
  03:30 UTC. Only `schedule` events count; a `workflow_dispatch` run cannot substitute. Amber shows as
  "success" in the Actions UI, which is why the job keeps a `source-attention` issue open while a source has
  been amber for a week, and a `refresh-failure` issue open while runs fail.
- **A local `carddash render` rewrites all 78 PNGs** because of a Windows/Ubuntu freetype difference that
  ping-pongs. `git status` showing every image modified is noise — leave `docs/` to the runner.
- **The SEC refuses any User-Agent containing a URL in parentheses.** Since 2026-11-09 every request sends
  `carddash/<version> <CARDDASH_CONTACT>` from `http.user_agent()`, and a test refuses any other User-Agent
  string in the code. Never add a second one.

## GitHub

The repo is `SamuelJWebber/credit-card-data` (moved from `User5017` on 2026-11-09; the old URLs redirect). Push as
**SamuelJWebber**, the account with the `workflow` scope, ideally via `GH_TOKEN=$(gh auth token --user SamuelJWebber)`.

Four workflows. `refresh.yml` (nightly, and on every push that touches code) is the only one that writes to the
repository. `provenance.yml` (Mondays 12:17 UTC) checks every golden against the document it cites, `watch.yml`
(daily 12:41 UTC) notices a night with no scheduled refresh run, and `g19.yml` (21:23 UTC on the 3rd to the 12th,
around each G.19 release) runs `checks/verify_g19.py --rebase` against the Fed's current page and keeps a
`g19-revision` issue open, with the re-based candidates in it, while a live golden fails; it never edits
`checks/golden.yaml`. All three only open or close an issue. Each issue mentions the owner once, when it opens.

After CLAUDE.md, read `HANDOFF.md` for what is true right now — and **rewrite HANDOFF.md before the session ends**, never append to it. It is the only channel Codex and Claude Code share.
