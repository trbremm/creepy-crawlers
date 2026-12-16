"""Online prompt growth. The journal is durable and the KV slot is rebuildable."""

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.request import Request

from agent_shelf.routing.collect import ENV, local_server

SEED = (
    "Learn the local vocabulary from corrected examples. Follow your latest working rule "
    "unless corrected. Answer each question briefly. When asked for a rule, write one "
    "short reusable instruction for yourself."
)
START = f"<|im_start|>system\n{SEED}<|im_end|>\n"
ASK = "<|im_start|>assistant\n<think>\n\n</think>\n\n"
END = "<|im_end|>\n"
WINDOW = 2048


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def emit(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def demo():
    for a, b in [(68, 82), (35, 74), (61, 89), (92, 31)]:
        yield {
            "question": f"Before = {a}. After = {b}. What is moss? Reply with the number only.",
            "answer": str(b),
        }


def user(text):
    return "<|im_start|>user\n" + text + END + ASK


def clean(text):
    if not isinstance(text, str) or not text.strip() or "<|" in text:
        raise ValueError("Expected nonempty plain text without role markers")
    return text


def transcript(history, rules=True):
    prompt = START
    for row in history:
        prompt += user(row["question"]) + row["response"] + END
        feedback = "Verified answer: " + row["answer"] + "."
        if row.get("correction"):
            feedback += " " + row["correction"]
        if rules:
            prompt += (
                user(feedback + " Write your updated working rule for the next turn.")
                + row["rule"]
                + END
            )
        else:
            prompt += "<|im_start|>user\n" + feedback + END
    return prompt


class Slot:
    def __init__(self, client, url):
        self.client, self.url = client, url

    def post(self, path, **params):
        req = Request(
            self.url + path, json.dumps(params).encode(), {"Content-Type": "application/json"}
        )
        with self.client.open(req, timeout=180) as r:
            return json.load(r)

    def size(self, text):
        return len(
            self.post("/tokenize", content=text, add_special=True, parse_special=True)["tokens"]
        )

    def generate(self, prompt, limit, cache=True):
        result = self.post(
            "/completion",
            prompt=prompt,
            n_predict=limit,
            temperature=0,
            seed=1,
            cache_prompt=cache,
            id_slot=0,
            stop=["<|im_end|>"],
        )
        if result.get("truncated"):
            raise ValueError("Server truncated history")
        return {
            "text": result["content"],
            "timings": result["timings"],
            "evaluated": result["tokens_evaluated"],
            "cached": result.get("tokens_cached"),
        }

    def snapshot(self, action, name):
        return self.post("/slots/0?action=" + action, filename=name)


def step(history, event, slot):
    question, answer = clean(event["question"]), clean(event["answer"])
    correction = clean(event["correction"]) if "correction" in event else ""
    if slot.size(answer + " " + correction) > 128:
        raise ValueError("Keep feedback within 128 tokens")
    if slot.size(START + user(question)) > WINDOW // 2 - 256:
        raise ValueError("Leave room to inherit at least the previous turn")
    prior = list(history)
    while True:
        prompt = transcript(prior) + user(question)
        # A fixed allowance keeps feedback length from changing the current answer.
        if slot.size(prompt) + 256 < WINDOW:
            break
        if not prior:
            raise ValueError("One event exceeds context capacity")
        prior.pop(0)
    if history and not prior:
        raise ValueError("No previous rule fits. Preserve the checkpoint and shorten the question.")
    response = slot.generate(prompt, 24)
    row = {
        "question": question,
        "answer": answer,
        "correction": correction,
        "response": response["text"],
        "correct": response["text"].strip().casefold() == answer.strip().casefold(),
        "rule": "",
        "dropped": len(history) - len(prior),
        "answer_call": response,
    }
    rule_prompt = transcript(prior + [row])[: -len(END)]
    lesson = slot.generate(rule_prompt, 48)
    row.update(rule=clean(lesson["text"]), rule_call=lesson)
    return prior + [row]


def checkpoint(folder):
    head = json.loads((folder / "head.json").read_text(encoding="utf-8"))
    if head["seed"] != SEED or head["prompt"] != transcript(head["history"]):
        raise ValueError("Context does not match the journal")
    if not 0 < len(head["history"]) <= head["age"]:
        raise ValueError("Invalid history length")
    for row in head["history"]:
        if row["rule"] != row["rule_call"]["text"] or row["response"] != row["answer_call"]["text"]:
            raise ValueError("Edited reply or rule")
    return head


def inspect(folder):
    head = checkpoint(folder)
    slot = folder / "context.bin"
    if not slot.is_file() or fingerprint(slot) != head["digest"]:
        raise ValueError(
            "KV checkpoint missing or changed. The transcript can still seed a new branch."
        )
    return {
        "age": head["age"],
        "active": len(head["history"]),
        "saved": head["saved"]["n_saved"],
        "rule": head["history"][-1]["rule"],
    }


def lineage(out, events, parent=None, probe=None):
    model = fingerprint(ENV / "models/qwen.gguf")
    history = []
    age = 0
    if parent:
        state = checkpoint(parent)
        if model != state["model"]:
            raise ValueError("Different checkpoint or seed")
        history, age = state["history"], state["age"]
    out.mkdir(parents=True, exist_ok=False)
    slot_path = out / "context.bin"
    restore = None
    with local_server(out, slot_dir=out) as (client, url):
        slot = Slot(client, url)
        if parent:
            path = parent / "context.bin"
            if path.exists() and fingerprint(path) == state["digest"]:
                shutil.copyfile(path, slot_path)
                restore = slot.snapshot("restore", slot_path.name)
            else:
                restore = "rebuild from text"
        for event in events:
            history = step(history, event, slot)
            age += 1
            row = history[-1]
            saved = slot.snapshot("save", "pending.bin")
            os.replace(out / "pending.bin", slot_path)
            head = {
                "model": model,
                "seed": SEED,
                "age": age,
                "history": history,
                "parent": str(parent.resolve()) if parent else None,
                "restore": restore,
                "saved": saved,
                "prompt": transcript(history),
                "digest": fingerprint(slot_path),
            }
            emit(out / f"turn-{age:06}.json", row)
            emit(out / "head.json", head)
            print(age, row["response"].strip(), row["rule"].strip(), flush=True)
        if not history:
            raise ValueError("Provide a teaching event or parent context")
        if parent and age == state["age"] and not (out / "head.json").exists():
            if not slot_path.exists():
                slot.generate(transcript(history), 1)
                state["saved"] = slot.snapshot("save", slot_path.name)
                state["digest"] = fingerprint(slot_path)
            emit(out / "head.json", dict(state, parent=str(parent.resolve()), restore=restore))
        if probe:
            question = user(clean(probe["question"]))
            answers = {}
            examples = START + "".join(user(r["question"]) + r["answer"] + END for r in history)
            for name, text in (
                ("inherited", transcript(history)),
                ("cold", START),
                ("without_rule_turns", transcript(history, False)),
                ("examples_only", examples),
                ("rebuilt", transcript(history)),
            ):
                if slot.size(text + question) + 24 >= WINDOW:
                    raise ValueError("Probe exceeds the remaining context")
                result = slot.generate(text + question, 24, cache=name == "inherited")
                answers[name] = dict(result, correct=result["text"].strip() == probe["answer"])
            emit(out / "probe.json", {"event": probe, "restore": restore, "arms": answers})
            print({k: v["text"] for k, v in answers.items()})
    return 0


def run(args):
    if not args.out or args.reference or args.limit is not None:
        raise ValueError("Use grow-context --out NEW_DIRECTORY with the local model")
    if args.events is None:
        stream = list(demo())
        if args.parent or args.probe:
            if not args.parent:
                raise ValueError("Probing requires a parent or teaching events")
            probe = json.loads(args.probe.read_text(encoding="utf-8")) if args.probe else stream[2]
            return lineage(args.out, [], args.parent, probe)
        return lineage(args.out, stream[:2], None, stream[2])
    probe = json.loads(args.probe.read_text(encoding="utf-8")) if args.probe else None

    def events(lines):
        for line in lines:
            if line.strip():
                yield json.loads(line)

    if args.events == "-":
        return lineage(args.out, events(sys.stdin), args.parent, probe)
    with Path(args.events).open(encoding="utf-8-sig") as src:
        return lineage(args.out, events(src), args.parent, probe)
