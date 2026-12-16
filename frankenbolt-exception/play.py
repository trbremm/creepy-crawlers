"""Resume a saved life, select an intervention and vary the quiet delay."""
import argparse
import json
from pathlib import Path
import sys
import copy

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from pandora.exception import terrain, start, encounter, tick, test, FORKS, SEEDS, MODES
from mendel.exception import grow


def play(seed, mode, arm, extra):
    folder = HERE/"result"
    board = grow(json.loads((folder/"genome.json").read_bytes()))
    b, body = start(board,seed,folder,mode)
    env = terrain(seed)
    good = int(env[0][0][0][1].argmin())
    body, event = encounter(b,env,body,good,1.65)
    for i in range(80,160):
        body,_ = tick(b,env,body,i)
    print("Originally helpful turn",("left","right")[good], "Push",event["push"])
    print("Arm       extra  timer  changed   trained   unseen   upkeep")
    for a in FORKS if arm=="all" else (arm,):
        twin, load = copy.deepcopy(b), body
        for i in range(160,192):
            load,_ = tick(twin,env,load,i,None if a=="wake" else a)
        for dt in range(extra+1):
            if dt in (0,15,16,extra):
                r=test(twin,env,good)
                turns=[("left","right")[r[k]] for k in ("target","trained","new")]
                print(f'{a:9} {dt:5} {r["ttl"]:6}',*(f'{t:9}' for t in turns),f'{r["upkeep"]:.3f}')
            if dt<extra:
                load,_=tick(twin,env,load,192+dt,"rest")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed",type=int,choices=SEEDS,nargs="?",default=5209)
    p.add_argument("--mode",choices=MODES,default="local")
    p.add_argument("--arm",choices=(*FORKS,"all"),default="all")
    p.add_argument("--extra",type=int,default=17)
    args=p.parse_args()
    play(args.seed,args.mode,args.arm,args.extra)
