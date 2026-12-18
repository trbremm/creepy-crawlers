// Two live eyes, one live pen. No labels or branch-specific decoder in an exam.
import {develop} from '../volumes/escher.mjs';

// Each effector has a dedicated contact. No pulse on a severed cable.
function wire(left,right,sample=null) {
  const x=Array(25).fill(0);
  if(left!==null && left<6)x[left]=1;
  if(right!==null && right<6)x[right+6]=1;
  if(sample!==null)x[12]=sample;
  if(sample!==null)x[13]=1;
  return x;
}

export function run({board,practice,saved,scenes,controls}) {
  if(practice){
    const pupil=develop(board,saved);
    const actions=practice.map(([sensor,target])=>pupil.practice(
      sensor.length===25?sensor:wire(...sensor),target,false));
    return {state:pupil.save(),actions};
  }
  const left=develop(board,saved.eye),right=develop(board,saved.eye);
  const blind=develop(board,saved.blind),reader=develop(board,saved.reader);
  const packets=scenes.map(({a,b})=>[left.look(a).action,right.look(b).action]);
  const records={};
  for(const mode of controls){
    records[mode]=packets.map(([l,r],i)=>{
      if(mode==='ideal')[l,r]=scenes[i].ideal;
      if(mode==='leftCut')l=null;
      if(mode==='rightCut')r=null;
      if(mode==='stale')r=packets[(i+packets.length-1)%packets.length][1];
      if(mode==='swap')[l,r]=[r,l];
      if(mode==='wrongAddress' && r>0)r=r%5+1;
      const pen=mode==='blind'?blind:reader;
      const cut={split:mode==='split'};
      const first=pen.look(wire(l,r),cut).action;
      // Motors 6..10 move a single receptor to one row of the shutter.
      // A refused request remains unresolved. Never substitute a drawing.
      if(first<6 || first>10 || mode==='denied')return [first,null,first];
      const intensity=scenes[i].hidden[first-6];
      const sample=mode==='invert'?1-intensity:intensity;
      const last=pen.look(wire(l,r,sample),cut).action;
      return [first,sample,last];
    });
  }
  return {packets,records};
}
