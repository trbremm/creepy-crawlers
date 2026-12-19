import {develop} from './escher.mjs';
import {tissue} from './voice.mjs';

// Two faces share an event clock. A learned projection predicts the next
// pressure sheet. Missing receivers never provide a zero-valued lesson.
export function association(board,saved,cut={}){
  const mesh=board.tissue;
  const field=tissue({...mesh,substeps:5});
  const s=structuredClone(saved??{prev:null,w:Array.from({length:25},()=>Array(26).fill(0)),
                                  updates:0,returning:[0,0,0]});
  function step(input,mask){
    const x=field.pulse(board.receptors,input,board.sites)
        .map(q=>q/(mesh.damping*mesh.axial**4));
    x.push(1);
    const old=s.prev;
    const norm=old?1+old.reduce((a,v)=>a+v*v,0):1;
    const error=s.w.map((row,i)=>{
      if(!mask[i]||!old)return 0;
      const d=x[i]-old.reduce((sum,v,j)=>sum+v*row[j],0);
      if(!cut.freeze&&!cut.noLearn)
        old.forEach((v,j)=>row[j]+=board.plasticity*d*v/norm);
      return d;
    });
    s.prev=x;
    if(old&&!cut.freeze&&!cut.noLearn)s.updates++;
    // Interleaved terminals, no channel is assigned a command.
    s.returning=[0,1,2].map(k=>board.return_gain*Math.tanh(
      error.reduce((a,v,i)=>a+(i%3===k?(i%2?1:-1)*v:0),0)));
    return error;
  }
  return {step,save:()=>structuredClone(s),feedback:()=>cut.isolate?[0,0,0]:s.returning,
          gap:()=>{s.prev=null;s.returning=[0,0,0];}};
}

// Grid coordinates go right and down. Compass zero points up, positive left.
export function align([x,y,u,v],angle){
  const length=Math.hypot(u-x,v-y);
  return length?((x-u)*Math.sin(angle)+(y-v)*Math.cos(angle))/length:0;
}

export function ink(board,cut={},saved){
  const hand=develop(board,saved?.hand);
  const memory=association(board,saved?.memory,cut);
  const s=structuredClone(saved?.state??{seq:0,seed:board.gene.seed,baseline:0,
    eligibility:[],drive:[0,0,0],echo:Array(9).fill(0),last:0,reward:null});
  function random(){
    s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0;
    return s.seed/2147483648-1;
  }
  function credit(id,displayed){
    if(!id||id<=s.last)return;
    const e=s.eligibility.find(t=>t.id===id);
    s.last=id;
    s.eligibility=s.eligibility.filter(t=>t.id>id);
    if(!e||cut.gland)return;
    const score=align(displayed??e.line,e.angle+(cut.rotate??0));
    const change=score-s.baseline;
    s.baseline+=.08*change;
    s.reward=score;
    hand.reinforce(e,board.rate*change);
  }
  function mark(taps,v,angle,packet={}){
    const {panel,ack,peer}=packet;
    if(panel)credit(ack,packet.displayed);
    const noise=board.motors.map(i=>panel&&!cut.freeze&&i>=6&&i<10?random():0);
    const input=[...taps,v[0],v[3],Math.cos(angle),Math.sin(angle),...s.drive];
    const other=peer&&!cut.deaf?peer.map(q=>q/255):[0,0,0,0,0,0];
    const own=packet.own?.map(q=>q/255)??[0,0,0,0,0,0];
    const observed=[...own,...other,...taps.slice(0,8),...input.slice(20)];
    const residual=memory.step(observed,observed.map((_,i)=>
      i<6?!!packet.own:i<12?!!peer&&!cut.deaf:true));
    if(!cut.isolate)residual.forEach((v,i)=>input[i]+=.45*v);
    for(let i=0;i<6;i++)input[2*i]+=other[i]*.55;
    s.echo.forEach((q,i)=>input[2*i+1]+=.22*q);
    const {loads,x}=hand.express(input,noise.map(v=>.012*v),cut);
    const activity=loads.map(v=>Math.tanh(28*v));
    const rgb=activity.slice(0,6).map(v=>Math.round(255*Math.abs(v)));
    const line=activity.slice(6,10).map(v=>Math.round(3.5*(1+v)));
    const color=activity.slice(10).map(v=>Math.round(255*Math.abs(v)));
    s.echo=[...activity.slice(0,6),...activity.slice(10)];
    const id=++s.seq;
    if(panel&&!cut.freeze){
      s.eligibility.push({id,line,angle,x,noise});
      if(s.eligibility.length>64)s.eligibility.shift();
    }
    return {id,rgb,line,color,reward:s.reward,peer:!!peer&&!cut.deaf,
            surprise:Math.hypot(...residual)};
  }
  return {mark,inspect:hand.inspect,listen:drive=>{s.drive=drive.slice();},feedback:memory.feedback,
          gap:()=>{memory.gap();s.eligibility=[];s.echo.fill(0);},
          save:()=>({state:structuredClone(s),hand:hand.save(),memory:memory.save()})};
}
