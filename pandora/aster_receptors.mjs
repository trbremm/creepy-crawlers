import {trial} from './aster_twin.mjs';
import {senseField} from '../volumes/aster_receptors.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const command=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
function census(board,sites){
  return board.receptors.jobs.map((name,j)=>{
    const counts=board.receptors.spaces.map((_,k)=>sites.filter(pair=>pair[j].organ?.k===k).length);
    return {name,counts,expressed:sites.length-sites.filter(pair=>!pair[j].organ).length};
  });
}
function inspect(board,checkpoint,frames){
  const sites=checkpoint.receptors;
  const labels=['baseline',...board.receptors.spaces,'expressed','moved','noInner'];
  return board.receptors.jobs.map((name,j)=>{
    const sums=sites.map(()=>labels.map(()=>0)),n=sites.length;
    let count=0;
    for(const frame of frames){
      if(!frame.length||frame[0].y.length<=j)continue;
      count++;
      frame.forEach(({fields,y},i)=>{
        const local=sites[i][j],other=sites[(i+37)%n][j];
        const {outputs}=senseField(local,fields);
        outputs.push(senseField({...local,organ:other.organ},fields).outputs.at(-1));
        const cut=fields.map(v=>v.slice());
        cut[2].fill(0);cut[3]=[...cut[0],...cut[2]];
        outputs.push(senseField(local,cut).outputs.at(-1));
        outputs.forEach((v,k)=>sums[i][k]+=(v-y[j])**2);
      });
    }
    if(!count)throw Error('empty holdout');
    const results=sums.map((a,i)=>({i,organ:sites[i][j].organ,
      errors:Object.fromEntries(labels.map((label,k)=>[label,a[k]/count]))}));
    const scores=Object.fromEntries(labels.map(k=>[k,mean(results.map(r=>r.errors[k]))]));
    return {name,count,scores,results};
  });
}

export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example,held;
  for(const name of ['adaptive','silent','bodyOnly']){
    const brain=grow(board),history=[];
    const cut=name==='silent'?{muteReceptors:true}:{[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const packet={...p,t:history.length/10};
      const r=brain.sense(packet,{...cut,record:name==='adaptive'&&history.length>=90});
      if(name==='adaptive')packets.push(packet);
      history.push(r);
      if(history.length===90)checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},180);
    const end=brain.save();
    result.half=census(board,checkpoint.receptors);
    result.end=census(board,end.receptors);
    result.grown=history.flatMap(r=>r.growth.events).filter(e=>e.now>=0).length;
    result.shed=history.flatMap(r=>r.growth.events).filter(e=>e.now<0).length;
    if(name==='adaptive'){
      held=inspect(board,checkpoint,history.slice(90).map(r=>r.growth.observations));
      if(q.check){
        const tail=history.slice(90).map(r=>({...r,growth:{...r.growth,observations:[]}}));
        restart={saved:checkpoint,packets:packets.slice(90),expected:hash([tail,end])};
        example=history.map(r=>({command:command(r),events:r.growth.events,pressure:r.growth.pressure}));
      }
    }
    const copy=grow(board);
    const fixed=name==='adaptive'?history:packets.map(p=>copy.sense(p,cut));
    result.commands=fixed.map(command);
    result.fixed=Math.sqrt(mean(fixed.slice(1).map(r=>r.aster.error)));
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.adaptive.first)))throw Error('birth');
  return {lives,restart,example,held};
}
