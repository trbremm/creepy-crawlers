"""Grow, compile, compare, swap and run DrFrankenstein circuits."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

from . import artifacts as api
from .engine import require


def native(payload, folder):
    require(payload["kind"] in ("field", "mixed"),"Native builds currently require a field board")
    from . import native_board as backend
    board = payload["board"]
    if not ((os.name == "nt" and shutil.which("cl")) or shutil.which(os.environ.get("CXX","c++"))):
        raise ValueError("C++17 compiler missing. Use x64 Developer PowerShell on Windows or set CXX.")
    if payload["kind"] == "field":
        backend.native_layout(board["program"],board["part"]["kernel"])
    folder.mkdir(exist_ok=False,parents=True)
    path = backend.build(board,folder/("brain"+backend.library_path(board).suffix))
    runner = backend.NativeHandle(board,1,path=path)
    program = board["program"]

    error = api.field_replay(payload,runner)
    manifest = dict(version=1,library=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    abi=backend.identity(board),part_sha256=payload["part_sha256"],
                    inputs=list(program["inputs"]),outputs=list(program["outputs"]),
                    precision="binary64",components=runner.shape[-1],batch_tested=1,max_error=error,
                    tolerance=api.TOLERANCE,reset_checked=True)
    if payload["kind"] == "mixed":
        del manifest["components"]
        manifest.update(input_widths=runner.input_widths, output_widths=runner.output_widths,
                        layout="batch-major packed ports")
    api.write(folder/"manifest.json",manifest)
    (folder/"field_board.h").write_bytes((backend.ROOT/"field_board.h").read_bytes())
    print(f"Verified {path} | max error {error:.3g} | reset passed")


def main():
    parser = argparse.ArgumentParser(prog="python -m volumes",description=__doc__)
    commands = parser.add_subparsers(dest="action",required=True)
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
    build = commands.add_parser("build",help="Compile and check a version 1 descriptor")
    build.add_argument("descriptor",type=Path)
    build.add_argument("--out",type=Path,required=True,help="New JSON artifact")
    build.add_argument("--reference",type=Path,help="Independent field replay JSON")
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
    for action,help_text in (("verify","Replay a compiled artifact"),("run","Stream JSON lines, null resets"),
                             ("native","Build and test a native CPU library for a trained volume")):
        cmd = commands.add_parser(action,help=help_text)
        cmd.add_argument("artifact",type=Path)
        if action=="run":
            cmd.add_argument("--case",help="Scalar parameter case (default first)")
        if action=="native":
            cmd.add_argument("--out",type=Path,required=True,help="New directory for library, C header and manifest")
    args = parser.parse_args()
    try:
        if args.action == "pack":
            from .kit import pack
            pack(args.out)
            return
        if args.action == "catalog":
            from .builder import HERE, RECIPES
            from .robot import catalog
            import json
            print(json.dumps(dict(recipes=RECIPES, robot=catalog(),
                                  simulated_bodies=api.read(HERE/"body_ports.json"),
                                  imports=["latch", "reflex", "reflex_history_buffer", "insulation",
                                           "frankenbolt", "bolt_direct", "flash every 8 ticks", "relation/X",
                                           "hive/{life,highlife,counter,alternate}_{11,29,47}"],
                                  checkpoint_index="python -m volumes.shelves"), indent=2))
            return
        if args.action == "make":
            from .builder import make
            artifact = make(args.source, api.read(args.reference) if args.reference else None)
            message = api.verify(artifact)
            api.write(args.out, artifact)
            print(f"Built {args.out} | {message} | {artifact['sha256']}")
            return
        if args.action == "robot":
            from .robot import catalog, compile_robot
            if args.genome is None and args.out is None:
                print(api.encode(catalog()))
                return
            require(args.genome and args.out, "Provide a genome and --out together")
            artifact = compile_robot(api.read(args.genome))
            api.write(args.out, artifact)
            print(f"Built {args.out} | {api.verify(artifact)} | {artifact['sha256']}")
            return
        if args.action=="grow":
            from .genome import export
            export(args.request, args.out, args.variant)
            return
        if args.action=="evolve":
            from .genome import evolve
            report = evolve(args.source, args.out)
            for trial in report["trials"]:
                print(trial["layout"], trial.get("reason") or trial["evidence"])
            print(f"Selected {report['selected']} | {report['before']} -> {report['after']} steps/tick")
            return
        if args.action in ("compare", "morph"):
            from .morph import compile_plan, summary
            alphabet = api.read(args.alphabet) if args.alphabet else None
            require(not args.alphabet or isinstance(alphabet, list), "Expected an alphabet array")
            result = compile_plan(api.read(args.left), api.read(args.right),
                                  args.left_case, args.right_case, alphabet)
            if args.action == "morph":
                api.write(args.out, result)
                print("Built", args.out)
            print(summary(result["payload"]))
            return
        if args.action=="build":
            artifact = api.build(api.read(args.descriptor),api.read(args.reference) if args.reference else None)
            api.write(args.out,artifact)
            print(f"Built {args.out} | {artifact['payload']['kind']} | {artifact['sha256']}")
            return
        artifact = api.read(args.artifact)
        message = api.verify(artifact)
        if args.action=="verify":
            print("Verified",message)
        elif args.action=="native":
            native(artifact["payload"],args.out)
        else:
            import json
            rows = (json.loads(line) for line in sys.stdin if line.strip())
            for row in api.stream(artifact["payload"],rows,args.case):
                print(api.encode(row),flush=True)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,OSError,
            ImportError,subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
