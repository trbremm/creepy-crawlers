"""Run the genome forager with one replaceable pulse organ. Requires Node.js."""
import argparse
import json
from pathlib import Path
import subprocess

from . import artifacts as api, engine, morph
from .genome import node


def pulse_spec(countdown):
    """Four high ticks per launch. A later launch refreshes the pulse."""
    zero = {"value": 0}
    if countdown:
        old = {"from": "level.out", "delay": 1, "initial": 0}
        nodes = dict(active=node("nonzero", old),
                     less=node("add", old, {"value": -1}),
                     decay=node("select", "active.out", "less.out", zero),
                     level=node("select", "@launch", {"value": 4}, "decay.out"),
                     high=node("nonzero", "level.out"))
    else:
        def tap(n):
            return {"from": "event.out", "delay": n, "initial": 0}
        nodes = dict(event=node("select", "@launch", {"value": 1}, zero),
                     recent=node("add", "event.out", tap(1)),
                     earlier=node("add", tap(2), tap(3)),
                     level=node("add", "recent.out", "earlier.out"),
                     high=node("nonzero", "level.out"))
    module = dict(inputs={"launch": "flag"}, nodes=nodes,
                  outputs={"pulse": dict(type="flag", source="high.out")})
    case = dict(name="refresh", ticks=10,
                inputs={"launch": {"default": False, "at": {"1": True, "4": True}}},
                checks=[dict(tick=t, port="pulse", equals=1 <= t < 8) for t in range(10)])
    return dict(version=1, entry="pulse", modules={"pulse": module}, cases=[case])


def build():
    return morph.compile_plan(*(api.build(pulse_spec(counter)) for counter in (False, True)))


def simulate(plan, seed=780047, pairs=32, offset=2):
    """The host waits for this tick's output before moving or sampling again."""
    script = Path(__file__).with_suffix(".cjs")
    cmd = ["node", str(script), str(seed), str(pairs), str(offset)]
    return run_host(plan, cmd)


def run_host(plan, cmd):
    """Run the verified pair on requests issued by a live host."""
    api.verify(plan)
    pair = None
    result = None
    with subprocess.Popen(cmd, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as host:
        try:
            for line in host.stdout:
                request = json.loads(line)
                if "result" in request:
                    result = request["result"]
                    break
                if request["tick"] == 0:
                    pair = morph.LivePair(plan["payload"])
                    if request["side"] == 1:
                        pair.swap()
                engine.require(pair is not None and pair.tick == request["tick"], "Host tick mismatch")
                action = request["action"]
                if action == "transfer":
                    pair.swap()
                elif action == "cold":
                    # The target is identical to transfer, but receives no history.
                    pair.side = 1 - pair.side
                    pair.runner = engine.Runner.from_program(pair.programs[pair.side])
                else:
                    engine.require(action == "stay", "Unknown intervention")
                output = pair.step({"launch": request["launch"]})
                print(api.encode(dict(side=pair.side, **output)), file=host.stdin, flush=True)
            engine.require(host.wait() == 0 and result is not None, "Forager did not complete")
        except BaseException:
            host.kill()
            raise
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=780047)
    parser.add_argument("--pairs", type=int, default=32)
    parser.add_argument("--offset", type=int, choices=(1, 2, 3), default=2,
                        help="Number of high ticks before replacement")
    parser.add_argument("--out", type=Path, help="New directory for plan and evidence")
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("Use a positive number of world pairs")
    plan = build()
    print(morph.summary(plan["payload"]))
    result = simulate(plan, args.seed, args.pairs, args.offset)
    print(json.dumps(result["summary"], indent=2))
    if result["example"]:
        example = result["example"]
        print("World", example["world"], "transfer before tick", example["swap"])
        print("tick  pulse T/C   turn T/C         scent T/C       food T/C")
        for row in example["trace"]:
            print(f"{row[0]:4}  {row[1]}/{row[2]}       {row[3]: .4f}/{row[4]: .4f}  "
                  f"{row[5]: .4f}/{row[6]: .4f}    {row[7]}/{row[8]}")
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        api.write(args.out/"morph.json", plan)
        api.write(args.out/"report.json", result)


if __name__ == "__main__":
    main()
