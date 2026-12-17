"""Separate growth contracts for the mark organ and the picture description."""
import math
from . import voice, cajal

MARKS = ("line","bow","loop","wave")
INK = ("burn","honey","rust","paper","sage","ash","air")


def write(seed=11):
    cajal.write(seed)
    return dict(format="escher-marks-v1",seed=seed,lattice=voice.write("spark"),
                duration=32,clock=6,output_ticks=3,gear=4,ridge=.0001,amplitude=.01,initial=.003)


def grow(gene):
    expected=write(gene["seed"])
    if cajal.canonical(gene)!=cajal.canonical(expected):
        raise ValueError("Invalid mark genome")
    return dict(gene=expected,tissue=voice.grow(expected["lattice"])["voice"],
                receptors=list(range(24)),sites=list(range(100,124)))


def compose(a,b):
    # SVG order, with the right transform applied first.
    u,v,w,z,x,y=a
    i,j,k,l,p,q=b
    return (u*i+w*j,v*i+z*j,u*k+w*l,v*k+z*l,u*p+w*q+x,v*p+z*q+y)


def frame(x,y,sx,sy,angle):
    c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return c*sx,s*sx,-s*sy,c*sy,x,y


def require(ok):
    if not ok:
        raise ValueError("Invalid drawing DNA")


def vector(values,n):
    require(type(values) is list and len(values)==n and
            all(type(v) in (float,int) and math.isfinite(v) and abs(v)<=720 for v in values))
    return values


def expand(card):
    require(set(card)=={"format","root","forms"} and card["format"]=="drawing-v1")
    forms=card["forms"]
    require(type(forms) is dict and 1<=len(forms)<=48)
    require(all(k.isidentifier() and k not in MARKS for k in forms))
    commands=[]
    used=set()
    visits=0

    def visit(name,parent,stack):
        nonlocal visits
        require(name in forms and name not in stack and len(stack)<9)
        used.add(name)
        rows=forms[name]
        require(type(rows) is list and 0<len(rows)<=64)
        for row in rows:
            require(type(row) is list and 6<=len(row)<=9)
            child,x,y,sx,sy,angle=row[:6]
            vector(row[1:6],5)
            require(type(child) is str and sx!=0 and sy!=0)
            copies=row[6] if len(row)>6 else [1,0,0,0]
            count,dx,dy,turn=vector(copies,4)
            require(type(count) is int and 1<=count<=32)
            for i in range(count):
                visits+=1
                require(visits<=1024)
                transform=compose(parent,frame(x+i*dx,y+i*dy,sx,sy,angle+i*turn))
                require(all(abs(v)<=1000 for v in transform))
                if child in forms:
                    require(len(row)<=7)
                    visit(child,transform,stack+(name,))
                    continue
                require(child in MARKS)
                width=row[7] if len(row)>7 else 1.5
                fill=row[8] if len(row)>8 else "air"
                require(type(width) in (int,float) and .1<=width<=8 and fill in INK)
                require(fill=="air" or child=="loop")
                commands.append(dict(form=name,cue=MARKS.index(child),matrix=transform,width=width,fill=fill))
    visit(card["root"],frame(0,0,1,1,0),())
    require(used==set(forms))
    return commands
