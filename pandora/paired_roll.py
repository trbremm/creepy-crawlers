"""Run one pair of independent live volumes on the same host clock."""
import argparse
from .pair_brains import catalogue, defaults
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, ExitStack
from datetime import datetime
import time
from threading import Barrier

from sphero import hardware as hw, roam
from sphero.partner_link import Link
from sphero.curious_t1 import ADDRESS
from .bolt_catalogue import branch
from . import partner_live as upgraded
from .yang import HOME, BODY, load
from .yang_roll import explore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", action="store_true", required=True)
    parser.parse_args()
    run("both", 10, 1.8, lambda key:True, None)


def run(target, limit, seconds, enabled, report, *, brains=None):
    options = catalogue()
    if brains is None:
        brains = defaults(options)
    for key in options:
        if target in (key, "both") and brains.get(key) not in options[key]:
            raise RuntimeError("Brain unavailable for "+key)
    from spherov2 import scanner
    from spherov2.toy.sprk2 import Sprk2
    from spherov2.toy.bolt import BOLT
    toys = scanner.find_toys(toy_types=(BOLT, Sprk2), timeout=7)

    def select(cls, name, address):
        matches = [t for t in toys if isinstance(t, cls) and t.name==name and t.address==address]
        if len(matches)!=1:
            raise RuntimeError(name+" unavailable")
        return matches[0]

    yin = select(BOLT, "SB-978B", ADDRESS) if target != "yang" else None
    yang = select(Sprk2, BODY, load(HOME/"memory.json")["body"]) if target != "yin" else None
    selected_core = brains["yin"]
    atlas = selected_core == "atlas"
    adaptive = yin is not None and selected_core in ("spark_adaptive", "spark_ii", "spark_ii1")
    if adaptive:
        if selected_core == "spark_ii1":
            from . import spark_ii1_live as spark_live
        elif selected_core == "spark_ii":
            from . import spark_ii_live as spark_live
        else:
            from . import spark_live
        spark_live.HOME.mkdir(exist_ok=True)
        folder=spark_live.HOME/datetime.now().strftime("yin-%Y%m%d-%H%M%S-%f")
    elif yin and not atlas:
        core, board, parent, folder = branch("spark")
    elif yin:
        folder = upgraded.PAIR / datetime.now().strftime("yin-%Y%m%d-%H%M%S-%f")
    path = HOME / datetime.now().strftime("pair-%Y%m%d-%H%M%S.jsonl")
    print(folder if yin else "", path if yang else "", flush=True)
    ready = Barrier(2 if target=="both" else 1, timeout=15)

    @contextmanager
    def together():
        ready.wait()
        yield yang

    def run_yin(call, power, alerts):
        ready.wait()
        start = None

        def live(mode=None, travel=0.):
            nonlocal start
            if mode and start is None:
                start = time.monotonic()
            return enabled("yin") and (seconds is None or start is None or (time.monotonic()-start < seconds+.7 and travel < .20))

        folder.mkdir()
        try:
            with roam.stream(yin, roam.ODOMETRY, latest=seconds is None) as frame:
                roam.explore(yin, frame, call, power, alerts, folder, board, parent, live, limit=limit, report=report, link=link, continuous=seconds is None)
        finally:
            yin.drive_control.roll_stop(0)

    with ExitStack() as stack:
        if adaptive:
            call,board,checksum=stack.enter_context(spark_live.volume(yin.address,folder))
            parent=dict(checksum=checksum)
        elif yin and atlas:
            call, board, checksum = stack.enter_context(upgraded.volume("yin",yin.address))
            parent = dict(checksum=checksum)
        elif yin:
            call = stack.enter_context(roam.brain(core=core))
            call(dict(board=board, saved=parent["state"]), 10)
        for key,toy in (("yin",yin),("yang",yang)):
            if toy is None:
                continue
            if not enabled(key) and not any(enabled(k) for k in ("yin","yang")):
                return
            stack.enter_context(hw.connected(toy))
            status = roam.inspect_power(toy)
            if not status["allowed"]:
                raise RuntimeError(key+" power blocked")
            toy.drive_control.roll_stop(0)
            if key=="yin":
                power = status
                alerts = roam.Queue()
                roam.watch_power(yin, alerts)
        if yang:
            trace = stack.enter_context(path.open("x", encoding="utf-8"))
        link = Link({k:t for k,t in (("yin",yin),("yang",yang)) if t is not None})
        stack.callback(link.close)

        def linked(key, runner, *args, **kwargs):
            try:
                return runner(*args, **kwargs)
            finally:
                link.finish(key)

        with ThreadPoolExecutor(2) as pool:
            jobs = []
            if yin:
                jobs.append(pool.submit(linked, "yin", run_yin, call, power, alerts))
            if yang:
                jobs.append(pool.submit(linked, "yang", explore, yang, trace, connection=together(), atlas=brains["yang"]=="atlas",
                                       live=lambda:enabled("yang"), limit=limit, seconds=seconds, report=report, link=link))
            for job in jobs:
                job.result()


if __name__ == "__main__":
    main()
