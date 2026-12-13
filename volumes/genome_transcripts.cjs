/* A tiny instruction language for an observation port on a #72 colony.
   Addresses, taps and operators are data, never executable host expressions. */
'use strict';
const assert=require('node:assert/strict');
const {develop,signal,words,quantize,T}=require('./genome_colonies.cjs');
const frozen=require('./results/genome_colonies.json');
const {min,max}=Math;
const SUM=32,DIFF=33,PRODUCT=34,NEG=35,EMIT=36;
const names={32:'mean',33:'difference',34:'multiply',35:'negate',36:'emit'};
const patterns={sign:'10001',relation:'11101',other:'01011'};
const symbol=x=>x<32?(x&16?'-':'+')+'t'+(x&15):names[x];
function splice(locus,mask){
  if(!/^[01]+$/.test(mask)||mask.length!==locus.length)throw Error('invalid mask');
  return locus.filter((_,i)=>mask[i]==='1');
}
function translate(code){
  const taps=[];
  let fold=null,negative=false;
  for(const op of code.slice(0,-1)){
    if(!Number.isInteger(op)||op<0||negative)throw Error('invalid instruction');
    if(op<32 && (op&15)<T && taps.length<2 && !fold)
      taps.push({at:op&15,sign:op&16?-1:1});
    else if([SUM,DIFF,PRODUCT].includes(op)&&taps.length===2&&!fold)fold=op;
    else if(op===NEG)negative=true;
    else throw Error('bad splice');
  }
  if(code.at(-1)!==EMIT || taps.length!==(fold?2:1))throw Error('incomplete transcript');
  return {taps,fold,negative};
}
function execute(program,samples){
  if(program.taps.some((_,i)=>samples[i]===undefined))return 0;
  let [x,y]=samples;
  if(program.fold===SUM)x=(x+y)/2;
  if(program.fold===DIFF)x=(x-y)/2;
  if(program.fold===PRODUCT)x*=y;
  return program.negative?-x:x;
}
class Port{
  constructor(){this.last=-Infinity;this.clear()}
  clear(){this.program=null;this.samples=[];this.until=-Infinity}
  install(code,until){
    const program=translate(code);
    this.clear();this.program=program;this.until=until;
  }
  expire(now){if(now>=this.until)this.clear()}
  step(now,phase,v){
    if(now<=this.last)throw Error('clock must advance');
    this.last=now;
    this.expire(now);
    if(phase===0)this.samples=[];
    if(!this.program)return 0;
    this.program.taps.forEach(({at,sign},i)=>{if(phase===at)this.samples[i]=sign*v});
    return phase===T-1?quantize(execute(this.program,this.samples)):0;
  }
}
// Find a writer outside the founder group using incoming contacts.
// The simulator routes the packet. Sensing and the choice of cue are external.
function route(net){
  const q=[[0]],seen=new Set();
  while(q.length){
    const path=q.shift(),j=path[0];
    if(net.owners[j]!==net.owners[0])return path;
    if(seen.has(j))continue;
    seen.add(j);
    for(const e of net.nodes[j].inputs)q.push([e.from,...path]);
  }
  throw Error('No delivery path');
}
function channel(net,path,packet,blocked=false){
  // Pipeline one six-bit symbol per tick. The first is a five-bit cell ID
  // in a six-bit frame. Transport uses the same delay as the chosen contact.
  let flight=0;
  for(let i=1;i<path.length;i++){
    const edge=net.nodes[path[i]].inputs.find(e=>e.from===path[i-1]);
    if(!edge)throw Error('Broken route');
    flight+=edge.delay;
  }
  const end=path.at(-1),arrival=flight+packet.length-1;
  const port=new Port(),buffer=[];
  for(let t=0;t<=arrival;t++){
    if(t<flight||blocked)continue;
    const token=packet[t-flight];
    if(!Number.isInteger(token)||token<0||token>=64)throw Error('Invalid frame');
    buffer.push(token);
    if(token===EMIT && buffer[0]===end){
      port.install(buffer.slice(1),arrival+1+T);
      buffer.length=0;
    }
  }
  return {port,arrival,flight,bits:6*packet.length};
}
function transmit(net,path,code,opt={}){
  return channel(net,path,[opt.address??0,...code],opt.blocked);
}
function report(delivery,trace){
  let y=0;
  for(let t=0;t<T;t++)y=delivery.port.step(delivery.arrival+1+t,t,trace[t]);
  return y;
}
function colony(seed){
  const l=frozen.lines.find(x=>x.seed===seed&&!x.noCopy);
  assert(l,'unknown lineage');
  return develop(l.best.g);
}
// Only the two requested functions enter selection. No #72 read ticks imported.
function fit(net){
  const rows=frozen.training.flatMap(scene=>words.map(([a,b])=>({
    a,rel:a*b,z:signal(net,[a,b],scene)})));
  let best=null,odd=-Infinity;
  for(let i=0;i<T;i++)for(let j=0;j<T;j++)for(const p of [0,16])for(const q of [0,16])
    for(const op of [SUM,DIFF,PRODUCT]){
      const locus=[i+p,j+q,op,NEG,EMIT];
      const programs=[patterns.sign,patterns.relation].map(m=>translate(splice(locus,m)));
      let worst=1,sum=0;
      for(const row of rows)for(const [k,target] of [[0,row.a],[1,row.rel]]){
        const prog=programs[k],samples=prog.taps.map(t=>t.sign*row.z[t.at]);
        const margin=execute(prog,samples)*target;
        worst=min(worst,margin);sum+=margin;
      }
      const score=.7*worst+.3*sum/(rows.length*2);
      if(op!==PRODUCT)odd=max(odd,score);
      if(!best||score>best.score)best={score,worst,locus,assembly:locus.map(symbol)};
    }
  return {...best,bestLinearScore:odd};
}
if(require.main===module){
  const lines=[11,29,47].map(seed=>{
    const net=colony(seed);
    return {seed,path:route(net),...fit(net)};
  });
  console.log(lines);
  require('node:fs').writeFileSync(process.argv[2],JSON.stringify({patterns,lines},null,2)+'\n',{flag:'wx'});
}
module.exports={colony,fit,route,transmit,report,Port,translate,execute,splice,patterns,symbol};
