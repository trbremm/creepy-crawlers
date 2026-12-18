import {readFileSync} from 'node:fs';
import {relay} from '../volumes/compass-cord.mjs';
const g=JSON.parse(readFileSync(0,'utf8'));
function probe(period,left,right,split=false){
  const field=relay(g,g.cord.motor,undefined,{split});
  const energy=[0,0,0,0];
  for(let i=0;i<period*12;i++){
    const u=Math.sin(i*2*Math.PI/period);
    const {near,common,difference}=field.step([[left*u,0],[right*u,0]]);
    if(i>=period*6)[near[0][0],near[1][0],common[0],difference[0]].forEach(
      (x,k)=>energy[k]+=x*x/(6*period));
  }
  const [a,b,center,opposed]=energy.map(Math.sqrt);
  return {a,b,center,opposed,imbalance:a+b?Math.abs(a-b)/(a+b):0};
}
const sweep=[3,4,5,6,8,10,12,16,24,32].map(period=>({
  period,aligned:probe(period,1,1),against:probe(period,1,-1),quiet:probe(period,0,0),
  unequal:probe(period,1,.4),mirror:probe(period,.4,1),cut:probe(period,1,.4,true)
}));
console.log(JSON.stringify({sweep}));
