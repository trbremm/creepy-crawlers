/* node volumes/genome_colonies.cjs new-freeze.json
   Development and selection. No colony identifier is read by the neural rule. */
'use strict';
const fs=require('node:fs');
const {random}=require('./genome_foragers.cjs');
const {sin,cos,PI,abs,max,min,tanh,hypot}=Math;
const N=32,T=12,threshold=.08;
const fields=[[2.9,.35,1.15],[-2.65,-.75,-1.3]];
const grammar={
  bud:{stride:[.72,1.55],yaw:PI,turn:PI,pitch:PI,twist:PI,phase:PI,step:PI,
    branch:PI,priority:PI},
  copy:{mature:[4,6.99],distance:[1.65,3.35],yaw:PI,pitch:[-1.15,1.15],
    next:PI,tilt:PI,mark:PI},
  dock:{reach:[1.35,2.9],match:PI,polarity:PI,lag:PI},
  fire:{gain:[1.4,6],sense:[.6,3],hold:[-.9,.9],tune:PI}
};
function vary(r,base){
  const gene={};
  for(const [op,ranges] of Object.entries(grammar)){
    const row=gene[op]={};
    for(const [k,b] of Object.entries(ranges)){
      const [lo,hi]=Array.isArray(b)?b:[-b,b];
      if(!base||r()<.009)row[k]=lo+(hi-lo)*r();
      else row[k]=max(lo,min(hi,base[op][k]+(r()<.14 ? .14*(hi-lo)*(r()+r()-1) : 0)));
    }
  }
  return gene;
}
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const vector=(r,a,b)=>[r*cos(a)*cos(b),r*sin(a)*cos(b),r*sin(b)];
const distance=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
function link(g,a,b){
  const d=distance(a.p,b.p),delta=a.phase-b.phase;
  if(d>g.reach*(.8+.28*cos(delta+g.match)))return;
  b.inputs.push({from:a.id,weight:cos(a.phase+b.phase+g.polarity),
    delay:1+Math.floor(1.499*(1+sin(delta+g.lag)))});
}
function cell(id,p,phase){
  return {id,p,phase,age:0,children:0,inputs:[]};
}
// Copy every cell and its developmental state. Remap local endpoints.
// An external neighbour is not part of the reproductive unit.
function duplicate(parent,shift,first){
  const ids=new Map(parent.cells.map((c,i)=>[c.id,first+i]));
  return parent.cells.map(c=>({...c,id:ids.get(c.id),p:add(c.p,shift),
    inputs:c.inputs.filter(e=>ids.has(e.from)).map(e=>({...e,from:ids.get(e.from)}))}));
}
function develop(g,opt={}){
  const b=g.bud,d=g.copy;
  const cells=[cell(0,[0,0,0],b.phase)];
  const groups=[{cells:[cells[0]],fuel:N-1,mark:0,axis:d.yaw,elevation:d.pitch}];
  const events=[];
  function install(newborn){
    for(const c of newborn)for(const o of cells){
      link(g.dock,c,o);link(g.dock,o,c);
    }
    cells.push(...newborn);
    if(opt.stage)opt.stage(cells.length);
  }
  // Each living population gets one developmental turn per round.
  for(let round=1;groups.some(q=>q.fuel);round++){
    for(const q of groups.slice()){
      if(!q.fuel) continue;
      const n=q.cells.length;
      for(const c of q.cells)c.age++;
      if(!opt.noCopy && n>=Math.floor(d.mature) && q.fuel>=n+4){
        const shift=vector(d.distance,q.axis,q.elevation);
        const newborn=duplicate(q,shift,cells.length);
        const fuel=Math.floor((q.fuel-n)/2);
        q.fuel-=n+fuel;
        if(opt.audit)opt.audit(q.cells,newborn,shift);
        const daughter={cells:newborn,fuel,mark:q.mark+(opt.unmarked?0:d.mark),
          axis:q.axis+d.next+d.mark,elevation:q.elevation+d.tilt};
        events.push({round,source:groups.indexOf(q),daughter:groups.length,
          original:q.cells.map(c=>c.id),copy:newborn.map(c=>c.id),shift,
          internal:newborn.reduce((s,c)=>s+c.inputs.length,0)});
        q.axis+=d.next;q.elevation-=d.tilt;
        install(newborn);groups.push(daughter);
        continue;
      }
      // A local race for the next growth token. Congested buds lose priority.
      let root=null,best=-Infinity;
      for(const c of q.cells){
        const bid=cos(c.phase+b.priority+q.mark)-.38*c.children+.015*c.age;
        if(bid>best){best=bid;root=c}
      }
      const yaw=b.yaw+b.turn*n+q.mark+root.phase;
      const pitch=1.35*sin(b.pitch+b.twist*n+q.mark+root.children);
      const child=cell(cells.length,add(root.p,vector(b.stride,yaw,pitch)),
        root.phase+b.step+b.branch*root.children+q.mark);
      root.children++;q.fuel--;
      install([child]);q.cells.push(child);
    }
  }
  if(cells.length!==N)throw Error('Growth budget did not balance');
  const owners=[],marks=[];
  groups.forEach((q,i)=>q.cells.forEach(c=>{owners[c.id]=i;marks[c.id]=q.mark}));
  const nodes=cells.map(c=>{
    const f=g.fire, tune=cos(c.phase+marks[c.id]+f.tune);
    return {...c,sense:f.sense*tune,hold:f.hold*sin(c.phase+marks[c.id]),
      gain:f.gain/max(1,c.inputs.length)};
  });
  return {nodes,owners,events,groups:groups.map(q=>({ids:q.cells.map(c=>c.id),mark:q.mark})),
    links:nodes.reduce((s,c)=>s+c.inputs.length,0)};
}
const words=[[-1,-1],[-1,1],[1,-1],[1,1]];
function signal(net,word,scene,cut={}){
  const history=new Float64Array(T*N);
  const points=scene.points;
  for(const c of net.nodes){
    const p=c.p;
    let v=0;
    for(let i=0;i<2;i++){
      const r=distance(p,points[i]);
      v+=word[i]*scene.amp[i]*max(0,1-r/1.65);
    }
    history[c.id]=tanh(c.sense*v);
  }
  const out=[history[0]];
  for(let t=1;t<T;t++){
    const bend=cut.material?.sites(net,history.subarray((t-1)*N,t*N),
      ()=>net.nodes.slice().sort((a,b)=>a.id-b.id).map(({p:[x,y,z]})=>({x,y,z})));
    for(const c of net.nodes){
      let sum=0;
      for(const e of c.inputs){
        const k=t-(cut.sync?1:e.delay);
        if(k<0)continue;
        const source=net.owners[e.from],external=source!==net.owners[c.id];
        if(external && (cut.cross||cut.out===source))continue;
        const tape=external && source===cut.replace ? cut.tape : history;
        sum+=tape[k*N+e.from]*e.weight;
      }
      let drive=c.hold*history[(t-1)*N+c.id]+c.gain*sum;
      // Optional second flash, with the same receptive field as at birth.
      const pulse=scene.pulse;
      if(pulse && pulse.tick===t)
        drive+=c.sense*pulse.value*max(0,1-distance(c.p,pulse.point)/1.65);
      history[t*N+c.id]=tanh(drive+.1*(bend?.[c.id]??0));
    }
    out.push(history[t*N]);
  }
  if(cut.record)cut.record.history=history;
  return out;
}
const quantize=x=>x>threshold?1:x< -threshold?-1:0;
const training=[[1,1],[.65,1.35],[1.35,.65],[.7,.7]].map(amp=>({amp,points:fields}));
function grade(g,noCopy){
  const net=develop(g,{noCopy});
  // Odd response makes the two negated inputs redundant during selection only.
  const rows=training.flatMap(s=>words.slice(0,2).map(w=>({w,y:signal(net,w,s)})));
  const read=[0,1].map(i=>{
    let best={score:-Infinity};
    for(let t=1;t<T;t++)for(const sign of [-1,1]){
      let low=1,avg=0;
      for(const r of rows){
        const v=sign*r.w[i]*r.y[t];
        low=min(low,v);avg+=v/rows.length;
      }
      const score=.7*low+.3*avg;
      if(score>best.score)best={score,t,sign};
    }
    return best;
  });
  return {g,read,score:read[0].score+read[1].score-.00012*net.links-.001*N,
    links:net.links,groups:net.groups.length};
}
function evolve(seed,noCopy){
  const r=random(seed);
  let pop=Array.from({length:48},()=>vary(r));
  const curve=[];
  for(let gen=0;gen<50;gen++){
    const ranked=pop.map(g=>grade(g,noCopy)).sort((a,b)=>b.score-a.score);
    curve.push(ranked[0].score);
    if(gen===49)return {seed,noCopy,curve,best:ranked[0]};
    pop=ranked.map((a,i)=>i<4?a.g:vary(r,ranked[Math.floor(8*r())].g));
  }
}
if(require.main===module){
  const lines=[];
  for(const seed of [11,29,47])for(const noCopy of [false,true]){
    const l=evolve(seed,noCopy);lines.push(l);
    console.log(seed,noCopy,l.best.groups,l.best.links,l.best.read);
  }
  fs.writeFileSync(process.argv[2],JSON.stringify({grammar,fields,training,threshold,lines},null,2)+'\n',{flag:'wx'});
}
module.exports={duplicate,develop,fields,signal,words,quantize,grade,threshold,T,N,vary};
