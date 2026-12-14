"""Offline one-tick control. No physical device or file output."""
import json
from pathlib import Path
import sys

from volumes import artifacts, relations, robot


def compare():
    source = Path(__file__).resolve().parents[1] / "volumes/robots/frankenbolt.json"
    results = []
    for arm in ("listed", "built", "connected"):
        dna = artifacts.read(source)
        if arm != "listed":
            dna["genes"].append(dict(id="seam", part="relation", inputs={"bit":"heading.reverse"},
                                     params={"tree":["X", "I"]}))
        if arm == "connected":
            dna["genes"][3]["inputs"]["reverse"] = "seam.answer"
        expected = "-18/25" if arm == "connected" else "18/25"
        dna["cases"][0].update(ticks=1, inputs={"x_m":{"default":1},"park":{"default":False}},
                               checks=[dict(tick=0, port="drive_mps", equals=expected)])
        calls = []

        def observe(frame, event, arg):
            if event == "call" and frame.f_code is relations.relation.__code__:
                calls.append(event)

        old = sys.getprofile()
        try:
            sys.setprofile(observe)
            payload = robot.compile_robot(dna)["payload"]
        finally:
            sys.setprofile(old)
        value = next(artifacts.stream(payload, [{"x_m":1, "park":False}]))["drive_mps"]
        results.append(dict(arm=arm, builder_calls=len(calls), drive_mps=value))
    return results


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
