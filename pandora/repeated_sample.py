"""Offline sampling only. The runtime has no access to the hive."""
from pathlib import Path
import json
from pandora.hive import consult

HERE = Path(__file__).resolve().parents[1] / "results/2026-12-16/repeated-tissue"


def sample():
    original = HERE.parent / "telephone-pieces/aliases.jsonl"
    row = next(r for r in map(json.loads, original.read_text().splitlines()) if r["length"] == 32)
    pieces = row["prompt"].splitlines()[:-1]
    for n in (32, 64, 128, 256):
        target = HERE / f"sample-{n}.json"
        if target.exists():
            continue
        prompt = "\n".join(pieces + [f"length {n}"])
        grammar = r'root ::= piece ("\n" piece){%d}' % (n-1) + '\npiece ::= ' + ' | '.join(map(json.dumps,pieces))
        reply = row["reply"] if n == 32 else consult("", prompt, 3600, grammar=grammar, timeout=480).splitlines()
        assert len(reply) == n and set(reply) <= set(pieces)
        with target.open("x") as f:
            json.dump(dict(prompt=prompt, reply=reply, reused=n == 32), f, indent=2)
        print(n, ''.join(p[0] for p in reply), flush=True)


if __name__ == "__main__":
    sample()
