// Offline intervention schedule. No graph or cut membership enters the sheet.
import assert from 'node:assert/strict';

export function cycles({w,best,base,truth,exam,train}){
  const cross=w.test.filter(best.spans);
  const local=w.test.filter(key=>!best.spans(key));
  const probes=[cross.slice(16),local.slice(16)];
  assert(probes.every(xs=>xs.length>0));
  const extras={
    tree:[],
    within:local.slice(0,16),
    repeated:Array(16).fill(cross[0]),
    distributed:cross.slice(0,16)
  };
  const rows=[];
  for(const corrupt of [false,true]){
    const initial=train(w.pairs,corrupt);
    if(!corrupt)assert.deepEqual(initial.map(v=>v===0?0:v),base.state);
    function measure(state){
      const errors=probes.map(keys=>keys.length-exam(state,keys).correct);
      const bridge=exam(state,[best.edge]).answers[0]*truth(best.edge);
      return {errors,bridge};
    }
    const before=measure(initial);
    assert.deepEqual(before.errors,[corrupt?probes[0].length:0,0]);
    for(const [kind,extra] of Object.entries(extras)){
      for(const reverse of [false,true]){
        const epoch=w.pairs.concat(extra);
        if(reverse)epoch.reverse();
        // Rebuild every prefix from the same primed leaf after each exam.
        const lessons=w.pairs.slice(),history=[before];
        for(let i=1;i<=8;i++){
          lessons.push(...epoch);
          if([1,2,4,8].includes(i))history.push(measure(train(lessons,corrupt)));
        }
        rows.push({seed:w.seed,edge:best.edge,corrupt,kind,reverse,
          counts:probes.map(keys=>keys.length),history});
      }
    }
  }
  return rows;
}
