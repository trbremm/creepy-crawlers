'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const d=require('./results/slot_rank.json').exam;
const src=fs.readFileSync(require.resolve('./approach_cap.cjs'),'utf8').split('const rows=[];')[0];
const play=new Function('require',src+'\nreturn play;')(require);
for(const floor of ['nominal','slick'])for(const seed of [1,3]){
 const z=d.filter(x=>x.obs&&x.seed===seed&&x.floor===floor&&x.policy==='base');
 console.log(floor,seed,z.length);
 for(const k of ['constant','motion','avg','change','both']){
   let err=0,dx=0;
   for(const x of z){
     const y=d.find(p=>p.world===x.world&&p.policy==='cap');
     const delta=m=>[0,1].map(i=>y.pred[k][i][m]-y.arms[i][m]-(x.pred[k][i][m]-x.arms[i][m]));
     const a=delta('v'),b=delta('x');
     err+=(Math.abs(a[0])+Math.abs(a[1]))/2;
     dx+=Math.abs(b[0]-b[1]);
   }
   console.log(k,(err/z.length).toFixed(2),(dx/z.length).toFixed(2));
 }
}
const rows=[];
for(const x of d){
 const opts={seed:x.seed,floor:x.floor,angle:[.367,-.527,.681,Math.PI-.409,Math.PI+.592,Math.PI-.764][(x.world-520100)%6],world:x.world,mode:'hungry',taps:[],length:244};
 const r=play(opts,{gap:x.gap,phase:x.phase,kind:'true'},x.policy);
 assert.equal(!!r.plan,!!x.obs);
 if(!x.obs)assert.equal(1000*r.final,x.base);
 rows.push({opts,k:x.policy,prior:1000*r.final,early:x.base});
}
for(const k of ['base','cap']){
 const r=rows.filter(x=>x.k===k);
 console.log(k,'prior',r.filter(x=>x.prior<0).length,'wins',r.filter(x=>x.early<0&&x.prior>=0).length,'losses',r.filter(x=>x.prior<0&&x.early>=0).length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(rows),{flag:'wx'});
