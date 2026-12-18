"""Change one pulse or one link in a frozen pressure brain."""
import argparse
import json
from pandora.pressure_duet import BASE, SEEDS, offline, task


def specimen(first, second, view, gap=8):
    def pulse(t, amp, port):
        return dict(time=t, amplitude=amp, port=port)
    return dict(first=[pulse(0, first, 1), pulse(gap, view, 5)],
                second=[pulse(0, first, 1), pulse(gap, second, 5)])


def inspect(seed, worlds, school='value', **options):
    root = BASE if school=="duet" else BASE.parent/"pressure-value"
    label = "poor" if school=="poor" else "pupil"
    pupil = json.loads((root/f"{label}-{seed}.json").read_bytes())
    job = task(worlds, saved=pupil["state"], **options)
    return offline(pupil["gene"], [job])[0]["rows"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--school", choices=["value","poor","duet"], default="value")
    p.add_argument("--seed", type=int, choices=SEEDS, default=11)
    p.add_argument("--first", type=float, default=.22)
    p.add_argument("--second", type=float, default=1.65)
    p.add_argument("--view", type=float, help="first exposure of the second pulse")
    p.add_argument("--gap", type=int, choices=range(9), default=8)
    p.add_argument("--lock", action="store_true")
    p.add_argument("--stale", action="store_true")
    p.add_argument("--walls",choices=["original","straight","junction","local","raw"],default="original")
    p.add_argument("--offset",type=float,default=0)
    a = p.parse_args()
    if not -.4<=a.offset<=.4 or (a.offset and a.walls in ("straight","original")):
        p.error("Use an offset between -.4 and .4 with junction, local or raw walls")
    view = a.second if a.view is None else a.view
    if not all(abs(v)<=3 for v in (a.first, a.second, view)):
        p.error("Use finite pulse amplitudes from -3 to 3")
    world = specimen(a.first, a.second, view, a.gap)
    cut = dict(lock=a.lock,replay=a.stale)
    if a.walls!="original":
        cut["geometry"] = dict(kind=a.walls,offset=a.offset)
    row = inspect(a.seed,[world],a.school,cut=cut)[0]
    for i,step in enumerate(row["trace"],1):
        print(f"Look {i}   wall readings", *(f"{v:.3f}" for v in step["field"]))
        for k in step["allowed"]:
            label = ("Look again", "Same level", "Different levels")[k]
            print("  >" if k==step["delivered"] else "   ", label, f'{step["loads"][k]:.3f}')
