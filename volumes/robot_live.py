"""Link stateful robot organs to a typed scalar motor board, executed by Node."""
from graphlib import TopologicalSorter
import json
from pathlib import Path
import subprocess

from . import artifacts as api, engine, genome
from .engine import keys, name, require

RUNNER = Path(__file__).with_suffix(".mjs")
LIVE_BODY = dict(inputs={"x_m": "m", "beat": "flag", "knocks": "ms[]", "recording": "xyz[]"},
                 outputs={"drive_mps": "m/s"}, tick_ms=200, frame="arena")
LIVE_PARTS = {
    "adaptive_clock": dict(inputs={"beat": "flag"}, outputs={"tick": "flag"}, parameters=["mode"]),
    "tap_ear": dict(inputs={"rows": "xyz[]"}, outputs={"detection": "peaks"}, parameters=[]),
    "knock_ear": dict(inputs={"phrase": "ms[]", "sensor": "peaks"},
                      outputs={"word": "label", "stationary": "label"}, parameters=["lessons"]),
    "word_is": dict(inputs={"word": "label"}, outputs={"match": "flag"}, parameters=["label"]),
}


def compile_live(dna):
    from .robot import scalar_board
    require(isinstance(dna["genes"], list), "Expected genes")
    units = {"@"+k: v for k, v in LIVE_BODY["inputs"].items()}
    ids, organs, scalar = set(), {}, []
    for gene in dna["genes"]:
        keys(gene, ("id", "part", "inputs"), ("params",))
        key = name(gene["id"])
        require(key not in ids, f"Duplicate gene {key}")
        ids.add(key)
        spec = LIVE_PARTS.get(gene["part"])
        if not spec:
            scalar.append(gene)
            continue
        keys(gene["inputs"], spec["inputs"])
        keys(gene.get("params", {}), spec["parameters"])
        organs[key] = gene
        units.update({key+"."+k: v for k, v in spec["outputs"].items()})

    order = TopologicalSorter()
    for key, gene in organs.items():
        order.add(key)
        for port, source in gene["inputs"].items():
            unit = LIVE_PARTS[gene["part"]]["inputs"][port]
            if (type(source) is bool and unit == "flag") or (unit == "peaks" and source is None):
                continue
            require(isinstance(source, str) and units.get(source) == unit,
                    f"{key}.{port} needs {unit}, got {source!r}")
            if not source.startswith("@"):
                order.add(key, source.split(".")[0])

    # The scheduler supplies only declared physical scalars and organ flags.
    bridges = {"x_m": "@x_m", "beat": "@beat"}
    for source, unit in units.items():
        if unit == "flag" and not source.startswith("@"):
            bridges[f"signal_{len(bridges)}"] = source
    aliases = {source: "@"+slot for slot, source in bridges.items()}
    wired = []
    for gene in scalar:
        inputs = {}
        for port, source in gene["inputs"].items():
            if isinstance(source, str) and source.startswith("@"):
                require(source in aliases, f"Unavailable scalar input {source}")
            inputs[port] = aliases.get(source, source)
        wired.append(dict(gene, inputs=inputs))
    body = dict(inputs={slot: units[src] for slot, src in bridges.items()}, outputs=LIVE_BODY["outputs"])
    descriptor = scalar_board(dict(dna, genes=wired, cases=[]), body)
    program = engine.Compiler(descriptor).build(prune_dead=True)
    _, _, seed = genome.variant(genome.gene("flash every 8 ticks"), "signed")
    payload = dict(kind="robot_live", robot=dict(body=dna["body"], genome_sha256=api.digest(dna),
                                                **LIVE_BODY),
                   organs=[organs[k] for k in order.static_order()], bridges=bridges, program=program,
                   seed=seed["payload"]["cases"][0]["program"], cases=dna["cases"])
    # The linker supplies hashes of the actual local implementations and frozen weights.
    payload["references"] = invoke("references", {})
    artifact = dict(format=api.FORMAT, version=1, payload=payload, sha256=api.digest(payload))
    api.verify(artifact)
    return artifact


def invoke(action, payload):
    proc = subprocess.run(["node", str(RUNNER), action], input=api.encode(payload),
                          encoding="utf-8", capture_output=True)
    require(proc.returncode == 0, proc.stderr.strip())
    return json.loads(proc.stdout)


def verify_live(payload):
    return invoke("verify", payload)["message"]


def stream_live(payload, rows):
    with subprocess.Popen(["node", str(RUNNER), "stream"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, encoding="utf-8") as proc:
        try:
            print(api.encode(payload), file=proc.stdin, flush=True)
            for row in rows:
                print(api.encode(row), file=proc.stdin, flush=True)
                reply = proc.stdout.readline()
                require(reply, "Live robot stopped during replay")
                data = json.loads(reply)
                require("error" not in data, data.get("error"))
                if row is not None:
                    yield data
        finally:
            proc.stdin.close()
