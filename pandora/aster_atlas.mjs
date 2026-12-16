import {trial} from './aster_twin.mjs';
import {bank,fresh,response,update} from '../volumes/aster_atlas.mjs';
import {senseField} from '../volumes/aster_receptors.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const command=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);


const clamp=x=>Math.max(-1,Math.min(1,x));
function inspect(board,snapshot,frames){
  const sites=snapshot.atlasSites,g=board.atlas,maps=bank(g),alt=bank(g,true);
  const names=['mean',...maps.nodes.map(n=>n.name)];
  return ['motion','signed','magnitude'].map((name,j)=>{
    const rows=sites.map((pair,i)=>{
      const s=pair[j],other=sites[(i+37)%sites.length][j];
      const flat=fresh(maps.nodes),ind=fresh(alt.nodes);
      const inputs=frames.map(f=>f[i]);
      const fit=inputs.slice(0,90).filter(v=>v?.y.length>j);
      const test=inputs.slice(90).filter(v=>v?.y.length>j);
      if(!fit.length||!test.length)throw Error('empty split');
      for(const {x,y} of fit){
        for(const [h,m] of [[flat,maps],[ind,alt]]){
          update(h,m.read(x),y[j],board,m.nodes,h===flat);
          h.old.base+=board.receptors.baseline*(y[j]-h.old.base);
          h.old.support++;
        }
      }
      if(flat.old.base!==s.old.base||hash(flat.readers)!==hash(s.readers))throw Error('training');
      const sums={};
      for(const {x,y,fields} of test){
        const {outputs}=senseField(s.old,fields),f=maps.read(x);
        if(f.some(v=>Math.abs(dot(v,v)-1)>1e-12))throw Error('energy mismatch');
        const predict=k=>clamp(s.old.base+response(s,f,g,k));
        const scores={baseline:outputs[0],mixed:outputs[4],plastic:predict(s.pick),
          flat:predict(flat.pick),independent:clamp(ind.old.base+response(ind,alt.read(x),g)),
          otherJob:predict(pair[(j+1)%3].pick),otherSite:predict(other.pick)};
        maps.nodes.forEach((n,k)=>scores[n.name]=predict(k));
        for(const [key,value] of Object.entries(scores))sums[key]=(sums[key]??0)+(y[j]-value)**2;
      }
      const errors=Object.fromEntries(Object.entries(sums).map(([k,v])=>[k,v/test.length]));
      errors.oracle=Math.min(errors.baseline,...maps.nodes.map(n=>errors[n.name]));
      return {i,errors,pick:names[1+s.pick],flat:names[1+flat.pick],fit:fit.length,test:test.length};
    });
    const scores=Object.fromEntries(Object.keys(rows[0].errors).map(k=>[k,mean(rows.map(r=>r.errors[k]))]));
    return {name,scores,rows};
  });
}
export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example,held;
  for(const name of ['plastic','flat','independent']){
    const brain=grow(board),history=[];
    const cut={rootsOnly:name==='flat',independent:name==='independent'};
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
        example=history.map(r=>({command:command(r),pressure:r.chart.pressure,picks:r.chart.observations[0]?.picks??[]}));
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
