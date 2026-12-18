"""Silent Codex event consumer. Only explicit review can teach a private example."""
import contextlib
import ctypes
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile

from . import ACTIONS, Companion, wording

LIMIT = 1500
EVENTS = ("UserPromptSubmit", "Stop")


def category(prompt):
    """Unreviewed wording supplies form only. Never promote a guess into a choice."""
    return "question" if prompt.rstrip().endswith("?") else "other"


def protect(data, decrypt=False):
    """Windows DPAPI, current user, no interactive requests or plaintext fallback."""
    class Blob(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint32), ("data", ctypes.c_void_p)]

    buf = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.addressof(buf))
    dest = Blob()
    lib = ctypes.WinDLL("crypt32", use_last_error=True)
    fn = lib.CryptUnprotectData if decrypt else lib.CryptProtectData
    if not fn(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(dest)):
        raise OSError("Private storage unavailable")
    try:
        return ctypes.string_at(dest.data, dest.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dest.data))


def folder():
    return Path.home() / "AppData" / "Local" / "ThiagoObserver"


def guard(root):
    if os.name != "nt" or not root.is_absolute() or str(root).startswith("\\\\"):
        raise ValueError("Requires local Windows storage")
    if any(p.is_symlink() or p.is_junction() or (p / ".git").exists()
           for p in (root, *root.parents)):
        raise ValueError("Storage must be outside Git and links")
    if ctypes.windll.kernel32.GetDriveTypeW(str(root.anchor)) != 3:
        raise ValueError("Requires a fixed local drive")


@contextlib.contextmanager
def locked(root):
    import msvcrt
    import time
    guard(root)
    root.mkdir(exist_ok=True, parents=True)
    lock = root / "state.lock"
    if lock.is_symlink() or (lock.exists() and lock.stat().st_nlink != 1):
        raise ValueError("Invalid lock")
    with lock.open("a+b") as f:
        f.seek(0)
        for _ in range(50):
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(.02)
        else:
            raise TimeoutError("Busy")
        try:
            yield
        finally:
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def save(path, state):
    ciphertext = protect(json.dumps(state, separators=(",", ":")).encode())
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(ciphertext)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def fresh():
    return dict(version=2, key=secrets.token_hex(32), enabled=False, seq=0, rows=[], pending={})


def load(path):
    if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError("Invalid store")
    if not path.exists():
        return fresh()
    state = json.loads(protect(path.read_bytes(), True))
    if state["version"] == 1:
        # The old observer cannot distinguish explicit labels from phrase hits.
        state.update(version=2, buffer=False, pending={})
        for row in state["rows"]:
            row["legacy"] = True
            if not row["finished"]:
                row["cancelled"] = True
    if state["version"] != 2:
        raise ValueError("Unknown format")
    return state


def token(state, *parts):
    return hmac.new(bytes.fromhex(state["key"]), json.dumps(parts).encode(),
                    hashlib.sha256).hexdigest()[:32]


def forecast(rows, context):
    model = Companion()
    recent = pooled = None
    # All adjacent turns inform a separate descriptive prediction.
    # Questions and unclassified text never count as preferences.
    kinds = []
    for row in rows:
        if row.get("legacy"):
            continue
        if row.get("context") == context:
            kinds.append(row["label"])
        if row.get("context") and row["label"] in ACTIONS:
            pooled = row["label"]
            if row["context"] == context:
                recent = pooled
                model.observe(context, recent)
    window = kinds[-8:]
    kind = next((v for v in window if len(window) >= 2 and
                 window.count(v) * 2 > len(window)), None)
    return dict(model=model.predict(context, ACTIONS), recent=recent, last=pooled, kind=kind)


def consume(state, event):
    """Commit a prediction at Stop. Score only the following turn in that session."""
    if not state["enabled"] or not isinstance(event, dict):
        return False
    kind = event.get("hook_event_name")
    sid, tid = event.get("session_id"), event.get("turn_id")
    if (kind not in EVENTS or event.get("agent_id") or event.get("subagent_id")
            or not all(isinstance(s, str) and 0 < len(s) <= 256 for s in (sid, tid))):
        return False
    session = token(state, sid)
    turn = token(state, sid, tid)
    rows, pending = state["rows"], state["pending"]
    if kind == "UserPromptSubmit":
        prompt = event.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip() or any(r["turn"] == turn for r in rows):
            return False
        previous = pending.pop(session, {})
        state["seq"] += 1
        rows.append(dict(id=state["seq"], session=session, turn=turn, label=category(prompt),
                         finished=False, **previous))
        wording.observe(state, rows[-1], prompt)
        if len(rows) > LIMIT:
            removed = rows.pop(0)
            if pending.get(removed["session"], {}).get("source") == removed["id"]:
                pending.pop(removed["session"])
        return True
    latest = next((r for r in reversed(rows) if r["session"] == session), None)
    if not latest or latest["turn"] != turn or latest["finished"] or latest.get("cancelled"):
        return False
    latest["finished"] = True
    context = latest["label"]
    pending[session] = dict(context=context, source=latest["id"], guesses=forecast(rows, context))
    return True


def edit(state, number, replacement=None):
    rows = state["rows"]
    row = next((r for r in rows if r["id"] == number), None)
    if row is None:
        raise ValueError("Unknown observation")
    if row.get("legacy") and replacement is not None:
        raise ValueError("Archived observation")
    if replacement is not None and replacement not in (*ACTIONS, "other", "question"):
        raise ValueError("Unknown category")
    for example in list(state.get("examples", [])):
        if example["source"] == number:
            if replacement is None or replacement == "question":
                wording.unlearn(state, example["id"])
            elif replacement != example["label"]:
                if not state["enabled"]:
                    raise ValueError("Enable before changing a linked lesson")
                wording.relabel(state, example["id"], replacement)
    if replacement is None:
        rows.remove(row)
    else:
        row["label"] = replacement
        if not row.get("reviewed") and row is rows[-1]:
            # First explicit reveal. Keep only the already committed incoming
            # guess. A still-open next forecast can use this newly known label.
            row["reviewed"] = True
            pending = state["pending"].get(row["session"])
            if pending and pending["source"] == number:
                pending.update(context=replacement, guesses=forecast(rows, replacement))
            return
        row["reviewed"] = True
    # Do not backfill predictions with hindsight, or bridge across a deleted turn.
    state["pending"].clear()
    for r in rows:
        if not r["finished"]:
            r["cancelled"] = True
        if r["id"] >= number:
            r.pop("guesses", None)
        if r.get("source") == number:
            r.pop("source")
            r.pop("context", None)
            if replacement is not None:
                r.update(context=replacement, source=number)


def summary(state):
    rows = [r for r in state["rows"] if not r.get("legacy")]
    judged = [r for r in rows if r["label"] in ACTIONS and "guesses" in r]
    scores = {}
    for model in ("model", "recent", "last", "kind"):
        sample = [r for r in rows if "guesses" in r] if model == "kind" else judged
        scores[model] = dict(correct=sum(r["guesses"][model] == r["label"] for r in sample),
                             answered=sum(r["guesses"][model] is not None for r in sample),
                             eligible=len(sample))
    return dict(enabled=state["enabled"], examples=len(state.get("examples", [])),
                buffer=state.get("buffer", False), legacy=len(state["rows"])-len(rows), retained=len(rows), completed=sum(r["finished"] for r in rows),
                labeled=sum(r["label"] in ACTIONS for r in rows), scores=scores)


def hook(root, stream):
    """Intentionally fail open for Codex and closed for personal storage."""
    try:
        path = root / "state.dpapi"
        guard(root)
        if not path.is_file():
            return
        with locked(root):
            state = load(path)
            if not state["enabled"]:
                return
            data = stream.read(4_194_305)
            if len(data) <= 4_194_304 and consume(state, json.loads(data)):
                save(path, state)
    except Exception:
        return


def control(root, args, phrase=None):
    path = root / "state.dpapi"
    with locked(root):
        if args == ["erase", "ALL"]:
            path.unlink(missing_ok=True)
            return "Observer erased and disabled."
        state = load(path)
        match args:
            case ["enable"]:
                state["enabled"] = True
            case ["disable"]:
                state["enabled"] = False
                state["buffer"] = False
                wording.clear_buffer(state)
                state["pending"].clear()
                for r in state["rows"]:
                    if not r["finished"]:
                        r["cancelled"] = True
            case ["status"]:
                return summary(state)
            case ["inspect"] | ["recent"]:
                rows = state["rows"] if args == ["inspect"] else state["rows"][-10:]
                return [dict({k: v for k, v in r.items() if k not in ("turn", "session", "codes")},
                             teachable="codes" in r) for r in rows]
            case ["buffer", flag] if flag in ("on", "off"):
                if flag == "on" and not state["enabled"]:
                    raise ValueError("Enable first")
                state["buffer"] = flag == "on"
                if not state["buffer"]:
                    wording.clear_buffer(state)
            case ["examples"]:
                return [{k: v for k, v in r.items() if k != "codes"}
                        for r in state.get("examples", [])]
            case ["try"]:
                if not state["enabled"]:
                    raise ValueError("Enable first")
                return wording.read(state, wording.encode(state, phrase)) or "No supported reading."
            case ["teach", label]:
                number = wording.teach(state, wording.encode(state, phrase), label)
                save(path, state)
                return f"Saved example {number}."
            case ["learn", number, label]:
                item = next((r for r in state["rows"] if r["id"] == int(number)), None)
                if not item or not item.get("codes") or not state.get("buffer"):
                    raise ValueError("No buffered wording")
                codes = item.pop("codes")
                edit(state, int(number), label)
                example = wording.teach(state, codes, label, int(number))
                save(path, state)
                return f"Saved example {example} and confirmed observation {number}."
            case ["relabel", number, label]:
                if not state["enabled"]:
                    raise ValueError("Enable first")
                wording.relabel(state, int(number), label)
            case ["unlearn", number]:
                wording.unlearn(state, int(number))
            case ["correct", number, label]:
                edit(state, int(number), label)
            case ["forget", number]:
                edit(state, int(number))
            case _:
                raise ValueError("Unknown operation")
        save(path, state)
        return "Saved. Observation " + ("enabled." if state["enabled"] else "disabled.")


def main():
    if sys.argv[1:] == ["hook"]:
        hook(folder(), sys.stdin.buffer)
        return
    print("Thiago private observer | enable, disable, status, recent, inspect, correct ID LABEL, "
          "forget ID, erase ALL, quit")
    print("Wording | teach LABEL, try, examples, relabel EXAMPLE LABEL, unlearn EXAMPLE, learn ID LABEL")
    print("Optional buffer on/off stores keyed word patterns for 24 turns across projects.")
    print("Labels:", *ACTIONS, "question other")
    print("Enable only on your own account. Covers all local Codex projects with trusted hooks.")
    while True:
        try:
            args = input("thiago> ").split()
            if args == ["quit"]:
                return
            phrase = None
            if args == ["try"] or (len(args) == 2 and args[0] == "teach"):
                if sys.stdin.isatty():
                    from getpass import getpass
                    phrase = getpass("Private phrase (hidden)> ")
                else:
                    phrase = input()
            result = control(folder(), args, phrase)
            del phrase
            print(result if isinstance(result, str) else json.dumps(result, indent=2))
        except (EOFError, KeyboardInterrupt):
            return
        except (ValueError, KeyError, OSError):
            print("Check enable, label, duplicate, buffer, length, ID or storage. No plaintext fallback.")


if __name__ == "__main__":
    main()
