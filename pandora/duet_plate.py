"""Ship graph geometry and sensor addresses, keeping reference edits outside the toy."""
from .duet import panel, GAINS, save
from .artist_pair import ROOT


if __name__=="__main__":
    c=next(r for r in panel() if r["order"]==(0,1,1,0,1))
    layers=c["layers"]
    save(ROOT/"escher/duet/plate.json",dict(xy=c["xy"],layers=layers,
         channels=c["channels"],windows=c["windows"],smooth=c["rival"],gains=GAINS,
         starts=[p[0] for p in c["paths"]]))
