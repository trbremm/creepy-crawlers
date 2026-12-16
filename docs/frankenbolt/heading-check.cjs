// Replays the toy's law (heading-law.js) against the Python law's numbers in heading-data.js.
// Run: node docs/frankenbolt/heading-check.cjs
const fs = require('fs'), path = require('path'), vm = require('vm');
const ctx = { window: {} }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'heading-data.js'), 'utf8'), ctx);
const D = ctx.window.HEADING, L = require('./heading-law.js');
const sep = (a, b) => Math.abs(((a - b + 180) % 360 + 360) % 360 - 180);
let worst = { input: 0, command: 0, experience: 0, size: 0 }, n = 0;
for (const e of D.expect) {
  const c = D.clouds[e.cloud];
  const signs = e.kind === 'numbered' ? null : e.kind === 'balanced' ? L.balance(c) : L.design(c, +e.kind.split(' ')[1]);
  const b = L.birth(c, signs), cmd = L.command(c, signs);
  worst.size = Math.max(worst.size, Math.abs(Math.hypot(...b.S) - e.size));
  worst.input = Math.max(worst.input, sep(b.first, e.first_input), sep(b.settled, e.settled_input));
  e.command.forEach((h, i) => { worst.command = Math.max(worst.command, sep(cmd.heading[i], h)); });
  if ((cmd.speed.findIndex(s => s > .005)) !== e.speed.findIndex(s => s > .005)) throw Error(`urge differs ${e.cloud} ${e.kind}`);
  for (const x of e.experience || []) {
    const got = L.experience(c, null, x.move, 4, 0);
    worst.experience = Math.max(worst.experience, sep(got.during, x.during), Math.abs(got.hold - x.hold));
    [0.1, 1, 3, 10, 20].forEach((t, i) => { worst.experience = Math.max(worst.experience, sep(L.experience(c, null, x.move, 4, t).now, x.quiet[i])); });
  }
  n++;
}
console.log(`heading law: ${n} bodies replayed, worst input ${worst.input.toExponential(1)} deg, command ${worst.command.toExponential(1)} deg, experience ${worst.experience.toExponential(1)}`);
if (worst.input > 1e-6 || worst.command > 1e-4 || worst.experience > 1e-6 || worst.size > 1e-9) throw Error('toy law differs from mendel/heading.py');
