"""Check distinct frozen averaged relay seeds before comparing geometry."""
import argparse
from .pascal_bank import Relay, run, ROOT, sha256, json, np
from .export_relay import export, _build_reference, LIB


def load():
    relays = {}
    hashes, weights = set(), set()
    for seed in (1,2,3):
        source = LIB/f"parts/relay_avg_s{seed}.pt"
        meta = json.loads(source.with_suffix(".json").read_bytes())
        if (meta["name"],meta["seed"],meta["job"],meta["port"]["lag"]) != (source.stem,seed,"relay",1):
            raise ValueError("Checkpoint identity mismatch")
        # In-memory negative controls only. The production exporter requires ready, unheld s3.
        data, test = export() if seed==3 else _build_reference(source)
        lane = Relay(data)
        weight_id = sha256(json.dumps(data["weights"],sort_keys=True).encode()).hexdigest()
        if data["source_sha256"] in hashes or weight_id in weights:
            raise ValueError("Duplicate relay identity")
        hashes.add(data["source_sha256"])
        weights.add(weight_id)
        if seed==3 and data != json.loads((ROOT/"boards/relay.weights.json").read_text()):
            raise ValueError("Original export mismatch")
        errors = []
        for case in test["cases"]:
            ticks = case["ticks"]
            out = lane.apply(np.array([t["inputs"]["signal"] for t in ticks]))
            errors.append(float(np.max(np.abs(out-[t["outputs"]["first"] for t in ticks]))))
        if max(errors)>1e-10:
            raise ValueError("DenseStrip mismatch")
        lane.checks = dict(weights=weight_id, reference_errors=errors,
                           ready=meta["ready"], held=bool(meta.get("held")))
        relays[seed] = lane
        print(lane.identity, lane.checks, flush=True)
    return relays


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    all_runs = {}
    for seed, relay in load().items():
        record = run(relay)
        record["checks"] = relay.checks
        all_runs[seed] = record
    if args.out:
        with open(args.out,"x",encoding="utf-8") as file:
            json.dump(all_runs,file,allow_nan=False)
