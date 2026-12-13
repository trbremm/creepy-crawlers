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

    errors = (OSError, ValueError, KeyError, TypeError, AttributeError)
    try:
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
