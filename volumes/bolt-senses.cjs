'use strict';

const assert = require('node:assert/strict');
const { writeFileSync } = require('node:fs');
const { runSensorTrial, SensorRig, fixtures, schedule, dt } = require('../docs/bolt/sensors.js');

const magnitude = v => Math.hypot(v[0], v[1]);
const delta = (a, b) => [a[0] - b[0], a[1] - b[1]];
const angleError = (a, b) => Math.abs((((a - b + 180) % 360) + 360) % 360 - 180);

function score(run) {
  const { frames, truth } = run;
  for (const frame of frames) {
    for (const packet of frame.packets) {
      assert.equal(packet.deliveredAt, frame.t);
      assert.equal(packet.tick % schedule[packet.sensor].every, 0);
      assert.ok(Math.abs(frame.t - packet.sampledAt - schedule[packet.sensor].delay * dt) < 1e-10);
      assert.deepEqual(Object.keys(packet).sort(), ['deliveredAt', 'sampledAt', 'sensor', 'tick', 'values']);
    }
  }
  const matched = frames.at(-1).aligned;
  const actual = delta(truth[matched.tick].position, truth[0].position);
  const packets = frames.flatMap(frame => frame.packets);
  const compass = packets.filter(p => p.sensor === 'compass');
  const light = packets.filter(p => p.sensor === 'light');
  return {
    time: matched.tick * dt,
    actualMetres: magnitude(actual),
    encoderMetres: magnitude(matched.encoder),
    inertialMetres: magnitude(matched.inertial),
    assumedLevelMetres: magnitude(matched.levelAssumed),
    encoderErrorMetres: magnitude(delta(actual, matched.encoder)),
    inertialErrorMetres: magnitude(delta(actual, matched.inertial)),
    disagreementMetres: matched.disagreement,
    gyroHeadingErrorDeg: angleError(matched.heading, truth[matched.tick].heading),
    peakCompassErrorDeg: Math.max(...compass.map(p => angleError(p.values.heading, truth[p.tick].heading))),
    lightRangeLux: Math.max(...light.map(p => p.values.lux)) - Math.min(...light.map(p => p.values.lux)),
  };
}

function bench() {
  const testClock = new SensorRig({ timing: { light: { every: 2, delay: 4 } } });
  const rest = { th: 0, yawRate: 0, pos: [0.42, 0.82], velocity: [0, 0], rim: [0, 0] };
  for (let tick = 0; tick < 4; tick++) assert.ok(!testClock.capture(rest).some(p => p.sensor === 'light'));
  assert.equal(testClock.capture(rest).find(p => p.sensor === 'light').tick, 0);

  let callbacks = 0;
  runSensorTrial({}, input => {
    assert.deepEqual(Object.keys(input).sort(), ['packets', 't']);
    assert.ok(input.packets.every(p => p.deliveredAt <= input.t));
    callbacks++;
    return [0, 0];
  });
  assert.equal(callbacks, 85);

  const rows = Object.keys(fixtures).flatMap(fixture => [false, true].flatMap(noisy =>
    [11, 29, 47].map(seed => {
      const run = runSensorTrial({ fixture, noisy, seed });
      assert.deepEqual(run, runSensorTrial({ fixture, noisy, seed }));
      return { ...run, score: score(run) };
    })));
  const clean = new Map(rows.filter(r => !r.noisy && r.seed === 11).map(r => [r.fixture, r.score]));
  assert.ok(clean.get('normal').disagreementMetres < 0.02);
  assert.ok(clean.get('slick').disagreementMetres > 0.25);
  assert.ok(clean.get('magnet').peakCompassErrorDeg > 35 && clean.get('magnet').gyroHeadingErrorDeg < 0.01);
  assert.ok(clean.get('tilt').inertialErrorMetres < 1e-8 && clean.get('tilt').assumedLevelMetres > 0.1);
  return rows;
}

if (require.main === module) {
  const rows = bench();
  console.table(rows.map(({ fixture, noisy, seed, score }) => ({ fixture, noisy, seed, ...score })));
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows) + '\n', { flag: 'wx' });
}

module.exports = { bench };
