import {readFileSync} from 'node:fs';
import {deepStrictEqual,ok} from 'node:assert';
import {living,material} from '../docs/frankenbolt/critical.mjs';
import {habitat} from '../docs/frankenbolt/habitat.mjs';
const board=JSON.parse(readFileSync(new URL('../docs/frankenbolt/newborn.json',import.meta.url)));
const zeros=()=>Array(board.bonds.length).fill(0);
const ordinary=habitat(board,11,null,.24,30);
const ref=living(board,11,1,zeros(),'native');
for(let t=0;t<100;t++){
  const input={lamp:t%12<5?20:70,brake:t%12===8};
  deepStrictEqual(ordinary.tick(input),ref.tick(input));
  deepStrictEqual(ordinary.brain,ref.brain);
}
const flat=living(board,11,1.5,zeros(),'bend');
const fixed=living(board,11,1.5,zeros(),'fixed');
for(let t=0;t<200;t++){
  const input={lamp:t%12<5?20:70};
  deepStrictEqual(flat.tick(input),fixed.tick(input));
}
deepStrictEqual(flat.mat.z,zeros());
const flaw=zeros().fill(.001);
const curve=material(board,1.28,flaw);
for(let t=0;t<400;t++)curve.after(zeros().fill(.12));
ok(curve.z[0]>.2);
for(let t=0;t<600;t++)curve.after(zeros());
ok(curve.z[0]<.0011);
console.log('Native parity, unseeded symmetry and recovery passed.');
