"""Load the verified two-clause schedule and change its world between reads."""
import argparse
from pathlib import Path
from volumes import artifacts as api, engine, genome
from .clause import PAUSE, NAMES, parse
from .chain import develop
from .school import load

ROOT = Path(__file__).with_name("pair")
SECOND = "The moth is followed by the light."


def inputs(first, second, bits, detect):
    if len(bits)!=3 or set(bits)-set("01"):
        raise ValueError("Use three bits in beetle, light, moth order")
    row = dict(h0=int(bits[0]), h1=int(bits[1]), h2=int(bits[2]), p0=2,p1=7,p2=-4)
    for i, t in enumerate((first, second)):
        for k,v in dict(parse(t, detect), askTarget=bool(i)).items():
            row[f"c{i}_{k}"] = v
    return row


def compile_pair():
    gene = dict(copies=2)
    d = develop(**gene)
    rows = [inputs(PAUSE, SECOND, "100", None), inputs("", "", "011", None),
            inputs("", "The beetle follows the moth.", "000", None)]
    ports = {k: {"default":v, "at":{"1":rows[1][k], "2":rows[2][k]}} for k,v in rows[0].items()}
    checks = [dict(tick=t,port=k,equals=v) for t, values in enumerate([
        dict(path=0,c0_suspended=1,c1_actor=1), dict(path=1,c0_thenActive=0,c0_active=1),
        dict(path=0,c0_target=1,c1_actor=0,c1_active=1)]) for k,v in values.items()]
    d["cases"].append(dict(name="join", ticks=3, inputs=ports, checks=checks))
    artifact = api.build(d)
    if not ROOT.exists():
        genome.save_growth(ROOT, dict(genome=gene, entry="chain", shared=["hunger","positions"]), d, artifact)
    assert api.read(ROOT/"genome.json") == gene and api.read(ROOT/"descriptor.json")==d
    assert api.read(ROOT/"circuit.json")==artifact
    print(api.verify(artifact))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", default=PAUSE)
    parser.add_argument("--second", default=SECOND)
    parser.add_argument("--bits", nargs="+", default=["100","011","000"])
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.build:
        compile_pair()
    artifact = api.read(ROOT/"circuit.json")
    api.verify(artifact)
    program = artifact["payload"]["cases"][0]["program"]
    run = engine.Runner.from_program(program)
    detect = load()
    print(args.first, "/", args.second)
    for tick, bits in enumerate(args.bits):
        row = inputs(args.first if not tick else "", args.second if not tick else "", bits, detect)
        out = run.step((j,engine.value_as(row[k],kind)) for k,(j,kind) in program["inputs"].items())
        result = dict(zip(program["outputs"], map(int,out)))
        def describe(i):
            r = {k[3:]:v for k,v in result.items() if k.startswith(f"c{i}_")}
            state = "following" if r["active"] else "suspended" if r["suspended"] else "stopped"
            return f"{NAMES[r['actor']]} -> {NAMES[r['target']]} ({state})"
        print(bits, describe(0), "|", describe(1), "| active path", result["path"])


if __name__ == "__main__":
    main()
