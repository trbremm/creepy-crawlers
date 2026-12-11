"""Fit and export a small dynamic Bayesian network with a 30-tick bump readout."""

import math

import numpy as np


BASIC = ("intercept", "half_vs_plain", "contact_side", "incidence")
SENSORS = ("grip_centered", "phase_sin", "phase_cos")
AUGMENTED = BASIC + SENSORS + tuple(f"half_vs_plain_x_{s}" for s in SENSORS)
TRANSITION = {
    "contact[t]": [],
    "trace[t]": [],
    "grip[t]": [],
    "phase[t]": [],
    "heading[t]": [],
    "position[t]": [],
    "obstacle_geometry": [],
    "seam_arm": [],
    "steer_bias[t]": ["trace[t]", "heading[t]", "seam_arm"],
    "heading[t+1]": ["heading[t]", "steer_bias[t]", "grip[t]", "phase[t]", "contact[t]"],
    "trace[t+1]": ["trace[t]", "contact[t]"],
    "position[t+1]": ["position[t]", "heading[t]", "steer_bias[t]", "grip[t]", "phase[t]", "contact[t]"],
    "contact[t+1]": ["position[t+1]", "obstacle_geometry", "contact[t]"],
    "grip[t+1]": ["grip[t]", "phase[t]", "steer_bias[t]", "contact[t]"],
    "phase[t+1]": ["phase[t]", "grip[t]", "steer_bias[t]", "contact[t]"],
}
READOUT = {
    "nominal_contact_angle": [],
    "seam_arm": [],
    "first_bump_grip": [],
    "first_bump_phase": [],
    "yaw_delta_30_ticks": ["nominal_contact_angle", "seam_arm", "first_bump_grip", "first_bump_phase"],
}


def observations(raw):
    rows = []
    for encounter in raw:
        summary = encounter["summary"]
        if summary["yaw"] is None:
            continue
        baseline = encounter["runs"]["baseline"]
        initial = baseline["ticks"][summary["first"]]
        for arm, polarity in (("plain", -1.0), ("half", 1.0)):
            matched = encounter["runs"][arm]["ticks"][summary["first"]]
            assert initial == matched and initial["steer_bias"] == 0
            angle = encounter["angle"]
            context = np.array([initial["grip"] - 0.5,
                                math.sin(initial["phase"]), math.cos(initial["phase"])])
            basic = [1.0, polarity, float(np.sign(angle)), (abs(angle) - 42.5) / 12.5]
            rows.append(dict(
                controller=int(encounter["variant"]), angle=angle, body_seed=baseline["body_seed"],
                arm=arm, grip=initial["grip"], phase=initial["phase"],
                x=[*basic, *context.tolist(), *(polarity * context).tolist()],
                y=summary["yaw"][arm] - summary["yaw"]["baseline"],
            ))
    return rows


def posterior(x, y):
    """Normal–inverse-gamma posterior for y | beta, sigma2 ~ Normal(X beta, sigma2 I)."""
    precision = 4 * np.eye(x.shape[1]) + x.T @ x
    covariance_factor = np.linalg.solve(precision, np.eye(x.shape[1]))
    beta = covariance_factor @ x.T @ y
    residual = y - x @ beta
    shape = 2 + len(y) / 2
    scale = 0.01 + (residual @ residual + 4 * (beta @ beta)) / 2
    return dict(beta=beta.tolist(), covariance_factor=covariance_factor.tolist(),
                shape=shape, scale=float(scale))


def predict(model, x, y):
    beta = np.array(model["beta"])
    matrix = np.array(model["covariance_factor"])
    location = x @ beta
    t_scale = np.sqrt(model["scale"] / model["shape"] * (1 + x @ matrix @ x))
    df = 2 * model["shape"]
    z = (y - location) / t_scale
    log_density = (math.lgamma((df + 1) / 2) - math.lgamma(df / 2)
                   - math.log(math.pi * df) / 2 - math.log(t_scale)
                   - (df + 1) / 2 * math.log1p(z * z / df))
    return dict(location=float(location), t_scale=float(t_scale), df=df, log_density=log_density)


def evaluate(rows, column, size):
    x = np.array([r["x"][:size] for r in rows])
    y = np.array([r["y"] for r in rows])
    groups = np.array([r[column] for r in rows])
    folds = []
    for group in sorted(set(groups.tolist())):
        seen = groups != group
        model = posterior(x[seen], y[seen])
        predictions = [dict(index=int(i), **predict(model, x[i], y[i])) for i in np.flatnonzero(~seen)]
        folds.append(dict(group=group, fitted=model, predictions=predictions))
    all_pred = [p for f in folds for p in f["predictions"]]
    return dict(
        mae=float(np.mean([abs(y[p["index"]] - p["location"]) for p in all_pred])),
        mean_log_density=float(np.mean([p["log_density"] for p in all_pred])), folds=folds,
        full_posterior=posterior(x, y),
    )


def dot(network):
    lines = ["digraph bump {"]
    for name, parents in network.items():
        lines.append(f'  "{name}";')
        lines.extend(f'  "{parent}" -> "{name}";' for parent in parents)
    return "\n".join([*lines, "}"]) + "\n"


def export(raw):
    rows = observations(raw)
    assert len(rows) == 96
    models = {}
    for family, features in (("basic", BASIC), ("with_grip_and_phase", AUGMENTED)):
        models[family] = dict(features=features, **{
            group: evaluate(rows, group, len(features)) for group in ("controller", "body_seed")
        })
    return dict(
        tick_s=0.02, horizon_ticks=30,
        temporal=dict(
            parents=TRANSITION,
            deterministic={
                "trace[t+1]": "0.85*trace[t]+0.15*contact[t], in world frame",
                "steer_bias[t]": "0.5*lateral(body_frame(half_turn_if_selected(trace[t])))",
            },
            unfitted=["heading[t+1]", "contact[t+1]", "grip[t+1]", "phase[t+1]", "position[t+1]"],
        ),
        horizon=dict(parents=READOUT, distribution="Bayesian linear regression, Student-t predictive",
                     prior=dict(beta_mean=0, beta_precision=4, shape=2, scale=0.01),
                     rows=rows, models=models),
    )
