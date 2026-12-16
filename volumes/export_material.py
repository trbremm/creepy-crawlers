"""Rebuild the companion geometry from the very same samples as fly/export_field.py."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from .field_board import load_export

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).with_name("t1_geometry.json")


def export():
    sys.path.insert(0, str(ROOT/"library"))
    import fieldpart as fp
    fields = load_export("fly_field.js", "FLY_FIELD")["seeds"]
    clouds = {}
    for seed in range(1,4):
        name = f"fsum_L1H3_s{seed}"
        geo = dict(checkpoint=hashlib.sha256((ROOT/"library/parts"/(name+".pt")).read_bytes()).hexdigest())
        cloud = fp.CloudStrip([None, fp.load(name), None], 1, np.random.default_rng(1000+seed),
                              sigma=.05, capture=geo)
        matrix = cloud.W.numpy()
        i,j = np.nonzero(np.abs(matrix)>1e-7)
        saved = fields[str(seed)]["1"]["W"]
        if (saved["i"] != i.tolist() or saved["j"] != j.tolist()
                or not np.allclose(matrix[i,j], saved["w"], atol=1e-6, rtol=0)):
            raise ValueError(f"Different field sample for seed {seed}")
        clouds[str(seed)] = geo
    return dict(version=1, clouds=clouds)


if __name__ == "__main__":
    OUT.write_text(json.dumps(export(), allow_nan=False, indent=1)+"\n", encoding="utf8")
