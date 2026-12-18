"""Coalesce Escher frames. One outstanding SDK transaction per animal."""
from concurrent.futures import ThreadPoolExecutor
import time


def strokes(line,color):
    """Use one native line when possible, rasterize arbitrary slopes."""
    x,y,u,v=line
    dx,dy=u-x,v-y
    n=max(abs(dx),abs(dy))
    if n and (not dx or not dy or abs(dx)==abs(dy)):
        yield 61,[*line,*color]
    else:
        for i in range(n+1):
            yield 45,[x+round(dx*i/(n or 1)),y+round(dy*i/(n or 1)),*color]


def write(toy,ink):
    rgb,line,color=ink['rgb'],ink['line'],ink['color']
    for data,size,high in ((rgb,6,255),(line,4,7),(color,3,255)):
        if len(data)!=size or any(type(v)!=int or not 0<=v<=high for v in data):
            raise ValueError('Invalid light packet')
    if hasattr(toy,'draw_compressed_frame_player_line'):
        from spherov2.commands.io import IO
        from spherov2.controls.v2 import Processors
        def send(cmd,proc,data):
            toy._execute(IO._encode(toy,cmd,proc,data)).check_error()
        send(28,Processors.PRIMARY,[63,*rgb])
        send(47,Processors.SECONDARY,[0,0,0])
        if any(color):
            for cmd,data in strokes(line,color):
                send(cmd,Processors.SECONDARY,data)
            if ink.get('id') and line[:2]!=line[2:]:
                send(45,Processors.SECONDARY,[*line[2:],*rgb[:3]])
        return ink
    from spherov2.commands.sphero import Sphero
    for cmd,data in ((32,rgb[:3]),(33,rgb[5:])):
        toy._execute(Sphero._encode(toy,cmd,None,data)).check_error()
    return dict(id=ink.get('id'),rgb=[*rgb[:3],0,0,rgb[5]])


class Lamps:
    def __init__(self,toy):
        self.toy=toy
        self.pool=ThreadPoolExecutor(max_workers=1)
        self.job=self.request=self.applied=None
        self.next=0.
        self.error=None

    def update(self,ink,moving):
        if self.job and self.job.done():
            job,self.job=self.job,None
            try:
                self.applied=job.result()
                self.error=None
            except TimeoutError:
                raise
            except Exception as exc:
                self.error=type(exc).__name__
                self.request=None
        now=time.monotonic()
        if not moving and not self.job and ink!=self.request and now>=self.next:
            self.job=self.pool.submit(write,self.toy,ink)
            self.next=now+.36
            self.request=ink
        return dict(applied=self.applied,error=self.error)

    def close(self,clear):
        self.pool.shutdown(wait=True,cancel_futures=True)
        if clear and self.request:
            write(self.toy,dict(rgb=[0]*6,line=[0]*4,color=[0]*3))
