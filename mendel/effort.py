"""One local addition to the signed load-following genome."""
from . import critical_stream as prior


def write(enabled=True):
    return dict(format='effort-v1', founder=prior.write(), fatigue_rate=1.5 if enabled else 0.0)


def grow(gene):
    if gene not in (write(),write(False)):
        raise ValueError('unknown effort genome')
    return dict(prior.grow(gene['founder']), effort=gene['fatigue_rate'])

