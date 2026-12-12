'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

function sumTrials(sumComponents, splitComponents) {
  const grid = values => values.flatMap(x => values.map(y => [x, y]));
  const splits = grid(splitComponents);
  return grid(sumComponents).flatMap(target => splits.map(split => ({
    target,
    split,
    a: target.map((value, i) => value / 2 + split[i]),
    b: target.map((value, i) => value / 2 - split[i]),
  })));
}

function entropy(symbols) {
  const counts = new Map();
  for (const symbol of symbols) counts.set(symbol, (counts.get(symbol) ?? 0) + 1);
  let bits = 0;
  for (const count of counts.values()) {
    const probability = count / symbols.length;
    bits -= probability * Math.log2(probability);
  }
  return bits;
}

const round = value => Number(value.toFixed(8)) + 0;

function arrowSymbol(output, width) {
  if (output.length !== 2 || !output.every(Number.isFinite)) {
    throw new Error('Expected a finite two-component port readout');
  }
  return output.map(value => Math.round(value / width)).join(',');
}

// Each trial fixes the target and all varied nuisance inputs. With the same
// reset and deterministic circuit, I(D; Y | T) = H(Y | T).
function measureSymbols(trials, observed) {
  assert.ok(trials.length && trials.length === observed.length, 'Expected one readout per trial');
  const targets = trials.map(({target}) => target.join(','));
  const joint = targets.map((target, i) => target + '|' + observed[i]);
  const targetBits = entropy(targets);
  const outputBits = entropy(observed);
  const jointBits = entropy(joint);
  const loss = jointBits - outputBits;
  return {
    targetBits: round(targetBits),
    outputBits: round(outputBits),
    retainedBits: round(targetBits - loss),
    lostBits: round(loss),
    leakedBits: round(jointBits - targetBits),
  };
}

function measureArrows(trials, outputs, width) {
  const bits = measureSymbols(trials, outputs.map(output => arrowSymbol(output, width)));
  const squaredError = outputs.reduce((total, output, i) => {
    const [x, y] = trials[i].target;
    return total + (output[0] - x) ** 2 + (output[1] - y) ** 2;
  }, 0);
  return {...bits, rmse: round(Math.sqrt(squaredError / trials.length))};
}

function loadExport(file, variable) {
  const script = fs.readFileSync(path.join(__dirname, '../docs/fly', file), 'utf8');
  const prefix = 'window.' + variable + '=';
  assert.ok(script.startsWith(prefix), 'Unexpected export format in ' + file);
  return JSON.parse(script.slice(prefix.length).replace(/;\s*$/, ''));
}

module.exports = {sumTrials, arrowSymbol, measureSymbols, measureArrows, loadExport};
