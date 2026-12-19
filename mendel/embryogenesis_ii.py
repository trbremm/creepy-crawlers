"""One local constitutive law replicated over pressure time scales."""
from . import embryogenesis as first


def write(regulate=False,meta=False):
    return dict(format='embryogenesis-2',parent=first.write(),material=dict(
        cascade=dict(depths=[1,2,4,8],spread=.48,plastic=.07,returnGain=1.5) if meta else None,
        clocks=[1.,.72,.49],twist=.26,rate=.09,retention=.88,pump=.20 if regulate else 0.,
        slope=.55,
        yieldStrain=.085,creep=.026,gland=.055,frequency=.022,
        target=.34,homeostasis=.018,stretch=.72,transport=.35))


def grow(card,seed):
    if card not in (write(),write(True),write(True,True)):
        raise ValueError('invalid pressure material')
    return dict(first.grow(card['parent'],seed),material=card['material'],
                format=card['format'])
