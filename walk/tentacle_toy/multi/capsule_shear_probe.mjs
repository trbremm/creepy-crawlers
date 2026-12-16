import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { capsule, capsuleMesh, capsuleVolume, meshVolume, platenEquilibrium, shearPoint } from '../../../docs/tentacle/capsule-shear.mjs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import { applyCapsuleShear, makeCapsuleShear } from '../../../docs/tentacle/spatial.mjs';

const mesh = capsuleMesh(capsule);
const vertices = mesh.rings.flat();
const rest = meshVolume(vertices, mesh.faces);
assert(rest > 0);
assert(Math.abs(rest / capsuleVolume(capsule) - 1) < 0.01);
const fixtures = [[0.008, 0], [0, 0.008], [0.008, 0.005]];
const result = fixtures.map(indentation => {
  const samples = Array.from({ length: 41 }, (_, step) => {
    const fraction = Math.min(step, 40 - step) / 20;
    const input = indentation.map(value => fraction * value);
    const state = platenEquilibrium(capsule, input);
    const volume = meshVolume(vertices.map(vertex => shearPoint(vertex, state.strain)), mesh.faces);
    const drift = Math.abs(volume / rest - 1);
    const displacement = state.strain.map(strain => strain * capsule.length);
    assert(drift < 1e-10);
    for (const k of [0, 1]) {
      const elastic = capsule.shearModulus * capsuleVolume(capsule) * state.strain[k];
      assert(Math.abs(elastic + state.reaction[k] * capsule.length) < 1e-12);
    }
    return { input, displacement, volume, drift, ...state };
  });
  const peak = samples[20];
  for (const [k, load] of indentation.entries()) {
    if (load) assert(peak.displacement[k] < -0.003 && peak.reaction[k] > 0);
    else assert(peak.displacement[k] === 0);
  }
  assert(samples.at(-1).displacement.every(value => value === 0));
  return { indentation, peak, maxRelativeVolumeDrift: Math.max(...samples.map(s => s.drift)), samples };
});
// Catch regressions where MuJoCo retains the compiled orientation or bounding box.
const mj = await loadMujoco();
const model = mj.MjModel.from_xml_string(`<mujoco><option gravity="0 0 0"/><worldbody>
  <geom type="sphere" pos="0.053 0 -0.08" size="0.01"/>
  <body><joint type="hinge" axis="0 1 0"/><geom name="section" type="capsule"
    fromto="0 0 0 0 0 -0.1" size="0.03"/></body>
</worldbody></mujoco>`);
const data = new mj.MjData(model);
const collider = { peak: 0, volumeError: 0 };
try {
  mj.mj_forward(model, data);
  collider.rigidContacts = data.ncon;
  const section = makeCapsuleShear(model, mj.mj_name2id(model, 5, 'section'));
  section.load[0] = -section.stiffness;
  for (let k = 0; k < 30; k++) applyCapsuleShear(model, section, collider);
  mj.mj_forward(model, data);
  collider.shearedContacts = data.ncon;
  section.load.fill(0);
  for (let k = 0; k < 60; k++) applyCapsuleShear(model, section, collider);
  mj.mj_forward(model, data);
  collider.releasedContacts = data.ncon;
  assert.equal(collider.rigidContacts, 0);
  assert(collider.shearedContacts > 0);
  assert.equal(collider.releasedContacts, 0);
  assert(collider.volumeError < 1e-12);
} finally {
  data.delete();
  model.delete();
}
const filename = new Date().toISOString().replaceAll(/[-:.]/g, '');
const output = new URL(`../../results/tentacle_capsule_shear_${filename}.json`, import.meta.url);
writeFileSync(output, JSON.stringify({ capsule, analyticVolume: capsuleVolume(capsule), restMeshVolume: rest, result, collider }, null, 2) + '\n', { flag: 'wx' });
console.table(result.map(({ indentation, peak, maxRelativeVolumeDrift }) => ({
  platenMm: indentation.map(x => 1000 * x).join(', '),
  distalMm: peak.displacement.map(x => (1000 * x).toFixed(2)).join(', '),
  forceN: peak.reaction.map(x => x.toFixed(2)).join(', '), maxRelativeVolumeDrift,
})));
console.log(output.pathname);
console.log(collider);
