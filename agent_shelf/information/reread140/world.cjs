'use strict';
const {develop}=require('../../../volumes/genome_colonies.cjs');
const {scenes,moves,run}=require('../../../volumes/sex_predator.cjs');
const worlds=scenes(140073,16,true);
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(input.map(g=>{
  const stages=[],n=develop(g[0].net,{stage:k=>stages.push(k)}),m=moves(g);
  const trace=[],episodes=worlds.map((w,i)=>run(m,w,false,'live',i===0?trace:null));
  return {links:n.links,m,alive:episodes.reduce((s,e)=>s+e.alive,0),
    meals:episodes.reduce((s,e)=>s+e.n,0),stages,points:n.nodes.map(c=>c.p),
    events:n.events,trace,world:worlds[0]};
})));
