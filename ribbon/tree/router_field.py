"""Transfer the frozen half-length router to independently jittered receiver clouds."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from geom import frames, hyp_apply, hyp_dist, hyp_fwd, hyp_rot, place
from router_school import COPIES, Router, live_labels


ARMS = ("unpaired", "paired", "phase", "radial")
PLACEMENTS = (6121, 6122, 6123)
SEEDS = (1, 2, 3)
REACH = 0.5
CONE = np.cos(np.deg2rad(25))
SOURCE = Path(__file__).with_name("results") / "router_mixed_reach_20261211.json"


def relative(origin, target):
    return (target - origin) / (1 - origin.conj() * target)


def aperture(ray, axis):
    return (ray * axis.conj()).real >= CONE * np.abs(ray) * np.abs(axis)


def layout(depth, copies, placement):
    tree, layers = frames(depth, 0.7, 1, "hyp")
    parents = np.stack(tree[:len(tree) // 2])
    angles = np.array([0.7, -0.7])
    axes = np.exp(1j * angles)
    rng = np.random.default_rng(placement)

    def jitter(shape):
        return rng.uniform(0, 0.05, shape) * np.exp(2j * np.pi * rng.random(shape))

    receivers = np.concatenate([
        place([frame], "hyp", jitter(copies))[0] for frame in tree[1:]
    ]).reshape(-1, copies)
    offsets = jitter((len(parents), 2, copies))
    local = axes[:, None] * np.tanh(REACH / 2) + offsets
    mappings = parents.transpose(1, 2, 0)[..., None, None]
    emitters = hyp_apply(mappings, local).reshape(-1, copies)
    tip_offsets = axes[:, None] * np.tanh((REACH + 0.12) / 2) + offsets
    tips = hyp_apply(mappings, tip_offsets).reshape(emitters.shape)
    # Transport the fork's local orientation through its Möbius map at each
    # sampled emitter. The unpaired receiver never looks up an axis marker.
    denominator = parents[:, 1, 0, None, None] * local + parents[:, 1, 1, None, None]
    tangent = (axes[:, None] / denominator**2).reshape(emitters.shape)
    marker = relative(emitters, tips)

    socket_frames = [parent @ hyp_rot(angle) @ hyp_fwd(REACH)
                     for parent in parents for angle in angles]
    rival_angles = np.deg2rad([-50, 50])
    rival_centers = np.tanh((1 - REACH) / 2) * np.exp(1j * rival_angles)
    rivals = np.stack([
        place([frame], "hyp", (rival_centers[:, None] + jitter((2, copies))).ravel())[0]
        for frame in socket_frames
    ])
    phases = np.asarray(layers)
    receiver_phase = np.repeat(phases[1:], copies)
    emitter_phase = np.repeat(phases[:len(parents)], 2 * copies)
    phase_ok = (receiver_phase[:, None] - emitter_phase[None, :]) % 3 == 1

    return (receivers, emitters, tangent, marker, rivals, phase_ok,
            place(tree, "hyp", np.array([0j]))[:, 0])


def hearing(cloud, model):
    receivers, emitters, tangent, marker, rivals, phase_ok, _ = cloud
    sockets, copies = emitters.shape
    ray = relative(emitters.ravel()[None, :], receivers.reshape(-1, 1))
    distances = hyp_dist(emitters.ravel()[None, :], receivers.reshape(-1, 1))
    radial = torch.sigmoid(32 * (model.radius - torch.as_tensor(distances, dtype=torch.float32)))
    masks = {
        "unpaired": aperture(ray, tangent.ravel()),
        "paired": aperture(ray, marker.ravel()),
        "phase": phase_ok,
        "radial": np.ones_like(phase_ok),
    }

    # Extra same-phase rivals for each socket in isolation. The intended
    # receiver uses the very same samples as in the assembled router.
    challenge = np.concatenate((receivers, rivals), axis=1)
    ray = relative(emitters[:, None, :], challenge[:, :, None])
    distances = hyp_dist(emitters[:, None, :], challenge[:, :, None])
    challenge_radial = torch.sigmoid(32 * (model.radius - torch.as_tensor(distances, dtype=torch.float32)))
    challenge_masks = {
        "unpaired": aperture(ray, tangent[:, None, :]),
        "paired": aperture(ray, marker[:, None, :]),
        "phase": np.ones_like(ray, dtype=bool),
        "radial": np.ones_like(ray, dtype=bool),
    }
    for arm in ARMS:
        links = (radial * torch.as_tensor(masks[arm])).reshape(-1, sockets, copies).mean(dim=2).T.contiguous()
        challenge_links = (challenge_radial * torch.as_tensor(challenge_masks[arm])).mean(dim=2)
        yield arm, links, challenge_links


def step(model, state, labels, links, root_on):
    activity = model.logits(state, labels, links).sigmoid()
    receivers = activity.reshape(len(state), state.shape[1] - 1, -1).mean(dim=2)
    return torch.cat((torch.full_like(state[:, :1], root_on), receivers), dim=1)


def rollout(model, state, labels, links, root_on, ticks):
    for _ in range(ticks):
        state = step(model, state, labels, links, root_on)
        yield state


def measure(states, wanted, deadline):
    tail = states[deadline - 1:]
    active = tail > 0.5
    good = (active == wanted).all(dim=2)
    return dict(
        passed=int(good.all(dim=0).sum()), cases=wanted.shape[0],
        exact_by_tick=(states > 0.5).eq(wanted).all(dim=2).sum(dim=1).tolist(),
        target_min=float(tail[:, wanted].min()) if wanted.any() else None,
        other_max=float(tail[:, ~wanted].max()),
    )


def run_case(model, labels, links, start, deadline, wanted, root_on=True):
    states = torch.stack(list(rollout(model, start, labels, links, root_on, deadline + 2)))
    leaves = (wanted.shape[1] + 1) // 2
    result = measure(states[:, :, -leaves:], wanted[:, -leaves:], deadline)
    unexpected = (states[deadline - 1:] > 0.5) & ~wanted
    result["max_extra_nodes"] = int(unexpected.sum(dim=2).max())
    return result, states[-1]


def paths(leaves):
    wanted = torch.zeros(leaves, 2 * leaves - 1, dtype=torch.bool)
    rows = torch.arange(leaves)
    nodes = leaves - 1 + rows
    while True:
        wanted[rows, nodes] = True
        if not nodes.any():
            return wanted
        nodes = (nodes - 1) // 2


def score(model, links, challenge_links, depth, placement):
    labels, varied = live_labels(depth, 1000 + placement)
    leaves = len(labels)
    wanted = paths(leaves)
    if depth == 3:
        old, new = torch.where(~torch.eye(leaves, dtype=torch.bool))
    else:
        old = torch.arange(leaves).repeat_interleave(4)
        new = old ^ torch.tensor([1, 3, leaves // 2, leaves - 1]).repeat(leaves)

    fresh, live = run_case(model, labels, links, torch.zeros_like(wanted, dtype=torch.float32),
                           depth + 1, wanted)
    changed, _ = run_case(model, varied[new], links, live[old], depth, wanted[new])
    withdrawn, _ = run_case(model, labels, links, live, depth + 1,
                            torch.zeros_like(wanted), root_on=False)
    active_gate = model.gate.sum().sigmoid()
    challenge = (model.read_bias + model.read_gain * active_gate * challenge_links).sigmoid()
    challenge = challenge.reshape(-1, 3, challenge_links.shape[1] // 3).mean(dim=2)
    challenge_wanted = torch.zeros_like(challenge, dtype=torch.bool)
    challenge_wanted[:, 0] = True
    competition = measure(challenge[None], challenge_wanted, 1)
    return dict(fresh=fresh, changed=changed, withdrawn=withdrawn, competition=competition)


def replay(model, links, centers, placement):
    labels, varied = live_labels(3, 1000 + placement)
    blank = torch.zeros(1, 15)
    live = list(rollout(model, blank.expand(8, -1), labels, links, True, 6))[-1]
    bits = 1 << torch.arange(15)
    traces = []
    for index, start in enumerate(torch.cat((live, blank))):
        state = start.expand(8, -1)
        ticks = [state, *rollout(model, state, labels if index == 8 else varied, links, True, 6)]
        traces.append(torch.stack([(tick > 0.5).long() @ bits for tick in ticks], dim=1).tolist())
    parents = links.reshape(14, 14, -1).mean(dim=2).argmax(dim=0) // 2
    return dict(points=list(zip(centers.real.tolist(), centers.imag.tolist())),
                parents=parents.tolist(), traces=traces)


def passed(row):
    return all(metric["passed"] == metric["cases"] for metric in row["checks"].values())


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    weights = json.loads(SOURCE.read_text(encoding="utf-8"))["weights"]
    models = {}
    for seed in SEEDS:
        model = Router()
        model.load_state_dict({key: torch.tensor(value) for key, value in weights[f"hyp:{seed}"].items()})
        model.radius.fill_(0.8)
        models[seed] = model

    with args.output.open("x", encoding="utf-8") as output:
        rows = []
        traces = {}
        for depth in (3, 5, 7):
            batch = []
            for placement in PLACEMENTS:
                for copies in COPIES:
                    cloud = layout(depth, copies, placement)
                    for seed, model in models.items():
                        for arm, links, challenge in hearing(cloud, model):
                            checks = score(model, links, challenge, depth, placement)
                            batch.append(dict(arm=arm, seed=seed, leaves=2**depth, density=copies / 2,
                                              placement=placement, checks=checks))
                            if args.replay and (depth, copies, seed, placement) == (3, 2, 1, PLACEMENTS[0]):
                                traces[arm] = replay(model, links, cloud[-1], placement)
            rows.extend(batch)
            primary = [row for row in batch if row["arm"] == "unpaired"]
            successes = sum(map(passed, primary))
            print(f"{2**depth} leaves: unpaired passed {successes}/{len(primary)} conditions", flush=True)
            if depth == 3 and successes != len(primary):
                break
        json.dump(dict(checkpoints=SOURCE.name, radius=0.8, rows=rows), output, indent=1)
        output.write("\n")
    if args.replay:
        with args.replay.open("x", encoding="utf-8") as output:
            output.write("// Generated by ribbon/tree/router_field.py --replay\n")
            output.write("const routerFieldReplay = " + json.dumps(traces, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
