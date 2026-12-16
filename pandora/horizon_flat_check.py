"""Post-selection diagnostic on the shuffled winner. No search."""
import sys
import torch
from concurrent.futures import ThreadPoolExecutor
from .horizon_audit import controls
from .horizon_lives import simulate
from .horizon_memory import FRESH, genes, write
from .horizon_transfer import OUT, read, save


def run(verify):
    torch.set_num_threads(1)
    board = genes.grow(read(OUT/"freeze.json")["flat"])
    lives = read(OUT/"fresh.json")["lives"]

    def check(seed):
        row = lives[str(seed)]
        data = row["episodes"]
        tests = controls(board,data,write(board,data))
        arm = row["arms"]["flat"]
        assert [x["normal"] for x in tests] == [arm["full"],*arm["singles"],arm["double"]]
        _, live = simulate(board,seed)
        return dict(controls=tests,live=live)

    with ThreadPoolExecutor(3) as workers:
        save("flat-check",dict(zip(map(str,FRESH),workers.map(check,FRESH))),verify)


if __name__ == "__main__":
    run("--verify" in sys.argv)
