// Follow-up search for a disturbance with one cleanly isolated effect.
// Both bodies must see the same three neighbours except for one body cell.
// The next board must match the clean one except for the suspect birth.
const {scalar,join}=require('./delivery.cjs');
const {shape,words,advance,score,xy,pair,near,around}=require('./regulation.cjs');
const {difference}=require('./super.cjs');
function *choose(xs,n) {
  if(!n) {yield []; return;}
  for(let i=0;i<=xs.length-n;i++)
    for(const tail of choose(xs.slice(i+1),n-1)) yield [xs[i],...tail];
}
function search(delay) {
  const cases=words.map(w=>({w,s:shape(w),mass:shape(w).size}));
  let gates=0,isolated=0;
  for(let t=0;t<12;t++) {
    for(const a of cases) {a.next=scalar(a.s);a.clean=advance(a.next,delay);}
    for(const a of cases) for(const b of cases) {
      if(a.w===b.w||a.mass!==b.mass) continue;
      for(let y=-7;y<24;y++) for(let x=-7;x<24;x++) {
        const q=xy(x,y);
        if(a.s.has(q)||b.s.has(q)) continue;
        const u=near(a.s,q),v=near(b.s,q);
        if(u.length!==v.length+1||v.length>1||!v.every(k=>u.includes(k))) continue;
        const free=around.map(d=>q+d).filter(k=>!u.includes(k));
        for(const ps of choose(free,3-v.length)) {
          gates++;
          const A=scalar(join(a.s,ps));
          if(difference(advance(A,delay),a.clean)) continue;
          const B=scalar(join(b.s,ps));
          const blocked=new Set(B);
          if(!blocked.delete(q)||difference(advance(blocked,delay),b.clean)) continue;
          if(!difference(advance(B,delay),b.clean)) continue;
          isolated++;
          const end=advance(B,95-t);
          if(score(end,b.w)!==0) continue;
          const F=advance(join(A,[q]),95-t);
          if(score(F,a.w)!==0) continue;
          return {t,gates,isolated,winner:a.w,loser:b.w,q:[x,y],ps:ps.map(pair),
            extra:pair(u.find(k=>!v.includes(k))),failedCells:end.size,forcedCells:F.size};
        }
      }
    }
    for(const a of cases) a.s=a.next;
  }
  return {gates,isolated};
}
console.log(JSON.stringify(search(Number(process.argv[2]||0))));
