import {gaze} from '../volumes/gaze.mjs';
import {school} from '../volumes/ink_eye.mjs';
import {mark} from './sketch.mjs';

const sites=m=>Array.from({length:5},(_,i)=>m.i+i*(m.dx+24*m.dy));
const patch=(p,m)=>sites(m).map(i=>p[i]);
// Coarse optics: two ends and an optional central receptor.
function sample(p,centre){
  return [1,p[0]/.8,p[4]/.8,centre?p[2]/.8:0];
}

export function run({board,hand,saved,focus,weights,goal,deck,centre,cases,lens,interrupt}){
  if(lens)return school(board.body.fovea,lens);
  const a=gaze(board,hand,saved,focus,weights);
  if(interrupt)return during(a,goal,interrupt,centre);
  if(deck){
    for(const [strip,missing] of deck)a.practice(sample(strip,centre),missing);
    return a.save();
  }
  // Draw from blank once, then fork the environment at drying time.
  const moves=[],reference=Array(432).fill(0);
  for(let m;(m=a.draw(goal));){
    moves.push(m);
    mark(reference,24,m);
  }
  const trials=cases.map(scene=>{
    const {dry,alarm,mode,budget,mask}=scene;
    let left=budget-moves.length;
    if(left<0)throw Error("budget below initial drawing");
    const paper=Array(432).fill(0),events=[];
    moves.forEach((m,j)=>{if(j!==dry)mark(paper,24,m);});
    const initial=paper.slice();
    const shade=new Set();
    for(const j of [alarm,...(mask==="pair"?[dry]:[])]){
      if(j>=0)sites(moves[j]).forEach((i,k)=>{
        if(mask==="pair"||k===0||k===4)shade.add(i);
      });
    }
    // Occlusion is in page coordinates. No alert or fault index is sent.
    const view=m=>sample(sites(m).map(i=>shade.has(i)?0:paper[i]),centre);
    a.begin();
    while(left>0){
      const request=a.choose(view,mode);
      if(!request)break;
      const {index,m,bids}=request;
      const actual=mode==="swap"?(index===dry?alarm:index===alarm?dry:index):index;
      const strip=patch(paper,moves[actual]);
      const action=a.inspect(strip,mode);
      events.push({kind:"look",index,actual,strip,bids,action,left:--left});
      if(action===6)break;
      if(action===4&&left){
        mark(paper,24,m);
        events.push({kind:"retry",index,left:--left});
      }
    }
    const error=reference.reduce((s,v,j)=>s+Math.abs(v-paper[j]),0);
    return {scene,initial,events,paper,left,error};
  });
  return {moves,reference,trials};
}

// No drying notification. The same choice runs after each motor action.
function during(a,goal,scene,centre){
  const {dry,alarm,when,mode,mask}=scene;
  const moves=[],paper=Array(432).fill(0),events=[];
  let left=scene.budget;
  if(mode==="fixed"||mode==="nib")throw Error("static control only");
  const shade=new Set();
  const record=(kind,index)=>events.push({kind,index,left,paper:paper.slice()});
  a.begin();
  while(left>0){
    const request=a.choose(m=>sample(sites(m).map(i=>shade.has(i)?0:paper[i]),centre),mode);
    if(request){
      const {index,m}=request;
      const j=mode==="swap"?(index===dry?alarm:index===alarm?dry:index):index;
      const act=a.inspect(patch(paper,moves[j]),mode);
      left--;record("look",index);
      if(act===6)break;
      if(act===4&&left){
        mark(paper,24,m);
        left--;record("retry",index);
      }
      continue;
    }
    const m=a.draw(goal);
    if(!m)break;
    moves.push(m);
    mark(paper,24,m);
    left--;record("ink",moves.length-1);
    if(moves.length===when&&dry>=0){
      paper.fill(0);
      moves.forEach((v,i)=>{if(i!==dry)mark(paper,24,v);});
      for(const i of mask==="pair"?[alarm,dry]:[alarm]){
        sites(moves[i]).forEach((v,k)=>{if(mask==="pair"||k===0||k===4)shade.add(v);});
      }
      record("fade",dry);
    }
  }
  return {scene,moves,events,left,paper};
}
