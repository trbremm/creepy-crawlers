// Read the delivered bundle and expose its closure only in this test process.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const page = path.join(__dirname, '../docs/play-chorus-criticality');
const html = fs.readFileSync(path.join(page, 'index.html'), 'utf8');
const data = JSON.parse(html.match(/id="research">(.+)<\/script>/)[1]).data;
const code = fs.readFileSync(path.join(page, 'toy.js'), 'utf8');
const context = {window: {}};
vm.runInNewContext(code.replace('window.mountToy =', 'window.start = chorusGame; window.mountToy ='), context);
const start = () => context.window.start(data);
function trial(power, loud) {
  const game = start(), control = start();
  const [x,y] = game.points[game.target];
  assert.equal(game.tap(x,y,power), false);
  assert.equal(game.tap(x-126,y,power), true);
  let first = null;
  for (let t = 1; t <= data.genome.window; t++) {
    game.step(loud);
    control.step(loud);
    if (t === 1) {
      assert.equal(game.change[game.target], 0);
      assert(Math.max(...game.change) > 0);
    }
    for (let i=0; i<data.board.n; i++)
      assert.equal(game.change[i], Math.abs(game.field.x[i] - control.field.x[i]));
    if (first === null && game.hit) first = t;
  }
  console.log({power,loud,first,peak:game.peak});
  return game;
}
const strong = trial(6, false);
assert(strong.hit);
assert(!trial(1, false).hit);
assert(!trial(6, true).hit);
assert.deepEqual(strong.field.x, trial(6, false).field.x);
// Branch a second time without resetting the running field.
const other = start();
const [x,y] = other.points[other.target];
other.tap(x-126,y,6);
for (let t=0; t<data.genome.window; t++) other.step(false);
strong.tap(x+126,y,6);
for (let t=0; t<8; t++) {
  strong.step(false);
  other.step(false);
  for (let i=0; i<data.board.n; i++)
    assert.equal(strong.change[i], Math.abs(strong.field.x[i]-other.field.x[i]));
}
