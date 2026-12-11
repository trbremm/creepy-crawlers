"""Replay the two recorded incorrect outlet choices without a mouth backlog."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

import leaky_funnel_probe as funnel
from sphere_junction_probe import MODES, POLE


def examine(votes, start, mode):
    state = np.zeros(2)
    for age, lanes in enumerate(votes):
        majority = np.asarray(lanes) > 4
        if mode == "legacy_delay":
            active = majority & (age >= 2)
        else:
            state = funnel.lead_trace(state, majority & (age >= start), POLE)
            active = state > 0.8
        if active.any():
            return dict(age=age, outlet=int(active.argmax()))
    return None


def main(original_path):
    original = json.loads(original_path.read_text())
    contacts = []

    class Replay(funnel.Neck):
        def advance(self, tick, values):
            result = super().advance(tick, values)
            if self.held is not None or result is not None:
                item = self.held if result is None else result[0]
                age = tick - self.entry
                vote = (funnel.opposed_drive(self.relay[None], self.contacts)[0] > funnel.THRESHOLD).sum(axis=1)
                if age == 0:
                    self.vote_history = []
                self.vote_history.append(vote.tolist())
            if result is None or result[0] not in (19, 55):
                return result
            assert result[1] == 1
            relay = self.relay.copy()
            for next_age in range(age + 1, 48):
                drive = np.array([self.reference, values[item]])[:, None] * self.gain
                drive += self.noise[item, next_age]
                relay += funnel.FAST * (drive - relay)
                vote = (funnel.opposed_drive(relay[None], self.contacts)[0] > funnel.THRESHOLD).sum(axis=1)
                self.vote_history.append(vote.tolist())
            contacts.append(dict(id=item, entry=self.entry, released=tick, votes=self.vote_history.copy()))
            return result

    # Replay at the original rate and preserve the original contact noise.
    with patch.object(funnel, "Neck", Replay):
        funnel.flow(47, "nominal", "combined", ("dial",), pole=POLE)
    assert [row["id"] for row in contacts] == [19, 55]
    for row in contacts:
        row["shelf_replays"] = {}
        for seed, profile in original["profiles"].items():
            # Seed 47 and nominal load used port slot 10 in the full flow.
            starts = dict(ungated=0, legacy_delay=0, receiver=2, matched_delay=profile["matched_delay"],
                          sphere_early=profile["first"]["0"][10], sphere_write=profile["first"]["2"][10])
            row["shelf_replays"][seed] = {
                mode: examine(row["votes"], starts[mode] if starts[mode] is not None else 48, mode)
                for mode in MODES
            }
            assert row["shelf_replays"][seed]["ungated"] == {"age": 3, "outlet": 1}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"sphere_junction_replay_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(parent=original_path.name, contacts=contacts), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    for row in contacts:
        print(row["id"], row["shelf_replays"])
    print(path)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
