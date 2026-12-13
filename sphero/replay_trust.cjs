'use strict';
// Pass a local motion-bench export. Prints scalar summaries only.
const V=require('../docs/frankenbolt/vibration'),L=require('../docs/frankenbolt/trust');
const rows=require('node:fs').readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/).slice(1).map(l=>{
  const [t,x,y,z]=l.split(',').map(Number);return {t,x,y,z};
});
const x=V.centre(rows),quiet=x.slice(0,rows.findIndex(r=>r.t>=1));
const w=V.fit([x.slice(0,rows.findIndex(r=>r.t>=5))]);
const i=rows.reduce((k,r,j)=>r.t>=6&&(k<0||V.energy(x[j])>V.energy(x[k]))?j:k,-1);
if(i<0)throw Error('Missing test interval');
for(const [m,opt] of Object.entries({trusted:{},uniform:{uniform:true},straight:{feedback:0},ar4:null})){
  const {pred,events,rings}=opt?L.run(x,quiet,opt):{pred:x.map((_,j)=>V.predict(x,j,w))};
  const power=j=>V.energy(V.sub(x[j],pred[j]));
  const reduction=(lo,hi)=>{
    let a=0,b=0;
    rows.forEach((r,j)=>{
      const lag=(r.t-rows[i].t)*1000;
      if(lo===null?r.t>=6:lag>lo&&lag<=hi){a+=V.energy(x[j]);b+=power(j);}
    });
    return 100*(1-b/a);
  };
  console.log(m,{peak:Math.sqrt(power(i)/V.energy(x[i])),test:reduction(null),early:reduction(0,40),
    tail:reduction(0,600),late:reduction(120,600),rings,events:events?.map(e=>[e.start,e.grew,e.after])});
}
