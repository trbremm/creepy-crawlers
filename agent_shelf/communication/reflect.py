"""Supplementary chat-format retry after all four C rule calls produced '?'."""

import argparse
import json
from pathlib import Path

from .growth import Slot, emit, local_server
from .live import chat_prompt
from .plastic import SEED, Bench, example, prefix, probes


def run(source, out):
    out.mkdir(parents=True, exist_ok=False)
    bench = Bench(out)
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for order in range(2):
            rules = []
            for phase in (0, 1):
                state = json.loads((source / f"state-{order}-{phase}.json").read_text())
                rows = state["rows"]
                previous = ("Earlier hypothesis: " + rules[-1] + "\n") if rules else ""
                prompt = chat_prompt(
                    "Describe the code in one short instruction. Name each word and whether to copy X or Y. Include exceptions.",
                    SEED + previous + "".join(map(example, rows)),
                )
                result = bench.slot.generate(prompt, 48)
                rules.append(result["text"].strip().replace("\n", " "))
                emit(out / f"reflection-{order}-{phase}.json", dict(prompt=prompt, result=result))
                print(ascii(rules[-1]), flush=True)

                def evaluate(stage, budget, fresh):
                    text, trace = prefix(rows, "C", budget, order, state["attempts"], rules)
                    bench.test(order, stage, "C2", text, trace, probes(fresh, phase))

                evaluate("repair" if phase else "initial", 6, False)
                if phase:
                    evaluate("transfer", 6, True)
                    evaluate("compressed", 4, True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--out", type=Path, required=True)
    opt = p.parse_args()
    run(opt.source, opt.out)
