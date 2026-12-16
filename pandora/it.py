"""Project IT. Keep discovery passive and run fixed checks only on explicit request."""
from importlib.util import find_spec
import json
import os
import shutil
import subprocess
import sys


def dependencies():
    return {
        "optional_commands": {n: bool(shutil.which(n)) for n in
                              ("git", "node", "bash", "pwsh", "powershell")},
        "optional_packages": {n: bool(find_spec(n)) for n in
                              ("numpy", "torch", "matplotlib", "gymnasium", "mujoco")},
    }


# Use the same input everywhere. Reading a CUDA scalar back also checks completion.
CHECKS = {
    "python": ("python", "print(sum(x*x for x in range(1, 5)))"),
    "node": ("node", "console.log([1,2,3,4].reduce((s,x)=>s+x*x,0))"),
    "numpy": ("numpy", "import numpy as np; x=np.arange(1,5); print(x @ x)"),
    "torch_cpu": ("torch", "import torch; x=torch.arange(1.,5.,device='cpu'); print((x @ x).item())"),
    "torch_cuda": ("torch", """
import torch
if torch.cuda.is_available():
    x = torch.arange(1.,5.,device='cuda')
    print((x @ x).item())
else:
    print('unavailable')
"""),
}


def probe(name):
    runtime, code = CHECKS[name]
    if runtime == "node":
        command = ["node", "-e", code]
        paths = None
    else:
        # Preserve the caller's package search path, including -S and virtualenvs.
        flags = [flag for flag, enabled in (("-S", sys.flags.no_site), ("-I", sys.flags.isolated)) if enabled]
        command = [sys.executable, "-B", *flags, "-c",
                   "import sys,json; sys.path[:]=json.load(sys.stdin)\n" + code]
        paths = json.dumps(sys.path)
    try:
        child = subprocess.run(command, input=paths, text=True, encoding="utf-8",
                               errors="replace", capture_output=True, timeout=20)
    except subprocess.TimeoutExpired:
        return "timeout"
    except OSError:
        return "launch failed"
    if child.returncode:
        return "execution failed"
    output = child.stdout.strip()
    if name == "torch_cuda" and output == "unavailable":
        return "unavailable"
    return "passed" if output in ("30", "30.0") else "unexpected output"


def report(run=False):
    found = dependencies()
    visible = {"python": True, **found["optional_commands"], **found["optional_packages"]}
    checks = {}
    for name, (runtime, _) in CHECKS.items():
        if not visible[runtime]:
            checks[name] = "dependency missing"
        else:
            checks[name] = probe(name) if run else "untested"
    return {
        "platform": sys.platform, "python": sys.version.split()[0],
        "process_bits": 64 if sys.maxsize > 2**32 else 32,
        "logical_cpus": os.cpu_count(), "site_disabled": bool(sys.flags.no_site),
        **found, "probe_requested": run, "test": "sum of squares 1 through 4 = 30",
        "checks": checks,
        "verified": [name for name, result in checks.items() if result == "passed"],
    }


def describe(data):
    lines = [f"Project IT | {data['platform']} | Python {data['python']} "
             f"({data['process_bits']}-bit) | logical CPUs reported: {data['logical_cpus'] or 'unknown'}"]
    if data["site_disabled"]:
        lines.append("Python started without site packages (-S).")
    for group in ("optional_commands", "optional_packages"):
        names = [name for name, present in data[group].items() if present]
        lines.append("Visible " + group.split("_")[1] + ": " + (", ".join(names) or "none"))
    lines.append(data["test"])
    lines.extend(f"  {name}: {result}" for name, result in data["checks"].items())
    if data["probe_requested"]:
        lines.append("Verified for this calculation: " + (", ".join(data["verified"]) or "none"))
    else:
        lines.append("Test locally in a terminal with python -m pandora it --probe")
    return "\n".join(lines)

