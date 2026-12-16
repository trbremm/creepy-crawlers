"""One experimental volume. Geometry and receptor parameters are data only."""
import json
from pathlib import Path
from volumes import field_board, genome


def write(seed=1, **changes):
    bounds = {"contraction": (0., .18), "yield_strain": (0., .05), "plasticity": (0., 1.),
              "clearance": (1., 12.), "diffusion": (0., 6.)}
    p = dict(contraction=.12, yield_strain=.0002, plasticity=.7, clearance=5., diffusion=3.)
    if type(seed) is not int or seed not in (1,2,3) or changes.keys()-bounds.keys():
        raise ValueError("Invalid material recipe")
    p.update(changes)
    for k,(lo,hi) in bounds.items():
        if type(p[k]) not in (float,int) or not lo <= p[k] <= hi:
            raise ValueError(k)
    return dict(format="t1-material-v1", seed=seed, material=p)


def grow(dna):
    if dna != write(dna["seed"], **dna["material"]):
        raise ValueError("Unknown material fields")
    kernel = "fly_field_adder"
    module = dict(inputs=dict(travel="arrow64", probe="arrow64"),
                  nodes=dict(tissue=genome.node(kernel,"@travel","@probe")),
                  outputs=dict(response=dict(type="arrow64",source="tissue.out")))
    board = field_board.compile_board(dict(version=1,entry="body",modules=dict(body=module),
                                           part=dict(kernel=kernel,seed=dna["seed"],density=1)))
    data = json.loads((Path(__file__).resolve().parents[1]/"volumes/t1_geometry.json").read_bytes())
    if data["version"] != 1:
        raise ValueError("Geometry version")
    board["geometry"] = data["clouds"][str(dna["seed"])]
    board["material"] = dna["material"].copy()
    if say_back(board) != dna:
        raise ValueError("Material readback failed")
    return board


def say_back(board):
    p = board["program"]
    dest, op, args = p["steps"][0]
    if (len(p["steps"]) != 1 or op != "fly_field_adder" or dest != p["outputs"]["response"][0]
            or [(s,d) for s,d,_ in args] != [(p["inputs"][k][0],0) for k in ("travel","probe")]):
        raise ValueError("Expected one undelayed field")
    return write(board["part"]["seed"], **board["material"])
