"""Compare peak and fixed-lag residuals under signed common offsets."""
from math import sqrt
from .check_pascal_tail import verify
from .pascal_two import read


def residual(peaks):
    a,b,c = peaks
    return b/sqrt(a*c)-1.


def run():
    base, adjacent, centered, flipped = [read(k) for k in ("move","adjacent","center","reversed")]
    for key in centered:
        original = {**adjacent[key],**base[key]}
        result = {}
        for name, cases in (("original", original), ("center", centered[key]), ("reverse", flipped[key])):
            measured, fixed = [], []
            for i in ("79","80","81"):
                r = cases[i]
                verify(r)
                values = [sum(abs(x-y)/2 for x,y in zip(p,m,strict=True))
                          for p,m in zip(r["traces"]["positive"],r["traces"]["negative"],strict=True)]
                start = int(i)
                assert max(values[start:start+257]) == max(values) == max(values[96:257])
                t, old = values.index(max(values)), original[i]["peak"]
                measured.append(values[t])
                fixed.append(values[old])
                print(key,name,i,t,round(r["signed"][t],8),
                      "162 minus 160",round(values[162]-values[160],8))
            result[name] = (residual(measured),residual(fixed))
        print(result)
        print("prediction and miss", [(2*c-s, r-2*c+s)
              for s,c,r in zip(*result.values())])


if __name__ == "__main__":
    run()
