"""Super bug, step 4: navigation memory in a world with topology (owner, 2026-12-06: "Let's make the environment more complex, and with more
interesting topology").   python mazemem.py   -> results/mazemem.json      FIG=1 python mazemem.py -> results/mazemem_trails.png
World: G x G (4 x 4) rooms of L (22) m, closed outside. Between neighbouring rooms a wall, with or without a door (DOOR 8 m wide, mid-wall).
Doors: a random maze that reaches every room (a tree: one route between any two rooms, with dead ends) plus LOOPS (3) extra doors (so some
places have two routes). A walker that hits a wall is stopped and turned (a touch reflex). Food: NP (3) patches (radius 4 m, 4 items) in
different rooms; an eaten item is back after REGROW (60) s (slow: waiting at a patch does not pay, the bug must go round); every MOVE (150) s
one patch moves to another room. SHUT (0) s > 0: every SHUT s one door closes and another opens, the maze stays connected (slow topology change).
The bug is near-sighted: food within SIGHT (6 m) in its own room is seen, then the frozen seek brain goes there.
Bugs:
  none       wander + sight + bump reflex
  ars        no place memory: for 35 s after a meal walk back when more than 8 m from it
  map        the open-field map of placemem.py (plane-wave place code -> Kenyon layer -> learned rule mb_rule_rev_1, 13% forgetting,
             far look in straight lines). Knows nothing of walls.
  sheet      HAND-BUILT, not trained. A sheet of place cells (16 x 16, one per 5.5 m square; the bug is told which cell it is in).
             Links: cells start unlinked; walking from a cell into its neighbour links the two (wiring learned by walking); bumping into a
               wall where the link would be marks it blocked.
             Food memory M (slow): 1 where food was eaten; x0.9 at each disappointment; fades FM (0.2%) per 2-s encounter.
             Empty trace T (fast): 1 at a disappointment (standing where M > 0.05 with no food in sight); fades FT (4%) per encounter.
               While T > 0.3 (about 60 s at 4%) the place's food memory is switched off: "empty for now".
             Curiosity: a cell with an untried side that has never-visited ground behind it is worth CUR (0.15).
             Reading by settling: drive r = max(M where T < 0.3, curiosity); activity v <- max(r, 0.9 x best linked neighbour's v), 40 times;
               the bug walks to the linked neighbour with the highest activity (or pushes at an untried side).
  sheet_hc      curiosity inverse to hunger (owner's idea): worth CMAX (0.6) x (1 - hunger); hunger rises 0 -> 1 in HT (60) s after a meal
  sheet_hc_notrace  the same without the empty trace       sheet_hcinv  control, the other way round: CMAX x hunger
  CHAMBERS OF DIFFERENT SIZES (owner's idea, 2026-12-06): besides the fine sheet (256 cells) smaller chambers with their own learned
  links, slow food memory and empty trace: 16 cells (one per room) and 64 cells (a quarter room, about what the bug can see).
  A small chamber spreads a lesson over its whole cell and carries activity far in few links; it settles first and hands its activity
  down (x 0.7) to the next finer chamber; the bug walks by the fine sheet. In these bugs the fine sheet keeps 0.97 per link.
  sheet2        rooms (16) + fine (256)                       sheet3   rooms (16) + quarter rooms (64) + fine (256), curiosity per quarter room
  sheet_g8      fine only, curiosity per quarter room (control for sheet3's curiosity grain)
  sheet_g97     fine only, 0.97 per link (control for the changed spreading)
  sheet_nocur   sheet without curiosity          sheet_notrace  sheet without the fast empty trace          sheet_slowonly  neither
  oracle     knows walls, doors, patches and items: shortest route (over rooms) to the nearest patch that has food
N (60) worlds, the same for every bug. Scores: food per day; return meals (eaten in a patch room the bug had been out of for over 60 s);
rooms entered; bumps."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ['CPU'] = '1'
import creature as C, skills as S
from brain import CMD, YAW, SPD, TAU
E = os.environ.get
DT = C.DT
L, G, DOOR, PR, NI_, SIGHT, ENC = 22.0, int(E('G', '4')), 8.0, float(E('PR', '4')), 4, 6.0, 2.0   # PR=9: a patch fills its room (scattered food)
W, NCR = L * G, 4; CS = L / NCR; NC = G * NCR
DAY, REGROW, MOVE, SHUT, NP, LOOPS = float(E('DAY', '600')), float(E('REGROW', '60')), float(E('MOVE', '150')), float(E('SHUT', '0')), int(E('NP', '3')), int(E('LOOPS', '3'))
BETA = 0.7   # small chambers keep 0.6 (rooms) / 0.8 (quarter rooms) of the activity per link  # small chambers: activity kept per link (a room is a long step, so it costs more); BETA: weight of a coarser chamber's activity handed down
DRIFT = float(E('DRIFT', '0'))
CMAX, HT = float(E('CMAX', '0.6')), float(E('HT', '60'))   # hunger-set curiosity: hunger rises 0 -> 1 in HT s after a meal
FM, FT, CUR, GAM, TG = float(E('FM', '0.002')), float(E('FT', '0.04')), float(E('CUR', '0.15')), 0.9, 0.3
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def connected(doors):
    seen, todo = {(0, 0)}, [(0, 0)]
    while todo:
        r = todo.pop()
        for d in DIRS:
            q = (r[0] + d[0], r[1] + d[1])
            if frozenset((r, q)) in doors and q not in seen: seen.add(q); todo.append(q)
    return len(seen) == G * G


def walls_all(): return [frozenset(((i, j), (i + d[0], j + d[1]))) for i in range(G) for j in range(G) for d in ((1, 0), (0, 1)) if i + d[0] < G and j + d[1] < G]


def make_doors(rng):
    doors, seen, stack = set(), {(0, 0)}, [(0, 0)]
    while stack:                                                                                   # random depth-first maze
        r = stack[-1]; nb = [(r[0] + d[0], r[1] + d[1]) for d in DIRS]; nb = [q for q in nb if 0 <= q[0] < G and 0 <= q[1] < G and q not in seen]
        if not nb: stack.pop(); continue
        q = nb[int(rng.integers(len(nb)))]; doors.add(frozenset((r, q))); seen.add(q); stack.append(q)
    rest = [w for w in walls_all() if w not in doors]
    for i in rng.permutation(len(rest))[:LOOPS]: doors.add(rest[int(i)])
    return doors


def room(p): return (int(p[0] // L), int(p[1] // L))
def cell(p): return (min(NC - 1, max(0, int(p[0] // CS))), min(NC - 1, max(0, int(p[1] // CS))))
def cellg(p, n): return (min(n - 1, max(0, int(p[0] // (W / n)))), min(n - 1, max(0, int(p[1] // (W / n)))))


def settle(r, link, gam, rounds=40):
    """activity spreads through the learned links: v <- max(r, gam x best linked neighbour's v)"""
    v = r.copy()
    for _ in range(rounds):
        nb = np.zeros_like(v); nb[:-1] = np.maximum(nb[:-1], link[:-1, :, 0] * v[1:]); nb[1:] = np.maximum(nb[1:], link[1:, :, 1] * v[:-1]); nb[:, :-1] = np.maximum(nb[:, :-1], link[:, :-1, 2] * v[:, 1:]); nb[:, 1:] = np.maximum(nb[:, 1:], link[:, 1:, 3] * v[:, :-1])
        v = np.maximum(r, gam * nb)
    return v


def ccen(c): return (np.array(c) + 0.5) * CS
def rcen(r): return (np.array(r) + 0.5) * L


def step(pos, new, doors):
    """-> (position, bumped, room wall?) : a move across a wall without a door there, or out of the world, is refused."""
    if not (0 < new[0] < W and 0 < new[1] < W): return pos, True
    r0, r1 = room(pos), room(new)
    if r0 == r1: return new, False
    if r0[0] != r1[0] and r0[1] != r1[1]: return pos, True
    ax = 1 if r0[0] != r1[0] else 0; lat = new[ax] - r0[ax] * L
    if frozenset((r0, r1)) in doors and abs(lat - L / 2) < DOOR / 2: return new, False
    return pos, True


def route(doors, r0, goals):
    """Breadth-first over rooms: the next room on a shortest route from r0 to the nearest goal room (None if r0 is one or none reachable)."""
    if r0 in goals or not goals: return None
    prev, todo = {r0: None}, [r0]
    for r in todo:
        if r in goals:
            while prev[r] != r0: r = prev[r]
            return r
        for d in DIRS:
            q = (r[0] + d[0], r[1] + d[1])
            if frozenset((r, q)) in doors and q not in prev: prev[q] = r; todo.append(q)
    return None


def run(brain, seed, bug, trail=None):
    rng = np.random.default_rng(int(seed) + 31); rb = np.random.default_rng(int(seed) + 32); ri = np.random.default_rng(int(seed) + 33); b, thb = brain   # rng: the world (doors, patches, moves); rb: the bug's own choices; ri: where an eaten item grows back
    doors = make_doors(rng); rooms = [(i, j) for i in range(G) for j in range(G)]
    def patch_at(r): c = rcen(r) + rng.uniform(-(L / 2 - PR - 2), L / 2 - PR - 2, 2); return c
    def item(c, g=rng): a, d = g.uniform(0, 2 * np.pi), g.uniform(0, 1) ** 0.5 * PR; return c + d * np.array([np.cos(a), np.sin(a)])
    pr = [rooms[int(i)] for i in rng.permutation(len(rooms))[:NP]]; cen = np.array([patch_at(r) for r in pr]); food = np.array([[item(c) for _ in range(NI_)] for c in cen]); back = np.zeros((NP, NI_))
    pos, th, c, ur = rcen((G // 2, G // 2)) - 1.0, rb.uniform(0, 2 * np.pi), 0.0, 0.0
    steps = int(DAY / DT); eaten = np.zeros(4, int); bumps = 0; returns = 0; entered = {room(pos)}; nmove, nshut = MOVE, SHUT if SHUT > 0 else 1e18
    lastin = {}; gap = {}; rnow = room(pos); ate = False; pmeal, tmeal = np.zeros(2), -1e9; target = None; aligned = False
    off, rd = np.zeros(2), np.random.default_rng(int(seed) + 34)                                    # off: error of the bug's reckoned position (DRIFT m per 100 m walked); the sheet lives in the reckoned frame
    sheet = bug.startswith('sheet'); cur = sheet and bug not in ('sheet_nocur', 'sheet_slowonly'); trace = sheet and bug not in ('sheet_notrace', 'sheet_slowonly', 'sheet_hc_notrace')
    if sheet:
        link = np.zeros((NC, NC, 4)); tried = np.zeros((NC, NC, 4), bool); M = np.zeros((NC, NC)); T = np.zeros((NC, NC)); cprev = cell(pos + off); push = None
        gr = 2 * G if bug in ('sheet3', 'sheet_g8') else NC; visg = np.zeros((gr, gr), bool); visg[cellg(pos + off, gr)] = True      # curiosity grain: ground counts as visited per cell of a gr x gr sheet
        lv = {'sheet3': (G, 2 * G), 'sheet2': (G,)}.get(bug, ()); gf = 0.97 if bug in ('sheet3', 'sheet2', 'sheet_g97') else GAM   # lv: the smaller chambers (cells per side), coarsest first
        LK = {n: np.zeros((n, n, 4)) for n in lv}; MC = {n: np.zeros((n, n)) for n in lv}; TC = {n: np.zeros((n, n)) for n in lv}; pc = {n: cellg(pos + off, n) for n in lv}; tin = {n: 0.0 for n in lv}
    if bug == 'map':
        import placemem as Pm, bugsmell as Bm
        mem = Bm.Memory('mb_rule_rev_1'); k = Pm.place(np.zeros(2)); mem.learn(k, 1.0); unit = mem.value(k); mem = Bm.Memory('mb_rule_rev_1'); val = lambda p: mem.value(Pm.place(p - W / 2)) / unit
    for t in range(steps):
        now = t * DT
        if now >= nmove:
            p = int(rng.integers(NP)); free = [r for r in rooms if r not in pr]; pr[p] = free[int(rng.integers(len(free)))]; cen[p] = patch_at(pr[p]); food[p] = [item(cen[p]) for _ in range(NI_)]; back[p] = now; nmove += MOVE
        if now >= nshut:
            nshut += SHUT; op = sorted(doors, key=sorted); shut = [w for w in walls_all() if w not in doors]
            for i in rng.permutation(len(op)):
                d2 = set(doors); d2.discard(op[int(i)])
                if connected(d2): doors = d2; doors.add(shut[int(rng.integers(len(shut)))]); break
        there = back <= now; inroom = np.array([pr[p] == rnow for p in range(NP)])[:, None] & there
        d = np.where(inroom, np.hypot(food[..., 0] - pos[0], food[..., 1] - pos[1]), np.inf); seen = d.min() < SIGHT
        if t % int(ENC / DT) == 0:
            if sheet:
                M *= 1 - FM; T *= 1 - FT; cc = cell(pos + off)
                fired = not seen and not ate and M[cc] > 0.05
                if fired: M[cc] *= 0.9; T[cc] = 1.0
                for n in lv:                                                                       # a small chamber is disappointed at its own scale: 20 s in its room (6 s in its quarter room) with no food seen and no meal
                    MC[n] *= 1 - FM; TC[n] *= 1 - FT; cn = cellg(pos + off, n)
                    if not seen and not ate and MC[n][cn] > 0.05 and now - tin[n] > (20 if n == G else 6): MC[n][cn] *= 0.9; TC[n][cn] = 1.0; tin[n] = now
            if bug == 'map': mem.tick()
            ate = False
        x = np.zeros(S.NI); goal = None
        if seen: goal = food.reshape(-1, 2)[int(d.argmin())]
        elif bug == 'oracle':
            has = {pr[p] for p in range(NP) if there[p].any()}; nxt = route(doors, rnow, has)
            if nxt is None: goal = cen[[p for p in range(NP) if pr[p] == rnow][0]] if rnow in has else None
            else:
                n = np.array(nxt) - np.array(rnow); dc = rcen(rnow) + n * L / 2; pre = dc - 3.0 * n
                if not aligned and np.hypot(*(pos - pre)) < 2.0: aligned = True
                goal = dc + 3.0 * n if aligned else pre
        elif bug == 'ars' and now - tmeal < 35 and np.hypot(*(pos - pmeal)) > 8: goal = pmeal
        if goal is None and t % 50 == 0:
            ur = float(rb.uniform(-0.6, 0.6)); target = None
            if bug == 'map':
                v = [(val(pos + r * np.array([np.cos(th + a), np.sin(th + a)])) * np.exp(-r / 30), a) for a in (0.0, 0.785, -0.785, 1.571, -1.571, 2.356, -2.356, 3.1416) for r in (5.0, 10.0, 20.0, 35.0)]; vb, ab = max(v)
                if vb > 0.1: ur = 0.0 if abs(ab) < 0.3 else 0.6 * np.sign(ab)
            if sheet:
                cc = cell(pos + off); r = M * (T < TG) if trace else M.copy()
                vis = np.pad(np.kron(visg, np.ones((NC // gr, NC // gr), bool)), 1)
                fr = ~tried & ~np.stack([vis[2:, 1:-1], vis[:-2, 1:-1], vis[1:-1, 2:], vis[1:-1, :-2]], 2)   # frontier: an untried side with ground behind it the bug has never stood on
                inj, pn = None, None
                for n in lv:                                                                       # chambers of different sizes: the coarse one settles first and hands its activity down
                    rc = MC[n] * (TC[n] < TG) if trace else MC[n].copy()
                    if inj is not None: rc = np.maximum(rc, BETA * np.kron(inj, np.ones((n // pn, n // pn))))
                    inj, pn = settle(rc, LK[n], 0.6 if n == G else 0.8), n
                if inj is not None: r = np.maximum(r, BETA * np.kron(inj, np.ones((NC // pn, NC // pn))))
                r0 = r
                hunger = min(1.0, (now - tmeal) / HT); cu = CMAX * (1 - hunger) if bug in ('sheet_hc', 'sheet_hc_notrace') else CMAX * hunger if bug == 'sheet_hcinv' else CUR
                if cur: r = np.maximum(r, cu * fr.any(2))
                v = settle(r, link, gf)
                best, bd = 0.0, None
                for k, dd in enumerate(DIRS):
                    q = (cc[0] + dd[0], cc[1] + dd[1])
                    if 0 <= q[0] < NC and 0 <= q[1] < NC and link[cc][k] > 0 and gf * v[q] > best: best, bd = gf * v[q], k
                push = None
                if best > max(r[cc], 0.05): target = ccen((cc[0] + DIRS[bd][0], cc[1] + DIRS[bd][1])) - off
                elif cur and cu > 0.05 and fr[cc].any() and r0[cc] <= cu + 1e-9:                             # nothing better known: push at an untried side of this cell
                    ks = np.where(fr[cc])[0]; push = int(ks[int(rb.integers(len(ks)))]); target = ccen(cc) + np.array(DIRS[push]) * CS - off
        if goal is None and target is not None: goal = target
        if goal is not None: x[0:3] = S.look(pos, th, goal); u = b.act(thb, x)[0]
        else: u = ur
        c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; new = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        old = pos; pos, bump = step(pos, new, doors)
        if DRIFT and not bump: off = off + rd.normal(0, DRIFT * np.sqrt(np.hypot(*(pos - old)) / 100), 2)
        if bump:
            bumps += 1; th += rb.uniform(np.pi / 2, 3 * np.pi / 2); c = 0.0
            if sheet:                                                                              # which side of the cell was hit; believed a wall if hit in front of where a door could be, or the cell is beside the door span
                c0, c1 = cell(old + off), cell(np.clip(new + off, 0.01, W - 0.01)); out = not (0 < new[0] < W and 0 < new[1] < W)
                k = None
                if out: k = 0 if new[0] >= W else 1 if new[0] <= 0 else 2 if new[1] >= W else 3
                elif c0 != c1 and (c0[0] == c1[0] or c0[1] == c1[1]): k = DIRS.index((c1[0] - c0[0], c1[1] - c0[1]))
                if k is not None:
                    ax = 1 if DIRS[k][0] else 0; lat = (old + off)[ax] % L; lc = (c0[ax] % NCR + 0.5) * CS
                    if out or abs(lat - L / 2) < DOOR / 2 - 0.5 or abs(lc - L / 2) > DOOR / 2: tried[c0][k] = True; link[c0][k] = 0.0
                target = None
        r2 = room(pos)
        if r2 != rnow: lastin[rnow] = now; gap[r2] = now - lastin.get(r2, now); rnow = r2; entered.add(r2); aligned = False
        if sheet:
            c2 = cell(pos + off)
            if c2 != cprev:
                dd = (c2[0] - cprev[0], c2[1] - cprev[1])
                if dd in DIRS: k = DIRS.index(dd); link[cprev][k] = 1.0; tried[cprev][k] = True; k2 = DIRS.index((-dd[0], -dd[1])); link[c2][k2] = 1.0; tried[c2][k2] = True
                cprev = c2
            visg[cellg(pos + off, gr)] = True
            for n in lv:
                cn = cellg(pos + off, n)
                if cn != pc[n]:
                    dd = (cn[0] - pc[n][0], cn[1] - pc[n][1])
                    if dd in DIRS: LK[n][pc[n]][DIRS.index(dd)] = 1.0; LK[n][cn][DIRS.index((-dd[0], -dd[1]))] = 1.0
                    pc[n] = cn; tin[n] = now
        inroom = np.array([pr[p] == rnow for p in range(NP)])[:, None] & there
        d = np.where(inroom, np.hypot(food[..., 0] - pos[0], food[..., 1] - pos[1]), np.inf); j = np.unravel_index(int(d.argmin()), d.shape)
        if d[j] < 1.5:
            eaten[min(3, int(4 * now / DAY))] += 1; ate = True; back[j] = now + REGROW; food[j] = item(cen[j[0]], ri); pmeal, tmeal = pos.copy(), now
            if gap.get(rnow, 0) > 60: returns += 1
            if sheet:
                M[cell(pos + off)] = 1.0; T[cell(pos + off)] = 0.0
                for n in lv: cn = cellg(pos + off, n); MC[n][cn] = 1.0; TC[n][cn] = 0.0; tin[n] = now
            if bug == 'map': mem.learn(Pm.place(pos - W / 2), 1.0)
        if trail is not None and t % 10 == 0: trail.append(pos.copy())
        if E('DBG') and sheet and t % 50 == 0 and now > 300 and now < 330: print(round(now), cell(pos), 'target', None if target is None else np.round(target, 1), 'push', push, 'seen', bool(seen), 'M', round(float(M[cell(pos)]), 2), 'T', round(float(T[cell(pos)]), 2), 'tried', tried[cell(pos)].astype(int), 'link', link[cell(pos)].astype(int), 'frontier', int((~tried).any(2).sum()))
    out = dict(food=int(eaten.sum()), quarters=eaten.tolist(), returns=returns, rooms=len(entered), bumps=bumps)
    if trail is not None: out.update(doors=doors, cen=cen.copy(), links=float(link.sum() / 2) if sheet else 0.0)
    return out


BUGS = ['none', 'ars', 'map', 'sheet', 'sheet_nocur', 'sheet_notrace', 'sheet_slowonly', 'oracle']


def figure(brain, seed=800_000):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    show = ['none', 'ars', 'map', 'sheet', 'sheet_nocur', 'oracle']; fig, axs = plt.subplots(2, 3, figsize=(15, 10.4))
    for ax, bug in zip(axs.ravel(), show):
        tr = []; r = run(brain, seed, bug, tr); tr = np.array(tr); doors = r['doors']
        ax.plot([0, W, W, 0, 0], [0, 0, W, W, 0], color='#222', lw=2.5)
        for w in walls_all():
            a, b2 = sorted(w); n = np.array(b2) - np.array(a); mid = rcen(a) + n * L / 2; tdir = np.array([n[1], n[0]])
            segs = [(-L / 2, L / 2)] if w not in doors else [(-L / 2, -DOOR / 2), (DOOR / 2, L / 2)]
            for s0, s1 in segs: ax.plot(*np.stack([mid + s0 * tdir, mid + s1 * tdir]).T, color='#222', lw=2.5)
        n = len(tr); q = max(1, n // 4)
        for i, col in enumerate(('#9ecae1', '#6baed6', '#3182bd', '#08519c')): ax.plot(*tr[i * q:(i + 1) * q + 1].T, color=col, lw=0.7, alpha=0.9)
        for cc in r['cen']: ax.add_patch(plt.Circle(cc, PR, color='#e6550d', alpha=0.35))
        ax.set_title(f"{bug}: {r['food']} food, {r['returns']} return meals, {r['rooms']} of {G * G} rooms", fontsize=12); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(-2, W + 2); ax.set_ylim(-2, W + 2)
    fig.suptitle(f'One day (600 s) in one maze world: paths from light (first quarter) to dark blue (last); orange = where the patches are at the end of the day', fontsize=12)
    fig.tight_layout(); fig.savefig(f'{HERE}/results/mazemem_trails' + E('TAG', '') + '.png', dpi=110)


def main():
    brain = C.load(1)['seek']
    if E('FIG'): figure(brain, int(E('FIGSEED', '800000'))); return
    NW = int(E('NW', '60')); seeds = range(int(E('S0', '801000')), int(E('S0', '801000')) + NW); t0 = time.time(); out = {}   # 800000-800003 were used to tune the hand-built sheet; tests start at 801000; t0 = time.time(); out = {}
    for bug in (E('ONLY').split(',') if E('ONLY') else BUGS):
        r = [run(brain, s, bug) for s in seeds]; f = np.array([q['food'] for q in r])
        out[bug] = dict(food=float(f.mean()), sem=float(f.std() / np.sqrt(NW)), quarters=np.mean([q['quarters'] for q in r], 0).round(2).tolist(), returns=float(np.mean([q['returns'] for q in r])),
                        rooms=float(np.mean([q['rooms'] for q in r])), bumps=float(np.mean([q['bumps'] for q in r])), per_world=f.tolist(), returns_per_world=[q['returns'] for q in r], n=NW)
        q = out[bug]; print(f"{bug:15s} food {q['food']:6.1f} +-{q['sem']:.1f}  by quarter {' '.join(f'{x:5.1f}' for x in q['quarters'])}  return meals {q['returns']:5.1f}  rooms {q['rooms']:4.1f}  bumps {q['bumps']:6.0f}  {time.time() - t0:5.0f}s", flush=True)
    json.dump(dict(config=dict(day=DAY, regrow=REGROW, move=MOVE, shut=SHUT, pr=PR, drift=DRIFT, patches=NP, loops=LOOPS, G=G, L=L, door=DOOR, fm=FM, ft=FT, cur=CUR, worlds=NW), results=out), open(f'{HERE}/results/mazemem' + E('TAG', '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
