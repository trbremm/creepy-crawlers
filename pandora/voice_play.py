"""Replace one incoming message on an otherwise unchanged recording."""
import argparse
from .voice_probe import probe, ROOT, load

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brain",choices=["spark","yang"],default="yang")
    p.add_argument("--seed",type=int,choices=range(1701,1707),default=1701)
    p.add_argument("--tick",type=int,default=4)
    p.add_argument("--channel",choices=[*map(str,range(8)),"silent"],default="3")
    a=p.parse_args()
    if not 0<=a.tick<180:
        p.error("Tick must be in 0 through 179")
    choice=dict(i=int(a.brain=="yang"),tick=a.tick,channel=None if a.channel=="silent" else int(a.channel))
    rows=load(ROOT/f"frankenbolt-voice/{a.seed}.json")
    event,=probe(rows,choice)["changes"]
    print(f"{a.brain.title()} at {a.tick/10:.1f} s heard {event['code']}, now {a.channel}")
    print("seconds  strain difference    original    modified")
    for r in event["delta"]:
        mark=" *" if r["live"]!=r["fork"] else ""
        print(f'{r["tick"]/10:7.1f} {r["peakStrainDelta"]:18.6f} {str(r["live"]):>11} {str(r["fork"]):>11}{mark}')
