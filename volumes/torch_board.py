"""PyTorch deployment runner for homogeneous field boards."""

import hashlib
import json
import os
import platform
import subprocess

import torch


def fingerprint(board):
    """Identify the measured implementation, board, execution settings and hardware."""
    cuda = torch.cuda.get_device_properties(torch.cuda.current_device())
    try:
        driver = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            text=True, timeout=3).splitlines()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        driver = None
    data = json.dumps(board, sort_keys=True, separators=(",", ":")).encode()
    return dict(kernel="dense-f64-host-io-v1", board=hashlib.sha256(data).hexdigest(),
                cpu=os.environ.get("PROCESSOR_IDENTIFIER") or platform.processor() or platform.machine(),
                os=platform.platform(), threads=torch.get_num_threads(), torch=str(torch.__version__),
                cuda=torch.version.cuda, gpu=cuda.name, capability=[cuda.major, cuda.minor],
                memory=cuda.total_memory, driver=driver)


def select_backend(board, batch, profile=None, *, allow_native=True):
    """Choose once when creating a batch. CPU is the uncalibrated fallback."""
    if not isinstance(profile, dict) or not torch.cuda.is_available():
        return "cpu"
    cutoff = profile.get("cuda_from")
    lower, upper = profile.get("min_batch"), profile.get("max_batch")
    if any(type(n) is not int for n in (lower, upper)) or not 1 <= lower <= batch <= upper:
        return "cpu"
    use_cuda = type(cutoff) is int and lower <= cutoff <= batch
    native_wins = profile.get("native_wins", {}) if allow_native else {}
    if allow_native and not use_cuda:
        native_wins = profile.get("native_cpu_wins", native_wins)
    if not (native_wins or use_cuda) or profile.get("target") != fingerprint(board):
        return "cpu"
    if native_wins:
        from native_board import digest
        sizes = sorted(int(k) for k in native_wins)
        left = max((b for b in sizes if b <= batch), default=None)
        right = min((b for b in sizes if b >= batch), default=None)
        if (native_wins.get(str(left)) is True and native_wins.get(str(right)) is True
                and profile.get("native_digest") and profile["native_digest"] == digest(board)):
            return "native"
    return "cuda" if use_cuda else "cpu"


def layout(program):
    slots = [slot for slot, _ in program["inputs"].values()]
    dests = [dest for dest, _, _ in program["steps"]]
    ports = []
    for _, op, args in program["steps"]:
        if op != "fly_field_adder":
            raise ValueError("Batched deployment requires a single group of field adders")
        if len(args) != 2:
            raise ValueError("Field adders need two drives")
        for slot, delay, initial in args:
            if delay and initial != "0":
                raise ValueError("Expected zero initial history")
            if delay == 0 and slot in slots:
                ports.append(slots.index(slot))
            elif delay == 1 and slot in dests:
                ports.append(len(slots) + dests.index(slot))
            else:
                raise ValueError("Expected external drives or one-tick cell feedback")
    return ports, [dests.index(slot) for slot, _ in program["outputs"].values()]


class BatchedBoard:
    @classmethod
    def deploy(cls, board, batch, profile=None):
        """Create zeroed state on the selected backend using a loaded calibration profile."""
        device = select_backend(board, batch, profile)
        if device == "native":
            from native_board import NativeBoard
            try:
                return NativeBoard(board, batch)
            except OSError:
                device = select_backend(board, batch, profile, allow_native=False)
        return cls(board, batch, device)

    def __init__(self, board, batch, device):
        program, part = board["program"], board["part"]
        field = part["weights"]
        self.device = device
        self.alpha = part["alpha"]
        self.dtype = torch.float64
        self.input_names = list(program["inputs"])
        ports, self.output_order = layout(program)
        self.ports = torch.tensor(ports, device=device)
        cells = len(program["steps"])
        self.h = torch.zeros(batch, cells, field["n"], device=device, dtype=self.dtype)
        self.previous = torch.zeros(batch, cells, 2, device=device, dtype=self.dtype)
        tensor = lambda value: torch.tensor(value, dtype=self.dtype, device=device)
        weights = field["W"]
        matrix = torch.zeros(field["n"], field["n"], dtype=self.dtype)
        matrix.index_put_((torch.tensor(weights["j"]), torch.tensor(weights["i"])),
                          torch.tensor(weights["w"], dtype=self.dtype), accumulate=True)
        self.recurrent = matrix.to(device)
        self.drive = torch.cat((tensor(field["fa"]), tensor(field["fb"])), dim=1).T.contiguous()
        self.readout = tensor(field["rd"]) * (tensor(field["sl"]) == 1).unsqueeze(1)
        self.is_field = tensor(field["isf"]).bool()
        self.self_gain = tensor(field["A"])
        self.bias = tensor(field["base"])

    def reset(self):
        self.h.zero_()
        self.previous.zero_()

    def step(self, external):
        values = torch.cat((external.to(self.device), self.previous), dim=1)
        inputs = values.index_select(1, self.ports).reshape(*self.h.shape[:2], 4)
        activation = self.self_gain * self.h + self.h @ self.recurrent + self.bias
        self.h = torch.where(self.is_field, inputs @ self.drive,
                             (1 - self.alpha) * self.h + self.alpha * activation.tanh())
        self.previous = self.h @ self.readout
        return self.previous[:, self.output_order].cpu()



