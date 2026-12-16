"""One read at a time after the source has returned to rest."""
from pathlib import Path
import json
import numpy as np
from .insulation import setup
from .transport_lab import loop, recordings
from .shape_lab import shapes
from volumes.transport import roll_frame
from volumes.plastic_port import PlasticPort


def material(seed,packets):
    t,m,h = setup(seed)
    template = PlasticPort(t,m)
    def excursions(a,b):
        # Feed actual donor mechanics. Vary amplitude and number of samples.
        raw = []
        for v in ([a,0],[0,b]):
            raw.append(dict(packets=[dict(increment=np.divide(v,30).tolist(),dt=.1)
                                     for _ in range(10)]))
        return shapes(seed,raw)
    def draw(n,noise):
        rng = np.random.default_rng(noise)
        turns,orders = [],[]
        for _ in range(n):
            angle = rng.uniform(-np.pi,np.pi)
            radius = rng.uniform(.22,.41)
            for d in (1,-1):
                port = PlasticPort(t,m)
                for x in loop(seed,angle,radius,d):
                    port.fibre.visit(x)
                port.fibre.close()
                turns.append(port)
            ax,bx = excursions(*rng.uniform(.1,.27,2))
            orders.extend(pair(ax,bx))
        return turns,orders
    def pair(a,b):
        u,v = (roll_frame(template.geometry,x) for x in (a,b))
        p,r = PlasticPort(t,m),PlasticPort(t,m)
        p.frame,r.frame = v@u,u@v
        return [p,r]
    def features(ports,kind,digits=None):
        x = np.array([p.contact(kind,digits) for p in ports])
        path,_ = m.bend(x,np.zeros(len(ports)))
        return m.cells(path,h)[0]
    train = draw(12,420)
    test = draw(16,835)
    seq = shapes(seed,packets)
    replay = pair(seq[0],seq[2])+pair(seq[4],seq[5])+pair(seq[6],seq[5])
    result = {}
    for i,kind in enumerate(("turn","roll","gate")):
        j = i%2
        x = features(train[j],kind)
        y = np.tile([1,-1],len(x)//2)
        center = x.mean(0)
        x = x-center
        w = np.linalg.solve(x.T@x+1e-10*np.eye(x.shape[1]),x.T@y)
        def predict(ports,digits):
            z = (features(ports,kind,digits)-center)@w
            good = (z>0)==(np.tile([1,-1],len(z)//2)>0)
            return dict(correct=int(good.sum()),outputs=z.tolist())
        result[kind] = dict(weights=w.tolist(),center=center.tolist(),
                            exam=[predict(test[j],k) for k in (None,3,2,1)],
                            erased=predict([template]*len(test[j]),None)["correct"])
        if j==1:
            result[kind]["recorded_pairs"] = [predict(replay,k) for k in (None,3,2,1)]
    return result


if __name__=="__main__":
    import sys
    packets = recordings()
    for seed in range(1,4):
        result = material(seed,packets)
        with (Path(sys.argv[1])/f"school-{seed}.json").open("x") as f:
            json.dump(result,f,allow_nan=False)
        print(seed,{k:[v["correct"] for v in r["exam"]] for k,r in result.items()},
              [r["correct"] for r in result["roll"]["recorded_pairs"]],flush=True)
