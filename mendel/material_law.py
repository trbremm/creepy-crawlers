"""One law for the T1 tissue: where a body wants to go, what its dents hold and how long they last.

Three results described the same 107 springs separately:
  - the inborn heading is the sum of spring arrows read low-to-high point number (mendel/heading.py, L220);
  - a seam is a latch on its familiarity contrast, so silence never erases a dent (frankenbolt-dents, L218);
  - Aster (volumes/aster.mjs) pushes each bend by the seam's sign times an elastic strain.

They are one linear tissue with one sign per spring. With u the drive on every spring,

    bends    b = K u,                 K = [I + kappa (I - M)]^-1      (heading.smoother)
    heading  H = sum_k s_k a_k b_k    the arrows of the *oriented* springs (sign s_k flips spring k)
    load     L = (M - I) K u          M rows sum to 1, so a uniform drive loads nothing
    latch    spring k turns when s_k L_k >= bar_k, and only then

and u = 1 + r - f - s * x: rest, receptor contacts r, familiarity f (which motion habituates a spring
depends on its sign) and any push x that a genome writes through the sign (Aster's strain).

Consequences used and tested in pandora/material_law.py:
  * heading of any sign map = heading.command_law on the oriented board (s = +1 everywhere is PR 428);
  * in silence f -> 0 and x -> 0, so the resting load L* = (M - I) K (1 + r) does not depend on the
    signs: a dent lasts forever iff every |L*_k| stays under the bar (theta for plain seams, L_c for
    fatigue, and also L_c for load-following resistance, which only shrinks the margin);
  * a push written through the sign loads its own spring by d_k * x_k whatever the sign, because
    s_k * L_k picks up d_k * s_k^2 * x_k. Positive x keeps turning the spring back and forth; negative x
    locks it. For Aster x_k = 2 rho C tanh(a_k . roll / drive) at a steady, unanswered push.

The hypercloud (volumes/hypercloud.mjs, under Aster) adds a delayed restoring force on each bend.
Linearised, x' = -a x - k x(t - lag) with a = 1/recovery and k = restoring * 3 sech^2(3(b-1)) *
m/(0.25+m) / recovery (m = the cloud's mass round the spring). Silence is silent only when that loop
is stable: k < a at any lag, otherwise lag < tau_c = arccos(-a/k) / sqrt(k^2 - a^2). An unstable loop
makes rest a clock, every bend swings, and the swing, not the resting load, decides whether dents last
(LOG 2026-12-16 22:35).
"""
import math
import numpy as np
from . import heading as H

DT = .1


def oriented(board, sign):
    """The same body with spring k read high-to-low where sign[k] < 0 (volumes/seams.mjs orient)."""
    out = dict(board)
    out['bonds'] = [[b, a, l] if s < 0 else [a, b, l] for (a, b, l), s in zip(board['bonds'], sign)]
    return out


def contrast(board):
    """C with L = C u. Rows sum to 0; d = -diag is each spring's own weight (0.30-0.47 on cloud 1)."""
    K, _ = H.smoother(board)
    M = H.averaging(board)
    return (M-np.eye(len(M)))@K


def heading(board, sign, steps=20, memory=None, rings=False):
    """Command heading after `steps` of stillness for a fresh brain holding this sign map."""
    return H.command_law(oriented(board, sign), steps=steps, memory=memory, rings=rings)[-1]


def presence(board, ports=()):
    """Availability contacts of other ports that are connected but read zero (gain * 0.25 on the
    port's first site, as volumes/curious.mjs feeds every present port)."""
    r = np.zeros(len(board['bonds']))
    whole = board['body']['whole']
    for name in ports:
        gain = whole['feedback_gain'] if name.startswith('applied_') else whole['afferent_gain']
        r[board['body']['ports'][name]['sites'][0]] += gain*.25
    return r


def resting_load(board, memory=None, ports=()):
    """Load every spring settles at in silence. Independent of the signs."""
    return contrast(board)@(1+H.contacts(board, memory)+presence(board, ports))


def ring_worst(board, ports=()):
    """Largest |resting load| over every settled state of the two bit rings (each +-0.8 or 0)."""
    worst = np.zeros(len(board['bonds']))
    for a in (-.8, 0., .8):
        for b in (-.8, 0., .8):
            worst = np.maximum(worst, abs(resting_load(board, [a]*6+[b]*6, ports)))
    return worst


def bar(board):
    """Load a spring must hold in silence before it turns.

    Plain seams: the threshold. With fatigue (resistance) or load following (critical_stream) the
    resistance settles where recovery toward theta balances fatigue toward `low`; it falls to the
    load itself at L_c, the root of l^2 + l(theta Tf/Tr - low) - theta^2 Tf/Tr = 0."""
    theta = board['polarity']['threshold']
    if 'resistance' not in board:
        return theta
    r = board['resistance']
    p = theta*r['fatigue_s']/r['recovery_s']-r['low']
    return (-p+math.sqrt(p*p+4*theta*theta*r['fatigue_s']/r['recovery_s']))/2


def effort_push(board, roll):
    """Aster: the bend push x_k a steady unanswered roll writes through each spring's sign.

    Elastic trace = fast + slow -> 2 * tanh(request_k) (felt 0, learned forecast 0). Each step the
    bend loses s_k * C (1 - rho) * elastic before relaxing by rho, the same as adding
    s_k * rho * C * elastic to the drive u."""
    if 'aster' not in board:
        return np.zeros(len(board['bonds']))
    rho = math.exp(-DT/board['body']['recovery'])
    A = H.axes(board)[:, :2]
    load = np.tanh(A@np.asarray(roll, float)/board['body']['drive'])
    return rho*board['aster']['compliance']*2*load


def self_drive(board, roll):
    """d_k x_k: how hard an unanswered push drives spring k toward turning, whatever its sign."""
    return -np.diag(contrast(board))*effort_push(board, roll)


def law(board, sign=None, roll=(0., 0.), ports=()):
    sign = np.ones(len(board['bonds'])) if sign is None else np.asarray(sign)
    worst = ring_worst(board, ports)
    drive = self_drive(board, roll)
    hi = board.get('resistance', {}).get('high', board['polarity']['threshold'])
    loop = cloud_loop(board)
    return dict(heading=heading(board, sign), bar=bar(board), resting_worst=float(worst.max()),
                cloud=loop, silence_safe=bool(worst.max() < bar(board) and loop['stable']),
                buzz=[int(k) for k in np.where(drive > hi)[0]],
                lock=[int(k) for k in np.where(drive < 0)[0]])


def cloud_mass(board, stretch=0.):
    """Steady mass the hypercloud gathers round each spring from its own and its neighbours' history."""
    g = board['cloud']
    n = len(g['centers'])
    lag = g['delay_s']+g['extension_s']*stretch
    width = g['width_s']*(1+.5*stretch)
    reach = 2*g['radius']+g['dilation']*2*stretch
    m = np.zeros(n)
    for j in range(n):
        for k in range(1, int((lag+1.5*width)/DT)+2):
            section = 1-((k*DT-lag)/width)**2
            if section <= 0:
                continue
            for i, d2 in g['pairs'][j]:
                over = section-d2/reach**2
                if over > 0:
                    m[i] += DT/width*over**2
    return m


def cloud_loop(board, bend=None, stretch=0.):
    """Stability of the delayed restoring loop: k/a per spring, tau_c of the mean spring, the lag."""
    if 'cloud' not in board:
        return dict(present=False, stable=True)
    g, a = board['cloud'], 1/board['body']['recovery']
    bend = np.ones(len(board['bonds'])) if bend is None else np.asarray(bend)
    m = cloud_mass(board, stretch)
    k = g['restoring']*3/np.cosh(3*(bend-1))**2*m/(.25+m)/board['body']['recovery']
    km = float(k.mean())
    lag = g['delay_s']+g['extension_s']*stretch
    tau = math.acos(-a/km)/math.sqrt(km*km-a*a) if km > a else None
    return dict(present=True, ratio_min=float((k/a).min()), ratio_mean=km/a, tau_c=tau, lag=lag,
                onset_period=2*math.pi/math.sqrt(km*km-a*a) if km > a else None,
                restoring_edge=g['restoring']*a/km, stable=bool(tau is None or lag < tau))
