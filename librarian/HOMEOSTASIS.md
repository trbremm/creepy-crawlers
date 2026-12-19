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

## Insight extraction

The reviewed-recall contact lets the research body request Insight on
the first powered tick after a local origin/main change or an installed
runtime change, and every 24 hours. The existing half-hour task handles
this. It skips extraction below 20 GiB, on battery, during a scheduled
Dreamscape lesson or while paused. A failure retries after two hours.

    python -m pandora homeostasis skills
    python -m pandora homeostasis skills eraser-events
    python -m pandora homeostasis pause-insight
    python -m pandora homeostasis resume-insight

The first command reports the scheduled snapshot and any separate
backfill. The second shows one study's dependencies and control scores.
STOP-INSIGHT in the state directory also pauses promotion. The manual
backfill command below runs on the installed revision, sharing the
maintenance lock. Run on AC with space for two short replays.

    python -I -S -B PATH_TO_WAKE.PY backfill

The local insight directory has latest.json for origin/main and
backfill.json for the installed revision. Each keeps only its last
successful result. A new process must reproduce the complete result
before replacement. Reports include revision IDs because a retained
report may describe an older snapshot. A failed or paused pass leaves
the previous file intact. No scheduled job commits, fetches, edits a
checkout or promotes a creature part.

Insight rebuilds the approved operations in the pinned installation.
It reads the public catalog, definition records and cited evidence
hashes from Git as data. It attempts bindings for authored and adapted
studies, checks for unpublished drafts and excludes layout-only records.
An ID with a manual entry is reported separately from replayed evidence.
A new consumer can reuse a supported output only with matching evidence
and compatible ports. A new family or changed supplier needs deliberate
review, a successful Insight grow and a new pinned installation. See
[Insight](../insight/README.md) for the controls.

## Learning from the remaining studies

On a new snapshot, runtime change or daily Insight pass, the installed
worker replays the original shelf first. It then examines every unmapped
study, including adapted instruments, inside the same two isolated workers.
Pause and resume with the existing Insight controls. Low space, battery,
a disconnected Insight contact and a scheduled dream still defer the job.

Run from a checkout with the learning code. The pinned task's
`librarian/wake.py` accepts the same actions directly with Python's
`-I -B -S` options.

```
python -m pandora homeostasis skills
python -m pandora homeostasis skills seam-meaning-query
python -m pandora homeostasis families seebug-truth
python -m pandora homeostasis recall seam-select AB A 0 4 7 2
python -m pandora homeostasis recall seam-meaning-query ordinary K 0 4 7 2
```

Try BA instead of AB or reverse instead of ordinary. The first number is
twice the initial two-bit eye state. Each following observation packs the
two current eyes and the touched side into three bits. A reply is the old
pair and the touched side. Three nulls mean no matching touch. These
are external examiners for public trials. They never steer a creature.

- **Comparison retrieval.** Hide direct contacts when ranking peers. Fit
  the choice of text fields on one set of query IDs and report top-three
  recovery on the remaining IDs. This is a fixed catalog split. Candidate
  documents and some comparison groups span both sets. Treat repeated
  passes as regressions. Withhold suggestions unless the selected mask
  beats both a rotated index and a parts-only search. A suggested peer
  does not add a contact.
- **Learning.** Only cited, digest-matched evidence with the required
  parts and pinned checkpoints can request the supplied position or event
  lesson. Fit a unique cue table to founder 11. Test it on founder 29
  before and after new edits, after restart, against reversed lessons and
  after a cut. Each pass checks the fixed panel and another panel generated
  from its epoch. A disagreement, ambiguous rule or failed control stops
  replacement. Old rules become inactive when evidence goes missing.
- **Consolidation.** Studies sharing a validated contract use one learned
  examiner per port. Group the remaining work by study kind and exact
  declared parts. Each study retains its own retrieval outcome and reason.
  These groups organize review without assuming a common mechanism.
  Learned examiners are partial capabilities. Only the original shelf
  contract can change full mapping counts. No public page, training
  checkpoint, board ticket or repository file is edited by a cycle.

The current report lives in `insight/latest.json` beneath the task state
directory. Its learning section stores the two cue tables, control counts,
pinned hashes, inactive tables and review groups. The worker uses the
installed version of the code. A new source family needs a reviewed
contract and installation. Previously saved backfills remain dated.

### Keeping recall after a recipe is verified

The selective position and relation recipes have their own append, motor
cut and restart checks. Verification removes a study from the unmapped
queue. On every pass the worker still tests the matching position or
event examiner against its separate evidence. See
`learning.verified_with_examiner` in the summary. Missing or conflicting
evidence disables recall even when the recipe is verified. The skills
command shows both the recipe control and the learned rule when present.
