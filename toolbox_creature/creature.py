"""Mote: a tiny steering larva. Run: python -m toolbox_creature.creature"""
import json, math
from pathlib import Path
import torch
from library import lib
PT = lib.PT

torch.set_num_threads(1)
ROOT = Path(__file__).resolve().parent
GENOME = json.loads((ROOT / "genome.json").read_text())
def wrap(a): return math.atan2(math.sin(a), math.cos(a))


class Mote:
    def __init__(self, g=None, cut=False, x=0.0, y=0.0, yaw=0.0):
        self.g=dict(GENOME if g is None else g); self.cut=cut
        p=lib.load(self.g["part"]); self.strip=PT.Strip([None,p,p]); self.h=self.strip.zeros(1)
        self.x=float(x); self.y=float(y); self.yaw=float(yaw); self.t=0
    def step(self, target):
        dx,dy=float(target[0])-self.x,float(target[1])-self.y
        bearing=wrap(math.atan2(dy,dx)-self.yaw)
        intensity=1.0/(1.0+0.12*math.hypot(dx,dy))
        left=intensity*max(0.0,math.sin(bearing)); right=intensity*max(0.0,-math.sin(bearing))
        self.h,ar=self.strip.step(self.h,torch.tensor([[[left,right]]],dtype=torch.float32))
        steer=0.0 if self.cut else float(ar[0,1,0])
        self.yaw=wrap(self.yaw+self.g["yaw_gain"]*steer)
        self.x+=self.g["thrust"]*math.cos(self.yaw); self.y+=self.g["thrust"]*math.sin(self.yaw)
        self.t+=1
        return {"t":self.t,"distance":math.hypot(dx,dy),"after":math.hypot(target[0]-self.x,target[1]-self.y),"bearing":bearing,"steer":steer,"x":self.x,"y":self.y,"yaw":self.yaw}

def run(g,target,steps,cut=False):
    m=Mote(g,cut=cut); return [m.step(target) for _ in range(steps)]
def report(rows):
    ds=[rows[0]["distance"]] + [r["after"] for r in rows]
    return f"start distance {ds[0]:.3f}; closest {min(ds):.3f}; end {ds[-1]:.3f}; closing progress {ds[0]-ds[-1]:+.3f}; bearing<0.25 rad {sum(abs(r['bearing'])<.25 for r in rows)}/{len(rows)}"
def main():
    g=dict(GENOME); target=(g["target_x"],g["target_y"]); m=Mote(g)
    print("Mote — two-eye larva; target is a movable light. Commands: [Enter]=step 20, x,y=move target, cut=paired causal cut, q=quit.")
    for _ in range(80): m.step(target)
    print(f"live state t={m.t} at ({m.x:.2f},{m.y:.2f}); target={target}")
    while True:
        try: cmd=input("mote> ").strip()
        except EOFError: break
        if cmd.lower() in ("q","quit"): break
        if cmd.lower()=="cut":
            a,b=Mote(g),Mote(g,cut=True)
            ar=[a.step(target) for _ in range(80)]; br=[b.step(target) for _ in range(80)]
            print("paired starts / same fixed target", "intact:",report(ar),"cut:",report(br)); continue
        if cmd:
            try:
                x,y=map(float,cmd.split(","))
                if not (math.isfinite(x) and math.isfinite(y)): raise ValueError
                target=(x,y)
            except ValueError: print("Enter target coordinates as x,y."); continue
        rows=[m.step(target) for _ in range(20)]
        print(report(rows), f"target=({target[0]:.2f},{target[1]:.2f}); now ({m.x:.2f},{m.y:.2f})")
if __name__=="__main__": main()

