'use strict';
// Clock and local context are fixed. Counts are the entire fitted state.
function sensor(counts=null) {
  let age=0, seen=false, previous=null, context=null;
  function tick(pulse,valid) {
    if (!valid) {
      // No completed gap across a blind tick is safe to learn.
      seen=false;
      previous=context=null;
      return;
    }
    age++;
    if (!pulse) return;
    if (seen) {
      if (counts && context!==null) {
        const bin = counts[context] ??= {};
        bin[age] = (bin[age] || 0)+1;
      }
      context = previous===null ? null : Math.sign(age-previous);
      previous=age;
    }
    seen=true;
    age=0;
  }
  return {tick,context:()=>context};
}

function train() {
  const counts={};
  return {tick:sensor(counts).tick,freeze:()=>JSON.parse(JSON.stringify(counts))};
}

function reader(counts,q=1,pooled=false) {
  if (!(q>0 && q<=1)) throw RangeError('invalid quantile');
  const input=sensor();
  function window() {
    const key=input.context();
    if (key===null || !counts[key]) return null;
    const bins = pooled ? Object.values(counts) : [counts[key]];
    const hist={};
    for (const bin of bins) for(const [gap,n] of Object.entries(bin))
      hist[gap]=(hist[gap]||0)+n;
    const values=Object.keys(hist).map(Number).sort((a,b)=>a-b);
    let rank=Math.ceil(q*Object.values(hist).reduce((a,b)=>a+b,0));
    for (const t of values) {
      rank-=hist[t];
      if (rank<=0) return [values[0],t];
    }
  }
  return {tick:input.tick,window};
}
module.exports={train,reader};
