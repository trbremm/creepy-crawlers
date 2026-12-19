// Offline paired replay. All wave transplants occur after teacher feedback.
import assert from 'node:assert/strict';
import {step} from '../kraken/pressure_only.mjs';

export function makeRelay({w,stores,unit,replay,exam},s){
  assert.equal(w.seed,203);
  const [left,right]=s.banks;
  const leaf=left.leaves[3];
  const grid=w.pairs.concat(w.test);
  const distance=(a,b)=>a.filter((x,i)=>x!==b[i]).length;
  return ({record,corrupt,k,forks,tail,tests,novel})=>{
    if(!corrupt||k!==0)return {};
    const cue=novel[4];
    assert.deepEqual(cue,[3,9]);
    const initial=[forks[0],forks[2]];
    const paths=initial.map(start=>{
      let p=start;
      return tail.map(pair=>{
        const {frames,answer}=record(p,pair);
        const before=p[leaf.store];
        p=frames.at(-1);
        return {answer,before,after:p[leaf.store],frames};
      });
    });
    const trace=tail.map((pair,i)=>{
      const samples=paths.map(path=>{
        const {answer,before,after,frames:f}=path[i];
        return {answer,before,after,source:f[0][right.leaves[pair[1]].store],
          echo:f[9][right.echo],reflection:f[9][s.reflection],reward:f[8][s.reward],
          incoming:f[14][leaf.down]};
      });
      return {lesson:i+6,pair,samples,delta:Math.abs(samples[0].incoming-samples[1].incoming)};
    });
    const active=trace.filter(x=>x.pair[0]===3);
    const largest=active.reduce((a,b)=>b.delta>a.delta?b:a);
    const first=active.find(x=>x.delta>1e-6);
    function assess(p){
      const before=grid.map(key=>unit(p,key));
      const q=replay(p,[cue]);
      return {before,after:tests.flatMap(keys=>exam(q,keys).answers),
        memory:[p[leaf.store],q[leaf.store]],choice:unit(p,cue)};
    }
    const final=paths.map(path=>path.at(-1).frames.at(-1));
    const refs=final.map(assess);
    assert.deepEqual([distance(refs[0].before,refs[1].before),
      distance(refs[0].after,refs[1].after)],[0,11]);
    const interventions=[];
    function check(p,recipient,lesson,mode){
      const r=assess(p);
      interventions.push({recipient,lesson,mode,choice:r.choice,memory:r.memory,
        before:distance(refs[0].before,r.before),after:refs.map(q=>distance(q.after,r.after))});
    }
    for(const recipient of [0,1]){
      const q=final[recipient].slice();
      q[leaf.store]=final[1-recipient][leaf.store];
      check(q,recipient,141,'final');
      for(const row of active){
        const i=row.lesson-6;
        const f=paths[recipient][i].frames,g=paths[1-recipient][i].frames;
        const edits=[['incoming',14,leaf.down]];
        if(row===largest)edits.push(['echo',9,right.echo],
          ['sign',9,right.echo],['magnitude',9,right.echo],
          ['frozen',14,leaf.down],['selfFrozen',14,leaf.down],['reflection',9,s.reflection],
          ['neighbor',14,left.leaves[2].down],['prior',13,leaf.down],['next',15,leaf.down]);
        for(const [mode,t,site] of edits){
          let p=f[t].slice();
          if(mode==='sign')p[site]=Math.sign(g[t][site])*Math.abs(p[site]);
          else if(mode==='magnitude')p[site]=Math.sign(p[site])*Math.abs(g[t][site]);
          else if(mode!=='selfFrozen')p[site]=g[t][site];
          for(let j=t+1;j<f.length;j++)p=step(s,p,[]);
          if(mode==='frozen'||mode==='selfFrozen'){
            for(let j=i+1;j<tail.length;j++){
              p=record(p,tail[j],trace[j].samples[recipient].reward).frames.at(-1);
            }
            if(mode==='selfFrozen')assert.deepEqual(p,final[recipient]);
            check(p,recipient,row.lesson,mode);
          }else check(replay(p,tail.slice(i+1)),recipient,row.lesson,mode);
        }
      }
    }
    const differingRewards=trace.filter(x=>x.samples[0].reward!==x.samples[1].reward).map(x=>x.lesson);
    return {cue,first:first?.lesson,largest:largest.lesson,active,interventions,differingRewards,
      initialDifferences:stores.flatMap((site,i)=>initial[0][site]!==initial[1][site]?[i]:[])};
  };
}
