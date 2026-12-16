"""Local summaries and read-only access to registered robot sessions."""

import hashlib
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import needs
from .catalog import ROOT

_bluetooth = threading.Lock()


def runs(db):
    if not db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='body_runs'"
    ).fetchone():
        return []
    return db.execute("SELECT seq,body,digest,report FROM body_runs ORDER BY seq DESC")


def overview(size):
    sessions = []
    with needs.database() as db:
        aliases = {}
        if db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='body_names'"
        ).fetchone():
            aliases = dict(db.execute("SELECT body,nickname FROM body_names"))
        for seq, body, _, data in runs(db):
            r = json.loads(data)
            sessions.append(
                {
                    "id": seq,
                    "robot": aliases.get(body) or r["name"],
                    "model": r["model"],
                    "mode": r["mode"],
                    "timestamp": r["recorded"],
                    "samples": r["samples"],
                    "response": r["response"],
                    "peak": r["peak_mm"],
                    "battery": r["battery"],
                    "charger": r["charger"],
                    "volts": r["volts"],
                    "failed": r["failed"],
                    "prediction": (r.get("forecast") or {}).get("predicted_mm"),
                    "need": r.get("need"),
                    "next": r["next"],
                }
            )
    return {"size": size, "sessions": sessions}


def recording(key):
    from sphero.operation import identity

    with needs.database() as db:
        for seq, body, digest, data in runs(db):
            if key != seq:
                continue
            path = Path(json.loads(data)["source"])
            with path.open("rb") as stream:
                raw = stream.read(2_000_001)
            if len(raw) > 2_000_000 or hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError("Recording changed")
            session = json.loads(raw.splitlines()[0])
            if session.get("event") != "session" or identity(session) != body:
                raise ValueError("Unexpected recording")
            return path, session, raw
    raise ValueError("Unknown recording")


def battery(key):
    # The browser supplies a numeric history ID only. No paths or device commands.
    _, session, _ = recording(key)
    if session["model"] != "Sphero BOLT":
        raise ValueError("Battery checks require BOLT")
    if not _bluetooth.acquire(blocking=False):
        raise RuntimeError("A battery check is already running")
    try:
        python = (
            ROOT
            / ".venv"
            / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        )
        proc = subprocess.run(
            [
                str(python if python.is_file() else sys.executable),
                "-B",
                "-m",
                "sphero.read_power",
                session["address"],
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=40,
            check=False,
        )
        if proc.returncode:
            raise RuntimeError(
                "Could not reach this BOLT. Check Bluetooth and disconnect other apps."
            )
        power = json.loads(proc.stdout)
        return {
            "state": power["state"],
            "voltage": power["voltage"],
            "charger": power["charger"],
            "at": time.time(),
        }
    finally:
        _bluetooth.release()
