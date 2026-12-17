const {scalar,join}=require('./delivery.cjs');
const {shape,words,advance,score,xy,pair,near,around}=require('./regulation.cjs');

function screen() {
  const cases=words.map(w=>({w,s:shape(w)}));
  const results=[];
  for(let t=0;t<12;t++) {
    const row={t,sites:0,tests:0,protected:0,forceLoss:0,rescue:0,examples:[]};
    const cache=new Map();
    function trial(a,p,q=null) {
      const key=[a.w,p,q].join('/');
      if(!cache.has(key)) {
        const first=scalar(join(a.s,[p]));
        if(q!==null&&!first.delete(q)) first.add(q);
        const end=advance(first,95-t);
        cache.set(key,[score(end,a.w),end.size]);
      }
      return cache.get(key);
    }
    const sites=new Set();
    for(const a of cases) for(const b of cases) {
      if(a.w===b.w||shape(a.w).size!==shape(b.w).size) continue;
      for(let y=-7;y<24;y++) for(let x=-7;x<24;x++) {
        const q=xy(x,y);
        if(a.s.has(q)||b.s.has(q)) continue;
        const u=near(a.s,q),v=near(b.s,q);
        if(u.length!==3||v.length!==2||!v.every(k=>u.includes(k))) continue;
        for(const d of around) {
          const p=q+d;
          if(a.s.has(p)||b.s.has(p)||!near(a.s,p).length||!near(b.s,p).length) continue;
          row.tests++;
          sites.add(p);
          const A=trial(a,p),B=trial(b,p);
          if(A[0]!==2||B[0]===2) continue;
          row.protected++;
          const F=trial(a,p,q),R=trial(b,p,q);
          if(F[0]<2) row.forceLoss++;
          if(R[0]>B[0]) row.rescue++;
          if(F[0]<2&&R[0]>B[0]) row.examples.push({p:pair(p),q:pair(q),winner:a.w,
            loser:b.w,extra:pair(u.find(k=>!v.includes(k))),A,B,F,R});
        }
      }
    }
    row.sites=sites.size;
    results.push(row);
    for(const a of cases) a.s=scalar(a.s);
  }
  return results;
}
console.log(JSON.stringify(screen()));
