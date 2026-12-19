"""Run python -B -m genome.check_wave447 at the repository root."""
from genome import check
from joint.board import compose
from joint.translate import card_from_genome
from volumes.lower import lower_twowant
from volumes.mixed_board import MixedRunner, compile_mixed


def probe(board):
    module = "fish/joint"
    root = board["modules"][board["entry"]]
    root["inputs"].update({f"probe_{k}": "dip64" for k in "svy"})
    root["nodes"]["probe"] = {"use": module, "inputs": {k: f"@probe_{k}" for k in "svy"}}
    root["outputs"]["check"] = {"type": "dip64", "source": "probe.bend"}
    runner = MixedRunner(compile_mixed(board))
    zero = {k: (0. if kind == "dip64" else [0., 0.]) for k, kind in root["inputs"].items()}
    return [runner.step(dict(zero, probe_s=s, probe_v=v, probe_y=y))["check"]
            for s, v, y in ((0, 1, .5), (0, 1, -.5), (1, 0, .5), (0, 1, 0))]


for amp in (.2, .4):
    card = check.cards()["fish"]
    card["numbers"]["wave_amp"] = amp
    result = check.grow(card)
    said = check.say_back(result)["numbers.wave_amp"]
    assert said == amp
    sheet = result["sheet"]
    plan = check.load(check.ROOT / "volumes/ladder/twowant2_two_cords.plan.json")
    board, gaps = lower_twowant(sheet, plan)
    pair, _ = card_from_genome([0] * 6)
    pair["numbers"]["wave_amp"] = amp
    print(amp, said, probe(board), probe(compose(pair)), gaps)
