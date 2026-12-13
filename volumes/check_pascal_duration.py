"""Check signed replay scores and test superposition around the all-swapped control."""
from math import fsum
from .pascal_phase import read, verify, SIGNS


def paired(item, t):
    a, b = [item["traces"][s][t] for s in SIGNS]
    return [(x-y)/2 for x,y in zip(a,b,strict=True)]


def run():
    source = read("natural384_")
    swapped = read("phase")
    early, late = read("duration"), read("suffix")
    for key in early:
        old = source[key+"@8"]
        base = max(old["mass"][96:257])
        for name, item in {**early[key], **late[key]}.items():
            verify(item)
            strength = max(sum(map(abs,paired(item,t))) for t in range(96,257))
            if abs(strength/base-item["retained"]) > 1e-12:
                raise ValueError("Retention mismatch")
            alt = abs(fsum(item["signed"][96:257:2])-fsum(item["signed"][97:257:2]))
            ref = abs(fsum(old["signed"][96:257:2])-fsum(old["signed"][97:257:2]))
            if abs(alt/ref-item["alternating"]) > 1e-12:
                raise ValueError("Alternating score mismatch")
            print(key, name, strength/base, item["alternating"], item["kept_odd_mass"])
        cases = (early[key]["96"], late[key]["suffix"], swapped[key], old)
        deviations = [fsum(abs(a+b-c-d) for a,b,c,d in zip(
            *(paired(item,t) for item in cases), strict=True))/base for t in range(385)]
        print("Superposition residual",max(deviations),deviations.index(max(deviations)))
        if max(deviations[:97]) > 1e-12:
            raise ValueError("Unexpected interaction before the suffix begins")


if __name__ == "__main__":
    run()
