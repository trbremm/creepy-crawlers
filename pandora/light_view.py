"""Persist the evidence and public subset of an offline light experiment."""

import json
from pathlib import Path
from . import needs


def publish(out, receipt):
    folder = Path(out)

    def read(key):
        return json.loads((folder / (key + ".json")).read_bytes())

    context = read("request")
    result = read("evidence")
    compiled = read("compiled")
    # Keep private owner text, model transcripts and device identifiers local.
    page = dict(
        programs=compiled["programs"],
        table=compiled["motor"]["table"],
        trials=[],
        physical=[],
        qualified=result["qualified"],
    )
    for row in read("observations"):
        page["physical"].append(
            dict(
                id=row["id"],
                mode=row["mode"],
                frames=[
                    dict(
                        t=f["t"],
                        light=f["light"],
                        mm=f["radius_mm"],
                        pitch=f["attitude"]["pitch"],
                        motor=f["motor"],
                    )
                    for f in row["frames"]
                ],
            )
        )
    for e in result["runs"]:
        data = read("run-" + str(e["seed"]))
        for room in data["runs"]:
            exam = room["exam"].copy()
            del exam["data"]
            page["trials"].append(
                dict(
                    seed=e["seed"],
                    plan=e["plan"],
                    env=room["env"],
                    model=room["model"],
                    exam=exam,
                    changed=room["changed"],
                    journal=[
                        {
                            k: v
                            for k, v in j.items()
                            if k not in ("frames", "development")
                        }
                        for j in room["journal"]
                    ],
                )
            )
    obs = dict(
        goal=context["request"],
        operation=context["operation"],
        attempt="Offline lamp experiments",
        measurements=result,
        expected={"improvement": 0.25, "balanced": 0.8},
    )
    with needs.database() as db:
        key = needs.remember(db, obs, str(folder.resolve()))
        with db:
            needs.event(
                db,
                key,
                "T1 light",
                dict(
                    page=page,
                    reviews=[r["review"] for r in result["runs"]],
                    receipt=receipt,
                ),
            )
            if not result["qualified"]:
                db.execute(
                    "UPDATE needs SET state='seeking help',question=?,need=?,test=?,evidence=? WHERE id=?",
                    (
                        result["runs"][0]["review"],
                        "Distinguish movement from changes in illumination.",
                        "Test frozen predictions and attribution in fresh virtual trials.",
                        receipt["digest"],
                        key,
                    ),
                )
    print("Light notebook", key, flush=True)


def snapshot(private=False):
    with needs.database() as db:
        row = db.execute(
            "SELECT data FROM events WHERE kind='T1 light' ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        if not row:
            return None
        entry = json.loads(row[0])
        page = entry["page"]
        drive = db.execute(
            "SELECT data FROM events WHERE kind='exploration review' ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        if drive:
            from .first_want import gene, engine
            page["drive"] = dict(
                plan=json.loads(drive[0])["plan"],
                program=engine.Compiler(gene()).build(prune_dead=True),
            )
        if private:
            page["reviews"] = entry["reviews"]
        return page
