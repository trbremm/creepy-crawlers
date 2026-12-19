"""Validated composition of the archived insect and the branching Voice readout."""
from . import cajal, return_seams


def write(parent, seed, decay=1, neutral=False):
    if decay not in (1,.1):
        raise ValueError("unapproved trace")
    if type(neutral) is not bool:
        raise ValueError("invalid school")
    return dict(neutral=neutral,format='seebug-look-v1', insect=parent, decay=decay, decision=cajal.branching(seed),
                first=[3,9], second=[1,11], gains=[500,20000], fee_scale=5)


def grow(card):
    if card != write(card['insect'],card['decision']['seed'],card['decay'],card['neutral']):
        raise ValueError('bad look card')
    body=return_seams.grow(card['insect'])
    pupil=cajal.grow(card['decision'])
    cajal.say_back(pupil)
    if card['neutral']:
        pupil['gene']=dict(pupil['gene'], initial_probe=.8,initial_report=.8,
                           probe_rate=.55,verdict_rate=.55,exploration=.18)
    pupil["retention"]=card["decay"]
    return dict(gene=card,body=body,pupil=pupil)
