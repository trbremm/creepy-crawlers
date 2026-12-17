"""Frozen Escher experiment and separate planar attachment reference."""
import base64
import hashlib
import json
import math
from itertools import combinations

from playwright.sync_api import sync_playwright
from .transfer import FREEZE, HERE, SOURCES, source

INPUT = "8f0eff3d"
OUT = HERE/"order_light"


def apply(frame,point):
    x,y,a = frame
    u,v = point[:2]
    return (x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))


def local(shaft,weight):
    x,y,a = shaft
    u,v,b = weight
    return (*apply((0,0,-a),(u-x,v-y)),b-a)


def distances(poses):
    # Two distinct landmarks per weight and both shaft ends.
    marks = [apply(poses[name],p) for name in ("shaft","left","right")
             for p in ([(-82,0),(82,0)] if name=="shaft" else [(0,0),(0,30)])]
    return [math.dist(a,b) for a,b in combinations(marks,2)]


def error(a,b):
    return max(abs(u-v) for u,v in zip(a,b,strict=True))


def attachments(rows):
    # An authored constraint reference. The studio never receives these poses.
    ids = ("shaft","right","left")
    parts = dict(zip(ids,rows,strict=True))
    joints = [dict(between=["shaft",key],at=parts[key][1:3]) for key in ids[1:]]
    origin = {k:(r[1],r[2],0) for k,r in parts.items()}
    baseline = distances(origin)
    trace = []
    for order in (ids,("shaft","left","right")):
        for released in (None,"left","right"):
            worst = {k:0 for k in ids[1:]}
            angles = dict(worst)
            dist = camera = 0
            for i in range(25):
                t = i/24
                # Constant shaft velocity plus angular drive. An unlocked weight
                # retains its initial tangential velocity at release, without torque.
                shaft = (20*t,-8*t,.6*t)
                scene = {"shaft":shaft}
                for name in order[1:]:
                    joint = next(j for j in joints if j["between"][1]==name)
                    u,v = joint["at"]
                    if name==released:
                        scene[name] = (u+t*(20-.6*v),v+t*(-8+.6*u),0)
                    else:
                        scene[name] = (*apply(shaft,(u,v)),shaft[2])
                    relative = local(shaft,scene[name])
                    worst[name] = max(worst[name],math.dist(relative[:2],origin[name][:2]))
                    angles[name] = max(angles[name],abs(relative[2]))
                dist = max(dist,error(distances(scene),baseline))
                # Move only the observer at each fixed pose.
                frame = (31*t,11*t,-1.2*t)
                seen = {k:(*apply(frame,p),p[2]+frame[2]) for k,p in scene.items()}
                camera = max(camera,error(distances(scene),distances(seen)))
            assert camera<1e-9 and (dist<1e-9 if released is None else dist>1)
            assert all((v>1 if k==released else v<1e-9) for k,v in worst.items())
            assert all((v>.5 if k==released else v<1e-9) for k,v in angles.items())
            trace.append(dict(order=order,released=released,relativeError=worst,angleError=angles,
                              distanceError=dist,cameraError=camera))
    assert all(trace[i][k]==trace[i+3][k] for i in range(3)
               for k in ("relativeError","angleError","distanceError","cameraError"))
    slide = dict(origin,shaft=(9,0,0))
    def separation(scene):
        return math.dist(scene["left"][:2],scene["right"][:2])
    return dict(joints=joints,trace=trace,slide=dict(
        separationChange=separation(slide)-separation(origin),
        distanceError=error(baseline,distances(slide))))


def main():
    OUT.mkdir(exist_ok=True)
    prior = json.loads(source(INPUT,"escher/transfer/checks.json"))
    rows = prior["tests"]["barbell"]["rows"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.context.set_offline(True)
        for script in ("style/pyro","escher/pupil","escher/engine"):
            path = "docs/"+script+".js"
            js = source(FREEZE,path)
            assert SOURCES[path]==prior["sha256"][path]
            page.add_script_tag(content=js)
        result = page.evaluate((HERE/"order_light.js").read_text(encoding="utf-8-sig"),rows)
        browser.close()
    assert result["orderPixels"]==[0,0]
    for index,run in enumerate(result["crossed"]):
        weights = run["weights"]
        actual = {"shaft":(0,0,0)}
        for name,w in weights.items():
            actual[name] = (w["x"],w["y"],w["angle"])
            low,high = w["bottomMinusTop"]
            assert low>0>high
            assert abs(w["y"]-prior["tests"]["barbell"]["order"][index][name])<1e-9
        rest = {"shaft":(0,0,0),"left":(-55,0,0),"right":(55,0,0)}
        run["separationError"] = abs(math.dist(actual["left"][:2],actual["right"][:2])-110)
        run["landmarkError"] = error(distances(actual),distances(rest))
        assert run["separationError"]<1e-9 and run["landmarkError"]>1
    png = base64.b64decode(result.pop("png").split(",")[1])
    result.update(freeze=FREEZE,files=SOURCES,preview=hashlib.sha256(png).hexdigest(),
                  reference=attachments(rows))
    (OUT/"four.png").write_bytes(png)
    (OUT/"checks.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    print(result["crossed"],result["orderPixels"],result["reference"]["trace"][:2])


if __name__=="__main__":
    main()
