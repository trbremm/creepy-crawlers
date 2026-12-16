"""Yang's host. Read live motion and checkpoint the volume after a complete observation."""
from contextlib import contextmanager
import json
import math
from pathlib import Path
import tempfile

from .yang_versions import compatible
from mendel.partners import yang
from .roam import ROOT, digest, signature, reconnect, load
from .seam_births import core_command

BODY = "SK-D4ED"
HOME = ROOT / ".yang"
CUT = dict(eye=True)  # The inherited numeric slot is disconnected, never measured.


def packet(row):
    s, raw = row["sample"], row["raw"]
    command = s["command"]
    ports = dict(position=s["position"], velocity=s["velocity"], speed=[math.hypot(*s["velocity"])],
                 accelerometer=[raw["accelerometer"][k] for k in "xyz"],
                 attitude=[raw["attitude"][k] for k in ("pitch", "roll", "yaw")],
                 applied_roll=[command["speed"]*f(command["heading"]) for f in (math.cos, math.sin)])
    if row["frame"]:
        ports["acceleration"] = s["acceleration"]
    return dict(t=s["t"], velocity=s["velocity"], ports=ports, light=0)


def summary(intent):
    a = intent["aster"]
    return dict(activity=intent["activity"], speed=intent["speed"], heading=intent["heading"],
                near=intent["near"], writes=a["writes"], error=a["error"], baseline=a["baseline"])


def identity(board):
    return digest([signature(board), core_command("yang")[-1], Path(__file__).read_text(encoding="utf-8-sig"),
                   *[(ROOT/"volumes"/(name+".mjs")).read_text(encoding="utf-8-sig")
                     for name in ("seams","resistance","critical_stream","effort","hypercloud","yang")]])


@contextmanager
def session(address, home=HOME, *, link=None):
    from sphero.roam import brain
    board = yang()
    version = identity(board)
    home.mkdir(exist_ok=True, parents=True)
    path = home / "memory.json"
    previous = load(path) if path.exists() else None
    state = None
    if previous is not None:
        checksum = previous.pop("checksum")
        if (digest(previous) != checksum or previous["body"] != address or
                previous["version"] != version and not compatible(previous["version"], version)):
            raise ValueError("Incompatible Yang memory")
        state = reconnect(previous["state"])
    with brain(core="yang") as call:
        call(dict(board=board, saved=state), 10)
        def sense(row):
            nonlocal state
            sample = packet(row)
            if link is not None:
                link.inputs("yang", sample)
            result = call(dict(samples=[sample], cut=CUT))
            state = result["state"]
            intent = result["rows"][0]
            if link is not None:
                row["perceived"] = sample
                row["link"] = link.outputs("yang", intent)
            return summary(intent)
        yield sense
    if state is None or state["time"] is None:
        raise ValueError("No motion samples")
    doc = dict(body=address, version=version, state=state,
               parent=checksum if previous else None)
    with tempfile.NamedTemporaryFile(mode="w", dir=home, delete=False) as out:
        json.dump(dict(doc, checksum=digest(doc)), out, allow_nan=False)
    if previous:
        (home/"previous.json").write_bytes(path.read_bytes())
    Path(out.name).replace(path)
