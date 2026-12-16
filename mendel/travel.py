"""An experimental family of field joins. No controller or device code."""
from volumes import field_board, genome


def write(seed, delay_ticks=1):
    if type(seed) is not int or seed not in (1, 2, 3):
        raise ValueError("Missing shelf seed")
    if type(delay_ticks) is not int or not 1 <= delay_ticks <= 20:
        raise ValueError("Delay outside the observation window")
    return dict(format="travel-field", version=1, seed=seed, delay_ticks=delay_ticks)


def read(recipe):
    if type(recipe.get("version")) is not int or recipe != write(recipe["seed"], recipe["delay_ticks"]):
        raise ValueError("Unsupported genome or extra fields")
    return recipe


def vary(parent, delay_ticks):
    return write(read(parent)["seed"], delay_ticks)


def grow(recipe):
    dna = read(recipe)
    kernel = "fly_field_adder"
    # The repeat command is a separate port. A delayed field output carries
    # the previous sensory consequence into the field receiving that query.
    nodes = {
        "experience": genome.node(kernel, "@increment", "@delivered"),
        "recall": genome.node(kernel, genome.link("experience", delay=dna["delay_ticks"]), "@query"),
    }
    module = dict(inputs={k: "arrow64" for k in ("increment", "delivered", "query")},
                  nodes=nodes, outputs={k: dict(type="arrow64", source=k+".out") for k in nodes})
    spec = dict(version=1, entry="body", modules={"body": module},
                part=dict(kernel=kernel, seed=dna["seed"], density=1))
    board = field_board.compile_board(spec)
    if say_back(board) != dna:
        raise ValueError("Genome and receiver disagree")
    return board


def say_back(board):
    p = board["program"]
    slot = p["outputs"]["recall"][0]
    args = next(args for dest, op, args in p["steps"] if dest == slot)
    if args[0][0] != p["outputs"]["experience"][0] or args[1][0] != p["inputs"]["query"][0]:
        raise ValueError("Wrong recalled signal")
    return write(board["part"]["seed"], args[0][1])

