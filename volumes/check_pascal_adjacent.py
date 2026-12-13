"""Verify one-tick onset comparisons and separate local gain from signed phase."""
from math import fsum, sqrt
from .pascal_two import read
from .pascal_tail import analyze
from .check_pascal_tail import verify


def run():
    old = read("move")
    for key, cases in read("adjacent").items():
        cases["80"] = old[key]["80"]
        peaks = {}
        for start in range(78,83):
            r = cases[str(start)]
            verify(r)
            p,m = [r["traces"][s] for s in ("positive","negative")]
            swapped = analyze(dict(positive=m, negative=p))
            assert swapped["mass"] == r["mass"]
            assert swapped["signed"] == [-v for v in r["signed"]]
            assert not any(any(x) for x in p[:start]+m[:start])
            mass = r["mass"]
            t = r["peak"]
            assert mass[t] == max(mass[start:start+257]) == max(mass[96:257]) == r["relative_peak"]
            peaks[start] = mass[t]
            signed = r["signed"][start:start+257]
            local = fsum((-1)**j*v for j,v in enumerate(signed))/fsum(mass[start:start+257])
            print(key, start, t, round(mass[t],7), round(r["signed"][t],7),
                  "phase local / clock", round(local,5), round(local*(-1)**start,5))
        print("Residuals", [peaks[i]/sqrt(peaks[i-1]*peaks[i+1])-1 for i in range(79,82)])


if __name__ == "__main__":
    run()
