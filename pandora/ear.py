"""Offline phrase matching from 16 kHz signed mono PCM, standard library only."""
import array
import cmath
import math
import sys

RATE = 16000
SIZE = 512
WINDOW = [0.5-0.5*math.cos(2*math.pi*i/399) for i in range(400)]
REVERSE = [int(f"{i:09b}"[::-1], 2) for i in range(SIZE)]
ROOTS = [[cmath.exp(-1j*math.pi*j/n) for j in range(n)] for n in (1,2,4,8,16,32,64,128,256)]
BANDS = [3,6,9,12,16,20,25,31,38,46,56,68,82,99,120,145,176,213,251]


def unit(row):
    norm = math.sqrt(sum(x*x for x in row)) or 1
    return [x/norm for x in row]


def spectrum(frame):
    x = [0j]*SIZE
    for i, win in enumerate(WINDOW):
        x[REVERSE[i]] = (frame[i] - .96*frame[i-1])*win
    for roots in ROOTS:
        n = len(roots)
        for start in range(0,SIZE,2*n):
            for j,r in enumerate(roots):
                k = start+j
                v = x[k+n]*r
                x[k],x[k+n] = x[k]+v,x[k]-v
    power = [abs(z)**2 for z in x[:252]]
    bands = [sum(power[a:b])/(b-a) for a,b in zip(BANDS,BANDS[1:])]
    peak = max(bands) or 1
    logs = [math.log(.001+p/peak) for p in bands]
    mean = sum(logs)/len(logs)
    return unit([v-mean for v in logs])


def features(pcm):
    samples = array.array('h',pcm)
    if sys.byteorder!='little':
        samples.byteswap()
    frames = [samples[i:i+400] for i in range(0,len(samples)-399,320)]
    energy = [sum(x*x for x in f)/400 for f in frames]
    floor = max(80**2,max(energy,default=0)*.001)
    rows = [spectrum(f) for f,e in zip(frames,energy) if e>floor]
    return rows if len(rows)>=6 else []


def distance(a,b):
    if not a or not b or max(len(a),len(b))>2*min(len(a),len(b)):
        return math.inf
    prev = [0]+[math.inf]*len(b)
    for x in a:
        cur = [math.inf]
        for j,y in enumerate(b):
            cost = 1-sum(i*k for i,k in zip(x,y))
            cur.append(cost+min(prev[j],prev[j+1]+.05,cur[j]+.05))
        prev = cur
    return prev[-1]/max(len(a),len(b))


def match(bank, query, metric=distance):
    scores = {}
    for item in bank:
        label = item['text']
        scores[label] = min(scores.get(label,math.inf),metric(query,item['frames']))
    ranked = sorted((v,k) for k,v in scores.items())
    if not ranked or ranked[0][0]>.30:
        return None
    if len(ranked)>1 and ranked[1][0]-ranked[0][0]<.035:
        return None
    return ranked[0][1] or None
