"""Build, verify, run and natively compile volume artifacts.

This is the one public entry point. It writes two artifact formats and picks between them:
- `volumes-artifact` (volumes/artifact.py): exact scalar descriptors and the frozen fly with its own replay;
- `drfrankenstein-volume` (volumes/drf.py): trained field and mixed boards checked against a field replay.
`build --target auto` (the default) writes the portable artifact when that compiler accepts the descriptor and
otherwise the DrFrankenstein one; `--reference` or `--target drf` asks for DrFrankenstein directly. `verify` reads
either format. `run` and `native` work on DrFrankenstein artifacts. `python -m volumes.drf` is kept as an alias."""

import argparse
import json
from pathlib import Path

from .artifact import FORMAT as PORTABLE, build_artifact, verify_artifact
from .godot_board import emit_godot

DRF = "drfrankenstein-volume"


def write_portable(artifact, out):
    data = json.dumps(artifact, indent=2, allow_nan=False)
    with out.open("x", encoding="utf-8") as file:
        file.write(data + "\n")
    print(f"Wrote {out} ({len(artifact['cases'])} cases)")


def verify_portable(artifact):
    summary = verify_artifact(artifact)
    if summary:
        print(summary)
    else:
        for case in artifact["cases"]:
            for check in case["checks"]:
                print(f"{case['name']}, tick {check['tick']}, {check['port']} = {json.dumps(check['equals'])}")
    print(f"Verified {len(artifact['cases'])} cases")


def read_drf(path):
    from . import drf
    artifact = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(artifact, dict) or artifact.get("format") != DRF:
        raise ValueError(f"{path} is not a {DRF} artifact; run and native need one (build with --target drf)")
    return drf, artifact, drf.api.verify(artifact)


def main():
    parser = argparse.ArgumentParser(prog="python -m volumes", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("catalog", help="List brain recipes, import sources and robot ports")
    make = commands.add_parser("make", help="Build a named brain, drawing, recipe, board or robot")
    make.add_argument("source")
    make.add_argument("--out", type=Path, required=True)
    make.add_argument("--reference", type=Path)
    pack = commands.add_parser("pack", help="Build and test a standalone DrFrankenstein source kit")
    pack.add_argument("--out", type=Path, required=True)
    robot = commands.add_parser("robot", help="List robot parts or compile a robot genome")
    robot.add_argument("genome", nargs="?", type=Path)
    robot.add_argument("--out", type=Path)
    grow = commands.add_parser("grow", help="Develop a local pulse ring from 'Flash every N ticks'")
    grow.add_argument("request")
    grow.add_argument("--variant", choices=("auto","plain","signed","toggle"), default="auto")
    grow.add_argument("--out", type=Path, required=True, help="New development directory")
    evolve = commands.add_parser("evolve", help="Grow a cheaper equivalent clock and compile its live swap")
    evolve.add_argument("source", type=Path, help="Directory produced by grow or evolve")
    evolve.add_argument("--out", type=Path, required=True, help="New development directory")
    for action, help_text in (("compare", "Find shared memory or a shortest counterexample"),
                              ("morph", "Compile a verified bidirectional live swap")):
        cmd = commands.add_parser(action, help=help_text)
        cmd.add_argument("left", type=Path)
        cmd.add_argument("right", type=Path)
        cmd.add_argument("--left-case", help="Left scalar case (default first)")
        cmd.add_argument("--right-case", help="Right scalar case (default first)")
        cmd.add_argument("--alphabet", type=Path, help="JSON array of allowed input rows (default all flag combinations)")
        if action == "morph":
            cmd.add_argument("--out", type=Path, required=True)
    build = commands.add_parser("build", help="Compile a descriptor into an artifact (or a Godot script)")
    build.add_argument("descriptor", type=Path)
    build.add_argument("--out", required=True, type=Path, help="Write to a fresh artifact path")
    build.add_argument("--target", choices=("auto", "artifact", "drf", "godot"), default="auto",
                       help="auto: portable artifact if that compiler accepts the descriptor, else DrFrankenstein; "
                            "artifact / drf: force one format; godot: a standalone Godot 4 script")
    build.add_argument("--reference", type=Path, help="Independent field replay JSON (DrFrankenstein build)")
    verify = commands.add_parser("verify", help="Replay an artifact of either format and check its expected outputs")
    verify.add_argument("artifact", type=Path)
    run = commands.add_parser("run", help="Stream JSON lines through a DrFrankenstein artifact; null resets")
    run.add_argument("artifact", type=Path)
    run.add_argument("--case", help="Scalar parameter case (default first)")
    native = commands.add_parser("native", help="Build and test a native CPU library for a DrFrankenstein field board")
    native.add_argument("artifact", type=Path)
    native.add_argument("--out", type=Path, required=True, help="New directory for library, C header and manifest")
    predict = commands.add_parser("predict", help="Static restoring states and observation times for scalar feedback")
    predict.add_argument("descriptor", type=Path)
    predict.add_argument("observer", type=Path, help="JSON pulse domain samples, constants, output and radius")
    predict.add_argument("--out", type=Path)
    args = parser.parse_args()
    from . import artifacts as api
    from .engine import require

    errors = (OSError, ValueError, KeyError, TypeError, AttributeError)
    try:
        if args.command == "pack":
            from .kit import pack
            pack(args.out)
            return
        if args.command == "catalog":
            from .builder import HERE, RECIPES
            from .robot import catalog
            print(json.dumps(dict(recipes=RECIPES, robot=catalog(),
                                  simulated_bodies=api.read(HERE/"body_ports.json"),
                                  imports=["latch", "reflex", "reflex_history_buffer", "insulation",
                                           "frankenbolt", "bolt_direct", "flash every 8 ticks", "relation/X",
                                           "hive/{life,highlife,counter,alternate}_{11,29,47}"],
                                  checkpoint_index="python -m volumes.shelves"), indent=2))
            return
        if args.command == "make":
            from .builder import make
            artifact = make(args.source, api.read(args.reference) if args.reference else None)
            message = api.verify(artifact)
            api.write(args.out, artifact)
            print(f"Built {args.out} | {message} | {artifact['sha256']}")
            return
        if args.command == "robot":
            from .robot import catalog, compile_robot
            if args.genome is None and args.out is None:
                print(api.encode(catalog()))
                return
            require(args.genome and args.out, "Provide a genome and --out together")
            artifact = compile_robot(api.read(args.genome))
            api.write(args.out, artifact)
            print(f"Built {args.out} | {api.verify(artifact)} | {artifact['sha256']}")
            return
        if args.command == "predict":
            try:
                import numpy
                import sympy
            except ImportError as exc:
                raise ValueError("predict requires numpy and sympy (see volumes/DISTINCTIONS.md)") from exc
            from .distinctions import forecast
            result = forecast(*(json.loads(p.read_text(encoding="utf-8-sig"))
                                for p in (args.descriptor, args.observer)))
            report = json.dumps(result, indent=2, allow_nan=False)
            if args.out:
                with args.out.open("x", encoding="utf-8") as file:
                    print(report, file=file)
            else:
                print(report)
        elif args.command == "grow":
            from .genome import export
            export(args.request, args.out, args.variant)
            return
        elif args.command=="evolve":
            from .genome import evolve
            report = evolve(args.source, args.out)
            for trial in report["trials"]:
                print(trial["layout"], trial.get("reason") or trial["evidence"])
            print(f"Selected {report['selected']} | {report['before']} -> {report['after']} steps/tick")
            return
        elif args.command in ("compare", "morph"):
            from .morph import compile_plan, summary
            alphabet = api.read(args.alphabet) if args.alphabet else None
            require(not args.alphabet or isinstance(alphabet, list), "Expected an alphabet array")
            result = compile_plan(api.read(args.left), api.read(args.right),
                                  args.left_case, args.right_case, alphabet)
            if args.command == "morph":
                api.write(args.out, result)
                print("Built", args.out)
            print(summary(result["payload"]))
            return
        elif args.command == "build":
            descriptor = json.loads(args.descriptor.read_text(encoding="utf-8"))
            target = "drf" if args.reference and args.target == "auto" else args.target
            if target == "godot":
                source = emit_godot(descriptor)
                with args.out.open("x", encoding="utf-8") as file:
                    file.write(source)
                print(f"Wrote {args.out} (Godot 4 controller)")
            elif target == "artifact":
                write_portable(build_artifact(descriptor), args.out)
            elif target == "drf":
                from . import drf
                drf.build(args.descriptor, args.out, args.reference, descriptor=descriptor)
            else:
                try:
                    artifact = build_artifact(descriptor)
                except errors as portable_error:
                    from . import drf
                    try:
                        drf.build(args.descriptor, args.out, None, descriptor=descriptor)
                    except drf.ERRORS as drf_error:
                        raise ValueError(f"portable compiler: {portable_error}; "
                                         f"DrFrankenstein compiler: {drf_error}") from drf_error
                else:
                    write_portable(artifact, args.out)
        elif args.command == "verify":
            artifact = json.loads(args.artifact.read_text(encoding="utf-8-sig"))
            if isinstance(artifact, dict) and artifact.get("format") == DRF:
                from . import drf
                print("Verified", drf.api.verify(artifact))
            else:
                verify_portable(artifact)
        elif args.command == "run":
            drf, artifact, _ = read_drf(args.artifact)
            drf.run(artifact, args.case)
        else:
            drf, artifact, _ = read_drf(args.artifact)
            drf.native(artifact["payload"], args.out)
    except Exception as exc:
        from . import drf
        if isinstance(exc, errors + drf.ERRORS):
            parser.error(str(exc))
        raise


if __name__ == "__main__":
    main()
