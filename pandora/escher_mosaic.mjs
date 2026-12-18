// The same frozen pupils serve the browser and the offline exam.
// The paper transports a patch to each site. All sites see the same tick.
import {develop} from '../volumes/escher.mjs';

export function round(pen, pixels, mode="live") {
  return pixels.map((v,i)=>{
    if(v || mode==="raw") return v;
    const patch=Array(25).fill(0);
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
      const x=i%5+dx, y=Math.floor(i/5)+dy;
      if(x>=0 && x<5 && y>=0 && y<5)patch[12+dy*5+dx]=pixels[y*5+x];
    }
    if(mode==="rule")return (patch[11]&patch[13])|(patch[7]&patch[17]);
    const {action}=pen.look(patch,{muteMotor:mode==="cut"});
    return Number(action>0 && action<=(mode==="bend"?6:2));
  });
}

export function run({board,ink,reader,frames,mode,eyeBoard=board}) {
  const pen=develop(board,ink), eye=develop(eyeBoard,reader);
  return frames.map(pixels=>{
    const paper=round(pen,pixels,mode);
    return {paper,guess:eye.look(paper).action};
  });
}
