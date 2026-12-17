"""Reusable SVG pens. Geometry depends on three motor names only."""
from math import cos, sin, pi
from random import Random

INK, PALE, HIDE, RED, BLUE = "#482713", "#f7e6be", "#c08b54", "#b6512b", "#789a99"


def path(d, w=1.6, fill="none", stroke=INK, extra=""):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" {extra}/>'


def oval(x,y,a,b=None,fill=HIDE,w=1.6):
    return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b or a}" fill="{fill}" stroke-width="{w}"/>'


def group(x,y,s,body,ang=0):
    return f'<g transform="translate({x} {y}) rotate({ang}) scale({s})">{body}</g>'


def dot(x,y,r=1.7):
    return oval(x,y,r,fill=INK,w=0)


def eye(x,y,r=3):
    return dot(x,y,r)+oval(x+.3*r,y-.32*r,.32*r,fill=PALE,w=0)


def ball(x,y,r,fill=HIDE):
    return (oval(x,y,r,fill=fill)+path(f'M{x-r*.77:.1f} {y} q1 {-r*.64:.1f} {r*.66:.1f} {-r*.76:.1f}',2,'none',PALE)
            +shade(x,y,r,r))


def shade(x,y,a,b):
    rng = Random(82)
    marks = []
    for _ in range(int(a*b*.24)):
        t = rng.uniform(-.3,2.4)
        scale = .94-rng.random()**2*.46
        marks.append(f'M{x+a*scale*cos(t):.1f} {y+b*scale*sin(t):.1f}l.4 .3')
    return path(''.join(marks),.9,extra='opacity=".58"')


def tube(d,w=4):
    return path(d,w)+path(d,w-2,stroke=PALE)


def wing():
    return (path('M0 0C-22 -8 -57 -31 -52 -41S-8 -30 0 0Z',1.4,'#ecd9ae')
            +path('M-3 -3Q-23 -26 -51 -39M-26 -21l-10 2m4 -7 1 -10m-13 3 -5 1',.85))


def fly():
    legs = ''.join(path(f'M{x} 4l{dx} 14 {dx+6} {dy}h5',1.7)
                   for x,dx,dy in [(-8,-18,8),(2,-5,15),(10,15,-5)])
    return (legs+group(3,-3,.80,wing(),26)+oval(-16,1,22,10,HIDE)
            +path('M-30 -6q7 8 0 14m9 -16q7 9 0 18m10 -19q6 10 0 19',2.4)
            +ball(3,-2,12)+group(1,-6,1,wing(),-9)+ball(20,-3,10,RED)
            +eye(23,-5,6)+path('M26 -9l8 -9m-6 10 11 -3M28 0l10 5 3 -3'))


def fish():
    return (path('M-24 0Q-48 -18 -54 -14Q-47 -1 -55 15Q-40 12 -24 0M-16 -9Q-10 -31 15 -13M-7 12l18 11 4 -14',1.7,HIDE)
            +path('M-47 -8l19 8 -19 8M-10 -15l4 -5m3 4 3 -4',1)
            +path('M-35 0Q2 -36 38 0Q8 31 -35 0Z',2,'#d7ad70')+shade(1,0,31,15)
            +path('M18 -11Q8 0 19 11M32 2l6 -2M9 2l-15 9 6 -10',1.5)
            +''.join(path(f'M{x} {y}q-5 3 0 6',.8) for x in range(-16,11,7) for y in (-7,0))
            +eye(24,-3,3.8))


def spider():
    legs = ''
    for sign in (-1,1):
        for i in range(4):
            x = -24+18*i
            y = sign*(30+9*(i%2))
            legs += tube(f'M0 0L{x} {y}l{x//2+2} {-sign*18}',3.4)+dot(x,y,2.2)
    return legs+oval(-13,0,17,14,HIDE)+shade(-13,0,17,14)+path('M-25 0h22m-13 -10v20',3)+ball(8,0,10)+eye(13,-4)+eye(13,4)


def bug(bend=False):
    s=''
    for i in range(7):
        x,y = 12*i-36, (i-3)**2*2-12 if bend else 0
        s += group(x,y,1,path('M0 0l-7 18 -6 3M1 0l6 19 5 2',1.8)+ball(0,0,10), (i-3)*12 if bend else 0)
    return s+group(36,y,1,eye(5,-3)+path('M4 -7q14 -21 27 -14M7 -5q17 -12 29 -6'))


def shell():
    return (''.join(tube(f'M{x} 7l-6 16 -5 3',3) for x in range(-30,36,10))
            +path('M-41 10C-34 -33 29 -31 42 8Q0 21 -41 10Z',2,HIDE)
            +''.join(path(f'M{x} {int(-20+x*x*.012)}q10 16 1 {int(34-x*x*.015)}',1.5) for x in range(-30,31,10))
            +shade(1,0,38,13)+eye(34,2)+path('M37 -3l15 -10 8 3M39 1l17 -4'))


def hopper():
    return (path('M-32 6L-49 14 -14 10M13 0l12 22 9 1M9 0l-2 23 10 0',2)
            +path('M-43 7Q-8 -12 22 -5L18 6Z',2,HIDE)+ball(23,-2,9)+eye(26,-5)
            +tube('M4 3L-23 -26 -38 22 -49 22',4)+path('M24 -8q8 -21 28 -21m-32 19 15 -22'))


def octopus():
    arms = ''
    for i in range(8):
        arms += group(0,0,1,tube('M0 0Q19 -12 27 2T46 6Q53 -3 44 -4',5),45*i)
    return arms+oval(0,-7,18,22,HIDE)+shade(0,-7,18,22)+eye(-7,1,4)+eye(7,1,4)


def sphere():
    return (ball(0,0,29,'#e5bf85')+oval(0,0,22,22,'none',1)+path('M-25 -10Q0 1 25 -10M-22 13Q0 21 22 13',1.4)
            +tube('M-12 -4L0 -16 13 -4 0 10Z',3)+ball(0,-4,6,RED)+dot(-12,-4,3)+dot(13,-4,3))


def web():
    def point(i,r):
        return f'{r*cos(i*pi/5):.1f} {r*sin(i*pi/5):.1f}'
    spokes=''.join('M0 0L'+point(i,56) for i in range(10))
    rings=''.join('M'+point(0,r)+''.join('Q'+point(i+.5,.77*r)+' '+point(i+1,r) for i in range(10)) for r in range(9,53,8))
    return path(spokes+ rings,1.1,stroke='#86502d')


def lamp():
    return (path('M0 12v23m-12 0h24',3)+ball(0,0,12,'#eca044')
            +''.join(group(0,0,1,path('M17 0h7',2,stroke=RED),i*36) for i in range(10)))


def waves():
    return ''.join(path(f'M{x} {-y}q{y} {y} 0 {2*y}',2,stroke=RED) for x,y in [(0,8),(7,14),(15,21)])


def ground():
    return (path('M9 99Q74 96 123 99T231 98',1.3)+
            ''.join(path(f'M{i} {102+i%3}l{4+i%7} -1',.8) for i in range(17,222,14)))
