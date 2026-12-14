"""Run a compiled scalar schedule over a vector of continuous pulse trials."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import numpy as np
from .engine import Compiler, Runner, execute

descriptor = json.loads(Path(__file__).with_name("examples").joinpath("smooth_memory.json").read_text())


def simulate(program, start, gain, ticks, kick=0., exact=False):
    runner = Runner.from_program(program)
    if not exact:
        # Keep the compiler's schedule and operations, use float64 for long runs.
        for _, _, args in runner.steps:
            args[:] = [(s, d, float(v)) for s, d, v in args]
    pulse, feedback = [program["inputs"][k][0] for k in ("pulse", "gain")]
    for t in range(ticks+1):
        signal = start if t == 0 else kick if t == 401 else 0
        yield runner.step([(pulse, signal), (feedback, gain)], encode_output=False)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--web", type=Path)
    args = parser.parse_args()
    execute(descriptor)
    program = Compiler(descriptor).build()
    assert {op for _, op, _ in program["steps"]} == {"add", "mul"}
    if args.web:
        args.web.open("x").write("const smoothProgram = "+json.dumps(program)+";\n")
    linear = Compiler(descriptor).build({"brake":0})
    for start in [-1, Fraction(1, 1000), Fraction(2, 5), 1]:
        a = list(simulate(program, start, Fraction(29,25), 6, exact=True))
        b = list(simulate(program, float(start), 1.16, 6))
        assert max(abs(float(x)-y) for x,y in zip(a,b)) < 1e-14
    starts = np.concatenate([np.arange(-1000,1001)/1000,
                             *[np.random.default_rng(s).uniform(-1,1,1000) for s in (11,29,47)],
                             [-1e-12, 1e-12]])
    rows = {}
    for g in (.9, 1., 1.16):
        trace = np.stack(list(simulate(program, starts, g, 400)))
        assert np.all(trace[:,1000] == 0)
        if g != 1:
            expected = np.sign(starts)*(.8 if g>1 else 0.)
            err = abs(trace[-1]-expected)
            assert np.max(err) < 1e-8
        print(g, "range", trace[-1].min(), trace[-1].max(), "tiny", trace[-1,-1])
        rows[str(g)] = {str(t):trace[t,[0,999,1000,1001,2000,-2,-1]].tolist()
                        for t in (0,1,10,40,100,200,400)}
        if g>1:
            print("first above .4", [int(np.argmax(trace[:,i]>.4)) for i in (1001,-1)])
            print("max errors", [float(max(block)) for block in np.split(err,[2001,3001,4001,5001])])
    assert np.array_equal(list(simulate(linear, starts, 1., 400))[-1],starts)
    for kick in (-.1,-.9):
        trace = list(simulate(program, .001, 1.16, 800, kick))
        rows[str(kick)] = [trace[t] for t in (400,401,800)]
        assert abs(trace[-1]-(.8 if kick==-.1 else -.8))<1e-10
        print(kick, rows[str(kick)])
    with args.out.open("x") as f:
        json.dump(rows,f,indent=2,allow_nan=False)


if __name__ == "__main__":
    main()
