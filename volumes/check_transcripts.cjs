/* node volumes/check_transcripts.cjs [new-report.json] */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {T,fields,signal,words,quantize}=require('./genome_colonies.cjs');
const {colony,fit,route,transmit,report,Port,translate,splice,patterns,symbol}=require('./genome_transcripts.cjs');
const frozen=require('./results/genome_transcripts.json');
assert.deepEqual(frozen.patterns,patterns);
const seed=760076,r=random(seed);
const scenes=Array.from({length:128},()=>({
  points:fields.map(p=>p.map(x=>x+.32*r()-.16)),amp:[.5+r(),.5+r()]}));
const count=()=>({sign:0,relation:0,other:0});
function check(l){
  const net=colony(l.seed),path=route(net),codes={},costs={};
  assert.deepEqual({seed:l.seed,path,...fit(net)},l);
  for(const [name,mask] of Object.entries(patterns)){
    const code=splice(l.locus,mask),d=transmit(net,path,code);
    codes[name]=code;
    costs[name]={code:code.map(symbol),bits:d.bits,arrival:d.arrival,flight:d.flight};
  }
  assert.throws(()=>translate(splice(l.locus,'10101')));
  const stats={correct:count(),gate:{sign:0,relation:0},blocked:0,wrong:0,expired:0,
    equalLength:{cases:0,changed:0,correctB:0},
    restored:0,lateSilent:0,swapChanged:0,swapCorrect:0,swapCases:0,opposite:0};
  const examples=[];
  for(const [s,scene] of scenes.entries())for(const w of words){
    const trace=signal(net,w,scene), [a,b]=w;
    const target={sign:a,relation:a*b,other:-b},answers={};
    // A matched static reader simply keeps the original two tap definitions.
    const [i,j]=codes.relation;
    let x,y;
    for(const [name,code] of Object.entries(codes)){
      const d=transmit(net,path,code);
      answers[name]=report(d,trace);
      stats.correct[name]+=Number(answers[name]===target[name]);
      if(name!=='other'){
        x=y=undefined;
        for(let now=d.arrival+1;now<=d.arrival+T;now++){
          const phase=now-d.arrival-1;
          if(phase===(i&15))x=trace[phase]*(i&16?-1:1);
          if(phase===(j&15))y=trace[phase]*(j&16?-1:1);
        }
        const gate=quantize(name==='sign'?x:x*y);
        assert.equal(answers[name],gate);
        stats.gate[name]+=Number(gate===target[name]);
      }
      if(report(transmit(net,path,code,{blocked:true}),trace)===0)stats.blocked++;
      if(report(transmit(net,path,code,{address:path[0]}),trace)===0)stats.wrong++;
      // Keep reading a second frame with no new packet.
      if(report({port:d.port,arrival:d.arrival+T},trace)===0)stats.expired++;
      assert.equal(d.port.program,null);assert.deepEqual(d.port.samples,[]);
    }
    // Hold A's request and route fixed but replace the addressed program with
    // the agreement packet. Evaluate changes only on distinguishing inputs.
    if(b===-1){
      stats.swapCases++;
      const altered=report(transmit(net,path,codes.relation),trace);
      stats.swapCorrect+=Number(altered===-a);
      stats.swapChanged+=Number(altered!==answers.sign);
    }
    if(a!==b){
      const d=transmit(net,path,splice(l.locus,'01001'));
      for(const key of ['bits','arrival','flight'])assert.equal(d[key],costs.sign[key]);
      const changed=report(d,trace);
      stats.equalLength.cases++;
      stats.equalLength.changed+=Number(changed!==answers.sign);
      stats.equalLength.correctB+=Number(changed===b);
    }
    // Retire at the later operand. Reinstall before the later
    // sample, with no replay of the missing input. The mixed frame must abstain.
    const p=new Port(),when=Math.max(...codes.relation.slice(0,2).map(x=>x&15));
    p.install(codes.relation,when);
    for(let i=0;i<when;i++)p.step(i,i,trace[i]);
    assert.equal(p.samples.filter(x=>x!==undefined).length,1);
    p.expire(when);
    assert.equal(p.program,null);
    assert.deepEqual(p.samples,[]);
    p.install(codes.relation,2*T);
    let late=0;
    for(let i=when;i<T;i++)late=p.step(i,i,trace[i]);
    stats.lateSilent+=Number(late===0);
    const fresh=signal(net,[a,-b],scene);
    let next=0;
    for(let i=0;i<T;i++)next=p.step(T+i,i,fresh[i]);
    const baseline=report(transmit(net,path,codes.relation),fresh);
    assert.equal(next,baseline);
    stats.restored+=Number(next===baseline);
    stats.opposite+=Number(next===-a*b);
    if(!s)examples.push({w,answers,operands:[x,y],trace});
  }
  for(const name of ['blocked','wrong','expired'])assert.equal(stats[name],1536);
  assert.equal(stats.restored,512);assert.equal(stats.lateSilent,512);
  assert.equal(stats.swapCases,256);
  assert.equal(stats.equalLength.cases,256);
  console.log(l.seed,costs,stats);
  return {seed:l.seed,path,costs,stats,examples};
}
const results=frozen.lines.map(check);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({seed,scenes:scenes.length,results},null,2)+'\n',{flag:'wx'});
