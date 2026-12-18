"""Run the regular Yang sleep schedules against fixed future Dreamscape rooms."""
import json
import subprocess

from .dreamscape import ROOT, roster, worker_command
from .yang_dream import MODES


def compare(seed):
    boards = {"yang": roster()["yang"]}
    data = dict(boards=boards, seed=seed, modes=MODES)
    return json.loads(subprocess.check_output(
        worker_command(boards, "yang_fixed"), cwd=ROOT, timeout=600,
        input=json.dumps(data, allow_nan=False).encode()))


if __name__ == "__main__":
    print(json.dumps([row for seed in range(171220, 171223) for row in compare(seed)],
                     indent=2, allow_nan=False))
