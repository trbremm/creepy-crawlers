"""Reopen the local lab, or start it and wait until the HTTP listener is ready."""
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import webbrowser

root = Path(__file__).resolve().parent
url = "http://127.0.0.1:8765/"
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def available():
    try:
        with client.open(url, timeout=1) as r:
            return b"The whisper dish" in r.read(1000)
    except OSError:
        return False


if not available():
    with (root / ".venv/launcher.log").open("w") as log:
        proc = subprocess.Popen([sys.executable, "-B", "server.py"], cwd=root,
                                stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW)
    for _ in range(90):
        if available():
            break
        if proc.poll() is not None:
            sys.exit("Cannot start the dish. Check .venv/launcher.log and port 8765.")
        time.sleep(.5)
    else:
        sys.exit("Still starting. Check .venv/launcher.log.")
webbrowser.open(url)
