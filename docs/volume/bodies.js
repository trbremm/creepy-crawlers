// Same runner in the notebook and in Node. No clock or world access inside grow().
(function(root){
'use strict';
const {cell,bud,spec}=typeof module==='object'
  ? {...require('../../volumes/genome_buds.cjs'),spec:require('../../volumes/body_ports.json')}
  : root.BodyKernel;
const {sin,cos,hypot,tanh,PI,max,min,abs}=Math;
const clip=(v,lo=0,hi=1)=>max(lo,min(hi,v));
const range=name=>spec.signed.includes(name.split('.')[0])?spec.signed_range:spec.default_range;
const zeros=names=>Object.fromEntries(names.map(n=>[n,0]));
// Columns have a sensory trunk and a motor daughter. Coefficients select
// only docked neighbours by relative position. Each motor tap reads one daughter.
const strip={step:1,sweep:-PI/2,fork:PI/2,shift:-PI/2,sibling:PI/2,
  hunger:0,wire:2,affinity:0,heading:PI/2,phase:PI/2};
const designs={
  ciliate:[
    {sense:{'touch.front':1.6},bias:.424,local:-2.2,right:1.55,out:{beat:1}},
    {sense:{'touch.rear':1.6},local:1,out:{}}
  ],
  polyp:['oral','middle','basal'].map(site=>({
    sense:{['touch.'+site]:1.8},local:1.4,left:.64,right:.64,spread:.24,
    out:{['shorten.'+site]:1}
  })),
  flatworm:[
    {sense:{'light.left':1.6},local:-1.4,right:1.4,out:{'pull.left':1}},
    {sense:{'light.right':1.6},local:-1.4,left:1.4,out:{'pull.right':1}},
    {sense:{},bias:.85,left:.24,out:{glide:1}}
  ],
  larva:[
    {sense:{'odor.head':1.5},bias:.04,local:.65,right:-.65,retain:1.12,feedback:-.48,
      memory:1.05,out:{'pull.left':1,'pull.right':-1}},
    {sense:{head_angle:1},bias:.9,left:-.54,local:.18,out:{crawl:1}}
  ],
  nematode:Array.from({length:5},(_,i)=>i===0?
    {sense:{ingestion:1},bias:.58,local:-.3,out:{pump:1}}:
    {sense:{['bend.'+(i-1)]:-.18,...(i===1?{'touch.front':1.4}:i===4?{'touch.rear':-1.4}:{})},
     bias:i===1?.06:0,local:1.05,feedback:i===1?-.52:0,retain:i===1?1.1:0,
     memory:i===1?1.04:.32,prior:i===1?-.11:1.15,
     out:{['dorsal.'+(i-1)]:1,['ventral.'+(i-1)]:-1}})
};
function grow(kind,options={}){
  const genes=options.genes||designs[kind], g={...strip,...options.growth};
  const {inputs,outputs}=spec.profiles[kind];
  const cells=[cell(g,0,-1,0,0,g.heading,g.phase,2)];
  // First child loses fertility. Second inherits the founder phase.
  // The embryo has a fixed length budget and replenishes each fertile cell.
  for(let i=0;i<cells.length&&!options.founder;i++){
    const c=cells[i];
    if(c.send<.9||c.x>genes.length-.5) continue;
    c.e=2;
    const births=c.x<genes.length-1.5?2:1;
    for(let k=0;k<births&&cells.length<2*genes.length;k++) bud(g,c,cells,cells.length);
  }
  const sites=cells.map(c=>{
    const i=Math.round(c.x), motor=c.y>.5, gene=genes[i];
    if(!gene) throw Error('Growth outside body');
    const links=c.incoming.map(src=>{
      const dx=Math.round(src.x)-i;
      const weight=motor?(src.y>.5?(dx===-1?gene.prior:0):
        dx===0?gene.local:dx<0?gene.left:gene.right):
        (src.y>.5?(dx===0?gene.feedback:0):gene.spread);
      return {src,weight:weight||0};
    }).filter(e=>e.weight);
    return {c,i,motor,gene,links};
  });
  const bound=motor=>sites.filter(s=>s.motor===motor).flatMap(s=>Object.keys(motor?s.gene.out:s.gene.sense));
  if(!options.founder) for(const [keys,actual] of [[inputs,bound(false)],[outputs,bound(true)]]){
    if(keys.length!==actual.length||keys.some(k=>!actual.includes(k))) throw Error('Socket mismatch '+kind);
  }
  function step(senses){
    for(const key of inputs){
      const v=senses[key];
      if(!Number.isFinite(v)||v!==clip(v,...range(key))) throw RangeError(key);
    }
    const drives=zeros(outputs);
    const bend=globalThis.HyperBench?.sites(cells,cells.map(c=>c.signal),
      ()=>cells.map(c=>({x:c.x*.32,y:c.y*.32,z:0})));
    for(const {c,motor,gene,links} of sites){
      let z=motor?(gene.bias||0):0;
      z+=c.signal*((motor?gene.memory:gene.retain)||0);
      if(!motor&&!options.blind) for(const [key,w] of Object.entries(gene.sense)) z+=senses[key]*w;
      if(!options.mute) for(const {src,weight} of links) z+=weight*src.signal;
      c.next=tanh(z+(bend?.[c.id]??0));
      if(motor) for(const [key,w] of Object.entries(gene.out)) drives[key]+=w*c.next;
    }
    for(const c of cells)c.signal=c.next;
    for(const key of outputs)drives[key]=clip(drives[key],...range(key));
    return drives;
  }
  return {cells,sites,step};
}
const W=720,H=372;
function create(kind,options={}){
  const profile=spec.profiles[kind], brain=grow(kind,options);
  const b={x:330,y:186,h:0,angle:0,bend:[0,0,0,0],short:[0,0,0],intake:0,meal:0,phase:0};
  const cue={x:470,y:103,on:kind==='larva'||kind==='flatworm'};
  const sim={kind,b,brain,profile,cue,t:0,raw:zeros(profile.outputs),drive:zeros(profile.outputs)};
  // Coordinates use screen y down. Positive joint angle turns to anatomical left.
  const along=(p,a,r)=>[p[0]+cos(a)*r,p[1]+sin(a)*r];
  function shape(){
    const center=[b.x,b.y];
    if(kind==='polyp'){
      const nodes=[[360,317]];
      for(let i=2;i>=0;i--) nodes.unshift(along(nodes[0],-PI/2,74-42*b.short[i]));
      return nodes;
    }
    if(kind==='nematode'){
      const nodes=[center];
      let a=b.h+PI;
      for(const v of b.bend){a+=v*.64;nodes.push(along(nodes.at(-1),a,32))}
      return nodes;
    }
    const axis=b.h-b.angle;
    return [along(center,axis,kind==='ciliate'?65:56),center,along(center,b.h,-65)];
  }
  function sense(){
    const p=shape(), tip=p[0], s=zeros(profile.inputs);
    const dist=q=>hypot(cue.x-q[0],cue.y-q[1]);
    const press=q=>{
      // The visible part of a crossing body can be tapped on either edge.
      const dx=abs(cue.x-q[0])%W,dy=abs(cue.y-q[1])%H;
      return cue.on?clip(1-hypot(min(dx,W-dx),min(dy,H-dy))/48):0;
    };
    if(kind==='polyp'){
      profile.inputs.forEach((key,i)=>s[key]=press([360,(p[i][1]+p[i+1][1])/2]));
    }else if(kind==='flatworm'){
      for(const [side,sign] of [['left',-1],['right',1]]){
        const a=b.h+sign*PI/4, eye=along(tip,b.h+sign*PI/2,12);
        const dx=cue.x-eye[0],dy=cue.y-eye[1],d=hypot(dx,dy);
        s['light.'+side]=cue.on?clip((dx*cos(a)+dy*sin(a))/max(1,d)/(1+(d/230)**2)):0;
      }
    }else if(kind==='larva'){
      s['odor.head']=cue.on?1/(1+(dist(tip)/120)**2):0;
      s.head_angle=b.angle;
    }else{
      s['touch.front']=press(tip);s['touch.rear']=press(p.at(-1));
      if(kind==='nematode'){
        b.bend.forEach((v,i)=>s['bend.'+i]=v);
        s.ingestion=b.intake;
      }
    }
    return s;
  }
  function move(m){
    let speed=0;
    if(kind==='ciliate'){speed=3.1*m.beat;b.phase+=.55*m.beat}
    if(kind==='polyp'){
      profile.outputs.forEach((k,i)=>b.short[i]+=.21*(m[k]-b.short[i]));
    }
    if(kind==='flatworm'||kind==='larva'){
      const pull=m['pull.left']-m['pull.right'];
      b.angle+=.22*(pull-b.angle);
      const rate=m.crawl??m.glide;
      b.phase+=rate*.38;
      b.h-=b.angle*.092;
      speed=rate*(kind==='larva'?1.65+.6*sin(b.phase):1.85);
    }
    if(kind==='nematode'){
      const old=b.bend;
      b.bend=old.map((v,i)=>v+.38*(m['dorsal.'+i]-m['ventral.'+i]-v));
      // Signed area swept by successive bends. Holding a curved pose gives no thrust.
      for(let i=1;i<4;i++)speed+=2.6*(old[i-1]*b.bend[i]-old[i]*b.bend[i-1]);
      b.h-=b.bend[0]*.036;
      b.phase+=m.pump*.7;
      b.intake=cue.on&&hypot(cue.x-b.x,cue.y-b.y)<24?m.pump*(.5+.5*sin(b.phase)):0;
      b.meal+=b.intake;
    }
    b.x+=speed*cos(b.h);b.y+=speed*sin(b.h);
    // Periodic arena, wrapping the body origin. Cues remain fixed on the board.
    b.x=(b.x+W)%W;b.y=(b.y+H)%H;
  }
  function tick(){
    sim.before=sense();
    sim.raw=brain.step(sim.before);
    sim.drive=options.motorCut?zeros(profile.outputs):{...sim.raw};
    move(sim.drive);
    sim.after=sense();sim.t++;
    return sim;
  }
  return Object.assign(sim,{tick,sense,shape});
}
const api={create,grow,designs,spec,range,W,H};
if(typeof module==='object')module.exports=api;else root.Bodies=api;
})(globalThis);

