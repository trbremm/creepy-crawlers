// Offline, isolated contact. No body, pose or light gradient.
import {readFileSync,writeFileSync} from 'node:fs';
import {channel,advance} from '../docs/kraken/routes.js';
import {rectangles} from './spectrum.mjs';
import mendel from '../mendel/kraken_routes.cjs';
import assert from 'node:assert/strict';
const dir=process.argv[2];
const genome=JSON.parse(readFileSync(dir+'/genome.json'));
const g=mendel.read(genome).plasticity.routes;
assert.throws(()=>mendel.read({...genome,orders:[1,2]}));
const result=[];
const modes=Array.from({length:17},(_,j)=>j+1).filter(h=>h%5&&h%7);
import {stretch} from './spectrum.mjs';
const schools=(g.untapered?modes.map(()=>rectangles()[0]):rectangles()).map((gaps,index)=>{
  const rate=g.untapered?modes[index]:1;
  const contact=channel(g);
  for(const offset of (g.untapered?[-1,0,1]:[0]))for(const [k,d] of gaps.entries()){
    const gap=stretch(d+offset,rate);
    for(let t=0;t<gap+4;t++)advance(contact,g,Number(t===0||t===gap),0);
    advance(contact,g,0,Number(k===0||k===3),{},.25);
    for(let t=0;t<6;t++)advance(contact,g,0,0);
  }
  return {gaps,contact,rate};
});
const pooled=modes.map((_,j)=>schools.reduce((sum,{contact:{weights:w}})=>
  sum+(w[2*j]**2+w[2*j+1]**2)**4,0));
const smooth=modes.map(h=>((1+Math.cos(2*Math.PI*h/35))/2)**8);
for(const {contact,gaps,rate} of schools){
  const cuts={live:{},equal:{equal:true},pooled:{gains:pooled},smooth:{gains:smooth}};
  for(const fixed of modes)cuts['h'+fixed]={fixed};
  for(const radius of [0,1,2]){
    const scores=Object.fromEntries(Object.keys(cuts).map(k=>[k,0]));
    let n=0;
    for(let bits=0;bits<8;bits++)for(let noise=0;noise<(radius?8:1);noise++){
      const onsets=[0];
      let sign=0;
      for(let j=0;j<3;j++){
        const positive=bits&(1<<j);
        sign+=positive?1:-1;
        const d=gaps[positive?0:1]+(noise&(1<<j)?radius:-radius);
        onsets.push(40*j+(g.untapered?stretch(d,rate):d),40*(j+1));
      }
      const state=structuredClone(contact);
      for(let t=0;t<124;t++)advance(state,g,Number(onsets.includes(t)),0);
      for(const [name,cut] of Object.entries(cuts)){
        const q=structuredClone(state);
        advance(q,g,0,.5,cut,.25);
        if(q.drive*sign>1e-8)scores[name]++;
      }
      n++;
    }
    const power=modes.map((_,j)=>contact.weights[2*j]**2+contact.weights[2*j+1]**2);
    const peak=modes[power.indexOf(Math.max(...power))];
    result.push({gaps,rate,peak,radius,n,scores});
  }
}
for(const radius of [0,1,2]){
  const panel=result.filter(r=>r.radius===radius);
  console.log(radius,panel.reduce((n,r)=>n+r.n,0),Object.fromEntries(Object.keys(panel[0].scores).map(k=>[k,panel.reduce((n,r)=>n+r.scores[k],0)])));
}
writeFileSync(dir+'/probe.json',JSON.stringify(result,null,2)+'\n');
