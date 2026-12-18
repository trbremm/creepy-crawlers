// Hyperboloid frame (point, forward, sideways). A fork rotates the frame,
// then translates one geodesic unit. Its emitters stay in the parent frame.
import {tissue} from './voice.mjs';

const mix=(a,b,x,y)=>a.map((v,i)=>x*v+y*b[i]);
function move([p,f,s],theta,d,flat){
  const u=mix(f,s,Math.cos(theta),Math.sin(theta));
  const v=mix(s,f,Math.cos(theta),-Math.sin(theta));
  if(flat) return [mix(p,u,1,d),u,v];
  return [mix(p,u,Math.cosh(d),Math.sinh(d)),mix(p,u,Math.sinh(d),Math.cosh(d)),v];
}
function distance(a,b,flat){
  return flat ? Math.hypot(a[1]-b[1],a[2]-b[2])
    : Math.acosh(Math.max(1,a[0]*b[0]-a[1]*b[1]-a[2]*b[2]));
}

// Local rotary encoder. Three pads sense interference power. No leaf ID.
// The encoder is supplied, using the current hinge displacement as input.
export function readHead(angle,mode){
  if(!mode || mode==='fixed') return 0;
  if(mode==='direct') return angle;
  const common=mode==='common'?1.73:0;
  const a=16*angle+common;
  const b=17*angle+common+(mode==='slip'?.2:0);
  let best=-1, position=0;
  for(const pad of [0,-.2,.2]){
    const x=mode==='reverse'?b:a, y=mode==='reverse'?a:b;
    const gain=mode==='single'?0:1;
    const re=Math.cos(x)+gain*Math.cos(y-pad);
    const im=Math.sin(x)+gain*Math.sin(y-pad);
    const power=(re*re+im*im)/4;
    if(power>best){best=power; position=pad;}
  }
  return position;
}

// The emitter has no child address. Every grown nonroot site can receive.
// The structural parent is used to position tissue, never to deliver a pulse.
export function geometry(nodes,c,cut={}){
  const base=[[1,0,0],[0,1,0],[0,0,1]];
  const frames=[cut.turn ? move(base,cut.turn,0,false):base], links=[];
  const flat=!!cut.flat;
  for(let i=1;i<nodes.length;i++){
    const {parent,side}=nodes[i], b=cut.straight?0:nodes[parent].angle;
    frames.push(move(frames[parent],side*c.angle+b,c.step,flat));
  }
  for(const [i,n] of nodes.entries()){
    if(!n.children) continue;
    const offset=readHead(cut.straight?0:n.angle,cut.reader??c.reader);
    links[i]=[1,-1].map(side=>{
      const socket=move(frames[i],side*c.angle+offset,c.reach,flat)[0];
      // Forward cone excludes the emitting parent and backward receivers.
      const tip=move(frames[i],side*c.angle+offset,c.reach+.12,flat)[0];
      let best=c.radius, target=-1;
      for(let j=1;j<nodes.length;j++){
        if(j===i) continue;
        const d=distance(socket,frames[j][0],flat);
        if(d>=best) continue;
        const t=distance(tip,frames[j][0],flat);
        const cosine=flat ? (d*d+.12**2-t*t)/(.24*d)
          : (Math.cosh(d)*Math.cosh(.12)-Math.cosh(t))/(Math.sinh(d)*Math.sinh(.12));
        if(cosine>=Math.cos(c.cone*Math.PI/180)){best=d; target=j;}
      }
      return target;
    });
  }
  return links;
}

export function develop(board,saved,opts={}){
  const {gene:g,tissue:mesh,sites,receptors,motors,growth:c}=board;
  const aff=tissue({...mesh,substeps:g.clock}), eff=tissue({...mesh,substeps:g.output_ticks});
  const drive=motors.map(i=>100+i), exits=motors.map(i=>150+i);
  const state=saved?structuredClone(saved):{rng:g.seed,nodes:[],births:[],steps:0};
  const nodes=state.nodes;
  function draw(){
    state.rng=(Math.imul(state.rng,1664525)+1013904223)>>>0;
    return state.rng/4294967296;
  }
  function bud(parent,side,weights){
    return {parent,side,angle:0,rest:0,count:0,mean:[0,0,0,0],m2:[0,0,0,0],
      weights:weights?.slice()??motors.map((_,k)=>(k<4?g.initial_probe:g.initial_report)+g.initial*(2*draw()-1))};
  }
  if(!saved) nodes.push(bud(-1,0));
  const crossing=c.crossing ? makeCrossing(c,opts) : null;
  const regulator=c.gland?regulate(state,c.gland,opts):null;
  let cue=-1;
  let lesson=0;
  const episodes=state.episodes??[];
  let links, last=null, held=receptors.map(()=>0);
  function divide(i,k,threshold){
    const n=nodes[i];
    n.axis=k; n.threshold=threshold; n.children=[nodes.length,nodes.length+1];
    nodes.push(bud(i,1,n.weights),bud(i,-1,n.weights));
    episodes.push(lesson);
    state.births.push([state.steps,i,k,threshold]);
    links=null;
  }
  if(opts.fixed && !saved){
    for(let i=0;i<c.forks;i++){
      const depth=Math.floor(Math.log2(i+1));
      divide(i,depth%4,depth<4?.5:1.5);
    }
  }
  // Genesis #347 comparison only. Prewire a breadth-first tree at birth.
  // Dormant sites are absent from geometric routing until their donor tick.
  if(opts.dormant && !saved){
    if(opts.fixed || opts.root || opts.schedule || opts.dormant.length>c.forks)
      throw Error('incompatible dormant comparison');
    state.reserve=Array.from({length:c.forks},(_,i)=>[
      bud(i,1,nodes[0].weights),bud(i,-1,nodes[0].weights)]);
  }
  let sham=g.seed;
  function grow(i){
    const n=nodes[i];
    n.count++;
    held.forEach((v,k)=>{
      if(opts.blindGrowth && k===cue) v=opts.keepOpening?1.5:0;
      const d=v-n.mean[k];
      n.mean[k]+=d/n.count;
      n.m2[k]+=d*(v-n.mean[k]);
    });
    if(opts.root || state.births.length>=c.forks) return;
    if(opts.dormant){
      const j=state.births.length;
      if(state.steps!==opts.dormant[j]) return;
      const parent=nodes[j], depth=Math.floor(Math.log2(j+1));
      parent.axis=depth%4;
      parent.threshold=depth<4?.5:1.5;
      parent.children=[nodes.length,nodes.length+1];
      for(const child of state.reserve[j]){
        child.weights=parent.weights.slice();
        nodes.push(child);
      }
      state.reserve[j]=null;
      state.births.push([state.steps,j,parent.axis,parent.threshold]);
      episodes.push(lesson);
      links=null;
      return;
    }
    if(opts.schedule){
      while((opts.byLesson?lesson:state.steps)===opts.schedule[state.births.length]){
        const tips=nodes.map((v,j)=>v.children?-1:j).filter(j=>j>=0 && j!==i);
        sham=(Math.imul(sham,1664525)+1013904223)>>>0;
        const j=tips.length?tips[sham%tips.length]:i;
        const [, ,k,t]=opts.donors[state.births.length];
        divide(j,k,t);
      }
    }else if(!n.children && n.count>=c.yield_count){
      const max=Math.max(...n.m2);
      if(max/n.count>=c.spread) divide(i,n.m2.indexOf(max),n.mean[n.m2.indexOf(max)]);
    }
  }
  function route(teach){
    if(!links || (teach && state.steps%c.rebuild===0)) links=geometry(nodes,c,opts);
    let i=0;
    for(let t=0;t<nodes.length;t++){
      const n=nodes[i];
      if(!n.children) break;
      const side=Number(held[n.axis]>=n.threshold);
      const next=links[i][side];
      if(teach && !opts.straight){
        const torque=next<0?0:1-2*side;
        n.angle+=.45*(n.rest+c.load*torque-n.angle);
        const strain=n.angle-n.rest;
        n.rest=Math.max(-.24,Math.min(.24,n.rest+.055*Math.sign(strain)*Math.max(0,Math.abs(strain)-.02)));
      }
      if(next<0) break;
      i=next;
    }
    return i;
  }
  function update(target){
    const {i,a,load}=last;
    nodes[i].weights[a]+=(a<4?g.probe_rate:g.verdict_rate)*(target-load);
  }
  return {
    observe(port,before,after){
      if(!crossing || last || cue!==-1) throw Error('unexpected observation');
      cue=port;
      const v=receptors.map(()=>0);
      const raw=crossing(port,before,after);
      v[port]=1+(regulator?regulator.read(port,raw):raw);
      held[port]=aff.pulse(receptors,v,sites)[port]/(mesh.damping*mesh.axial**4);
    },
    choose(allowed,teach){
      const i=route(teach);
      const loads=eff.pulse(drive,nodes[i].weights,exits).map(x=>x/(mesh.damping*mesh.axial**2));
      let action=allowed.reduce((a,b)=>loads[a]>=loads[b]?a:b);
      if(teach && last) update(loads[action]-last.price);
      if(teach && draw()<g.exploration) action=allowed[Math.floor(draw()*allowed.length)];
      if(regulator && !last) regulator.tag(action);
      last={i,a:action,load:loads[action]};
      if(teach){state.steps++; grow(i);}
      return {action};
    },
    sense(value,price,cut){
      const v=receptors.map(()=>0);
      v[last.a]=cut.deaf?0:1+value;
      held[last.a]=aff.pulse(receptors,v,sites)[last.a]/(mesh.damping*mesh.axial**4);
      last.price=price;
    },
    finish(reward,teach){
      if(teach){
        if(regulator) regulator.release(reward);
        update(reward); lesson++;
      }
      held.fill(0); last=null; cue=-1;
    },
    save(){return structuredClone({...state,episodes});}
  };
}

// Two depth-two hyperbolic input trees terminate at shared receptor slots.
// Their leaf registration is supplied. No target or action enters this layer.
function makeCrossing(c,opts){
  const tree=Array.from({length:7},(_,i)=>({angle:0,parent:Math.floor((i-1)/2),
    side:i%2?1:-1,children:i<3?[2*i+1,2*i+2]:null}));
  function paths(turn){
    const links=geometry(tree,c,{turn});
    const power=[1,0,0,0,0,0,0];
    for(let i=0;i<3;i++) for(const j of links[i]) if(j>=0) power[j]+=power[i];
    return power.slice(3);
  }
  const first=paths(0);
  const second=c.crossing==='shared'?first:paths(c.crossing==='parallel'?0:Math.PI/2);
  return (port,a,b)=>{
    const x=first[port]*(opts.cutFirst?0:1);
    const y=second[port]*(opts.cutSecond||c.crossing==='single'?0:1);
    if(c.crossing==='direct') return (1+Math.cos(b-a))/2;
    const u=x*Math.cos(a)+y*Math.cos(b),v=x*Math.sin(a)+y*Math.sin(b);
    return (u*u+v*v)/4;
  };
}

// Local outcome estimates are attached to a receptor and the attempted motor.
// Only the final payment returns. The field has no access to the useful move.
function regulate(state,g,opts){
  const cells=state.cells??=Array.from({length:4},()=>({
    fluid:0,open:false,visits:0,exposure:0,changes:[],motors:{}
  }));
  let port,bin,action,gain;
  return {
    read(k,x){
      port=k; bin=Number(x>.5);
      const source=cells[opts.cross?k^2:k];
      gain=opts.gain??Number(source.open);
      return .5+gain*(x-.5);
    },
    tag(a){ action=a; },
    release(reward){
      const cell=cells[port];
      cell.visits++; cell.exposure+=gain;
      const m=cell.motors[action]??={mean:[.5,.5],n:[0,0]};
      m.n[bin]++;
      m.mean[bin]+=g.rate*(reward-m.mean[bin]);
      const estimates=Object.values(cell.motors).filter(v=>Math.min(...v.n)>=g.warm);
      if(!estimates.length) return;
      const signal=estimates.reduce((s,v)=>s+Math.abs(v.mean[0]-v.mean[1]),0)/estimates.length;
      let level;
      if(opts.opponent){
        // Two local rectified traces. Their sum obeys the single-field recurrence.
        const traces=cell.traces??=[0,0];
        for(let i=0;i<2;i++){
          const drive=estimates.reduce((s,v)=>s+Math.max(0,v.mean[i]-v.mean[1-i]),0)/estimates.length;
          traces[i]+=g.decay*(drive-traces[i]);
        }
        level=traces[0]+traces[1];
      }else{
        cell.fluid+=(opts.instant?1:g.decay)*(signal-cell.fluid);
        level=cell.fluid;
      }
      const next=level>(cell.open?g.low:g.high);
      if(next!==cell.open) cell.changes.push([cell.visits,Number(next)]);
      cell.open=next;
    }
  };
}
