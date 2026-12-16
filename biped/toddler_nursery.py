"""One continuous life in a spring harness. No walking reference or phase clock."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import mujoco as mj
import numpy as np

if __package__:
    from .toddler_body import toddler_xml
else:
    from toddler_body import toddler_xml

SIDES = ("right", "left")
CAP = 12  # space per segment, including the founding cell
DT = .02


def nursery(support):
    root = ET.fromstring(toddler_xml())
    world = root.find("worldbody")
    chest = world.find(".//body[@name='chest']")
    straps = ET.SubElement(root, "tendon")
    for side, y in zip(SIDES, (-.085, .085)):
        ET.SubElement(world, "site", name=side+"_hook", pos=f"0 {y} 1.25", size=".005")
        ET.SubElement(chest, "site", name=side+"_strap", pos=f"0 {y} .135", size=".005")
        tendon = ET.SubElement(straps, "spatial", name=side, width=".004",
                               rgba=".9 .65 .3 1", stiffness=str(support), damping="23",
                               springlength="0 .46")
        for suffix in ("_hook", "_strap"):
            ET.SubElement(tendon, "site", site=side+suffix)
    m = mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    # Passive joint elasticity around the model's rest angles, shared by all arms.
    joints = m.actuator_trnid[:, 0]
    m.jnt_stiffness[joints] = m.actuator_ctrlrange[:, 1]*1.25
    m.dof_damping[m.jnt_dofadr[joints]] *= 2
    d = mj.MjData(m)
    mj.mj_forward(m, d)
    return m, d


class Tissue:
    def __init__(self, m, d, seed):
        self.rng = np.random.default_rng(seed)
        self.spark = np.random.default_rng(seed+10000)
        self.n = m.nbody-1
        self.ids = np.arange(1, m.nbody)
        self.offset = np.zeros((self.n, 3))
        self.base = d.geom_xpos[m.body_geomadr[1:]].copy()
        self.gene = self.rng.normal(size=(self.n, 5))
        self.state = np.zeros(self.n)
        self.food = np.zeros(self.n)
        self.noise = np.zeros(self.n)
        self.birth = [dict(t=0, segment=m.body(i).name) for i in self.ids]
        self.joints = m.actuator_trnid[:, 0]
        self.segment = m.jnt_bodyid[self.joints]-1
        self.receptor = self.rng.choice([-1., 1.], m.nu)
        self.polarity = self.rng.choice([-1., 1.], m.nu)
        self.connect(m)

    def connect(self, m):
        # Rest-frame wiring within and across anatomically adjacent segments.
        p = self.base[self.ids-1] + self.offset
        dist = np.linalg.norm(p[:, None]-p, axis=2)
        adjacent = m.body_parentid[self.ids, None] == self.ids
        links = (self.ids[:, None] == self.ids) | adjacent | adjacent.T
        w = links * np.exp(-dist/.10)
        np.fill_diagonal(w, 0)
        self.w = w / np.maximum(w.sum(axis=1, keepdims=True), 1e-10)

    def bud(self, m, time):
        counts = np.bincount(self.ids, minlength=m.nbody)
        parents = []
        for i in np.flatnonzero(self.food >= 1):
            segment = self.ids[i]
            if counts[segment] < CAP:
                parents.append(i)
                counts[segment] += 1
        if not parents:
            return
        ids = self.ids[parents]
        self.food[parents] *= .25
        self.food = np.r_[self.food, self.food[parents]]
        self.state = np.r_[self.state, self.state[parents]]
        self.gene = np.vstack((self.gene, self.gene[parents]+self.rng.normal(
            0, .45, (len(ids), 5))))
        gid = m.body_geomadr[ids]
        radius = m.geom_size[gid].copy()
        capsule = m.geom_type[gid] == mj.mjtGeom.mjGEOM_CAPSULE
        radius[capsule] = radius[capsule][:, [0, 0, 1]]
        # Store offsets in the neutral body frame. Capsules run along the limb.
        delta = self.rng.uniform(-.45, .45, radius.shape)*radius
        new = np.clip(self.offset[parents]+delta, -.55*radius, .55*radius)
        self.offset = np.vstack((self.offset, new))
        self.ids = np.r_[self.ids, ids]
        for i, parent in zip(ids, parents):
            self.birth.append(dict(t=time, segment=m.body(i).name, parent=int(parent)))
        self.connect(m)

    def tick(self, m, d, touch, mode, time):
        self.noise = .94*self.noise + .34*self.spark.normal(size=self.n)
        def local(values):
            return np.bincount(self.segment, self.receptor*values, minlength=self.n)
        angle = local(d.qpos[m.jnt_qposadr[self.joints]])
        speed = local(d.qvel[m.jnt_dofadr[self.joints]])
        idx = self.ids-1
        a, v, skin, intrinsic, coupling = self.gene.T
        nearby = self.w @ self.state
        drive = (a*np.tanh(angle[idx]) + v*np.tanh(speed[idx]/5)
                 + skin*touch[idx] + coupling*nearby)
        drive[:self.n] += intrinsic[:self.n]*self.noise
        # Same incoming state, remove only messages from daughters.
        cut = drive[:self.n] - coupling[:self.n]*(self.w[:self.n, self.n:] @ self.state[self.n:])
        before = self.state[:self.n].copy()
        self.state += .24*(np.tanh(drive)-self.state)
        def readout(signal):
            return .34*self.polarity*signal[self.segment]
        output = readout(self.state)
        effect = np.max(abs(output-readout(before+.24*(np.tanh(cut)-before))))
        if mode in ("grow", "no-feed"):
            self.food += DT*(.24*abs(self.state) + .25*touch[idx]*(mode == "grow")
                             + .16*np.tanh(abs(speed[idx])/4))
            self.bud(m, time)
        return output, float(effect)


def live(seed, mode, seconds, support, frames=None):
    m, d = nursery(support)
    cells = Tissue(m, d, seed)
    soles = [m.geom(s+"_sole").id for s in SIDES]
    feet = m.geom_bodyid[soles]-1
    force = np.zeros(6)
    events, samples = [], []
    loaded = [False]*2
    lifted = [None]*2
    peak = 0.
    for tick in range(round(seconds/DT)):
        t = round(tick*DT, 3)
        mj.mj_forward(m, d)
        load = np.zeros(m.nbody-1)
        for k, contact in enumerate(d.contact):
            mj.mj_contactForce(m, d, k, force)
            for geom in contact.geom:
                if m.geom_bodyid[geom]:
                    load[m.geom_bodyid[geom]-1] += force[0]
        action, effect = cells.tick(m, d, np.tanh(load/30), mode, t)
        peak = max(peak, effect)
        d.ctrl[:] = 0 if mode == "passive" else m.actuator_ctrlrange[:, 1]*action
        for i, gid in enumerate(soles):
            gap = d.geom_xpos[gid, 2]-abs(d.geom_xmat[gid, 6:]) @ m.geom_size[gid]
            if load[feet[i]] > 10:
                if lifted[i] is not None:
                    events.append(dict(side=SIDES[i], lift=lifted[i], land=t))
                lifted[i] = None
                loaded[i] = True
            elif gap > .008 and loaded[i]:
                lifted[i], loaded[i] = t, False
        if tick % 5 == 0:
            samples.append(dict(t=t, cells=len(cells.ids), pelvis=d.qpos[:3].round(5).tolist(),
                                feet_N=load[feet].round(2).tolist(), cut=float(effect)))
            if frames is not None:
                frames.append((d.qpos.copy(), cells.ids.copy(), cells.offset.copy(),
                               cells.state.copy(), load[feet].copy(), t))
        mj.mj_step(m, d, nstep=round(DT/m.opt.timestep))
        if abs(d.time-t-DT) > .00001 or not np.isfinite(d.qpos).all():
            raise ArithmeticError("simulation interrupted")
    print(seed, mode, len(cells.ids), "cells", len(events), "returns",
          "min hip", min(r["pelvis"][2] for r in samples), "cut", round(peak, 5),
          "end", d.qpos[:3].round(3), flush=True)
    return dict(seed=seed, mode=mode, births=cells.birth, events=events,
                peak_cut_fraction=peak, samples=samples)




def render(frames, path, support, seed):
    from PIL import Image, ImageDraw, ImageFont
    m, d = nursery(support)
    m.geom_rgba[1:] = [.55, .78, .92, .32]
    m.geom_rgba[0] = [.09, .16, .22, 1]
    m.vis.headlight.ambient[:] = .6
    m.vis.headlight.diffuse[:] = .65
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:] = (0, 0, .48)
    cam.azimuth, cam.elevation, cam.distance = 201, -9, 1.53
    def font(n):
        try:
            return ImageFont.truetype("segoeui.ttf", n)
        except OSError:
            return ImageFont.load_default(size=n)
    small, large = font(16), font(30)
    images = []
    with mj.Renderer(m, 448, 400) as renderer:
        for pose, ids, offsets, states, loads, t in frames:
            d.qpos[:] = pose
            mj.mj_forward(m, d)
            renderer.update_scene(d, camera=cam)
            scene = renderer.scene
            for y in np.arange(-.7, .71, .1):
                mj.mjv_initGeom(scene.geoms[scene.ngeom], mj.mjtGeom.mjGEOM_BOX,
                                np.array([.55, .001, .0002]), np.array([0., y, 0.]),
                                np.eye(3).ravel(), np.array([.21, .32, .39, 1.], dtype='f'))
                scene.ngeom += 1
            xyz = d.geom_xpos[m.body_geomadr[ids]] + np.einsum(
                'nij,nj->ni', d.xmat[ids].reshape(-1, 3, 3), offsets)
            for i, (p, state) in enumerate(zip(xyz, states)):
                color = (1., .63, .17) if i < m.nbody-1 else (.08, 1., .8)
                mj.mjv_initGeom(scene.geoms[scene.ngeom], mj.mjtGeom.mjGEOM_SPHERE,
                                np.full(3, .007+.006*abs(state)), p, np.eye(3).ravel(),
                                np.array([*color, 1.], dtype='f'))
                scene.ngeom += 1
            pic = Image.new("RGB", (602, 448), "#102031")
            pic.paste(Image.fromarray(renderer.render()), (0, 0))
            draw = ImageDraw.Draw(pic)
            def label(y, text, color="#eaf4fc", face=small):
                draw.text((420, y), text, fill=color, font=face)
            label(22, f"NURSERY    /    {seed}", "#9cb6ca")
            label(55, f"{t:04.1f} s", face=large)
            label(120, f"{len(ids)} cells", face=large)
            label(164, "16 founders", "#ffba56")
            label(188, f"{len(ids)-16} descendants", "#42f8ce")
            label(240, "FLOOR LOAD", "#9cb6ca")
            for j, side in enumerate(SIDES):
                y = 273 + 57*j
                label(y, f"{side.title()}     {loads[j]:.0f} N")
                draw.rectangle((420, y+28, 578, y+35), fill="#294054")
                if loads[j] > 0:
                    draw.rectangle((420, y+28, 420+min(158, loads[j]*2), y+35), fill="#83d7ff")
            label(404, "Elastic support", "#9cb6ca")
            images.append(pic.quantize(128))
    with path.open("xb") as f:
        images[0].save(f, format="GIF", save_all=True, append_images=images[1:],
                       duration=100, loop=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=47)
    parser.add_argument("--mode", choices=("grow", "founders", "passive", "no-feed"), default="grow")
    parser.add_argument("--support", type=float, default=500, help="N/m per strap")
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--compare", action="store_true", help="all modes and three seeds")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--gif", type=Path, help="single replay with Pillow")
    args = parser.parse_args()
    if args.seconds < 1 or not 0 <= args.support <= 1000:
        parser.error("use positive seconds and 0-1000 N/m")
    if args.compare and args.gif:
        parser.error("choose a single run to render")
    cases = [(args.seed, args.mode)]
    if args.compare:
        cases = [(s, k) for s in (11, 29, 47) for k in ("passive", "founders", "grow", "no-feed")]
    frames = [] if args.gif else None
    runs = [live(s, k, args.seconds, args.support, frames) for s, k in cases]
    if args.out:
        with args.out.open("x") as f:
            json.dump(dict(support=args.support, seconds=args.seconds, runs=runs), f, allow_nan=False)
    if args.gif:
        render(frames, args.gif, args.support, args.seed)


if __name__ == "__main__":
    main()
