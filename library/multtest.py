"""General multiplier tests (LOG 2026-12-08 14:29): a b through a twist join controlled by a number-to-angle (nangle) part, against the flat
multiplier cells; the chain a b c (two twists); leg s2 with its swing scaled by its gain number through twist + nangle.
  python library/multtest.py      -> library/results/multtest.json"""
import os, sys, json, itertools, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib, school as S


def twist_mul(a, u):
    """a [B, T] dip numbers, u [B, T, 2] control arrows -> x of (a, 0) turned by u, i.e. the product"""
    return PT.turn(torch.stack([a, torch.zeros_like(a)], -1), u)[..., 0]


@torch.no_grad()
def main():
    res = dict(product={}, chain={}, leg={}); g = np.random.default_rng(999)
    a, b = S.mult_seq(256, 400, g); c = S.nangle_seq(256, 400, np.random.default_rng(998))
    def score(out, y, aa, bb):
        r = float(torch.sqrt(((out[:, 10:] - y[:, 10:]) ** 2).mean())); m = (aa[:, 10:].abs() > 0.8) & (bb[:, 10:].abs() > 0.8)
        return dict(rmse=r, rmse_corner=float(torch.sqrt(((out[:, 10:] - y[:, 10:]) ** 2)[m].mean())))
    # the angle part answers one tick late; a is taken one tick late too, so both meet at the same tick (a delay field slice)
    al = torch.cat([a[:, :1], a[:, :-1]], 1); bl = torch.cat([b[:, :1], b[:, :-1]], 1); y = al * bl
    for n in lib.shelf('cell', 'nangle', ready=False):
        u = S.nangle_run(lib.load(n), b); res['product'][n] = dict(ready=lib.meta(n)['ready'], **score(twist_mul(al, u), y, al, bl)); print('product twist', n, res['product'][n], flush=True)
    for n in lib.shelf('cell', 'mult', ready=False):
        out = S.cell_run(lib.load(n), lib.meta(n)['port']['slots'], [1], torch.stack([torch.stack([a, torch.zeros_like(a)], -1), torch.stack([b, torch.zeros_like(b)], -1)], 2))[..., 0]
        res['product'][n] = dict(ready=False, **score(out, y, al, bl)); print('product flat', n, res['product'][n], flush=True)
    ready = lib.shelf('cell', 'nangle')
    for n1, n2 in itertools.product(ready, ready):                          # a b c: (a, 0) turned by b's arrow, then by c's arrow (one tick later)
        u1 = S.nangle_run(lib.load(n1), b); ab = twist_mul(al, u1); abl = torch.cat([ab[:, :1], ab[:, :-1]], 1)
        bll = torch.cat([bl[:, :1], bl[:, :-1]], 1); all_ = torch.cat([al[:, :1], al[:, :-1]], 1); cl = torch.cat([c[:, :1], c[:, :-1]], 1)
        u2 = S.nangle_run(lib.load(n2), c); out = twist_mul(abl, u2); yy = all_ * bll * cl
        res['chain'][f'{n1}+{n2}'] = dict(rmse=float(torch.sqrt(((out[:, 12:] - yy[:, 12:]) ** 2).mean()))); print('chain', n1, n2, res['chain'][f'{n1}+{n2}'], flush=True)
    import legmult as LM
    for n in ready:
        lp = lib.load('leg_s2'); r = {s: LM.walk_gen(lp, n, s) for s in (-0.5, 0.0, 0.5)}
        res['leg'][n] = dict(turn_ratio=min(abs(r[0.5][1]) / 5.33, abs(r[-0.5][1]) / 5.42), straight_ratio=r[0.0][0] / LM.STRAIGHT); print('leg s2 x', n, res['leg'][n], flush=True)
    json.dump(res, open(f'{HERE}/results/multtest.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
