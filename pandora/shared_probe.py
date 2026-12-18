"""Color intervention on the frozen pupil's drawings. No source artwork at the port."""
import json
from .shared_picture import LAB, session, caption


def exposures():
    state = json.loads((LAB/"connected/pupil.json").read_bytes())
    puppy, dog = session(state["gene"], "draw", [[0,0,0],[1,0,0]], state["saved"])
    grass, removed, mixed = [], [], []
    count = 0
    white = [255]*3
    for i in range(0,len(puppy),3):
        pix = puppy[i:i+3]
        r,g,b = pix
        green = g-max(r,b)>15
        count += green
        grass.extend(pix if green else white)
        removed.extend(white if green else pix)
        mixed.extend(pix if green else dog[i:i+3])
    cases = dict(puppy=puppy, dog=dog, greenOnly=grass, greenRemoved=removed, greenOverDog=mixed)
    return count, cases


def probe():
    count,cases = exposures()
    state = json.loads((LAB/"connected/pupil.json").read_bytes())
    replies = session(state["gene"], "describe", list(cases.values()), state["saved"])
    return dict(green=count, readings={k:dict(caption=caption(r["ports"]), **r)
                                      for k,r in zip(cases,replies,strict=True)})


if __name__=="__main__":
    print(json.dumps(probe(),indent=2))
