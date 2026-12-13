/* node volumes/seam_clock.cjs */
const {N,size,initial,advance,ones,mask,signature,period}=require('./seam_particle.cjs');
const {at,step}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');

function pair(x,y,warm){
  let s={cells:new Uint8Array(size),phase:new Float64Array(size),tick:0};
  for(let d of [0,2])for(let i=0;i<2;i++)for(let j=0;j<2;j++)s.cells[at(x+d+i,y+d+j)]=1;
  for(let i=0;i<warm;i++)s=step(s);
  return s;
}
function run(s,n,rule='live',tie=0){
  const frames=[];
  for(let t=0;t<n;t++){
    const m=rule==='short'?ones:typeof rule==='string'?mask(s.phase,tie):rule;
    frames.push({...signature(s.cells,m),state:s,near:m});
    s=advance(s,m,rule!=='stop');
  }
  return frames;
}
function report(name,s){
  const rows=run(s,196), last=rows.slice(192);
  const p=period(rows.slice(-64));
  console.log(name,'joint period',p,'counts at 192..194',last.slice(0,3).map(r=>[r.state.cells.reduce((x,y)=>x+y),r.near.filter(v=>!v).length]));
  if(p===3){
    let delta=0,margin=1;
    assert.equal(last[0].c,last[3].c);
    assert.equal(last[0].m,last[3].m);
    for(let i=0;i<size;i++){
      delta=Math.max(delta,Math.abs(last[0].state.phase[i]-last[3].state.phase[i]));
      for(let j=0;j<3;j++)margin=Math.min(margin,Math.abs(Math.cos(last[j].state.phase[i])));
    }
    const bound=delta/(1-.92**3);
    console.log('phase bound',bound,'cosine margin',margin,'safe',bound<margin);
    for(const tie of [-1e-12,1e-12]){
      const other=run(s,196,'live',tie);
      console.log('tie',tie,'identical',other.every((r,i)=>r.c===rows[i].c&&r.m===rows[i].m));
    }
  }
  return last;
}
report('spontaneous 367',initial(367,0));
const a=report('isolated',pair(10,10,0));
for(const [x,y] of [[0,0],[11,12],[32,0]])report('remove at '+x+','+y,pair(x,y,4));
for(let t=0;t<3;t++){
  const r=a[t];
  console.log('phase',t,'# short active, X long active, o long empty');
  for(let y=9;y<15;y++){
    console.log(Array.from({length:6},(_,x)=>{
      const i=at(x+9,y);
      return r.near[i]?(r.state.cells[i]?'#':'.'):(r.state.cells[i]?'X':'o');
    }).join(''));
  }
}
for(const [name,rule] of [['live','live'],['short','short'],['stop','stop'],...a.slice(0,3).map((r,i)=>['freeze'+i,r.near])]){
  const b=run(a[0].state,96,rule);
  const tail=b.slice(-48);
  console.log(name,'first cell difference',b.findIndex((r,i)=>r.c!==a[i%3].c),
    'late cell period',period(tail.map(r=>({...r,m:''}))),
    'last population',b.at(-1).state.cells.reduce((x,y)=>x+y));
}
