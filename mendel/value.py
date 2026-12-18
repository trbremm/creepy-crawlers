"""An addressable memory for the utility of a fresh measurement."""
import json
from . import inquiry


def write(body="fusion"):
    if body=="bolt-compass":
        from . import escher
        card=write("bolt-chorus")
        card["body"]=body
        card["ink"]=dict(sheet=escher.contrast(),rate=.00045,taps=[(i*37+3)%128 for i in range(18)],
                         plasticity=.18,return_gain=.09)
        card["ears"]["motor"]=dict(sites=[0,4,2,6],offset=25,travel=.06,
                                   rate=.45,spin=2.38,recall=1.3,seed=[1.,0.])
        return card
    if body=="bolt-chorus":
        from . import chorus
        return dict(write("bolt-gland"),body=body,
                    ears=dict(cloud=chorus.write(points=128,seed=71,arms=['fixed']),
                              scales=[1.,1.,1.,360.,360.,360.],delay=4,tau=.85,
                              floor=.12,plasticity=.48,coupling=.4,slow=.32,
                              motor=dict(angles=[0.,1.5707963267948966,-1.5707963267948966],
                                         sites=[0,3,6],offset=25,travel=.10,rate=.6)))
    if body=="bolt-gland":
        from . import aster_glands
        return dict(write("bolt-live"),body=body,
                    integration=dict(caps=aster_glands.write()['caps'],tau=.85,
                                     exchange=.25,scale=.35,depth=.32,gap=.4))
    if body=="bolt-live":
        return dict(write("bolt"),body=body,budget=None)
    if body not in ("fusion","bolt","long"):
        raise ValueError("Unknown body")
    return dict(format="question-1",parent=inquiry.write(),body=body,
                bins=([64,160,360,900] if body=="long" else [64,160,360]) if body!="bolt" else [7,13,22],
                budget=3 if body=="bolt" else 4,cost=.14,unknown=.32)


def grow(card):
    if json.dumps(card,sort_keys=True,allow_nan=False)!=json.dumps(write(card["body"]),sort_keys=True):
        raise ValueError("Invalid question genome")
    board=inquiry.grow(card['parent'])
    if card['body'] in ('bolt-chorus','bolt-compass'):
        from .chorus_motion import develop
        board=grow(write("bolt-gland"))
        board['ears']=develop(card['ears'])
        if 'ink' in card:
            from . import escher
            board['ink']=dict(escher.grow(card['ink']['sheet']),rate=card['ink']['rate'],
                              plasticity=card['ink']['plasticity'],return_gain=card['ink']['return_gain'],
                              taps=card['ink']['taps'])
        return board
    if card['body']=='bolt-gland':
        board=grow(write("bolt-live"))
        xyz=[[x,y,z] for z in (-1,1) for y in (-1,1) for x in (-1,1)]
        bonds=[[i,i^bit] for bit in (1,2,4) for i in range(8) if not i&bit]
        board["integration"]=dict(card["integration"],geometry=dict(xyz=xyz),bonds=bonds)
        return board
    if card['body']=='bolt-live':
        board=grow(write("bolt"))
        board["value"]=card
        board["body"].update(speed=255/200,last=None,gap=None)
        return board
    if card['body']=='bolt':
        return dict(leaf=board['leaf'],value=card,body=dict(
            rest=.018,response=.035,speed=.10,width=.19,listen=.60,
            start=.55,last=3.95,gap=.26,quiet=3))
    return dict(board,value=card)
