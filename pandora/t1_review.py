"""Ask the hive to inspect a failed transfer from observation to action."""

import json
from pathlib import Path

from . import hive, needs, t1


def inspect(folder, result, digest):
    if not result["reader_passed"] or result["changed"]["held"]:
        return
    cases = []
    for key, choice in (
        ("recorded", result["proposal"]),
        ("held", result["controls"]["held"]),
    ):
        cases.append(
            dict(
                finish=key,
                reader=result["matched"][key],
                motor_units=choice["units"],
                duration_ms=choice["duration_ms"],
            )
        )
    prompt = json.dumps(dict(intention=t1.INTENT, cases=cases))
    role = (
        "Only the finish changed in this replay comparison. Compare the reader bits and "
        "the two requested actions. Ask one question about a possible missing capability. "
        "No motor recommendations. No new physical trial took place."
    )
    question = hive.consult(role, prompt, 72)
    report = dict(
        role=role, prompt=prompt, question=question, digest=digest, model=hive.MODEL
    )
    units, ms = t1.action(result["proposal"])
    evidence = f"Reader changed from off to on. Both outcomes selected {units} units for {ms} ms."
    with needs.database() as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT id,data FROM events WHERE kind='T1 proposal' ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        if not row or json.loads(row["data"])["digest"] != digest:
            raise ValueError("T1 review superseded")
        needs.event(
            db, row["id"], "T1 outcome comparison", report, "T1-comparison-" + digest
        )
        db.execute(
            """UPDATE needs SET question=?,need=?,test=?,evidence=?
                      WHERE id=? AND state='seeking help' AND evidence=?""",
            (
                question,
                "Use the observed outcome when choosing an experiment.",
                "Hold the initial path fixed and compare two different finishes.",
                evidence,
                row["id"],
                digest,
            ),
        )
    hive.save(Path(folder), "comparison", report)
    print(question)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    receipt = t1.verify(folder)
    inspect(
        folder, json.loads((folder / "evidence.json").read_bytes()), receipt["digest"]
    )
