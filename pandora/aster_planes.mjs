import {trial} from './aster_twin.mjs';
import {develop as old} from '../volumes/aster_turtles.mjs';
import {answer,train,connections,randomAxis} from '../volumes/aster_planes.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const command=r=>[Math.min(20,Math.round(r.speed*936)),(360+Math.round(r.heading*180/Math.PI))%360];
const rotate=x=>x.map((v,i)=>.8*v+(i<3?-.6:.6)*x[(i+3)%6]);
function score(plane,i,fit,test){
  const pool=mean(fit.map(r=>r.credit[i]));
  const sums=[pool,pool],mass=[1,1];
  if(plane)for(const r of fit){
    const j=answer(plane,r.x);
    sums[j]+=r.credit[i];mass[j]++;
  }
  const estimate=sums.map((s,k)=>s/mass[k]);
  return mean(test.map(r=>(r.credit[i]-estimate[plane?answer(plane,r.x):0])**2));
}

function investigate(board,roots,fit,test){
  const g=board.reader,links=connections(g),n=roots.length;
  const xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b])=>{
    const v=[0,1].map(k=>xyz[b][k]-xyz[a][k]);
    return v.map(t=>t/Math.hypot(...v));
  });
  const result=[];
  const rotated=fit.map(r=>({...r,x:rotate(r.x)}));
  for(let i=0;i<n;i++){
    const root=roots[i],p=root.plane;
    // Rotate across feature groups. Same ordered outcomes, no retuning.
    const copy={fast:Array(4).fill(0),slow:Array(4).fill(0),children:null,plane:null,
      groups:[0,1].map(()=>({sum:Array(6).fill(0),count:0,mass:0}))};
    for(const r of rotated)train(copy,r.x,r.credit[i],g,links,'learn',n+i);
    function compare(a,b){
      if(!!a.children!==!!b.children)throw Error('rotation changed anatomy');
      if(!a.children)return;
      if(Math.abs(a.plane.offset-b.plane.offset)>1e-8||
        Math.hypot(...rotate(a.plane.axis).map((v,j)=>v-b.plane.axis[j]))>1e-8)
        throw Error('axis did not rotate');
      for(const row of test)if(answer(a.plane,row.x)!==answer(b.plane,rotate(row.x)))
        throw Error('coordinate-dependent question');
      a.children.forEach((v,j)=>compare(v,b.children[j]));
    }
    compare(root,copy);
    if(!p)continue;
    const shared=j=>board.bonds[i].slice(0,2).some(k=>board.bonds[j].slice(0,2).includes(k));
    const peers=roots.flatMap((v,j)=>v.plane&&j!==i?[j]:[]);
    const near=peers.filter(shared),far=peers.filter(j=>!shared(j));
    if(near.length<2||!far.length)continue;
    const angle=j=>Math.abs(dot(axes[i],axes[j]));
    near.sort((a,b)=>angle(a)-angle(b));
    const loss=j=>score(roots[j].plane,i,fit,test);
    const remote=far[(i*37)%far.length];
    const aligned=near.at(-1),across=near[0];
    const random=mean(Array.from({length:8},(_,k)=>{
      const axis=randomAxis(12345+i*827+k*7717);
      const mid=root.groups[0].sum.map((v,j)=>(v/root.groups[0].mass+
        root.groups[1].sum[j]/root.groups[1].mass)/2);
      return score({axis,offset:dot(axis,mid)},i,fit,test);
    }));
    result.push({i,aligned,across,remote,plane:p,loss:{own:loss(i),
      aligned:loss(aligned),across:loss(across),near:mean(near.map(loss)),
      remote:loss(remote),random,pooled:score(null,i,fit,test)}});
  }
  if(!result.length)throw Error('no eligible exchanges');
  return {fit:fit.length,test:test.length,eligible:result.length,rows:result,
    means:Object.fromEntries(Object.keys(result[0].loss).map(k=>[k,mean(result.map(r=>r.loss[k]))]))};
}

export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example,locations;
  for(const name of ['learn','blocked','random','harmonic']){
    const make=()=>name==='harmonic'?grow(q.old,undefined,old):grow(board);
    const brain=make(),history=[];
    const cut={[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const packet={...p,t:history.length/10};
      const r=brain.sense(packet,{...cut,record:name==='learn'});
      if(name==='learn')packets.push(packet);
      history.push(r);
      if(history.length===90&&name==='learn')checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},180);
    const end=brain.save();
    result.roots=end.trees.filter(h=>h.children).length;
    result.children=end.trees.flatMap(h=>h.children??[]).filter(h=>h.children).length;
    if(checkpoint){
      const events=h=>h.flatMap(r=>r.partition.observations);
      locations=investigate(board,checkpoint.trees,events(history.slice(0,90)),events(history.slice(90)));
      if(q.check){
        const tail=history.slice(90).map(r=>({...r,partition:{...r.partition,observations:[]}}));
        restart={saved:checkpoint,packets:packets.slice(90),expected:hash([tail,end])};
        example=history.map(r=>({command:command(r),events:r.partition.events,pressure:r.partition.pressure}));
      }
    }
    const copy=make();
    const fixed=name==='learn'?history:packets.map(p=>copy.sense(p,cut));
    result.commands=fixed.map(command);
    result.fixed=Math.sqrt(mean(fixed.slice(1).map(r=>r.aster.error)));
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.learn.first)))throw Error('birth');
  return {lives,restart,example,locations};
}
