import {trial} from './aster_twin.mjs';
import {project,learn,birth} from '../volumes/aster_chart.mjs';
import {senseField} from '../volumes/aster_receptors.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const command=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);

function inspect(board,snapshot,frames){
  const sites=snapshot.charts,g=board.chart,initial=birth(g);
  return ['motion','signed','magnitude'].map((name,j)=>{
    const rows=sites.map((pair,i)=>{
      const s=pair[j],other=sites[(i+37)%sites.length][j];
      const stiff={old:{base:0},axes:initial,weights:[0,0,0,0]};
      const inputs=frames.map(f=>f[i]);
      const fit=inputs.slice(0,90).filter(v=>v?.y.length>j);
      const test=inputs.slice(90).filter(v=>v?.y.length>j);
      if(!fit.length||!test.length)throw Error('empty split');
      for(const {x,y} of fit){
        learn(stiff,x,y[j],g,project(stiff,x,g),true);
        stiff.old.base+=board.receptors.baseline*(y[j]-stiff.old.base);
      }
      if(stiff.old.base!==s.old.base)throw Error('unmatched baseline');
      const sums={};
      for(const {x,y,fields} of test){
        const {outputs}=senseField(s.old,fields);
        const scores={baseline:outputs[0],body:outputs[1],local:outputs[2],inside:outputs[3],
          mixed:outputs[4],relation:outputs[5],legacy:outputs[6]};
        for(const [key,model,axes] of [['plastic',s,s.axes],['fixed',stiff,initial],
            ['resetAxes',s,initial],['otherJob',s,pair[j===0?1:0].axes],
            ['otherSite',s,other.axes]]){
          const p=project(model,x,g,axes);
          if(Math.abs(dot(p.coords,p.coords)-1)>1e-12)throw Error('energy mismatch');
          scores[key]=p.prediction;
        }
        for(const [key,value] of Object.entries(scores))sums[key]=(sums[key]??0)+(y[j]-value)**2;
      }
      const errors=Object.fromEntries(Object.entries(sums).map(([k,v])=>[k,v/test.length]));
      const degrees=mean(s.axes.map((a,k)=>Math.acos(Math.max(-1,Math.min(1,dot(a,initial[k]))))*180/Math.PI));
      return {i,errors,degrees,axes:s.axes,weights:s.weights};
    });
    const scores=Object.fromEntries(Object.keys(rows[0].errors).map(k=>[k,mean(rows.map(r=>r.errors[k]))]));
    return {name,scores,angle:mean(rows.map(r=>r.degrees)),rows};
  });
}
export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example,held;
  for(const name of ['plastic','stiff','legacy']){
    const brain=grow(board),history=[];
    const cut={[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const packet={...p,t:history.length/10};
      const r=brain.sense(packet,{...cut,record:name==='plastic'});
      if(name==='plastic')packets.push(packet);
      history.push(r);
      if(history.length===90&&name==='plastic')checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},180);
    const end=brain.save();
    if(name==='plastic'){
      held=inspect(board,checkpoint,history.map(r=>r.chart.observations));
      if(q.check){
        const tail=history.slice(90).map(r=>({...r,chart:{...r.chart,observations:[]}}));
        restart={saved:checkpoint,packets:packets.slice(90),expected:hash([tail,end])};
        example=history.map(r=>({command:command(r),pressure:r.chart.pressure}));
      }
    }
    const copy=grow(board);
    const fixed=name==='plastic'?history:packets.map(p=>copy.sense(p,cut));
    result.commands=fixed.map(command);
    result.fixed=Math.sqrt(mean(fixed.slice(1).map(r=>r.aster.error)));
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.plastic.first)))throw Error('birth');
  return {lives,restart,example,held};
}
