"""Readout controls on the original development worlds."""
import json
from .belief import HERE, metrics
from .tracking import worlds


def sweep():
    data = worlds()
    models = json.loads((HERE / "beliefs.json").read_text())
    out = {}
    for key, model in models.items():
        out[key] = {}
        for level in (.5,.7,.8,.85,.9,.95,.97,"static"):
            m = model if level != "static" else dict(model, hazard=0.)
            result = metrics(m, data, .9 if level == "static" else level)
            out[key][level] = {k:result[k] for k in ("median","old8","keep32","switch32","cut10","missed")}
    return out


if __name__ == "__main__":
    print(json.dumps(sweep(), indent=2))
