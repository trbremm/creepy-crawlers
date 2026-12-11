"""Calibrate a physical self-touch school on the stock muscle tentacle."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

import mujoco as mj
import numpy as np


HERE = Path(__file__).resolve().parent
N, SUB, TICKS = 16, 10, 100
CALIBRATION = (11, 29, 47)
PRESSURE_MIN = 0.1
PROBE_RADIUS = 0.03
DEPTHS = (0.001, 0.003, 0.008, 0.016)


class Fixture:
    def __init__(self, self_contact):
        asset = HERE.parent / "docs" / "tentacle" / "tent.json"
        xml = json.loads(asset.read_text())["xml"][f"musc24_{N}"]
        start, stop = xml.index('<body name="f0"'), xml.index("</worldbody>")
        xml = xml[:start] + (
            '<body name="probe" mocap="true" pos="10 0 0">'
            f'<geom name="probe" type="sphere" size="{PROBE_RADIUS}" contype="2" conaffinity="1"/>'
            '</body>'
        ) + xml[stop:]
        xml = re.sub(r'<geom name="ceiling"[^>]*/>', '', xml)
        xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>')
        xml = re.sub(r'<body name="(s\d+)" pos=', r'<body name="\1" gravcomp="1" pos=', xml)
        xml = re.sub(r'<geom name="(g\d+)"', r'<geom name="\1" priority="1" solref="0.04 1" solimp="0.5 0.95 0.015"', xml)
        if self_contact:
            xml = xml.replace('contype="1" conaffinity="2"', 'contype="1" conaffinity="3"')
        self.m = mj.MjModel.from_xml_string(xml)
        self.d = mj.MjData(self.m)
        self.gids = np.array([self.m.geom(f"g{k}").id for k in range(N)])
        self.gidx = {g: k for k, g in enumerate(self.gids)}
        self.bids = self.m.geom_bodyid[self.gids]
        self.probe = self.m.geom("probe").id
        self.force = np.zeros(6)

    def contacts(self):
        pressure = np.zeros((N, 2, 2))
        for i, contact in enumerate(self.d.contact):
            a, b = contact.geom
            if contact.efc_address < 0:
                continue
            mj.mj_contactForce(self.m, self.d, i, self.force)
            for own, other in ((a, b), (b, a)):
                if own not in self.gidx:
                    continue
                segment = self.gidx[own]
                body = self.bids[segment]
                local = self.d.xmat[body].reshape(3, 3).T @ (contact.pos - self.d.xpos[body])
                side = int(local[0] <= 0)
                source = int(other == self.probe)
                pressure[segment, side, source] += abs(self.force[0])
        return pressure

    def trace(self, pose, drive, probe=None):
        d, m = self.d, self.m
        mj.mj_resetData(m, d)
        d.qpos[:] = pose
        mj.mj_forward(m, d)
        pressure = np.zeros((TICKS, N, 2, 2))
        motion = np.zeros((TICKS, N, 2))
        commands = np.zeros((TICKS, N, 2))
        for tick in range(TICKS):
            strength = 1.0 if 12 <= tick < 72 else 0.0
            signal = drive * strength
            commands[tick] = np.stack((0.2 + np.maximum(signal, 0), 0.2 + np.maximum(-signal, 0)), axis=-1)
            d.ctrl[: 2 * N] = commands[tick].T.ravel()
            for _ in range(SUB):
                if probe is not None and 0 <= tick - probe["tick"] < 6:
                    segment, side = probe["segment"], probe["side"]
                    geom, body = self.gids[segment], self.bids[segment]
                    x = (1 - 2 * side) * (m.geom_size[geom, 0] + PROBE_RADIUS - probe["depth"])
                    rotation = d.xmat[body].reshape(3, 3)
                    d.mocap_pos[0] = d.geom_xpos[geom] + x * rotation[:, 0]
                else:
                    d.mocap_pos[0] = (10, 0, 0)
                mj.mj_step(m, d)
            pressure[tick] = self.contacts()
            motion[tick] = np.stack((d.qpos, d.qvel), axis=-1)
        if not (np.isfinite(pressure).all() and np.isfinite(motion).all()):
            raise ValueError("Non-finite plant state")
        return {"pressure": pressure, "motion": motion, "commands": commands}


def pattern(seed, draw=0):
    rng = np.random.default_rng([seed, draw])
    direction = rng.choice((-1, 1))
    pose = np.r_[0, direction * rng.normal(0.37, 0.016, N - 1)]
    drive = direction * rng.uniform(0.49, 0.75) * rng.uniform(0.80, 1.0, N)
    return pose, drive


def pair(solid, transparent, seed, draw=0):
    pose, drive = pattern(seed, draw)
    self_touch = solid.trace(pose, drive)
    sham = transparent.trace(pose, drive)
    pressure = self_touch["pressure"][..., 0]
    active = np.flatnonzero((pressure > PRESSURE_MIN).any(axis=(1, 2)))
    if not len(active):
        return {"seed": seed, "draw": draw, "pass": False, "reason": "no self-touch"}, {"self": self_touch, "sham": sham}
    onset = int(active[0])
    segment, side = map(int, np.unravel_index(pressure[onset].argmax(), pressure[onset].shape))
    peak = float(pressure[onset:onset + 6, segment, side].max())
    probes = []
    for depth in DEPTHS:
        descriptor = {"tick": onset, "segment": segment, "side": side, "depth": depth}
        external = transparent.trace(pose, drive, descriptor)
        external_patch = external["pressure"][..., 1]
        external_peak = float(external_patch[onset:onset + 6, segment, side].max())
        if external_peak > PRESSURE_MIN:
            probes.append((abs(np.log(external_peak / peak)), external_peak, descriptor, external))
    if not probes:
        return {"seed": seed, "draw": draw, "pass": False, "reason": "no external pressure at patch",
                "tick": onset, "segment": segment, "side": side, "self_peak_n": peak}, {"self": self_touch, "sham": sham}
    _, external_peak, descriptor, external = min(probes, key=lambda p: p[0])
    passed = 1/3 <= external_peak / peak <= 3
    summary = {"seed": seed, "draw": draw, "pass": passed, **descriptor,
               "self_peak_n": peak, "external_peak_n": external_peak,
               "external_onset": int(np.flatnonzero(external["pressure"][:, segment, side, 1] > PRESSURE_MIN)[0])}
    return summary, {"self": self_touch, "sham": sham, "external": external}


def save(suffix, data):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"self_touch_{suffix}_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")
    print(path, flush=True)


ARMS = ("command", "local", "shuffled")
TRAIN = (101, 103, 107)
TEST = (211, 223, 227)
MODEL_SEEDS = (1, 2, 3)
HISTORY, LEAD, DRAWS, STEPS = 4, 2, 8, 320


def examples(trace, arm, seed):
    motion = np.tanh(trace["motion"] / np.array([1.2, 5]))
    pressure = np.tanh(trace["pressure"].sum(axis=-1) / 5)
    if arm == "command":
        motion = np.zeros_like(motion)
        pressure = np.zeros_like(pressure)
    signals = np.concatenate((trace["commands"], motion, pressure), axis=-1)
    window = np.concatenate(
        [signals[k:TICKS - HISTORY - LEAD + k + 1] for k in range(HISTORY)], axis=-1,
    )
    blank = np.zeros_like(window[:, :1])
    left = np.concatenate((blank, window[:, :-1]), axis=1)
    right = np.concatenate((window[:, 1:], blank), axis=1)
    if arm == "shuffled":
        rng = np.random.default_rng(seed)
        offsets = rng.choice(np.arange(2, N - 1), size=2, replace=False)
        left, right = [np.roll(window, int(offset), axis=1) for offset in offsets]
        left[:, 0] = 0
        right[:, -1] = 0
    target = np.tanh(trace["pressure"][HISTORY - 1 + LEAD:, ..., 0] / 5)
    return np.concatenate((left, window, right), axis=-1).astype(np.float32), target.astype(np.float32)


def teach(torch, training, arm, seed):
    x, y = zip(*(examples(trace, arm, key) for key, trace in training))
    x, y = torch.from_numpy(np.concatenate(x)), torch.from_numpy(np.concatenate(y))
    torch.manual_seed(seed)
    model = torch.nn.Sequential(torch.nn.Linear(x.shape[-1], 24), torch.nn.Tanh(),
                                torch.nn.Linear(24, 2), torch.nn.Sigmoid())
    with torch.no_grad():
        model[2].bias.fill_(-3.2)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    for _ in range(STEPS):
        batch = torch.randint(len(x), (64,))
        expected = y[batch]
        loss = ((model(x[batch]) - expected).square() * (1 + 12 * expected)).mean()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return model


def score(torch, model, arm, case, traces):
    row = {}
    for mode, trace in traces.items():
        x, y = examples(trace, arm, (case["seed"], case["draw"]))
        with torch.no_grad():
            predicted = model(torch.from_numpy(x)).numpy()
        metrics = {
            "rmse": float(np.sqrt(np.mean(np.square(predicted - y)))),
            "mean_prediction": float(predicted.mean()),
        }
        if "tick" in case:
            k, s, t = case["segment"], case["side"], case["tick"]
            start = t - (HISTORY - 1 + LEAD)
            expected = predicted[start:start + 6, k, s]
            actual = np.tanh(trace["pressure"][t:t + 6, k, s].sum(axis=-1) / 5)
            residual = np.maximum(0, actual - expected)
            metrics.update(measured=actual.tolist(), predicted=expected.tolist(), residual=residual.tolist())
        row[mode] = metrics
    return row


def aggregate(rows):
    matched = [r for r in rows if r["fixture"]["pass"]]
    def retention(mode):
        measured = sum(sum(r["scores"][mode]["measured"]) for r in matched)
        residual = sum(sum(r["scores"][mode]["residual"]) for r in matched)
        return residual / measured if measured else None
    return {"matched": len(matched), "worlds": len(rows),
            "self_rmse": float(np.mean([r["scores"]["self"]["rmse"] for r in rows])),
            "self_removed": 1 - retention("self") if matched else None,
            "external_retained": retention("external"),
            "sham_mean_prediction": float(np.mean([r["scores"]["sham"]["mean_prediction"] for r in rows]))}


def train():
    import torch

    torch.set_num_threads(1)
    solid, transparent = Fixture(True), Fixture(False)
    training = []
    for seed in TRAIN:
        for draw in range(DRAWS):
            pose, drive = pattern(seed, draw)
            training.append(((seed, draw, 0), solid.trace(pose, drive)))
            training.append(((seed, draw, 1), solid.trace(pose, drive * 0.1)))
    testing = [pair(solid, transparent, seed, draw) for seed in TEST for draw in range(DRAWS)]
    print(f"Collected {len(training)} training traces and {len(testing)} held-out worlds", flush=True)
    findings = []
    for model_seed in MODEL_SEEDS:
        for arm in ARMS:
            model = teach(torch, training, arm, model_seed)
            rows = [{"fixture": case, "scores": score(torch, model, arm, case, traces)} for case, traces in testing]
            summary = aggregate(rows)
            print(arm, model_seed, summary, flush=True)
            findings.append({"arm": arm, "seed": model_seed, "summary": summary, "worlds": rows,
                             "weights": {k: v.tolist() for k, v in model.state_dict().items()}})
    save("trained", {"mujoco": mj.__version__, "torch": torch.__version__, "train_seeds": TRAIN,
                     "test_seeds": TEST, "steps": STEPS, "lead_ticks": LEAD, "models": findings})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--calibrate", action="store_true")
    action.add_argument("--train", action="store_true")
    if parser.parse_args().train:
        train()
        return
    solid, transparent = Fixture(True), Fixture(False)
    rows = [pair(solid, transparent, seed)[0] for seed in CALIBRATION]
    for row in rows:
        print(row)
    save("calibration", {"mujoco": mj.__version__, "rows": rows})
    if sum(row["pass"] for row in rows) < 2:
        raise SystemExit("The fixture missed its pre-logged pairing gate.")


if __name__ == "__main__":
    main()
