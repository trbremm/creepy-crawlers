"""A bounded developmental card for Cajal's bench body."""
import json

from . import voice


def write(seed=11, rate=.09):
    if type(seed) is not int or not 1 <= seed < 2**31:
        raise ValueError("Invalid founder seed")
    if type(rate) is not float or not 0 <= rate <= .25:
        raise ValueError("Invalid learning rate")
    return dict(format="cajal-v1", seed=seed, rate=rate, lattice=voice.write("spark"),
                receptor_gain=50, field_gain=32, output_gain=18, motor_depth=4,
                clock=6, output_ticks=3, drive=.55, initial=.04)


def adaptive(seed=11, rate=.09):
    return dict(write(seed, rate), format="cajal-v2", retention=.9,
                probe_rate=1.1, reward_baseline=.55, probe_limit=2.5)


def investigator(seed=11):
    return dict(write(seed), format="cajal-v3", clock=5, receptor_gain=240,
                output_gain=14, probe_rate=.13, report_rate=.22, slots=2)


def branching(seed=11):
    return dict(write(seed), format="cajal-v4", clock=5, width=.33,
                probe_rate=.18, verdict_rate=.16, exploration=.32,
                initial_probe=.82, initial_report=.50)


def paired(seed=11):
    # Tonic bias and both polarities let the tissue respond to joint inputs.
    return dict(adaptive(seed), format="cajal-v5", drive=16, receptor_gain=24)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def grow(card):
    if card.get("format") == "cajal-v4":
        gene = branching(card["seed"])
        if canonical(gene) != canonical(card):
            raise ValueError("Invalid branching genome")
        mesh = voice.grow(gene["lattice"])["voice"]
        # Four tactile positions. Receptor zero is rest, then increasing amplitudes.
        receptors = [0, 4, 20, 24]
        from itertools import product
        return dict(gene=gene, tissue=mesh, receptors=receptors,
                    sites=[i+100 for i in receptors], motors=list(range(0, 24, 2)),
                    centres=list(map(list, product(range(3), range(3), range(3), range(5)))))
    if card.get("format") == "cajal-v3":
        gene = investigator(card["seed"])
        if canonical(gene) != canonical(card):
            raise ValueError("Invalid investigator")
        mesh = voice.grow(gene["lattice"])["voice"]
        # A tonic receptor and two rows of three tap receptors.
        receptors = [2, 5, 7, 9, 15, 17, 19]
        return dict(gene=gene, tissue=mesh, receptors=receptors,
                    sites=[i+100 for i in receptors], motors=[0, 4, 20, 24])
    if card.get("format") == "cajal-v5":
        gene = paired(card["seed"])
        if canonical(gene) != canonical(card):
            raise ValueError("Invalid paired genome")
        board = grow(adaptive(card["seed"]))
        board["gene"] = gene
        for i, contact in enumerate(board["contacts"]):
            contact["mix"] = [[1,1],[1,-1],[-1,1],[-1,-1],[0,0]][i//2]
        return board
    writer = adaptive if card.get("format") == "cajal-v2" else write
    gene = writer(card["seed"], card["rate"])
    if canonical(gene) != canonical(card):
        raise ValueError("Unrecognised Cajal genome")
    lattice = voice.grow(gene["lattice"])["voice"]
    nx, ny, nz = lattice["shape"]
    # One opposed pair per row. The same geometry serves probe and report.
    contacts = []
    for y in range(ny):
        for x, normal in ((0, -1), (nx - 1, 1)):
            i = nx*y + x
            contacts.append(dict(ear=i, site=i+nx*ny*gene["motor_depth"],
                                 exit=i+nx*ny*(nz-1), normal=normal))
    return dict(gene=gene, tissue=lattice, contacts=contacts)


def say_back(board):
    gene = board["gene"]
    if canonical(grow(gene)) != canonical(board):
        raise ValueError("Cajal development drift")
    return gene
