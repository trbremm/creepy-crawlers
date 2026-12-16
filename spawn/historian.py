"""Read local historical files without switching revisions or updating the notebook."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from . import director


def lead(key):
    rows = director.read_book()
    finding = rows[key]
    question = rows[finding["answers"]]
    if finding["project"] != question["project"]:
        raise ValueError("cross-project finding")
    return [{"id": row["id"], "evidence": row["evidence"],
             "changed_or_missing": list(director.changed(row))}
            for row in (question, finding)]


def snapshot(root, vcs, revision, name):
    """Return citation and exact stored bytes. Only a verified absence gives None."""
    path = Path(name)
    if path.anchor or ".." in path.parts or not path.parts or ":" in name:
        raise ValueError("expected a repository-relative file")
    name = path.as_posix()

    def run(*args):
        result = subprocess.run([vcs, *args], cwd=root, capture_output=True,
                                env=dict(os.environ, HGPLAIN="1", HGENCODING="utf-8",
                                         GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"))
        if result.returncode:
            raise ValueError(result.stderr.decode(errors="replace").strip() or
                             f"{vcs} {args[0]} failed for {revision}")
        return result.stdout

    if vcs == "git":
        commit = run("rev-parse", "--verify", "--end-of-options",
                     revision + "^{commit}").decode().strip()
        date = run("show", "-s", "--format=%cI", commit).decode().strip()
        entry = run("--literal-pathspecs", "ls-tree", "-z", commit, "--", name)
        data = None
        if entry:
            mode, kind, oid = entry.split(b"\t", 1)[0].split()
            if kind != b"blob" or not mode.startswith(b"100"):
                raise ValueError("expected a regular file")
            data = run("cat-file", "blob", oid.decode())
    elif vcs == "hg":
        if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*|\.", revision):
            raise ValueError("use a single Mercurial revision, tag or node ID")
        commit, date = run("log", "-r", revision, "-T",
                           "{node} {date|isodatesec}").decode().strip().split(" ", 1)
        if not re.fullmatch("[0-9a-f]{40}", commit) or "\n" in date:
            raise ValueError("expected one changeset")
        files = run("manifest", "-r", commit, "-T", "{path}\\0").split(b"\0")
        data = (run("cat", "-r", commit, "--", "path:" + name)
                if name.encode() in files else None)
    else:
        raise ValueError("unknown version control system")

    return dict(vcs=vcs, revision=commit, revision_date=date, path=name,
                present=data is not None,
                sha256=hashlib.sha256(data).hexdigest() if data is not None else None), data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="file relative to repository root")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--at", help="revision (defaults to HEAD or .)")
    parser.add_argument("--before", help="second revision for comparison")
    parser.add_argument("--old-path", help="explicit earlier spelling after a rename")
    parser.add_argument("--finding", help="local director finding ID to check separately")
    parser.add_argument("--text", action="store_true", help="include UTF-8 content or unified diff")
    args = parser.parse_args()
    root = args.repo.resolve()
    systems = [v for v in ("git", "hg") if (root / ("." + v)).exists()]
    if len(systems) != 1:
        parser.error("choose the root of one local Git or Mercurial repository")
    if args.old_path and not args.before:
        parser.error("--old-path requires --before")
    vcs = systems[0]
    report = {}
    try:
        if args.finding:
            report["notebook"] = lead(args.finding)
        rev = args.at or ("HEAD" if vcs == "git" else ".")
        current, data = snapshot(root, vcs, rev, args.path)
        report["at"] = current
        if args.before:
            old, prior = snapshot(root, vcs, args.before, args.old_path or args.path)
            report["before"] = old
            report["comparison"] = ("both absent" if data is prior is None else
                                    "only at" if prior is None else "only before" if data is None else
                                    "identical" if data == prior else "changed")
            if args.text:
                report["diff"] = list(difflib.unified_diff(
                    (prior or b"").decode().splitlines(True), (data or b"").decode().splitlines(True),
                    old["revision"] + "/" + old["path"], current["revision"] + "/" + current["path"]))
        elif args.text and data is not None:
            report["text"] = data.decode()
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
