#!/usr/bin/env node
// Advisory only. One stationary BOLT JSONL recording per saying.
'use strict';
const fs=require('node:fs');
const ear=require('../docs/bolt/tapear.js');
const weights=require('../docs/bolt/tapear-weights.js').hard;
const lang=require('../docs/bolt/tapwords.js');

function parse(text){
  const rows=[];
  for(const line of text.split(/\r?\n/)){
    if(!line.trim())continue;
    const {event,host_t:t,raw}=JSON.parse(line);
    if(event!=='sample')continue;
    const {x,y,z}=raw?.accelerometer??{};
    if(![t,x,y,z].every(Number.isFinite)||(rows.length && t<=rows.at(-1).t))
      throw Error('Expected increasing host_t and finite accelerometer x, y, z');
    rows.push({t,x,y,z});
  }
  if(rows.length<3 || rows.at(-1).t-rows[0].t<1)
    throw Error('Each frame needs a quiet first second followed by the word');
  return rows;
}
function decode(a,b){
  const {pulses,answer}=lang.listen(ear,weights,a,b);
  return {advisory:true,pulses,readings:pulses.map(p=>lang.read(p)),answer:answer??'repeat'};
}
if(require.main===module){
  const [a,b]=process.argv.slice(2);
  if(a==='--example'){
    const rows=require('./results/tapwords_fresh.json');
    const r=rows.find(x=>x.d===1 && x.label==='SS' && !x.first && x.pair===x.truth);
    const recordings=r.pulses.map((_,i)=>{
      const seed=r.seed+i, rng=ear.rng(seed+33000000);
      const taps=[1.29];
      for(const c of r.label)taps.push(taps.at(-1)+Math.max(.13,lang.gaps[c]+rng.normal(0,.05)));
      const frame=ear.record('phrase',r.d,seed,null,taps);
      return parse(frame.rows.map(({t,x,y,z})=>JSON.stringify({event:'sample',host_t:t,raw:{accelerometer:{x,y,z}}})).join('\n'));
    });
    const result=decode(...recordings);
    require('node:assert/strict').deepEqual(result.pulses,r.pulses);
    console.log({synthetic:true,selectedRescue:r.seed,...result});
  }else if(a&&b){
    console.log(JSON.stringify(decode(...[a,b].map(path=>parse(fs.readFileSync(path,'utf8')))),null,2));
  }else{
    console.error('node sphero/tapwords.cjs first.jsonl second.jsonl  or  --example');
    process.exitCode=1;
  }
}
module.exports={parse,decode};
