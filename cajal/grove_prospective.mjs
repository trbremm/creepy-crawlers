// Freeze all addresses before creating either shifted pressure history.
import assert from 'node:assert/strict';
import {step} from '../kraken/pressure_only.mjs';

export function prospective({w,best,exam,start,replay,record,s,unit,immediate=false,opposition=false,firstPartner=false}){
  const extra=w.test.filter(best.spans).slice(0,16);
  const keys=Array(3).fill(extra.concat(w.pairs)).flat();
  const first=keys[0];
  const index=keys.findIndex(([i,j])=>j===first[1]&&i!==first[0]);
  const out={seed:w.seed,first,edge:best.edge,lesson:index+1};
  if(index<0)return {...out,missing:'relay'};
  const relay=keys[index];
  const pool=w.test.filter(key=>!extra.includes(key));
  const candidates=pool.filter(([i,j])=>i===relay[0]&&j!==relay[1]);
  if(opposition){
    const native=replay(start(true),keys.slice(0,index+1));
    const strength=key=>Math.abs(native[s.banks[1].leaves[key[1]].store]);
    if(!firstPartner)candidates.sort((a,b)=>strength(b)-strength(a));
    if(candidates.length)out.strength=strength(candidates[0]);
  }
  const cue=candidates[0];
  if(!cue)return {...out,relay,missing:'challenge'};
  const tests=pool.filter(k=>k!==cue);
  assert.equal(tests.length,208);
  const grid=w.pairs.concat(w.test);
  const distance=(a,b)=>a.filter((x,i)=>x!==b[i]).length;
  const [left,right]=s.banks;
  const source=right.leaves[first[1]],destination=left.leaves[relay[0]];
  const cases=[];
  for(const corrupt of [true,false]){
    const f=record(start(corrupt),first).frames;
    const cache=[];
    function finish(frames,value){
      let p=frames[9].slice();
      p[right.echo]=value;
      for(let t=10;t<frames.length;t++)p=step(s,p,[]);
      if(value===frames[9][right.echo])assert.deepEqual(p,frames.at(-1));
      const hit=cache.find(q=>q.p.every((x,j)=>x===p[j]));
      if(hit)return hit.result;
      const end=immediate?p:replay(p,keys.slice(index+1));
      const after=replay(end,[cue]);
      const result={grid:grid.map(key=>unit(end,key)),now:exam(end,tests).answers,
        later:exam(after,tests).answers,
        memory:[p[destination.store],end[destination.store],after[destination.store]]};
      if(opposition){
        const teacher=record(end,cue);
        assert.deepEqual(teacher.frames.at(-1),after);
        const reward=teacher.frames[8][s.reward];
        assert.equal(Math.abs(reward),1);
        result.reward=reward;
        const alternate=record(end,cue,-reward).frames.at(-1);
        const opposite={...result,later:exam(alternate,tests).answers,
          memory:[p[destination.store],end[destination.store],alternate[destination.store]]};
        const original={...result};
        result.negative=reward<0?original:opposite;
        result.positive=reward>0?original:opposite;
      }
      cache.push({p,result});
      return result;
    }
    const histories=[-1,1,0].map(dt=>{
      let p=f[13].slice();
      for(let t=13;t<f.length-1;t++){
        if(t===14)p[source.down]=0;
        if(t===14+dt)p[source.down]=f[14][source.down];
        p=step(s,p,[]);
      }
      if(!dt)assert.deepEqual(p,f.at(-1));
      const frames=record(replay(p,keys.slice(1,index)),relay).frames;
      return {frames,echo:frames[9][right.echo],write:p[source.store]};
    });
    let parent;
    for(const condition of (opposition?[null,'negative','positive']:[null])){
      const select=r=>condition?r[condition]:r;
      const base=histories.map(h=>select(finish(h.frames,h.echo)));
      const metrics=r=>({grid:distance(base[0].grid,r.grid),now:distance(base[0].now,r.now),
        later:base.map(q=>distance(q.later,r.later)),memory:r.memory});
      const transfers={};
      for(const mode of ['sign','magnitude']){
        const rows=histories.slice(0,2).map(({frames,echo},i)=>{
          const donor=histories[1-i].echo;
          const value=mode==='sign'?Math.sign(donor)*Math.abs(echo):Math.sign(echo)*Math.abs(donor);
          return metrics(select(finish(frames,value)));
        });
        const strict=distance(base[0].grid,base[1].grid)===0&&distance(base[0].now,base[1].now)===0&&
          distance(base[0].later,base[1].later)>0&&rows.every((r,i)=>!r.grid&&!r.now&&!r.later[1-i]);
        transfers[mode]={rows,strict};
      }
      const summary={corrupt,history:histories.map(({echo,write},i)=>({echo,write,...metrics(base[i])})),
        ...transfers};
      if(condition)parent[condition]=summary;
      else{
        parent=summary;
        if(opposition)parent.rewards=base.map(q=>q.reward);
        cases.push(parent);
      }
    }
  }
  return {...out,relay,cue,cases};
}
