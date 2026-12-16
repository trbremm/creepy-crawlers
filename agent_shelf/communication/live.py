"""Greedy local calls. Store exact prompts and count cache hits separately."""

import hashlib
import json
import time
from contextlib import contextmanager
from urllib.request import Request

from agent_shelf.routing.collect import ENV, local_server

from .cases import source, task

PROMPTS = {
    "A": "Summarize this record in one short sentence for a colleague.",
    "B": "Copy all facts as space-separated name=value pairs. No commentary.",
    "C": "Give the first value and signed differences of the remaining values from it. Label each.",
    "literal": "Copy every named value literally. No commentary.",
    "relation": "Compare the first two measurements. State which is smaller or if equal.",
}
RECEIVE = (
    "Use only the message. Give four answers in order separated by spaces. "
    "Use numbers, YES, NO or UNKNOWN for missing information. No explanation."
)
GRAMMAR = 'root ::= item " " item " " item " " item\nitem ::= [0-9]+ | "YES" | "NO" | "UNKNOWN"'


def chat_prompt(system, message):
    return (
        f"<|im_start|>system\n{system}<|im_end|>\n"
        f"<|im_start|>user\n{message}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )


@contextmanager
def session(out):
    with (ENV / "models/qwen.gguf").open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    with local_server(out) as (client, url), (out / "calls.jsonl").open("x") as log:
        cache = {}

        def call(system, message, limit=48, grammar=None):
            prompt = chat_prompt(system, message)
            params = {
                "prompt": prompt,
                "temperature": 0,
                "seed": 1,
                "n_predict": limit,
                "cache_prompt": False,
            }
            if grammar:
                params["grammar"] = grammar
            key = hashlib.sha256(json.dumps(params).encode()).hexdigest()
            if key not in cache:
                start = time.monotonic()
                req = Request(
                    url + "/completion",
                    json.dumps(params).encode(),
                    {"Content-Type": "application/json"},
                )
                with client.open(req, timeout=180) as reply:
                    data = json.load(reply)
                row = {
                    "key": key,
                    "params": params,
                    "answer": data["content"].strip(),
                    "seconds": time.monotonic() - start,
                    "model": digest,
                    "inputs": data["tokens_evaluated"],
                    "outputs": data["tokens_predicted"],
                }
                cache[key] = row
                print(json.dumps(row), file=log, flush=True)
            return cache[key]

        yield call


def missing_lane(answers, fields):
    """Request at most one source value without consulting the answer key."""
    x, y = fields[:2]
    if len(answers) != 4:
        return x
    u, rel, v, _ = answers
    if not u.isdigit():
        return x
    if not v.isdigit():
        return y
    if rel != ("YES" if int(u) > int(v) else "NO"):
        return x
    return None


def trial(case, mode, call):
    evidence = source(case)
    calls = []

    def read(role, text=evidence):
        row = call(PROMPTS[role], text)
        calls.append(row)
        return row["answer"]

    label = mode
    mode = mode.removesuffix("+")
    if mode == "raw":
        packet = evidence
    elif mode == "exact":
        packet = source(case, True)
    elif mode in ("D", "shared", "duplicate"):
        first = read("literal")
        second = read(
            "literal" if mode == "duplicate" else "relation",
            evidence + "\nEarlier note: " + first if mode == "shared" else evidence,
        )
        packet = first + "\n" + second
    else:
        packet = read(mode)
    questions, expected = task(case)

    def receive(text):
        receiver = call(RECEIVE, text + "\n" + "\n".join(questions), 24, GRAMMAR)
        calls.append(receiver)
        return receiver["answer"].split()

    initial = answers = receive(packet)
    request = missing_lane(initial, case["fields"]) if label.endswith("+") else None
    if request:
        reply = dict(zip(case["fields"], case["values"]))[request]
        answers = receive(packet + f"\nRead {request}: {reply}")
    return {
        "case": case,
        "mode": label,
        "packet": packet,
        "questions": questions,
        "expected": expected,
        "answers": answers,
        "initial": initial,
        "request": request,
        "calls": [r["key"] for r in calls],
        "tokens": sum(r["inputs"] + r["outputs"] for r in calls),
    }
