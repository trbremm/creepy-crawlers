"""Coincidence of two factorized neighbourhood fields. No grade lookup outside the prefix."""
import numpy as np


def sources(prefix,grades,links):
    ranked=sorted(prefix,key=grades.__getitem__)
    a=ranked[0]
    b=next((x for x in ranked[1:] if not (links[a,x] or links[x,a]) and links[x].any()),None)
    return a,b if links[a].any() else None


def fields(links,shape):
    sheet=links.reshape(len(links),*shape).astype(float)
    rows=sheet.sum(axis=2)
    cols=sheet.sum(axis=1)
    return np.repeat(rows,shape[1],axis=1),np.tile(cols,(1,shape[0]))


def proposals(prefix,grades,links,known,signals,permuted,order,strict):
    a,b=sources(prefix,grades,links)
    free=np.ones(len(links),dtype=bool)
    free[prefix]=False
    ok=free & ~links[a]
    if b is not None:
        ok &= ~links[b]
    if strict:
        ok &= ~known
    def first(mask):
        return next((int(i) for i in order if mask[i]),None)
    any_free=first(free)
    matched=first(ok)
    baseline=any_free if matched is None else matched
    direct=first(free & links[a])
    picks=dict(random=any_free,eligible=baseline,direct=direct if direct is not None else any_free)
    def peak(field):
        best=field[ok].max(initial=0)
        return first(ok & (field==best)) if best>0 else baseline
    for name in ("cross","single","sum","permuted","second"):
        picks[name]=baseline
    active=False
    if b is not None and matched is not None:
        r,c=signals
        p,q=permuted
        coincidence=r[a]*c[b]+r[b]*c[a]
        active=bool(np.any(coincidence[ok]>0))
        picks.update(cross=peak(coincidence),single=peak(r[a]*c[a]),
                     second=peak(r[b]*c[b]),sum=peak(r[a]**2+c[b]**2+r[b]**2+c[a]**2),
                     permuted=peak(p[a]*q[b]+p[b]*q[a]))
    return dict(a=a,b=b,active=active,eligible=int(ok.sum()),picks=picks)
