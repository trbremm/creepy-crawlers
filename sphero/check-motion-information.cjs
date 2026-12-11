const assert = require('node:assert/strict');
const { readFileSync, writeFileSync } = require('node:fs');
const { gunzipSync } = require('node:zlib');
const { measureArrows } = require('../energy/probe.js');

const widths = [0.025, 0.05];
const curveTolerance = 0.05;
const average = values => values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;
const distance = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

function routeScores(rows, bar, expected) {
  const profiles = new Map();
  for (const row of rows) {
    if (!profiles.has(row.profile)) profiles.set(row.profile, []);
    profiles.get(row.profile).push(row);
  }
  return Object.fromEntries([...profiles].map(([profile, group]) => [profile, {
    routes: group.length,
    passed: group.filter(row => row.rmse <= bar && row.scored === expected).length,
    meanRouteRmse: average(group.map(row => row.rmse).filter(Number.isFinite)),
    coverage: average(group.map(row => row.scored / expected)),
  }]));
}

function probe(fold, ticks) {
  const targets = new Map();
  return ticks.map((tick, i) => {
    const trials = fold.map(row => {
      const { target, velocity } = row.readouts[i];
      assert.equal(row.readouts[i].tick, tick);
      const key = row.targetId + '/' + tick;
      if (targets.has(key)) assert.deepEqual(target, targets.get(key), 'Nuisance changed the target');
      targets.set(key, target);
      return { target, velocity };
    });
    const outputs = trials.map(row => row.velocity);
    // Five evenly spaced drive amplitudes, measured separately for each nuisance.
    let peakSecondDifference = 0;
    for (let nuisance = 0; nuisance < 5; nuisance++) {
      const curve = fold.flatMap((row, i) => row.nuisance === nuisance ? [outputs[i]] : []);
      for (let j = 1; j < curve.length - 1; j++) {
        peakSecondDifference = Math.max(peakSecondDifference,
          Math.hypot(...curve[j].map((v, k) => curve[j - 1][k] - 2 * v + curve[j + 1][k])));
      }
    }
    return {
      tick, trials: trials.length, peakSecondDifference,
      information: widths.map(width => ({ width, ...measureArrows(trials, outputs, width) })),
    };
  });
}

function probeModel(model, ticks) {
  return Object.fromEntries(Object.entries(model.audit).map(([name, fold]) => [name, probe(fold, ticks)]));
}

function compareCurves(original, revised) {
  return Math.max(...original.flatMap((row, i) =>
    row.readouts.map(({ velocity }, j) => distance(velocity, revised[i].readouts[j].velocity))));
}

function report(data) {
  const episodes = data.dataset.samples.filter(ep => ep.split === 'exam');
  const expected = episodes[0].frames.filter(f => f.tick >= data.scoreFrom).length;
  const references = Object.fromEntries(Object.entries(data.references)
    .map(([name, rows]) => [name, routeScores(rows, data.bar, expected)]));
  const models = data.models.map(model => {
    const curves = probeModel(model, data.readTicks);
    const stock = model.exam[16];
    const matched = episodes.flatMap((episode, i) => {
      assert.equal(episode.id, stock[i].id);
      return episode.frames.flatMap((frame, j) => frame.tick >= data.scoreFrom && frame.legacy
        ? [[distance(frame.target, frame.legacy), distance(frame.target, stock[i].velocity[j])]] : []);
    });
    const witnessed = model.witness[0].map((v, i) => distance(v, model.witness[1][i]));
    if (!model.history) assert.ok(witnessed.every(delta => delta < 1e-6));
    const historyCut = model.historyCut && {
      exam: routeScores(model.historyCut.exam[16], data.bar, expected),
      curves: probeModel(model.historyCut, data.readTicks),
      maxCurveChange: Object.fromEntries(Object.entries(model.audit).map(([fold, rows]) => [
        fold, compareCurves(rows, model.historyCut.audit[fold]),
      ])),
    };
    const exam = Object.fromEntries(Object.entries(model.exam)
      .map(([points, rows]) => [points, routeScores(rows, data.bar, expected)]));
    const cutAccepted = historyCut && ['selection', 'validation'].every(fold =>
      historyCut.maxCurveChange[fold] <= curveTolerance &&
      historyCut.curves[fold].every((row, i) => row.information.every((measure, j) => {
        const reference = curves[fold][i].information[j];
        return measure.retainedBits >= reference.retainedBits && measure.leakedBits <= reference.leakedBits;
      }))) && Object.entries(historyCut.exam).every(([profile, row]) =>
      row.passed >= exam[16][profile].passed && row.meanRouteRmse <= exam[16][profile].meanRouteRmse);
    return {
      history: model.history, seed: model.seed, finalLoss: model.losses.at(-1)[1],
      exam, curves, witness: model.witness, witnessDistances: witnessed,
      legacyMatched: { ticks: matched.length,
        legacyRmse: Math.sqrt(average(matched.map(row => row[0] ** 2))),
        schoolRmse: Math.sqrt(average(matched.map(row => row[1] ** 2))) },
      historyCut: historyCut && { ...historyCut, accepted: cutAccepted },
    };
  });
  return { bar: data.bar, curveTolerance, references, models };
}

module.exports = { report };
if (require.main === module) {
  const [results, output] = process.argv.slice(2);
  if (!results) throw new Error('Usage: node sphero/check-motion-information.cjs TRIALS.json.gz [NEW_REPORT.json]');
  const summary = report(JSON.parse(gunzipSync(readFileSync(results))));
  if (output) writeFileSync(output, JSON.stringify(summary, null, 2), { flag: 'wx' });
  else console.log(JSON.stringify(summary, null, 2));
}
