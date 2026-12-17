"""Raster mechanics for learned strokes. Local pigment runs in the isolated worker."""
import math
import struct
import zlib
from .marks import COLORS

W,H=120,60
PAPER="#f6e5c4"


def boundary(command,points):
    a,b,c,d,e,f=command["matrix"]
    return [(a*x+c*y+e,b*x+d*y+f) for x,y in points]


def fit(card,commands,marks):
    # Fit by measured pen excursions. Preserve aspect ratio and leave a margin.
    from mendel import drawing
    points=[p for cmd,stroke in zip(commands,marks,strict=True) for p in boundary(cmd,stroke)]
    x,y=zip(*points)
    scale=min((W-10)/(max(x)-min(x)),(H-10)/(max(y)-min(y)))
    tx=(W-scale*(max(x)+min(x)))/2
    ty=(H-scale*(max(y)+min(y)))/2
    card["forms"]["page"]=[[card["root"],tx,ty,scale,scale,0]]
    card["root"]="page"
    return drawing.expand(card)


def raster(commands,marks):
    entries=[]
    layers=[]
    for cmd,stroke in zip(commands,marks,strict=True):
        points=boundary(cmd,stroke)
        pixels=set()
        for (x,y),(xx,yy) in zip(points,points[1:]):
            n=max(1,math.ceil(2*max(abs(xx-x),abs(yy-y))))
            for t in range(n+1):
                i,j=round(x+(xx-x)*t/n),round(y+(yy-y)*t/n)
                if not (1<=i<W-1 and 1<=j<H-1):
                    raise ValueError("Stroke outside paper")
                pixels.add(i+j*W)
        layer=None
        if cmd["fill"]!="air":
            x,y=points[0]
            xx,yy=points[len(points)//2]
            seed=round((x+xx)/2)+W*round((y+yy)/2)
            if seed not in pixels:
                layer=len(layers)
                layers.append(dict(w=W,h=H,seed=seed,walls=sorted(pixels)))
        entries.append((cmd,pixels,layer))
    return entries,layers


def tint(hexcode,delta):
    return "#"+"".join(f"{max(0,min(255,int(hexcode[i:i+2],16)+delta)):02x}" for i in (1,3,5))


def composite(entries,results,tick=None):
    board=[None]*(W*H)
    for cmd,pixels,layer in entries:
        colour=COLORS[cmd["fill"]]
        if layer is not None:
            result=results[layer]
            if result["leak"]:
                raise ValueError(f"Open boundary at stroke layer {layer}")
            for step in result["history"][:None if tick is None else tick+1]:
                for i,shade in step:
                    delta={1:0,2:-13,3:9}[shade]
                    if i-W in pixels or i-1 in pixels: delta+=20
                    if i+W in pixels or i+1 in pixels: delta-=26
                    board[i]=tint(colour,delta)
        for i in pixels:
            ink=COLORS["burn"]
            if cmd["fill"]!="air" and cmd["width"]<.5:
                ink=colour
            board[i]=ink
            if cmd["width"]>=3.5:
                board[i+1]=board[i+W]=ink
    return board


def chunk(tag,body):
    return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body))


def encode(path,frames,width,height,count,scale):
    w,h=width*scale,height*scale
    header=struct.pack(">IIBBBBB",w,h,8,6,0,0,0)
    data=[bytes.fromhex("89504e470d0a1a0a"),chunk(b"IHDR",header)]
    if count>1:
        data.append(chunk(b"acTL",struct.pack(">II",count,0)))
    seq=0
    for i,frame in enumerate(frames):
        if count>1:
            delay=1400 if i==count-1 else 600 if i==0 else 95
            data.append(chunk(b"fcTL",struct.pack(">IIIIIHHBB",seq,w,h,0,0,delay,1000,0,0)))
            seq+=1
        raw=b"".join((bytes(1)+b"".join((bytes.fromhex(c[1:]+"ff") if c else bytes(4))*scale
                                        for c in row))*scale for row in frame)
        if i==0:
            data.append(chunk(b"IDAT",zlib.compress(raw)))
        else:
            data.append(chunk(b"fdAT",struct.pack(">I",seq)+zlib.compress(raw)))
            seq+=1
    path.write_bytes(b"".join(data)+chunk(b"IEND",b""))


def png(path,rows,scale=1):
    encode(path,[rows],len(rows[0]),len(rows),1,scale)


def replay(path,entries,results):
    steps=max((len(r["history"]) for r in results),default=1)
    frames=(rows([c or PAPER for c in composite(entries,results,t)]) for t in range(steps))
    encode(path,frames,W,H,steps,5)


def rows(board):
    return [board[i:i+W] for i in range(0,len(board),W)]


def card(board):
    rects=[]
    for y,row in enumerate(rows(board)):
        i=0
        while i<W:
            j=i+1
            while j<W and row[j]==row[i]:
                j+=1
            if row[i]:
                rects.append(f'<rect x="{i}" y="{y}" width="{j-i}" height="1" fill="{row[i]}"/>')
            i=j
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120" viewBox="0 0 120 60" '
            f'shape-rendering="crispEdges"><rect width="120" height="60" fill="{PAPER}"/>'
            +"".join(rects)+"</svg>\n")


def gallery(boards,columns=2):
    result=[]
    gap=3
    for i in range(0,len(boards),columns):
        cells=boards[i:i+columns]
        border=["#3c271c"]*(columns*(W+gap)+gap)
        result.extend([border]*gap)
        for y in range(H):
            row=border.copy()
            for j,board in enumerate(cells):
                start=gap+j*(W+gap)
                row[start:start+W]=[c or PAPER for c in board[y*W:(y+1)*W]]
            result.append(row)
    result.extend([border]*gap)
    return result
