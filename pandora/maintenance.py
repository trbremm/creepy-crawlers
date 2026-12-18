"""Local disk housekeeping. No changes to Git blobs or result formats."""
import ctypes
import hashlib
import os
from pathlib import Path
import stat
import subprocess

from .catalog import ROOT

MIN_BYTES = 1 << 20


def plugged_in():
    if os.name != "nt":
        return True
    power = (ctypes.c_ubyte * 12)()
    return ctypes.windll.kernel32.GetSystemPowerStatus(power) and power[0] == 1


def candidates(root):
    """Use HEAD for size filtering so sparse checkouts never hydrate missing paths."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root).split(b"\0")

    ordinary = {row[2:] for row in git("ls-files", "-v", "-z") if row.startswith(b"H ")}
    diff = ("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z")
    changed = set(git(*diff, "--cached", "HEAD", "--")) | set(git(*diff, "--"))
    for entry in git("ls-tree", "-rlz", "HEAD"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, _, _, size = meta.split()
        if mode != b"100644" or name not in ordinary or name in changed or int(size) < MIN_BYTES:
            continue
        relative = Path(os.fsdecode(name))
        if "results" not in relative.parts[:-1] or relative.suffix not in (".json", ".jsonl"):
            continue
        if "genome" in relative.as_posix().lower():
            continue
        path = root / relative
        if not path.is_relative_to(root) or path.resolve() != path:
            continue
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        flags = getattr(info, "st_file_attributes", 0)
        if (stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size >= MIN_BYTES
                and not flags & (stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_ENCRYPTED
                                 | stat.FILE_ATTRIBUTE_SPARSE_FILE | stat.FILE_ATTRIBUTE_OFFLINE
                                 | stat.FILE_ATTRIBUTE_READONLY)):
            yield path, info


def disk_bytes(path):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    size = kernel.GetCompressedFileSizeW
    size.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32)]
    size.restype = ctypes.c_uint32
    high = ctypes.c_uint32()
    ctypes.set_last_error(0)
    low = size(str(path), ctypes.byref(high))
    if low == 0xffffffff and ctypes.get_last_error():
        raise ctypes.WinError(ctypes.get_last_error())
    return (high.value << 32) + low


def digest(path):
    with path.open("rb") as stream:
        checksum = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            checksum.update(chunk)
        return checksum.digest()


def compress(path):
    before = disk_bytes(path)
    original = digest(path)
    exe = Path(os.environ["SystemRoot"]) / "System32" / "compact.exe"
    result = subprocess.run([exe, "/C", "/Q", str(path)], capture_output=True)
    if digest(path) != original:
        raise OSError("content changed during compression")
    if result.returncode or not path.stat().st_file_attributes & stat.FILE_ATTRIBUTE_COMPRESSED:
        raise OSError("NTFS compression unavailable or failed")
    return before - disk_bytes(path)


def available(root):
    if os.name != "nt":
        return False
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    volume = ctypes.create_unicode_buffer(32768)
    name = ctypes.create_unicode_buffer(32)
    flags = ctypes.c_uint32()
    if not kernel.GetVolumePathNameW(str(root), volume, len(volume)):
        raise ctypes.WinError(ctypes.get_last_error())
    if not kernel.GetVolumeInformationW(volume.value, None, 0, None, None,
                                        ctypes.byref(flags), name, len(name)):
        raise ctypes.WinError(ctypes.get_last_error())
    return name.value == "NTFS" and bool(flags.value & 0x10)  # FILE_FILE_COMPRESSION


def maintain(root=ROOT, dry_run=False):
    root = root.resolve()
    supported = available(root)
    report = dict(dry_run=dry_run, backend="NTFS" if supported else "unavailable",
                  candidates=0, logical_bytes=0, already_compressed=0, verified=0,
                  saved_bytes=0, errors=[])
    if not (root / ".git").exists():
        raise ValueError("Maintenance requires a Git checkout")
    for path, info in candidates(root):
        if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_COMPRESSED:
            report["already_compressed"] += 1
            continue
        report["candidates"] += 1
        report["logical_bytes"] += info.st_size
        if dry_run or not supported:
            continue
        try:
            report["saved_bytes"] += compress(path)
            report["verified"] += 1
        except OSError as exc:
            report["errors"].append({"file": path.relative_to(root).as_posix(), "error": str(exc)})
            break
    return report
