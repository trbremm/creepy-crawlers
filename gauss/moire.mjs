// Independent mechanical snapshots. No pressure history between locations.
import {readFileSync} from 'node:fs';
import {chambers} from '../volumes/power_cells.mjs';
import {expose} from '../volumes/pressure_brain.mjs';
import {develop} from '../volumes/cajal_stop.mjs';

const {pupils,n,amp,cycles}=JSON.parse(readFileSync(0,'utf8'));
const tau=2*Math.PI, phase=i=>tau*i/n;
const input=Array.from({length:n},(_,i)=>amp*(1+Math.cos(phase(i))));
const g=pupils[0].board.gene;
function gauge(kind,a,b) {
  const box=chambers({kind},g.mobility);
  return g.gauge*(1-box.step([a,b,0])[2]);
}
const single=input.map(x=>gauge('junction',x,0));
const readers=pupils.map(({board,state})=>{
  const first=expose(board,[{time:0,port:1,amplitude:.22},{time:8,port:5,amplitude:0}])[0];
  const pupil=develop(board,state);
  return y=>{
    // Only the first decision is scored. Close a paid trial by replaying
    // the same evidence, without feedback or weight updates.
    const cues=[first,y];
    pupil.inspect(cues);
    const {action}=pupil.choose([0,1,2],false);
    if(action===0){
      pupil.resample(cues,.16);
      pupil.choose([1,2],false);
    }
    pupil.finish(0,false);
    return action;
  };
});
const table=[];
for(let i=0;i<n;i++) for(let j=0;j<n;j++){
  const a=input[i],b=input[j], combined=gauge('junction',a,b);
  const added=single[i]+single[j];
  table.push({a,b,combined,added,mixed:combined-added,
    straight:gauge('straight',a,b)-gauge('straight',a,0)-gauge('straight',0,b),
    choices:readers.map(read=>[read(combined),read(added)])});
}
function sheet(shift){
  const rows=[];
  for(let y=0;y<n;y++) for(let x=0;x<n;x++){
    const i=(7*x+y)%n, j=(cycles*x-y+n+shift)%n;
    rows.push({x,y,...table[i*n+j]});
  }
  return rows;
}
function component(rows,fn,k=cycles-7,l=-2){
  let re=0,im=0;
  for(const row of rows){
    const t=phase(k*row.x+l*row.y);
    re+=fn(row)*Math.cos(t);
    im-=fn(row)*Math.sin(t);
  }
  return [re,im].map(x=>2*x/rows.length);
}
const rows=sheet(0);
const measures=Object.fromEntries(['a','b','combined','added','mixed','straight'].map(
  key=>[key,component(rows,r=>r[key])]));
const report={n,amp,cycles,measures,half:component(sheet(n/2),r=>r.mixed),
  sum:component(rows,r=>r.mixed,cycles+7,0),
  straightMax:Math.max(...rows.map(r=>Math.abs(r.straight))),
  max:Math.max(...rows.map(r=>Math.abs(r.mixed))),
  pupils:pupils.map(({board},i)=>({
    seed:board.gene.seed,
    changed:rows.filter(r=>r.choices[i][0]!==r.choices[i][1]).length,
    buyChanged:rows.filter(r=>(r.choices[i][0]===0)!==(r.choices[i][1]===0)).length,
    buy:[0,1].map(arm=>component(rows,r=>+(r.choices[i][arm]===0)))
  }))};
console.log(JSON.stringify({report,fields:rows.map(r=>[r.a,r.b,r.combined,r.mixed])}));
