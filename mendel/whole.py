"""T1 fixed-anatomy development with named sensory and effector terminals."""
from . import curious
import json

INPUTS={
    'position':(.25,.25),'velocity':(.05,.05),'speed':(.05,),
    'acceleration':(1,1),'accelerometer':(1,1,1),'accel_one':(1,),
    'attitude':(90,90,180),'quaternion':(1,1,1,1),'gyroscope':(180,180,180),
    'voltage':(4.2,),'battery':(1,1,1),'charger':(1,1,1),
    'ir':(1,1,1,1),'collision':(2,2,2,1,1,500,500,500,100),
    'gyro_max':(1,)*6,'north':(360,),'message':(255,),
    'applied_roll':(.03,.03),'applied_wheels':(20,20),'applied_leds':(32,)*6,
    'applied_matrix':(7,7,32,32,32),'applied_ir':(255,1,1,1,1)
}
OUTPUTS={'roll':2,'brake':1,'wheels':2,'front':3,'back':3,'matrix':5,'ir':5}


def write():
    return json.loads((curious.dna.FOLDER/'whole-t1.json').read_bytes())


def grow(card):
    if set(card)!=set(write()) or card['format']!='frankenbolt-whole-v1' or card['founder']!='curious-t1.json':
        raise ValueError('invalid whole body')
    for key in ('afferent_gain','feedback_gain','expression_gain'):
        if type(card[key]) not in (int,float) or not 0<card[key]<=1:raise ValueError(key)
    board=curious.grow(curious.write())
    axes=len(board['bonds'])
    # Distinct signed sites with one availability contact per group.
    ports={}
    k=0
    for name,scales in INPUTS.items():
        ids=[(37*(k+i))%axes for i in range(len(scales)+1)]
        k+=len(ids)
        ports[name]=dict(sites=ids,scale=list(scales))
    assert k<=axes
    board['body'].update(receptors=['light',*ports],effectors=OUTPUTS.copy(),
                         ports=ports,whole=card.copy())
    if say_back(board)!=card:raise ValueError('readback')
    return board


def say_back(board):
    if curious.say_back(board)!=curious.write():raise ValueError('founder changed')
    return board['body']['whole'].copy()

