"""Rebuild the public evidence index from two pinned Historian archives."""
from pathlib import Path
import hashlib
import json
import sys
from spawn.historian import snapshot

early = "2c9826c95ddc3b9b76a2a7c2f114d663b0e13663"
curated = "9d9da04e97933df4f59413f07aff75f69c303673"
base = "8ef0b11d8f77ea6e831f5feac4f0f723036df213"
previous = "66842f024d4cb316b6d086a86cd12d6548599439"


def index(archive):
    sources = []
    for rev, paths in [
        (early, ["ROADMAP.md", "log/2026-11-30.md", "log/2026-12-01.md",
                 "log/2026-12-07.md", "ribbon/tree/twisttree.py", "ribbon/loopmem.py"]),
        (curated, ["pandora/historian.py", "log/2026-12-18/2105-historian-review.md"]),
        (base, ["log/2026-12-17/2110-highlife-from-nine-raw-cells-through-a-live.md",
                "log/2026-12-17/2157-swap-witness.md"]),
        (previous, ["log/2026-12-19/0051-kraken-pressure.md",
                    "log/2026-12-19/0112-kraken-pressure-only.md"])
    ]:
        for path in paths:
            repo = archive if rev == early else Path.cwd()
            _, raw = snapshot(repo, "git", rev, path)
            assert raw, (rev, path)
            sources.append(dict(repository=repo.name, revision=rev, path=path,
                                sha256=hashlib.sha256(raw).hexdigest()))
    return sources


if __name__ == "__main__":
    print(json.dumps(index(Path(sys.argv[1])), indent=2))
