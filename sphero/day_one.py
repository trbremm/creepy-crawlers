"""Day one with a real ball: let it measure its own body, in a safe order.

    python sphero/day_one.py --demo                 rehearse on a hidden fake ball (no Bluetooth)
    python sphero/day_one.py --scan                 list nearby robots
    python sphero/day_one.py --address ADDR --name bolt

The guided run asks before every step and saves everything in a new folder
under ~/BOLT-recordings. It listens first, then makes six short pushes (8 to 30
motor units, 0.8 s, the host's own caps), fits a body card with
sphero/bodycard.py, and can end with one roll to a mark. See sphero/DAY_ONE.md.
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LADDER = [(8, 0), (12, 0), (16, 0), (20, 0), (30, 0), (30, 90)]   # as sphero/fake_day.mjs
PUSH_SECONDS = 0.8


def hardware_python():
    if sys.prefix == sys.base_prefix and "LOCALAPPDATA" in os.environ:
        installed = Path(os.environ["LOCALAPPDATA"]) / "CreepyCrawlers/bolt-venv/Scripts/python.exe"
        if installed.exists():
            return installed
    return Path(sys.executable)


class Real:
    """Every act goes through sphero/hardware.py, with its arming, caps and time limits."""

    def __init__(self, address):
        self.base = [str(hardware_python()), str(HERE / "hardware.py")]
        self.address = address

    def run(self, mode, out, *extra, env=None):
        command = [*self.base, mode, "--address", self.address, "--out", str(out), *map(str, extra)]
        subprocess.run(command, check=True, env=env)
        return {}

    def listen(self, out, seconds, knocks=False):
        return self.run("listen", out, "--interval-ms", 20, "--seconds", seconds)

    def observe(self, out):
        return self.run("observe", out, "--seconds", 3)

    def push(self, out, units, bearing):
        return self.run("pulse", out, "--arm", "--units", units, "--bearing", bearing,
                        "--pulse-seconds", PUSH_SECONDS, "--seconds", 3)

    def roll(self, out, card, mark, rule):
        env = dict(os.environ, BODY_CARD=str(card), MARK_M=str(mark), RULE=rule)
        return self.run("controller", out, "--arm", "--gain", 200, "--seconds", 5,
                        str(HERE / "roll-to-mark.mjs"), env=env)


class Fake:
    """The same steps on a hidden fake body (sphero/fake_day.mjs). It also plays the tape measure."""

    def __init__(self, seed):
        self.seed = seed

    def run(self, kind, out, *extra):
        reply = subprocess.run(["node", str(HERE / "fake_day.mjs"), kind, "--seed", str(self.seed), "--out", str(out),
                                *map(str, extra)], check=True, capture_output=True, text=True).stdout
        return json.loads(reply)

    def listen(self, out, seconds, knocks=False):
        return self.run("taps" if knocks else "quiet", out)

    def observe(self, out):
        return self.run("observe", out)

    def push(self, out, units, bearing):
        return self.run("push", out, "--units", units, "--bearing", bearing)

    def roll(self, out, card, mark, rule):
        return self.run("roll", out, "--card", card, "--mark", mark, "--rule", rule)


def ask(prompt, demo, default=""):
    if demo:
        print(prompt, "[demo]")
        return default
    return input(prompt + " ").strip()


def number(text):
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return None


def guided(ball, folder, demo, mark, rule):
    notes = dict(started=datetime.now().isoformat(timespec="seconds"), demo=demo, steps=[], pushes=[])
    save = lambda: (folder / "notes.json").write_text(json.dumps(notes, indent=1), encoding="utf-8")

    def step(name, prompt, act):
        answer = ask(f"\n[{name}] {prompt}\n  Enter to go, s to skip, q to stop here.", demo)
        if answer.lower().startswith("q"):
            raise KeyboardInterrupt
        if answer.lower().startswith("s"):
            notes["steps"].append(dict(step=name, result="skipped"))
            return None
        try:
            result = act()
            notes["steps"].append(dict(step=name, result="ok"))
            return result if result is not None else {}
        except subprocess.CalledProcessError as error:
            print(f"  This step failed (exit {error.returncode}). The run goes on; the failure is in notes.json.")
            notes["steps"].append(dict(step=name, result=f"failed, exit {error.returncode}"))
            return None
        finally:
            save()

    print(f"Recordings in {folder}")
    print("Before you start: ball charged and awake, Sphero Edu closed, a level floor with 60 cm clear ahead\n"
          "and to the left, a start mark, a tape measure. Aim the ball: its tail light toward you.")
    quiet, taps = folder / "quiet.jsonl", folder / "taps.jsonl"
    step("1 quiet", "Ball still on the floor. Do not touch anything for 10 s.", lambda: ball.listen(quiet, 10))
    step("2 knocks", "After 'Quiet lead-in complete' wait 2 s, then knock the floor firmly 5 times,\n"
         "  about 1.5 s apart, 20 cm from the ball.", lambda: ball.listen(taps, 12, knocks=True))
    step("3 stream", "Ball still. This opens the stream the loop will use (position, speed, accelerometer).",
         lambda: ball.observe(folder / "still.jsonl"))
    files, tape = [], []
    for i, (units, bearing) in enumerate(LADDER, 1):
        where = "straight ahead" if not bearing else "to the LEFT"
        out = folder / f"push-{i}-{units}u-{bearing}deg.jsonl"
        result = step(f"4.{i} push", f"Ball on the start mark, aimed. It will push {where} at {units} units for {PUSH_SECONDS} s.",
                      lambda: ball.push(out, units, bearing))
        if result is None or not out.exists():
            continue
        shown = result.get("tape_cm")
        answer = ask("  How far did it roll, in cm by the tape (0 if it did not move, Enter if not measured)?", demo,
                     "" if shown is None else str(shown))
        files.append(out)
        tape.append(number(answer))
        entry = dict(file=out.name, units=units, bearing=bearing, tape_cm=tape[-1])
        if bearing:
            entry["went_left"] = ask("  Did it go to YOUR left, seen from behind the ball (y/n)?", demo, "y")
        notes["pushes"].append(entry)
        save()
    if not files:
        print("No push was recorded, so there is no card. The listening recordings are saved.")
        return 1
    card = folder / "card.json"
    command = [sys.executable, str(HERE / "bodycard.py"), "fit", *map(str, files), "--out", str(card)]
    if quiet.exists():
        command += ["--quiet", str(quiet)]
    if taps.exists():
        command += ["--taps", str(taps)]
    if all(t is not None for t in tape):
        command += ["--tape-cm", *map(str, tape)]
    print()
    fitted = subprocess.run(command)
    if fitted.returncode or not card.exists():
        print("No card could be fitted. Send the folder as it is.")
        return 1
    print(f"\nCard saved: {card}")
    result = step("5 roll", f"Put a mark {mark * 100:.0f} cm ahead of the start mark, ball on the start mark, aimed.\n"
                  f"  It will roll to the mark and stop, using its card (rule '{rule}').",
                  lambda: ball.roll(folder / f"roll-{rule}.jsonl", card, mark, rule))
    if result is not None:
        shown = result.get("tape_cm")
        answer = ask("  Where did it stop, in cm from the start mark?", demo, "" if shown is None else str(shown))
        stopped = number(answer)
        notes["roll"] = dict(rule=rule, mark_cm=mark * 100, stopped_cm=stopped)
        if stopped is not None:
            print(f"  Miss: {stopped - mark * 100:+.1f} cm (in the twin, card plus tape stayed within 2 cm).")
        save()
    print(f"\nDone. Everything is in {folder}. That folder is the first real evidence: keep it whole.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="Rehearse on a hidden fake ball")
    mode.add_argument("--scan", action="store_true", help="List nearby supported robots")
    mode.add_argument("--address", help="Run the guided day on the robot at this address")
    parser.add_argument("--name", default="ball", help="Label for the folder (bolt, sprk)")
    parser.add_argument("--seed", type=int, default=7, help="Which fake body the demo hides")
    parser.add_argument("--mark-cm", type=float, default=30.0, help="Distance of the final roll (10 to 40)")
    parser.add_argument("--rule", choices=["coast", "feedback"], default="coast")
    parser.add_argument("--folder", type=Path, help="Parent folder for the recordings")
    args = parser.parse_args()
    if not 10 <= args.mark_cm <= 40:
        parser.error("--mark-cm between 10 and 40")
    if args.scan:
        return subprocess.run([str(hardware_python()), str(HERE / "hardware.py"), "scan"]).returncode
    parent = args.folder or Path.home() / "BOLT-recordings"
    folder = parent / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + ("demo" if args.demo else args.name))
    folder.mkdir(parents=True)
    ball = Fake(args.seed) if args.demo else Real(args.address.strip())
    try:
        return guided(ball, folder, args.demo, args.mark_cm / 100, args.rule)
    except KeyboardInterrupt:
        print(f"\nStopped. What was recorded is in {folder}.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
