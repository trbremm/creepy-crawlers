"""Build and verify volume artifacts."""

import argparse
import json
from pathlib import Path

from .artifact import build_artifact, verify_artifact
from .godot_board import emit_godot


def main():
    parser = argparse.ArgumentParser(prog="python -m volumes", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Compile an exact scalar or frozen fly descriptor")
    build.add_argument("descriptor", type=Path)
    build.add_argument("--out", required=True, type=Path, help="Write to a fresh artifact path")
    build.add_argument("--target", choices=("artifact", "godot"), default="artifact",
                       help="Emit the portable artifact or a standalone Godot 4 script")
    verify = commands.add_parser("verify", help="Replay an artifact and check its expected outputs")
    verify.add_argument("artifact", type=Path)
    args = parser.parse_args()

    try:
        if args.command == "build":
            descriptor = json.loads(args.descriptor.read_text(encoding="utf-8"))
            if args.target == "godot":
                source = emit_godot(descriptor)
                with args.out.open("x", encoding="utf-8") as file:
                    file.write(source)
                print(f"Wrote {args.out} (Godot 4 controller)")
                return
            artifact = build_artifact(descriptor)
            data = json.dumps(artifact, indent=2, allow_nan=False)
            with args.out.open("x", encoding="utf-8") as file:
                file.write(data + "\n")
            print(f"Wrote {args.out} ({len(artifact['cases'])} cases)")
        else:
            artifact = json.loads(args.artifact.read_text(encoding="utf-8"))
            summary = verify_artifact(artifact)
            if summary:
                print(summary)
            else:
                for case in artifact["cases"]:
                    for check in case["checks"]:
                        print(f"{case['name']}, tick {check['tick']}, {check['port']} = {json.dumps(check['equals'])}")
            print(f"Verified {len(artifact['cases'])} cases")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
