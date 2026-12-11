"""Build and load the single-threaded, binary64 C++ backend for a field board."""

import argparse
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import weakref


ROOT = Path(__file__).resolve().parent / "native"
SOURCE = ROOT / "field_board.cpp"


def identity(board):
    # Input and output order are part of the tensor ABI.
    data = json.dumps(board, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(b"field-abi-1" + SOURCE.read_bytes() + data).hexdigest()


def library_path(board):
    ext = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
    return ROOT / "build" / (identity(board) + ext)


def digest(board):
    path = library_path(board)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def header(board):
    from torch_board import layout
    p, part = board["program"], board["part"]
    w = part["weights"]
    n = w["n"]
    if board["format"] != "field-board-v1" or part["kernel"] != "fly_field_adder" or type(n) != int or n <= 0:
        raise ValueError("Expected a trained fly field board")
    ports, order = layout(p)
    cells = len(p["steps"])
    if not cells or not order:
        raise ValueError("Expected at least one cell and output")
    lines = [f'constexpr char identity[] = "{identity(board)}";',
             f'constexpr int neurons={n}, cells={cells}, inputs={len(p["inputs"])}, outputs={len(order)};']

    def number(x):
        if type(x) not in (int, float) or not math.isfinite(x):
            raise ValueError("Expected a finite weight")
        return repr(float(x))

    def array(name, values, count, integer=False):
        if len(values) != count:
            raise ValueError(f"Incorrect size for {name}")
        values = [str(int(x)) if integer else number(x) for x in values]
        lines.append(f'constexpr {"int" if integer else "double"} {name}[] = '
                     + '{' + ','.join(values or ['0']) + '};')

    lines.append(f'constexpr double alpha = {number(part["alpha"])};')
    array("ports", ports, cells * 2, True)
    array("order", order, len(order), True)
    array("field", [bool(x) for x in w["isf"]], n, True)
    array("readable", [x == 1 for x in w["sl"]], n, True)
    for symbol, key in [("gain", "A"), ("bias", "base")]:
        array(symbol, w[key], n)
    for symbol, key in [("fa", "fa"), ("fb", "fb"), ("readout", "rd")]:
        if any(len(pair) != 2 for pair in w[key]):
            raise ValueError(f"Expected pairs for {key}")
        array(symbol, [x for pair in w[key] for x in pair], 2*n)
    rows = [[] for _ in range(n)]
    sparse = w["W"]
    for i, j, weight in zip(sparse["i"], sparse["j"], sparse["w"], strict=True):
        if type(i) != int or type(j) != int or not (0 <= i < n and 0 <= j < n):
            raise ValueError("Invalid recurrent connection")
        if not w["isf"][i]:
            rows[i].append((j, weight))
    offsets, sources, weights = [0], [], []
    for row in rows:
        for j, weight in row:
            sources.append(j)
            weights.append(weight)
        offsets.append(len(sources))
    array("offsets", offsets, n + 1, True)
    array("sources", sources, len(sources), True)
    array("weights", weights, len(weights))
    return "\n".join(lines)


def build(board):
    path = library_path(board)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        work = Path(temp)
        (work / "field_weights.h").write_text(header(board))
        target = work / path.name
        if os.name == "nt" and shutil.which("cl"):
            cmd = ["cl", "/nologo", "/O2", "/EHsc", "/std:c++17", "/fp:precise", "/LD",
                   "/I.", str(SOURCE), "/link", "/OUT:" + str(target)]
        else:
            cmd = [os.environ.get("CXX", "c++"), "-std=c++17", "-O3", "-ffp-contract=off",
                   "-shared", "-fPIC", "-I.", str(SOURCE), "-o", str(target)]
        subprocess.run(cmd, cwd=work, check=True)
        os.replace(target, path)
    return path


class NativeBoard:
    device = "native"

    def __init__(self, board, batch):
        import torch
        if type(batch) != int or not 1 <= batch <= 2**31-1:
            raise ValueError("Invalid batch size")
        lib = ctypes.CDLL(str(library_path(board)))
        ptr = ctypes.c_void_p
        for name, result, args in [
                ("field_identity", ctypes.c_char_p, []), ("field_create", ptr, [ctypes.c_int]),
                ("field_reset", None, [ptr]), ("field_destroy", None, [ptr]),
                ("field_step", None, [ptr, ptr, ptr])]:
            fn = getattr(lib, name)
            fn.argtypes, fn.restype = args, result
        if lib.field_identity().decode() != identity(board):
            raise ValueError("Native artifact and board differ")
        self.lib = lib
        self.lock = threading.Lock()
        self.state = lib.field_create(batch)
        if not self.state:
            raise MemoryError("Native state allocation failed")
        self._release = weakref.finalize(self, lib.field_destroy, self.state)
        self.torch = torch
        self.input_names = list(board["program"]["inputs"])
        self.shape = (batch, len(self.input_names), 2)
        self.output_shape = (batch, len(board["program"]["outputs"]), 2)

    def reset(self):
        with self.lock:
            self.lib.field_reset(self.state)

    def step(self, external):
        if external.device.type != "cpu" or external.dtype != self.torch.float64 or tuple(external.shape) != self.shape:
            raise ValueError("Expected host float64 drives with shape [batch, declared inputs, 2]")
        drives = external.resolve_neg().contiguous()
        out = self.torch.empty(self.output_shape, dtype=self.torch.float64, device="cpu")
        with self.lock:
            self.lib.field_step(self.state, drives.data_ptr(), out.data_ptr())
        return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    args = parser.parse_args()
    print(build(json.loads(args.board.read_text())))
