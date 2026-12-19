"""Offline supplier check for #447. Run python -m genome.darwin447 on a clean tree."""
import json
import subprocess

from genome import check
from joint import board, translate


def main():
    cards = check.cards()
    tracked = set(p for p in subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "HEAD"],
        cwd=check.ROOT, text=True).splitlines() if p.endswith('.body.json'))
    registry = {f"autobrain/bodies/{name}.body.json" for name in cards}
    extra = "joint/out/forager_011110.body.json"
    assert tracked == registry | {extra}, tracked ^ (registry | {extra})
    for name, card in sorted(cards.items()):
        print(name, card["body"].get("locomotion"), card.get("numbers", {}).get("wave_amp"))
    stock = cards["fish"]
    assert stock["body"]["locomotion"] == "undulate" and "wave_amp" in stock["numbers"]
    assert cards["kraken"]["body"]["locomotion"].startswith("jet")
    candidates = [k for k, c in cards.items() if c["body"].get("locomotion") == "undulate"]
    assert candidates == ["fish"], candidates
    generated, _ = translate.card_from_genome("011110")
    saved = json.loads((check.ROOT / extra).read_bytes())
    assert generated == saved
    assert translate.STOCK == check.ROOT / "autobrain/bodies/fish.body.json"
    for key in ("body", "actions", "numbers"):
        assert generated[key] == stock[key], key
    assert board.FISH == check.ROOT / "volumes/held/fish_twowant2.json"
    assert board.FISH.is_file()
    print(saved["source"], board.FISH.name)


if __name__ == "__main__":
    main()
