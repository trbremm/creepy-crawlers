/** Spatial joint and contact bridges for the feeding tentacles. */
import { makeSchooledReflex } from '../memory/local-reflex.mjs';

export const WALL_DEPTH = 0.16;
export const MOUTH_DEPTH = -0.12;

export function addDepthJoints(tree) {
  return tree.replace(/(<joint name="j(\d+)" type="hinge" axis="0 1 0"([^>]*)\/>)/g,
    (_, joint, k, parameters) => `${joint}<joint name="k${k}" type="hinge" axis="1 0 0"${parameters}/>`);
}

export function depthMuscles(act) {
  return act.replace(/<general name="m([RL])(\d+)" joint="j\d+"([^>]*)\/>|<adhesion[^>]*\/>/g,
    (_, side, k, parameters) => !side ? '' : `<general name="m${side === 'R' ? 'F' : 'B'}${k}" joint="k${k}"${parameters}/>`);
}

export function points3(data, arm, segmentLength) {
  const points = arm.bid.map(b => Array.from(data.xpos.subarray(3 * b, 3 * b + 3)));
  const last = arm.bid.at(-1), root = points.at(-1);
  points.push(root.map((v, ax) => v - segmentLength * data.xmat[9 * last + 3 * ax + 2]));
  return points;
}

export function jacobian(data, joint, point) {
  const start = joint * 3;
  const [x, y, z] = data.xaxis.subarray(start, start + 3);
  const [a, b, c] = point.map((v, k) => v - data.xanchor[start + k]);
  return [y * c - z * b, z * a - x * c, x * b - y * a];
}

const clamp = (x, bound) => Math.max(-bound, Math.min(bound, x));

export function makeDepthReflex(part, filtered = false) {
  return { cell: makeSchooledReflex(part), last: 0, angle: 0, load: 0,
           pending: 0, referenceLoad: 0, charge: 0, inputCharge: filtered ? [0, 0] : null };
}

export function updateDepthReflex(reflex, angle, signedLoad, load) {
  // Acceptance requires measured joint travel in the issued direction.
  const accepted = !!reflex.last && reflex.last * (angle - reflex.angle) >= 0.001;
  if (accepted) {
    reflex.pending = reflex.last;
    reflex.referenceLoad = reflex.load;
  }
  const relief = reflex.pending && load <= 0.65 * reflex.referenceLoad ? -reflex.pending : 0;
  if (relief) reflex.pending = 0;
  let input = clamp(signedLoad / 4, 8);
  if (reflex.inputCharge) {
    const stored = reflex.inputCharge;
    stored[0] = Math.min(8, 0.75 * stored[0] + 0.25 * Math.max(input, 0));
    stored[1] = Math.min(8, 0.75 * stored[1] + 0.25 * Math.max(-input, 0));
    input = stored[0] - stored[1];
    if (Math.abs(input) < 0.5) input = 0;
  }
  const command = reflex.cell(input, relief, accepted);
  reflex.charge = command.charge;
  reflex.angle = angle;
  reflex.load = load;
  // The bridge leaves excessive raw load to body mechanics and the ordinary drive.
  reflex.last = load >= 120 ? 0 : command.action;
  return { action: reflex.last, accepted, relieved: !!relief, limited: load >= 120 };
}

export function driveDepth(sim, arm, tip, target, contactLoad, signedLoad, feedback = null) {
  const {m, d} = sim;
  const axis = arm.depth;
  const J = axis.joints.map(joint => jacobian(d, joint, tip)[1]);
  const velocity = J.reduce((sum, j, k) => sum + j * d.qvel[axis.dof[k]], 0);
  for (let k = 0; k < J.length; k++) {
    const pos = axis.pos[k], neg = axis.neg[k], dof = axis.dof[k], jid = axis.joints[k];
    const q = d.qpos[axis.qa[k]], v = d.qvel[dof];
    const gain = m.actuator_gainprm[10 * pos];
    const raw = d.qfrc_bias[dof] - d.qfrc_gravcomp[dof] + m.jnt_stiffness[jid] * q +
      gain * (9 * J[k] * (target - tip[1]) - 3 * J[k] * velocity - 0.4 * q);
    const load = contactLoad[k];
    let offset = 0;
    if (axis.reflex) {
      const input = feedback?.gains ? signedLoad[k] * feedback.gains[k] : signedLoad[k];
      const reflex = axis.reflex[k];
      const previous = feedback?.recruit ? {action: reflex.last, angle: reflex.angle, load: reflex.load} : null;
      const result = updateDepthReflex(reflex, q, input, load);
      feedback?.observe?.(result, load);
      const assistance = previous ? feedback.recruit(k, {
        ...result, previous, angle: q, load,
        lever: jacobian(d, axis.joints[k], arm.P3[k + 1])[1],
      }) : 0;
      offset = gain * 0.28 * (result.action || assistance);
      if (result.action) sim.depthStats.acts++;
      if (result.accepted) sim.depthStats.accepted++;
      if (result.relieved) sim.depthStats.relief++;
      if (result.limited) sim.depthStats.limited++;
    }
    const torque = clamp(raw + offset, gain);
    let common = 0.28, difference = 0;
    for (let i = 0; i < 2; i++) {
      difference = (torque - m.actuator_gainprm[10 * pos + 1] * common * q
                           - m.actuator_gainprm[10 * pos + 2] * common * v) / gain;
      common = Math.min(1, Math.max(common, Math.abs(difference)));
    }
    d.ctrl[pos] = Math.min(1, Math.max(0, (common + difference) / 2));
    d.ctrl[neg] = Math.min(1, Math.max(0, (common - difference) / 2));
  }
}
