// The shelf part supplies an angle. A twist and projection gate separation by social need.
const makeMethod = require('./method.cjs');

function twistUrge(angle, need) {
  const length = Math.hypot(...angle);
  return length > 1e-8 ? need * Math.max(0, angle[0] / length) : 0;
}

function makeReaction(Adder, model, alpha) {
  const angle = new Adder(model, alpha);
  return (cue, need) => twistUrge(angle.step([cue, 0], [0, 0]), need);
}

function makePilot(steerRejoin) {
  const arm = process.env.FLY_REJOIN_ARM;
  if (arm === 'neutral') return makeMethod(() => 0);
  const {Adder} = require(process.env.FLY_REJOIN_ADDER);
  const {alpha, models} = require(process.env.FLY_REJOIN_MODEL);
  const react = makeReaction(Adder, models[arm], alpha);
  return makeMethod(gap => 1.8 * react(Math.min(1, Math.max(0, (gap - 0.095) / 0.20)), 1),
                    steerRejoin);
}

module.exports = makePilot;

if (require.main === module) {
  const assert = require('node:assert/strict');
  const {Adder} = require(process.env.FLY_REJOIN_ADDER);
  const {alpha, models, parity} = require(process.env.FLY_REJOIN_MODEL);
  let maxError = 0;
  for (const [seed, model] of Object.entries(models)) {
    const react = makeReaction(Adder, model, alpha);
    for (const [i, [cue, need]] of parity.inputs.entries()) {
      maxError = Math.max(maxError, Math.abs(react(cue, need) - parity.outputs[seed][i]));
    }
  }
  assert.ok(maxError < 0.001, 'Python to JavaScript reaction error: ' + maxError);

  // Isolate the actual pilot's radial drive by subtracting the quiet reaction.
  const sense = relative => ({relative, peerHeading: [1, 0], height: 0.20, dt: 0.001});
  const drive = pos => {
    const active = makeMethod(() => 0.3)(sense(pos));
    const quiet = makeMethod(() => 0)(sense(pos));
    return active.slice(0, 2).map((value, i) => value - quiet[i]);
  };
  const straight = [0.09, 0.12], seam = ([x, y]) => [x, -y];
  const equal = (a, b) => a.forEach((value, i) => assert.ok(Math.abs(value - b[i]) < 1e-12));
  equal(drive(straight), [0.18, 0.24]);
  equal(drive(seam(straight)), seam(drive(straight)));
  equal(drive(seam(seam(straight))), drive(straight));
  // Exchanging which side sees the peer leaves gap and urge invariant.
  equal(drive(straight.map(x => -x)), drive(straight).map(x => -x));
  console.log(JSON.stringify({pythonJsMaxError: maxError, orientationChecks: 4}));
}
