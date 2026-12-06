import os, sys, numpy as np, torch, torch.nn.functional as F
os.environ['PRESS'] = '2'; os.environ['REC'] = '1'; sys.path.insert(0, '/home/user/trbremm/creepy-crawlers/walk')
import tenttouch as T, tentacle as tt
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
net = T.Brain(); net.load_state_dict(torch.load('/home/user/trbremm/creepy-crawlers/walk/runs/ttouch2_shared_2.pt')); net.eval()
cases = [('round', 0.07, 0.0, 3, 0.5, 1, 0.02), ('square', 0.08, 0.3, 2, 0.4, -1, 0.02), ('long', 0.09, 0.2, 4, 0.6, 1, 0.02), ('long', 0.06, 1.2, 6, 0.5, -1, 0.02)]
n = 8; sl = tt.LENGTH / n; Xs, Zs = T.skin_points(n); rng = np.random.default_rng(5)
runs = []
for sh, sz, rot, seg, al, side, dp in cases:
    skin, lab = T.episode(n, sh, sz, rot, seg, al, side, dp, rng=rng)
    x = torch.from_numpy(skin[None].astype(np.float32)); h = x.new_zeros(1, n, T.HID); z = x.new_zeros(1, 1, T.HID); outs = []
    with torch.no_grad():
        for t in range(T.NT):
            nb = torch.cat([torch.cat([z, h[:, :-1]], 1), torch.cat([h[:, 1:], z], 1)], 2); m = net.msg(nb)
            h = net.cells[0](torch.cat([x[:, t], m], 2).reshape(n, -1), h.reshape(n, -1)).reshape(1, n, T.HID)
            w = net.where(h); att = F.softmax(w[..., 0], 1); p = (att[..., None] * h).sum(1); wh = net.what(p)
            outs.append((torch.sigmoid(net.imag(p)).reshape(T.G, T.G).numpy(), int(w[0, :, 0].argmax()), float(torch.sigmoid(w[0, int(w[0, :, 0].argmax()), 1])), float(w[0, int(w[0, :, 0].argmax()), 2]) > 0, int(wh[0, :3].argmax()), float(torch.exp(wh[0, 3]))))
    runs.append((sh, sz, rot, seg, al, side, dp, skin, lab, outs))
fig, axs = plt.subplots(2, len(cases), figsize=(3.1 * len(cases), 6.6))
cx = np.linspace(-0.5, 0.5, 201); cz = np.linspace(0, tt.LENGTH, 321); CX, CZ = np.meshgrid(cx, cz, indexing='ij')
def draw(i):
    tt_ = (i + 1) * T.DT * T.TICK
    for j, (sh, sz, rot, seg, al, side, dp, skin, lab, outs) in enumerate(runs):
        a = axs[0, j]; a.clear(); a.set_xlim(-0.45, 0.45); a.set_ylim(tt.LENGTH + 0.05, -0.05); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
        for k in range(n): a.plot([0, 0], [k * sl, (k + 1) * sl], color=(0.75, 0.35, 0.55), lw=2 + 10 * tt.radii(n)[k] / tt.R0, solid_capstyle='round')
        zc = (seg + al) * sl; sd = T.sdf(T.SHAPES.index(sh), sz, rot, lab['xs'][i], zc, CX, CZ)
        a.contourf(cx, cz, (sd.T < 0).astype(float), levels=[0.5, 1.5], colors=['0.75'])
        P = np.expm1(skin[i]).reshape(n, 2, T.K)
        for s_ in range(2):
            m_ = P[:, s_].ravel() > 0.05; a.scatter(Xs[:, s_].ravel(), Zs[:, s_].ravel(), s=4 + 6 * np.minimum(P[:, s_].ravel(), 15), c=np.where(m_, 'red', '0.85'), zorder=3)
        a.set_title(f'{sh} {100 * sz:.0f} cm, segment {seg}' + ('  (never felt)' if seg in (0, 6, 7) else '') + f'\nt {tt_:.2f} s', fontsize=8)
        img, ps, pa, pside, pshape, psize = outs[i]; b = axs[1, j]; b.clear()
        b.imshow(img.T, origin='upper', cmap='Purples', vmin=0, vmax=1, extent=[-18, 18, 18, -18]); b.axvline(0, c=(0.75, 0.35, 0.55), lw=6); b.set_xticks([]); b.set_yticks([])
        b.set_title(f'imagines: {T.SHAPES[pshape]} {100 * psize:.0f} cm\nat segment {ps}, {"right" if pside else "left"}', fontsize=8)
    axs[0, 0].set_ylabel('the world (red = pressure points squeezed)', fontsize=8); axs[1, 0].set_ylabel("the tentacle's drawing (its own frame)", fontsize=8)
FuncAnimation(fig, draw, frames=range(T.NT)).save('/mnt/project-files/creepy-crawlers/tentacle/videos/touch_double_press.gif', writer=PillowWriter(fps=15)); print('ok')
