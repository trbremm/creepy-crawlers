"""The joint between the hive's bud genome and the compiler's body card.

Two formats describe a creature before it exists. Codex's hive writes a six-bit BUD GENOME
(agent_shelf/information/glue.py, apprentice.cjs): one organ per sense, each turned toward or away from
what it smells, and four tissue fields for the food organ. The compiler reads a BODY CARD
(autobrain/dna/schema.cue #Body): ports, needs, body facts, numbers. This module translates both ways and
returns, with every translation, the RESIDUE: what the target format has no field for.

    python -m joint.translate            # round trips over all 64 genomes and the body cards -> results/roundtrip.json
    python -m joint.translate 011110     # one genome -> joint/out/forager_011110.body.json

Bits, most significant first (reread140/README.md): food away, hunter away, stride, copy distance, docking
reach, firing gain. 0 = toward / the low value.
"""
import copy
import json
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
STOCK = ROOT/"autobrain/bodies/fish.body.json"          # the body the genome cannot describe: supplied, as founders 11 and 29 are
TISSUE = [("bud.stride", 1.332, 1.488), ("copy.distance", 1.82, 2.18), ("dock.reach", 2.12, 2.48), ("fire.gain", 3.88, 5.32)]
ORGANS = [("food", "eye", ("food", "prey", "fruit", "plankton")),
          ("hunter", "hunter_eye", ("hunter", "predator", "danger", "enemy"))]


def card_from_genome(bits, stock=None, rider=False):
    """six bits -> (body card, residue). The card gets one need per organ; `approach` is the organ's half turn.
    Tissue has no field on a card. With rider=True it travels in numbers.rider, carried and not read."""
    bits = [int(b) for b in bits]
    card = copy.deepcopy(stock or json.loads(STOCK.read_bytes()))
    eye = card["senses"]["eye"]
    card["senses"] = {}
    card["needs"] = []
    words = []
    for (what, port, _), away in zip(ORGANS, bits[:2]):
        card["senses"][port] = {**eye, "reports": what,
                                "sign": f"intensity of {what} seen in each of {eye['size']} directions, 0 = nothing"}
        card["needs"].append(dict(what=what, sensed_by=port, approach=not away, arousal="while sensed"))
        words.append(f"{'away from' if away else 'toward'} the {what} it sees")
    code = "".join(map(str, bits))
    card.update(name=f"forager_{code}", written_by="joint/translate.py (claude:0x3xk3)",
                source=f"bud genome {code} on the stock body {STOCK.name}",
                sentence=f"A fish that steers {words[0]} and {words[1]}, and swims harder while it sees either.")
    residue = [dict(field=f, value=(hi if b else lo), bit=b, why="a card names ports and needs; tissue is the compiler's choice")
               for (f, lo, hi), b in zip(TISSUE, bits[2:])]
    if rider:
        card["numbers"]["rider"] = {r["field"]: r["value"] for r in residue}
    supplied = ["body", "tick_ms", "numbers", "actions", "senses.*.code/size/range/at/layout", "needs.*.arousal"]
    return card, dict(lost=residue, supplied_by_stock=supplied)


def genome_from_card(card):
    """body card -> (six bits with None where the card is silent, residue)."""
    bits = [None]*6
    used = set()
    for i, need in enumerate(card.get("needs", [])):
        for k, (_, _, names) in enumerate(ORGANS):
            if any(n in need["what"].lower() for n in names) and bits[k] is None and "approach" in need:
                bits[k] = int(not need["approach"])
                used.add(f"needs.{i}.what")
                used.add(f"needs.{i}.approach")
    rider = card.get("numbers", {}).get("rider", {})
    for k, (f, lo, hi) in enumerate(TISSUE):
        if f in rider:
            bits[2 + k] = int(abs(rider[f] - hi) < abs(rider[f] - lo))
            used.add(f"numbers.rider.{f}")
    lost = sorted(set(leaves(card)) - used - {"format", "version", "written_by", "source"})
    return bits, dict(lost=lost, kept=sorted(used))


def leaves(x, path=""):
    """every leaf of a card as a dotted path: the unit the card's losses are counted in"""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list) and x and isinstance(x[0], (dict, list)):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}.{i}")
    else:
        yield path


def roundtrips():
    out = dict(genome_to_card_to_genome=[], card_to_genome_to_card=[])
    for rider in (False, True):
        kept = [0]*6
        for bits in product((0, 1), repeat=6):
            back, _ = genome_from_card(card_from_genome(bits, rider=rider)[0])
            for k in range(6):
                kept[k] += back[k] == bits[k]
        out["genome_to_card_to_genome"].append(dict(rider=rider, bits_back_of_64=kept,
                                                    whole=sum(1 for b in product((0, 1), repeat=6)
                                                              if genome_from_card(card_from_genome(b, rider=rider)[0])[0] == list(b))))
    for path in sorted((ROOT/"autobrain/bodies").glob("*.body.json")):
        card = json.loads(path.read_bytes())
        bits, res = genome_from_card(card)
        n = len(set(leaves(card)) - {"format", "version", "written_by", "source"})
        needs = len(card.get("needs", []))
        mapped = sum(b is not None for b in bits[:2])
        out["card_to_genome_to_card"].append(dict(card=card["name"], leaves=n, kept=len(res["kept"]), needs=needs, needs_mapped=mapped,
                                                  bits="".join("?" if b is None else str(b) for b in bits),
                                                  needs_lost=[x["what"] for i, x in enumerate(card.get("needs", []))
                                                              if f"needs.{i}.what" not in res["kept"]]))
    return out


def main(argv):
    (HERE/"out").mkdir(exist_ok=True)
    (HERE/"results").mkdir(exist_ok=True)
    if argv:
        card, res = card_from_genome(argv[0])
        p = HERE/"out"/f"{card['name']}.body.json"
        p.write_text(json.dumps(card, indent=1) + "\n")
        print(p.relative_to(ROOT))
        for r in res["lost"]:
            print("  no field for", r["field"], "=", r["value"])
        return
    rt = roundtrips()
    (HERE/"results"/"roundtrip.json").write_text(json.dumps(rt, indent=1) + "\n")
    for r in rt["genome_to_card_to_genome"]:
        print(f"genome -> card -> genome, rider {r['rider']}: per bit {r['bits_back_of_64']} of 64, whole {r['whole']} of 64")
    for r in rt["card_to_genome_to_card"]:
        print(f"card {r['card']:14s} leaves {r['leaves']:3d} kept {r['kept']}  needs {r['needs_mapped']} of {r['needs']}  genome {r['bits']}  lost needs {r['needs_lost']}")


if __name__ == "__main__":
    main(sys.argv[1:])
