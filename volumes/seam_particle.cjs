/* node volumes/seam_particle.cjs [seed]. Bit zero is the top left. */
const {N,size,at,step,decide}=require('../docs/volume/fringe-life.js');
const {update}=require('./fringe_horizon.cjs');
const assert=require('node:assert/strict');
const X=11,Y=12;
const zeros=new Uint8Array(size),ones=zeros.map(()=>1);
function initial(seed,warm=4){
  let s={cells:zeros.slice(),phase:new Float64Array(size),tick:0};
  for(let j=0;j<9;j++) s.cells[at(X-1+j%3,Y-1+Math.floor(j/3))]=(seed>>j)&1;
  for(let t=0;t<warm;t++) s=step(s);
  return s;
}
function mask(h,tie=0){
  const m=new Uint8Array(size);
  for(let i=0;i<size;i++) m[i]=Math.cos(h[i])>=tie;
  return m;
}
function advance(s,near,write=true){
  const cells=decide(s.cells,near,zeros);
  const phase=update(s.phase,.92,write?cells.map((v,i)=>+(v!==s.cells[i])):zeros);
  return {cells,phase};
}
function signature(c,m){
  const live=[],far=[];
  let local=true;
  for(let i=0;i<size;i++){
    if(c[i]) live.push(i);
    if(!m[i]) far.push(i);
    if((c[i]||!m[i])&&(Math.abs(i%N-X)>10||Math.abs((i/N|0)-Y)>10))local=false;
  }
  return {local,c:live.join(','),m:far.join(',')};
}
function period(rows){
  for(let p=1;p<=16;p++)if(rows.slice(p).every((r,i)=>r.c===rows[i].c&&r.m===rows[i].m)) return p;
  return 0;
}
function screen(seed,warm=4){
  let s=initial(seed,warm),rows=[];
  for(let t=0;t<=192;t++){
    if(!s.cells.includes(1))return 'extinct';
    const m=mask(s.phase);
    if(t>128) rows.push(signature(s.cells,m));
    const q=advance(s,m);
    if(!m.includes(0)&&s.cells.every((v,i)=>v===q.cells[i])&&s.phase.every(v=>v<Math.PI/2))return 'static';
    s=q;
  }
  if(!rows.every(r=>r.local))return 'outside';
  if(rows.every(r=>r.c===rows[0].c))return 'still';
  if(!rows.some(r=>r.m))return 'no seam';
  return period(rows)||'unresolved';
}
function search(warm){
  console.log('warmup',warm);
  const groups={};
  for(let seed=1;seed<512;seed++){
    const result=screen(seed,warm);
    (groups[result]??=[]).push(seed);
  }
  for(const [k,v] of Object.entries(groups))console.log(k,v.length,v.slice(0,12).join(','));
  console.log('candidates',Object.entries(groups).filter(([k])=>+k).flatMap(([,v])=>v).join(','));
}
function replay(seed){
  const start=initial(seed);
  console.log('seed',seed,'after four steps');
  for(let y=Y-3;y<=Y+3;y++)console.log(Array.from({length:7},(_,i)=>start.cells[at(X+i-3,y)]?'#':'.').join(''));
  console.log('arm step live long-diagonals changed-cells static-from-if-certified');
  for(const mode of ['live','noWrite128','noRead128','freeze128','eraseAt0','noRead0','keep','tiesLong','tiesShort']){
    let s=start,fixed,stable=null,lastChange=0,firstMismatch=null;
    if(mode==='eraseAt0')s={...s,phase:new Float64Array(size)};
    for(let t=0;t<=384;t++){
      let m=mask(s.phase,mode==='tiesLong'?1e-12:mode==='tiesShort'?-1e-12:0);
      if(t===128)fixed=m;
      if(mode==='noRead0'||(t>=128&&mode==='noRead128'))m=ones;
      if(t>=128&&mode==='freeze128')m=fixed;
      if(mode==='keep')m=require('../docs/volume/fringe-life.js').field(s.phase).near;
      const q=mode==='keep'?step(s):advance(s,m,mode!=='noWrite128'||t<128);
      const changes=s.cells.reduce((n,x,i)=>n+(x!==q.cells[i]),0);
      if(changes)lastChange=t+1;
      if(stable===null && !changes && mode!=='keep' && !m.includes(0)
         && (mode==='noRead0'||(mode==='noRead128'&&t>=128)||s.phase.every(v=>v<Math.PI/2-1e-10)))stable=t;
      if(t===128||t===192||t===256||t===352||t===384)
        console.log(mode,t,s.cells.reduce((a,b)=>a+b),m.filter(x=>!x).length,changes,stable);
      if(mode==='live')baseline[t]=s.cells;
      else if(firstMismatch===null && s.cells.some((v,i)=>v!==baseline[t][i]))firstMismatch=t;
      s=q;
    }
    console.log(mode,'first different cells',firstMismatch,'last change through 385',lastChange);
  }
}
const baseline=[];
if(require.main===module){
  if(process.argv[2])replay(+process.argv[2]);
  else {search(4);search(0);}
}
module.exports={N,size,X,Y,zeros,ones,initial,advance,signature,mask,period,screen};
