"""School a bounded velocity arrow on fixed-lag BOLT packet trials."""

import argparse
import gzip
import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


SEEDS = (11, 29, 47)
POINTS = (8, 16, 32, 48)
VELOCITY_SCALE = 0.6
ACCEL_SCALE = 4.0
READ_TICKS = (34, 52, 86)
BAR = 0.10


class MotionField(nn.Module):
    """Same local rule at every direction and time. Read the last state as a dipole."""

    def __init__(self):
        super().__init__()
        self.layers = nn.ModuleList([nn.Linear(8, 8), nn.Linear(16, 8), nn.Linear(16, 1)])

    def forward(self, values, angles, history):
        axes = torch.stack((angles.cos(), angles.sin()), dim=-1)
        encoder = values[..., :2] @ axes.T / VELOCITY_SCALE
        accel = values[..., 2:4] @ axes.T / ACCEL_SCALE
        flags = values[..., 4:, None].expand(-1, -1, -1, len(angles))
        state = torch.cat((encoder.unsqueeze(2), accel.unsqueeze(2), flags), dim=2).transpose(2, 3)
        for delay, layer in zip((1, 2, 4), self.layers):
            previous = F.pad(state[:, :-delay], (0, 0, 0, 0, delay, 0)) if history else state
            state = torch.tanh(layer(torch.cat((state, previous), dim=-1)))
        return state[..., 0] @ axes * (2 * VELOCITY_SCALE / len(angles))


def tensors(episodes):
    features = torch.tensor([[row["values"] for row in ep["frames"]] for ep in episodes])
    target = torch.tensor([[row["target"] for row in ep["frames"]] for ep in episodes])
    return features, target


def ring(points, rng):
    angles = np.arange(points) * (2 * math.pi / points) + rng.uniform(0, 2 * math.pi)
    if points != 16:
        angles += rng.normal(0, 0.05, points)
    return torch.tensor(angles, dtype=torch.float32)


def train(data, history, seed, steps):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = MotionField()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    x, y = data
    losses = []
    for step in range(steps):
        episodes = rng.integers(len(x), size=12)
        angles = ring(16 if step < steps // 4 else int(rng.choice(POINTS)), rng)
        prediction = model(x[episodes], angles, history)
        loss = F.mse_loss(prediction[:, 6:], y[episodes, 6:])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if step % 50 == 0 or step + 1 == steps:
            losses.append([step + 1, loss.item()])
    return model.eval(), losses


def bounded_reference(episode, interval):
    velocity = np.zeros(2)
    age = 6
    output = []
    for frame in episode["frames"]:
        ex, ey, ax, ay, encoder, accel = frame["values"]
        if encoder:
            velocity = np.array([ex, ey])
            age = 0
        else:
            age += 1
            velocity = velocity + interval * np.array([ax, ay]) if accel and age <= 5 else velocity
            if age > 5:
                velocity = np.zeros(2)
        output.append(velocity.tolist())
    return output


def error(predictions, episode, scored):
    squared = []
    for frame, prediction in zip(episode["frames"], predictions):
        if frame["tick"] >= scored and prediction is not None:
            squared.append(sum((a - b) ** 2 for a, b in zip(prediction, frame["target"])))
    return {"rmse": float(np.sqrt(np.mean(squared))) if squared else None, "scored": len(squared)}


def witness(model, angles, history):
    # Opposite legal velocity histories, then exactly the same all-absent suffix.
    inputs = torch.zeros(2, 15, 6)
    inputs[:, 2:8, 0] = torch.tensor([0.3, -0.3])[:, None]
    inputs[:, :8, 4] = 1
    output = model(inputs, angles, history)
    return output[:, 8:12].tolist()


@torch.no_grad()
def evaluate(model, history, data, exam, scored):
    inputs, _ = tensors(exam)
    result = {}
    for points in POINTS:
        angles = ring(points, np.random.default_rng(601 + points))
        predictions = model(inputs, angles, history).tolist()
        result[str(points)] = [{
            "id": ep["id"], "profile": ep["profile"], **error(pred, ep, scored), "velocity": pred,
        } for ep, pred in zip(exam, predictions)]
    angles = ring(16, np.random.default_rng(617))
    audit = {}
    for fold in ("selection", "validation"):
        episodes = data[fold]
        predicted = model(tensors(episodes)[0], angles, history).tolist()
        audit[fold] = [{
            "targetId": ep["target"], "nuisance": ep["nuisance"], "readouts": [
                {"tick": tick, "target": ep["frames"][tick // 2]["target"], "velocity": output[tick // 2]}
                for tick in READ_TICKS
            ],
        } for ep, output in zip(episodes, predicted)]
    return {"exam": result, "audit": audit, "witness": witness(model, angles, history)}


def run(data, steps, frozen=None):
    train_episodes = [ep for ep in data["samples"] if ep["split"] == "train"]
    exam = [ep for ep in data["samples"] if ep["split"] == "exam"]
    if not train_episodes and frozen is None:
        raise ValueError("An exam-only dataset needs a frozen school archive.")
    training = None if frozen else tensors(train_episodes)
    scored = data["still"]
    references = {"bounded": [], "legacy": []}
    for ep in exam:
        for name, output in (
            ("bounded", bounded_reference(ep, data["interval"])),
            ("legacy", [row["legacy"] for row in ep["frames"]]),
        ):
            references[name].append({
                "id": ep["id"], "profile": ep["profile"], **error(output, ep, scored), "velocity": output,
            })
    models = []
    settings = [(history, seed) for history in (True, False) for seed in SEEDS]
    for history, seed in settings:
        if frozen:
            checkpoint = next(m for m in frozen["models"] if (m["history"], m["seed"]) == (history, seed))
            model = MotionField()
            model.load_state_dict({k: torch.tensor(v) for k, v in checkpoint["weights"].items()})
            model.eval()
            losses = checkpoint["losses"]
        else:
            model, losses = train(training, history, seed, steps)
        metrics = evaluate(model, history, data, exam, scored)
        if history:
            metrics["historyCut"] = evaluate(model, False, data, exam, scored)
        models.append({
            "history": history, "seed": seed, "losses": losses, **metrics,
            "weights": {k: v.tolist() for k, v in model.state_dict().items()},
        })
    return {
        "format": 1, "steps": steps, "bar": BAR, "scoreFrom": scored,
        "points": list(POINTS), "ringJitter": 0.05, "readTicks": list(READ_TICKS),
        "dataset": data, "references": references, "models": models,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--frozen", type=Path)
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")
    torch.set_num_threads(1)
    frozen = None
    if args.frozen:
        with gzip.open(args.frozen, "rt", encoding="utf-8") as file:
            frozen = json.load(file)
    result = run(json.loads(args.dataset.read_text(encoding="utf-8")), frozen["steps"] if frozen else args.steps, frozen)
    with gzip.open(args.output, "xt", encoding="utf-8") as file:
        json.dump(result, file, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
