"""Plot measured HighLife cells in a GIF. Requires Pillow and Node 22."""
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
raw = (Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else
       subprocess.check_output(["node", str(HERE / "memory.cjs"), "1101", "frames"]))
boards = json.loads(raw)


def font(size, bold=False):
    for name in (("segoeuib", "DejaVuSans-Bold") if bold else ("segoeui", "DejaVuSans")):
        try:
            return ImageFont.truetype(name+".ttf", size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


title, heading, body, small = font(28, True), font(21, True), font(18), font(16)
paper, white, grey = "#101921", "#F2F1E9", "#A9BCC6"


def frame(t):
    im = Image.new("RGB", (872, 592), paper)
    d = ImageDraw.Draw(im)
    d.text((32, 15), "HighLife   /   One pulse, two ring sizes", font=title, fill=white)
    d.text((840, 35), f"Tick  {t:03d} / 192", anchor="rm", font=heading, fill=white)
    d.line((32, 62, 840, 62), fill="#3E505A", width=2)
    d.line((32, 62, 32+808*t//192, 62), fill=white, width=2)
    for k, (n, color) in enumerate(((3, "#6EE5C1"), (4, "#FFB678"))):
        board = boards[k][t]
        x, y, pitch = 32+424*k, 118, 24//n
        side = 16*n
        d.text((x, 78), f"{n} positions", fill=color, font=heading)
        d.text((x+384, 95), f"{side} x {side} cells", anchor="rm", fill=grey, font=small)
        d.rectangle((x, y, x+384, y+384), fill="#081016", outline="#445967")
        for j in range(1, n):
            a = 16*pitch*j
            d.line((x+a, y, x+a, y+384), fill="#23323D")
            d.line((x, y+a, x+384, y+a), fill="#23323D")
        for p in board["cells"]:
            i, j = x+p%side*pitch, y+p//side*pitch
            d.rectangle((i+1, j+1, i+pitch-1, j+pitch-1), fill=color)
        label = board["state"]
        d.text((x, 511), "Readout   "+("  ".join(label) if label else "in motion"),
               font=heading, fill=color)
        d.text((x+384, 528), f"{len(board['cells'])} live", anchor="rm", fill=white, font=body)
    d.text((32, 551), "Both boards wrap at the edges. Read the diagonal every 96 ticks.", fill=grey, font=body)
    return im


ticks = range(193)
frames = [frame(t) for t in ticks]
frames[0].save(HERE / "memory.gif", save_all=True, append_images=frames[1:], loop=0,
               duration=[3000 if t == 192 else 1800 if t % 96 == 0 else 50 for t in ticks],
               disposal=1, optimize=True)
