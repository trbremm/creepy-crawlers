"""Only the intake needs the local dish. No executable model output."""
import hashlib
import json
from pathlib import Path
import subprocess
import unicodedata

from . import hive

NAMES = {unicodedata.name(chr(i)): chr(i) for i in range(0x1f400, 0x1f440)}
ROLE = ("Choose the closest visual reference to illustrate the request. "
        "Return exactly one name from this catalog, or NONE if unrelated. "
        + ", ".join(NAMES))
GRAMMAR = "root ::= " + " | ".join(map(json.dumps, [*NAMES, "NONE"]))


def ground(request):
    if not request.strip() or len(request) > 160 or "<|" in request or "\0" in request:
        raise ValueError("Expected a short drawing request")
    name = hive.consult(ROLE, request, 24, grammar=GRAMMAR).strip()
    if name not in NAMES and name != "NONE":
        raise ValueError("Unknown reference")
    literal = [n for n in NAMES if n in request.upper().strip(".?!").split()]
    follow = None
    if literal:
        choice = name if literal == [name] else "NONE"
    else:
        follow = hive.consult(
            "What animal is the subject? Give the common English name for the adult "
            "species as one noun, no punctuation. If unrelated say NONE.",
            request, 12).strip().upper()
        choice = follow if follow in NAMES and name in (follow, "NONE") else "NONE"
    return dict(request=request, first=name, literal=literal, follow=follow, choice=choice)


def intake(request, folder, controls=False):
    from agent_shelf.dish import words
    if not (words.HOME / ".venv/models/qwen.gguf").exists():
        common = subprocess.check_output(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=Path(__file__).parent, text=True).strip()
        words.HOME = Path(common).parent / "agent_shelf/dish"
    with (words.HOME / ".venv/models/qwen.gguf").open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    data = dict(model=hive.MODEL, sha256=digest, selections=[])
    for text in [request] + (["Draw a puppy.", "Draw a kitten.", "Draw a foal.", "Draw a lamb."] if controls else []):
        data["selections"].append(ground(text))
        (folder/"intake.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    return data["selections"][0]["choice"]
