import {sketch} from '../volumes/sketch.mjs';
import {develop} from '../volumes/escher.mjs';
import {mark,camera} from './sketch.mjs';

// Bounded wave camera. Four exposures of how much ink a pulse can
// reach from each point. No object labels or final connectivity test.
export function waves(paper,late=false){
  const ids=[],bins=Array(25).fill(0);
  paper.forEach((v,i)=>{if(v)ids.push(i);});
  const links=ids.map(i=>ids.filter(j=>i!==j&&Math.abs(i%24-j%24)<=1&&
    Math.abs(Math.floor(i/24)-Math.floor(j/24))<=1));
  const edges=[];
  ids.forEach((i,j)=>edges[i]=links[j]);
  const seen=new Uint16Array(432);
  for(const start of ids){
    const tag=start+1,queue=[start];
    seen[start]=tag;
    let head=0;
    for(let tick=1;tick<=32;tick++){
      const end=queue.length;
      while(head<end)for(const j of edges[queue[head++]]){
        if(seen[j]!==tag){seen[j]=tag;queue.push(j);}
      }
      if(tick%8===0){
        const mass=queue.length/ids.length;
        const bin=late&&mass<.95?Math.min(3,Math.floor(5*mass)):Math.min(4,Math.floor(5*mass));
        bins[tick/8*5-5+bin]++;
      }
    }
  }
  return bins.map(x=>x/(ids.length||1));
}

// An optical instrument. No class labels reach the eye.
export function detail(paper,wide=false){
  if(["waves","late","piece"].includes(wide))return waves(paper,wide!=="waves");
  const bins=Array(25).fill(0);
  let total=0;
  for(let i=0;i<432;i++)if(paper[i]){
    let degree=0,straight=0;
    for(const d of [1,23,24,25]){
      const on=j=>paper[j]>0&&Math.abs(i%24-j%24)<=1;
      const a=on(i-d),b=on(i+d);
      degree+=Number(a)+Number(b);
      if(a&&b)straight++;
    }
    bins[degree]++;
    bins[9+straight]++;
    total++;
  }
  const out=bins.map(x=>x/(total||1));
  if(wide)for(let i=0;i<9;i++)out[i+14]=Math.min(1,bins[i]/8);
  return out;
}

export function scatter(paper,s){
  const bins=Array.from({length:25},()=>[]),out=paper.slice();
  paper.forEach((v,i)=>bins[Math.floor(i%24*5/24)+5*Math.floor(Math.floor(i/24)*5/18)].push(i));
  for(const row of bins)for(let i=row.length-1;i>0;i--){
    s=(1664525*s+1013904223)>>>0;
    const a=row[i],b=row[s%(i+1)];
    [out[a],out[b]]=[out[b],out[a]];
  }
  return out;
}

function frame(moves,skip=-1){
  const p=Array(432).fill(0);
  moves.forEach((m,j)=>{if(j!==skip)mark(p,24,m);});
  return p;
}

function teach(pen,goal,readers,fine,cap,wide){
  const trials=[];
  for(let k=0;k<cap;k++){
    const moves=[],paper=frame(moves),rows=[];
    for(let n=0;n<=32;n++){
      const accepts=p=>readers.every(r=>r.look(camera(p)).action===1);
      let ok=accepts(paper);
      for(let j=0;ok&&j<n;j++)ok=accepts(frame(moves,j));
      const local=fine.every(r=>r.look(detail(paper,wide)).action===1);
      rows.push([ok,local]);
      pen.reinforce(n,Number(ok&&local)-.015*n,k);
      const m=pen.move(goal,paper,{},k);
      if(!m)break;
      mark(paper,24,m);
      moves.push(m);
    }
    trials.push({moves,rows});
  }
  return trials;
}

export function run({board,goal,eyes,fine,saved,practice=false,probes=[],lesson,wide=false,repeat=false,read}){
  if(lesson){
    const eye=develop(board);
    for(let epoch=0;epoch<30;epoch++)lesson.forEach((p,j)=>{
      eye.practice(detail(p,wide),1);
      eye.practice(detail(scatter(p,board.gene.seed+31*epoch+j),wide),0);
      if(["waves","late","piece"].includes(wide)){
        const q=Array(432).fill(0),idx=p.findIndex(Boolean);
        const mid=Math.floor((idx%24+p.findLastIndex(Boolean)%24)/2);
        p.forEach((v,i)=>{if(v)q[i+(i%24>mid?1:-1)]=v;});
        eye.practice(detail(q,wide),0);
        if(wide==="piece"){
          const small=p.slice();
          for(let x=2;x<7;x++){
            small[idx+x-48]=small[idx+x];small[idx+x]=0;
          }
          eye.practice(detail(p,wide),1);
          eye.practice(detail(repeat?q:small,wide),0);
        }
      }else if(wide){
        const q=p.slice(),idx=p.findIndex(Boolean);
        q[idx-24]=q[idx+2];q[idx+2]=0;
        eye.practice(detail(q,wide),0);
      }
    });
    return eye.save();
  }
  const load=({organ,state})=>develop(organ,state);
  const readers=eyes.map(load),local=fine.map(load);
  if(read)return read.map(p=>local.map(r=>r.look(detail(p,wide)).action));
  const pen=sketch(board,saved);
  if(practice){
    for(let i=0;i<128;i++){
      const arm=pen.babble(),pad=Array(81).fill(0);
      mark(pad,9,{i:40,...arm});
      pen.observe(arm.a,pad);
    }
    const trials=teach(pen,goal,readers,local,board.gene.gains.length,wide);
    // Unvisited duration contacts cannot bid for the exam.
    trials.forEach(({rows},k)=>{
      for(let i=rows.length;i<=board.gene.horizon;i++)pen.reinforce(i,-1,k);
    });
    return {trials,state:pen.save()};
  }
  const {limit,k}=pen.intention(),moves=[],paper=frame(moves);
  while(moves.length<limit){
    const m=pen.move(goal,paper,{},k);
    if(!m)break;
    mark(paper,24,m);
    moves.push(m);
  }
  function report(p){
    const coarse=readers.map(r=>r.look(camera(p)).action);
    const close=local.map(r=>r.look(detail(p,wide)).action);
    const cut=local.map(r=>r.look(detail(p,wide),{split:true}).action);
    return {coarse,close,cut};
  }
  return {limit,k,moves,paper,live:report(paper),drops:moves.map((_,j)=>report(frame(moves,j))),
          shuffles:Array.from({length:16},(_,j)=>report(scatter(paper,j+19))),
          probes:probes.map(report)};
}
