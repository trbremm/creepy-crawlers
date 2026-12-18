// Isolate readout geometry on a copy of the exact joined lattice.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/fusion_memory.mjs';
import assert from 'node:assert/strict';
const {state,board,seed}=JSON.parse(readFileSync(0,'utf8'));
const mesh=board.stages[2],rim=mesh.inputs.map(x=>675+x);
const graph={...mesh,ports:rim.map((x,k)=>[x,rim[(k+4)%8]])};
const resting=tissue(graph,state.sensor);
for(let i=0;i<72;i++)resting.step({});
const settled=resting.save();
function record(a,d,gap){
  const b=tissue(graph,settled),frames=[];
  for(let i=0;i<59+gap;i++){
    if(i===0)b.excite(mesh.inputs[a]);
    if(i===gap&&d!==null)b.excite(mesh.inputs[d]);
    const taps=b.step({});
    if(i===58||i===58+gap)frames.push([taps,b.displacement(rim)]);
  }
  return frames;
}
function win(x,keys,threshold){
  return Math.min(...keys.map(k=>x[k]))-Math.max(...x.filter((_,k)=>!keys.includes(k)))>threshold;
}
// Match the single-ended sensor gain to the same pressure units.
const single=mesh.boundary.map(k=>record(k,null,0)[0][1][k]);
const gain=mesh.coupling*Math.sign(single[0]);
const arrivals={};
for(const gap of [0,1,6,12,24,48,72,96]){
  let paired=0,raw=0,opposing=0,rawOpposing=0,count=0;
  for(let a=0;a<8;a++)for(let d=0;d<8;d++){
    // At zero gap count unordered distinct contacts only. Multiplicity
    // cannot be inferred by a winner-takes-all examiner.
    if(!gap&&d<=a)continue;
    const frames=record(a,d,gap);
    const hits=frames.map(([x,y],i)=>{
      const keys=gap?[i?d:a]:[a,d];
      return [win(x,keys,.001),win(y.map(v=>gain*Math.tanh(v)),keys,.001)];
    });
    const p=hits.every(h=>h[0]),r=hits.every(h=>h[1]);
    paired+=p;raw+=r;count++;
    if(Math.abs(a-d)===4){opposing+=p;rawOpposing+=r;}
  }
  arrivals[gap]={count,paired,raw,opposing,rawOpposing};
}
function probe(s){
  const b=develop(board,s);
  let error=0,power=0;
  for(let i=0;i<120;i++){
    const hits=i%5?[]:s.ids.map((_,j)=>[j,(j+i/5)%2*4]);
    for(const h of b.step({hits},{freeze:true}).history){
      for(const x of h.residual)error+=x*x;
      for(const x of h.input)power+=x*x;
    }
  }
  assert(Number.isFinite(error/power));
  return error/power;
}
const comparison={};
// Same number of ticks for every arm. Identical read-only tactile weights.
// Only external exposure and plasticity of the temporal sheets vary.
for(const exposure of ['quiet','uniform','rare'])for(const rule of
    ['free','frozen','locked','briefLock','retain']){
  const b=develop(board,state,{arm:rule==='retain'?'retain':'local'});
  let born=0,lost=0;
  for(let trial=0;trial<8;trial++){
    const k=exposure==='rare'?7:(trial+seed)%8;
    for(let i=0;i<132;i++){
      const hits=i===72&&exposure!=='quiet'?[[0,k]]:[];
      const out=b.step({hits},{freeze:rule==='frozen',lock:rule==='locked'||(rule==='briefLock'&&trial<2)});
      for(const h of out.history){born+=h.born.length;lost+=h.lost.length;}
    }
  }
  for(let i=0;i<72;i++)b.step({},{freeze:true});
  const s=b.save();
  const links=s.sheets.map(l=>l.sheet.cells.reduce((n,c)=>n+c.active.length,0));
  comparison[exposure+'-'+rule]={error:probe(s),links,born,lost};
}
console.log(JSON.stringify({arrivals,comparison,gain}));
