// No simulator import. Only actions and observed packets cross this boundary.
import {prepare,createStepper} from '../volumes/engine.mjs';
export const names=['wait','east','west','north','south','left turn','right turn','out and back'];
export function actions(table,arm='live'){
  const output=table[arm], result=[{name:'wait',angle:0,turn:0,seconds:0,units:0,back:false,slot:0}];
  for(const slot of [6,12,24,30]){
    for(let i=1;i<8;i++){
      const turn=i===5?1:i===6?-1:0;
      const units=output[slot].units;
      const seconds=slot===6?.4:slot===12?.7:slot===24?1:1.2;
      result.push({name:names[i],angle:[0,0,Math.PI,Math.PI/2,-Math.PI/2,0,0,0][i],
        turn:turn*units/24,seconds,units:turn?0:units,back:i===7,slot});
    }
  }
  return result;
}
const sq=x=>x*x;
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const median=values=>{
  const a=values.slice().sort((x,y)=>x-y),k=Math.floor(a.length/2);
  return a.length?(a[k]+a[a.length-1-k])/2:0;
};
const mean=a=>a.reduce((s,x)=>s+x,0)/Math.max(1,a.length);
export function observation(action,frames){
  // Separate intention from execution. No use of evaluator-side interventions.
  const before=frames.slice(0,3),after=frames.slice(-4);
  const average=(rows,key)=>mean(rows.map(r=>r[key]));
  if([...before,...after].some(f=>!Number.isFinite(f.light)))throw Error('Missing light');
  const delta=k=>average(after,k)-average(before,k);
  const base=average(before,'light');
  return {action,base,dy:delta('light'),pose:[delta('x')*6,delta('y')*6,delta('yaw')],
    trace:frames.map(f=>f.light==null?null:f.light-base),
    delivered:frames.map(f=>f.applied)};
}
export function features(a,gene){
  const u=a.units*a.seconds/30,x=u*Math.cos(a.angle),y=u*Math.sin(a.angle),r=a.turn*a.seconds;
  const sets={effort:[u,Math.abs(r)],axes:[x,y,r],bend:[x*x,y*y,r*r],
    sequence:[a.back?u:0],timing:[a.seconds,a.units/30],interactions:[x*u,y*u,r*Math.abs(r)]};
  return gene.flatMap(k=>sets[k]);
}
function inverse(rows,n){
  const m=Array.from({length:n},(_,i)=>Array.from({length:n*2},(_,j)=>
    j<n?rows.reduce((s,x)=>s+x[i]*x[j],i===j?.04:0):+(j-n===i)));
  for(let i=0;i<n;i++){
    const v=m[i][i];
    m[i]=m[i].map(x=>x/v);
    for(let j=0;j<n;j++)if(i!==j){
      const f=m[j][i];
      m[j]=m[j].map((x,k)=>x-f*m[i][k]);
    }
  }
  return m.map(row=>row.slice(n));
}
function solve(rows,gene){
  const X=rows.map(o=>features(o.action,gene)),n=X[0].length;
  const G=inverse(X,n);
  const weights=X.map(x=>G.map(row=>dot(row,x)));
  const fit=y=>G.map((_,j)=>weights.reduce((s,x,i)=>s+x[j]*y[i],0));
  return {gene,G,light:fit(rows.map(o=>o.dy)),pose:[0,1,2].map(j=>fit(rows.map(o=>o.pose[j]))),
    curve:rows[0].trace.map((_,i)=>fit(rows.map(o=>o.trace[i])))};
}
const cache=new WeakMap();
function compiled(program,x,weights){
  if(!cache.has(program))cache.set(program,createStepper(prepare(program,[])));
  const row=[];
  for(let i=0;i<x.length;i++){
    row.push([program.inputs['x'+i][0],x[i]],[program.inputs['w'+i][0],weights[i]]);
  }
  return cache.get(program)(row)[0];
}
function leverage(model,x){
  return Math.max(0,dot(x,model.G.map(row=>dot(row,x))));
}
export function predict(model,a,programs){
  if(!model)return {delta:0,pose:[0,0,0],uncertainty:Infinity,trace:Array(37).fill(0)};
  const x=features(a,model.gene);
  const read=w=>compiled(programs[x.length],x,w);
  return {delta:read(model.light),pose:model.pose.map(read),uncertainty:leverage(model,x),trace:model.curve.map(read)};
}

// One new connection group at a time. Score on earlier predictions of later
// observations. A larger circuit must reduce error on the growth partition.
export function grow(rows,order,programs){
  if(rows.length<4)return null;
  const test=rows.filter((_,i)=>i%4===3),train=rows.filter((_,i)=>i%4!==3);
  const attempts=[];
  let gene=[],best=mean(test.map(o=>Math.abs(o.dy)));
  for(const group of order){
    const candidate=solve(train,[...gene,group]);
    const loss=mean(test.map(o=>Math.abs(o.dy-predict(candidate,o.action,programs).delta)));
    const retain=loss+.01<best;
    attempts.push({group,loss,retain});
    if(retain){gene=candidate.gene;best=loss}
  }
  if(!gene.length)return null;
  const model=solve(rows,gene);
  const errors=rows.map(o=>Math.abs(o.dy-predict(model,o.action,programs).delta));
  model.noise=Math.max(.01,median(errors)*1.48);
  // Learn the dispersion of motion independently from optical residuals.
  model.scatter=Math.max(.01,median(rows.map(o=>Math.hypot(...o.pose.map((v,i)=>
    v-predict(model,o.action,programs).pose[i]))))*1.48);
  model.range=Math.max(.01,median(rows.map(o=>Math.abs(o.dy))));
  model.attempts=attempts;
  return model;
}

export function select(pool,history,plan,random){
  if(!history.length)return pool.find(a=>a.name===plan.first && (a.slot===30||a.slot===0));
  // Expected posterior variance reduction across all candidate movements.
  const gene=plan.order;
  const X=history.map(o=>features(o.action,gene));
  const G=inverse(X,X[0].length);
  const tests=pool.map(a=>features(a,gene));
  const current=solve(history,gene);
  const scores=tests.map((x,i)=>{
    const g=G.map(row=>dot(row,x));
    const gain=mean(tests.map(t=>sq(dot(t,g))))/(1+dot(x,g));
    const repeat=history.filter(o=>o.action.name===pool[i].name&&o.action.slot===pool[i].slot).length;
    const uncertainty=history.map((o,j)=>Math.abs(dot(X[j],current.light)-o.dy)*Math.abs(dot(X[j],g)));
    const correction=Math.min(2,mean(uncertainty));
    return {i,gain,score:(gain+(plan.strategy==='repair'?correction:.05*correction)+.025)/(1+repeat)+random()*.00001};
  });
  const best=scores.sort((a,b)=>b.score-a.score)[0];
  return {...pool[best.i],gain:best.gain};
}

// Model comparison after observing the result. A learned motion response
// and its observed prediction error are separate quantities.
export function attribute(model,p,o){
  if(!model||p.uncertainty>3)return {cause:'unknown',reason:'insufficient support'};
  // Competing generative explanations. Compare a repeat of the learned
  // response with zero response, with and without unexplained variation.
  // No environmental class, source coordinate or simulator flags enter here.
  const noise=model.noise*Math.sqrt(1+p.uncertainty);
  const scatter=model.scatter*Math.sqrt(1+p.uncertainty);
  const scale=Math.max(model.range,noise*2);
  const scores=[];
  for(const follows of [false,true])for(const extra of [false,true]){
    const effect=follows?p.delta:0;
    const error=o.dy-effect;
    const poseCost=o.pose.reduce((s,v,i)=>s+Math.log1p(sq((v-(follows?p.pose[i]:0))/scatter)),0);
    const spread=extra?scale:noise;
    const loss=poseCost+2*Math.log(spread/noise)+3*Math.log1p(sq(error/spread)/2);
    const visible=Math.abs(effect)>2*noise;
    scores.push({loss,effect,outside:error,cause:visible?(extra?'mixed':'self'):(extra?'outside':'quiet')});
  }
  scores.sort((a,b)=>a.loss-b.loss);
  const best=scores[0], rival=scores.find(s=>s.cause!==best.cause);
  const margin=rival.loss-best.loss;
  return {...best,band:2*noise,margin,cause:margin<.15?'unknown':best.cause,
          reason:'pose and light likelihoods from prior trials'};
}

