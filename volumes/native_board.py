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
    source = SOURCE.read_bytes()
    if board["format"] == "mixed-board-v1":
        from .mixed_native import source_for
        source += source_for(board, "").encode()
    return hashlib.sha256(b"field-abi-1" + source + data).hexdigest()


def library_path(board):
    ext = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
    return ROOT / "build" / (identity(board) + ext)


def digest(board):
    path = library_path(board)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


ARITY = {"shelf_relay": 1, "fly_field_adder": 2}


def native_layout(program, kernel, arity=None):
    """Port indices address inputs, previous outputs, then current outputs."""
    arity = ARITY[kernel] if arity is None else arity
    inputs = [slot for slot, _ in program["inputs"].values()]
    cells = [slot for slot, _, _ in program["steps"]]
    ports = []
    for index, (_, op, args) in enumerate(program["steps"]):
        if op != kernel or len(args) != arity:
            raise ValueError(f"Native target expects only {kernel} operations")
        for slot, delay, initial in args:
            if initial != "0":
                raise ValueError("Native field ports require zero initialization")
            if delay == 0 and slot in inputs:
                ports.append(inputs.index(slot))
            elif delay == 1 and slot in cells:
                ports.append(len(inputs) + cells.index(slot))
            elif delay == 0 and slot in cells[:index]:
                ports.append(len(inputs) + len(cells) + cells.index(slot))
            else:
                raise ValueError("Native inputs need an external drive or a cell with delay 0 or 1")
    return ports, [cells.index(slot) for slot, _ in program["outputs"].values()]


WIDTH = {"dip64": 1, "arrow64": 2}


def header(board):
    from .portable import KERNELS, kernel_layout, kernel_ports
    p, part = board["program"], board["part"]
    w = part["weights"]
    n = w["n"]
    if board["format"] != "field-board-v1" or part["kernel"] not in KERNELS or type(n) != int or n <= 0:
        raise ValueError("Expected a trained field board")
    in_types, out_type = kernel_ports(part)
    arity = len(in_types)
    ports, order = native_layout(p, part["kernel"], arity)
    cells = len(p["steps"])
    if not cells or not order:
        raise ValueError("Expected at least one cell and output")
    widths = [WIDTH[kind] for _, kind in p["inputs"].values()]
    offsets_in = [sum(widths[:i]) for i in range(len(widths))]
    lines = [f'constexpr char identity[] = "{identity(board)}";',
             f'constexpr int out_width={WIDTH[out_type]}, arity={arity};',
             f'constexpr int neurons={n}, cells={cells}, inputs={len(p["inputs"])}, outputs={len(order)};',
             f'constexpr int drive_stride={sum(widths)};']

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
    array("ports", ports, cells * arity, True)
    array("order", order, len(order), True)
    array("drive_offset", offsets_in, len(offsets_in), True)
    array("in_width", [WIDTH[k] for k in in_types], arity, True)
    array("field", [bool(x) for x in w["isf"]], n, True)
    writes, readout = kernel_layout(part)
    array("readable", [r is not None for r in readout], n, True)
    for symbol, key in [("gain", "A"), ("bias", "base")]:
        array(symbol, w[key], n)
    if any(r is not None and len(r) != 2 for r in readout):
        raise ValueError("Expected readout pairs")
    array("readout", [x for r in readout for x in (r or (0.0, 0.0))], 2*n)
    array("readout_const", list(w.get("rc", (0.0, 0.0))), 2)
    starts, inputs_of, us = [0], [], []
    for entries in writes:
        for i, u in entries:
            if type(i) != int or not 0 <= i < arity or len(u) != 2:
                raise ValueError("Invalid field write")
            inputs_of.append(i)
            us.extend(u)
        starts.append(len(inputs_of))
    array("write_offsets", starts, n + 1, True)
    array("write_input", inputs_of, len(inputs_of), True)
    array("write_u", us, len(us))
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


def build(board, path=None):
    path = library_path(board) if path is None else Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        work = Path(temp)
        source = SOURCE
        if board["format"] == "mixed-board-v1":
            from .mixed_native import source_for
            source = work / "mixed.cpp"
            source.write_text(source_for(board, identity(board)))
            shutil.copyfile(SOURCE, work / SOURCE.name)
        else:
            (work / "field_weights.h").write_text(header(board))
        target = work / path.name
        if os.name == "nt" and shutil.which("cl"):
            cmd = ["cl", "/nologo", "/O2", "/EHsc", "/std:c++17", "/fp:precise", "/LD",
                   "/I.", str(source), "/link", "/OUT:" + str(target)]
        else:
            cmd = [os.environ.get("CXX", "c++"), "-std=c++17", "-O3", "-ffp-contract=off",
                   "-shared", "-fPIC", "-I.", str(source), "-o", str(target)]
        subprocess.run(cmd, cwd=work, check=True)
        os.replace(target, path)
    return path


class NativeHandle:
    device = "native"

    def __init__(self, board, batch, *, path=None):
        if type(batch) != int or not 1 <= batch <= 2**31-1:
            raise ValueError("Invalid batch size")
        lib = ctypes.CDLL(str(library_path(board) if path is None else Path(path).resolve()))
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
        self.input_names = list(board["program"]["inputs"])
        self.output_names = list(board["program"]["outputs"])
        if board["format"] == "mixed-board-v1":
            from .mixed_native import widths
            self.input_widths, self.output_widths = widths(board)
            self.shape = (batch, sum(self.input_widths))
            self.output_shape = (batch, sum(self.output_widths))
            return
        program = board["program"]
        self.input_widths = [WIDTH[kind] for _, kind in program["inputs"].values()]
        self.output_widths = [WIDTH[kind] for _, kind in program["outputs"].values()]
        components = self.output_widths[0]
        if set(self.input_widths) == {components}:
            del self.input_widths, self.output_widths
            self.shape = (batch, len(self.input_names), components)
            self.output_shape = (batch, len(program["outputs"]), components)
        else:  # Ports of different widths are packed in order per batch item, as in mixed boards.
            self.shape = (batch, sum(self.input_widths))
            self.output_shape = (batch, sum(self.output_widths))

    def reset(self):
        with self.lock:
            self.lib.field_reset(self.state)

    def step(self, row):
        """One named frame for the compiler's batch-one reference replay."""
        if self.shape[0] != 1 or set(row) != set(self.input_names):
            raise ValueError("Expected one drive per input and batch size one")
        if hasattr(self, "input_widths"):
            from .mixed_native import step_batch
            return step_batch(self, [row])[0]
        n = self.shape[-1]
        inputs = [v for k in self.input_names for v in ([row[k]] if n == 1 else row[k])]
        if len(inputs) != self.shape[1]*n:
            raise ValueError("Invalid native drive shape")
        drives = (ctypes.c_double * len(inputs))(*inputs)
        out = (ctypes.c_double * (self.output_shape[1]*n))()
        with self.lock:
            self.lib.field_step(self.state, drives, out)
        return {key:out[i] if n == 1 else out[i*n:(i+1)*n] for i,key in enumerate(self.output_names)}


class NativeBoard(NativeHandle):
    def __init__(self, board, batch, *, path=None):
        import torch
        super().__init__(board,batch,path=path)
        self.torch = torch

    def step(self, external):
        if external.device.type != "cpu" or external.dtype != self.torch.float64 or tuple(external.shape) != self.shape:
            raise ValueError(f"Expected host float64 drives with shape {self.shape}")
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
