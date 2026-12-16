"""Collect independent greedy completions through a private loopback llama server."""
from contextlib import contextmanager
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

HOME = Path(__file__).resolve().parent
ENV = HOME.parent / "dish" / ".venv"
PREFIX = "Return only one nonnegative integer in digits. No explanation. "
ROLES = [
    "You are the adder. Add the two input numbers.",
    "You are the distance reader. Give the absolute difference of the two input numbers.",
    "You are the maximum reader. Give the larger of the two input numbers.",
    "Solve the request. Decide whether to add the two numbers, find their absolute difference or give the larger one.",
]
TRAIN = [
    ["What is the sum of {} and {}?", "Add {} and {}.", "How many in total for {} and {}?", "Combine {} and {} into one total."],
    ["What is the gap between {} and {}?", "Find the absolute difference between {} and {}.", "How far apart are {} and {}?", "How much larger is the bigger of {} and {} than the smaller?"],
    ["What is the maximum of {} and {}?", "Choose the larger of {} and {}.", "Which is greater, {} or {}?", "Give the bigger number from {} and {}."],
]
NEW = [
    ["What total do {} and {} make together?", "Find their sum using {} with {}.", "I have {} shells and gain {}. How many now?", "Put {} beside {} and add them up.", "Two piles hold {} and {} stones. Count everything.", "How many legs altogether on bugs with {} and {} legs?"],
    ["Measure the gap from {} to {}.", "Give the difference in size for {} versus {}.", "Two lifts stop at floors {} and {}. How many floors apart?", "From {} to {}, how far is it?", "Scores are {} and {}. By how many did the winner win?", "A trail connects marks {} and {} on a ruler. What is its length?"],
    ["Take the greater value among {} and {}.", "Between {} and {}, report the maximum.", "Scores are {} and {}. What was the winning score?", "Keep just the larger value from {} versus {}.", "Two towers stand {} and {} metres tall. Height of the tallest?", "Which comes later when counting upwards, {} or {}?"],
]
VALUES = dict(train=[(2,7),(9,3),(4,6),(8,5),(12,4),(7,13),(16,9),(3,15),(21,8),(14,19),(25,11),(6,23)],
              matched=[(5,9),(13,6),(11,18),(22,7)], transfer=[(8,3),(7,16),(24,9),(13,21),(28,12),(15,26)])


def cases(split):
    for i, (a, b) in enumerate(VALUES[split]):
        for k, prompts in enumerate(NEW if split == "transfer" else TRAIN):
            yield f"{split}-{i}-{k}", prompts[i % len(prompts)].format(a,b), (a+b,abs(a-b),max(a,b))[k]


@contextmanager
def local_server(folder, *, slot_dir=None):
    folder.mkdir(exist_ok=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    cmd = [str(ENV/"llama/llama-server.exe"), "-m", str(ENV/"models/qwen.gguf"),
           "--host", "127.0.0.1", "--port", str(port), "-t", "4", "-c", "2048", "-np", "1"]
    if slot_dir is not None:
        cmd.extend(["--slot-save-path", str(slot_dir.resolve()), "--slots"])
    with (folder/"server.log").open("a") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(120):
                if proc.poll() is not None:
                    raise RuntimeError("Server stopped. Check server.log")
                try:
                    with client.open(url+"/health", timeout=1):
                        break
                except OSError:
                    time.sleep(.5)
            else:
                raise TimeoutError("Local model startup")
            yield client, url
        finally:
            proc.terminate()
            proc.wait()


def collect(folder, splits, case_source=cases, grammar_for=None, systems=None, role_grammars=None):
    with local_server(folder) as (client, url):
        for split in splits:
            for key, question, _ in case_source(split):
                prompts = systems if systems is not None else [PREFIX + role for role in ROLES]
                for j, system in enumerate(prompts):
                    path = folder / f"{key}-{j}.json"
                    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n"
                              f"<|im_start|>user\n{question}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
                    grammar = grammar_for(key) if grammar_for else None
                    if role_grammars is not None:
                        grammar = role_grammars[j]
                    if path.exists():
                        saved = json.loads(path.read_text())
                        assert saved["prompt"] == prompt and saved.get("grammar") == grammar
                        continue
                    params = dict(prompt=prompt, temperature=0, n_predict=12, cache_prompt=False, seed=1)
                    if grammar:
                        params["grammar"] = grammar
                    request = urllib.request.Request(url+"/completion", json.dumps(params).encode(),
                                                     {"Content-Type":"application/json"})
                    with client.open(request,timeout=120) as r:
                        data = json.load(r)
                    record = dict(prompt=prompt, raw=data["content"], tokens=data["tokens_predicted"])
                    if grammar_for or role_grammars is not None:
                        record.update(grammar=grammar, stop=data.get("stop_type"))
                    path.write_text(json.dumps(record))
                print(key, flush=True)


if __name__ == "__main__":
    folder = HOME / sys.argv[1]
    if sys.argv[2] == "train":
        collect(folder, ["train"])
    elif sys.argv[2] == "test" and (folder/"frozen.npz").exists():
        collect(folder, ["matched","transfer"])
    else:
        raise ValueError("Use train, freeze the router, then use test")
