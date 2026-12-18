// An incoming glider occupying the read window need not have interacted yet.
const {xy,difference}=require('./super.cjs');
const {trial,launch}=require('./arrival.cjs');
const {join,near,initial,step,run,read,coords}=require('./uncut.cjs');
function screen() {
  const totals={},cases=[],births=[];
  const base=[false,true].map(v=>run(initial(v),96));
  for(let m=0;m<2;m++) for(let phase=0;phase<4;phase++)
    for(let x=-7;x<=1;x++) for(let y=-15;y<=-7;y++) {
      const args=[m,phase,x,y];
      const g=run(launch(...args),96);
      const boards=base.map((s,i)=>run(join(initial(i),launch(...args)),96));
      if(boards.some((s,i)=>difference(s,join(base[i],g)))) continue;
      const end=boards.map(s=>run(s,96));
      const key=(read(end[0],-32)===5?'A':'-')+(read(end[1],-32)===7?'V':'-');
      totals[key]=(totals[key]||0)+1;
      if(key!=='-V') continue;
      const contacts=[false,true].map(v=>trial(args,v).contact);
      cases.push({args,contacts});
      if(contacts.some(t=>!t||t<=96)) continue;
      let [a,b]=boards;
      for(let t=97;t<=120;t++) {
        const A=step(a),B=step(b);
        for(const p of A) {
          if(B.has(p)||a.has(p)||b.has(p)) continue;
          const u=near(a,p),v=near(b,p);
          if(u.length!==3||v.length!==4||!u.every(z=>v.includes(z))) continue;
          const forced=read(run(join(B,[p]),192-t),-32);
          const cut=new Set(A); cut.delete(p);
          const blocked=read(run(cut,192-t),-32);
          births.push({args,t,p:coords(p),forced,blocked});
        }
        a=A;b=B;
      }
    }
  return {totals,cases,births};
}
console.log(JSON.stringify(screen()));
