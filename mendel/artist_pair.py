"""Developmental pair and the separate, non-neural rendering contract."""
from . import causal_dream, cajal


def write(seed, *, routing=False):
    return dict(format="artist-contact-v1",body=causal_dream.write(seed),
                widths=[[1,1],[1,2],[3,4]],gain=.025 if routing else .75)


def grow(g):
    if all(cajal.canonical(write(g["body"]["seed"],routing=r))!=cajal.canonical(g) for r in (False,True)):
        raise ValueError("unapproved artist gene")
    return dict(causal_dream.grow(g["body"]),artist=g)


def render(route,contour=1.,material=1.,texture=1.):
    if not route or any(type(i)!=int or i<0 for i in route) or len(set(route))!=len(route):
        raise ValueError("ordered unique vertices required")
    if any(type(x) not in (int,float) or not 0<=x<=2 for x in (contour,material,texture)):
        raise ValueError("invalid mode gain")
    return dict(format="artist-render-v1",route=route,contour=contour,
                material=material,texture=texture)
