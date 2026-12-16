"""Offline assay. Run python -m pandora.repeated_tissue after sampling."""
from pathlib import Path
import json
import random
import sys
import numpy as np
from mendel import octets, frankenbolt
from volumes.octets import Chain

HERE = Path(__file__).resolve().parents[1] / "results/2026-12-16/repeated-tissue"


def assay(boards, parent):
    size = len(boards)
    stop = 24 + 6*size
    split = 4 + size
    signals = [[.6, 0.] if i < 6 else [0., 0.] for i in range(stop)]
    live = Chain(boards)
    start = [live.step(x) for x in signals[:split]]
    # Include in-flight output and tissue history in the restart.
    saved = json.loads(json.dumps(live.snapshot()))
    end = [live.step(x) for x in signals[split:]]
    restored = Chain(boards)
    restored.resume(saved)
    assert end == [restored.step(x) for x in signals[split:]]
    assert restored.snapshot() == live.snapshot()
    trace = start + end
    copies = Chain([parent]*size)
    assert trace == [copies.step(x) for x in signals]
    quiet = Chain(boards)
    baseline = [quiet.step([0.,0.]) for x in signals]
    cut_trace = {}
    if size > 1:
        cut = Chain(boards)
        cut_quiet = Chain(boards)
        severed = [cut.step(x, cut=size//2)[-1] for x in signals]
        control = [cut_quiet.step([0.,0.], cut=size//2)[-1] for x in signals]
        assert severed == control
        cut_trace = dict(cut_tail=severed,cut_silence_tail=control)
    delta = np.linalg.norm(np.array(trace)-baseline, axis=2)
    peak = delta[:, -1]
    arrival = np.flatnonzero(peak > 1e-6)
    return dict(volumes=size, cells=sum(len(t.cells) for t in live.tissues),
                bonds=sum(len(t.i) for t in live.tissues), restart_tick=split,
                restart_equal=True, tiled_equal=True, cut_pulse_delta=0 if size>1 else None,
                first_tick=int(arrival[0])+1 if len(arrival) else None,
                peak_tick=int(peak.argmax())+1, peak=float(peak.max()),
                last=float(peak[-1]),ticks=stop), dict(stimulus=signals,live=trace,silence=baseline,**cut_trace)


def run(lengths):
    attempts = []
    def guard(event,args):
        if event in ("subprocess.Popen","socket.connect","os.system") or (
                event=="import" and args[0] in ("pandora.hive","agent_shelf.dish.words")):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    parent = frankenbolt.grow(frankenbolt.write())
    summary = {}
    for n in lengths:
        if n == 8:
            pieces = list(octets.alphabet())
        else:
            pieces = json.loads((HERE/f"sample-{n}.json").read_text())["reply"]
        assert len(pieces) == n
        card = octets.write(pieces)
        (HERE/f"genome-{n}.json").write_text(json.dumps(card,indent=2))
        boards = octets.grow(card)
        assert all(board==parent for board in boards)
        stats,trace = assay(boards,parent)
        rng = random.Random(20261216)
        counts = []
        for _ in range(100):
            shuffled = rng.sample(pieces,n)
            counts.append(len(octets.read(octets.write(shuffled))))
        stats.update(blocks=octets.read(card), shuffled_counts=counts)
        (HERE/f"trace-{n}.json").write_text(json.dumps(trace,allow_nan=False))
        summary[n] = stats
        print(n,{k:v for k,v in stats.items() if k not in ('blocks','shuffled_counts')},sum(counts)/100,flush=True)
    (HERE/'summary.json').write_text(json.dumps(dict(results=summary,blocked_attempts=attempts),indent=2))


if __name__ == "__main__":
    run([int(n) for n in sys.argv[1:]] or [8,32,64,128,256])
