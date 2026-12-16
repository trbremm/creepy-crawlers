"""A newborn T1's built-in heading, read off its genome before birth.

The law (derivation in frankenbolt-heading/README.md):

    heading = -atan2(S_y, S_x)   (command degrees, clockwise)
    S = sum over bonds k of a_k * b_k,   a_k = (x_hi - x_lo) / L_k  (planar part)

where lo/hi are the bond's two point *numbers* (bonds are stored lower number
first), and b_k is the bend each bond is pushed toward. At birth every bond is
pushed toward the same strain 1, plus the ring port's constant contacts, so

    first step:  S1 = A^T (1 + r)
    settled:     S* = A^T K (1 + r),   K = [I + kappa (I - M)]^-1,
                 kappa = rho * mix / (1 - rho),  rho = exp(-dt/recovery),
                 mix = 1 - exp(-dt * diffusion)

M averages a bond with the bonds at its two ends (row sums 1, so K 1 = 1).
With no ring contacts the heading is the angle of A^T 1: nothing but the sum
of the bond axes, which only exists because each undirected spring is written
from its lower-numbered point to its higher-numbered one.

Experience: moving at velocity v for n steps habituates bond k to
    t_k = f_k (1 - (q e_k)^n),  f_k = (1 - e_k) / (1 - q e_k),
    e_k = exp(-dt h p max(0, tanh(a_k.v / drive))),  q = exp(-dt / renewal)
and stillness then fades it as t_k q^n. The heading is the angle of
A^T K (1 + r - t). How strongly the birth heading holds against a direction
of motion phi is |A^T K t(phi)| / |S*|.

`python -m mendel.heading run OUT` checks these predictions against fresh
births of the live runtime (pandora/rings.mjs) on other genomes.
"""
from pathlib import Path
import argparse, copy, json, math, random, statistics, sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DT = .1


# ---------------------------------------------------------------- the body ---
def grow(cloud=1, recovery_ms=420, diffusion=3, drive_mps=.024, habituation=3., renewal_s=3.,
         orient=None):
    """Grow the births' T1 ring board for a genome variant.

    Same steps as mendel.rings.grow -> whole -> curious -> frankenbolt, written
    out because the frankenbolt dialect is not in genome/words.json on main.
    `orient` (list of +-1 per bond) rewrites which end of each spring is
    written first; None keeps the stored lower-number-first order.
    """
    from mendel import material, whole, rings
    founder = json.loads((ROOT/'genome/curious-t1.json').read_bytes())['founder']
    mat = {k: founder[k] for k in ('plasticity', 'yield_strain', 'contraction')}
    board = material.grow(material.write(cloud, diffusion=diffusion, **mat))
    xyz = np.array(board['geometry']['xyz'])
    isf = board['part']['weights']['isf']
    n = len(xyz)
    cells = [j for j in range(n) if not isf[j]]
    fields = [j for j in range(n) if isf[j]]
    d = np.linalg.norm(xyz[:, None]-xyz, axis=-1)
    edges = set()
    for i in cells:
        for group, count in ((cells, 5), (fields[:16], 2), (fields[16:], 2)):
            for j in sorted((j for j in group if j != i), key=lambda j: d[i, j])[:count]:
                edges.add(tuple(sorted((i, j))))
    edges = sorted(edges)
    bonds = [[i, j, float(d[i, j])] for i, j in edges]
    if orient is not None:
        bonds = [[i, j, l] if s > 0 else [j, i, l] for (i, j, l), s in zip(bonds, orient, strict=True)]
    board['bonds'] = bonds
    board['body'] = dict(version=1, receptors=['light', 'velocity', 'acceleration'],
                         effector='rolling velocity', need='retain mobility',
                         tag=founder['eligibility_ms']/1000, recovery=recovery_ms/1000, drive=drive_mps)
    board['body'].update(need='explore unfamiliar motion',
                         exploration=dict(habituation=habituation, renewal_s=renewal_s),
                         ambient_light=dict(coupling=.32))
    axes = len(bonds)
    ports, k = {}, 0
    for name, scales in whole.INPUTS.items():
        ids = [(37*(k+i)) % axes for i in range(len(scales)+1)]
        k += len(ids)
        ports[name] = dict(sites=ids, scale=list(scales))
    card = json.loads((ROOT/'genome/whole-t1.json').read_bytes())
    board['body'].update(receptors=['light', *ports], effectors=whole.OUTPUTS.copy(), ports=ports,
                         whole=card)
    gene = dict(format='t1-ring-pair-v1', founder=card, part='bit_ring_b4_s2', axes=['vx', 'vy'],
                slices=6, write_scale=.05, read_scale=1.)
    text = (ROOT/'docs/memory/parts.js').read_text().strip()
    shelf = json.loads(text.removeprefix('window.MEMPARTS = ').removesuffix(';'))
    used = {s for port in ports.values() for s in port['sites']}
    free = sorted(set(range(axes))-used)
    ports['ring_memory'] = dict(sites=free[:1+2*gene['slices']], scale=[1.]*(2*gene['slices']))
    board['memory'] = dict(gene=gene, consts=shelf['consts'], part=shelf['parts'][gene['part']])
    return json.loads(json.dumps(board, allow_nan=False))


# ----------------------------------------------------------------- the law ---
def axes(board):
    xyz = np.array(board['geometry']['xyz'])
    b = np.array(board['bonds'])
    i, j = b[:, 0].astype(int), b[:, 1].astype(int)
    return (xyz[j]-xyz[i])/b[:, 2:3]


def averaging(board):
    """M: each bond's 'around' = mean of the mean bends at its two ends."""
    b = np.array(board['bonds'])[:, :2].astype(int)
    n, npts = len(b), len(board['geometry']['xyz'])
    inc = np.zeros((npts, n))
    for k, (i, j) in enumerate(b):
        inc[i, k] += 1
        inc[j, k] += 1
    deg = inc.sum(1)
    mean = inc/np.where(deg, deg, 1)[:, None]          # point -> mean bend at it
    return .5*(mean[b[:, 0]]+mean[b[:, 1]])


def constants(board):
    body, mat = board['body'], board['material']
    rho = math.exp(-DT/body['recovery'])
    mix = 1-math.exp(-DT*mat['diffusion'])
    return rho, mix


def smoother(board):
    rho, mix = constants(board)
    M = averaging(board)
    kappa = rho*mix/(1-rho)
    return np.linalg.inv(np.eye(len(M))+kappa*(np.eye(len(M))-M)), kappa


def contacts(board, memory=None):
    """Constant receptor push r_k at rest: only the ring port is present.

    Its availability contact carries afferent_gain*0.25; the twelve ring
    readouts carry afferent_gain*tanh(m) for the ring output m (zero for a
    newborn ring, see `ring_rest`)."""
    r = np.zeros(len(board['bonds']))
    if 'memory' not in board:
        return r
    port = board['body']['ports']['ring_memory']
    g = board['body']['whole']['afferent_gain']
    r[port['sites'][0]] = g*.25
    if memory is not None:
        for s, m, sc in zip(port['sites'][1:], memory, port['scale']):
            r[s] = g*math.tanh(m/sc)
    return r


def angle(v):
    return (-math.degrees(math.atan2(v[1], v[0]))) % 360


def birth_law(board, memory=None, rings=True):
    A = axes(board)[:, :2]
    K, kappa = smoother(board)
    r = contacts(board, memory) if rings else np.zeros(len(A))
    S0 = A.sum(0)
    S1 = A.T@(1+r)
    Ss = A.T@(K@(1+r))
    return dict(bonds=len(A), polarity=S0.tolist(), polarity_size=float(np.hypot(*S0)),
                order=float(np.hypot(*S0)/np.linalg.norm(A, axis=1).sum()),
                bare=angle(S0), first=angle(S1), settled=angle(Ss), kappa=kappa)


def noise_law(board, eps, rings=True):
    """Spread of the first heading when every bend starts uniform in +-eps."""
    A = axes(board)[:, :2]
    rho, mix = constants(board)
    M = averaging(board)
    J = rho*((1-mix)*np.eye(len(A))+mix*M)          # carries the starting bend into step 1
    r = contacts(board) if rings else np.zeros(len(A))
    S1 = A.T@((1-rho)*(1+r))
    perp = np.array([-S1[1], S1[0]])/np.hypot(*S1)
    g = J.T@(A@perp)
    return math.degrees(eps/math.sqrt(3)*np.linalg.norm(g)/np.hypot(*S1))


def habituation(board, v, steps):
    """Closed-form trace after `steps` of constant velocity from a naive start."""
    A = axes(board)
    body = board['body']
    h, p = body['exploration']['habituation'], board['material']['plasticity']
    q = math.exp(-DT/body['exploration']['renewal_s'])
    motion = np.maximum(0, np.tanh((A[:, 0]*v[0]+A[:, 1]*v[1])/body['drive']))
    e = np.exp(-DT*h*p*motion)
    f = (1-e)/(1-q*e)
    return f*(1-(q*e)**steps), q


def settle_part(board, X, steps=60):
    """Command for an input arrow held still: the frozen part after it settles."""
    sc = board['body']['drive']/math.sqrt(X[0]**2+X[1]**2+.35)
    act = np.zeros(board['part']['weights']['n'])
    for _ in range(steps):
        act, arrow = part_step(board['part'], act, (X[0]*sc, X[1]*sc))
    return angle(arrow)


def experience_law(board, v, steps=40, quiet=(1, 10, 30, 100, 200)):
    """Quasi-static heading while moving and as the trace fades (rings cut).

    input: angle of A^T K (1 - t); command: that arrow through the settled part."""
    A = axes(board)[:, :2]
    K, _ = smoother(board)
    t, q = habituation(board, v, steps)
    Ss = A.T@(K@np.ones(len(A)))
    T = A.T@(K@t)
    X = [Ss-T*q**n for n in (0, *quiet)]
    return dict(during=angle(X[0]), hold=float(np.hypot(*T)/np.hypot(*Ss)),
                quiet=[angle(x) for x in X[1:]], command_during=settle_part(board, X[0]),
                command_quiet=[settle_part(board, x) for x in X[1:]])


def history_law(board, v, still=20, steps=40, quiet=(1, 10, 30, 100, 200)):
    """Exact bends at any step of: still birth, `steps` of motion at v, stillness.

    Closed form with J = rho((1-mix)I + mix M) (spectral radius rho < 1):
      still:  b_n = (1 - rho^n) 1
      motion: b_n = J^n b_0 + (1-rho^n) 1
                    - (1-rho) sum_k f_k [ (I-J^n)(I-J)^-1 - l_k (l_k^n I - J^n)(l_k I - J)^-1 ] e_k
      quiet:  b_j = J^j b_40 + (1-rho^j) 1 - (1-rho) q (q^j I - J^j)(q I - J)^-1 t_40
    with l_k = q e_k. Rings cut. Returns input headings, and commands from the
    frozen part run along that closed-form input sequence."""
    A = axes(board)
    rho, mix = constants(board)
    M = averaging(board)
    n_b = len(A)
    I = np.eye(n_b)
    J = rho*((1-mix)*I+mix*M)
    body = board['body']
    h, p = body['exploration']['habituation'], board['material']['plasticity']
    q = math.exp(-DT/body['exploration']['renewal_s'])
    motion = np.maximum(0, np.tanh((A[:, 0]*v[0]+A[:, 1]*v[1])/body['drive']))
    e = np.exp(-DT*h*p*motion)
    f = (1-e)/(1-q*e)
    lam = q*e
    b0 = (1-rho**still)*np.ones(n_b)
    inv1 = np.linalg.inv(I-J)
    live = np.flatnonzero(f > 0)
    invl = {k: np.linalg.inv(lam[k]*I-J) for k in live}
    def motion_b(n):
        Jn = np.linalg.matrix_power(J, n)
        acc = np.zeros(n_b)
        for k in live:
            col = ((I-Jn)@inv1)[:, k]-lam[k]*((lam[k]**n*I-Jn)@invl[k])[:, k]
            acc += f[k]*col
        return Jn@b0+(1-rho**n)*np.ones(n_b)-(1-rho)*acc
    b40 = motion_b(steps)
    t40 = f*(1-lam**steps)
    invq = np.linalg.inv(q*I-J)
    def quiet_b(j):
        Jj = np.linalg.matrix_power(J, j)
        return Jj@b40+(1-rho**j)*np.ones(n_b)-(1-rho)*q*((q**j*I-Jj)@invq)@t40
    seq = [(1-rho**n)*np.ones(n_b) for n in range(1, still+1)]
    seq += [motion_b(n) for n in range(1, steps+1)]
    seq += [quiet_b(j) for j in range(1, max(quiet)+1)]
    act = np.zeros(board['part']['weights']['n'])
    cmd, inp = [], []
    for b in seq:
        x, y = A[:, :2].T@b
        sc = body['drive']/math.sqrt(x*x+y*y+.35)
        for _ in range(2):
            act, arrow = part_step(board['part'], act, (x*sc, y*sc))
        inp.append(angle((x, y)))
        cmd.append(angle(arrow))
    at = [still+steps-1]+[still+steps-1+k for k in quiet]
    return dict(input_during=inp[at[0]], input_quiet=[inp[i] for i in at[1:]],
                during=cmd[at[0]], quiet=[cmd[i] for i in at[1:]])


def part_step(part, old, a):
    """The frozen shelf arrow part (docs/frankenbolt/tissue.mjs field), probe input zero."""
    w = part['weights']
    W = w['W']
    nxt = np.zeros(w['n'])
    np.add.at(nxt, np.array(W['i']), np.array(W['w'])*old[np.array(W['j'])])
    isf = np.array(w['isf'], bool)
    fa = np.array(w['fa'])
    driven = a[0]*fa[:, 0]+a[1]*fa[:, 1]
    inner = (1-part['alpha'])*old+part['alpha']*np.tanh(np.array(w['A'])*old+nxt+np.array(w['base']))
    nxt = np.where(isf, driven, inner)
    sl = np.array(w['sl']) == 1
    rd = np.array(w['rd'])
    return nxt, np.array([(nxt*rd[:, 0])[sl].sum(), (nxt*rd[:, 1])[sl].sum()])


def command_law(board, steps=20, memory=None, rings=True, speeds=False):
    """Command heading at every step of a still newborn: the bend recurrence
    (whose direction the closed form gives) passed through the frozen part."""
    A = axes(board)[:, :2]
    rho, mix = constants(board)
    M = averaging(board)
    r = contacts(board, memory) if rings else np.zeros(len(A))
    b = np.zeros(len(A))
    act = np.zeros(board['part']['weights']['n'])
    out, sp = [], []
    for _ in range(steps):
        b = rho*((1-mix)*b+mix*(M@b))+(1-rho)*(1+r)
        x, y = A.T@b
        sc = board['body']['drive']/math.sqrt(x*x+y*y+.35)
        for _ in range(2):
            act, arrow = part_step(board['part'], act, (x*sc, y*sc))
        out.append(angle(arrow))
        sp.append(float(np.hypot(*arrow)))
    return (out, sp) if speeds else out


def random_labels(board, draws=20000, seed=0):
    """Polarity size if each spring's written direction were a coin flip."""
    A = axes(board)[:, :2]
    rng = np.random.default_rng(seed)
    s = rng.choice([-1., 1.], size=(draws, len(A)))@A
    size = np.hypot(s[:, 0], s[:, 1])
    actual = float(np.hypot(*A.sum(0)))
    return dict(rms=float(np.sqrt((A**2).sum())), median=float(np.median(size)),
                actual=actual, share_at_least=float((size >= actual).mean()))


def design(cloud, target):
    """Orientation signs that write `target` (command degrees) into the body:
    each spring is written so its axis has a positive part along the target."""
    A = axes(grow(cloud))[:, :2]
    g = np.array([math.cos(math.radians(-target)), math.sin(math.radians(-target))])
    return [1 if a@g >= 0 else -1 for a in A]


def balance(cloud):
    """Signs that make the springs' axes nearly cancel (greedy, largest first)."""
    A = axes(grow(cloud))[:, :2]
    order = np.argsort(-np.hypot(A[:, 0], A[:, 1]))
    signs, S = [0]*len(A), np.zeros(2)
    for k in order:
        signs[k] = 1 if np.hypot(*(S+A[k])) <= np.hypot(*(S-A[k])) else -1
        S += signs[k]*A[k]
    return signs


def number_dipole(board):
    """S written as a sum over points: S = sum_p w_p x_p, with
    w_p = sum over springs to lower-numbered points of 1/L minus the same over
    higher-numbered points. High numbers pull, low numbers push."""
    xyz = np.array(board['geometry']['xyz'])[:, :2]
    w = np.zeros(len(xyz))
    for i, j, L in board['bonds']:
        w[int(j)] += 1/L
        w[int(i)] -= 1/L
    return w, w@xyz


def fresh(folder, births=50, seed=31122026):
    """Pre-registered test (log/2026-12-16 prediction entry): designed
    headings and a balanced body. Writes fresh.json."""
    from sphero.roam import brain
    p = Path(folder)
    p.mkdir(parents=True, exist_ok=False)
    arms = [dict(name=f'cloud {c}, written toward {t}', cloud=c, orient=design(c, t), eps=1e-6)
            for c in (1, 2, 3) for t in (0, 90, 180, 270)]
    arms += [dict(name=f'cloud {c}, balanced', cloud=c, orient=balance(c), eps=1e-3) for c in (1, 2, 3)]
    out = []
    with brain() as call:
        for arm in arms:
            board = grow(cloud=arm['cloud'], orient=arm['orient'])
            law = birth_law(board)
            pred = command_law(board)
            spread = noise_law(board, arm['eps'])
            got = []
            for i in range(births):
                saved = newborn(board, seed+i, arm['eps'])
                r = call(dict(board=board, saved=saved, cut={}, samples=samples(0, 20)), 10)['rows']
                k = next((n for n, x in enumerate(r) if x['speed'] > 0), None)
                got.append(dict(index=k, first=raw(r[k]) if k is not None else None,
                                input=angle(r[k]['input']) if k is not None else None, settled=raw(r[-1])))
            moving = [g for g in got if g['first'] is not None]
            centre = law['first']
            dev = [((g['input']-centre+180) % 360-180) for g in moving]
            row = dict(name=arm['name'], cloud=arm['cloud'], eps=arm['eps'], polarity_size=law['polarity_size'],
                       predicted_input=law['first'], predicted_command_first=pred[0],
                       predicted_command_settled=pred[-1], predicted_input_sd=spread,
                       live=dict(births=births, moving=len(moving),
                                 input_mean=centre+statistics.fmean(dev) if dev else None,
                                 input_sd=statistics.pstdev(dev) if dev else None,
                                 command_first=[g['first'] for g in moving][:5],
                                 command_first_range=[min(g['first'] for g in moving), max(g['first'] for g in moving)] if moving else None,
                                 settled_mean=statistics.fmean(g['settled'] for g in got)))
            row['error_input'] = abs(statistics.fmean(dev)) if dev else None
            row['error_command_first'] = max(separation(pred[g['index']], g['first']) for g in moving) if moving else None
            row['error_command_settled'] = max(separation(pred[-1], g['settled']) for g in got)
            out.append(row)
            print(json.dumps({k: row[k] for k in ('name', 'polarity_size', 'predicted_input', 'error_input',
                                                  'predicted_input_sd', 'error_command_first', 'error_command_settled')}
                             | dict(live_sd=row['live']['input_sd'])), file=sys.stderr, flush=True)
    (p/'fresh.json').write_text(json.dumps(out, indent=1, allow_nan=False))
    return out


# ------------------------------------------------------------ live births ---
def separation(a, b):
    return abs((a-b+180) % 360-180)


def samples(first, n, v=(0., 0.)):
    return [dict(t=i/10, light=0, velocity=list(v), ports={}) for i in range(first, first+n)]


def newborn(board, seed, eps=1e-6):
    rng = random.Random(seed)
    return dict(time=None, light=None, bend=[rng.uniform(-eps, eps) for _ in board['bonds']],
                activity=[0]*board['part']['weights']['n'], familiar=[0]*len(board['bonds']))


def raw(row):
    return (-math.degrees(row['heading'])) % 360


def live_birth(call, board, seed, rings=True):
    out = call(dict(board=board, saved=newborn(board, seed), cut=dict(rings=not rings),
                    samples=samples(0, 20)), 10)
    rows = out['rows']
    k = next(i for i, x in enumerate(rows) if x['speed'] > 0)
    return dict(index=k, first=raw(rows[k]), settled=raw(rows[-1]), first_input=angle(rows[k]['input']),
                settled_input=angle(rows[-1]['input']), state=out['state'], memory=rows[-1].get('memory'))


def live_experience(call, board, state, v, quiet=(1, 10, 30, 100, 200)):
    out = call(dict(board=board, saved=state, cut=dict(rings=True),
                    samples=samples(20, 40, v)+samples(60, 200)), 10)
    r = out['rows']
    return dict(during=raw(r[39]), quiet=[raw(r[39+k]) for k in quiet],
                input_during=angle(r[39]['input']), input_quiet=[angle(r[39+k]['input']) for k in quiet])


def variants():
    rng = np.random.default_rng(16122026)
    out = [dict(name='cloud 1 (births genome)', genome={}),
           dict(name='cloud 2', genome=dict(cloud=2)),
           dict(name='cloud 3', genome=dict(cloud=3)),
           dict(name='cloud 1, slow recovery', genome=dict(recovery_ms=1400)),
           dict(name='cloud 1, fast recovery', genome=dict(recovery_ms=150)),
           dict(name='cloud 1, no diffusion', genome=dict(diffusion=0)),
           dict(name='cloud 1, strong diffusion', genome=dict(diffusion=6)),
           dict(name='cloud 1, double drive', genome=dict(drive_mps=.048))]
    n = len(grow()['bonds'])
    for k in range(12):
        out.append(dict(name=f'cloud 1, relabelled springs {k}',
                        genome=dict(orient=rng.choice([-1, 1], size=n).tolist())))
    return out


def run(folder, births=20, seed=20261216):
    from sphero.roam import brain
    p = Path(folder)
    p.mkdir(parents=True, exist_ok=False)
    rows = []
    with brain() as call:
        for spec in variants():
            board = grow(**spec['genome'])
            law = birth_law(board)
            cut = birth_law(board, rings=False)
            got = [live_birth(call, board, seed+i) for i in range(births)]
            cutlive = live_birth(call, board, seed, rings=False)
            # Ring output at rest from the live newborn (its only time-varying contact).
            mem = got[0]['memory']
            withmem = birth_law(board, memory=mem)
            firsts = [g['first'] for g in got]
            steps = command_law(board, memory=mem)
            row = dict(name=spec['name'], genome={k: v for k, v in spec['genome'].items() if k != 'orient'},
                       relabelled='orient' in spec['genome'], law=law, law_with_ring_output=withmem,
                       predicted_spread=noise_law(board, 1e-6),
                       live=dict(births=births, first_mean=statistics.fmean(firsts),
                                 first_range=[min(firsts), max(firsts)],
                                 first_sd=statistics.pstdev(firsts),
                                 settled=statistics.fmean(g['settled'] for g in got)),
                       rings_cut=dict(law_first=cut['first'], law_settled=cut['settled'],
                                      live_first=cutlive['first'], live_settled=cutlive['settled']),
                       live_input=dict(first=statistics.fmean(g['first_input'] for g in got),
                                       first_sd=statistics.pstdev(g['first_input'] for g in got),
                                       settled=statistics.fmean(g['settled_input'] for g in got)),
                       error_input=dict(first=separation(withmem['first'], statistics.fmean(g['first_input'] for g in got)),
                                        settled=separation(withmem['settled'], statistics.fmean(g['settled_input'] for g in got))),
                       command_law=dict(first=steps[got[0]['index']], settled=steps[-1]),
                       error_command=dict(first=separation(steps[got[0]['index']], statistics.fmean(firsts)),
                                          settled=separation(steps[-1], statistics.fmean(g['settled'] for g in got))),
                       error=dict(first=separation(law['first'], statistics.fmean(firsts)),
                                  settled=separation(withmem['settled'],
                                                     statistics.fmean(g['settled'] for g in got)),
                                  cut_first=separation(cut['first'], cutlive['first']),
                                  cut_first_input=separation(cut['first'], cutlive['first_input']),
                                  cut_settled=separation(cut['settled'], cutlive['settled'])))
            if not spec['genome'] or spec['genome'].keys() == {'cloud'}:
                naive = live_birth(call, board, seed, rings=False)['state']
                exp = []
                for deg in range(0, 360, 45):
                    v = [round(.05*math.cos(math.radians(deg)), 14), round(-.05*math.sin(math.radians(deg)), 14)]
                    pred = experience_law(board, v)
                    exact = history_law(board, v)
                    got_e = live_experience(call, board, naive, v)
                    exp.append(dict(move=deg, predicted=pred, exact=exact, live=got_e,
                                    exact_input_error=max(separation(a, b) for a, b in zip(
                                        [exact['input_during'], *exact['input_quiet']],
                                        [got_e['input_during'], *got_e['input_quiet']])),
                                    exact_command_error=max(separation(a, b) for a, b in zip(
                                        [exact['during'], *exact['quiet']], [got_e['during'], *got_e['quiet']])),
                                    input_error_during=separation(pred['during'], got_e['input_during']),
                                    input_error_quiet=[separation(a, b) for a, b in zip(pred['quiet'], got_e['input_quiet'])],
                                    command_error_during=separation(pred['command_during'], got_e['during']),
                                    command_error_quiet=[separation(a, b) for a, b in zip(pred['command_quiet'], got_e['quiet'])]))
                row['experience'] = exp
            row['random_labels'] = random_labels(board) if not spec['genome'] or 'cloud' in spec['genome'] else None
            rows.append(row)
            print(json.dumps(dict(name=row['name'], law=round(law['first'], 3), live=round(row['live']['first_mean'], 3),
                                  err=round(row['error']['first'], 4), cut=round(row['error']['cut_first'], 4),
                                  settled_err=round(row['error']['settled'], 4),
                                  input_err=round(row['error_input']['first'], 5),
                                  cmd_err=[round(x, 5) for x in row['error_command'].values()])), file=sys.stderr, flush=True)
    (p/'development.json').write_text(json.dumps(rows, indent=1, allow_nan=False))
    return rows


def page(path=ROOT/'docs/frankenbolt/heading-data.js', results=ROOT/'frankenbolt-heading'):
    """Bodies, frozen parts and Python's numbers for the toy and its replay check."""
    clouds = {}
    for c in (1, 2, 3):
        b = grow(c)
        rho, mix = constants(b)
        port = b['body']['ports']['ring_memory']
        w = b['part']['weights']
        clouds[c] = dict(
            xyz=b['geometry']['xyz'], bonds=b['bonds'],
            isf=[int(x) for x in w['isf']], rho=rho, mix=mix, drive=b['body']['drive'],
            habituation=b['body']['exploration']['habituation'], plasticity=b['material']['plasticity'],
            renewal=b['body']['exploration']['renewal_s'],
            contact=[port['sites'][0], b['body']['whole']['afferent_gain']*.25],
            part=dict(alpha=b['part']['alpha'], n=w['n'], W=w['W'], A=w['A'], base=w['base'], isf=w['isf'],
                      fa=w['fa'], sl=w['sl'], rd=w['rd']))
    expect = []
    for c in (1, 2, 3):
        for kind, signs in [('numbered', None), *[(f'toward {t}', design(c, t)) for t in (0, 90, 180, 270)],
                            ('balanced', balance(c))]:
            b = grow(c, orient=signs)
            L = birth_law(b)
            cmd, sp = command_law(b, speeds=True)
            row = dict(cloud=c, kind=kind, size=L['polarity_size'], first_input=L['first'],
                       settled_input=L['settled'], command=cmd, speed=sp)
            if kind == 'numbered':
                row['experience'] = []
                for deg in range(0, 360, 45):
                    v = [.05*math.cos(math.radians(deg)), -.05*math.sin(math.radians(deg))]
                    e = experience_law(b, v)
                    row['experience'].append(dict(move=deg, during=e['during'], hold=e['hold'], quiet=e['quiet']))
            expect.append(row)
    data = dict(clouds=clouds, expect=expect, dt=DT)
    path.write_text('// Generated by `python -m mendel.heading page`. Bodies of the T1 genome (clouds 1-3),\n'
                    '// their frozen arrow parts and the Python law\'s numbers for docs/frankenbolt/heading-check.cjs.\n'
                    'window.HEADING = '+json.dumps(data, separators=(',', ':'), allow_nan=False)+';\n')
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('task', choices=['law', 'run', 'fresh', 'predict', 'page'])
    ap.add_argument('out', nargs='?')
    a = ap.parse_args()
    if a.task == 'law':
        b = grow()
        print(json.dumps(dict(birth=birth_law(b), rings_cut=birth_law(b, rings=False),
                              spread=noise_law(b, 1e-6), labels=random_labels(b)), indent=1))
    elif a.task == 'predict':
        for c in (1, 2, 3):
            for t in (0, 90, 180, 270):
                b = grow(cloud=c, orient=design(c, t))
                L = birth_law(b)
                print(f'cloud {c} toward {t}: |S| {L["polarity_size"]:.2f} input {L["first"]:.3f} '
                      f'command first {command_law(b)[0]:.3f} settled {command_law(b)[-1]:.3f}')
            b = grow(cloud=c, orient=balance(c))
            L = birth_law(b)
            print(f'cloud {c} balanced: |S| {L["polarity_size"]:.4f} ring-shifted input {L["first"]:.2f} '
                  f'sd at eps 1e-3 {noise_law(b, 1e-3):.2f} deg')
    elif a.task == 'page':
        print(page())
    elif a.task == 'fresh':
        fresh(a.out)
    else:
        run(a.out)
