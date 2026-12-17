"""Audit the six-bit bud dialect at translation and at the joint board."""
from itertools import product

from joint.board import N, compose
from joint.translate import card_from_genome, genome_from_card


def read_board(board):
    """Follow each ring's wires to its signed steer, ignoring descriptions."""
    nodes = board["modules"][board["entry"]]["nodes"]
    ports = {"eye": "food", "hunter_eye": "hunter"}
    needs = []
    for k in range(2):
        wires = nodes[f"organ{k}"]["inputs"]
        port, = [p for p in ports if wires == {f"eye{i}": f"@{p}{i}" for i in range(N)}]
        seam = nodes[f"seam{k}"]
        source, gain = seam["inputs"]
        if seam["op"] != "scale_dip" or source != f"organ{k}.s":
            raise ValueError("unexpected steer wiring")
        needs.append(dict(what=ports.pop(port), approach={"1": True, "-1": False}[gain["value"]]))
    return genome_from_card(dict(needs=needs))[0]


def audit(words, grow, wants_in):
    fields = ("food.away", "hunter.away", "bud.stride", "copy.distance", "dock.reach", "fire.gain")
    if set(words) != set(fields):
        raise ValueError("expected six registered bud fields")
    for i, key in enumerate(fields):
        w = words[key]
        if (w["bit"], w["status"], w["type"]) != (i, "trial" if i < 2 else "margin", "int in 0..1"):
            raise ValueError(f"unexpected bud definition for {key}")
    boards = {}
    counts = dict(intent=0, plain_full=0, rider_full=0, board_intent=0,
                  straight_intent=0, general_turns=0, general_away=0)
    for bits in product((0, 1), repeat=6):
        expected = list(bits[:2]) + [None]*4
        plain, residue = card_from_genome(bits)
        carried, _ = card_from_genome(bits, rider=True)
        for card in (plain, carried):
            card.update(name="probe", sentence="probe", source="probe")
        values = {key: words[key]["levels"][bits[i]] for i, key in enumerate(fields) if i >= 2}
        if ({r["field"]: r["value"] for r in residue["lost"]} != values
                or carried["numbers"]["rider"] != values):
            raise ValueError(f"wrong tissue levels for {bits}")
        back = genome_from_card(plain)[0]
        counts["intent"] += back == expected
        counts["plain_full"] += back == list(bits)
        counts["rider_full"] += genome_from_card(carried)[0] == list(bits)
        # Reordering needs rules out decoding by organ index alone.
        carried["needs"].reverse()
        if genome_from_card(carried)[0] != list(bits) or read_board(compose(carried)) != expected:
            raise ValueError(f"lost port identity for {bits}")
        carried["needs"].reverse()
        board = compose(plain)
        counts["board_intent"] += read_board(board) == expected
        counts["straight_intent"] += read_board(compose(plain, seam=[1, 1])) == expected
        boards[bits] = board["modules"]
        if compose(carried)["modules"] != boards[bits]:
            raise ValueError(f"rider changed joint wiring for {bits}, review #444")
        # Observe the general designer separately. Missing turns are not signed turns.
        general = grow(plain)
        if general != grow(carried):
            raise ValueError(f"rider changed general growth for {bits}")
        turns = [w["does"] for w in wants_in(general["sheet"]["scope"])
                 if w["does"] in ("turn_toward", "turn_away")]
        counts["general_turns"] += len(turns)
        counts["general_away"] += turns.count("turn_away")
    counts["changed_of_32"] = {
        key: sum(board != boards[bits[:i] + (1,) + bits[i+1:]]
                 for bits, board in boards.items() if not bits[i])
        for i, key in enumerate(fields)}
    return counts
