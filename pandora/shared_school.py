"""External lessons and examiner. The isolated pupil sees only its current port."""
import base64
import hashlib
from itertools import product
import json

from .animal_school import camera
from mendel import shared_picture as dna
from .shared_picture import ANIMALS, LAB, SIZE, caption, png, read_png, session


def subjects():
    from playwright.sync_api import sync_playwright
    data = (LAB/"WhitePuppy.gif").read_bytes()
    if hashlib.sha1(data).hexdigest() != "86d37f998792afa24363851145f2caf42c9797b4":
        raise ValueError("Unexpected source")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge",args=["--disable-accelerated-2d-canvas"])
        page = browser.new_page(offline=True)
        rgb = page.evaluate("""async src=>{
          const im=new Image(); im.src=src; await im.decode();
          const canvas=document.createElement("canvas");
          canvas.width=canvas.height=64;
          const c=canvas.getContext("2d");
          c.fillStyle="white";c.fillRect(0,0,64,64);
          c.imageSmoothingQuality="high";
          const h=64*im.height/im.width;
          c.drawImage(im,0,(64-h)/2,64,h);
          return Array.from(c.getImageData(0,0,64,64).data).filter((_,i)=>i%4!==3)
        }""","data:image/gif;base64,"+base64.b64encode(data).decode())
        browser.close()
    return [list(zip(rgb[::3],rgb[1::3],rgb[2::3]))]+[camera(a.upper())[0] for a in ANIMALS[1:]]


def scene(pictures, ports):
    i,j,k = ports
    out = []
    for y in range(SIZE):
        for x in range(SIZE):
            color = (255,255,255)
            if 8<=x<72 and 8<=y<72:
                color = pictures[i][64*(y-8)+x-8]
            if j and min(x,y,79-x,79-y)<3:
                color = [(255,255,255),(210,48,57),(36,98,190)][j]
            if k and (x-(13 if k==1 else 66))**2+(y-5)**2<=4:
                color = (28,24,17)
            out.extend(color)
    return out


def school(pictures):
    train, exam = [], []
    for i,j,k in product(range(4),range(3),range(3)):
        ports = [i,j,k]
        dest = exam if k==(i+j)%3 else train
        dest.append(dict(ports=ports,rgb=scene(pictures,ports)))
    return train, exam


def mae(a,b):
    return round(sum(abs(x-y) for x,y in zip(a,b,strict=True))/len(a),4)


def measure(gene, saved, exam, mode="live", **changes):
    cues = [e["ports"] for e in exam]
    photos = [e["rgb"] for e in exam]
    drawn = session(gene,"draw",cues,saved,mode,**changes)
    # Independent process, arbitrary incoming order, no cues, filenames or expected ids.
    blind = list(reversed(photos+drawn))
    replies = session(gene,"describe",blind,saved,mode,**changes)[::-1]
    labels = [r["ports"] for r in replies]
    errors = [mae(a,b) for a,b in zip(drawn,photos)]
    def exact(ids):
        return sum(a==b for a,b in zip(ids,cues,strict=True))
    count = len(exam)
    return dict(mean=round(sum(errors)/count,4), worst=max(errors),
                teacher=exact(labels[:count]), own=exact(labels[count:]),
                captions=labels, errors=errors), drawn


def write(path, data):
    path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")


def run(folder, interleaved=True):
    folder.mkdir(parents=True)
    pictures = subjects()
    train, exam = school(pictures)
    wrong = [dict(ports=t["ports"],rgb=train[i-1]["rgb"]) for i,t in enumerate(train)]
    report = dict(held=[t["ports"] for t in exam], runs=[],
                  sources=[hashlib.sha256(bytes(c for p in pic for c in p)).hexdigest() for pic in pictures])
    for seed in (11,29,47):
        gene = dna.write(seed,interleaved)
        scores = dict(seed=seed)
        for arm in ("live","wrong","direct","axial","cut"):
            mode = arm if arm in ("direct","axial") else "live"
            if arm!="cut":
                saved = session(gene,"school",wrong if arm=="wrong" else train,mode=mode)
                if arm=="live":
                    frozen = saved
            result, drawn = measure(gene,frozen if arm=="cut" else saved,exam,mode,split=arm=="cut")
            if arm=="live":
                if session(gene,"draw",[t["ports"] for t in exam],frozen)!=drawn:
                    raise ValueError("Restart drift")
                if seed==11:
                    write(folder/"pupil.json",dict(gene=gene,saved=frozen))
                    for index,image in enumerate(drawn):
                        (folder/f"scene-{index}.png").write_bytes(png(image))
                    scan = [read_png(folder/f"scene-{j}.png") for j in (0,5,2)]
                    reread = session(gene,"describe",scan,frozen)
                    result["pixelSwap"] = [caption(r["ports"]) for r in reread]
                    swap = session(gene,"describe",scan,frozen,exchange=True)
                    result["contactSwap"] = [caption(r["ports"]) for r in swap]
                    new, = session(gene,"draw",[[0,0,0]],frozen,exchange=True)
                    (folder/"exchanged.png").write_bytes(png(new))
                    result["exchangeError"] = [mae(new,scene(pictures,[i,0,0])) for i in (0,1)]
                result["restart"] = True
            scores[arm] = result
            print(seed,arm,result["teacher"],result["own"],result["mean"],result["worst"],flush=True)
        report["runs"].append(scores)
        write(folder/"report.json",report)
