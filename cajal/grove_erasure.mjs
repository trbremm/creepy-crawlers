// Reuse the same timing perturbations. A state is all sites, including echoes.
import assert from 'node:assert/strict';

export function makeChallenge({w,stores,unit,replay,exam}){
  const grid=w.pairs.concat(w.test);
  const comparisons=[[0,2],[0,1],[2,1]]; // Early-late, early-native, late-native.
  const same=(a,b)=>a.every((v,i)=>v===b[i]);
  const distance=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
  function residual(a,b){
    const d=a.map((v,i)=>Math.abs(v-b[i]));
    return {sites:d.filter(Boolean).length,peak:Math.max(...d),
      leaves:stores.filter(i=>d[i]).length,storedPeak:Math.max(...stores.map(i=>d[i]))};
  }
  function advance(states,key){
    return states.map((p,i)=>{
      const match=states.findIndex(q=>same(q,p));
      return match===i?replay(p,[key]):null;
    }).map((q,i,all)=>q??all[states.findIndex(p=>same(p,states[i]))]);
  }
  return ({forks,tail,tests,ordinary,novel,corrupt,k})=>{
    const held=p=>tests.flatMap(keys=>exam(p,keys).answers);
    const results=comparisons.map(()=>({equalAfter:null}));
    let states=forks;
    for(let i=0;i<tail.length;i++){
      states=advance(states,tail[i]);
      comparisons.forEach(([a,b],j)=>{
        if(same(states[a],states[b]))results[j].equalAfter??=i+1;
      });
    }
    const panels=states.map(p=>({held:held(p),grid:grid.map(key=>unit(p,key))}));
    const follow=keys=>{
      let ps=states;
      const answers=keys.map(key=>{
        const row=ps.map(p=>unit(p,key));
        ps=advance(ps,key);
        return row;
      });
      const final=ps.map(held);
      return comparisons.map(([a,b])=>({
        choices:answers.filter(row=>row[a]!==row[b]).length,
        held:distance(final[a],final[b]),residual:residual(ps[a],ps[b])
      }));
    };
    const control=follow(ordinary),challenge=follow(novel);
    comparisons.forEach(([a,b],j)=>{
      const r=results[j];
      Object.assign(r,{held:distance(panels[a].held,panels[b].held),
        grid:distance(panels[a].grid,panels[b].grid),residual:residual(states[a],states[b]),
        ordinary:control[j],novel:challenge[j]});
      if(r.equalAfter!==null)assert.equal(r.residual.sites+r.held+r.grid+
        r.ordinary.choices+r.ordinary.held+r.novel.choices+r.novel.held,0);
    });
    let detail;
    if(w.seed===203&&corrupt&&k===0){
      const pair=[states[0],states[2]];
      const keys=tests.flat();
      const different=ps=>{
        const [a,b]=ps.map(held);
        return keys.filter((_,i)=>a[i]!==b[i]);
      };
      const projection=fn=>pair.map(p=>{
        const q=p.map(()=>0);
        for(const j of stores)q[j]=fn(p[j]);
        return q;
      });
      const trace=ps=>{
        const initial=different(ps).length;
        const prefix=[],alone=[];
        let current=ps;
        for(const key of novel){
          current=advance(current,key);
          prefix.push(different(current).length);
          const next=advance(ps,key);
          const changed=different(next);
          const ends=[stores[key[0]],stores[16+key[1]]];
          alone.push({key,changed,choices:ps.map(p=>unit(p,key)),
            before:ps.map(p=>ends.map(j=>p[j])),after:next.map(p=>ends.map(j=>p[j]))});
        }
        return {initial,prefix,alone,final:different(current)};
      };
      detail={original:trace(pair),vent:trace(projection(v=>v)),
        rounded:trace(projection(v=>Math.round(v*1000)/1000)),
        sign:trace(projection(Math.sign))};
    }
    return {pairs:results,detail};
  };
}
