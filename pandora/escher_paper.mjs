// Body only. No lesson, target, progress clock or shape lookup in the loop.
import {develop} from '../volumes/escher.mjs';

export function run({board,saved,cue,cut={},shade=.4}) {
  const pupil=develop(board,saved);
  const paper=Array(25).fill(0), trace=[];
  let tip=0, end="limit";
  for(let n=0;n<24;n++){
    const eye=paper.map(x=>cut.dry?0:x*shade);
    eye[tip]=1;
    if(!cut.silent) eye[20+cue]=1;
    const {action,loads}=pupil.look(eye,cut);
    trace.push({tip,action,loads});
    if(action===0){end="stop";break;}
    const next=tip+[0,1,5,-1,-5][action];
    if(next<0 || next>=20 || next%5===4){end="edge";break;}
    paper[tip]=paper[next]=1;
    tip=next;
  }
  return {trace,paper,end};
}
