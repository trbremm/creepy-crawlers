import {readFileSync} from 'node:fs';
import {grow,surface} from '../volumes/embryo.mjs';
const {g,bank,rate,frames,trials,states,front,extra,current,mature,near,h}=JSON.parse(readFileSync(0,'utf8'));
function run(reader,stream,plastic){
  const events=[];
  stream.forEach((x,t)=>reader.step(x,plastic).forEach(k=>events.push([t,k])));
  return events;
}
if(frames){
  const history=grow(g,bank,0),both=grow(g,bank,rate);
  const prior=[history,both].map(reader=>run(reader,frames,true).length);
  const late=grow(g,bank,0).save(),learned=both.save();
  const checkpoints={late,history:history.save(),learned:{...late,bank:learned.bank},both:learned};
  for(const name of ['raw','single','pair','experienced','short','oneExtra','brief','mature']){
    const mode=name==='raw'?'raw':['single','oneExtra'].includes(name)?'single':'pair';
    const samples=name==='mature'?mature:['experienced','oneExtra'].includes(name)?extra:
      name==='short'?front.slice(-72):name==='brief'?extra.slice(-72):front;
    const reader=surface(h,mode);
    run(reader,samples,true);
    const initial=surface(h,mode).save();
    initial.w=reader.save().w;
    const replay=surface(h,mode,initial);
    run(replay,samples,'calibrate');
    checkpoints[name]=replay.save();
    checkpoints[name].mode=mode;
    // Match recent activity of the actual body for every weight transplant.
    const live=surface(h,mode);
    run(live,current.slice(-h.depth),false);
    checkpoints[name].history=live.save().history;
    if(name==='experienced'){
      checkpoints.reset=structuredClone(checkpoints[name]);
      checkpoints.reset.history.forEach(a=>a.fill(0));
      checkpoints.swap=structuredClone(checkpoints[name]);
      checkpoints.swap.w=checkpoints.pair.w;
      checkpoints.blind=structuredClone(checkpoints[name]);
      checkpoints.blind.w=checkpoints.blind.w.map((v,i)=>i%2?0:v);
    }
    if(name==='pair'){
      checkpoints.cut=structuredClone(checkpoints.pair);
      checkpoints.cut.w.fill(0);
    }
  }
  console.log(JSON.stringify({prior,states:checkpoints}));
}else{
  const result={};
  for(const [name,state] of Object.entries(states)){
    if(state.w)result[name]=near.map(stream=>run(surface(h,state.mode,state),stream,false));
    else result[name]=trials.map(stream=>run(grow(g,bank,0,state),stream,false));
  }
  console.log(JSON.stringify(result));
}
