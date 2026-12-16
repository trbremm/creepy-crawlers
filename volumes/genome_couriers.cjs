/* Each local decision is silence or one of six programs addressed to one of
   two adjacent motor cells. Only the simulator knows the food coordinates. */
'use strict';
const {random,worlds}=require('./genome_foragers.cjs');
const {signal,fields,T}=require('./genome_colonies.cjs');
const {colony,splice,Port}=require('./genome_transcripts.cjs');
const locus=require('./results/genome_transcripts.json').lines.find(l=>l.seed===29).locus;
const masks=['10001','10011','01001','01011','11101','11111'];
const programs=masks.map(m=>splice(locus,m));
const frames=48,stock=12;
const net=colony(29);
const traces=Array.from({length:4},(_,i)=>signal(net,[i&2?1:-1,i&1?1:-1],{points:fields,amp:[1,1]}));
// Memoize all possible 12-tick episodes, including expiry. Receptors are binary.
function read(program,input){
  const port=new Port();
  port.install(programs[program],T);
  let y=0;
  for(let i=0;i<T;i++)y=port.step(i,i,traces[input][i]);
  port.expire(T);
  return y;
}
const table=programs.map((_,k)=>traces.map((_,i)=>read(k,i)));
function writer(g,dx,dy,motion,energy){
  if(energy<=0)return 0;
  const bin=v=>v<-.035?0:v>.035?2:1;
  return g[bin(dx)+3*bin(dy)+9*Number(motion>=0)+18*Number(energy<=stock/2)];
}
function animal(world){
  return {x:0,y:0,v:[0,0],target:world[0].slice(),world,food:0,
    energy:[stock,stock],last:[0,0],t:0};
}
function step(s,genes,opt={},record=null){
  const {x,y,v,target,t}=s;
  function scent(a,b){
    const dx=target[0]-x-a,dy=target[1]-y-b;
    return 1/(1+.045*(dx*dx+dy*dy));
  }
  const input=[],packets=[],action=[0,0];
  for(let w=0;w<2;w++){
    const a=w===0?.25:0,b=w===1?.25:0,c=scent(a,b);
    input.push(2*Number(v[w]>=0)+Number(c>=s.last[w]));
    s.last[w]=c;
    const dx=scent(a+.55,b)-scent(a-.55,b),dy=scent(a,b+.55)-scent(a,b-.55);
    let p=opt.replay?opt.replay[t][w]:writer(genes[w],dx,dy,v[w],s.energy[w]);
    if(opt.regular){
      if(p)s.pending[w]=p;
      p=t%4===0?s.pending[w]:0;
    }
    if(p){
      if(--s.energy[w]<0)throw Error('overdraft');
      const address=opt.route?.[w]??Math.floor((p-1)/6);
      const code=opt.code?.[w]??((p-1)%6);
      p=1+6*address+code;
    }
    packets.push(p);
  }
  for(const p of packets)if(p&&!opt.block){
    const dst=Math.floor((p-1)/6),k=(p-1)%6;
    action[dst]+=opt.constant?opt.constant[k]:opt.direct?read(k,input[dst]):table[k][input[dst]];
  }
  const recoil=opt.material?.bank(s,v.map(x=>x/1.6));
  for(let j=0;j<2;j++)v[j]=.69*v[j]+.49*Math.sign(action[j])-.1*(recoil?.[j]??0);
  s.x+=v[0];s.y+=v[1];s.t++;
  const ate=Math.hypot(target[0]-s.x,target[1]-s.y)<.92;
  if(ate){
    const [dx,dy]=s.world[++s.food];
    s.target=[s.x+dx,s.y+dy];
  }
  if(record)record.push({t,x,y,target,input,packets,action,v:v.slice(),energy:s.energy.slice(),ate});
  return packets;
}
function live(g,world,opt={},record=null){
  const s=animal(world);
  if(opt.regular)s.pending=[0,0];
  for(let t=0;t<frames;t++)step(s,g,opt,record);
  return s.food;
}
const score=(g,ws,opt)=>ws.reduce((n,w)=>n+live(g,w,opt),0);
function scenes(seed,n){
  // The maximum stride is below 1.59, so 48 placements suffice.
  const base=worlds(seed,n*4);
  return Array.from({length:n},(_,i)=>base.slice(4*i,4*i+4).flat());
}
function train(seed){
  const r=random(seed),ws=scenes(81000+seed,28),history=[];
  const allele=()=>r()<.32?0:1+Math.floor(12*r());
  let pool=[];
  for(let gen=0;gen<90;gen++){
    const next=pool.slice();
    while(next.length<52){
      const parent=pool.length?pool[Math.floor(r()*pool.length)].g:null;
      const rate=.018+.14*r()**3;
      const g=Array.from({length:2},(_,w)=>Array.from({length:36},(_,i)=>
        !parent||r()<rate?allele():parent[w][i]));
      next.push({g,food:score(g,ws)});
    }
    pool=next.sort((a,b)=>b.food-a.food).slice(0,8);
    history.push(pool[0].food);
  }
  const best=pool[0];
  function fixed(key,n){
    const choices=[];
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){
      const opt={[key]:[i,j]};
      choices.push({opt,food:score(best.g,ws,opt)});
    }
    return choices.sort((a,b)=>b.food-a.food)[0];
  }
  return {seed,...best,history,route:fixed('route',2),code:fixed('code',6)};
}
if(require.main===module){
  const lines=[11,29,47].map(train);
  console.log(lines.map(l=>[l.seed,l.food,l.route,l.code]));
  require('node:fs').writeFileSync(process.argv[2],JSON.stringify({masks,table,lines},null,2)+'\n',{flag:'wx'});
}
module.exports={animal,step,writer,live,scenes,score,frames,stock,masks,table};
