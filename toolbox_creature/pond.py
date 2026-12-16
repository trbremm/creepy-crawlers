"""Mote's live drawing. Run python -m toolbox_creature.pond from the repository root."""
from collections import deque
from math import cos, sin, hypot
import random
import tkinter as tk
from .creature import GENOME, Mote

PAPER, INK, FAINT = '#f5e8cb', '#452b1c', '#98734c'


def larva(c, x, y, angle, tick):
    # The moving fins illustrate swimming. Only the simulated heading sets direction.
    a,b = cos(angle),sin(angle)
    def p(i,j):
        return x+i*a+j*b, y-i*b+j*a
    def oval(i,j,r,fill):
        u,v=p(i,j)
        c.create_oval(u-r,v-r,u+r,v+r,fill=fill,outline=INK,tags='live')
    for s in (-1,1):
        reach=17+4*sin(tick*.47+s)
        c.create_polygon(p(3,3*s),p(-3,s*reach),p(-21,s*(reach+3)),p(-9,2*s),
                         outline=FAINT,fill='#eddbb7',smooth=True,tags='live')
        for k in range(3):
            c.create_line(p(0,4*s),p(-7-k*3,s*(reach-3*k)),fill=FAINT,tags='live')
    spine=[p(-i*4, i*.7*sin(tick*.4-i*.62)) for i in range(12)]
    c.create_line(spine, width=2, fill=INK,smooth=True,tags='live')
    for i in range(7,0,-1):
        oval(-i*4,i*.7*sin(tick*.4-i*.62),8-i*.8,'#976443')
    oval(4,0,10,'#794425')
    for j in (-5,5):
        oval(9,j,4,PAPER)
        oval(10,j,2,INK)
        c.create_line(p(9,j),p(20,j*2),p(26,j*3),fill=INK,smooth=True,tags='live')
    c.create_line(p(-15,-3),p(-3,-6),p(4,-6),smooth=True,fill=PAPER,tags='live')


class Pond:
    def __init__(self,root):
        root.title('Mote   /   Creepy Crawlers')
        root.configure(bg=PAPER)
        bar=tk.Frame(root,bg=PAPER)
        bar.pack(fill='x',padx=20,pady=12)
        tk.Label(bar,text='Mote',font=('Georgia',23,'bold'),bg=PAPER,fg=INK).pack(side='left')
        tk.Label(bar,text='Drag the light across the water',font=('Segoe UI',11),
                 fg=INK,bg=PAPER).pack(side='left',padx=16)
        for label,fn in [('Reset',self.reset),('Step',self.once),('Pause / play',self.toggle)]:
            tk.Button(bar,text=label,command=fn,bg='#ead5ae',fg=INK,relief='flat',padx=12).pack(side='right',padx=3)
        self.c=tk.Canvas(root,width=840,height=480,bg='#efddba',highlightthickness=0,cursor='crosshair')
        self.c.pack()
        rng=random.Random(3)
        for _ in range(370):
            x,y=rng.randrange(840),rng.randrange(480)
            self.c.create_line(x,y,x+rng.randrange(2,44),y+rng.choice([-1,0,1]),fill='#e8d2aa')
        self.status=tk.Label(root,bg=PAPER,fg=INK,font=('Consolas',11))
        self.status.pack(pady=10)
        for event in ('<Button-1>','<B1-Motion>'):
            self.c.bind(event,self.move)
        root.bind('<space>',self.toggle)
        self.reset()

    def reset(self):
        self.body=Mote(dict(GENOME))
        self.target=(GENOME['target_x'],GENOME['target_y'])
        self.trail=deque(maxlen=140)
        self.n=0
        self.running=True
        self.draw()

    def toggle(self,event=None):
        self.running=not self.running
        self.draw()

    def once(self):
        self.running=False
        self.advance()

    def move(self,event):
        self.target=((event.x-420)/self.scale,(240-event.y)/self.scale)
        self.draw()

    def advance(self):
        self.trail.append((self.body.x,self.body.y))
        self.body.step(self.target)
        self.n+=1
        self.draw()

    def loop(self):
        if self.running:
            self.advance()
        self.c.after(65,self.loop)

    def draw(self):
        c=self.c
        c.delete('live')
        m=self.body
        self.scale=min(100,365/max(.1,abs(m.x),abs(self.target[0])),190/max(.1,abs(m.y),abs(self.target[1])))
        def xy(x,y): return 420+x*self.scale,240-y*self.scale
        for i,(u,v) in enumerate(self.trail):
            if i%2: continue
            x,y=xy(u,v)
            c.create_oval(x-1,y-1,x+1,y+1,outline='#b89265',tags='live')
        x,y=xy(*self.target)
        for r,color in [(24,'#dfba78'),(16,'#cf954a'),(9,'#a24a19')]:
            c.create_oval(x-r,y-r,x+r,y+r,outline=color,fill='#ffdc74' if r==9 else '',tags='live')
        larva(c,*xy(m.x,m.y),m.yaw,self.n)
        d=hypot(m.x-self.target[0],m.y-self.target[1])
        self.status.configure(text=f"{'Swimming' if self.running else 'Paused'}    /    tick {self.n}    /    distance to light {d:.2f}")

if __name__=='__main__':
    root=tk.Tk()
    app=Pond(root)
    app.loop()
    root.mainloop()
