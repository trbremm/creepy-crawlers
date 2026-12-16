"""Use the existing board and its Markdown parts with a local Qwen completion."""
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME.parent))
from compose import compose

BOARDS = ("play", "investigate", "together")


def plan(board, separate):
    if board == "direct":
        return [("reply", ["request", "record"], "Answer the request using the record.")]
    if board not in BOARDS:
        raise ValueError("Unknown board")
    wiring = (HOME.parent / f"{board}.board").read_text(encoding="utf-8")
    combined = compose(wiring)
    if not separate:
        return [("reply", ["request", "record"], combined)]
    steps = []
    for line in wiring.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        out, part, *ports = line.split()
        text = (HOME.parent / "parts" / f"{part}.md").read_text(encoding="utf-8")
        steps.append((out, ports, text.split("\n", 1)[1].strip()))
    return steps


def run(board, separate, index, inputs):
    steps = plan(board, separate)
    if type(index) is not int or not 0 <= index < len(steps):
        raise ValueError("No such step")
    out, ports, instruction = steps[index]
    fields = "\n".join(f"{p}: {inputs[p]}" for p in ports)
    if len(fields.encode()) > 3000:
        raise ValueError("Shorten the request or record to fit the local context.")
    system = (f"{instruction}\nUse only the supplied evidence. "
              "Give just the result in at most three short sentences. No preamble.")
    return dict(name=out, text=complete(system, fields), count=len(steps))


def complete(system, fields, limit=128, *, grammar=None, timeout=180):
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
              f"<|im_start|>user\n{fields}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    env = HOME / ".venv"
    cmd = [str(env / "llama" / "llama-completion.exe"), "-m", str(env / "models/qwen.gguf"),
           "--no-conversation", "--no-escape", "--no-display-prompt", "--no-warmup",
           "--color", "off", "-t", "4", "-c", "4096", "-n", str(limit), "--temp", "0",
           "-p", prompt]
    if grammar is not None:   # pandora/hive.py consult passes grammar and timeout (restored 12-16: a merge had dropped them)
        cmd.extend(["--grammar", grammar])
    result = subprocess.run(cmd, capture_output=True, timeout=timeout, encoding="utf-8",
                            errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
    reply = result.stdout.strip().removesuffix("[end of text]").rstrip()
    if result.returncode or not reply:
        raise RuntimeError(result.stderr[-400:] or "Empty local reply")
    return reply
