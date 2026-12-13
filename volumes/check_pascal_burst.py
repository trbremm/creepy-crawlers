"""Independent checks for the burst observer with complete timed signed traces."""
from .pascal_two import read
from .check_pascal_tail import verify


def run():
    control, source = read("phase"), read("natural384_")
    counts = [0]*4
    for k, cases in read("burst").items():
        natural = source[k+"@8"]
        for name, item in cases.items():
            verify(item)
            t = int(name)
            for sign in ("positive","negative"):
                assert item["traces"][sign][:t+1] == control[k]["traces"][sign][:t+1]
            p, m = [natural["incoming"][s] for s in ("positive","negative")]
            x = [abs(sum(a)-sum(b))/2 * (-1 if i in item["keep"] and i%2 else 1)
                 for i,(a,b) in enumerate(zip(p,m,strict=True))]
            target = max(item["mass"][96:257])/max(natural["mass"][96:257])
            assert abs(target-item["retained"])<1e-12
            assert target==item["after_ratio"]
            for j in (0,1):
                values = x[t-j:t-j+8]
                energy = sum(z*z for z in values)
                cross = sum(a*b for a,b in zip(values[::2],values[1::2]))
                difference = .5-cross/energy
                parity = abs(sum(values[::2])-sum(values[1::2]))/sum(map(abs,values))
                for i,(key,score) in enumerate([("difference",difference),("parity",parity)]):
                    assert abs(score-item["windows"][str(-j)][key])<1e-12
                    counts[j*2+i] += (score>.5)==(target>.1)
            print(k,name,item["late_lag"],item["signed"][item["late_lag"]])
    print("Correct local and shifted classifications",counts)


if __name__ == "__main__":
    run()
