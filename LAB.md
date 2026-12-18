# Local research queue

Use this for new coordinated assignments and deferred replacements. Keep sketches in the notebook, strategy in [ROADMAP.md](ROADMAP.md), and results in the experiment logs. Shared claims for [debt and verification](debt/README.md) still follow their own rules. The [research backlog](BACKLOG.md), [compiler plan](volumes/BACKLOG.md) and [rationality questions](rationality/BACKLOG.md) stay in place. Bring an idea into the queue when it needs coordination.

Claiming requires a [history review](librarian/INTAKE.md) for the exact public queue title.

## Look around

From any linked worktree with Python 3.10+ and Git, run

```powershell
python lab.py list
python lab.py ready --creature fly
python lab.py claimed
python lab.py blocked
python lab.py paths
```

Older branches can call `python PATH_TO_WORKTREE/lab.py list` from their own working directory. Git determines the shared database from the current directory. Separate clones have independent queues. No server or packages are required.

## Find a checkout and inspect changes

Run `git lab` for a summary of the current checkout against its upstream and the
local copy of `origin/main`. It never fetches. The two comparisons can differ
when a research branch has already been merged.

```powershell
git lab --trees fly
git lab --report claimed
git lab --report fly
git lab --report
git lab --experiments
git lab --experiments absent
git lab --experiments differs
git lab --check
git lab --details docs/fly
git lab --base HEAD walk
```

Use `--experiments` to see active claims and compare each resolved item's
evidence file with the base. Search by key, worker, path or result. A match
means the present file agrees with the base, allowing CRLF conversion.
An absent path or a difference deserves inspection before cleanup. Files may
have moved or changed since resolution. The queue records a path, so this
comparison cannot establish that every associated change was merged.

Paths are relative to the repository root. The check reads changed and untracked
files and compares their contents with the chosen commit. Details lists paths
that differ, are absent from that commit, or couldn't be checked. Matching
files may still have staged edits or mode changes. Review those with
`git diff --cached` and `git diff --summary` before deciding what to keep.

Start with `--report claimed` for current assignments. Search by worker, task
key, branch or path to narrow the scan. The full report runs Git status in
every registered checkout and can take several minutes. It opens the local
queue read-only, counts resolved items by path and flags claims whose paths
are no longer registered. Paths can be reused, so a past assignment alone
doesn't establish which commit contains its evidence.

- **merged** means the checkout's HEAD is reachable from the base. Squashes
  and cherry-picks can leave equivalent changes outside the base.
- **no remote ref** means no local remote-tracking ref contains that commit.
  Run `git fetch origin` to refresh your view. Deleted branches and stale refs
  can affect the result.
- **edits** includes staged, unstaged and untracked work. **unchecked** means
  status failed, timed out or the checkout is unavailable. Even a clean,
  merged tree may hold ignored files or needed evidence. Review before removal.

The alias is local to this clone and shared by its linked worktrees. It points
to the script in the checkout where you installed it. To install in a new
clone or after moving that checkout, run this from its root in PowerShell.

```powershell
$scriptPath = (Resolve-Path .\git_lab.py).Path.Replace('\', '/')
git config --local alias.lab ('!python "' + $scriptPath + '"')
```

You can also run `python git_lab.py` directly. Run `python -m unittest test_git_lab`
to check the helper in a temporary repository.

## Find a checkout and inspect changes

Run `git lab` for a summary of the current checkout against its upstream and the
local copy of `origin/main`. It never fetches. The two comparisons can differ
when a research branch has already been merged.

```powershell
git lab --trees fly
git lab --report claimed
git lab --report fly
git lab --report
git lab --experiments
git lab --experiments absent
git lab --experiments differs
git lab --check
git lab --details docs/fly
git lab --base HEAD walk
```

Use `--experiments` to see active claims and compare each resolved item's
evidence file with the base. Search by key, worker, path or result. A match
means the present file agrees with the base, allowing CRLF conversion.
An absent path or a difference deserves inspection before cleanup. Files may
have moved or changed since resolution. The queue records a path, so this
comparison cannot establish that every associated change was merged.

Paths are relative to the repository root. The check reads changed and untracked
files and compares their contents with the chosen commit. Details lists paths
that differ, are absent from that commit, or couldn't be checked. Matching
files may still have staged edits or mode changes. Review those with
`git diff --cached` and `git diff --summary` before deciding what to keep.

Start with `--report claimed` for current assignments. Search by worker, task
key, branch or path to narrow the scan. The full report runs Git status in
every registered checkout and can take several minutes. It opens the local
queue read-only, counts resolved items by path and flags claims whose paths
are no longer registered. Paths can be reused, so a past assignment alone
doesn't establish which commit contains its evidence.

- **merged** means the checkout's HEAD is reachable from the base. Squashes
  and cherry-picks can leave equivalent changes outside the base.
- **no remote ref** means no local remote-tracking ref contains that commit.
  Run `git fetch origin` to refresh your view. Deleted branches and stale refs
  can affect the result.
- **edits** includes staged, unstaged and untracked work. **unchecked** means
  status failed, timed out or the checkout is unavailable. Even a clean,
  merged tree may hold ignored files or needed evidence. Review before removal.

The alias is local to this clone and shared by its linked worktrees. It points
to the script in the checkout where you installed it. To install in a new
clone or after moving that checkout, run this from its root in PowerShell.

```powershell
$scriptPath = (Resolve-Path .\git_lab.py).Path.Replace('\', '/')
git config --local alias.lab ('!python "' + $scriptPath + '"')
```

You can also run `python git_lab.py` directly. Run `python -m unittest test_git_lab`
to check the helper in a temporary repository.

## Coordinate an experiment

Check existing keys and the scope of prior results first. Use one stable key per question or capability at a port. Give separate trials distinct keys if they can proceed independently. The following fictional example writes real records if run.

```powershell
python lab.py add cue-timing --title "Can the sensor preserve cue timing?" --creatures fly,bolt --port "pulse time in ticks" --observation "The steering gate reads a threshold detector. See the trial log." --test "Replay paired bright and dim cues" --retirement "Recover every held-out onset within one tick with the threshold disconnected"
python lab.py add flight-swap --title "Does timing transfer to flight?" --creatures fly --needs cue-timing --observation "Replay leaves feedback untested" --test "Swap only the detector in live flight" --retirement "Preserve all reference captures and rejections on fresh trials"
python lab.py depends-on cue-timing
python -m pandora history prepare "Can the sensor preserve cue timing?" --out "$env:TEMP/cue.json"
# Fill the responses before claiming. See librarian/INTAKE.md.
python lab.py claim cue-timing --worker fly-03 --history "$env:TEMP/cue.json"
python lab.py show cue-timing
python lab.py resolve cue-timing --evidence log/2026-12-13/cue-result.md
```

- Use a key or numeric ID. Creature names are comma-separated. Include source and consumer in the observation and specify which board the acceptance criteria cover.
- The supervisor can claim on behalf of a worker with `--worktree PATH`. Otherwise the worker claims from their own tree. Check the handoff with `show` and claim only once. A failed claim means stop and check ownership.
- Resolve after review using a real file relative to the assigned tree. From another tree supply the recorded `--worker`. The CLI checks ownership context and file existence. The reviewer checks the science. Resolution unblocks every dependent whose other prerequisites are resolved. If a negative result leaves a required capability missing, keep that capability open. Preserve the evidence in the log before removing a worktree.
- Use `edit KEY --needs A B` to replace the prerequisite list or `edit KEY --clear-needs` to remove it. Cycles are rejected. Use `edit KEY --creatures fly,bolt,spider` to record reuse. `depends-on KEY` lists direct consumers.
- For a handoff use `release KEY --reason "worker changed"`, then claim again. Claims never expire. For dormant ideas use `add ... --deferred` or `defer KEY --reason "waiting for hardware"`, then `resume KEY` when appropriate. Deferred items stay out of ready even after their dependencies resolve.

## Keep a copy

`python lab.py paths` prints the database, generated Markdown view and portable SQL dump, in that order. All live under the common Git directory in `lab/`, outside Git history. Writes refresh both views and keep the preceding database state in `previous.sql`. Run `python lab.py export` to refresh the views after interruption. Treat exports as local because they include worktree paths.

Run `python lab.py backup` for an integrity-checked SQLite snapshot. Copy that file or `queue.sql` outside the repository for independent storage. To test a SQL restore in a fresh directory with a copy of the dump, run

```powershell
python -c "import sqlite3, pathlib; db=sqlite3.connect('restored.sqlite3'); db.executescript(pathlib.Path('queue.sql').read_text(encoding='utf8')); print(db.execute('PRAGMA integrity_check').fetchone()); db.close()"
```

For recovery, pause all writers, preserve the current lab folder, and place the verified backup or restored file as `queue.sqlite3` in a fresh lab folder. Run `python lab.py export` and check `claimed` for obsolete paths.

`python -m unittest -v test_lab` exercises two temporary Git worktrees and leaves the live queue alone.
