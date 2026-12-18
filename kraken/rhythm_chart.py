"""Plot measured changes across the three paired 56-second swims."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

root=Path(sys.argv[1])
load=lambda name:json.loads((root/name).read_bytes())
rows=load('report.json')
canvas=Image.new('RGB',(800,1040),'#071929')
d=ImageDraw.Draw(canvas)
mint,orange,blue,white,soft='#6ce7ce','#ffb77d','#a9bbff','#eff7ff','#b3ccdc'
def label(x,y,s,n,color=white):
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n)
    d.text((x,y),s,font=font,fill=color,anchor='lm')
label(38,59,'How much room is left to learn?',44)
label(40,127,'Cells at the plastic limit   /   mean of 3 swims',29,soft)
for tick in [0,64,128,192,256]:
    y=527-tick*1.25
    d.line((105,y,740,y),fill='#24415a',width=2)
    label(36,y,str(tick),24,soft)
for t in [1,14,28,42,56]:
    label(92+11.5*(t-1),560,str(t)+'s',22,soft)
groups=[('noCredit','Exploration alone',orange),('live','Learning while swimming',mint),
        ('readOnly','Fresh copy with learned weights',blue)]
for j,(key,name,col) in enumerate(groups):
    series=np.mean([[r['sat'] for r in load(key+str(i)+'.json')['stats']] for i in range(3)],axis=0)
    pts=[(105+11.5*t,527-v*1.25) for t,v in enumerate(series)]
    d.line(pts,fill=col,width=6)
    y=735+86*j
    label(40,y,name,28,col)
    vals=[r['writable'][0] for r in rows if r['mode']==key]
    label(555,y,f'{min(vals)} to {max(vals)}',30,col)
label(38,647,'Cells still able to retain either sign',36)
label(40,990,'Two separate tests per cell   /   256 cells per swim',26,soft)
canvas.save(root/'capacity.png')
