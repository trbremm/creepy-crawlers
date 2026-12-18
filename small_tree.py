"""Create a small linked checkout without first materializing the full tree."""
import argparse
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("branch", help="new branch name, or - for detached inspection")
    parser.add_argument("folders", nargs="*", help="repo-relative directories")
    parser.add_argument("--base", default="origin/main")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    target = args.path.resolve()
    if target.exists():
        parser.error("Choose a new directory")
    for folder in args.folders:
        p = Path(folder)
        if p.anchor or ".." in p.parts or not p.parts:
            parser.error(f"Expected a repository directory: {folder}")
    def git(*cmd, cwd=root):
        subprocess.run(["git", *cmd], cwd=cwd, check=True)

    mode = ["--detach"] if args.branch == "-" else ["-b", args.branch]
    git("worktree", "add", "--no-checkout", *mode, "--", target, args.base)
    git("sparse-checkout", "set", "--cone", "--", "log", "debt", "oppenheimer",
        "librarian", "mendel", "pandora",
        *args.folders, cwd=target)
    git("read-tree", "-mu", "HEAD", cwd=target)
    print(f"Created {target}. Expand there with git sparse-checkout add DIRECTORY.")


if __name__ == "__main__":
    main()
