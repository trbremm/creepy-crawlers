// Everything below is outside the pressure medium. It sets ports, not choices.
import assert from 'node:assert/strict';
import {writeFileSync,readFileSync} from 'node:fs';
import {step} from '../kraken/pressure_only.mjs';
import mendel from '../mendel/pressure_grove.cjs';
const folder=process.argv[2],job=process.argv[3]??'train';
const read=n=>JSON.parse(readFileSync(folder+'/'+n+'.json'));
const write=(n,x)=>writeFileSync(folder+'/'+n+'.json',JSON.stringify(x)+'\n');
const worlds=read('worlds');
const output=[];
for(const w of worlds){
  if(['cycles','blocks'].includes(job)&&w.depth!==4)continue;
  if(job==='order'&&![3,4].includes(w.depth))continue;
  if(['bridge','wide','leaves'].includes(job)&&w.depth!==6)continue;
  const g=read('genomes')[w.depth],s=mendel.read(g);
  assert.throws(()=>mendel.read({...g,target:1}));
  const n=2**w.depth;
  const name=w.depth+'-'+w.seed;
  const stores=s.banks.flatMap(b=>b.leaves.map(l=>l.store));
  const truth=([i,j])=>w.labels[0][i]*w.labels[1][j];
  let p,reverse=null,constant=false;
  const tick=(ports=[])=>{p=step(s,p,ports,constant);};
  function event(pair,learn,scale=1,delay=2,record=null,forced=undefined){
    function push(ports=[]){
      tick(ports);
      if(record)record.push(p);
    }
    push(pair.map((i,b)=>[s.banks[b].leaves[i].port,b?2-scale:scale]));
    for(let i=0;i<w.depth+2;i++)push();
    const diff=p[s.out];
    const answer=Math.abs(diff)<1e-6?0:Math.sign(diff);
    if(learn){
      for(let j=1;j<delay;j++)push();
      push([[s.reward,forced??(answer===(pair===reverse?-1:1)*truth(pair)?1:-1)]]);
      for(let j=0;j<52;j++)push();
    }
    return {answer,diff};
  }
  function school(pairs,prime=true){
    p=s.sites.map(()=>0);
    if(prime)p[stores[w.start]]=1;
    const history=[];
    for(const pair of pairs){
      const response=event(pair,true);
      history.push({pair,...response,pressure:stores.map(i=>p[i])});
    }
    return history;
  }
  function exam(state,pairs){
    let correct=0,min=Infinity,ties=0;
    const answers=[];
    for(const [k,pair] of pairs.entries()){
      p=state.slice();
      const {answer,diff}=event(pair,false,[.72,1.19,.88,1.28][k%4]);
      correct+=Number(answer===truth(pair));
      ties+=Number(!answer);
      min=Math.min(min,Math.abs(diff));
      answers.push(answer);
    }
    return {correct,min,ties,count:pairs.length,answers};
  }
  if(job==='leaves'){
    const {state,fresh}=read(name);
    const retained=state.map((v,i)=>stores.includes(i)?v:0);
    const retest=exam(retained,w.test);
    assert.deepEqual(retest.answers,fresh.answers);
    output.push({name,retained:stores.length,correct:retest.correct,min:retest.min});
    continue;
  }
  if(job==='wide'){
    p=s.sites.map(()=>0);
    p[stores[n]]=1e-6;
    const history=[];
    for(let epoch=0;epoch<16;epoch++){
      let hits=0;
      for(const pair of w.shuffle)hits+=Number(event(pair,true).answer===truth(pair));
      history.push(hits);
    }
    const state=p.slice();
    const actual=exam(state,w.test);
    constant=true;
    const blocked=exam(state,w.test);
    output.push({name,history,correct:actual.correct,count:actual.count,blocked:blocked.correct,
      min:actual.min,pressure:stores.map(i=>state[i])});
    console.log(name,actual.correct,blocked.correct,history.join(','));
    continue;
  }
  if(['bridge','cycles','blocks','carryover','feedback','wave','timing','erasure','relay','prospective'].includes(job)){
    const base=['carryover','feedback','wave','timing','erasure','relay','prospective'].includes(job)?null:read(name);
    // Pick the bridge with the most unseen cross-component probes.
    const options=w.pairs.map((edge,k)=>{
      const group=new Set([edge[0]]);
      for(let d=0;d<2*n;d++)for(const pair of w.pairs){
        if(pair===edge)continue;
        const [u,v]=[pair[0],pair[1]+n];
        if(group.has(u)||group.has(v)){group.add(u);group.add(v);}
      }
      const spans=([i,j])=>group.has(i)!==group.has(n+j);
      return {k,edge,spans,size:w.test.filter(spans).length,group:[...group]};
    });
    const best=options.sort((a,b)=>b.size-a.size)[0];
    if(['carryover','blocks','feedback','wave','timing','erasure','relay','prospective'].includes(job)){
      const hooks={w,best,truth,exam,stores,
        unit:(state,key)=>{
          p=state.slice();
          return event(key,false).answer;
        },
        probe:(state,noBias)=>{
          const carrier=s.sites[s.out].edges.find(e=>e.from===s.banks[0].root.carrier);
          assert.equal(carrier.gain,.02);
          p=state.slice();
          if(noBias)carrier.gain=0;
          try{return event(best.edge,false);}
          finally{carrier.gain=.02;}
        },
        start:corrupt=>{
          reverse=corrupt?best.edge:null;
          school(w.pairs);
          return p.slice();
        },
        replay:(state,keys)=>{
          p=state.slice();
          for(const k of keys)event(k,true);
          return p.slice();
        }};
      if(['wave','timing','erasure','relay','prospective'].includes(job)){
        const experiment=job==='prospective'?(await import('./grove_prospective.mjs')).prospective:
          job==='wave'?(await import('./grove_wave.mjs')).wave:
          (await import('./grove_timing.mjs')).timing;
        if(job==='prospective'){
          hooks.immediate=process.argv[4]==='immediate';
          hooks.firstPartner=process.argv[5]==='first';
          hooks.opposition=hooks.firstPartner||process.argv[5]==='opposition';
        }
        if(job==='relay'){
          const {makeRelay}=await import('./grove_relay.mjs');
          hooks.challenge=makeRelay(hooks,s);
        }
        if(job==='erasure'){
          const {makeChallenge}=await import('./grove_erasure.mjs');
          hooks.challenge=makeChallenge(hooks);
        }
        output.push(experiment({...hooks,s,record:(state,key,forced)=>{
          p=state.slice();
          const frames=[];
          const response=event(key,true,1,2,frames,forced);
          return {...response,frames};
        }}));
      }else if(job==='feedback'){
        const {feedback}=await import('./grove_feedback.mjs');
        output.push(feedback({...hooks,teach:(state,pair,forced)=>{
          p=state.slice();
          const response=event(pair,true,1,2,null,forced);
          return {...response,state:p.slice()};
        }}));
      }else if(job==='carryover'){
        const {carryover}=await import('./grove_carryover.mjs');
        output.push(...carryover(hooks));
      }else{
        const {blocks}=await import('./grove_blocks.mjs');
        output.push(...blocks({...hooks,prior:read('cycles')}));
      }
      continue;
    }
    if(job==='cycles'){
      const {cycles}=await import('./grove_cycles.mjs');
      const rows=cycles({w,best,base,truth,exam,train:(keys,corrupt)=>{
        reverse=corrupt?best.edge:null;
        school(keys);
        return p.slice();
      }});
      output.push(...rows);
      continue;
    }
    reverse=best.edge;
    const twin=school(w.pairs),state=p.slice(),other=exam(p,w.test);
    const pulses=twin.filter((r,i)=>(r.answer===((i===best.k?-1:1)*truth(r.pair)))!==
       (base.history[i].answer===truth(r.pair))).length;
    const changed=[0,0];
    w.test.forEach((pair,k)=>{
      if(other.answers[k]!==base.fresh.answers[k])changed[Number(!best.spans(pair))]++;
    });
    const remaining=w.pairs.filter(e=>e!==best.edge);
    school(remaining);
    const ambiguous=exam(p,w.test);
    const correct=ambiguous.answers.filter((a,i)=>best.spans(w.test[i])&&a===truth(w.test[i])).length;
    output.push({name,k:best.k,edge:best.edge,group:best.group,pulses,expected:best.size,changed,
      detached:[correct,best.size-correct],state,answers:other.answers});
    console.log(name,best.k,pulses,best.size,changed,correct);
    continue;
  }
  if(job==='order'){
    for(const seed of ['original','faint','noise']){
      p=s.sites.map(()=>0);
      if(seed==='original')p[stores[w.start]]=1;
      if(seed==='faint')p[stores[n]]=1e-6;
      if(seed==='noise')stores.forEach((i,j)=>p[i]=1e-6*Math.sin((j+1)*w.seed));
      const scores=[];
      for(let epoch=1;epoch<=16;epoch++){
        for(const key of w.shuffle)event(key,true);
        const snapshot=p.slice();
        if([1,2,4,8,16].includes(epoch))scores.push(exam(snapshot,w.test).correct);
        p=snapshot;
      }
      output.push({name,seed,scores,total:w.test.length});
      console.log(name,seed,scores);
    }
    continue;
  }
  if(job==='train'){
    const history=school(w.pairs),state=p.slice();
    const seen=exam(state,w.pairs),fresh=exam(state,w.test);
    write(name,{history,state,fresh,seen});
    console.log(name,s.sites.length,seen.correct,fresh.correct,fresh.count,fresh.min);
    continue;
  }
  const {state,fresh}=read(name);
  assert.deepEqual(exam(state,w.test),fresh);
  const score=(start,pairs=w.test)=>exam(start,pairs).correct;
  const row={name,n,sites:s.sites.length,correct:fresh.correct,count:fresh.count};
  const vent=state.slice(),mirror=state.slice();
  for(const i of stores){vent[i]=0;mirror[i]*=-1;}
  row.vent=score(vent);
  row.mirror=score(mirror);
  const address=w.test[0][0],flip=state.slice();
  flip[stores[address]]*=-1;
  const other=exam(flip,w.test).answers;
  row.changed=[0,0];row.targeted=0;
  for(let i=0;i<other.length;i++){
    const target=w.test[i][0]===address;
    if(target)row.targeted++;
    if(other[i]!==fresh.answers[i])row.changed[target?0:1]++;
  }
  school(w.pairs,false);row.cold=score(p);
  school(w.shuffle);row.shuffle=score(p);
  row.random=fresh.answers.filter((a,i)=>a===w.random[i]).length;
  output.push(row);
}
if(job!=='train')write(job==='restart'?'controls':job,output);
