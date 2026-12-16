"""Fresh waves, paired brake histories and inherited development in the rolling twin."""

from .somatic_buds import *
from .shadow import digest

FOUNDERS = [
    "fixed",
    "genome",
    "tissue",
    "both",
    "random",
    "displaced",
    "seam",
    "fast",
    "unit",
]
DESC = ["both", "strand", "seed", "neither", "swapped", "inverted", "unit"]
FAMILIES = 16
BLOCKS = 24
DELAYS = [0, 1, 2, 4, 8, 16, 32, 64, 128]


def birth(c, g, names, previous, offset=0):
    lengths, bend = births(c)
    lengths, bend = lengths[offset:], bend[offset:]
    ls = []
    states = []
    for f in range(FAMILIES):
        for name in names:
            for twin in range(2):
                count = lengths[f, 0]
                z = bend[f, 0].copy() if not g else np.zeros_like(bend[f, 0])
                if g:
                    p = previous[f][twin]
                    if name == "unit":
                        p = previous[f][twin + 2]
                    if name not in ("seed", "neither"):
                        count = c.read(p["strand"])
                    if name not in ("strand", "neither"):
                        seed = (
                            previous[f][1 - twin]["seed"]
                            if name == "swapped"
                            else p["seed"]
                        )
                        z[c.docks] = np.asarray(seed) * (
                            -1 if name == "inverted" else 1
                        )
                ls.append(c.read(c.write(count)))
                states.append(z)
    return np.array(ls), np.array(states)


def inherit(h, names):
    cards = []
    for f in range(FAMILIES):
        pair = []
        for m in ["both", "unit"]:
            for t in range(2):
                i = 2 * (len(names) * f + names.index(m)) + t
                pair.append(
                    dict(
                        strand=h.c.write(h.lengths[i].tolist()),
                        seed=(0.2 * h.bend[i, h.docks]).tolist(),
                    )
                )
        cards.append(pair)
    return dict(version="buds-birth-v1", host=digest(h.c.board), families=cards)


def schedule(g, blocks):
    rng = np.random.default_rng(5500 + g)
    order = np.array([rng.permutation([0, 1] * (blocks // 2)) for _ in range(FAMILIES)])
    gaps = rng.permutation(np.tile([0, 4, 8, 16], blocks // 4))
    waves = np.array(
        [
            np.stack(list(inputs(7300 + f + 100 * g, blocks, True)))[:, :24]
            for f in range(FAMILIES)
        ]
    )
    waves[:, :, :, 1] *= 1 - 2 * order[:, :, None]
    return order, gaps, waves


def setup(g, previous, offset=0, threshold=0.1):
    K, F, _, _ = anatomy()
    c = Unary(F)
    names = DESC if g else FOUNDERS
    ls, z = birth(c, g, names, previous, offset)
    modes = [m for _ in range(FAMILIES) for m in names for _ in range(2)]
    h = Growing(c, K, F, 4050 + g + offset, ls, z, modes, threshold=threshold)
    h.clear = torch.tensor([m == "fast" for m in modes])
    if not g:
        target = [i for i, m in enumerate(modes) if m in ("random", "displaced")]
        source = [i - 2 * (names.index(modes[i]) - names.index("both")) for i in target]
        offset = np.random.default_rng(121).integers(1, 107, (len(target), 2000))
        for j, i in enumerate(target):
            if modes[i] == "displaced":
                offset[j] = 53
        h.matched = (target, source, torch.tensor(offset))
    return h, names


def snapshot(h, path, g):
    arrays = {k: x.numpy() for k, x in vars(h).items() if isinstance(x, torch.Tensor)}
    np.savez_compressed(path, version=1, g=g, t=h.t, w=h.w, **arrays)


def restore(path, previous):
    with np.load(path) as a:
        assert int(a["version"]) == 1
        h, names = setup(int(a["g"]), previous)
        for k in a.files:
            if k not in ("version", "g", "t", "w"):
                setattr(h, k, torch.from_numpy(a[k]))
        h.t, h.w = int(a["t"]), int(a["w"])
        h.rest = h.bend[:, : h.n].view(h.B, 1, 1, h.n)
        h.refresh()
        h.mature = None
        return h, names


@torch.no_grad()
def generation(path, g, previous, offset=0, threshold=0.1):
    h, names = setup(g, previous, offset, threshold)
    order, gaps, waves = schedule(g + offset, BLOCKS)
    body = Body(h.c.board)
    prefix = []
    samples = []
    records_at = []
    event_state = []
    early = []
    try:
        body.call(reset=h.B)
        for b, gap in enumerate(gaps):
            x = torch.tensor(waves[:, b], dtype=torch.float32).repeat_interleave(
                2 * len(names), 0
            )
            brake = (
                np.repeat(order[:, b], 2 * len(names)) == np.arange(h.B) % 2
            ).tolist()
            for t in range(24 + int(gap) + 9):
                force = x[:, t] if t < 24 else torch.zeros(2)
                h.wave(force)
                h.breathe()
                pull = h.pull(body.drive).tolist()
                hold = brake if 24 + gap <= t < 29 + gap else [False] * h.B
                reply = body.call(pull=pull, hold=hold)
                if b == 0 and t < 12:
                    prefix.append([pull, hold])
                dose = torch.tensor([r[0] for r in reply])
                if b in [0, 11, 23] and t in [0, 23, 25 + gap]:
                    samples.append(dict(step=h.t, pull=pull, body=reply))
                if dose.max() > 0:
                    before = h.count.clone()
                    saturated = (h.bend.abs() >= 1).sum(1)
                    loops = h.loops.clone()
                    emit = h.learn(dose)
                    if emit.any():
                        records_at.append([h.t, int(emit.sum()), float(h.peak.max())])
                        ix = torch.where(emit)[0]
                        event_state.extend(
                            torch.stack(
                                [
                                    ix,
                                    before[ix],
                                    saturated[ix],
                                    (h.bend[ix].abs() >= 1).sum(1),
                                    loops[ix],
                                    h.loops[ix],
                                ],
                                1,
                            ).tolist()
                        )
                    assert ((h.count - before) == emit.long()).all()
                    if (emit & h.clear).any():
                        body.call(clearActivity=torch.where(emit & h.clear)[0].tolist())
                if b == 0 and t == 11:
                    snapshot(h, path / f"partial-{g}.npz", g)
                    save(path / f"prefix-{g}.json", prefix)
                if b == 0 and t == 12:
                    save(path / f"next-{g}.json", dict(reply=reply, pull=pull))
            if b == 7:
                early = h.count.tolist()
            if b in (7, 15, 23):
                print(g, b + 1, h.count.float().mean().item(), flush=True)
        assert torch.isfinite(h.bend).all()
        snapshot(h, path / f"lifetime-{g}.npz", g)
        if not g:
            q = h.count.reshape(FAMILIES, -1, 2)
            assert torch.equal(q[:, 3], q[:, 4]) and torch.equal(q[:, 4], q[:, 5])
        save(
            path / f"audit-{g}.json",
            dict(
                names=names,
                gaps=gaps.tolist(),
                samples=samples,
                growth=records_at,
                early=early,
            ),
        )
        np.savez_compressed(
            path / f"events-{g}.npz", events=np.asarray(event_state, dtype=np.int32)
        )
        np.savez_compressed(
            path / f"writes-{g}.npz",
            ticks=[a[0] for a in h.history],
            writes=np.array([a[1] for a in h.history]),
            pressure=np.array([a[2] for a in h.history]),
        )
        card = inherit(h, names)
        save(path / f"birth-{g + 1}.json", card)
        return card["families"]
    finally:
        body.close()


def lives(path):
    torch.set_num_threads(1)
    old = None
    for g in range(4):
        old = generation(path, g, old)


if __name__ == "__main__":
    import sys

    lives(Path(sys.argv[1]))
