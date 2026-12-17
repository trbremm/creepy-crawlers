"""The local pair console exposes only staged, body-specific lineages."""
import os
from .workbench import ROOT

YIN = {
    "spark_ii1": ("Spark II.1", "Adaptive light and motion sensing. Experimental."),
    "spark_ii": ("Spark II", "Local exploration and resistance memory."),
    "spark_adaptive": ("Spark Adaptive", "Selective recall and adaptive effort."),
    "atlas": ("Atlas + Thump", "Motion prediction and tap sensing."),
    "spark": ("Spark", "Original exploration brain."),
}
YANG = {
    "atlas": ("Atlas + Thump", "Motion prediction and tap sensing."),
    "motion": ("Motion memory", "Earlier movement and voice memory."),
}


def catalogue(home=None):
    home = home or ROOT / ".yang"
    pair = home / "partner-thump-01"
    def staged(folder, names):
        return any((folder/name).is_file() for name in names)

    yin, yang = {}, {}
    for key, folder in (("spark_ii1", "spark-ii1-01"), ("spark_ii", "spark-ii-01"),
                        ("spark_adaptive", "spark-adaptive-01")):
        if staged(home/folder, ("yin-live.json", "seed.json")):
            yin[key] = YIN[key]
    if staged(pair, ("yin-live.json", "yin.json")):
        yin["atlas"] = YIN["atlas"]
    else:
        yin["spark"] = YIN["spark"]
    if staged(pair, ("yang-live.json", "yang.json")):
        yang["atlas"] = YANG["atlas"]
    if (home/"memory.json").is_file() or not yang:
        yang["motion"] = YANG["motion"]
    return dict(yin=yin, yang=yang)


def defaults(options):
    chosen = os.environ.get("PANDORA_YIN_CORE")
    if chosen not in options["yin"]:
        chosen = next(k for k in ("spark_ii","atlas","spark","spark_adaptive","spark_ii1")
                      if k in options["yin"])
    return dict(yin=chosen, yang=next(iter(options["yang"])))
