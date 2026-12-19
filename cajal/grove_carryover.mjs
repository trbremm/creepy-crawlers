// Matched continuation forks from both points of a circular schedule.
import assert from 'node:assert/strict';

export function carryover({w,best,truth,exam,stores,start,replay,unit}){
  const crossings=w.test.filter(best.spans);
  const local=w.test.filter(k=>!best.spans(k));
  assert(Math.min(crossings.length,local.length)>=16);
  const probes=[crossings.slice(16),local.slice(16)];
  const extra=crossings.slice(0,16);
  const orders=[w.pairs.concat(extra),extra.concat(w.pairs)];
  const distance=(a,b)=>a.filter((x,i)=>x!==b[i]).length;
  function compare(states){
    const leaves=states.map(p=>stores.map(i=>Math.sign(p[i])));
    const tests=states.map(p=>probes.map(keys=>exam(p,keys)));
    return {
      errors:tests.map(ts=>ts.map(t=>t.count-t.correct)),
      ties:tests.map(ts=>ts[0].ties+ts[1].ties),
      disagreements:probes.map((_,i)=>distance(tests[0][i].answers,tests[1][i].answers)),
      bridge:states.map(p=>exam(p,[best.edge]).answers[0]*truth(best.edge)),
      leafDifferences:distance(...leaves)
    };
  }
  const rows=[];
  for(const corrupt of [false,true]){
    const initial=start(corrupt);
    const practice=(p,order,count)=>replay(p,Array(count).fill(order).flat());
    const trained=orders.map(order=>practice(initial,order,8));
    const before=compare(trained);
    // Each continuation starts from the same two immutable checkpoints.
    const suffix=orders.map(order=>{
      const first=trained.map(p=>practice(p,order,1));
      return [compare(first),compare(first.map(p=>practice(p,order,7)))];
    });
    let hidden;
    if(w.seed===105&&corrupt){
      const grid=w.pairs.concat(w.test);
      function test(state){
        return {
          grid:grid.map(key=>unit(state,key)),
          probes:probes.flatMap(keys=>exam(state,keys).answers)
        };
      }
      const paths=trained.map(p=>[p]);
      for(const path of paths)for(let i=0;i<8;i++)path.push(replay(path.at(-1),orders[1]));
      const history=paths[0].map((p,i)=>{
        const a=test(p),b=test(paths[1][i]);
        return {pass:i,grid:distance(a.grid,b.grid),probes:distance(a.probes,b.probes)};
      });
      const reference=paths.map(path=>test(path.at(-1)));
      const interventions=trained.map((p,i)=>{
        const donor=trained[1-i];
        function run(q){
          const now=test(q),later=test(practice(q,orders[1],8));
          return {now:distance(test(p).grid,now.grid),
            later:reference.map(r=>distance(later.probes,r.probes)),
            grid:reference.map(r=>distance(later.grid,r.grid))};
        }
        const vent=p.map((v,j)=>stores.includes(j)?v:0);
        const swap=donor.map((v,j)=>stores.includes(j)?v:p[j]);
        const single=[];
        for(const [leaf,j] of stores.entries())if(p[j]!==donor[j]){
          const q=p.slice();
          q[j]=donor[j];
          single.push({leaf,own:p[j],other:q[j],...run(q)});
        }
        return {vent:run(vent),swap:run(swap),unit:run(vent.map(Math.sign)),single};
      });
      hidden={history,interventions};
    }
    rows.push({seed:w.seed,corrupt,hidden,edge:best.edge,counts:probes.map(xs=>xs.length),before,suffix});
  }
  return rows;
}
