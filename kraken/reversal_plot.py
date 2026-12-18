"""Plot isolated paired phase assays and the matched body test."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

folder = Path(sys.argv[1])
read = lambda file: json.loads((folder/file).read_bytes())
data = read("summary.json")
histories = [r for i in range(3) for r in read(f"life{i}.json")]
im = Image.new("RGB",(900,1160),"#091b2b")
draw = ImageDraw.Draw(im)
white, grey, mint, gold = "#edf8ff","#acc4d7","#62e7c8","#ffb371"


def text(x,y,s,size=26,color=white,bold=False,anchor="lm"):
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if bold else "")+".ttf",size)
    draw.text((x,y),s,font=font,fill=color,anchor=anchor)


text(42,59,"How fast can he change his mind?",43,white,True)
text(44,119,"Six swims   /   a flash after each lesson   /   no reset",27,grey)
text(44,190,"Which timing rule does the gland favour?",32,white,True)
x = lambda i: 139+i*36
for a,b,title,color in [(0,4,"First rule",mint),(4,12,"Reversed",gold),(12,20,"First rule again",mint)]:
    left,right=x(a)-18,x(b)-18
    draw.rectangle((left,241,right-2,294),fill="#193d48" if color==mint else "#48362b")
    text((left+right)/2,266,title,24,color,True,"mm")
    if a:
        draw.line((left,295,left,589),"#658195",2)
for y,title in [(345,"First"),(442,"Mixed"),(539,"Reverse")]:
    text(18,y,title,23,grey)
    draw.line((122,y,839,y),"#345066",2)
points=[]
for k in range(20):
    votes=[h["initial"]*(1 if p["age"]%2==0 else -1)*(1 if p["level"]>.96 else -1)
           for h in histories for p in h["history"][k]["probes"]]
    points.append((x(k),442-97*sum(votes)/len(votes)))
draw.line(points,white,5)
for k,(u,v) in enumerate(points):
    draw.ellipse((u-8,v-8,u+8,v+8),fill=mint if v<442 else gold if v>442 else white)
    if k in [0,3,7,11,15,19]:
        text(u,595,str(k+1),23,grey,anchor="mm")
text(44,660,"Each dot combines both pulse phases after a lesson.",26,grey)
text(44,750,"Correct reaches held for half a second",32,white,True)
text(44,810,"Lesson",25,grey)
text(212,810,"Unaided",25,grey)
text(534,810,"Energy added",25,grey)
for i,n in enumerate(["12","20","wait"]):
    y = 870+64*i
    text(44,y, n if n!="wait" else "+8 s",29,white,True)
    for j,key in enumerate(["live","supported"]):
        u=212+322*j
        score=data["contacts"]["extended"][n][key]["held"]
        draw.rounded_rectangle((u,y-11,u+182,y+11),6,fill="#31485b")
        if score:
            draw.rounded_rectangle((u,y-11,u+182*score/24,y+11),6,fill=[gold,mint][j])
        text(u+196,y,f"{score}/24",27)
text(44,1092,"Energy was added only at the offer in a separate replay.",26,grey)
im.save(folder/"reversal.png")
