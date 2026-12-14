"""One transition. No file, network, wall clock or actuator access."""
from copy import deepcopy
from functools import lru_cache
import math
import random

from sphero.hardware import motor_pair
from sphero.rocking import advance
from volumes.genome import develop, gene, api, engine

PORT = {"version": 1, "op": "signed", "state": "mean-v1",
        "inputs": ["accepted", "light"], "output": "delta_lux"}
# Only this certified two-state table can cross the discovery boundary.
LAG = dict(PORT, op="lag", table=[[[0,0],[1,0]],[[0,1],[1,1]]])
SIGNS = ("-1", "1")
SEED = dict(version=1, clock="flash every 4 ticks", forecast="pooled",
            drive="alternate on flash", inputs=["light","accepted"], state="mean-v1")


@lru_cache(maxsize=1)
def clock():
    growth, desc, board = develop(gene(SEED["clock"]))
    if api.build(desc) != board:
        raise ValueError("Clock failed reconstruction")
    p = board["payload"]["cases"][0]["program"]
    runner = engine.Runner.from_program(p)
    pulses = [runner.step([(p["inputs"]["open"][0], False)]) == ["1"] for _ in range(12)]
    if pulses != [True, False, False, False]*3:
        raise ValueError("Clock failed period check")
    return dict(shape=growth["winner"], period=pulses[:4], program=p)


def blank():
    return {key: [0, 0.] for key in (*SIGNS, "0", "all")}


def compile_organ(packet):
    if not isinstance(packet, dict) or set(packet) != {"contract","memory","origin"}:
        raise ValueError("Expected one forecast organ")
    if packet["contract"] not in (PORT,LAG) or not isinstance(packet["origin"], str) or len(packet["origin"]) > 160:
        raise ValueError("Incompatible forecast port")
    m = packet["memory"]
    if m is None:
        return None
    if not isinstance(m, dict) or m.keys() != blank().keys():
        raise ValueError("State layout")
    for n, value in m.values():
        if (type(n) is not int or not 0 <= n <= 10**8 or
                type(value) not in (int,float) or not abs(value) <= 1000000 or (not n and value)):
            raise ValueError("Bad statistics")
    return deepcopy(m)


def forecast(kind, memory, action):
    return memory[str(action) if kind != "pooled" else "all"][1]


def learn(kind, memory, action, delta):
    key = str(action) if kind != "pooled" else "all"
    n, mean = memory[key]
    memory[key] = [n+1, mean+(delta-mean)/(n+1)]


def simulate(s, opt, action):
    """Drive 300 ms, release 500 ms. Keep plant momentum and all eight samples."""
    slope = opt.get("slope", 1)
    if slope not in (-1, 0, 1):
        raise ValueError("Unknown gradient")
    blocked = opt.get("blocked", False)
    motor = motor_pair(dict(left=30*action,right=30*action), 30)
    plant = s["plant"]
    samples = []
    rng = random.Random(s["rng"] + s["age"])
    for k in range(160):
        power = motor["left"] if k < 60 else 0
        plant = list(map(float, advance(plant, power, 2, .45)))
        if blocked or abs(plant[0]) > .12:
            plant[:3] = [s["plant"][0] if blocked else math.copysign(.12, plant[0]), 0., 0.]
        if k % 20 == 19:
            light = 300 + slope*1500*plant[0] - 100*bool(opt.get("shade")) + rng.uniform(-.25,.25)
            samples.append(dict(ms=s["sim_ms"]+5*(k+1), light=None if opt.get("missing")
                                else round(light, 3), yaw=0, motor=power))
    s["plant"] = plant
    s["sim_ms"] += 800
    return samples


def score(sh):
    n = sh["n"]
    return dict(n=n, base=sh["base"]/max(1,n), trial=sh["trial"]/max(1,n),
                eligible=n >= 8 and min(sh["counts"].values()) >= 2 and
                sh["trial"] < sh["base"] and sh["replay"][1] < sh["replay"][0])


def propose(s, packet, history):
    if s["shadow"]:
        raise ValueError("Retire the current candidate first")
    supplied = compile_organ(packet)
    op = packet["contract"]["op"]
    rows = [r for r in history if r["delta"] is not None and r["accepted"]]
    if len(rows) < 8:
        raise ValueError("Gather at least eight moving light pairs first")
    train, test = rows[:-4], rows[-4:]
    base, trial = blank(), blank()
    def key(kind,r):
        return r["prior"] if kind=="lag" else r["accepted"]
    for r in train:
        learn(s["active"],base,key(s["active"],r),r["delta"])
        learn(op,trial,key(op,r),r["delta"])
    if supplied is not None:
        trial = supplied
    def loss(kind, m):
        return sum(abs(forecast(kind,m,key(kind,r))-r["delta"]) for r in test)/len(test)
    replay = [loss(s["active"],base),loss(op,trial)]
    if supplied is None:
        for r in test:
            learn(op,trial,key(op,r),r["delta"])
    trigger = max(rows,key=lambda r:abs(r["error"]))
    s["shadow"] = dict(memory=trial, baseline=deepcopy(s["memory"]), origin=packet["origin"],
                       replay=replay, n=0, base=0., trial=0., counts=dict.fromkeys(SIGNS,0),
                       start=s["age"], trigger=trigger["age"], discrepancy=trigger["error"],
                       replay_ages=[r["age"] for r in test], contract=deepcopy(packet["contract"]))
    return f'Frozen {op} bins from {packet["origin"]}. Replay MAE {replay[0]:.2f} → {replay[1]:.2f} lux'


def switch(s, cmd):
    sh = s["shadow"]
    old = dict(active=s["active"], memory=s["memory"], generation=s["generation"])
    if cmd == "activate":
        if not sh or not score(sh)["eligible"]:
            raise ValueError("Need replay gain and eight fresh pairs including two per sign")
        s.update(active=sh["contract"]["op"], memory=sh["memory"])
    elif cmd == "restore":
        if sh or not s["previous"]:
            raise ValueError("Need a previous anatomy and no pending trial")
        s.update(active=s["previous"]["active"], memory=s["previous"]["memory"])
    s.update(previous=old, generation=s["generation"]+1, shadow=None)
    return f'{old["active"]} → {s["active"]} between simulated commands'


def tick(s, opt, sample=None):
    before = s["light"]
    phase = s["age"] % 4
    pulse = clock()["period"][phase]
    if pulse:
        s["drive"] *= -1
    request = opt.get("request",s["drive"])
    if type(request) is not int or request not in (-1,0,1):
        raise ValueError("Invalid motor intent")
    reason = ("offline" if opt.get("offline") else "expired" if opt.get("expired")
              else "passive" if opt.get("passive") else "")
    action = 0 if reason else request
    if sample is not None:
        action, reason = 0, "stationary only"
    prior = s["prior"]
    def index(kind):
        # The admitted table is a one-step register. Lower it to a direct
        # previous-command lookup, extending the binary domain with neutral.
        return prior if kind=="lag" else action
    key = index(s["active"])
    pred = forecast(s["active"], s["memory"], key)
    sh = s["shadow"]
    trial = None
    if sh:
        op = sh["contract"]["op"]
        trial = forecast(op,sh["memory"],index(op))
    s["prior"] = action
    if sample is None:
        raw = simulate(s,opt,action)
        sample = raw[-1]
        x = s["plant"][0]*100
    else:
        raw, x = sample["raw"], None
    light = s["pending"] if opt.get("delay") else sample["light"]
    s.update(pending=sample["light"], light=light, age=s["age"]+1)
    delta = None if before is None or light is None else light-before
    error = None if delta is None else delta-pred
    if delta is not None:
        learn(s["active"],s["memory"],key,delta)
        if sh and action:
            sh["base"] += abs(delta-forecast(s["active"],sh["baseline"],key))
            sh["trial"] += abs(delta-trial)
            sh["n"] += 1
            sh["counts"][str(action)] += 1
    return dict(age=s["age"], generation=s["generation"], source=s["source"], pulse=pulse,
                intent=request, requested=request, prior=prior, accepted=action,
                motor_request=30*request, motor_accepted=30*action if x is not None else None, reason=reason, x=x, ms=sample["ms"],
                light=light, yaw=sample["yaw"], delta=delta, prediction=pred, error=error,
                trial=trial, raw=raw)
