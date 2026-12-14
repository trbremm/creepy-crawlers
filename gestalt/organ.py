"""Expand a positional genome into the lab's native scalar modules."""
import json
from pathlib import Path

from volumes import engine, genome


def grow(cut=False):
    seed = json.loads(Path(__file__).with_name("decision.json").read_text())
    if cut:
        # Tie both costs at the immediate loss. First alternative wins ties.
        seed["modules"]["organ"]["genes"]["choose"][3] = "now.loss"
    step = compile_seed(seed)

    def decide(weights, fee, wrong=8, pause=3):
        if len(weights) != 4 or not any(weights) or any(
                type(x) is not int or x < 0 for x in (*weights, fee, wrong, pause)):
            raise ValueError("Expected integer counts with positive total and nonnegative integer costs")
        return step(dict(zip("abcd", weights), fee=fee, wrong=wrong, pause=pause))
    return decide


def compile_seed(seed):
    genes = seed["modules"]

    def expand(gene):
        op, *args = gene
        if op == "use":
            target = args.pop(0)
        wires = [dict(value=v) if isinstance(v, int) else v for v in args]
        if op == "use":
            return dict(use=target, inputs=dict(zip(genes[target]["inputs"], wires, strict=True)))
        return genome.node(op, *wires)

    modules = {
        name: dict(inputs=dict.fromkeys(spec["inputs"], "scalar"),
                   nodes={k: expand(g) for k, g in spec["genes"].items()},
                   outputs={k: dict(type="scalar", source=v) for k, v in spec["outputs"].items()})
        for name, spec in genes.items()
    }
    source = dict(version=1, entry=seed["entry"], modules=modules, cases=[])
    program = engine.Compiler(source).build(prune_dead=True)
    runner = engine.Runner.from_program(program)

    def step(pins):
        values = runner.step([(slots[0], engine.value_as(pins[k], "scalar"))
                              for k, slots in program["inputs"].items()])
        return dict(zip(program["outputs"], map(int, values), strict=True))

    return step
