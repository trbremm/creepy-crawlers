"""Decide where to ask before revealing any measurements from the new consumer."""
from dataclasses import dataclass
import json
import subprocess

from mendel.experiment import ROOT, load
from pandora.primitive_search import learn, run

WORKER = "pandora/question_choice.cjs"
SOURCE = "insight/questions.py"
# Cited local script + port. No experiment IDs, procedure text or outcome fields.
PORTS = {
    ("mendel/heading.py", "Directed readout"): "component",
    ("playground/highlife/swaps.py", "Sensor swaps"): "equal",
    ("erasure/rest/school.py", "Rest memory"): "transition",
}


@dataclass(frozen=True, order=True)
class Probe:
    study: str
    port: str
    index: int
    values: tuple

    def readings(self, program):
        x, y, *scale = self.values
        change = run(program, (x, y))
        if self.port == "equal":
            return {int(change == 0)}
        if self.port == "transition":
            return {change}
        if self.port == "component" and len(scale) == 1 and scale[0] > 0:
            # Unknown units. Count a parent once in every compatible output bin.
            return {round(change, 10), round(change/scale[0], 10)}
        raise ValueError("Unsupported measurement")

    def record(self):
        return dict(study=self.study, port=self.port, index=self.index, inputs=list(self.values))


def clock():
    return learn([([8,16],8), ([0,8],8), ([16,24],8), ([0,9],9), ([9,18],9)])


def inventory(root=ROOT):
    """Project definitions down to source and part declarations only."""
    found = []
    home = root/"experiments"
    for path in sorted(home.rglob("*.json")):
        if path.is_relative_to(home/"site"):
            continue
        if not path.resolve().is_relative_to(root):
            raise ValueError("External experiment")
        try:
            item = load(path)
        except (ValueError, OSError):
            continue
        if not isinstance(item, dict) or item.get("id") != path.stem:
            continue
        sources, parts = item.get("sources"), item.get("parts")
        if not isinstance(sources, list) or not isinstance(parts, list):
            continue
        for (src, part), port in PORTS.items():
            if src in sources and part in parts and (root/src).is_file():
                found.append((path.relative_to(root).as_posix(), src, port))
    return found


def inputs(port):
    if port == "equal":
        return [(a,b) for a in (-1,1) for b in (-1,1)]
    if port == "transition":
        return [(0,1), (1,0)]
    if port != "component":
        raise ValueError("Unknown port")
    from mendel import heading as h
    board = h.grow(1)
    xyz = board["geometry"]["xyz"]
    return [(xyz[i][d], xyz[j][d], length)
            for i,j,length in board["bonds"][:4] for d in (2,0,1)]


def library(ports):
    return [Probe(path, port, index, values) for path, _, port in ports
            for index, values in enumerate(inputs(port))]


def partition(probe, candidates):
    """Replace possible numbers by local equality classes, hiding magnitudes."""
    bins = {}
    return [[bins.setdefault(value, len(bins)) for value in sorted(probe.readings(code))]
            for code in candidates]


def choose(candidates, probes):
    if not candidates:
        raise ValueError("No compatible candidates")
    probes = sorted(probes)
    report = dict(remaining=len(candidates), scores=[], selected=None)
    if len(candidates) == 1 or not probes:
        return report
    matrix = [partition(probe, candidates) for probe in probes]
    result = json.loads(subprocess.check_output(
        ["node", "--permission", "--allow-fs-read="+WORKER, WORKER],
        input=json.dumps(matrix).encode(), cwd=ROOT, timeout=15))
    for probe, worst in zip(probes, result["worst"], strict=True):
        report["scores"].append(dict(probe.record(), worst=worst))
    # Stable address breaks equal-cost ties only after the anonymous worker votes.
    if result["choices"]:
        report["selected"] = probes[result["choices"][0]].record()
    return report


def preview(candidates, root=ROOT):
    return choose(candidates, library(inventory(root)))


def observe(probe):
    """Trusted local adapters. The choice worker cannot call this function."""
    a,b = probe.values[:2]
    if probe.port == "component":
        from mendel import heading as h
        return float(h.axes(h.grow(1))[probe.index//3, (2,0,1)[probe.index%3]])
    if probe.port == "equal":
        from playground.highlife.swaps import infer
        pairs = {4*k+i:value for k in range(16) for i,value in ((1,a),(2,b))}
        allowed, _ = infer(pairs)
        return int((0,1) in allowed)
    if probe.port == "transition":
        # Synthetic analogue of erasure/rest/school.py's signed target.
        import numpy as np
        return int(np.diff([a,b])[0])
    raise ValueError("Unknown measurement")


def consult(candidates, probes, read=None):
    """Ask one external measurement at a time. Stop on a tie or contradiction."""
    if read is None:
        read = observe
    remaining, available, steps = list(candidates), list(probes), []
    while len(remaining) > 1:
        plan = choose(remaining, available)
        if plan["selected"] is None:
            break
        probe, = [p for p in available if p.record() == plan["selected"]]
        answer = round(read(probe), 10)
        before = len(remaining)
        remaining = [code for code in remaining if answer in probe.readings(code)]
        steps.append(dict(plan=plan, answer=answer, left=len(remaining)))
        if not remaining:
            raise ValueError("Measurement contradicts every candidate")
        if len(remaining) >= before:
            raise ValueError("Uninformative question")
        available.remove(probe)
    return dict(status="resolved" if len(remaining)==1 else "ambiguous",
                steps=steps, survivors=remaining)

def experiment():
    """Comparison only. Never feed an alternate route back into the primary run."""
    candidates = clock()["survivors"]
    probes = library(inventory())
    return {
        "full": consult(candidates, probes),
        "without_springs": consult(candidates, [p for p in probes if p.port != "component"]),
        "heights_only": consult(candidates, [p for p in probes if p.port != "component" or p.index%3 == 0]),
        "writes_only": consult(candidates, [p for p in probes if p.port == "transition"]),
    }



def command(opts):
    if opts.target != "experiments" or opts.shelf != "insight/shelf.json" or opts.check:
        raise ValueError("Question selection uses the local library and clock observations")
    if opts.details:
        result = experiment()
    else:
        result = preview(clock()["survivors"])
    if opts.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    elif opts.details:
        for name, trial in result.items():
            print(name, trial["status"])
            for step in trial["steps"]:
                pick = step["plan"]["selected"]
                print(" ", pick["port"], pick["index"], "observed",step["answer"],
                      "remaining",step["left"])
    else:
        print("Possible rules",result["remaining"])
        for path in sorted({s["study"] for s in result["scores"]}):
            probes = [s for s in result["scores"] if s["study"] == path]
            print(path, "|",len(probes),"probes | best worst case",min(s["worst"] for s in probes))
        pick = result["selected"]
        if pick:
            print("Ask",pick["study"],pick["port"],pick["index"],"on",pick["inputs"])
        else:
            print("No available question separates the candidates")
    return 0
