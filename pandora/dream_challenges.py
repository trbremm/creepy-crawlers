"""Compare fourth practice rooms on one common Yang starting state and future."""
import json
from .dream_dna import board_for, generate, recipe, exposed, select, tissue
from .dream_genome import CHALLENGES, express
from .hive_school import call, plan, worker_command


def compare(seed=6141):
    boards = board_for("yang")
    cmd = worker_command(boards, "dna")

    def practice(dna):
        return call(cmd, dict(boards=boards, seed=seed, dna=dna, priors=[None]))

    full, nursery = practice(recipe(7)), practice(recipe(0))
    question = plan([nursery["row"], full["row"]])
    variation = generate(full["row"], question["next"], None)
    arms = {"full":full, "nursery":nursery, "hive":practice(variation)}
    for cue in ("forecast", *CHALLENGES):
        arms[cue] = practice(express(dict(gene=dict(cue=cue)), variation))

    def test(delta, offset):
        results = call(cmd, dict(boards=boards, seed=seed+delta, dna=recipe(7, offset),
                               priors=[tissue(a["state"]) for a in arms.values()], exam=True))
        assert len({r["packets"] for r in results}) == 1
        return results

    a = test(101, (.027, -.019))
    b = test(157, (-.016, -.026))
    rows = [v["row"] for v in arms.values()]
    names = list(arms)
    winners = {}
    for i in range(3, len(arms)):
        # No joint search across the new arms. One extra slot per comparison.
        indices = [0, 1, 2, i]
        win = select(*[[items[j] for j in indices] for items in (rows, a, b)])
        winners[names[i]] = names[indices[win]]
    fresh = test(307, (.038, .022))
    assert len({a[0]["packets"], b[0]["packets"], fresh[0]["packets"]}) == 3
    return {name:dict(exposure=rows[i].get("exposure"), exposed=exposed(rows[i]),
                      commands=rows[i]["commands"], screens=[a[i]["rms"], b[i]["rms"]],
                      fresh=fresh[i]["rms"], selected=winners.get(name))
            for i, name in enumerate(names)}


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
