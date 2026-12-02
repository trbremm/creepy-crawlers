const { spawn } = require('child_process'), fs = require('fs');
const jobs = fs.readFileSync('all.txt', 'utf8').trim().split('\n').map(l => l.split('|'));
let i = 0; const P = 2;
function next() { if (i >= jobs.length) return; const [n, c, s] = jobs[i++];
  const p = spawn('node', ['es.js', n, c, s]); p.stdout.on('data', d => fs.appendFileSync('log.txt', d)); p.stderr.on('data', d => fs.appendFileSync('log.txt', d)); p.on('close', next); }
for (let k = 0; k < P; k++) next();
