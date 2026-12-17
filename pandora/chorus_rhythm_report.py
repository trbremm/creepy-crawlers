"""Print paired differences in pulse recovery after a change of rhythm."""
import json
import numpy as np
from pandora.chorus_rhythm import OUT, ARMS


def report(data):
    for period in ("8", "32"):
        for window in ("early", "late", "refit"):
            print(period, window, "fast, pulse16, pulse32, sign16%, sign32%, gain fast, gain pulse, drive")
            for arm in ARMS:
                rows = [d["rows"][period][arm][window] for d in data]
                arr = np.array([[r["fast"], r["pulse16"], r["pulse32"],
                                 *(100*np.array(r["correct"])/r["events"]), *r["gains"], r["drive_rms"]]
                                for r in rows])
                if arm == "live":
                    live = arr
                diff = live[:, 1]-arr[:, 1]
                print(arm, np.round(arr.mean(0), 5), "live wins", sum(diff > 0),
                      "mean gap", round(diff.mean(), 6), "max absolute", round(abs(diff).max(), 6))


if __name__ == "__main__":
    report(json.loads(OUT.read_bytes()))
