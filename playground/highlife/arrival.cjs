// The only inputs are tick-zero cells. No pulse is ever added during a run.
const assert=require('node:assert/strict');
const {xy,difference}=require('./super.cjs');
const {coords,join,shift,initial,gate,read,step,run,live,near}=require('./uncut.cjs');
function launch(mirror,phase,x,y) {
  const pattern=[[1,0],[2,1],[0,2],[1,2],[2,2]];
  const g=new Set(pattern.map(([a,b])=>mirror?xy(-b,a):xy(-a,b)));
  assert(!difference(run(g,4),shift(g,-1,1)));
  // Place by the centre of its bounding box at 100 in empty space.
  const s=run(g,phase), points=[...s].map(coords);
  return shift(s,25+x-1-Math.min(...points.map(p=>p[0])),
    -25+y-1-Math.min(...points.map(p=>p[1])));
}
function trial(args,v,tick=step,flip=null,limit=192) {
  let g=launch(...args),base=initial(v),cells=join(base,g);
  const a={contact:null,gate:null,frames:[]};
  for(let t=1;t<=limit;t++) {
    cells=tick(cells);
    if(!a.contact) {
      base=step(base);g=step(g);
      if(difference(cells,join(base,g))) a.contact=t;
    }
    if(t===100) a.gate={empty:!cells.has(gate),near:near(cells,gate).map(coords)};
    if(t===101) a.gate.next=cells.has(gate);
    if(flip&&t===flip.t&&!cells.delete(flip.p)) cells.add(flip.p);
    if(t%96===0) a.frames.push([t,cells.size,read(cells,-t/6)]);
  }
  return a;
}
function screen() {
  const totals={},gates=[],samples={};
  for(let m=0;m<2;m++) for(let phase=0;phase<4;phase++)
    for(let x=-7;x<=1;x++) for(let y=-15;y<=-7;y++) {
      const args=[m,phase,x,y];
      const a=trial(args,false),b=trial(args,true);
      const key=!a.contact||!b.contact?'miss':a.frames[0][2]!==5||b.frames[0][2]!==7?'early':
        (a.frames[1][2]===5?'A':'-')+(b.frames[1][2]===7?'V':'-');
      totals[key]=(totals[key]||0)+1;
      samples[key]??={args,a,b};
      const l=a.gate,r=b.gate;
      if(l.empty&&r.empty&&l.near.length===3&&r.near.length===4&&
          l.near.every(([i,j])=>r.near.some(([x,y])=>x===i&&y===j))) {
        const f={t:101,p:gate};
        gates.push({args,key,a:trial(args,false,step,f).frames[1][2],
          b:trial(args,true,step,f).frames[1][2]});
      }
    }
  return {totals,gates,samples};
}
module.exports={launch,trial};
if(require.main===module) console.log(JSON.stringify(screen()));
