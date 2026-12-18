"""Offline selection. The sheet receives only the validated phenotype."""
import json
from pathlib import Path
import subprocess
from mendel.event_contact import grow, write

HERE = Path(__file__).resolve().parent


def diagnose(row):
    """External linear probe, fitted only on practice states at request time."""
    import numpy as np
    probes = row.pop("probes")
    for mode, data in probes.items():
        fit, test = data
        x = np.asarray([sample[0] for sample in fit])
        y = np.asarray([sample[1] for sample in fit]) * 2 - 1
        # The probe gets all four occupied sites, including the marker.
        # It never feeds an action back to the sheet.
        result = {}
        for depth in (2, 3, 8):
            w = np.linalg.lstsq(x[:, :4*depth], y, rcond=1e-10)[0]
            if mode == "selected" and depth == 3:
                row["genome"] = write(*row["best"]["pair"], motor=w.round(10).tolist())
            counts = dict(copy=[0]*7, count=[0]*7)
            for role, cue, states in test:
                score = np.asarray(states)[:, :4*depth] @ w
                labels = [cue]*8 if role == "copy" else [0]+[1]*7
                ok = score * (2*np.asarray(labels)-1) > 1e-8
                for i in range(7):
                    counts[role][i] += int(ok[0] and ok[i+1])
            result[str(depth)] = counts
        row["results"][mode]["probe"] = result


def run():
    genes = [write()] + [write(i, j) for i in range(4) for j in range(4)]
    boards = [grow(g) for g in genes]
    data = subprocess.check_output(["node", str(HERE/"school.mjs")],
                                   input=json.dumps(boards).encode())
    rows = json.loads(data)
    for row in rows:
        diagnose(row)
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
