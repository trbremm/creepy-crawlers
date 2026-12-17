// Follow-up. Intervene only at t=97. Later clearings always use 17.
const assert=require('node:assert/strict');
const {ring,scalar,stamp,join,shelter}=require('./delivery.cjs');
const {difference}=require('./super.cjs');
function run(tick,x,y) {
  function advance(s,n) {
    for(let i=0;i<n;i++) s=tick(s);
    return s;
  }
  const both=advance(join(stamp(4,x),stamp(2,y)),97);
  const rows=[];
  for(const first of [0,1]) {
    const w=first?y:x;
    const solo=advance(stamp(first?2:4,w),97);
    const ideal=tick(stamp(first,w));
    const goal=stamp(1-first,w);
    function finish(s) {
      for(let i=1;i<=3;i++)
        s=shelter(advance(s,i===1?95:96),first^(i%2),0);
      return !difference(s,goal);
    }
    for(const margin of [0,1,2]) {
      const kept=shelter(both,first,margin);
      const alone=shelter(solo,first,margin);
      const missing=[...ideal].filter(p=>!kept.has(p)).length;
      const extra=[...kept].filter(p=>!ideal.has(p)).length;
      rows.push({first,width:17+2*margin,missing,extra,other:difference(kept,alone),
                 exact:finish(kept),solo:finish(alone)});
    }
  }
  return rows;
}
if(process.argv[2]==='live') {
  const result=run(ring.tick,13,11);
  assert.deepEqual(result,run(scalar,13,11));
  console.log(JSON.stringify(result,null,2));
} else {
  const weight=w=>w.toString(2).split('1').length-1;
  const totals={};
  for(let x=1;x<16;x++) for(let y=1;y<16;y++) if(x!==y && weight(x)===weight(y))
    for(const r of run(scalar,x,y)) {
      const t=totals[r.width]??={cases:0,exact:0,solo:0,missing:0,extra:0,
                                affectedByOther:0,failedWithOther:0};
      t.cases++;
      t.exact+=+r.exact;
      t.solo+=+r.solo;
      t.missing+=+(r.missing>0);
      t.extra+=+(r.extra>0);
      t.affectedByOther+=+(r.other>0);
      t.failedWithOther+=+(r.other>0&&!r.exact);
    }
  console.log(JSON.stringify(totals,null,2));
}
