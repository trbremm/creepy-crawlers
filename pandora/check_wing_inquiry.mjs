import assert from "node:assert/strict";
import {ask,select,turns} from "./wing_inquiry.mjs";
import {propose} from "../davinci/paper_graph.mjs";

// A gain and a loss in separate regions can cancel in the total.
const field=()=>({charge:new Int8Array(32*32),n:32,m:32});
const base=field(),opposite=field();
opposite.charge[1]=-4;
opposite.charge[31*32+29]=4;
const zero=ask(base,base),separated=ask(base,opposite,true);
assert.equal(separated.delta,zero.delta);
assert.equal(separated.loss,3);
assert.equal(separated.visits,21);
assert.equal(separated.children[0].children[0].delta,-4);
const answers=Array(8).fill(zero);
answers[0]=separated;
const options=answers.map((_,cost)=>({cost}));
assert.equal(select(options,answers,"tree").pick,1);
for(const control of ["flat","scramble","cut"])
  assert.equal(select(options,answers,control).pick,0);

// A closed diamond of single pixels under four-neighbour paper motion.
const mask=new Uint8Array(31*31);
for(let y=0;y<31;y++)for(let x=0;x<31;x++)
  if(Math.abs(x-15)+Math.abs(y-15)===9)mask[y*31+x]=1;
const args=[mask,31,"D",Math.PI/4,null,true,null];
assert.throws(()=>propose(...args),/escaped contour/);
assert.ok(propose(...args,true).rays.every(r=>r<=10));

// Four signed corner units correspond to one additional closed loop.
function charge(hollow){
  const ink=new Uint8Array(30*30);
  for(let y=6;y<24;y++)for(let x=6;x<24;x++)
    if(!hollow||x<9||y<9||x>=21||y>=21)ink[y*30+x]=1;
  return turns(ink,30);
}
assert.equal(ask(charge(false),charge(true)).flat,4);
console.log("Passed local cancellation, address cuts, diagonal and loop tests.");
