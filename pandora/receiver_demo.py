"""One balanced block of real donor states and a live second volume for the lab."""
from pathlib import Path
import json
import numpy as np
from .receiver_cases import develop, examples, EXAM
from volumes.receiver import Receiver


def export():
    root = Path(__file__).resolve().parents[1]
    cp = json.loads((root/"volumes/results/receiver_01/reader-1.json").read_bytes())
    source,board = develop(cp["recipe"])
    data = examples(source,8241,1,EXAM)
    model = Receiver(board,cp["recipe"])
    x,q = data["shape"],data["probe"]
    params = {name:getattr(model,name).tolist() for name in ("W","base","mix","query","length","J")}
    obj = dict(**params,head=cp["learned"],x=x.tolist(),q=q.tolist(),y=data["target"].tolist(),
               alpha=model.alpha,dt=model.dt,plastic=model.yield_fraction,
               check=model.respond(x,q,cp["learned"]).tolist())
    (root/"docs/energy/receiver-data.js").write_text(
        "window.RECEIVER="+json.dumps(obj,allow_nan=False)+";\n",encoding="utf8")


if __name__=="__main__":
    export()
