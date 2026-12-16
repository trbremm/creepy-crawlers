"""DrFrankenstein build, verify, run and native commands.
The public entry point is `python -m volumes` (volumes/__main__.py), which dispatches here for DrFrankenstein
descriptors and artifacts; `python -m volumes.drf` stays as a compatibility alias."""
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
        from .portable import kernel_ports
        backend.native_layout(board["program"],board["part"]["kernel"],len(kernel_ports(board["part"])[0]))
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
    if hasattr(runner, "input_widths"):
        del manifest["components"]
        manifest.update(input_widths=runner.input_widths, output_widths=runner.output_widths,
                        layout="batch-major packed ports")
    api.write(folder/"manifest.json",manifest)
    (folder/"field_board.h").write_bytes((backend.ROOT/"field_board.h").read_bytes())
    print(f"Verified {path} | max error {error:.3g} | reset passed")


ERRORS = (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,OSError,
          ImportError,subprocess.CalledProcessError)


def build(descriptor_path,out,reference=None,descriptor=None):
    """Compile a version 1 descriptor into a DrFrankenstein artifact and write it to a new file"""
    descriptor = api.read(descriptor_path) if descriptor is None else descriptor
    artifact = api.build(descriptor,api.read(reference) if reference else None)
    from .door import board_warnings  # shelf door, warning only (volumes/PLAN_ir.md)
    for line in board_warnings(descriptor):
        print("door warning:",line,file=sys.stderr)
    api.write(out,artifact)
    print(f"Built {out} | {artifact['payload']['kind']} | {artifact['sha256']}")
    return artifact


def run(artifact,case=None):
    """Stream JSON lines from stdin through a verified artifact (a null line resets)"""
    import json
    rows = (json.loads(line) for line in sys.stdin if line.strip())
    for row in api.stream(artifact["payload"],rows,case):
        print(api.encode(row),flush=True)


def main():
    parser = argparse.ArgumentParser(prog="python -m volumes.drf",description=__doc__)
    commands = parser.add_subparsers(dest="action",required=True)
    build_cmd = commands.add_parser("build",help="Compile and check a version 1 descriptor")
    build_cmd.add_argument("descriptor",type=Path)
    build_cmd.add_argument("--out",type=Path,required=True,help="New JSON artifact")
    build_cmd.add_argument("--reference",type=Path,help="Independent field replay JSON")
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
        if args.action=="build":
            build(args.descriptor,args.out,args.reference)
            return
        artifact = api.read(args.artifact)
        message = api.verify(artifact)
        if args.action=="verify":
            print("Verified",message)
        elif args.action=="native":
            native(artifact["payload"],args.out)
        else:
            run(artifact,args.case)
    except ERRORS as exc:
        parser.error(str(exc))

if __name__=="__main__":
    main()
