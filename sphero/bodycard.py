"""Fit a body card from a ball's own pushes.

    python sphero/bodycard.py fit push-*.jsonl [--quiet quiet.jsonl] [--taps taps.jsonl]
                                  [--tape-cm 12.5 30 ...] [--out card.json]

Each push file is one `hardware.py pulse` recording. The card holds the numbers
the first loop rests on (units per m/s, motor floor, lag, loop delay, stopping
distance, what the ball's own push does to its accelerometer) next to what the
twin assumed. Nothing here drives a motor. NumPy only.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

G = 9.81
# What the twin and the host assume today (see sphero/fake_ball.mjs GUESS).
GUESS = dict(units_per_mps=200.0, floor_units=0.0, lag_s=0.2, loop_delay_s=0.14, stop_lag_s=0.2,
             ruler=1.0, noise_g=0.008, self_gain=2.0, push_over_knock=7.0, period_s=0.1)


def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def cadence(times):
    gaps = np.diff(times)
    if len(gaps) < 2:
        return None
    med = float(np.median(gaps))
    return dict(samples=len(times), median_ms=1000 * med, p95_ms=1000 * float(np.percentile(gaps, 95)),
                dropouts=int(np.sum(gaps > 1.6 * med)))


def step_response(t, on, off, delay, up, down):
    """Unit first-order answer to a push from `on` to `off`, seen `delay` late."""
    a, b = on + delay, off + delay
    top = 1 - np.exp(-(b - a) / up)
    rise = 1 - np.exp(-np.clip(t - a, 0, None) / up)
    fall = top * np.exp(-np.clip(t - b, 0, None) / down)
    return np.where(t < a, 0.0, np.where(t < b, rise, fall))


def fit_push(t, speed, on, off):
    best = None
    ups = np.exp(np.linspace(np.log(0.03), np.log(0.9), 30))
    up, down = ups[:, None, None], ups[None, :, None]
    for delay in np.arange(0.0, 0.5, 0.01):
        m = step_response(t[None, None, :], on, off, delay, up, down)
        mm = np.maximum((m * m).sum(-1), 1e-12)
        v = (m * speed).sum(-1) / mm
        err = ((speed - v[..., None] * m) ** 2).sum(-1)
        i, j = np.unravel_index(np.argmin(err), err.shape)
        if best is None or err[i, j] < best[0]:
            best = (float(err[i, j]), float(delay), float(ups[i]), float(ups[j]), float(v[i, j]))
    err, delay, lag, stop, v = best
    total = float(np.sum((speed - speed.mean()) ** 2)) or 1.0
    return dict(loop_delay_s=delay, lag_s=lag, stop_lag_s=stop, top_mps=v, r2=1 - err / total)


def read_push(path):
    events = rows(path)
    session = next((e for e in events if e["event"] == "session"), {})
    samples = [e for e in events if e["event"] == "sample"]
    sent = [e for e in events if e["event"] == "command" and e.get("sent")]
    on = next((c for c in sent if c.get("motor")), None)
    if on is None or len(samples) < 8:
        raise ValueError(f"{path}: no push or too few samples")
    off = next((c for c in sent if not c.get("motor") and c["send_t"] > on["send_t"]), None)
    t0 = samples[0]["host_t"]
    t = np.array([s["host_t"] for s in samples]) - t0
    pos = np.array([s["sample"]["position"] for s in samples])
    vel = np.array([s["sample"]["velocity"] for s in samples])
    acc = np.array([[s["raw"]["accelerometer"][k] for k in "xyz"] for s in samples])
    t_on = on["send_t"] - t0
    t_off = (off["send_t"] - t0) if off else t[-1]
    travel = pos[-1] - pos[0]
    dist = float(np.hypot(*travel))
    out = dict(file=str(path), units=int(on["motor"]), bearing_deg=float(session.get("bearing") or 0.0),
               cadence=cadence(t), odometry_cm=100 * dist, moved=dist >= 0.015)
    still = (t < t_on) | (t > t[-1] - 0.6)
    rest, spread = np.median(acc[still], axis=0), acc[still].std(axis=0)
    out["rest_g"] = rest.tolist()
    out["noise_g"] = float(np.median(spread))
    if not out["moved"]:
        out["push_peak_g"] = float(np.abs(acc - rest).max())
        return out
    along = travel / dist
    speed = vel @ along
    out.update(fit_push(t, speed, t_on, t_off))
    out.update(_t=t.tolist(), _speed=speed.tolist(), _on=float(t_on), _off=float(t_off))
    out["heading_deg"] = float(np.degrees(np.arctan2(travel[1], travel[0])))
    at_off = float(np.interp(t_off, t, pos @ along))
    out["speed_at_stop_mps"] = float(np.interp(t_off, t, speed))
    out["stop_cm"] = 100 * (float(pos[-1] @ along) - at_off)
    # The ball's own push in its accelerometer.
    dev = acc - rest
    window = (t >= t_on) & (t <= t_off + out["loop_delay_s"] + 0.6)
    out["push_peak_g"] = float(np.abs(dev[window]).max())
    odo = np.gradient(speed, t) / G
    fits = []
    for j, axis in enumerate("xyz"):
        denom = float(odo[window] @ odo[window])
        slope = float(dev[window, j] @ odo[window]) / denom if denom > 1e-9 else 0.0
        resid = dev[window, j] - slope * odo[window]
        total = float(dev[window, j] @ dev[window, j]) or 1.0
        fits.append(dict(axis=axis, gain=slope, r2=1 - float(resid @ resid) / total))
    nose = max(fits, key=lambda f: f["r2"])
    out["nose"] = nose
    # The direction along which its own push shakes the sensor (unit vector over x, y, z, signed by the push).
    slopes = np.array([f["gain"] for f in fits])
    if np.linalg.norm(slopes) > 1e-9:
        out["push_direction"] = (slopes / np.linalg.norm(slopes)).tolist()
    loud = np.abs(dev).max(axis=1) > 4 * max(out["noise_g"], 1e-4)
    late = np.flatnonzero(loud & (t > t_off))
    out["quiet_after_stop_s"] = float(t[late[-1]] - t_off) if late.size else 0.0
    cruise = (t > t_on + out["loop_delay_s"] + 2 * out["lag_s"]) & (t < t_off)
    if cruise.sum() >= 3:
        out["rolling_noise_g"] = float(np.median(dev[cruise].std(axis=0)))
    return out


def read_listen(path):
    events = [e for e in rows(path) if e["event"] == "sample"]
    t = np.array([e["host_t"] for e in events])
    t = t - t[0]
    acc = np.array([[e["raw"]["accelerometer"][k] for k in "xyz"] for e in events])
    lead = t <= 1.0
    rest, spread = np.median(acc[lead], axis=0), acc[lead].std(axis=0)
    noise = float(np.median(spread))
    size = np.abs(acc - rest).max(axis=1)
    peaks, last = [], -1.0
    for i in np.flatnonzero((size > 5 * max(noise, 1e-4)) & ~lead):
        if t[i] - last > 0.25:
            peaks.append(dict(t=float(t[i]), g=float(size[i])))
        elif size[i] > peaks[-1]["g"]:
            peaks[-1]["g"] = float(size[i])
        last = t[i]
    return dict(file=str(path), cadence=cadence(t), noise_g=noise, knocks=peaks,
                knock_peak_g=float(np.median([p["g"] for p in peaks])) if peaks else None)


def med(values):
    values = [v for v in values if v is not None]
    return float(np.median(values)) if values else None


def build(pushes, quiet=None, taps=None, tape_cm=None):
    moving = [p for p in pushes if p["moved"]]
    stuck = [p for p in pushes if not p["moved"]]
    card = dict(format=1, pushes=pushes, moving=len(moving), stuck=len(stuck), warnings=[])
    warn = card["warnings"].append
    if not moving:
        warn("No push moved the ball. Raise --units (the motor floor is above every push tried).")
        return card
    good = [p for p in moving if p["r2"] >= 0.8]
    if len(good) < len(moving):
        warn(f"{len(moving) - len(good)} moving push(es) fit the one-lag model badly (r2 < 0.8): look at the trace.")
    use = good or moving
    # One body has one lag: take delay and lags from the strongest pushes, then refit each top speed.
    strongest_units = max(p["units"] for p in use)
    shape = {k: med([p[k] for p in use if p["units"] == strongest_units]) for k in ("loop_delay_s", "lag_s", "stop_lag_s")}
    for p in moving:
        m = step_response(np.array(p["_t"]), p["_on"], p["_off"], shape["loop_delay_s"], shape["lag_s"], shape["stop_lag_s"])
        p["top_mps"] = float(m @ np.array(p["_speed"])) / float(m @ m)
    # Motor floor: between the strongest push that did nothing and the weakest that moved.
    low = max((p["units"] for p in stuck), default=0)
    high = min(p["units"] for p in moving)
    if low >= high:
        warn("A weaker push moved while a stronger one did not: repeat the pushes on a level floor.")
    card["floor_units"] = float(high)
    card["floor_bracket"] = [float(low), float(high)]
    # Speed against units: a line with an offset when three levels moved, through zero otherwise.
    levels = sorted({p["units"] for p in use})
    u = np.array([p["units"] for p in use], float)
    v = np.array([p["top_mps"] for p in use], float)
    if len(levels) >= 3:
        slope, intercept = np.polyfit(v, u, 1)
    else:
        slope, intercept = float(u @ v) / float(v @ v), 0.0
    card["units_per_mps"] = float(slope)
    card["units_offset"] = float(intercept)
    card["levels"] = [dict(units=int(k), top_mps=med([p["top_mps"] for p in use if p["units"] == k])) for k in levels]
    card.update(shape)
    for key in ("quiet_after_stop_s", "rolling_noise_g"):
        card[key] = med([p.get(key) for p in use])
    for p in pushes:
        for key in ("_t", "_speed", "_on", "_off"):
            p.pop(key, None)
    card["stop_cm_per_mps"] = med([p["stop_cm"] / p["speed_at_stop_mps"] for p in use if p["speed_at_stop_mps"] > 0.02])
    card["period_s"] = med([p["cadence"]["median_ms"] for p in pushes]) / 1000
    card["p95_ms"] = med([p["cadence"]["p95_ms"] for p in pushes])
    ahead = [p for p in moving if abs(p["bearing_deg"]) < 1]
    left = [p for p in moving if abs(p["bearing_deg"] - 90) < 1]
    card["odometry_heading_ahead_deg"] = med([p["heading_deg"] for p in ahead])
    card["odometry_heading_left_deg"] = med([p["heading_deg"] for p in left])
    if left and not 45 < card["odometry_heading_left_deg"] < 135:
        warn("A push to the left did not read as left in the odometry: the host's axis mapping is wrong for this ball.")
    # The ball's ruler needs the person's tape measure.
    card["ruler"] = None
    if tape_cm:
        if len(tape_cm) != len(pushes):
            warn("--tape-cm needs one distance per push file, in the same order (0 for a push that did not move).")
        else:
            ratios = [p["odometry_cm"] / cm for p, cm in zip(pushes, tape_cm) if p["moved"] and cm > 2]
            card["ruler"] = med(ratios)
    # Own push against own noise and against a knock.
    top = max(p["units"] for p in moving)
    strongest = [p for p in moving if p["units"] == top]
    noise = quiet["noise_g"] if quiet else med([p["noise_g"] for p in pushes])
    card["noise_g"] = noise
    card["noise_from"] = "quiet recording" if quiet else "still samples of the push recordings (few)"
    card["push_peak_g"] = med([p["push_peak_g"] for p in strongest])
    card["push_over_noise"] = card["push_peak_g"] / max(noise, 1e-6)
    axes = [p["nose"]["axis"] for p in use]
    axis = max(set(axes), key=axes.count)
    same = [p["nose"] for p in use if p["nose"]["axis"] == axis]
    card["nose_axis"] = axis
    card["nose_agree"] = f"{len(same)} of {len(use)}"
    card["self_gain"] = med([n["gain"] for n in same])
    card["self_gain_r2"] = med([n["r2"] for n in same])
    # Is the push one fixed direction in the sensor? (The rolling ear of PR 374 rests on that.)
    def mean_direction(group):
        vectors = np.array([p["push_direction"] for p in group if "push_direction" in p])
        if not len(vectors):
            return None, None
        mean = vectors.mean(axis=0)
        mean = mean / max(np.linalg.norm(mean), 1e-9)
        return mean, float(np.mean(vectors @ mean))
    direction, agreement = mean_direction([p for p in use if abs(p["bearing_deg"]) < 1])
    card["push_direction"] = direction.tolist() if direction is not None else None
    card["push_direction_agreement"] = agreement
    turned, _ = mean_direction([p for p in use if abs(p["bearing_deg"]) >= 1])
    card["push_direction_when_turned"] = float(turned @ direction) if turned is not None and direction is not None else None
    card["knock_peak_g"] = taps["knock_peak_g"] if taps else None
    card["knocks_found"] = len(taps["knocks"]) if taps else None
    card["push_over_knock"] = card["push_peak_g"] / taps["knock_peak_g"] if taps and taps["knock_peak_g"] else None
    if quiet:
        card["listen_cadence"] = quiet["cadence"]
    # The same body for the planar twin (node sphero/run.mjs --parameters).
    card["twin_parameters"] = dict(motorTau=card["lag_s"], rollingDrag=0)
    return card


LINES = [
    ("units_per_mps", "motor units per m/s", "{:.0f}", "the speed scale of every command"),
    ("floor_units", "weakest push that moved it (units)", "{:.0f}", "commands under it do nothing"),
    ("loop_delay_s", "push sent until a reading shows it (s)", "{:.2f}", "how old every reading is"),
    ("lag_s", "time to get up to speed (s)", "{:.2f}", "how early to start"),
    ("stop_lag_s", "time to lose speed (s)", "{:.2f}", "how early to stop"),
    ("period_s", "time between readings (s)", "{:.3f}", "the loop's clock"),
    ("ruler", "odometry cm per tape cm", "{:.2f}", "whether its metre is a metre"),
    ("noise_g", "accelerometer noise at rest (g)", "{:.4f}", "the unit of everything it hears"),
    ("self_gain", "own push in the accelerometer (g per g)", "{:.2f}", "how loud it is to itself"),
    ("push_over_knock", "own push over a knock", "{:.1f}", "whether it can listen while pushing"),
]


def report(card):
    out = []
    if "units_per_mps" not in card:
        return "\n".join(card["warnings"])
    out.append(f"Body card from {card['moving']} moving and {card['stuck']} stuck pushes")
    out.append(f"{'':42s}{'twin guess':>12s}{'this ball':>14s}   changes")
    for key, label, fmt, why in LINES:
        value = card.get(key)
        shown = "not measured" if value is None else fmt.format(value)
        out.append(f"{label:42s}{fmt.format(GUESS[key]):>12s}{shown:>14s}   {why}")
    out.append(f"stopping distance: {card['stop_cm_per_mps']:.1f} cm per m/s of speed after the stop is sent")
    out.append(f"nose axis of the accelerometer: {card['nose_axis']} ({card['nose_agree']} pushes agree, r2 {card['self_gain_r2']:.2f})")
    out.append(f"own push is {card['push_over_noise']:.0f}x its resting noise; quiet again {card['quiet_after_stop_s']:.2f} s after a stop")
    if card["push_direction"]:
        d = card["push_direction"]
        turned = card["push_direction_when_turned"]
        out.append(f"its push shakes the sensor along x {d[0]:+.2f}, y {d[1]:+.2f}, z {d[2]:+.2f}; pushes ahead agree {card['push_direction_agreement']:.2f} "
                   "(1 = always the same direction)" + ("" if turned is None else f"; a push to the left: {turned:+.2f}"))
    if card["push_over_knock"] is not None:
        out.append(f"a 30-unit push peaks at {card['push_peak_g']:.3f} g, a knock at {card['knock_peak_g']:.3f} g ({card['knocks_found']} knocks found)")
    if card["knocks_found"] == 0:
        out.append("no knock stood out of the noise in the knock recording (5x the resting noise): knock harder or closer")
    if card["ruler"] is None:
        out.append("ruler: give --tape-cm (one tape-measured distance per push) to check its odometry")
    for w in card["warnings"]:
        out.append("WARNING: " + w)
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    fit = sub.add_parser("fit")
    fit.add_argument("pushes", nargs="+", type=Path)
    fit.add_argument("--quiet", type=Path, help="a quiet `hardware.py listen` recording")
    fit.add_argument("--taps", type=Path, help="a `listen` recording with knocks after a quiet first second")
    fit.add_argument("--tape-cm", type=float, nargs="+", help="tape-measured travel of each push, in order")
    fit.add_argument("--out", type=Path, help="new JSON file for the card")
    args = parser.parse_args()
    card = build([read_push(p) for p in args.pushes],
                 read_listen(args.quiet) if args.quiet else None,
                 read_listen(args.taps) if args.taps else None, args.tape_cm)
    if args.out:
        with args.out.open("x", encoding="utf-8") as handle:
            json.dump(card, handle, indent=1, allow_nan=False)
    print(report(card))
    return 0 if "units_per_mps" in card else 1


if __name__ == "__main__":
    sys.exit(main())
