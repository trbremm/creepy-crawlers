"""Exercise a frozen ribbon tape via the frozen tree router and phase socket."""
import json
from pathlib import Path
import sys

import numpy as np
import torch
import tmrib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ribbon/tree"), str(ROOT / "volumes")]
from phase_write_probe import PhaseReader, AMPLITUDE, FAST, LANES
from router_school import Router, address_labels, layout


@torch.no_grad()
def trial(router, tape, seed, placement, mode):
    rng = np.random.default_rng(placement)
    copies = (1, 2, 4)[placement % 3]
    _, distances = layout(3, "hyp", copies, placement, reach=0.5, use_phase=False, cone=25)
    links = router.links(distances, copies)
    labels = torch.tensor(address_labels(3))
    state = torch.zeros(1, 15, dtype=links.dtype)
    width = 8
    expected = rng.integers(0, 3, size=width)
    actual_write = expected.copy()
    tape_state = torch.zeros(1, width * tmrib.K * tmrib.D)
    matrix = tape.W(width)
    idle = torch.cat((torch.zeros(1, width, 1), torch.full((1, width, 3), 1 / 3)), -1)

    def tape_steps(enabled, symbols, repeats=tmrib.S):
        nonlocal tape_state
        x = torch.cat((enabled, tmrib.onehot(symbols, 3)[None]), -1)
        for _ in range(repeats):
            tape_state = tape.step(tape_state, x, matrix)

    tape_steps(torch.ones(1, width, 1), expected)
    placed = tape.out(tape_state, width).argmax(-1)[0].tolist()
    rows = []
    reader = PhaseReader()
    marker = np.full(LANES, -AMPLITUDE)
    previous_value = 0
    address = 0
    for index in range(60):
        # Every fourth valid request repeats its predecessor's value; withdrawals
        # end before the planned payload reaches the contact.
        address = (address + int(rng.integers(1, width))) % width
        value = previous_value if index % 4 == 1 else int(rng.integers(0, 3))
        withdrawn = index % 10 == 7
        delay = 3 + index % 3
        marker_delay = delay if mode != "split" else 0
        reader.begin()
        pending_phase = -reader.last
        tick_limit = 2 if withdrawn else 12
        writes = []
        for tick in range(tick_limit):
            state = router.tick(state, labels[address:address + 1], links)
            leaves = torch.nonzero(state[0, -width:] > 0.5).flatten().tolist()
            phase = pending_phase if tick >= marker_delay else reader.last
            marker += FAST * (AMPLITUDE * phase - marker)
            if writes or len(leaves) != 1:
                continue
            ready = reader.step(marker) if mode != "unguarded" else True
            if ready:
                target = leaves[0]
                delivered = value if tick >= delay else previous_value
                symbols = actual_write.copy()
                symbols[target] = delivered
                enable = torch.zeros(1, width, 1)
                enable[0, target, 0] = 1
                tape_steps(enable, symbols)
                actual_write = symbols
                writes.append(dict(tick=tick, address=target, value=delivered))

        # Cancellation explicitly flushes the request at this test adapter's
        # transport boundary, restoring the last acknowledged phase.
        marker[:] = reader.last * AMPLITUDE
        if not withdrawn:
            expected[address] = value
            previous_value = value
        for _ in range(tmrib.S):
            tape_state = tape.step(tape_state, idle, matrix)
        decoded = tape.out(tape_state, width).argmax(-1)[0].numpy()
        rows.append(dict(index=index, address=address, value=value, withdrawn=withdrawn,
                         payload_delay=delay, writes=writes, decoded=decoded.tolist(),
                         expected=expected.tolist(), mismatch=int((decoded != expected).sum()),
                         tape_only_mismatch=int((decoded != actual_write).sum())))
    return dict(seed=seed, placement=placement, mode=mode, placed=placed, requests=rows)


def main(output):
    weights = json.loads((ROOT / "ribbon/tree/results/router_mixed_reach_20261211.json").read_text())["weights"]
    tmrib.TAG = "_v3"
    outputs = []
    for seed in (1, 2, 3):
        router = Router().float()
        router.load_state_dict({k: torch.tensor(v) for k, v in weights[f"hyp:{seed}"].items()})
        router.radius.data.fill_(0.8)
        tape = tmrib.load("tape", seed)
        for placement in range(7601, 7604):
            for mode in ("paired", "split", "unguarded"):
                outputs.append(trial(router, tape, seed, placement, mode))
        print(f"Finished router and tape seed {seed}", flush=True)
    with Path(output).open("x", encoding="utf-8") as file:
        json.dump(outputs, file, allow_nan=False)


if __name__ == "__main__":
    main(sys.argv[1])
