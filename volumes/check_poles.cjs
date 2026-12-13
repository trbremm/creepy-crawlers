const P=require('../docs/volume/poles.js'), assert=require('node:assert/strict');
const [A,B,C]=P.sources;
function spread(points) {
  let x=0,y=0;
  for(const [a,b] of points){x+=a/points.length; y+=b/points.length;}
  let xx=0,yy=0,xy=0;
  for(const [a,b] of points){xx+=(a-x)**2;yy+=(b-y)**2;xy+=(a-x)*(b-y);}
  return {variance:(xx+yy)/points.length,minor:xx+yy<1e-20?null:
    Math.max(0,(1-Math.hypot(xx-yy,2*xy)/(xx+yy))/2)};
}
function trial(seed) {
  const g=P.graph(seed), pins=[A,B], initial=P.scatter(g,pins,seed+300);
  function run(graph,p,start=initial.map((v,i)=>p[i]||v)) {
    let v=start;
    for(let i=0;i<3000;i++) v=P.step(graph,v,p);
    return v;
  }
  const v=run(g,pins), free=spread(v.slice(2)), third=spread(run(g,[A,B,C]).slice(3));
  const other=[[.1,.2],[.8,.45]], same=run(g,[A,A]), positive=run(g,other);
  const reverse=run(g,[B,A]);
  const all=g.map((_,i)=>g.map((_,j)=>j).filter(j=>i!==j));
  const full=spread(run(all,pins).slice(2));
  const perm=g.map((_,i)=>(i*7+4)%g.length);
  const relabel=run(perm.map(i=>g[i].map(j=>perm.indexOf(j))),perm.map(i=>pins[i]),perm.map(i=>initial[i]));
  const rand=P.random(9000+seed), data=[];
  for(let i=2;i<g.length;i++){
    let hits=0;
    for(let k=0;k<3000;k++) if(P.walk(g,i,pins,rand).at(-1)===1) hits++;
    const p=P.fraction(v[i],pins);
    data.push({i,p,hits});
    assert(Math.abs(P.fraction(reverse[i],pins)+p-1)<1e-8);
    assert(Math.abs(P.fraction(positive[i],other)-p)<1e-8);
    assert(Math.hypot(...v[i].map((x,j)=>x-relabel[perm.indexOf(i)][j]))<1e-10);
  }
  const levels=new Set(data.map(r=>Math.round(100*r.p))).size;
  const maxError=Math.max(...data.map(r=>Math.abs(r.p-r.hits/3000)));
  const equal=spread(same.slice(2));
  console.error({seed,free,levels,maxError,third,equal,full,initial:spread(initial.slice(2))});
  assert(free.minor!==null && free.minor<1e-8 && levels>=5 && maxError<.05);
  assert(equal.variance<1e-16 && full.variance<1e-16 && third.minor>1e-5);
  return {seed,free,levels,maxError,third,equal,full,initial:spread(initial.slice(2)),data};
}
const results=[11,29,47].map(trial);
require('node:fs').writeFileSync(process.argv[2],JSON.stringify(results,null,2)+'\n',{flag:'wx'});
