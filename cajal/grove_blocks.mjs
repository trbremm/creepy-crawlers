// Change schedule only. Restore pressure after every snapshot exam.
import assert from 'node:assert/strict';

export function blocks({w,best,truth,exam,prior,stores,start,replay,probe}){
  const crossings=w.test.filter(best.spans);
  const probes=[crossings.slice(16),w.test.filter(k=>!best.spans(k)).slice(16)];
  const rows=[];
  function trace(initial,sequence){
    let state=initial;
    return [null,...sequence].map(pair=>{
      if(pair)state=replay(state,[pair]);
      const vent=state.slice();
      for(const j of ends)vent[j]=0;
      return {pair,pressure:leaves(state),target:truth(best.edge),
        intact:probe(state,false),noBias:probe(state,true),vent:probe(vent,false)};
    });
  }
  const ends=best.edge.map((j,b)=>stores[j+b*stores.length/2]);
  const leaves=p=>ends.map(j=>p[j]);
  const ordered=(xs,flip)=>flip?xs.slice().reverse():xs;
  for(const corrupt of [false,true]){
    const initial=start(corrupt);
    for(const treeBack of [false,true])for(const crossBack of [false,true]){
      const tree=ordered(w.pairs,treeBack),cross=ordered(crossings.slice(0,16),crossBack);
      const placements=['after','before'];
      if(!treeBack&&!crossBack)placements.push('firstOnly','lastOnly');
      for(const placement of placements){
        let state=initial;
        const history=[];
        for(let i=1;i<=8;i++){
          const first=placement==='before'||(placement==='firstOnly'&&i===1)||
            (placement==='lastOnly'&&i===8);
          const mid=replay(state,first?cross:tree);
          state=replay(mid,first?tree:cross);
          const errors=probes.map(keys=>keys.length-exam(state,keys).correct);
          const bridge=exam(state,[best.edge]).answers[0]*truth(best.edge);
          history.push({errors,bridge,mid:leaves(mid),end:leaves(state)});
          if(treeBack===crossBack&&placement===(treeBack?'before':'after')&&[1,2,4,8].includes(i)){
            const old=prior.find(r=>r.seed===w.seed&&r.corrupt===corrupt&&
              r.kind==='distributed'&&r.reverse===treeBack);
            assert.deepEqual({errors,bridge},old.history[1+Math.log2(i)]);
          }
        }
        rows.push({seed:w.seed,corrupt,treeBack,crossBack,placement,
          trace:!treeBack&&!crossBack&&placement==='before'?trace(initial,cross.concat(tree)):undefined,
          initial:leaves(initial),counts:probes.map(xs=>xs.length),history});
      }
    }
  }
  return rows;
}
