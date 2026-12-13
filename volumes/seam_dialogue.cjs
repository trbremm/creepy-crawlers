/* node volumes/seam_dialogue.cjs */
const {N,size,mask,advance}=require('./seam_particle.cjs');
const {at}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');
const X=24,Y=46;
const tip=x=>at(x+1,Y+1);
const taps=x=>[tip(x),at(x+2,Y+2)];
function alone(){
  let s={cells:new Uint8Array(size),phase:new Float64Array(size)};
  for(let d of [0,2])for(let i=0;i<2;i++)for(let j=0;j<2;j++)s.cells[at(X+d+i,Y+d+j)]=1;
  const r=[];
  for(let t=0;t<292;t++){
    if(t>=192)r.push(s);
    s=advance(s,mask(s.phase));
  }
  return r;
}
const solo=alone();
function join(a,b,g){
  const u=solo[a],v=solo[b];
  const src=i=>at(i%N-g-4,i/N|0);
  return {cells:u.cells.map((c,i)=>c|v.cells[src(i)]),phase:u.phase.map((h,i)=>h+v.phase[src(i)])};
}
function box(x){
  return Array.from({length:16},(_,i)=>at(x+i%4,Y+(i>>2)));
}
function word(c,x){return box(x).map(i=>c[i]).join('')}
function beat(s,x){return taps(x).map(i=>s.cells[i]).join('')}
function check(g,a,b){
  const B=X+4+g;
  let s=join(a,b,g),alignment=true,cellChanges=0,maskChanges=0,peak=0;
  const sites=[...box(X),...box(B)];
  for(let t=0;t<=96;t++){
    const m=mask(s.phase);
    assert.equal(s.cells.reduce((x,y)=>x+y),sites.reduce((n,i)=>n+s.cells[i],0));
    if(t>=67 && word(s.cells,X)!==word(s.cells,B))alignment=false;
    for(const [x,p] of [[X,a],[B,b]])for(const i of box(x)){
      const j=i-x+X,r=solo[p+t];
      cellChanges+=s.cells[i]!==r.cells[j];
      maskChanges+=m[i]!==+(Math.cos(r.phase[j])>=0);
      peak=Math.max(peak,s.phase[i]-r.phase[j]);
    }
    s=advance(s,m);
  }
  return {cellChanges,maskChanges,peak,alignment};
}
function perturb(g,b){
  const B=X+4+g;
  let u=join(1,b,g),v={cells:u.cells.slice(),phase:u.phase.slice()};
  for(const i of taps(X))v.cells[i]=0;
  const path=[];
  for(let t=0;t<=96;t++){
    const i=tip(B);
    path.push({t,a:beat(u,X),alt:beat(v,X),b:beat(u,B),other:beat(v,B),
      delta:v.phase[i]-u.phase[i],f:u.phase[i],f2:v.phase[i],
      mask:box(B).some(j=>(Math.cos(u.phase[j])>=0)!==(Math.cos(v.phase[j])>=0)),
      changed:word(u.cells,B)!==word(v.cells,B)});
    u=advance(u,mask(u.phase)); v=advance(v,mask(v.phase));
  }
  return path;
}
function audit(){
  for(const g of [3,4,6,9]){
    const rows=[];
    for(let a=0;a<3;a++)for(let b=0;b<3;b++)rows.push({...check(g,a,b),a,b});
    const sum=k=>rows.reduce((n,r)=>n+r[k],0);
    console.log('gap',g,'cell diffs',sum('cellChanges'),'mask diffs',sum('maskChanges'),
      'late aligned from unequal',rows.filter(r=>r.a!==r.b&&r.alignment).length,'/ 6',
      'peak added field',Math.max(...rows.map(r=>r.peak)));
    for(let b=0;b<3;b++){
      const path=perturb(g,b),first=k=>path.find(r=>r[k])?.t??'-';
      console.log('B',b,'first tip / mask / cells',first('delta'),first('mask'),first('changed'),
        'peak delta',Math.max(...path.map(r=>Math.abs(r.delta))),
        'last 3 deltas',path.slice(-3).map(r=>r.delta.toExponential(3)).join(' '));
      if(g===3&&b===0) console.log('sender pulses',path.slice(0,20).map(r=>r.a[0]).join(''),path.slice(0,20).map(r=>r.alt[0]).join(''));
    }
  }
}
if(require.main===module)audit();
module.exports={solo,join,X,Y,box,taps,tip,word,beat,perturb};
