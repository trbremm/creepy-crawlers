"""Frozen tissue probes. Compare command magnitude on a fresh motor field after silence."""

from .bud_life import *


def read(path):
    return json.loads(path.read_bytes())


def previous(path, g):
    if not g:
        return None
    d = read(path / f"birth-{g}.json")
    assert d["version"] == "buds-birth-v1"
    c = Unary(anatomy()[1])
    assert digest(c.board) == d["host"]
    for pair in d["families"]:
        for card in pair:
            assert set(card) == {"strand", "seed"} and len(card["seed"]) == 2
            c.read(card["strand"])
            assert np.max(np.abs(card["seed"])) <= 0.200001
    return d["families"]


@torch.no_grad()
def probe_generation(path, g, trials=4, offset=0):
    h, names = restore(path / f"lifetime-{g}.npz", previous(path, g))
    body = Body(h.c.board)
    stop = [False] * h.B
    initial = h.active.clone()
    results = {}
    try:
        for lesion in [False, True]:
            if lesion:
                h.active[:, h.n :] = 0
                h.refresh()
            measured = []
            distances = []
            normal = []
            for trial in range(trials):
                base = np.array(
                    [
                        next(
                            inputs(
                                99200 + (g + offset) * 1000 + trial * 100 + f, 1, True
                            )
                        )[:24]
                        for f in range(FAMILIES)
                    ]
                )
                forces = torch.tensor(base, dtype=torch.float32).repeat_interleave(
                    len(names) * 2, 0
                )
                states = []
                for sign in [1, -1]:
                    h.cold()
                    x = forces.clone()
                    x[:, :, 1] *= sign
                    row = []
                    obs = []
                    continuous = []
                    rolling = trial == 0 and not lesion
                    if rolling:
                        body.call(reset=h.B)
                    commands = []
                    for t in range(24 + max(DELAYS)):
                        h.wave(x[:, t] if t < 24 else torch.zeros(2))
                        pull = h.pull(body.drive)
                        if rolling:
                            reply = body.call(pull=pull.tolist(), hold=stop)
                        if t - 23 in DELAYS:
                            if rolling:
                                continuous.append([r[1] for r in reply])
                            commands.append(pull.tolist())
                            obs.append(h.signal.clone())
                    if rolling:
                        normal.append(continuous)
                    for pull in commands:
                        body.call(reset=h.B)
                        reply = body.call(pull=pull, hold=stop)
                        row.append([r[1] for r in reply])
                    measured.append(row)
                    states.append(torch.stack(obs))
                distances.append((states[0] - states[1]).norm(dim=2).numpy())

            def paired(values):
                a = np.array(values).reshape(
                    -1, 2, len(DELAYS), FAMILIES, len(names), 2
                )
                return (a[:, 0] - a[:, 1]) * [1000, -1000]

            key = "ablated" if lesion else "intact"
            results[key] = paired(measured)
            results[key + "_state"] = np.array(distances)
            if not lesion:
                results["continuous"] = paired(normal)
            h.active.copy_(initial)
            h.refresh()
        assert np.isfinite(results["intact"]).all()
        assert np.allclose(
            results["intact"][:, :, :, 0] if not g else results["intact"][:, :, :, -1],
            results["ablated"][:, :, :, 0]
            if not g
            else results["ablated"][:, :, :, -1],
            atol=1.0e-6,
        )
        np.savez_compressed(
            path / f"probe-{g}.npz", delays=DELAYS, names=names, **results
        )
        print(g, results["intact"].mean((0, 2, 4))[5], flush=True)
    finally:
        body.close()


@torch.no_grad()
def verify_checkpoint(path, g, offset=0):
    h, names = restore(path / f"partial-{g}.npz", previous(path, g))
    body = Body(h.c.board)
    try:
        body.call(reset=h.B)
        for pull, hold in read(path / f"prefix-{g}.json"):
            body.call(pull=pull, hold=hold)
        _, _, waves = schedule(g + offset, BLOCKS)
        force = torch.tensor(waves[:, 0, 12], dtype=torch.float32).repeat_interleave(
            2 * len(names), 0
        )
        h.wave(force)
        h.breathe()
        pull = h.pull(body.drive).tolist()
        assert dict(pull=pull, reply=body.call(pull=pull, hold=[False] * h.B)) == read(
            path / f"next-{g}.json"
        )
    finally:
        body.close()


def followup(path):
    torch.set_num_threads(1)
    path = path / "intermediate"
    path.mkdir()
    save(path / "condition.json", dict(threshold=0.65, offset=16, generations=1))
    generation(path, 0, None, 16, 0.65)
    verify_checkpoint(path, 0, 16)
    probe_generation(path, 0, offset=16)


if __name__ == "__main__":
    import sys

    path = Path(sys.argv[1])
    torch.set_num_threads(1)
    for g in range(4):
        verify_checkpoint(path, g)
        probe_generation(path, g)
