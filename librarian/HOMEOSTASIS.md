# Local research homeostasis

The optional **Pandora-Research-Homeostasis** Windows task runs a local,
pinned copy of the Librarian. It is installed per user, without elevation
or a password. It runs on AC while the user is signed in, never wakes the
machine and skips overlapping launches. A missed trigger can start on
return. The scheduler limit is 20 minutes. The OS releases the cycle lock
on interruption. The next pass reports any unfinished stage.

## Controls

In a checkout containing this version run `python -m pandora homeostasis status`.
Use `pause`, `resume`, `pause-dream` or `resume-dream` instead of `status`.
From any checkout, create an empty file named STOP or STOP-DREAM in
`%LOCALAPPDATA%\Pandora\ResearchBody`. Remove that flag to resume.
A room in progress can finish but the stop check precedes promotion.
Disable the Windows task to stop launches. To uninstall, unregister only
the named task. The local reports and verified brain stay on disk.

Inspect `status.json` there for the snapshot, installed revision, due
pressures, last successes, errors, old tips, index locks, evidence flags,
uncovered links, comparison suggestions, open items and last 336 ticks.
Timestamps in last/retry are Unix seconds. A nonzero task exit means an
error, separate from a reported finding. Check `fault.json` for the last
uncaught failure. These local files can include worktree paths. Keep them
outside Git and do not send them to other services.

## What runs

- Every 30 minutes inspect disk, worktree registration and pending writes.
  Report tips older than seven days and index locks older than two hours.
  These signals cannot tell if a worker is finished. Never remove its files.
- A pulse starts at research-body in the three-layer genome. Only reachable
  service addresses can receive work. Each elapsed interval fills demand
  to one. Success resets that timer. An error retains demand with a two-hour
  retry delay. A new locally fetched main refreshes the public checks.
- Every two hours replay single question cuts, compare redundant pairs and
  suggest links from shared parts. Every four hours group public handoffs
  with Oppenheimer's evidence rules. Nightly cadence for the site is 24
  hours from its last pass. Inspect routes, relative links and fingerprints
  offline. Weekly, count debt states and repeated task failures. These are
  local review lists. No merges, edits of public records or automatic verdicts.
- From 22:00 to 06:00 rotate through four eligible worktrees per tick.
  Under 20 GiB free, connected storage recruits up to eight even by day
  and Dreamscape pauses. Use Pandora's existing NTFS verification for clean
  tracked results at least one hour old. Exclude genomes, links and recent
  changes. Stop between files after four minutes or 512 MiB per pass.
- Once per local night on AC, run one isolated Aurora Dream DNA round from
  seed 7319 plus the checkpoint index. The old tissue is copied into a
  disposable trial. The local hive designs terrain from finished scores.
  Live volume action remains inside the simulation. No external model,
  physical actuator, private trace or existing dream folder is used.
  A second process must reproduce the selected DNA, measurements and
  complete state before atomic replacement of `dream/verified.json`.
  Preserve the dated comparison even for a tie or loss. Archive growth
  beyond 128 MiB stops new trials for review. A disconnected study also
  inhibits rehearsal. No learned state is promoted to another creature.

## Install from a trusted commit

With Git, Python 3.13, NumPy and Node 22.17 or newer, run
`./librarian/install.ps1 -FirstNight YYYY-MM-DD` from PowerShell, replacing
the date with the first free evening. Check for other bookings first.
Use `-StageOnly` to export without registering. The installer uses committed
HEAD and the primary checkout's local Git database. It never fetches.
Reinstall deliberately to upgrade code. Public data comes from the current
local origin/main. The trigger starts a check immediately on installation.
A manual `python -I -S -B PATH_TO_WAKE.PY commission` runs one verified
round now and counts it against the current night. Use only outside other
reservations. The installed wake script also accepts the four controls
and status. No installation or maintenance runs on import.

## Replay

Run `python -B -S -m unittest librarian.test_homeostasis pandora.test_maintenance`
and `python -B -S -m pandora growth check`. A fixed-time test cuts the
storage contact without changing free space. Another preserves the prior
checkpoint under a forced verification failure. Changing the body can make
an old cut redundant. Recheck the actual contact before interpreting it.

## Historian during handoff review

Run `python -B -S -m pandora homeostasis review` from the checkout root.
It reads the last fetched origin/main locally. Add `--at HEAD` for this
branch. This calls the same handoffs function as the tick without running
maintenance. Updated installations store the result under
`results.handoffs.historian` in status.json. Existing pinned installations
stay unchanged. Set `PANDORA_HISTORIAN=0` in the reviewing process to skip
the addition. No new task, cadence, promotion or decision power.

Read reviewed links by looking up earlier and later in sources and
milestones. Dates refer to the log entries. Revision is an archive snapshot,
not a claim about first authorship. Compare both tree entries to the pinned
Git blob. A changed, absent or unavailable pin withholds its comparisons.
A shallow clone may also lack cards required by the underlying handoff job.
No inferred rename or merge history.

The first collection covers Life and HighLife. Each review scans committed
log names for new entries beginning with highlife, lwss or glider after
the time. Up to twenty newest candidates appear separately. A title never
supplies a verdict. To expand the collection, check the original public
research and its strongest control, add a path, archive blob and anchor to
`pandora/historian.py`, record the claim and counterexample, and extend
the [paired replay](../log/2026-12-18/2105-historian-review.md). Keep private or blind material out.
