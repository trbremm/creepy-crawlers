// The examiner supplies impacts, reads opposing taps and never feeds the score back.
import {tissue} from '../volumes/voice.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const {stages,seed,resume,clock}=JSON.parse(readFileSync(0,'utf8'));
const floor=.001, ticks=72;
function view(g,from,to,cut=0){
  const at=(leaf,k)=>175*leaf+g.inputs[k];
  return {...g,inputs:g.inputs.map(x=>175*from+x),
    ports:g.inputs.map((_,k)=>[at(to,k)+150,at(to,(k+4)%8)+150]),
    edges:g.edges.map(([a,b,z,t])=>[a,b,z,cut!==0&&t===cut])};
}
function join(a,b){
  return {x:a.x.concat(b.x),v:a.v.concat(b.v),load:a.load.concat(b.load,Array(25).fill(0))};
}
function train(g,state,id){
  const brain=tissue(view(g,0,0),state);
  for(let t=0;t<42;t++){
    const k=g.boundary[((seed>>Math.floor(t/9))+id)%g.boundary.length];
    brain.step(t%9===0?{message:[k]}:{});
  }
  return brain.save();
}
function waves(g,state,from,to,cut=0){
  const graph=view(g,from,to,cut);
  return g.boundary.map(k=>{
    const b=tissue(graph,state);
    return Array.from({length:ticks},(_,i)=>b.step(i?{}:{message:[k]},{split:!!cut}));
  });
}
function assess(rows,keys,threshold=floor){
  // Score one common clock for all inputs. Never choose a different time per example.
  const curve=Array.from({length:ticks},(_,t)=>{
    const margins=keys.map((k,i)=>{
      const r=rows[i][t];
      return r[k]-Math.max(...keys.filter(j=>j!==k).map(j=>r[j]));
    });
    return {tick:t+1,hits:margins.filter(x=>x>threshold).length,min:Math.min(...margins)};
  });
  const best=xs=>xs.reduce((a,b)=>a.hits>b.hits||a.hits===b.hits&&a.min>=b.min?a:b);
  return {early:best(curve.slice(0,12)),best:best(curve)};
}
function symmetry(g,n){
  // Compare the entire cold response with a rotated or reflected copy.
  const r=waves(g,undefined,0,n-1), keys=g.boundary;
  function error(map){
    let e=0;
    keys.forEach((k,i)=>r[i].forEach((row,t)=>keys.forEach(j=>{
      e=Math.max(e,Math.abs(row[j]-r[keys.indexOf(map(k))][t][map(j)]));
    })));
    return e;
  }
  return {reflection:error(k=>(8-k)%8),turn:error(k=>(k+8/keys.length)%8),
          half:error(k=>(k+4)%8)};
}
function examine(g,state,n){
  const keys=g.boundary, data=waves(g,state,0,n-1);
  const distant=assess(data,keys), cuts=[];
  for(let j=1;j<n;j++){
    const r=waves(g,state,0,n-1,j);
    assert(r.every(x=>JSON.stringify(x)===JSON.stringify(r[0])));
    cuts.push(assess(r,keys).best.hits);
  }
  const local=Array.from({length:n},(_,i)=>assess(waves(g,state,i,i),keys).best.hits);
  const coarse=keys.map((_,i)=>data[i-i%2]);
  const reversed=keys.map((_,i)=>data[(i+keys.length/2)%keys.length]);
  const at=(clock?.[n]??distant.best.tick)-1;
  const fixed=rows=>assess(rows.map(r=>Array(ticks).fill(r[at])),keys).best.hits;
  const cold=symmetry(g,n);
  assert(cold.reflection<1e-12&&cold.half<1e-12);
  const settle=[];
  if(n===4){
    const b=tissue(view(g,0,3),state);
    for(let i=1;i<=192;i++){
      b.step({});
      if(i!==72&&i!==192)continue;
      const s=b.save(),r=waves(g,s,0,3);
      const best=assess(r,keys).best;
      const t=(clock?.['wait'+i]??best.tick)-1;
      const read=rs=>assess(rs.map(row=>Array(ticks).fill(row[t])),keys).best.hits;
      const old=(from,to,labels,at)=>{
        const r=waves({...g,boundary:labels},s,from,to);
        return assess(r.map(row=>Array(ticks).fill(row[at-1])),labels).best.hits;
      };
      settle.push({wait:i,best,tick:t+1,hits:read(r),coarse:read(keys.map(k=>r[k-k%2])),
        oldLeaves:[0,1,2,3].map(j=>old(j,j,[0,4],clock[1])),
        oldPairs:[0,2].map(j=>old(j,j+1,[0,2,4,6],clock[2])),
        onlyMotionSettled:read(waves(g,{...s,load:state.load},0,3)),
        onlyLoadSettled:read(waves(g,{...state,load:s.load},0,3)),
        neither:read(data),
        opposite:read(keys.map(k=>r[(k+4)%8])),early:assess(r,keys).early.hits,
        local:keys.slice(0,4).map(j=>assess(waves(g,s,j,j),keys).best.hits),
        weak:assess(r,keys,.00001).best,
        cuts:[1,2,3].map(j=>read(waves(g,s,0,3,j)))});
    }
  }
  return {n,keys,local,distant,cuts,clock:at+1,matched:fixed(data),
    coarse:fixed(coarse),opposite:fixed(reversed),
    cold,settle,weak:assess(data,keys,.00001).best,
    noFatigue:assess(waves({...g,fatigue:0},state,0,n-1),keys).best};
}
if(resume){
  console.log(JSON.stringify(examine(stages[2],resume,4)));
}else{
  const leaves=Array.from({length:4},(_,i)=>train(stages[0],undefined,i));
  const pairs=[0,2].map(i=>train(stages[1],join(leaves[i],leaves[i+1]),i/2));
  const state=join(...pairs);
  const results=[...leaves.map(s=>examine(stages[0],s,1)),
                 ...pairs.map(s=>examine(stages[1],s,2))];
  for(const row of results)clock[row.n]??=row.clock;
  results.push(examine(stages[2],state,4));
  console.log(JSON.stringify({state,results,clock}));
}
