"""Pandora's blind first attempt and isolated Escher pigment lessons."""
import argparse
import base64
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random

from playwright.sync_api import sync_playwright
from escher.strokes import pen, plate, svg
from mendel import escher
from .escher_school import dump
from .escher_vision import camera, session

HOME = Path(__file__).resolve().parents[1]
LAB = HOME/"escher/tree_school"
SOURCE = LAB/"original.jpg"
PROMPT = "Paint a little tree."
W,H = 64,48
GRID = [(x,y) for y in range(H) for x in range(W)]


def capture(page):
    return page.evaluate("""async ([url,w,h])=>{
      const img=new Image();img.src=url;await img.decode();
      const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
      function sample(width,height){
        c.width=width;c.height=height;
        ctx.fillStyle='white';ctx.fillRect(0,0,width,height);
        const scale=Math.min(width/img.width,height/img.height);
        ctx.imageSmoothingQuality='high';
        ctx.drawImage(img,(width-img.width*scale)/2,(height-img.height*scale)/2,
                      img.width*scale,img.height*scale);
        return Array.from(ctx.getImageData(0,0,width,height).data).filter((_,i)=>i%4!==3);
      }
      return [sample(240,120),sample(w,h)];
    }""", ["data:image/jpeg;base64,"+base64.b64encode(SOURCE.read_bytes()).decode(),W,H])


def gray(rgb):
    return [round(.299*r+.587*g+.114*b) for r,g,b in zip(*[rgb[k::3] for k in range(3)])]


def first(browser, out):
    record = dict(prompt=PROMPT,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    try:
        camera(SOURCE)
    except ValueError as e:
        record["native_camera"] = str(e)
    page=browser.new_page(offline=True,reduced_motion="reduce")
    page.goto((HOME/"docs/escher/index.html").as_uri())
    # The text translator's recorded suggestion is shown separately. Never used to teach.
    for name,text in [("direct",PROMPT),("translator",json.loads((LAB/"intake.json").read_bytes())["draft"])]:
        page.fill("#request",text)
        page.evaluate("document.getElementById('say').requestSubmit()")
        record[name]=page.inner_text("#response")
        if name=="translator" and record[name].startswith("Sketch"):
            data=page.evaluate("document.getElementById('paper').toDataURL()")
            (out/"translator.png").write_bytes(base64.b64decode(data.split(",")[1]))
    large,small=capture(page)
    eye=json.loads((HOME/"escher/drawings/separate.json").read_bytes())
    board=escher.grow(eye["gene"])
    result,=session(board,[dict(saved=eye["state"],frames=[gray(large)])])
    assert result["state"]==eye["state"]
    actions=list(map(pen,result["drawings"][0]))
    record["fitted_eye"]=dict(sorted(Counter(actions).items()))
    drawing=svg(240,120,plate(actions))
    (out/"first.svg").write_text(drawing,"utf8")
    page.set_content('<body style="margin:0">'+drawing.replace('width="240" height="120" viewBox','width="720" height="360" viewBox'))
    page.locator("svg").screenshot(path=out/"first.png",animations="disabled")
    page.close()
    dump(out/"first.json",record)
    print(ascii(record),flush=True)
    return small


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--first",action="store_true")
    parser.add_argument("--tiles-only",action="store_true")
    parser.add_argument("--replay",type=Path)
    parser.add_argument("--spot-only",action="store_true")
    args=parser.parse_args()
    if args.spot_only:
        args.tiles_only=True
    args.out.mkdir(exist_ok=True,parents=True)
    if args.replay:
        check=json.loads(args.replay.read_bytes())
        print_actions(args.out/"replay.png",replay_tiles(check),check["box"])
        return
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",args=["--disable-accelerated-2d-canvas"])
        small=capture(browser.new_page(offline=True))[1] if args.tiles_only else first(browser,args.out)
        browser.close()
    if not args.first:
        school(small,args.out,args.tiles_only,args.spot_only)


def distance(p,q):
    return sum((x-y)**2 for x,y in zip(p,q))


def pigments(train):
    # Shared 13-well paint box. No hand-picked hues, roles or held-out samples.
    colours=[train[0]]
    nearest=[float("inf")]*len(train)
    while len(colours)<13:
        nearest=[min(d,distance(p,colours[-1])) for d,p in zip(nearest,train)]
        colours.append(train[nearest.index(max(nearest))])
    for _ in range(10):
        groups=[[] for c in colours]
        for p in train:
            groups[closest(p,colours)].append(p)
        colours=[tuple(round(sum(channel)/len(g)) for channel in zip(*g)) if g else c
                 for c,g in zip(colours,groups)]
    return colours


def closest(p,colours):
    return min(range(len(colours)),key=lambda i:distance(p,colours[i]))


def blank(width=W,height=H):
    # Same position sensors for every subject. No frame or pigment arguments.
    return [[round(.5+.5*math.cos(math.pi*u*(x+.5)/width)*math.cos(math.pi*v*(y+.5)/height),6)
             for u in range(5) for v in range(5)] for y in range(height) for x in range(width)]


def patches(values):
    def at(x,y):
        return 1-values[max(0,min(H-1,y))*W+max(0,min(W-1,x))]/255
    return [[round(at(x+i,y+j),6) for i in range(-2,3) for j in range(-2,3)] for x,y in GRID]


def print_actions(path,actions,colours):
    # Lossless nearest enlargement. Only motor IDs and their ink wells enter.
    import struct,zlib
    def chunk(key,b):
        return struct.pack(">I",len(b))+key+b+struct.pack(">I",zlib.crc32(key+b))
    scale=10
    pixels=b"".join((b"\0"+b"".join(bytes(colours[a])*scale for a in actions[i:i+W]))*scale
                    for i in range(0,len(actions),W))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W*scale,H*scale,8,2,0,0,0))
                     +chunk(b"IDAT",zlib.compress(pixels,9))+chunk(b"IEND",b""))


def recall(checkpoint):
    # No image or teacher. A new Node process develops the validated genome.
    board=escher.grow(checkpoint["gene"])
    result,=session(board,[dict(saved=checkpoint["state"],probes=blank())])
    assert result["state"]==checkpoint["state"]
    return result["tests"]


def school(small,out,tiles_only,spot_only,phase=1):
    pixels=list(zip(*[small[k::3] for k in range(3)]))
    # Withhold entire 4 by 4 blocks, distributed across the canvas.
    hold=[i for i,(x,y) in enumerate(GRID) if (x//4+3*(y//4))%5==phase]
    train=sorted(set(range(len(GRID)))-set(hold))
    box=pigments([pixels[i] for i in train])
    labels=[closest(p,box) for p in pixels]
    def score(actions):
        return dict(correct=sum(labels[i]==actions[i] for i in hold),
                    mae=round(sum(sum(abs(a-b) for a,b in zip(pixels[i],box[actions[i]]))
                                  for i in hold)/(3*len(hold)),3))
    flat=Counter(labels[i] for i in train).most_common(1)[0][0]
    report=dict(train=len(train),held=len(hold),flat=score([flat]*len(GRID)),runs=[])
    if phase==1:
        if not spot_only:
            tiles(out,train,labels,box,score,"tiles")
        tiles(out,train,labels,box,score,"spot")
        school(small,out,True,False,phase=3)
    else:
        for code in ("tiles","spot"):
            tiles(out,train,labels,box,score,code+"-fresh")
    if tiles_only:
        return
    for mode,inputs in [("recall",blank()),("gray",patches(gray(small)))]:
        for seed in (11,29,47):
            gene=escher.contrast(seed)
            board=escher.grow(gene)
            rng=random.Random(seed)
            order=[i for _ in range(3) for i in rng.sample(train,len(train))]
            lessons=[[inputs[i],labels[i]] for i in order]
            shuffled=rng.sample([labels[i] for i in train],len(train))
            wrong=dict(zip(train,shuffled))
            middle=len(order)//2
            trained,naive,control,half=session(board,[
                dict(lessons=lessons,probes=inputs),dict(probes=inputs),
                dict(lessons=[[inputs[i],wrong[i]] for i in order],probes=inputs),
                dict(lessons=lessons[:middle])])
            resumed,cut=session(board,[
                dict(saved=half["state"],lessons=lessons[middle:],probes=inputs),
                dict(saved=trained["state"],probes=inputs,cut=dict(split=True))])
            assert resumed["state"]==trained["state"] and resumed["tests"]==trained["tests"]
            assert trained["responses"]==half["responses"]+resumed["responses"]
            row=dict(mode=mode,seed=seed,trained=score(trained["tests"]),naive=score(naive["tests"]),
                     shuffled=score(control["tests"]),split=score(cut["tests"]),restart=True)
            report["runs"].append(row)
            print(row,flush=True)
            if seed==11:
                saved=dict(gene=gene,state=trained["state"],box=box)
                dump(out/(mode+".json"),saved)
                if mode=="recall":
                    assert recall(json.loads((out/"recall.json").read_bytes()))==trained["tests"]
                print_actions(out/(mode+".png"),trained["tests"],box)
                print_actions(out/(mode+"-before.png"),naive["tests"],box)
                print_actions(out/(mode+"-shuffled.png"),control["tests"],box)
            dump(out/"score.json",report)


TILES = [[(y+j)*W+x+i for j in range(8) for i in range(8)]
         for y in range(0,H,8) for x in range(0,W,8)]


def assemble(rows):
    actions=[None]*len(GRID)
    for indices,row in zip(TILES,rows,strict=True):
        for i,a in zip(indices,row,strict=True):
            actions[i]=a
    return actions


def sensors(code):
    if code not in ("tiles","tiles-fresh","spot","spot-fresh","spot-half"):
        raise ValueError("Unknown position sensor")
    if code.startswith("tiles"):
        return blank(8,8)
    falloff=2 if code=="spot-half" else .5
    return [[round(math.exp(-falloff*((x*4/7-u)**2+(y*4/7-v)**2)),6)
             for v in range(5) for u in range(5)] for y in range(8) for x in range(8)]


def replay_tiles(saved):
    inputs=sensors(saved["code"])
    board=escher.grow(saved["gene"])
    outputs=session(board,[dict(saved=s,probes=inputs) for s in saved["states"]])
    assert [o["state"] for o in outputs]==saved["states"]
    return assemble([o["tests"] for o in outputs])


def tiles(out,train,labels,box,score,code):
    inputs=sensors(code)
    visible=set(train)
    local=[[j for j,i in enumerate(tile) if i in visible] for tile in TILES]
    constant=[[Counter(labels[tile[j]] for j in keep).most_common(1)[0][0]]*64
              for tile,keep in zip(TILES,local)]
    report=dict(held=len(GRID)-len(train),local_vote=score(assemble(constant)),runs=[])
    for seed in (11,29,47):
        gene=escher.contrast(seed)
        board=escher.grow(gene)
        rng=random.Random(seed)
        jobs=[]
        for tile,keep in zip(TILES,local):
            order=[j for _ in range(3) for j in rng.sample(keep,len(keep))]
            scrambled=dict(zip(keep,rng.sample(keep,len(keep))))
            for ids in [order,[scrambled[i] for i in order]]:
                lessons=[[inputs[j],labels[tile[k]]] for j,k in zip(order,ids)]
                jobs.append(dict(lessons=lessons,probes=inputs))
        outputs=session(board,jobs)
        trained=outputs[::2]
        saved=dict(code=code,gene=gene,box=box,states=[o["state"] for o in trained])
        cut=session(board,[dict(saved=s,probes=inputs,cut=dict(split=True)) for s in saved["states"]])
        rows=[o["tests"] for o in trained]
        actions=assemble(rows)
        if seed==11 and "fresh" not in code:
            dump(out/(code+".json"),saved)
            saved=json.loads((out/(code+".json")).read_bytes())
            print_actions(out/(code+".png"),actions,box)
            print_actions(out/"local-vote.png",assemble(constant),box)
        assert replay_tiles(saved)==actions
        row=dict(seed=seed,trained=score(actions),restart=True,
                 wrong_address=score(assemble(rows[1:]+rows[:1])),
                 split=score(assemble([o["tests"] for o in cut])),
                 shuffled=score(assemble([o["tests"] for o in outputs[1::2]])))
        print(row,flush=True)
        report["runs"].append(row)
        dump(out/(code+"-score.json"),report)


if __name__=="__main__":
    main()
