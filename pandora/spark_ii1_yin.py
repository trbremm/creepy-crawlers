"""Run Yin's staged seed only in a simulated body, without Bluetooth."""
from .spark_ii1_live import HOME, initial
from .spark_ii1 import run, load


def compare():
    path = HOME/"seed.json"
    if (HOME/"yin-live.json").exists():
        raise ValueError("This test uses the pre-hardware seed")
    original = path.read_bytes()
    board, state, _ = initial(load(path)["body"])
    for seed in (3437, 3442):
        for mode in ("sparkII", "full"):
            row = run(board, seed=seed, mode=mode, open=False, initial=state)
            if "state" in row:
                checkpoint = row.pop("state")
                if run(board,state=checkpoint) != run(board,state=checkpoint):
                    raise ValueError("Private restart failed")
            print(seed, mode, row["escaped"], row["stalls"], row["places"], round(row["drift"], 5))
    if path.read_bytes() != original:
        raise ValueError("Private seed changed")


if __name__ == "__main__":
    compare()
