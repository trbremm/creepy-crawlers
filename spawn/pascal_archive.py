"""Pack Pascal result JSONs or restore selected files into a new results directory."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

PROFILES = {
    "singularity": tuple(f"pascal_{name}32.json" for name in
                         ("shared", "delay", "exchange", "natural384_", "tail", "natural", "phase", "wave")),
    "tail": ("pascal_tail32.json", "pascal_natural32.json",
             "pascal_natural192_32.json", "pascal_natural384_32.json"),
    "wave": ("pascal_wave32.json", "pascal_natural384_32.json"),
    "widths": ("pascal_widths.json",),
}


def receipt(path):
    return path.with_suffix(path.suffix + ".json")


def check_names(names):
    if not names or len(set(names)) != len(names):
        raise ValueError("Expected distinct Pascal results")
    if any(not re.fullmatch(r"pascal_[a-z0-9_]+[.]json", n) for n in names):
        raise ValueError("Expected a Pascal filename without directories")


def pack(source, path, profile=None):
    names = PROFILES[profile] if profile else sorted(p.name for p in source.glob("pascal_*.json"))
    check_names(names)
    files = [source/name for name in names]
    for p in files:
        if not p.is_file():
            raise FileNotFoundError(p)
    if receipt(path).exists():
        raise FileExistsError(receipt(path))
    index = {}
    with ZipFile(path, "x", ZIP_DEFLATED, compresslevel=1) as archive:
        for p in files:
            data = p.read_bytes()
            archive.writestr(p.name, data)
            index[p.name] = dict(size=len(data), sha256=sha256(data).hexdigest())
    with receipt(path).open("x", encoding="utf8") as out:
        json.dump(index, out, indent=2)
    return index


def restore(path, destination, names=()):
    """Verify against the trusted sidecar before exposing each file."""
    index = json.loads(receipt(path).read_text(encoding="utf8"))
    selected = list(names or index)
    check_names(selected)
    if destination.exists():
        raise FileExistsError(destination)
    with ZipFile(path) as archive, TemporaryDirectory(dir=destination.parent) as tmp:
        members = archive.namelist()
        check_names(members)
        if set(members) != set(index) or not set(selected) <= set(index):
            raise ValueError("Inventory mismatch")
        staged = Path(tmp)/"results"
        staged.mkdir()
        for name in selected:
            expected = index[name]
            if archive.getinfo(name).file_size != expected["size"]:
                raise ValueError("Length mismatch for " + name)
            data = archive.read(name)
            if sha256(data).hexdigest() != expected["sha256"]:
                raise ValueError("Digest mismatch for " + name)
            with (staged/name).open("xb") as out:
                out.write(data)
        staged.rename(destination)
    return sum(index[name]["size"] for name in selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("pack")
    build.add_argument("archive", type=Path)
    build.add_argument("--profile", choices=PROFILES, help="include only inputs for one check")
    build.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1]/"volumes/results")
    extract = commands.add_parser("restore")
    extract.add_argument("archive", type=Path)
    extract.add_argument("destination", type=Path)
    extract.add_argument("names", nargs="*")
    extract.add_argument("--profile", choices=PROFILES, help="restore inputs for one check")
    args = parser.parse_args()
    if args.action == "pack":
        index = pack(args.source, args.archive, args.profile)
        print(len(index), "files,", sum(r["size"] for r in index.values()), "original bytes")
    else:
        if args.profile and args.names:
            parser.error("Choose either a profile or explicit names")
        names = PROFILES[args.profile] if args.profile else args.names
        print(restore(args.archive, args.destination, names), "bytes restored")


if __name__ == "__main__":
    main()
