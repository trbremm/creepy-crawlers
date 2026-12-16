"""Independent checks for Mote. Run python -m toolbox_creature.check."""
from math import hypot, degrees, cos, sin, tau
from .creature import Mote, GENOME


def trial(target, cut):
    m=Mote(cut=cut)
    ds=[]
    for _ in range(80):
        m.step(target)
        ds.append(hypot(m.x-target[0],m.y-target[1]))
    return min(ds),ds.index(min(ds))+1,ds[-1]


def viewer():
    import tkinter as tk
    from .pond import Pond
    root=tk.Tk()
    root.attributes('-alpha',0)
    try:
        app=Pond(root)
        root.update()
        for y in [100,380]:
            app.reset()
            app.toggle()
            app.c.event_generate('<Button-1>',x=540,y=y)
            root.update()
            assert app.target==(1.2,(240-y)/100)
            app.once()
            first=app.body.yaw
            for _ in range(4): app.once()
            print('Light',app.target,'yaw at 1 and 5',degrees(first),degrees(app.body.yaw))
            assert app.body.yaw*(240-y)>0
            app.c.event_generate('<B1-Motion>',x=540,y=480-y)
            assert app.target==(1.2,(y-240)/100)
            for _ in range(12): app.once()
            print('After switching sides',degrees(app.body.yaw))
            assert app.body.yaw*(240-y)<0
    finally:
        root.destroy()


if __name__=='__main__':
    target=(GENOME['target_x'],GENOME['target_y'])
    for cut in [False,True]:
        print('Cut',cut,'closest, tick, final',trial(target,cut))
    pairs=[[trial((2*cos(i*tau/16),2*sin(i*tau/16)),cut) for cut in (False,True)] for i in range(16)]
    print('Closer minimum',sum(a[0]<b[0] for a,b in pairs),'closer final',sum(a[2]<b[2] for a,b in pairs))
    print('Within 0.2',*[sum(p[j][0]<.2 for p in pairs) for j in (0,1)])
    viewer()
