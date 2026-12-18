"""Offline research bench. Only three named functions may run on invented tables."""
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import os
import socket
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import growth, exchange
from .catalog import ROOT

# gzip -n snapshot of 0640d9f5fa975abff9952a13d2457af5b1485c61:docs/argiope/catalog.json
CATALOG_SHA256 = "22655a18dc4841d89bebc79f01f6e42a3794cde461888dcb9e0db6adf2152247"
LESSONS = {
    "swap": ("2026-12-17-2113-can-highlife-infer-which-sensors-can-trade",
             "channel symmetry under pairwise exchange"),
    "forecast": ("thiago-pilot", "rolling forecasts for binary signals"),
    "recover": ("2026-12-17-2345-when-does-the-address-disappear",
                "unique recovery from reduced observations"),
}
ARMS = ("public", "taught", "rotated", "lookup")


def measure(method, rows):
    if method == "swap":
        from playground.highlife.swaps import infer
        pairs, _ = infer(dict(rows))
        return len(pairs)
    if method == "forecast":
        from thiago import Companion, ACTIONS
        observer, correct = Companion(), 0
        for x, y in rows:
            context = x >> 4
            correct += observer.predict(context, ACTIONS[:2]) == ACTIONS[y]
            observer.observe(context, ACTIONS[y])
        return correct
    if method == "recover":
        # Adapt address_timeline's unique-history count to binary labels.
        groups = defaultdict(set)
        for x, y in rows:
            groups[x >> 4].add(y)
        return sum(len(groups[x >> 4]) == 1 for x, _ in rows)
    raise ValueError("No supplier")


def teach(rotated):
    from .research_tasks import world, truth
    cards = {card["id"]: key for key, card in exchange.cards(exchange.ROOT).items()}
    lessons = list(LESSONS.values())
    for i, (method, (record, _)) in enumerate(LESSONS.items()):
        demo = world(43)
        if measure(method, demo) != truth(method, demo):
            raise ValueError("Demonstration failed")
        cue = lessons[(i + int(rotated)) % len(lessons)][1]
        exchange.review(cards[record], "assisted", cue)


def choose(arm, query):
    if arm == "lookup":
        hits = [method for method, (_, cue) in LESSONS.items()
                if len(exchange.words(query) & exchange.words(cue)) >= 2]
        if len(hits) == 1:
            return hits[0]
        # Same public fallback to isolate the value added by the hive database.
    methods = {v[0]: k for k, v in LESSONS.items()}
    ranked = growth.work_brief(query)["research"]
    for row in ranked:
        if (row["id"] in methods and row["in_checkout"]
                and row["first_source"] in ("matches", "unchecked")):
            return methods[row["id"]]


def attempt(arm):
    from .research_tasks import world, SEEDS, TASKS
    results = []
    for _, _, query in TASKS:
        method = choose(arm, query)
        counts = [measure(method, world(s)) for s in SEEDS] if method else None
        results.append([method, counts])
    return results


def worker(action, arm, folder):
    # Frozen catalog. Later publication of these very results cannot leak into replay.
    exchange.ROOT = Path(folder)
    os.environ.update(PANDORA_NEEDS_DB=str(Path(folder)/"trial.db"), PANDORA_GROWTH="1")
    with patch.object(socket.socket, "connect", side_effect=AssertionError("offline")):
        if action == "teach":
            teach(arm == "rotated")
        else:
            print(json.dumps(attempt(arm)))


def run():
    result = {}
    catalog = gzip.decompress(Path(__file__).with_name("trial_catalog.json.gz").read_bytes())
    if hashlib.sha256(catalog).hexdigest() != CATALOG_SHA256:
        raise ValueError("Unexpected trial catalog")
    studies = {row["genome"]["id"]: row for row in json.loads(catalog)["experiments"]}
    for arm in ARMS:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"docs/argiope/catalog.json"
            path.parent.mkdir(parents=True)
            path.write_bytes(catalog)
            for record, _ in LESSONS.values():
                item = studies[record]
                source = item["genome"]["sources"][0]
                # Exchange checks only dated log sources. Other records stay
                # unchecked, exactly as they did in the historical checkout.
                if source.startswith("log/"):
                    raw = (ROOT/source).read_bytes().replace(b"\r\n", b"\n")
                    if hashlib.sha256(raw).hexdigest() != item["sha256"][source]:
                        raise ValueError("Trial source changed " + source)
                    (root/source).parent.mkdir(parents=True, exist_ok=True)
                    (root/source).write_bytes(raw)
            for action in (["teach", "test"] if arm in ("taught", "rotated") else ["test"]):
                out = subprocess.check_output([sys.executable, "-B", "-m", "pandora.research_trial",
                                               action, arm, tmp], cwd=ROOT, timeout=60)
            result[arm] = json.loads(out)
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        worker(*sys.argv[1:])
    else:
        print(json.dumps(run(), indent=2))
