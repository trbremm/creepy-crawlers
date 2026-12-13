/* node volumes/seam_symmetry.cjs */
const {oscillator,translate,A,B,tips}=require('./seam_listen.cjs');
const {at}=require('../docs/volume/fringe-life.js');
const {X,Y,taps}=require('./seam_dialogue.cjs');
const {advance,mask,size}=require('./seam_particle.cjs');
const assert=require('node:assert/strict');
const empty=Array.from({length:size},(_,i)=>i).filter(i=>!A.includes(i)&&!B.includes(i));
const pop=(c,region)=>region.reduce((n,i)=>n+c[i],0);
const probes=(x,y)=>[at(X+4+x,Y-4+y),at(X+7-x,Y-1-y)];
for(const pair of [probes(0,3),probes(0,0)]){
  const delta=s=>s.phase[pair[0]]-s.phase[pair[1]];
  console.log('sites',pair,'self',oscillator.map(s=>delta(translate(s))),'remote',oscillator.map(delta));
}
function arrow([old,prev,now]){
  const x=now-(old+prev)/2, y=Math.sqrt(3)*(prev-old)/2;
  return {angle:Math.atan2(y,x)*180/Math.PI, length:Math.hypot(x,y)};
}
function play(message,pair,gain=1,noise=0,rotation=null){
  const u=oscillator[0],v=translate(u);
  let s={cells:u.cells.map((c,i)=>c|v.cells[i]),phase:u.phase.map((h,i)=>h+v.phase[i])};
  let history=[],r=71;
  function sample(i){
    r=(Math.imul(1664525,r)+1013904223)>>>0;
    return s.phase[i]+noise*(2*r/2**32-1);
  }
  const frames=['688','886','868'];
  let sent='',heard='',last=0;
  for(const digit of '0'+message){
    const target=+digit,delta=(target-last+3)%3;
    const kick=delta?((delta===1?0:1)-last+3)%3:-1;
    let a='',b='';
    for(let t=0;t<360;t++){
      if(t===kick)for(const i of taps(X))s.cells[i]^=1;
      assert(!empty.some(i=>s.cells[i]));
      const m=mask(s.phase);
      const contrast=Math.abs(gain*(sample(pair[0])-sample(pair[1])));
      history.push(contrast);
      if(history.length>3)history.shift();
      if(history.length===3){
        let block=contrast>Math.min(...history)+1e-12;
        if(rotation!==null){
          const z=arrow(history);
          const degrees=((z.angle-rotation)%360+360)%360;
          block=z.length>1e-12 && (degrees<120 || degrees>240);
          if(!rotation && z.length>1e-10)
            assert.equal(block,contrast>Math.min(...history));
        }
        if(block)for(const i of tips)m[i]=0;
      }
      if(t>=357){a+=pop(s.cells,A);b+=pop(s.cells,B)}
      s=advance(s,m);
    }
    const decode=w=>frames.includes(w)?String(frames.indexOf(w)):'?';
    sent+=decode(a); heard+=decode(b);
    last=target;
  }
  console.log(pair.join('/'),gain,noise,rotation??'rank','target',message,'A',sent.slice(1),'B',heard.slice(1));
}
const facing=probes(0,3);
if(process.argv.includes('--plane')){
  const trace=oscillator.map(s=>Math.abs(s.phase[facing[0]]-s.phase[facing[1]]));
  for(let i=0;i<3;i++)console.log('phase',i,arrow([trace[(i+1)%3],trace[(i+2)%3],trace[i]]));
  for(const angle of [0,120,-120])play('201102210',facing,1,0,angle);
  play('201102210',probes(0,0),1,0,0);
}else{
play('010211220',facing);
play('010211220',probes(0,0));
play('221001120',facing);
play('221001120',facing.slice().reverse(),.01);
play('221001120',facing,100,1e-6);
play('221001120',facing,1,1e-4);
}
