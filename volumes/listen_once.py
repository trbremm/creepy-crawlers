"""One receiver step. Reads a local checkpoint and rail values. No experiment imports."""
import json
from pathlib import Path
import sys
import numpy as np
from .dialogue import Listener


def step(path, readings):
    obj = Listener.load(path)
    if readings.shape != (1, 12, 3) or readings.dtype != np.bool_:
        raise ValueError("Expected three binary readings at each of twelve addresses")
    query = obj.hear(readings)[0]
    temp = path.with_suffix(".next.npz")
    obj.save(temp)
    temp.replace(path)
    if query.any():
        return dict(ask=np.flatnonzero(query).tolist())
    f = obj.answers()[0]
    return dict(answer=f.read().tolist(), emit=f.emit().astype(int).tolist())


if __name__ == "__main__":
    print(json.dumps(step(Path(sys.argv[1]), np.asarray(json.load(sys.stdin)))))

