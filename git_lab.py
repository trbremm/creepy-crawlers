"""Read-only Git overview for the linked research worktrees."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3
import hashlib
import os
from pathlib import Path
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args])


def line(*args):
    return os.fsdecode(git(*args)).rstrip("\n")


def worktrees():
    for record in git("worktree", "list", "--porcelain", "-z").split(b"\0\0"):
        if record:
            yield dict(os.fsdecode(field).partition(" ")[::2]
                       for field in record.split(b"\0"))


def changes(paths):
    fields = iter(git("--literal-pathspecs", "status", "--porcelain=v1", "-z", "-uall", "--", *paths).split(b"\0"))
    for entry in fields:
        if entry:
            status = entry[:2].decode("ascii")
            if set(status) & {"R", "C"}:
                next(fields)  # second path is the old name
            yield status, os.fsdecode(entry[3:])


def compare(label, ref):
    ahead, behind = line("rev-list", "--left-right", "--count", "HEAD..." + ref).split()
    print(f"  vs {label}   {ahead} ahead, {behind} behind")


def classify(path, target):
    if target is None:
        return "absent from base"
    mode, oid = target
    try:
        if mode not in ("100644", "100755") or path.is_symlink() or not path.is_file():
            return "unchecked"
        data = path.read_bytes()
    except OSError:
        return "unchecked"

    def matches(content):
        digest = hashlib.new("sha1" if len(oid) == 40 else "sha256")
        digest.update(f"blob {len(content)}\0".encode())
        digest.update(content)
        return digest.hexdigest() == oid

    if matches(data):
        return "identical"
    if b"\0" not in data and b"\r\n" in data and matches(data.replace(b"\r\n", b"\n")):
        return "CRLF to LF matches"
    return "different"


def base_files(base):
    targets = {}
    for entry in git("ls-tree", "-r", "-z", base).split(b"\0"):
        if entry:
            meta, name = entry.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            targets[os.fsdecode(name)] = mode, oid
    return targets


def check(files, base, details):
    targets = base_files(base)
    counts = Counter()
    for status, name in files:
        result = classify(Path(name), targets.get(name))
        counts[result] += 1
        if details and result not in ("identical", "CRLF to LF matches"):
            print(f"{status} {result:18} {name!r}")
    print("Working file contents vs base (current paths only, excludes modes and index)")
    for result, count in sorted(counts.items()):
        print(f"  {count:5}  {result}")


def assignments():
    db = Path(line("rev-parse", "--path-format=absolute", "--git-common-dir")) / "lab/queue.sqlite3"
    jobs = defaultdict(list)
    if not db.is_file():
        print("No local queue found")
        return jobs
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as conn:
        for path, state, key, worker, evidence in conn.execute(
            "SELECT worktree, state, key, worker, evidence FROM item WHERE worktree IS NOT NULL ORDER BY id"
        ):
            jobs[Path(path)].append((state, key, worker, evidence))
    return jobs


def experiments(trees, base, search):
    roots = {Path(tree["worktree"]) for tree in trees if "bare" not in tree}
    commit = line("rev-parse", "--verify", "--end-of-options", base + "^{commit}")
    targets = base_files(commit)
    print(f"Queue evidence vs {base} ({commit[:9]})")
    counts = Counter()
    for root, items in assignments().items():
        for state, key, worker, evidence in items:
            status = state
            if state == "resolved":
                if not evidence:
                    status = "no evidence recorded"
                elif evidence not in targets:
                    status = "absent from base"
                else:
                    status = "in base, local unchecked"
                    path = root / evidence
                    if root in roots and path.resolve().is_relative_to(root.resolve()):
                        result = classify(path, targets[evidence])
                        if result in ("identical", "CRLF to LF matches"):
                            status = "matches base"
                        elif result == "different":
                            status = "differs from base"
            elif state == "claimed" and root not in roots:
                status = "claimed, unregistered"
            row = f"{status:26} {key} ({worker})  {root}  {evidence or ''}".rstrip()
            if search.casefold() in row.casefold():
                print(row)
                counts[status] += 1
    print(" | ".join(f"{n} {status}" for status, n in sorted(counts.items())) or "No matches")


def inspect_tree(tree):
    root = Path(tree["worktree"])
    if "bare" in tree or not (root / ".git").exists():
        return "unchecked"
    # Shell aliases in linked worktrees can export the caller's GIT_DIR.
    # Let Git discover the target checkout's own index and working directory.
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX"):
        env.pop(key, None)
    try:
        output = subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(root), "status", "--porcelain=v1",
             "-z", "--untracked-files=normal", "--ignore-submodules=none"],
            env=env, stderr=subprocess.PIPE, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "unchecked"
    return "edits" if output else "clean"


def report(trees, base, search):
    jobs = assignments()
    base_id = line("rev-parse", "--verify", "--end-of-options", base + "^{commit}")
    merged = set(line("rev-list", base_id).splitlines())
    published = set(line("rev-list", "--remotes").splitlines())
    rows = []
    for tree in trees:
        path = Path(tree["worktree"])
        branch = tree.get("branch", "(detached)").removeprefix("refs/heads/")
        items = jobs.pop(path, [])
        info = [f"{state} {key} ({worker})" for state, key, worker, _ in items
                if state == "claimed" or (search and search.casefold() in f"{key} {worker}".casefold())]
        resolved = sum(state == "resolved" for state, _, _, _ in items)
        if resolved:
            info.append(f"{resolved} resolved")
        head = tree.get("HEAD", "")
        status = "merged" if head in merged else "outside base"
        if not head or not head.strip("0"):
            status = "no HEAD"
        remote = "on remote ref" if head in published else "no remote ref"
        label = f"{head[:9]} {branch}  {path}  " + ", ".join(info)
        if search.casefold() in label.casefold():
            rows.append((tree, f"{status:12} {remote:13}  {label}", head))
    print(f"HEAD vs {base} and local remote-tracking refs only")
    totals = Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for (_, label, head), state in zip(rows, pool.map(inspect_tree, (t for t, _, _ in rows))):
            print(f"{state:9} {label}".rstrip(), flush=True)
            totals[state] += 1
            totals["merged"] += head in merged
            totals["local"] += bool(head.strip("0")) and head not in published
    print(f"{len(rows)} worktrees, {totals['merged']} merged, {totals['local']} without a remote ref, "
          f"{totals['edits']} with edits, {totals['unchecked']} unchecked")
    for path, items in jobs.items():
        for state, key, worker, _ in items:
            label = f"{key} ({worker})  {path}"
            if state == "claimed" and search.casefold() in ("claimed " + label).casefold():
                print(f"Claim without registered worktree: {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="limit status and checks to repo-relative files or folders")
    views = parser.add_mutually_exclusive_group()
    views.add_argument("--experiments", nargs="?", const="", metavar="SEARCH",
                       help="compare resolved queue evidence with the base and list active claims")
    views.add_argument("--report", nargs="?", const="", metavar="SEARCH",
                       help="show queue, merge, publication and working status across checkouts")
    views.add_argument("--trees", nargs="?", const="", metavar="SEARCH",
                        help="list linked worktrees, optionally matching path or branch")
    parser.add_argument("--base", default="origin/main", help="local comparison ref (default origin/main)")
    parser.add_argument("--check", action="store_true", help="compare changed and untracked file contents to base")
    parser.add_argument("--details", action="store_true", help="also list differences, absent and unchecked paths")
    args = parser.parse_args()
    os.chdir(line("rev-parse", "--show-toplevel"))
    trees = list(worktrees())
    if args.experiments is not None:
        experiments(trees, args.base, args.experiments)
        return
    if args.report is not None:
        report(trees, args.base, args.report)
        return
    if args.trees is not None:
        for tree in trees:
            branch = tree.get("branch", "(detached)" if "HEAD" in tree else "(bare)").removeprefix("refs/heads/")
            path = tree["worktree"]
            if args.trees.casefold() in f"{branch} {path}".casefold():
                flags = "".join(f" [{key}]" for key in ("locked", "prunable") if key in tree)
                print(f"{tree.get('HEAD', '')[:9]} {branch}  {path}{flags}")
        return
    head = line("rev-parse", "--short", "HEAD")
    branch = line("branch", "--show-current")
    print(f"{branch or '(detached)'} @ {head}   |   {len(trees)} worktrees   |   local refs only")
    upstream = line("for-each-ref", "--format=%(upstream:short)", "--count=1", "refs/heads/" + branch) if branch else ""
    if upstream and upstream != args.base:
        try:
            upstream_id = line("rev-parse", "--verify", "--quiet", "--end-of-options", upstream + "^{commit}")
        except subprocess.CalledProcessError:
            print(f"  upstream {upstream} missing locally")
        else:
            compare(upstream, upstream_id)
    base = line("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}")
    compare(f"{args.base} ({base[:9]})", base)
    files = list(changes(args.paths))
    counts = Counter(status for status, _ in files)
    labels = {" M": "modified", "M ": "modified (staged)", "??": "untracked",
              "A ": "added (staged)", " D": "deleted", "D ": "deleted (staged)"}
    total = "1 path" if len(files) == 1 else f"{len(files)} paths"
    print("   ".join([total] + [f"{n} {labels.get(s, '[' + s + ']')}" for s, n in sorted(counts.items())]))
    if args.check or args.details:
        check(files, base, args.details)
    else:
        print("  --details for file comparisons, --trees to find a checkout, --report for queue and Git status")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except sqlite3.Error as error:
        sys.exit(f"Cannot read local queue: {error}")
