'use strict';
// A single development followed by repeated sensory flashes. No motor code here.
const {develop, signal, fields} = require('../volumes/genome_colonies.cjs');
const {lines} = require('../volumes/results/genome_colonies.json');
const {best} = lines.find(line => line.seed === Number(process.argv[2]) && !line.noCopy);
const stages = [1];
const net = develop(best.g, {stage: n => stages.push(n)});
console.log(JSON.stringify({stages, copies: net.events.length, links: net.links,
  groups: net.groups.length, read: best.read, genome: best.g}));
require('node:readline').createInterface({input: process.stdin}).on('line', line => {
  const {senses, channel, cross} = JSON.parse(line);
  const {t, sign} = best.read[channel];
  const outputs = senses.map(amp => {
    const trace = signal(net, [1, 1], {points: fields, amp}, {cross});
    return sign * trace[t];
  });
  console.log(JSON.stringify(outputs));
});
