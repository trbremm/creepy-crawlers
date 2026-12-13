"""Replay frozen digit preferences and both measured XOR receivers."""
import json
from itertools import product
from pathlib import Path

HOME = Path(__file__).resolve().parent


def read(name):
    return json.loads((HOME / name).read_text())


def main():
    cube = list(product(range(2), repeat=3))
    rows = read("single1/raw.json")["records"] + read("pair1/raw.json")["records"]
    scores = {r["prompt"]: r["logit"] for r in rows}
    pair = read("report.json")["pair"]
    left = [r[0] for r in pair["qwen_direct"]]
    assert left == [a for a, b, c in cube]

    def ask(order, key):
        return [scores["".join(f">>> {k} = {x['ABC'.index(k)]}\n" for k in order)
                       + f">>> print({key})\n"] for x in cube]

    def evaluate(label, values):
        assert all(values)
        bits = [int(v > 0) for v in values]
        ok = [y == x[1] for x, y in zip(cube, bits)]
        full = sum(ok[i] and ok[i+2] for i in (0, 1, 4, 5))
        code = [2*a + y for a, y in zip(left, bits)]
        target = [a ^ b for a, b, c in cube]
        hits = [sum(wire[m] == t for m, t in zip(code, target))
                for wire in ([0, 1, 1, 0], pair["qwen_wire"], pair["smol_wire"])]
        assert hits[0] == sum(ok)
        print(label, "".join(map(str, bits)), full, *hits)

    print("order/read B[000..111] complete/4 XOR/8(exact Qwen Smol)")
    for order in ("ABC", "CBA"):
        b = ask(order, "B")
        evaluate(order+" B  ", b)
        evaluate(order+" B+B", [2*v for v in b])
        for key in dict.fromkeys(("C", order[-1])):
            diff = [u-v for u, v in zip(b, ask(order, key))]
            evaluate(order+" B-"+key, diff)
            print("  odds difference (log scale)", [round(d, 3) for d in diff])
    evaluate("ACB B  ", ask("ACB", "B"))
    print("receiver outputs for 00 01 10 11", pair["qwen_wire"], pair["smol_wire"])

    b = ask("ABC", "B")
    assert [int(v > 0) for v in b] == [x[2] for x in cube]
    print("Post hoc matched comparison, fixed A C, signed logits at B=0 and B=1")
    for i in (0, 1, 4, 5):
        print(cube[i][0], cube[i][2], round(b[i], 4), round(b[i+2], 4))
    for training in (0, 1):
        start = 4 * training
        train = b[start:start+4]
        test = b[4-start:8-start]
        threshold = [(train[i] + train[i+2])/2 for i in (0, 1)]
        print("train A", training, "thresholds", threshold, "test logits", test)
        for mode in ("sign", "global", "indexed", "swapped"):
            def decide(v):
                cut = {"sign": 0, "global": sum(train)/4,
                       "indexed": threshold[int(v > 0)],
                       "swapped": threshold[int(v <= 0)]}[mode]
                return int(v > cut)
            bits = [decide(v) for v in test]
            hits = [sum(wire[2*(1-training)+bit] == ((1-training) ^ (i//2))
                        for i, bit in enumerate(bits))
                    for wire in ([0, 1, 1, 0], pair["qwen_wire"], pair["smol_wire"])]
            print(mode, bits, "pairs", sum(bits[i] < bits[i+2] for i in (0, 1)),
                  "XOR/4", *hits)


if __name__ == "__main__":
    main()
