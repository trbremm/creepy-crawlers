// HighLife on the 80-square torus. All coordinates relative to parent slot 1.
const {scalar,ring,stamp,join,shelter}=require('./delivery.cjs');
const {difference}=require('./super.cjs');
const assert=require('node:assert/strict');
const xy=(x,y)=>(x+16)+80*(y+16);
const pair=p=>[p%80-16,Math.floor(p/80)-16];
const around=[-81,-80,-79,-1,1,79,80,81];
const near=(s,p)=>around.map(d=>p+d).filter(q=>s.has(q));
const words=[3,5,6,9,10,12,7,11,13,14];
const shape=w=>stamp(1,w);
function advance(s,n,tick=scalar) {
  while(n--) s=tick(s);
  return s;
}
function score(s,w) {
  return [0,2].filter(i=>!difference(shelter(s,i,0),stamp(i,w))).length;
}
function brood(w,injury,tick=scalar,flip=null) {
  const parent=join(shape(w),injury);
  const first=tick(parent);
  if(flip!==null && !first.delete(flip)) first.add(flip);
  return advance(first,95,tick);
}
function screen() {
  const results=[], matches=[];
  const occupied=shape(15);
  for(const w of words) assert.deepEqual(brood(w,[]),join(stamp(0,w),stamp(2,w)));
  for(let y=-1;y<=17;y++) for(let x=-1;x<=17;x++) {
    const p=xy(x,y);
    if(occupied.has(p)||!near(occupied,p).length) continue;
    const cases=words.map(w=>{
      const s=shape(w);
      const touch=near(s,p).length;
      s.add(p);
      const end=brood(w,[p]);
      return {w,s,touch,copies:score(end,w),alive:end.size};
    });
    results.push({p:pair(p),copies:cases.map(a=>a.copies)});
    for(const a of cases) for(const b of cases) {
      if(!a.touch||!b.touch||a.s.size!==b.s.size||a.copies!==2||b.copies>=a.copies) continue;
      for(const d of around) {
        const q=p+d;
        if(a.s.has(q)||b.s.has(q)) continue;
        const u=near(a.s,q),v=near(b.s,q);
        if(u.length!==4||v.length!==3||!v.every(k=>u.includes(k))) continue;
        const force=score(brood(a.w,[p],scalar,q),a.w);
        const block=score(brood(b.w,[p],scalar,q),b.w);
        matches.push({p:pair(p),q:pair(q),winner:a.w,loser:b.w,extra:pair(u.find(k=>!v.includes(k))),
          copies:[a.copies,b.copies],force,block});
      }
    }
  }
  return {words,sites:results.length,matched:matches.length,
    reciprocal:matches.filter(r=>r.force<2&&r.block>r.copies[1]),matches,results};
}
module.exports={xy,pair,around,near,shape,score,advance,brood,words};
if(require.main===module) console.log(JSON.stringify(screen()));
