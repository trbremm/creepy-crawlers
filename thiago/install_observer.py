"""Install a fixed local copy, never run mutable checkout code from a global hook."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import zipfile
import io

from .observer import EVENTS, folder, guard, protect


def archive():
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as app:
        for name in ("__init__.py", "observer.py"):
            app.writestr(zipfile.ZipInfo("thiago/" + name), Path(__file__).with_name(name).read_bytes())
        app.writestr(zipfile.ZipInfo("__main__.py"), """import sys
def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.system')):
        raise PermissionError('offline')
sys.addaudithook(offline)
from thiago.observer import main
main()
""")
    return data.getvalue()


def settings(path, command, remove=False):
    """Preserve unrelated definitions. Refuse to replace an unknown Thiago version."""
    if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError("Unsafe hook file")
    original = path.read_bytes() if path.exists() else None
    data = json.loads(original) if original is not None else {}
    groups = data.setdefault("hooks", {})
    for event in EVENTS:
        entries = groups.setdefault(event, [])
        own = {"hooks": [{"type": "command", "command": command, "timeout": 4}]}
        if any("thiago-observer-" in json.dumps(e).lower() and e != own for e in entries):
            raise ValueError("Remove previous Thiago version with its original installer first")
        if remove:
            if own in entries:
                entries.remove(own)
            if not entries:
                groups.pop(event)
        elif own not in entries:
            entries.append(own)
    if original is not None and json.loads(original) == data:
        return
    temp = path.with_name("hooks.thiago-new")
    with temp.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    try:
        if (path.read_bytes() if path.exists() else None) != original:
            raise RuntimeError("Hook settings changed during installation")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def install(root, home, remove=False):
    guard(root)
    if not home.is_dir() or home.is_symlink() or home.is_junction():
        raise ValueError("Expected a local Codex home")
    guard(home)
    if protect(protect(b"probe"), True) != b"probe":
        raise RuntimeError("Encryption self-check failed")
    package = archive()
    tag = hashlib.sha256(package).hexdigest()[:16]
    app = root / ("thiago-observer-" + tag + ".pyz")
    exe = Path(sys.executable).resolve()
    for path in (exe, app):
        if not re.fullmatch(r"[a-zA-Z]:[\\a-zA-Z0-9._ -]+", str(path)):
            raise ValueError("Unsupported shell path")
    # Use a direct executable on both PowerShell and cmd.exe.
    if " " in str(exe):
        raise ValueError("Choose a Python executable without spaces")
    command = f'{exe} -I -S -B "{app}"'
    root.mkdir(exist_ok=True, parents=True)
    launcher = root / "Thiago.cmd"
    batch = ("@echo off\r\n" + command + "\r\n").encode("ascii")
    for path, content in ((app, package), (launcher, batch)):
        if path.is_symlink() or (path.exists() and path.read_bytes() != content):
            raise ValueError("Existing installation differs. No overwrite.")
    if remove:
        settings(home / "hooks.json", command + " hook", remove=True)
        for path in (launcher, app):
            path.unlink(missing_ok=True)
        return
    for path, content in ((app, package), (launcher, batch)):
        if not path.exists():
            with path.open("xb") as f:
                f.write(content)
    settings(home / "hooks.json", command + " hook")
    return app


if __name__ == "__main__":
    if sys.argv[1:] not in (["install"], ["remove"]):
        sys.exit("Use install or remove")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    install(folder(), home, sys.argv[1] == "remove")
    print("Hook configuration updated. Profile settings unchanged.")
