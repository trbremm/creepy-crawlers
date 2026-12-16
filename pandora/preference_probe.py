"""Offline coordinate intervention. No live board or stored memory is modified."""
from .effort import prepare, worker, math, ROOT, read_state
from .births import inputs, measure
from copy import deepcopy
import random


def relabel(board, order, canonical):
    copy=deepcopy(board)
    for i,j in enumerate(order):
        copy['geometry']['xyz'][j]=board['geometry']['xyz'][i]
    for bond in copy['bonds']:
        ends=[order[i] for i in bond[:2]]
        bond[:2]=sorted(ends) if canonical else ends
    return copy


def vector(b,sign):
    xyz=b['geometry']['xyz']
    return [sum(s*(xyz[j][d]-xyz[i][d])/length for s,(i,j,length) in zip(sign,b['bonds'])) for d in (0,1)]


def main():
    p=ROOT/'frankenbolt-effort'
    boards,parent=prepare(p)
    b=boards[0]
    idx=list(range(len(b['geometry']['xyz'])))
    neutral=[1]*len(b['bonds'])
    with worker('effort') as run:
        def probe(board,sign=neutral,**cut):
            state=dict(time=None,light=None,bend=[0]*len(sign),familiar=[0]*len(sign),
                       activity=[0]*board['part']['weights']['n'],
                       seams=dict(sign=sign,load=[0]*len(sign),count=0))
            r=run(board,state,inputs(0,40),rings=True,freeze=True,**cut)
            x,y=vector(board,sign)
            last=r['rows'][-1]
            return [round(math.hypot(x,y),3),round(-math.degrees(math.atan2(y,x))%360,2),
                    measure(last)[:2],round(last['speed'],5)]
        print('norm, predicted bearing, motor + heading, speed')
        print('default',probe(b),'drive cut',probe(b,drive=True))
        print('reverse labels',probe(relabel(b,idx[::-1],False)))
        print('reverse + sort',probe(relabel(b,idx[::-1],True)))
        print('box signs',probe(b,parent['state']['seams']['sign']))
        for k in (48,78):
            signs=parent['state']['seams']['sign'].copy()
            assert signs[k]==-1
            signs[k]=1
            print('restore',k,probe(b,signs))
        for i,board in enumerate(boards,1):
            signs=read_state(p/f'run-{i}/window-01.json',board)['state']['seams']['sign']
            print(i,probe(b,signs))
        rng=random.Random(1612)
        original=probe(b)
        for i in range(8):
            rng.shuffle(idx)
            assert probe(relabel(b,idx,False))==original
            print('sorted',i,probe(relabel(b,idx,True)))


if __name__=='__main__':main()
