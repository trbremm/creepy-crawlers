"""Two complete Compass copies and a common middle plane."""
from . import value


def write():
    return dict(format='compass-pair-1',body=value.write('bolt-compass'),
                orientation=[1,-1],rate=.32,retention=.85,ports=[0,4,12,20,24])


def grow(card):
    if card.get('format')=='compass-persistence-1' and card==persistence():
        base=grow(card['parent'])
        base['body']['ears']['returns'].update(card['read'])
        return base
    if card.get('format')=='compass-tide-1' and card==tide():
        base=grow(card['parent'])
        base['body']['ears']['returns'].update(card['read'])
        return base
    if card.get('format')=='compass-return-1' and card==returns():
        base=grow(card['parent'])
        base['body']['ears']['returns']=dict(card['read'],mesh=dict(base['bridge'],ports=[],substeps=2))
        return base
    if card.get('format')=='compass-change-1' and card==context():
        base=grow(card['parent'])
        # Signed deviations, delay, two coincidence contacts and tonic pore.
        def link(source,gate=-1):
            return {'from':source,'gate':gate,'gain':1.,'sensitivity':1.}
        sites=[dict(leak=0.,edges=edges) for edges in
               ([],[link(0)],[link(0,0)],[link(0,1)],[],[link(1,1)])]
        base['body']['ears']['context']=dict(card['read'],sites=sites,
            mesh=dict(base['bridge'],ports=[],substeps=2))
        return base
    if card.get('format')=='compass-long-1' and card==prolonged():
        base=grow(card['parent'])
        base['body']['ears']['night']['long']=card['long']
        return base
    if card.get('format')=='compass-priority-1' and card==priority():
        base=grow(card['parent'])
        night=base['body']['ears']['night']
        night['priority']=dict(card['plasticity'],mesh=dict(base['bridge'],ports=[],substeps=3))
        return base
    if card.get('format')=='compass-lifetime-2' and card==lifetime():
        base=grow(card['parent'])
        gene=card['night']
        # A local pressure valve underneath each of the 16 Chorus cells.
        # Four outcome terminals and a release terminal per cell.
        sites=[]
        for i in range(16):
            for k in range(5):
                sites.append(dict(leak=gene['retention'],edges=[]))
        for i in range(16):
            for k in range(4):
                sites.append(dict(leak=0,edges=[{'from':5*i+k,'gain':1,
                    'gate':5*i+4,'sensitivity':gene['sensitivity']}]))
        base['body']['ears']['night']=dict(gene,sites=sites)
        return base
    if card==cord():
        base=grow(card['parent'])
        return dict(base,cord={k:v for k,v in card.items() if k!='parent'})
    if card!=write():
        raise ValueError('Invalid hemisphere card')
    board=value.grow(card['body'])
    return dict(body=board,orientation=card['orientation'],rate=card['rate'],
                retention=card['retention'],
                ports=card['ports'],bridge=dict(board['ink']['tissue'],substeps=4))


def cord():
    return dict(format='compass-cord-1',parent=write(),return_gain=.12,learn=.24,
                contacts=[[1.2]*3+[.8]*3,[.8]*3+[1.2]*3],
                choice=[0,12,24],motor=[0,24],sense=[0,4,10,14,20,24])


def lifetime():
    return dict(format='compass-lifetime-2',parent=cord(),
                night=dict(retention=.985,sensitivity=2.,rate=.16,cycles=8,
                           ports=[5*y+x for y in range(4) for x in range(4)]))


def priority():
    return dict(format='compass-priority-1',parent=lifetime(),
                plasticity=dict(rate=.35,regularizer=.0001,sensitivity=4.,depth=.85))


def prolonged():
    return dict(format='compass-long-1',parent=priority(),
                long=dict(period=40,ticks=18000,increment=.002,leak=.999985))


def context():
    return dict(format='compass-change-1',parent=priority(),
                read=dict(scale=.045,learning=.12,base=.45,depth=.48,
                          ports=[0,4,20,24]))


def returns():
    return dict(format='compass-return-1',parent=priority(),
                read=dict(width=.012,pitch=.016,size=32,threshold=.01,leak=.998,
                          regularizer=.0001,depth=.6))



def tide():
    return dict(format='compass-tide-1',parent=returns(),
                read=dict(residual=True,width=.0092,pitch=.013,threshold=.07,leak=1.,prior=.1))



def persistence():
    return dict(format='compass-persistence-1',parent=tide(),
                read=dict(relative=True,prior=.0001,width=.011,pitch=.014))
