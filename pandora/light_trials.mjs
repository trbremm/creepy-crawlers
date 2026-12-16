import {readFileSync} from 'node:fs';
import {random,room,simulate} from './light_world.mjs';
import {actions,select,predict,grow,observation,attribute} from './light_mind.mjs';
import assert from 'node:assert/strict';
const {plan,seed,programs,table,baseline,restore}=JSON.parse(readFileSync(0,'utf8'));
const pool=actions(table);
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const actionId=a=>a.name+'/'+a.slot;
const rng=random(seed);
function train(env){
  const history=[],journal=[];
  let model=null,changed=0;
  for(let i=0;i<32;i++){
    const a=select(pool,history,plan,rng);
    if(i>2){
      const swap=history.map((o,j)=>({...o,dy:history[(j+1)%history.length].dy}));
      const again=select(pool,history,plan,()=>.5), rival=select(pool,swap,plan,()=>.5);
      if(actionId(again)!==actionId(rival))changed++;
    }
    const p=predict(model,a,programs);
    const {frames}=simulate(a,env,Math.floor(rng()*1e8));
    const o=observation(a,frames);
    const verdict=attribute(model,p,o);
    history.push(o);
    const prior=model?.gene.join();
    if(i%4===3)model=grow(history,plan.order,programs);
    journal.push({action:a,expected:p.delta,observed:o.dy,error:o.dy-p.delta,
      verdict,development:i%4===3?model?.attempts:null,grew:prior!==model?.gene.join(),
      gene:model?.gene??[],frames});
  }
  return {journal,changed,model};
}
function assess(env,model,id){
  const data=[],rand=random(715279+seed*107+id);
  function example(a,environment,condition,intervention={}){
    // Commit prediction before generating any observations from this test.
    const p=predict(model,a,programs);
    const {frames,truth}=simulate(a,environment,Math.floor(rand()*1e9),intervention);
    const o=observation(a,frames),v=attribute(model,p,o);
    const cut=predict(model,pool[0],programs);
    const optical=mean(truth.slice(-4).map(q=>q.motion));
    const ambient=mean(truth.slice(-4).map(q=>q.external));
    const self=!intervention.shove && Math.abs(optical)>1;
    const external=Math.abs(ambient+(intervention.shove?optical:0))>1;
    const label=self?(external?'mixed':'self'):(external?'outside':'quiet');
    data.push({condition,action:a,expected:p.delta,observed:o.dy,cause:v.cause,truth:label,
      optical,ambient,error:Math.abs(o.dy-p.delta),persistence:Math.abs(o.dy),band:v.band??null,
      copyCut:Math.abs(o.dy-cut.delta),removed:Math.abs(o.dy-predict(null,a,programs).delta),
      direction:Math.sign(o.dy)===Math.sign(p.delta)});
  }
  // No test cases or causal labels are used for fitting.
  for(let i=0;i<12;i++){
    const base=pool[1+Math.floor(rand()*(pool.length-1))];
    const a={...base,seconds:base.seconds*(.77+.22*rand())};
    const normal={...env,drag:env.drag*(.7+.6*rand())};
    example(a,normal,'ordinary');
    example(a,{...normal,shadow:3+rand()*5},'moving shadow');
    example(pool[0],{...normal,lampChange:(i%2?-1:1)*(3+rand()*5)},'lamp while still');
    example(a,normal,'blocked',{block:true});
    example({...pool[0],seconds:1},normal,'pushed',{shove:true});
    example(a,{...normal,gradient:0,directional:0,occlusion:0,tiltGain:0},'uniform');
    example(pool[26+i%2],normal,'turn');
    example(pool[28],normal,'return');
  }
  const scores=Object.fromEntries(['quiet','outside','self','mixed'].map(label=>{
    const cases=data.filter(d=>d.truth===label);
    return [label,{n:cases.length,recall:cases.length?mean(cases.map(d=>+(d.cause===label))):0}];
  }));
  const mae=mean(data.map(d=>d.error)),still=mean(data.map(d=>d.persistence));
  const ordinary=data.filter(d=>d.condition==='ordinary');
  return {scores,mae,still,improvement:1-mae/still,
    removed:mean(data.map(d=>d.removed)),copyCut:mean(data.map(d=>d.copyCut)),
    ordinaryMAE:mean(ordinary.map(d=>d.error)),ordinaryStill:mean(ordinary.map(d=>d.persistence)),
    unresolved:data.filter(d=>d.cause==='unknown').length,
    balanced:mean(Object.values(scores).map(s=>s.recall)),data};
}
function aliases(){
  const env={...room(seed,0,baseline),gradient:50,angle:0,directional:0,occlusion:0,tiltGain:0,lag:0};
  const action=pool[22],self=simulate(action,env,47);
  const external=simulate(action,{...env,gradient:0},47,{lampTrace:self.truth.map(v=>v.motion)});
  assert.deepEqual(self.frames,external.frames);
  assert.notDeepEqual(self.truth,external.truth);
  // A new scene, no calibration and the same complete evidence under two histories.
  const answers=[self,external].map(test=>attribute(null,predict(null,action,programs),observation(action,test.frames)).cause);
  return {answers,identical:true};
}
const runs=[];
for(let i=0;i<3;i++){
  const env=room(seed,i,baseline);
  const learned=restore?{model:restore[i]}:train(env);
  const exam=assess(env,learned.model,i);
  runs.push({env,...learned,exam});
}
const a=pool.find(x=>x.name==='east'&&x.slot===30);
const cuts=Object.fromEntries(Object.keys(table).map(arm=>{
  const c=actions(table,arm).find(x=>actionId(x)===actionId(a));
  const result=simulate(c,runs[0].env,17);
  return [arm,{units:c.units,end:result.frames.at(-1).x,change:observation(c,result.frames).dy}];
}));
console.log(JSON.stringify({runs,aliases:aliases(),cuts}));
