"""Opt-in local paired integration audit. Uses copies of existing private memories."""
from contextlib import ExitStack, nullcontext
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from itertools import product
from math import isfinite
from spherov2 import scanner
from spherov2.toy.sprk2 import Sprk2
from spherov2.toy.bolt import BOLT
from . import paired_roll as runner, partner_live, yang_roll, yang
from . import spark_live, spark_ii_live, spark_ii1_live
from .pair_brains import catalogue


def test_yin(toy, frame, call, *args, link, **opts):
    for i in range(3):
        sample = dict(t=i*.1, light=32, velocity=[0,0], ports=dict(
            velocity=[0,0], accelerometer=[0,0,1], applied_roll=[0,0]))
        link.inputs("yin",sample)
        out = call(dict(samples=[sample]))["rows"][0]
        assert isfinite(out["speed"]) and isfinite(out["heading"])
        link.outputs("yin",out)


def test_yang(connection, args, trace, allow, *, observe_sample, **opts):
    with connection:
        for i in range(3):
            sample = dict(t=i*.1, position=[0,0], velocity=[0,0], acceleration=[0,0],
                          command=dict(speed=0,heading=0))
            raw = dict(accelerometer=dict(x=0,y=0,z=1), attitude=dict(pitch=0,roll=0,yaw=0))
            out = observe_sample(dict(frame=i,sample=sample,raw=raw))
            assert isfinite(out["speed"]) and isfinite(out["heading"])


def audit():
    home = runner.HOME
    options = catalogue(home)
    source = {p:p.read_bytes() for pattern in ("memory.json","partner-thump-01/*.json",
              "spark-*/seed.json","spark-*/yin-live.json") for p in home.glob(pattern)}
    with TemporaryDirectory() as tmp, ExitStack() as stack:
        root = Path(tmp)
        for path, data in source.items():
            copy = root/path.relative_to(home)
            copy.parent.mkdir(parents=True,exist_ok=True)
            copy.write_bytes(data)
        for module in (runner,yang_roll,spark_live,spark_ii_live,spark_ii1_live):
            stack.enter_context(patch.object(module,"HOME",root/module.HOME.relative_to(home)))
        stack.enter_context(patch.object(partner_live,"PAIR",root/partner_live.PAIR.name))
        stack.enter_context(patch.object(yang_roll,"session",partial(yang.session,home=root)))
        stack.enter_context(patch.object(runner,"catalogue",lambda:catalogue(root)))
        yin,yang_toy=Mock(spec=BOLT),Mock(spec=Sprk2)
        yin.name,yin.address="SB-978B",runner.ADDRESS
        yang_toy.name,yang_toy.address=runner.BODY,runner.load(root/"memory.json")["body"]
        stack.enter_context(patch.object(scanner,"find_toys",return_value=[yin,yang_toy]))
        stack.enter_context(patch.object(runner,"Link",partial(runner.Link,writer=lambda *a:None)))
        stack.enter_context(patch.multiple(runner.hw,connected=nullcontext,run_body=test_yang))
        stack.enter_context(patch.multiple(runner.roam,inspect_power=lambda t:dict(allowed=True),
                            watch_power=lambda *a:None,stream=lambda *a,**kw:nullcontext(),explore=test_yin))
        memories = dict(spark_adaptive=spark_live.HOME/"yin-live.json",
                        spark_ii=spark_ii_live.HOME/"yin-live.json",
                        spark_ii1=spark_ii1_live.HOME/"yin-live.json",
                        atlas=partner_live.PAIR/"yin-live.json")
        for y,z in product(options["yin"],options["yang"]):
            before = {k:p.read_bytes() if p.exists() else None for k,p in memories.items()}
            path = partner_live.PAIR/"yang-live.json" if z=="atlas" else root/"memory.json"
            prior = path.read_bytes() if path.exists() else None
            runner.run("both",lambda:255,None,lambda k:True,None,brains=dict(yin=y,yang=z))
            assert {k for k,p in memories.items() if (p.read_bytes() if p.exists() else None)!=before[k]}=={y}
            assert path.read_bytes()!=prior
            print("Passed",y,z)
    assert all(p.read_bytes()==data for p,data in source.items())


if __name__=="__main__":
    audit()
