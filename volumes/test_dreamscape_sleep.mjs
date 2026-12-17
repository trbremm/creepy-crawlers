import {strict as assert} from 'node:assert';
import {test} from 'node:test';
import {consolidate, estimate, checkSummary} from './aster_resonance.mjs';

for(const kind of ['delay-10','log-64']){
  test(kind+' sums only completed returns and supports repeated sleep',()=>{
    const g={summary:kind,bandwidth:.65,prior:3,capacity:131072};
    const field=kind==='delay-10'?'resonance':'survival';
    const rows=Array.from({length:2400},(_,i)=>[
      kind==='delay-10'?(i%40+1)/10:Math.exp(-10+Math.sin(i)*4),.5+.49*Math.cos(i)
    ]);
    const cut=1300;
    const pending=[{away:true}];
    const state={history:rows.slice(0,cut),sleep:structuredClone(pending)};
    const m={[field]:state};
    consolidate(m,{resonance:g});
    assert.equal(state.history.length,0);
    assert.equal(state.summary.count,cut);
    state.history.push(...rows.slice(cut));
    for(let i=0;i<2;i++){
      for(const [x] of rows.slice(0,100)){
        const plain=estimate(rows,x,g);
        const compact=estimate(state.history,x,g,state.summary);
        assert.ok(Math.abs(plain.local-compact.local)<1e-10);
        assert.ok(Math.abs(plain.pool-compact.pool)<1e-10);
      }
      consolidate(m,{resonance:g});
      assert.deepEqual(state.sleep,pending);
      assert.equal(state.summary.count,rows.length);
    }
    const saved=structuredClone(state);
    consolidate(m,{resonance:g});
    assert.deepEqual(state,saved);
    assert.throws(()=>checkSummary(state,{},kind));
    state.summary.count++;
    assert.throws(()=>checkSummary(state,g,kind));
  });
}
test('irregular timing cannot silently enter the tick summary',()=>{
  const state={history:[[.25,.1]]};
  assert.throws(()=>consolidate({resonance:state},{resonance:{summary:'delay-10'}}));
  assert.deepEqual(state.history,[[.25,.1]]);
});
