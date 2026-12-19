// Intervene at one measured time slice, downstream of lesson 43 feedback.
import assert from 'node:assert/strict';
import {step} from '../kraken/pressure_only.mjs';

export function wave({w,best,stores,exam,unit,start,replay,record,s}){
  assert.equal(w.seed,105);
  const x=w.test.filter(best.spans),extra=x.slice(0,16);
  const tests=[x.slice(16),w.test.filter(k=>!best.spans(k)).slice(16)];
  const repeat=list=>Array(8).fill(list).flat();
  const keys=repeat(extra.concat(w.pairs));
  const init=start(true),a=replay(init,repeat(w.pairs.concat(extra)));
  const b=a.slice();
  b[stores[10]]=replay(init,keys)[stores[10]];
  assert.deepEqual(keys[42],[10,15]);
  assert.deepEqual(keys[66],[12,15]);
  const captures=[a,b].map(p=>record(replay(p,keys.slice(0,42)),keys[42]));
  const right=s.banks[1].leaves[15],neighbor=s.banks[1].leaves[14];
  const t=14;
  const samples=captures.map(({frames,diff})=>{
    assert.deepEqual(frames.flatMap((p,i)=>p[right.down]?[i]:[]),[t]);
    return {diff,reward:frames[8][s.reward],incoming:frames[t][right.down],
      trace:frames[t][right.trace],before:frames[t][right.store],after:frames[t+1][right.store]};
  });
  const rows=[];
  for(const [recipient,{frames}] of captures.entries()){
    const donor=captures[1-recipient].frames;
    for(const mode of ['sham','exchange','neighbor','prior','next','early','late','earlyScaled','lateScaled']){
      let p=frames[t-1].slice();
      const early=mode.startsWith('early'),late=mode.startsWith('late');
      const gain=v=>Math.tanh(12*v);
      let injected;
      for(let i=t-1;i<frames.length-1;i++){
        if((early||late)&&i===t)p[right.down]=0;
        if(i===t+(early?-1:late?1:0)&&(early||late||mode==='exchange')){
          injected=donor[t][right.down];
          if(mode.endsWith('Scaled'))injected*=gain(frames[t][right.trace])/gain(p[right.trace]);
          assert(Math.abs(injected)<=2);
          p[right.down]=injected;
        }
        if((mode==='prior'&&i===t-1)||(mode==='next'&&i===t+1))
          p[right.down]=donor[i][right.down];
        if(i===t&&mode==='neighbor')p[neighbor.down]=donor[i][neighbor.down];
        p=step(s,p,[]);
      }
      if(mode==='sham')assert.deepEqual(p,frames.at(-1));
      const state=replay(p,keys.slice(43,66));
      const answer=unit(state,keys[66]);
      const final=replay(state,keys.slice(66));
      const results=tests.map(xs=>exam(final,xs));
      rows.push({recipient,mode,injected,write:p[right.store],answer,
        errors:results.reduce((n,r)=>n+r.count-r.correct,0),
        answers:results.flatMap(r=>r.answers),
        state:['sham','exchange'].includes(mode)?state:undefined});
    }
  }
  return {samples,pair:keys[66],rows};
}
