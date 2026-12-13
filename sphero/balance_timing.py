"""Timing sensitivity of a kicked passive oscillator. No BOLT identification."""
import json
import math
import random
from statistics import median


def delays(seed):
    # Exactly the same mean delay as fixed lag, no reordering or packet loss.
    values = [0, 80] * 20
    random.Random(seed).shuffle(values)
    return values


def replay(hz, period, lag):
    omega = math.tau * hz
    angle, velocity = 0., 1.  # radians, radians/s immediately after the kick
    command = 0.
    pending = {}
    tail = []
    for ms in range(4000):
        if period and ms % period == 0:
            pending[ms + lag[ms // period]] = -0.7 * omega * velocity
        command = pending.pop(ms, command)
        # Passive restoring torque and damping ratio 0.1, unit inertia.
        velocity += .001 * (command - omega**2 * angle - .2 * omega * velocity)
        angle += .001 * velocity
        if ms >= 3000:
            tail.append(angle)
    return math.sqrt(sum(x*x for x in tail)/len(tail))


def screen(hz):
    baseline = replay(hz, 0, [])
    def ratio(period, lag):
        return replay(hz, period, lag) / baseline
    jitter = [ratio(100, delays(seed)) for seed in range(100)]
    return dict(hz=hz, passive_rms_rad=baseline, local=ratio(5,[0]*800),
                remote=ratio(100,[0]*40), fixed=ratio(100,[40]*40),
                jitter_median=median(jitter), jitter_worse=sum(x>1 for x in jitter),
                jitter_ratios=jitter)


if __name__ == '__main__':
    print(json.dumps([screen(hz) for hz in (1,2,3)],indent=2))
