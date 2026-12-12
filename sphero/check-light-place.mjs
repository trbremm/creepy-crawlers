import {replay} from '../docs/bolt/light-loop.js';
import {weights} from '../docs/bolt/light-place-weights.js';
import {recognize} from '../docs/bolt/light-place.js';
import assert from 'node:assert/strict';

const fresh=process.argv.includes('--fresh');
const seeds=Array.from({length:fresh?32:8},(_,i)=>fresh?90001+137*i:11+i);
function median(xs){
  xs.sort((a,b)=>a-b);
  return (xs[xs.length/2-1]+xs[xs.length/2])/2;
}
const error=(frames,key)=>median(frames.map(f=>f[key]));
const last=p=>p.slice(-100);
function score(scene,model){
  const paths=seeds.map(seed=>replay({seed,scene},model?'learned':'trail',model).path);
  const frames=paths.flat(),third=paths.flatMap(last);
  const hits=frames.filter(f=>f.match!==undefined);
  const isolated=paths.flatMap(p=>p.filter(f=>f.nomination>=0).map(f=>{
    const [x,y]=p[f.nomination].pos;
    return Math.hypot(f.pos[0]-x,f.pos[1]-y);
  }));
  return {
    drift:Math.round(error(third,'before')*100),cm:Math.round(error(third,'error')*100),
    wins:paths.filter(p=>error(last(p),'before')>error(last(p),'error')).length,
    nominations:isolated.length,far:isolated.filter(d=>d>.4).length,
    hits:hits.length,wrong:hits.filter(f=>f.alias).length,
    middle:hits.filter(f=>f.pass===1).length
  };
}
if(process.argv.includes('--local')){
  const local=await import('../light-place-local.js');
  weights.splice(0,weights.length,...local.weights);
}
let passed=true;
for(const [i,model] of [null,...weights].entries()){
  const scenes={};
  for(const scene of ['steady','uniform','outage','detour','pace']){
    scenes[scene]=score(scene,model);
    console.log(i?30+i:'ref',scene,JSON.stringify(scenes[scene]));
  }
  const {steady:s,uniform:u,outage:o}=scenes;
  if(i){
    let intact=0,reversed=0;
    for(const seed of seeds){
      const {path}=replay({seed},'dead');
      const lux=path.map(f=>f.reading.lux),survey=lux.slice(0,101);
      for(let end=112;end<=200;end++){
        const q=lux.slice(end-11,end+1);
        const near=j=>j>=0&&Math.abs(j-(end-100))<=2;
        intact+=near(recognize(survey,q,model));
        reversed+=near(recognize(survey,q.reverse(),model));
      }
    }
    console.log(30+i,{intact,reversed,total:seeds.length*89});
    assert(intact>reversed);
  }
  if(i)passed &&= s.cm<=40&&s.wins>=seeds.length*.875&&s.wrong<s.hits*.03&&u.hits===0&&o.middle<s.middle*.05;
}
if(fresh)assert(passed);
