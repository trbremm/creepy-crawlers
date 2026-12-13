/** Spatial joint and contact bridges for the feeding tentacles. */
import { makeSchooledReflex } from '../memory/local-reflex.mjs';
import { capsuleCollisionShape, capsuleMesh, capsuleVolume, shearPoint } from './capsule-shear.mjs';

export const WALL_DEPTH = 0.16;
export const MOUTH_DEPTH = -0.12;

// Diagnostic joint-port scaffold: controls and forces are from the most recent
// physics step. The generalized load is not an individual muscle sensor.
export function musclePairFeedback(data, qa, dof, positive, negative) {
  const activation = [data.ctrl[positive], data.ctrl[negative]];
  const actuatorTorque = data.actuator_force[positive] - data.actuator_force[negative];
  const signedLoad = data.qfrc_constraint[dof] + data.qfrc_applied[dof];
  return { activation, actuatorTorque, angle: data.qpos[qa], velocity: data.qvel[dof], signedLoad,
    opposition: actuatorTorque ? Math.max(0, -Math.sign(actuatorTorque) * signedLoad) : null };
}

export function muscleFeedback(data, arm) {
  const planar = arm.qa.map((qa, k) => musclePairFeedback(data, qa, arm.dof[k], arm.R[k], arm.Lm[k]));
  const depth = arm.depth.qa.map((qa, k) => musclePairFeedback(data, qa, arm.depth.dof[k], arm.depth.pos[k], arm.depth.neg[k]));
  const twist = (arm.twist || []).map(j => musclePairFeedback(data, j.qa, j.dof, j.pos, j.neg));
  return { planar, depth, twist };
}

export function makeCapsuleShear(model, geom) {
  const radius = model.geom_size[3 * geom], length = 2 * model.geom_size[3 * geom + 1];
  const section = { geom, radius, length, strain: [0, 0], load: [0, 0] };
  section.volume = capsuleVolume(section);
  section.stiffness = 16000 * section.volume;
  // The compiler caches the undeformed geom's alignment and bounds.
  model.geom_sameframe[geom] = 0;
  model.geom_rbound[geom] = length / 2 * Math.hypot(1, 0.3) + radius;
  model.geom_aabb[6 * geom + 5] = model.geom_rbound[geom];
  const body = model.geom_bodyid[geom], start = model.body_bvhadr[body];
  for (let i = 0; i < model.body_bvhnum[body]; i++) {
    for (let axis = 0; axis < 3; axis++) model.bvh_aabb[6 * (start + i) + 3 + axis] += 0.3 * length;
  }
  return section;
}

export function capsuleSurfaceRings(section, data, body) {
  section.rings ??= capsuleMesh(section, 12, 4).rings;
  const origin = 3 * body, frame = 9 * body;
  return section.rings.map(ring => ring.map(([x, y, z]) => {
    const material = shearPoint([x, y, -z], section.strain);
    return [0, 1, 2].map(axis => data.xpos[origin + axis] +
      material.reduce((sum, value, k) => sum + value * data.xmat[frame + 3 * axis + k], 0));
  }));
}

export function readCapsuleLoad(section, data, body, point, normal, force) {
  const origin = 3 * body, frame = 9 * body;
  let z = 0, xforce = 0, yforce = 0;
  for (let i = 0; i < 3; i++) {
    z += (point[i] - data.xpos[origin + i]) * data.xmat[frame + 3 * i + 2];
    xforce += normal[i] * data.xmat[frame + 3 * i];
    yforce += normal[i] * data.xmat[frame + 3 * i + 1];
  }
  section.load[0] += force * z * xforce;
  section.load[1] += force * z * yforce;
}

export function applyCapsuleShear(model, section, stats) {
  const { geom, length, strain, load } = section;
  const target = load.map(value => value / section.stiffness);
  const scale = 0.3 / Math.max(0.3, Math.hypot(...target));
  for (let k = 0; k < 2; k++) strain[k] = 0.65 * strain[k] + target[k] * scale * 0.3;
  const shape = capsuleCollisionShape(section, strain);
  model.geom_pos[3 * geom] = -length * strain[0] / 2;
  model.geom_pos[3 * geom + 1] = -length * strain[1] / 2;
  model.geom_quat.set(shape.quat, 4 * geom);
  model.geom_size[3 * geom] = shape.radius;
  model.geom_size[3 * geom + 1] = shape.length / 2;
  stats.peak = Math.max(stats.peak, length * Math.hypot(...strain));
  stats.volumeError = Math.max(stats.volumeError, Math.abs(capsuleVolume(shape) / section.volume - 1));
}

export function addDepthJoints(tree) {
  return tree.replace(/(<joint name="j(\d+)" type="hinge" axis="0 1 0"([^>]*)\/>)/g,
    (_, joint, k, parameters) => `${joint}<joint name="k${k}" type="hinge" axis="1 0 0"${parameters}/>`);
}

export function depthMuscles(act) {
  return act.replace(/<general name="m([RL])(\d+)" joint="j\d+"([^>]*)\/>|<adhesion[^>]*\/>/g,
    (_, side, k, parameters) => !side ? '' : `<general name="m${side === 'R' ? 'F' : 'B'}${k}" joint="k${k}"${parameters}/>`);
}

export function addTwistJoints(tree, first) {
  return tree.replace(/(<joint name="k(\d+)"[^>]*\/>)/g,
    (joint, _, k) => Number(k) < first ? joint : joint +
      `<joint name="t${k}" type="hinge" axis="0 0 1" damping="0.025" armature="0.002"/>`);
}

export function addShearJoints(tree, first) {
  return tree.replace(/(<joint name="k(\d+)"[^>]*\/>)/g, (joint, _, k) => {
    if (Number(k) < first) return joint;
    // Transverse slip between rigid cross-sections, with no axial extension.
    const slide = (name, axis) => `<joint name="${name}${k}" type="slide" axis="${axis}" range="-0.012 0.012" limited="true" stiffness="600" damping="4" solreflimit="0.004 1" solimplimit="0.99 0.999 0.001"/>`;
    return joint + slide('u', '1 0 0') + slide('v', '0 1 0');
  });
}

export function twistMuscles(first, n) {
  let xml = '';
  for (let k = first; k < n; k++) {
    for (const [side, gear] of [['C', 1], ['D', -1]]) {
      xml += `<general name="m${side}${k}" joint="t${k}" gear="${gear}" gaintype="affine" gainprm="0.5 0 -0.025" biastype="none" ctrlrange="0 1" ctrllimited="true"/>`;
    }
  }
  return xml;
}

// The same frozen DenseStrip update and field-port readout used by the fly adder.
export function makeTwistCell({ part: a, alpha, gains }) {
  const h = new Float64Array(a.n), sum = new Float64Array(a.n);
  return {
    reset() { h.fill(0); },
    step(angle, speed) {
      sum.fill(0);
      for (let k = 0; k < a.W.w.length; k++) sum[a.W.i[k]] += a.W.w[k] * h[a.W.j[k]];
      const p = gains[0] * angle / Math.PI, v = -gains[1] * clamp(speed / 8, 1);
      let out = 0;
      for (let k = 0; k < a.n; k++) {
        h[k] = a.isf[k] ? p * a.fa[k][0] + v * a.fb[k][0]
          : (1 - alpha) * h[k] + alpha * Math.tanh(a.A[k] * h[k] + sum[k] + a.base[k]);
        if (a.sl[k] === 1) out += h[k] * a.rd[k][0];
      }
      return out;
    },
  };
}

export function driveTwist(sim, arm, contacts) {
  const { d, ball, twistStats } = sim;
  const target = ball[arm.held];
  for (const joint of arm.twist) {
    const { k, qa, dof, pos, neg, cell } = joint;
    const q = d.qpos[qa], v = d.qvel[dof];
    let command = -0.7 * q - 0.1 * v;
    joint.target = false;
    if (target && k === contacts.lastIndexOf(arm.held)) {
      const a = arm.P3[k], b = arm.P3[k + 1];
      const delta = [target.x, target.y, target.z].map((x, i) => x - (a[i] + b[i]) / 2);
      const frame = 9 * arm.bid[k];
      const along = axis => delta.reduce((sum, x, i) => sum + x * d.xmat[frame + 3 * i + axis], 0);
      const x = along(0), y = along(1);
      if (Math.hypot(x, y) > 0.005) {
        const error = Math.atan2(y, x);
        joint.target = true;
        twistStats.samples++;
        twistStats.error += Math.abs(error);
        if (Math.abs(error) <= Math.PI / 12) twistStats.aligned++;
        if (cell) {
          if (!joint.engaged) cell.reset();
          // Two adder updates per 20 ms control tick, with the observed input held.
          cell.step(error, v);
          command = cell.step(error, v);
        }
      }
    }
    joint.engaged = joint.target;
    twistStats.maxRoll = Math.max(twistStats.maxRoll, Math.abs(q));
    const differential = clamp(command, 1);
    const tension = Math.max(0.25, Math.abs(differential));
    d.ctrl[pos] = (tension + differential) / 2;
    d.ctrl[neg] = (tension - differential) / 2;
  }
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
