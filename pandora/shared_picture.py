"""One school, one frozen checkpoint, two independent directions."""
import json
from pathlib import Path
import re
import struct
import subprocess
import zlib


ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/"escher/shared"
FILES = ["pandora/shared_picture.mjs","volumes/shared_picture.mjs","volumes/voice.mjs"]
ANIMALS = ("puppy","dog","cat","rabbit")
FRAMES = ("","red","blue")
DOTS = ("","left","right")
SIZE = 80


def session(gene, op, items, saved=None, mode="live", split=False, exchange=False):
    from mendel import shared_picture as dna
    from .escher_school import node_env
    board = dna.grow(gene)
    files = FILES + (["volumes/development.mjs"] if "development" in gene else [])
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in files],FILES[0]]
    packet = dict(board=board, op=op, items=items, saved=saved, mode=mode,
                  split=split, exchange=exchange)
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, env=node_env(),
                      input=json.dumps(packet, allow_nan=False).encode(), timeout=180))


def caption(ports):
    if None in ports:
        return "Unresolved."
    i,j,k = ports[:3]
    who = "An empty scene" if i==4 else "A "+ANIMALS[i]
    if len(ports)==4:
        who += " on green" if ports[3] else " on white"
    return (who+(" in a "+FRAMES[j]+" frame" if j else "")+
            (" with a dot on the "+DOTS[k] if k else "")+".")


def parse(text):
    # Finite external transducer. No mapping from role words to pixel addresses.
    match = re.fullmatch(r"(?:draw )?(?:a )?(\w+)(?: in a (\w+) frame)?"
                         r"(?: with a dot on the (\w+))?\.?", text.strip().lower())
    if not match:
        raise ValueError("Try 'Draw a puppy in a blue frame with a dot on the right.'")
    return [v.index(word or "") for v,word in zip((ANIMALS,FRAMES,DOTS),match.groups())]


def png(rgb):
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    width = 3*SIZE
    pixels = b"".join(b"\0"+bytes(rgb[i:i+width]) for i in range(0,len(rgb),width))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",SIZE,SIZE,8,2,0,0,0))
            +chunk(b"IDAT",zlib.compress(pixels,9))+chunk(b"IEND",b""))


def read_png(path):
    # Only the school's own RGB, unfiltered, single-chunk encoding.
    raw = path.read_bytes()
    if len(raw)>30000 or raw[37:41]!=b"IDAT":
        raise ValueError("Expected an 80x80 school PNG")
    size = SIZE*(3*SIZE+1)
    data = zlib.decompressobj().decompress(raw[41:-16], size+1)
    rgb = [v for i,v in enumerate(data) if i%(3*SIZE+1)]
    if (len(data)!=size or len(rgb)!=SIZE*SIZE*3 or
            any(data[i] for i in range(0,len(data),3*SIZE+1)) or
            raw[:33]!=png(rgb)[:33] or raw[-12:]!=png(rgb)[-12:] or
            int.from_bytes(raw[33:37],"big")!=len(raw)-57 or
            zlib.crc32(raw[37:-16])!=int.from_bytes(raw[-16:-12],"big")):
        raise ValueError("Expected the school PNG encoding")
    return rgb


def main(args):
    if args.school:
        from .shared_school import run
        return run(args.school)
    state = json.loads(args.pupil.read_bytes())
    if args.draw:
        if not args.output or args.output.exists():
            raise ValueError("Supply a fresh --output PNG")
        prompt = args.draw.strip().lower()
        extended = len(state["gene"]["slots"])==4
        if extended:
            found = re.search(r" on (green|white)\b",prompt)
            if not found:
                raise ValueError("This pupil needs 'on green' or 'on white' after the subject")
            prompt = prompt[:found.start()]+prompt[found.end():]
        ports = parse(prompt)
        if extended:
            ports.append(int(found[1]=="green"))
        rgb, = session(state["gene"],"draw",[ports],state["saved"])
        with args.output.open("xb") as file:
            file.write(png(rgb))
    path = args.output if args.draw else args.describe
    result, = session(state["gene"],"describe",[read_png(path)],state["saved"])
    print(caption(result["ports"]))
