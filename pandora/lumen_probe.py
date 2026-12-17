"""Replay a synthetic contact on the same saved brain with one connection cut."""
import argparse
from math import cos, degrees, radians, sin
from pathlib import Path

from mendel import lumen
from .seam_births import worker
from .roam import load


def probe(angle, returned, steps):
    card = load(Path(__file__).resolve().parents[1] / "frankenbolt-lumen" / "genome.json")
    board = lumen.grow(card)
    roll = [.024 * f(radians(angle)) for f in (cos, sin)]

    def frame(i):
        velocity = [x * returned for x in roll] if i else [0, 0]
        return dict(t=i/10, light=30, velocity=velocity,
                    ports=dict(velocity=velocity, applied_roll=roll if i else [0, 0],
                               speed=[.024 * returned if i else 0], accelerometer=[0, 0, 1]))

    with worker("lumen") as call:
        start = call(board, None, [frame(i) for i in range(steps)])
        state = start["state"]
        on = call(board, state, [frame(steps)])
        off = call(board, state, [frame(steps)], muteRecoil=True)
        if on["state"] != off["state"]:
            raise ValueError("The read cut changed memory on the same packet")
        return [round(degrees(r["rows"][0]["heading"])) % 360 for r in (on, off)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--angle", type=int, default=0, choices=range(360), metavar="DEGREES")
    parser.add_argument("--steps", type=int, default=8, choices=range(1, 65), metavar="1..64")
    parser.add_argument("--returned", type=float, default=0, help="Felt fraction of requested velocity")
    args = parser.parse_args()
    if not 0 <= args.returned <= 1:
        parser.error("Choose a fraction from zero to one")
    live, muted = probe(args.angle, args.returned, args.steps)
    print(f"Heading in degrees with the trace {live}, with its read muted {muted}")
