"""Recover the exact positions omitted by the sparse eye and flight exports."""
from pathlib import Path
import json
import sys
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"vision"))
import eye


def read(name):
    s = (ROOT/f"docs/{name}/{name}_parts.js").read_text().split("=",1)[1]
    return json.JSONDecoder().raw_decode(s.strip())[0]["seeds"]


def places(p):
    return {k:p[k].tolist() for k in ("r","th","z")}


if __name__ == "__main__":
    fly, decide = read("fly"), read("decide")
    eyes = []
    for k in fly:
        p = eye.load("chi_mirpair_s"+k,int(k))
        for exports in (fly, decide):
            e = exports[k]["eye"]
            for key in ("bias","gin"):
                expected = p[key].flatten().repeat(e["n"]//16)
                torch.testing.assert_close(torch.tensor(e[key]),expected,atol=.00001,rtol=0)
        eyes.append(dict(**places(p),bias=fly[k]["eye"]["bias"][:16]))
    p = torch.load(ROOT/"library/parts/sum_avg_s1.pt",weights_only=True,map_location="cpu")
    a = fly["1"]["adder"]["1"]
    torch.testing.assert_close(torch.tensor(a["base"][16:32]),p["base"],atol=.00001,rtol=0)
    data = dict(eyes=eyes, sum=places(p))
    (ROOT/"docs/style/hyper-places.js").write_text(
        "// python -m hyper_shelf.toy_places\nwindow.HyperPlaces = "+json.dumps(data)+";\n")
