// The same bounded prediction synapse at motor terminals and new branches.
// Evidence arrives after eligibility. No desired action or target path.
export const plan=Object.freeze({
  forecast:'receptor>forecast>innovation', recurrent:'contact>reward>sum',
  torque:'torque>speed>torque', suck:'suck>touch>suck',
  jet:'jet>effort>jet', steer:'steer>turn>steer',
  branch:'site>local-input>site'
});
export function validate(g){
  if(g?.format!=='kraken-local-1'||Object.keys(g).sort().join()!=='format,ports,rate,span'||
     !g.ports||Object.keys(g.ports).length!==Object.keys(plan).length||
     !Object.keys(plan).every(k=>g.ports[k]===plan[k])||
     !(Number.isFinite(g.rate)&&g.rate>0&&g.rate<=.2&&Number.isFinite(g.span)&&g.span>0&&g.span<=.25))
    throw Error('Every question needs local evidence and a writable return');
  return g;
}
export function site(){
  return {weight:0,trace:0,writes:0};
}
export function apply(p,input,evidence,g,freeze){
  const before=p.weight;
  if(!freeze){
    const err=Math.tanh(evidence)-p.weight*p.trace;
    p.weight=Math.max(-1,Math.min(1,p.weight+g.rate*err*p.trace/(.04+p.trace*p.trace)));
    if(p.weight!==before)p.writes++;
  }
  p.trace=Math.tanh(input);
  return input*(1+g.span*p.weight);
}

export class Returns {
  constructor(g){
    this.g=validate(g);
    this.state={arms:Array.from({length:8},()=>({torque:Array.from({length:8},site),
      suck:Array.from({length:8},site),branches:{}})),jet:site(),steer:site()};
  }
  check(brain){
    validate(this.g);
    const ok=p=>p&&Number.isFinite(p.weight)&&Math.abs(p.weight)<=1&&
      Number.isFinite(p.trace)&&Math.abs(p.trace)<=1&&Number.isSafeInteger(p.writes)&&p.writes>=0;
    const g=brain.plasticity;
    if(!brain.arbor||!(g.rate>0&&g.expression>0&&g.reward?.rate>0&&g.reward.limit>0&&g.reward.trace>0)||
       brain.lobes.length!==8||brain.nodes.length!==32||this.state.arms.length!==8||
       !ok(this.state.jet)||!ok(this.state.steer))throw Error('Missing writable organ');
    const all=[this.state.jet,this.state.steer];
    brain.lobes.forEach((l,i)=>{
      const arm=this.state.arms[i], lane=brain.arbor.state.lanes[i];
      if(!arm||!lane||arm.torque.length!==8||arm.suck.length!==8||
         !arm.torque.every(ok)||!arm.suck.every(ok))throw Error('Missing motor return');
      all.push(...arm.torque,...arm.suck);
      for(const {id,inputs} of brain.nodes){
        const p=l.learn[id], contacts=l.contacts[id];
        if(!p||p.weights.length!==g.depth+2||p.trace.length!==p.weights.length||
           contacts.length!==inputs.length||!contacts.every(c=>Number.isFinite(c.change)&&Number.isFinite(c.trace)))
          throw Error('Missing local prediction or reward connection');
        all.push(p,...contacts);
      }
      for(const j of [1,2,4,5,7,8]){
        const p=arm.branches[j];
        if(lane.on[j]?!ok(p):p!==undefined)throw Error('Orphan growth site');
        if(p)all.push(p);
      }
    });
    if(new Set(all).size!==all.length)throw Error('Aliased question sites');
  }
  grow(brain,oldCount){
    const a=brain.arbor.state;
    if(a.births.length===oldCount)return;
    const [,i,j]=a.births.at(-1);
    this.state.arms[i].branches[j]=site();
    this.check(brain);
  }
  branch(i,j,value,source,freeze){
    return apply(this.state.arms[i].branches[j],value,source,this.g,freeze);
  }
  motor(cmd,s,freeze){
    const g=this.g;
    this.state.arms.forEach((arm,i)=>{
      for(let k=0;k<8;k++){
        cmd.torque[i][k]=Math.max(-.24,Math.min(.24,
          apply(arm.torque[k],cmd.torque[i][k],s.speed[i][k],g,freeze)));
        cmd.suck[i][k]=Math.min(1,apply(arm.suck[k],cmd.suck[i][k],s.touch[i][k],g,freeze));
      }
    });
    cmd.jet=Math.min(1,apply(this.state.jet,cmd.jet,s.effort,g,freeze));
    cmd.steer=apply(this.state.steer,cmd.steer,s.turn,g,freeze);
    return cmd;
  }
  counts(){
    const a=this.state.arms;
    const branches=a.flatMap(row=>Object.values(row.branches));
    const motors=a.flatMap(row=>[...row.torque,...row.suck]);
    return [branches,motors,[this.state.jet,this.state.steer]].map(group=>
      [group.length,group.filter(p=>p.writes>0).length,group.reduce((n,p)=>n+p.writes,0)]);
  }
}
