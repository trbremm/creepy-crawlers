'use strict';
// One circular buffer per active predictor. A fraction of its returning
// signal crosses the seam again. Zero feedback is the ordinary delay control.
(function(root){
  const V=typeof module==='undefined'?root.Vibration:require('./vibration.js');
  const zero=[0,0,0], dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  class Ring{
    constructor(d,sign,feedback,gain=0){
      Object.assign(this,{d,sign,feedback,gain,loss:0});
      this.cells=Array(d).fill(zero);
      this.i=0;
    }
    echo(){return this.cells[this.i].map(v=>this.sign*v);}
    forecast(){return this.echo().map(v=>v*this.gain);}
    push(x){
      const e=this.echo();
      this.cells[this.i]=x.map((v,j)=>v+this.feedback*e[j]);
      this.i=(this.i+1)%this.d;
    }
  }
  function fit(frame,feedback){
    let best=null;
    for(let d=1;d<=16;d++)for(const sign of [-1,1]){
      const r=new Ring(d,sign,feedback);
      let xx=0,xy=0,yy=0;
      for(const [i,y] of frame.entries()){
        const x=r.echo();
        if(i){xx+=dot(x,x);xy+=dot(x,y);yy+=dot(y,y);}
        r.push(y);
      }
      const gain=Math.max(0,Math.min(1,xy/(xx+1e-12)));
      const loss=(yy-2*gain*xy+gain*gain*xx)/(yy+1e-12);
      if(!best||loss<best.loss)best={d,sign,gain,loss};
    }
    return best;
  }
  function weights(rings,uniform){
    const w=rings.map(r=>uniform?1:Math.exp(-Math.min(60,4*r.loss)));
    const total=w.reduce((a,b)=>a+b,0);
    return w.map(v=>v/total);
  }
  function run(x,quiet,options={}){
    const {feedback=.2,uniform=false,late=false,freeze=Infinity}=options;
    const floor=quiet.reduce((s,v)=>s+V.energy(v),0)/quiet.length;
    const gate=Math.max(1e-10,64*floor);
    const rings=[],events=[],pred=[],mix=[];
    let active=null,scale=0;
    for(let t=0;t<x.length;t++){
      const ws=weights(rings,uniform);
      const forecasts=rings.map(r=>r.forecast());
      const p=zero.map((_,j)=>ws.reduce((s,w,k)=>s+w*forecasts[k][j],0));
      pred.push(p);mix.push(ws);
      const y=x[t], power=V.energy(y);
      if(!active&&power>gate){
        active={start:t,losses:rings.map(()=>0),raw:0,weights:ws};
        scale=power;
      }
      for(const r of rings)r.push(y);
      if(!active)continue;
      const age=t-active.start;
      if(age){
        scale=.8*scale+.2*power;
        active.raw+=power;
        rings.forEach((r,k)=>{
          const err=V.energy(V.sub(y,forecasts[k]));
          active.losses[k]+=err;
          r.loss=.9*r.loss+.1*Math.min(6,err/(scale+floor+1e-12));
        });
      }
      if(age===35){
        const best=fit(x.slice(active.start,t+1),feedback);
        const previous=Math.min(active.raw,...active.losses);
        if(events.length<freeze&&rings.length<6&&active.raw>70*floor&&
            best.loss*active.raw<previous-.1*active.raw&&
            !rings.some(r=>r.d===best.d&&r.sign===best.sign)){
          const r=new Ring(best.d+Number(late),best.sign,feedback,best.gain);
          r.loss=best.loss;
          rings.push(r);
          active.grew=r.d*r.sign;
        }
        active.after=weights(rings,uniform);
        events.push(active);active=null;
      }
    }
    return {events,pred,mix,rings:rings.map(({d,sign,gain})=>({d,sign,gain}))};
  }
  const api={run,Ring};
  if(typeof module!=='undefined')module.exports=api;
  else root.LoopTrust=api;
})(globalThis);
