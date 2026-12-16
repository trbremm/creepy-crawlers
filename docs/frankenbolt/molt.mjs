import {habitat,random,distance} from './habitat.mjs';

// A local constitutive law, fixed for the second runtime. No schedule or task input.
// Bud perpendicular to the parent using the closest third neighbour as a reference.
export function sprout(board,state,k){
  const xyz=board.geometry.xyz, [i,j,len]=board.bonds[k];
  const a=xyz[i], b=xyz[j], mid=a.map((v,d)=>(v+b[d])/2);
  const axis=b.map((v,d)=>(v-a[d])/len);
  let nearest=Infinity, normal;
  for(let m=0;m<xyz.length;m++){
    if(m===i||m===j)continue;
    const delta=xyz[m].map((v,d)=>v-mid[d]);
    const projection=delta.reduce((sum,v,d)=>sum+v*axis[d],0);
    const across=delta.map((v,d)=>v-projection*axis[d]);
    const r=Math.hypot(...across);
    if(r>1e-8 && Math.hypot(...delta)<nearest){
      nearest=Math.hypot(...delta);
      normal=across.map(v=>v/r);
    }
  }
  if(!normal)throw Error('Degenerate tissue');
  const tip=mid.map((v,d)=>v-normal[d]*len*.5);
  const node=xyz.length;
  xyz.push(tip);
  const span=m=>Math.hypot(...xyz[m].map((v,d)=>v-tip[d]));
  board.bonds.push([i,node,span(i)],[node,j,span(j)]);
  for(const name of ['rest','strain','tag'])state[name].push(0,0);
  return {parent:k,node,tip,ends:[i,j]};
}

export function moltingHome(base,seed,saved,mode='local',drag=.24,size=30){
  const board={...base,bonds:base.bonds.slice(),geometry:{...base.geometry,xyz:base.geometry.xyz.slice()}};
  const home=habitat(board,seed,null,drag,size), s=home.brain;
  const full=board.bonds;
  let event=null, ticks=0;
  if(saved?.event){
    event=saved.event;
    if(event.node!=null)sprout(board,s,event.parent);
  }
  if(saved?.brain)Object.assign(s,structuredClone(saved.brain));
  if(s.rest.length!==board.bonds.length)throw Error('Incomplete anatomy');
  function tick(world,cut={}){
    // Auxiliary mechanical nodes participate in local exchange only. The original
    // motor cloud still has exactly 48 recurrent sites and reads its original ports.
    while(s.activity.length<board.geometry.xyz.length)s.activity.push(0);
    // Uncommitted buds receive a copy of the local input but cannot load the
    // old field. Their first retained change opens the join on the next tick.
    const incubating=!event?.immediate&&event?.node!=null&&s.rest.at(-1)===0&&s.rest.at(-2)===0;
    if(incubating)board.bonds=base.bonds;
    const frame=home.tick(world,cut);
    if(incubating){
      board.bonds=full;
      const p=board.material;
      const exchange=1-Math.exp(-.1*p.diffusion);
      for(let k=base.bonds.length;k<full.length;k++){
        const excess=Math.max(0,s.tag[k]-p.yield_strain);
        if(!cut.freeze)s.rest[k]=Math.min(.06,p.plasticity*.1*s.dose*excess);
        s.strain[k]=exchange*s.strain[event.parent];
        s.tag[k]=Math.max(s.tag[k]*Math.exp(-.1/board.body.tag),s.strain[k]);
      }
    }
    ticks++;
    if(!event&&!cut.freeze&&mode!=='fixed'){
      const k=typeof mode==='function'?mode(s):s.rest.findIndex(v=>v>=.06);
      if(k>=0){
        const before=structuredClone(s);
        let change={parent:k};
        if(mode==='clear')s.rest[k]=0;
        else change=sprout(board,s,mode==='displaced'?(k+Math.floor(base.bonds.length/2))%base.bonds.length:k);
        event={...change,immediate:mode==='immediate',trigger:k,tick:ticks,before,after:structuredClone(s)};
      }
    }
    return frame;
  }
  return {tick,board,brain:s,position:home.position,get event(){return event;},
    save:()=>({brain:structuredClone(s),event:structuredClone(event)})};
}

export function lesson(seed){
  const rng=random(seed*7919+191);
  let onset;
  return function stimulus(t,extended=false){
    const step=t%62;
    if(!step)onset=10+Math.floor(rng()*26);
    const age=step-onset;
    return {noise:rng()-.5,depth:age>=0&&age<(extended?16:5) ? .65 : 0,
            begin:age===0,brake:age===10};
  };
}

export function encounter(home,input,target){
  const {begin,noise,depth,brake}=input;
  if(begin)target.centre=home.position();
  return home.tick({shadow:target.centre,depth,brake,noise});
}

export function assay(base,seed,saved,room,quiet=false,clear=false){
  const rng=random(seed*883+room);
  const home=moltingHome(base,seed,{event:saved.event,brain:{rest:saved.brain.rest}},'fixed',
                          [.35,.55,.8,1.1][room],10);
  const onset=10+Math.floor(rng()*9);
  let shadow;
  for(let t=0;t<onset+12;t++){
    if(t===onset)shadow=home.position();
    home.tick({lamp:44+room*12,noise:quiet?0:2*(rng()-.5),shadow,
      depth:clear?0:.55+.035*room},{freeze:true});
  }
  return distance(home.position(),shadow);
}
