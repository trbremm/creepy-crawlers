// node walk/web/ref_board_test.js : the reference bug's compiled boards against the toy's own copies of the same parts.
// (1) bend: the compiled follow cell board (docs/critters/compiled/bend.js, follow_chain_avg_s3 at 1x) against libbug.js JointCords with
//     the part from libbug_parts.json, on random leading bends: must agree to rounding (same part, same density).
// (2) twist: the compiled twist board (angle_field_s2/s3 at 1x) against the turn arithmetic (port.turn) with the board's own angle arrow:
//     must agree to rounding; and how far its gain cos(phi) is from the toy's copies (old angle_s2/s3; angle_field baked at 1x, another
//     sample of the same field part) over steers -1..1.
global.window = globalThis; const fs = require('fs'), vm = require('vm');
const V = require('./vbug.js'); V.load(require('./vbug_parts.json')); const SB = require('./seebug.js'); SB.load(require('./seebug_parts.json'));
window.Volumes = require('../../docs/style/volumes.js'); for (const f of ['bend', 'twist']) vm.runInThisContext(fs.readFileSync(__dirname + '/../../docs/critters/compiled/' + f + '.js', 'utf8'));
const B = require('./libbug.js'); B.load(require('./libbug_parts.json'));
let s = 7; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
const nj = 5, a = new B.JointCords(nj, 'follow_chain_avg_s3', false), b = new B.JointCords(nj, 'follow_chain_avg_s3', true); let e = 0, lead = 0;
const q = new Array(nj).fill(0);
for (let t = 0; t < 2000; t++) { if (t % 37 === 0) lead = 2 * rnd() - 1; for (let k = 0; k < nj; k++) q[k] = 0.9 * q[k] + 0.1 * (2 * rnd() - 1);
  const fwd = 0.02 * (rnd() - 0.2), oa = a.step(lead, q, fwd).slice(), ob = b.step(lead, q, fwd).slice(); oa.forEach((v, k) => e = Math.max(e, Math.abs(v - ob[k]))); }
console.log(`bend: compiled follow board vs libbug.js copy, ${nj} joints, 2000 ticks: max |target diff| ${e.toExponential(2)}${b.bb ? '' : ' (board NOT used)'}`);
for (const sd of [2, 3]) for (const ref of ['angle_s' + sd, 'angle_field_s' + sd + '@1x']) { const brd = Volumes.board(window.VOLUME_BOARDS['critters/twist'], sd + '/1'), old = new B.Cell(ref), h = old.state(); let et = 0; const gap = [];
  for (let t = 0; t < 600; t++) { const st = Math.sin(t / 40), sw = Math.cos(t / 7), o = brd.step({ steer: st, swing: sw }).swing, u = brd.cells.angle_cell.out; et = Math.max(et, Math.abs(o - B.turn([sw, 0], u)[0]));
    const uo = old.step(h, [[st, 0]])[old.outs[0]]; if (t > 100) gap.push(Math.abs(Math.cos(Math.atan2(u[1], u[0])) - Math.cos(Math.atan2(uo[1], uo[0])))); }
  console.log(`twist seed ${sd}: compiled board vs turn arithmetic max diff ${et.toExponential(2)}; compiled field gain vs the toy's ${ref} gain: mean |diff| ${(gap.reduce((x, y) => x + y) / gap.length).toFixed(3)}, max ${Math.max(...gap).toFixed(3)}`); }
