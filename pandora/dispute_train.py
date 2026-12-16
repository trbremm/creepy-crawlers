"""Let unresolved disagreements determine what Frankenbolt dreams about."""
import json
from .dream_pruning import PATH, NEW, OUT, train
from mendel import disagreement

ROOT = OUT/"disputes"
FRESH = tuple((i,i%2) for i in range(1551,1559))
REPEAT = NEW[:4]


def recipe():
    return disagreement.write(json.loads((PATH/"fresh.json").read_bytes())["genome"])


if __name__=="__main__":
    folder = ROOT/"checkpoints"
    folder.mkdir(exist_ok=True,parents=True)
    train(folder,FRESH+REPEAT,recipe())
