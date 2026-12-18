// Lab-only multirate version of docs/kraken/free.js Cortex for rhythm-v1.
import {Cortex} from '../docs/kraken/free.js';
import {progress,sensitivity} from '../docs/kraken/curiosity.js';
import {update} from '../docs/kraken/forecast.js';
import {reinforce,effective,acclimate} from '../docs/kraken/reward.js';
import {transmit,deform} from '../docs/kraken/material.js';
import {mantle} from '../docs/kraken/mantle.js';
import {echo,credit,grow} from '../docs/kraken/rhythm.js';

export const cases={
  original:{}, physics1:{ms:1}, fast:{q:2}, ticks:{q:2,ticks:true,lag:1},
  selfTicks:{q:2,self:true}, short:{q:2,lag:1}, long:{q:2,lag:4},
  dense:{q:2,dense:true}, narrow:{q:2,dense:true,narrow:true},
  denseSlow:{q:2,dense:true,lag:4}, cut:{q:2,cut:true}
};
// One exponential material substep, 10 ms at q=2.
function substep(m,x,dt){
  m.bend+=-Math.expm1(-dt/.08)*(Math.min(1,Math.max(-1,m.rest+.75*x))-m.bend);
  const a=m.bend-m.rest;
  m.rest=Math.min(.35,Math.max(-.35,m.rest+
    -Math.expm1(-dt/.4)*Math.abs(x)*Math.sign(a)*Math.max(0,Math.abs(a)-.3)));
}
export class Clock extends Cortex {
  constructor(nodes,g,c){
    super(nodes,g);
    this.c=c;
    this.q=c.q??1;
    this.lag=c.lag??this.q;
    if(c.dense){
      this.mid=new Cortex(nodes,g).lobes;
      this.mid.forEach((l,i)=>l.rhythm=l.rhythm.map((_,j)=>grow(g.rhythm.seed,256+32*i+j)));
    }
    for(const l of this.ring)while(l.history.length<3*Math.max(c.stretch??1,this.q))l.history.push(Array(32).fill(0));
  }
  get ring(){return this.mid?this.lobes.flatMap((l,i)=>[l,this.mid[i]]):this.lobes;}
  step(s){
    const g=this.plasticity,c=this.c,q=this.q,ring=this.ring,n=ring.length;
    const raw=this.lobes.map((l,i)=>[...s.touch[i],...s.angle[i],...s.speed[i],
      s.eye[i],s.turn,s.hunger,s.effort,s.depletion,s.curiosity,s.pressure[i],s.shadow[i]]);
    const attention=this.lobes.map((l,i)=>{
      if(!g.curiosity)return s.curiosity;
      const level=l.interest.level;
      progress(l,raw[i],g.curiosity);
      return sensitivity(s.curiosity,level,g.curiosity);
    });
    const pred=update(this.lobes,raw,g,this.cut);
    const drive=this.lobes.map((l,i)=>this.nodes.map(({id,sense})=>{
      const error=raw[i][id]-l.expected[id];
      l.expected[id]+=.025*error;
      return sense*(.45*raw[i][id]+attention[i]*(error-pred[i][id]));
    }));
    const input=this.mid?drive.flatMap((a,i)=>[a,a.map((v,j)=>(v+drive[(i+1)%8][j])/2)]):drive;
    const history=(l,d)=>[l.history[d-1],l.history[2*d-1],l.history[3*d-1]];
    const d=c.ticks?1:c.allLong?c.stretch:q,old=ring.map(l=>history(l,q));
    this.frames=[];
    let out;
    for(let t=1;t<=q;t++){
      const next=ring.map((l,i)=>{
        const h=history(l,d),self=c.self?history(l,1):c.stretch?history(l,c.stretch):h;
        const near=(k,delay)=>ring[(i+k+n)%n].history[delay-1];
        const a=near(-1,this.mid?this.lag/2:this.lag),b=near(1,this.mid?this.lag/2:this.lag);
        const u=near(-2,this.lag),v=near(2,this.lag);
        return this.nodes.map(({id,hold,gain,inputs})=>{
          let sum=0;
          for(let k=0;k<inputs.length;k++){
            const e=inputs[k];
            sum+=(e.weight+l.contacts[id][k].change)*h[e.delay-1][e.from]*transmit(l,e.from,g.material,this.cut);
          }
          const side=c.cut?0:this.mid&&!c.narrow?.045*(a[id]+b[id]+u[id]+v[id]):.09*(a[id]+b[id]);
          const extra=echo(l.rhythm[id],self,id,g.rhythm,this.cut);
          return Math.tanh(hold*h[0][id]+gain*sum+side+extra+input[i][id]);
        });
      });
      if(t===q){
        const level=effective(this.reward,g.satisfaction,this.cut.bypass);
        if(g.satisfaction)acclimate(this.reward,g.satisfaction);
        ring.forEach((l,i)=>reinforce({contacts:l.contacts,history:old[i]},this.nodes,next[i],g.reward,level,false));
      }
      this.frames.push(next);
      ring.forEach((l,i)=>{l.history.pop();l.history.unshift(next[i]);});
      if(t===q)out=mantle(this.lobes,s,g.mantle,this.cut,g.material);
      ring.forEach((l,i)=>l.material.forEach((m,j)=>{
        const x=next[i][j];
        if(q===1)deform(m,x);else substep(m,x,.02/q);
        if(t===q)credit(l.rhythm[j],x,m,g.rhythm,this.cut);
      }));
    }
    return out;
  }
}
