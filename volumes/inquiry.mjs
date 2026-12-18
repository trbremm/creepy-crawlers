import {tissue} from './voice.mjs';
import {develop as align} from './synchrony.mjs';

// The observer receives only delayed sense frames and the outgoing motor copy.
// A second Voice leaf conducts surprise from the receptive face to
// reverse-oriented contacts one layer in. No timed exploration schedule.
export function develop(board,saved){
  const {leaf,inquiry:g,sync}=board;
  const reader=align(board,'guarded',saved?.reader);
  const field=tissue({...leaf,ports:[]},saved?.field);
  const sites=leaf.inputs.map(i=>i+25);
  const blank=()=>Array(8).fill(0);
  const s=structuredClone(saved?.local??{last:blank(),inhibition:blank(),queue:[],
    trust:0,total:0,count:0,waiting:[],prior:blank()});
  function step(x,y,motor,plastic=false,disconnect=false){
    s.queue.push(y);
    s.trust*=g.retention;
    const r=reader.step([x,y,motor],plastic);
    const answers=[],doubts=[],reports=[],unverified=[];
    if(r){
      const aligned=s.queue[r.lags[1]];
      s.queue.shift();
      r.command.forEach((v,k)=>{
        if(plastic&&v>0&&r.valid[1]){
          s.total+=aligned[k];s.count++;
        }
        if(!plastic&&v<0){
          const expected=v*s.total/Math.max(1,s.count);
          const echo=aligned[k]<g.echo*expected;
          answers.push([k,aligned[k],echo]);
          if(!disconnect)s.trust=echo?1:-1;
        }
      });
      if(!plastic){
        for(let k=0;k<8;k++){
          const candidate=r.raw.includes(k);
          if(candidate||(!r.valid[1]&&s.prior[k]>0)){
            field.excite(leaf.inputs[k]);
            doubts.push(k);
          }
          if(candidate)s.waiting.push({k,left:g.deadline,old:r.events.includes(k)});
        }
      }
      s.prior=r.command.slice();
    }
    field.step({});
    const pressure=field.displacement(sites);
    const motorOut=pressure.map((v,k)=>{
      s.inhibition[k]*=g.retention;
      const fire=v>g.crossing&&s.last[k]<=g.crossing&&s.inhibition[k]<.3;
      if(fire)s.inhibition[k]=1;
      return fire?-g.reverse:0;
    });
    s.last=pressure;
    s.waiting=s.waiting.filter(item=>{
      if(--item.left>=0)return true;
      if(item.old)unverified.push(item.k);
      if(Math.abs(s.trust)>.3?s.trust>0:item.old)reports.push(item.k);
      return false;
    });
    return {motorOut,answers,doubts,reports,unverified,trust:s.trust};
  }
  return {step,save:()=>({local:structuredClone(s),reader:reader.save(),field:field.save()})};
}
