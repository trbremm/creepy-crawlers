#!/usr/bin/env node
'use strict';
// Offline checkout. No network, Bluetooth or motor port.
const fs = require('node:fs');
const TapLab = require('../docs/bolt/taps.js');
const Thumper = require('../docs/bolt/thumper.js');

function quantile(xs, p) {
  const sorted = xs.slice().sort((a,b) => a-b);
  return sorted[Math.floor(p*(xs.length-1))];
}

function inspect(text) {
  const rows = TapLab.parse(text.replace(/^\uFEFF/, ''));
  const {events, peaks, hz, threshold} = TapLab.analyze(rows);
  const duration = rows.at(-1).t - rows[0].t;
  const gaps = rows.slice(1).map((row, i) => 1000*(row.t-rows[i].t));
  const jitter = gaps.map(dt => Math.abs(dt-20));
  const timing = {
    samples: rows.length, seconds: duration, hostHz: hz,
    minMs: quantile(gaps,0) ?? null, maxMs: quantile(gaps,1) ?? null,
    p95ErrorFrom20ms: quantile(jitter,.95) ?? null
  };
  const reasons = [];
  if (rows.length<150 || duration<2.9) reasons.push('need one quiet second plus two seconds of signal');
  if (Math.abs(hz-50)>.5) reasons.push('host rate outside 49.5–50.5 Hz');
  if (timing.minMs<10 || timing.maxMs>30) reasons.push('burst or gap');
  if (timing.p95ErrorFrom20ms>4) reasons.push('irregular delivery');
  const report = {
    timing,
    taps: {threshold, peakTimes: peaks.map(p=>p.t), candidateEvents: events},
    carrier: {status:'withheld', reasons}
  };
  if (reasons.length) return report;

  // Signed channels keep the carrier phase. A vector magnitude can double
  // frequency. Never bridge a dropout by inventing samples.
  const quiet = rows.filter(r=>r.t-rows[0].t<1);
  const tail = rows.slice(-100);
  if (tail[0].t-rows[0].t<1-1e-8) {
    reasons.push('overlap between baseline and test');
    return report;
  }
  const candidates = [];
  for (const axis of ['x','y','z']) {
    const zero = quantile(quiet.map(r=>r[axis]),.5);
    const receive = Thumper.receiver();
    const frames = tail.map((r,k)=>receive(r[axis]-zero,k)).filter(Boolean);
    const strengths = frames.map(f=>f.amplitude);
    if (strengths.some(v=>!Number.isFinite(v) || v<=threshold)) continue;
    const shifts = frames.slice(1).map(f=>f.hz);
    if (shifts.some(v=>!Number.isFinite(v) || Math.abs(v)>.5)) continue;
    const elapsed = tail.at(-1).t-tail[4].t;
    const pitch = (frames.length-1+frames.at(-1).cycles)/elapsed;
    candidates.push({axis, medianAmplitude:quantile(strengths,.5), estimatedHz:pitch});
  }
  if (candidates.length) {
    const strongest = candidates.sort((a,b)=>b.medianAmplitude-a.medianAmplitude)[0];
    report.carrier = {status:'candidate', ...strongest};
  } else reasons.push('no sustained near-10 Hz signal above the quiet floor');
  return report;
}

function demo() {
  const lines = [];
  for (let k=0;k<350;k++) {
    const t = k/50;
    const x = t>=4 ? .12*Math.cos(2*Math.PI*10.05*t) : 0;
    const y = [60,75,120,160].includes(k) ? .4 : 0;
    const z = 1+.001*Math.sin(k);
    lines.push(JSON.stringify({event:'sample',host_t:t,raw:{accelerometer:{x,y,z}}}));
  }
  return lines.join('\n');
}

if (require.main===module) {
  const [file,...rest] = process.argv.slice(2);
  try {
    if (!file || rest.length) throw Error('Usage: node sphero/arrival.cjs <recording.jsonl | --demo>');
    const synthetic = file==='--demo';
    const report = inspect(synthetic ? demo() : fs.readFileSync(file,'utf8'));
    const round=(_,value)=>typeof value==='number'?Number(value.toFixed(7)):value;
    console.log(JSON.stringify({source:synthetic?'synthetic':'local file',...report},round,2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
module.exports = {inspect,demo};
