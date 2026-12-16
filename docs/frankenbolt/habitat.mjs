import {createTwin} from '../sphero/twin.mjs';
import {birth,sense} from './tissue.mjs';

export function random(seed){
  let x=seed>>>0;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
export const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
export function habitat(board,seed,rest,drag=.24,size=10){
  const world=createTwin({parameters:{width:size,height:size,observeEvery:20,rollingDrag:drag},start:[size/2,size/2]});
  const brain=birth(board,seed,rest);
  let obs=world.observe(),held=0,light=0,action;
  function tick({lamp=60,noise=0,shadow,depth=0,grip=false,brake=false}={},cut={}){
    const d=shadow?distance(obs.position,shadow):Infinity;
    const shade=Math.min(1,Math.max(0,(.25-d)/.11));
    light=Math.max(0,lamp*(1-depth*shade)+noise);
    const caught=grip&&d<.11;
    if(caught||brake) held=5;
    action=sense(board,brain,{light,velocity:obs.velocity,acceleration:obs.acceleration},.1,cut);
    const restrained=held>0;
    obs=world.interval(action,{restrained},20);
    if(held) held--;
    return {position:obs.position,light,action,caught,restrained,clearance:d};
  }
  return {brain,tick,position:()=>obs.position};
}

// The training apparatus imposes a brief brake independent of position.
// Each block has one dimming and one brake. Unpaired onset is independent.
export function childhood(board,seed,paired,delay=10,cut={},record){
  const rng=random(seed*7919), home=habitat(board,seed);
  let doses=0,restrictions=0;
  for(let trial=0;trial<16;trial++){
    const onset=10+Math.floor(rng()*26), independent=5+Math.floor(rng()*48);
    const stop=paired?onset+delay:independent;
    let shadow;
    for(let t=0;t<62;t++){
      if(t===onset) shadow=home.position();
      const age=t-onset;
      const frame=home.tick({lamp:60,noise:rng()-.5,shadow,
        depth:age>=0&&age<5?.65:0,brake:t===stop},cut);
      if(frame.restrained) restrictions++;
      doses+=home.brain.dose;
      if(record) record(frame,home.brain,trial);
    }
  }
  return {brain:home.brain,doses,restrictions,shadows:16};
}

export function probe(board,seed,rest,room,kind='hand',record){
  const rng=random(seed*883+room);
  const home=habitat(board,seed,rest,[.35,.55,.8,1.1][room]);
  const lamp=44+room*12, onset=10+Math.floor(rng()*9);
  let centre,frame,atStart;
  for(let t=0;t<=onset+12;t++){
    if(t===onset){ centre=home.position(); atStart=home.brain.cost; }
    const age=t-onset;
    const drop=age<0||kind==='clear'?0:kind==='slow'?.6*age/12:.55+.035*room;
    const global=kind!=='hand'&&kind!=='sham';
    frame=home.tick({lamp:global?lamp*(1-drop):lamp,noise:2*(rng()-.5),shadow:centre,
      depth:global?0:drop,grip:age===12&&kind==='hand'}, {freeze:true});
    if(record) record(frame,home.brain,age);
  }
  return {clear:Number(frame.clearance>=.11),metres:frame.clearance,
          effort:home.brain.cost-atStart,caught:frame.caught};
}
