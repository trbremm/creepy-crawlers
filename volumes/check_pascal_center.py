"""Verify quiet-centered onset comparison against the saved original bursts."""
from math import sqrt

from .check_pascal_tail import verify
from .pascal_two import read


def run():
    base, around, centered = [read(k) for k in ("move","adjacent","center")]
    for key, cases in centered.items():
        original = {**around[key], **base[key]}
        for label,data in (("source",original), ("centered",cases)):
            peaks = []
            for start in (79,80,81):
                r = data[str(start)]
                verify(r)
                p, m = [r["traces"][s] for s in ("positive","negative")]
                mass = [sum(abs(x-y)/2 for x,y in zip(a,b,strict=True))
                        for a,b in zip(p,m,strict=True)]
                assert not any(mass[:start])
                assert max(mass[start:start+257]) == max(mass) == max(mass[96:257])
                assert abs(max(mass)-r["relative_peak"])<1e-12
                peaks.append(max(mass))
                t = mass.index(max(mass))
                print(key,label,start,t,r["signed"][t],r["tail"])
            print("Residual",peaks[1]/sqrt(peaks[0]*peaks[2])-1)


if __name__ == "__main__":
    run()
