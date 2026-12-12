"""Passive arrival check. With no arguments only the synthetic ear runs."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scan", action="store_true", help="List nearby supported robots")
    mode.add_argument("--address", help="Record a stationary BOLT at this address")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    ear = ["node", here / "arrival.cjs"]
    if not args.scan and args.address is None:
        subprocess.run([*ear, "--demo"], check=True)
        return
    python = Path(sys.executable)
    if sys.prefix == sys.base_prefix and "LOCALAPPDATA" in os.environ:
        installed = Path(os.environ["LOCALAPPDATA"]) / "CreepyCrawlers/bolt-venv/Scripts/python.exe"
        if installed.exists():
            python = installed
    hardware = [python, here / "hardware.py"]
    if args.scan:
        subprocess.run([*hardware, "scan"], check=True)
        return
    if not args.address.strip():
        parser.error("Supply the address shown by --scan")
    folder = Path.home() / "BOLT-recordings" / datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    print("Recordings in", folder, flush=True)
    for label, seconds, prompt in [
        ("quiet", 10, "Keep the surface quiet throughout."),
        ("table", 30, "Wait for 'Quiet lead-in complete', then try quick and spaced pairs of taps."),
    ]:
        input(f"{prompt} Press Enter to connect for {seconds} seconds. ")
        recording = folder / f"{label}.jsonl"
        subprocess.run([*hardware, "listen", "--address", args.address, "--interval-ms", "20",
                        "--seconds", str(seconds), "--out", recording], check=True)
        subprocess.run([*ear, recording], check=True)


if __name__ == "__main__":
    main()
