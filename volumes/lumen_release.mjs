import {develop as parent} from './spark_ii1.mjs';

const pair = v => Array.isArray(v) && v.length===2 && v.every(Number.isFinite);

export function develop(board,saved){
  // Keep the original module byte-stable for its archived source audit.
  const {recoil,...base}=saved??{};
  const core=parent(board,saved?base:undefined);
  const g=board.recoil,n=board.inquiry.directions;
  const axes=Array.from({length:n},(_,i)=>{
    const a=2*Math.PI*i/n;
    return [Math.cos(a),Math.sin(a)];
  });
  let trace=Array(n).fill(0),last=null,t=null;
  if(saved){
    if(!Array.isArray(recoil?.trace)||recoil.trace.length!==n||
       !recoil.trace.every(v=>Number.isFinite(v)&&v>=0&&v<=1)||
       !(recoil.last===null||pair(recoil.last))||recoil.t!==base.alignment.t)
      throw Error('Invalid recoil memory');
    ({trace,last,t}=structuredClone(recoil));
  }
  return {
    dream:core.dream,
    save:()=>({...core.save(),recoil:structuredClone({trace,last,t})}),
    sense(p,cut={}){
      const o=core.sense(p,cut),dt=p.t-t;
      const v=p.ports?.velocity,r=p.ports?.applied_roll;
      const sensed=!cut.disconnected&&cut.sensor!=='velocity'&&pair(v);
      const drive=sensed&&pair(r)&&cut.sensor!=='applied_roll'&&last&&dt>0&&dt<=.4;
      if(!cut.freeze&&!cut.noWrite&&!cut.disconnected){
        const a=Math.exp(-dt/board.alignment.tau);
        // Each fibre compares its expected return with sensed velocity.
        // A shared short trace survives a change of place address.
        // Only positive movement along a delivered roll releases the old trace.
        // Leave the new deficit write unchanged, including at a hard stop.
        const effort=drive?Math.hypot(...r):0;
        const forward=effort?Math.max(0,(v[0]*r[0]+v[1]*r[1])/effort):0;
        const ratio=forward/(board.body.drive*board.release.halfSpeed);
        const release=cut.noRelease?0:
          board.release.fraction*(1-o.inquiry.external)*ratio**4/(1+ratio**4);
        trace=axes.map(([x,y],i)=>{
          const project=w=>x*w[0]+y*w[1];
          const deficit=drive&&project(r)>0?
            (a*project(last)+(1-a)*project(r)-project(v))/board.body.drive:0;
          const moving=drive?Math.hypot(...v)/board.body.drive:0;
          const weight=g.quiet?1/(1+(moving/.3)**4):1;
          const input=weight*(1-o.inquiry.external)*Math.tanh(Math.max(0,deficit))**2;
          const near=(trace[(i+n-1)%n]+trace[(i+1)%n])/2;
          const old=g.retention*trace[i]+g.spread*(near-trace[i]);
          return (1-release)*old+(1-g.retention)*input;
        });
      }
      last=sensed?v.slice():null;t=p.t;
      if(cut.muteRecoil||!sensed)return o;
      let u=Math.cos(o.heading),w=Math.sin(o.heading);
      axes.forEach(([x,y],i)=>{
        const load=2*g.strength*trace[i]/n;
        u-=load*x;w-=load*y;
      });
      const heading=Math.atan2(w,u);
      return {...o,heading,actions:{...o.actions,roll:[o.speed,heading]}};
    }
  };
}
