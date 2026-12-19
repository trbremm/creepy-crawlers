// Physical environment. No phase or object labels enter the brain.
import {blank,tide,samplePlume} from './plume.mjs';
import {angles} from '../docs/kraken/free.js';
export const names=['Birth','Exploration','Linked stems','Dusk','Reversal'];
export const span=125,end=span*10;
export const homes=angles.map((a,i)=>{
  const theta=a+(i%2?.17:-.17),r=1.14+.15*(i%3);
  return [r*Math.cos(theta),r*Math.sin(theta)];
});
const {sin,cos,hypot}=Math;
export class Garden {
  constructor(kind){this.kind=kind}
  model(xml){
    let n=0;
    return xml.replace(/size=".055" mass=".1" contype="2" conaffinity="1" friction="1 .01 .001"/g,()=>{
      const i=n++;
      return 'size=".055" mass="'+(i>=6?1.6:.1)+'" contype="2" conaffinity="1" friction="'+(i%2?1.7:.25)+' .01 .001"';
    });
  }
  setup(sea){
    homes.forEach((p,i)=>sea.place(i,p));
    sea.mj.mj_forward(sea.m,sea.d);
    if(sea.plasticity.nest.scent){
      this.plume=blank();
      for(let j=0;j<90;j++)this.plume=tide(this.plume,[0,0],sea.food.slice(0,2));
    }
    if(sea.d.ncon)throw Error('Objects must start clear');
  }
  illuminate(sea,s){
    const t=sea.t,stage=Math.floor(t/span)%5,age=t%span;
    const k=this.kind,quiet=k==='quiet',wild=k==='chaotic',common=k==='common';
    const scale=quiet?.16:wild?1.9:1;
    const fade=stage===3?Math.max(.015,1-age/40):1;
    const shelter=1-.85*Math.exp(-((sea.center[0]+.9)**2+sea.center[1]**2)/.36);
    const flash=t%25<6&&!(this.omit&&t>=this.omit&&t<this.omit+6);
    this.light=(common?1:scale)*fade*shelter*(flash?1.25:.72);
    if(stage===0&&!common)this.light*=.45;
    const a=wild?t*.47+sin(t*.19):t*.037;
    this.flow=(common?.38:scale*[.03,.32,.5,.32,.65][stage])*fade*shelter;
    this.current=[this.flow*cos(a),this.flow*sin(a)];
    this.stiff=stage===4&&!quiet;
    this.linked=(stage===2||common)&&!quiet;
    s.eye=s.eye.map(v=>this.dark?0:v*this.light);
    if(this.plume)samplePlume(sea,this,s);
  }
  forces(sea){
    const {qpos:q,qvel:v,qfrc_applied:f,xfrc_applied:b}=sea.d;
    f.fill(0);
    // Relative drag in an imposed tide. Loose particles exchange momentum
    // with the mantle through a short-range, dissipative wake approximation.
    for(let d=0;d<2;d++)f[d]=3*(this.current[d]-v[d]);
    for(const arm of sea.ids)for(const id of arm){
      b[6*id]+=.13*this.current[0];b[6*id+2]+=.13*this.current[1];
    }
    for(let i=0;i<8;i++){
      const index=67+2*i;
      const r=hypot(q[index]-q[0],q[index+1]-q[1]);
      const spring=i<2?0:i<4?(this.stiff?30:1.4):i<6?1:(this.stiff?.2:9);
      for(let d=0;d<2;d++){
        const j=index+d,drag=.24*(v[d]-v[j])/(1+3*r*r);
        f[j]=drag+.25*(this.current[d]-v[j])+spring*(homes[i][d]-q[j]);
        f[d]-=drag;
      }
    }
    if(this.linked){
      const x=q[77]-q[75],z=q[78]-q[76],r=hypot(x,z);
      const force=7*(r-.87)/Math.max(.001,r);
      f[75]+=force*x;f[76]+=force*z;f[77]-=force*x;f[78]-=force*z;
    }
  }
  digest(sea){
    // Only the two mobile particles are nutritious. No recycling at a phase boundary.
    sea.food.slice(0,2).forEach(([x,z],i)=>{
      const r=hypot(x-sea.center[0],z-sea.center[1]);
      if(r<.28){
        sea.meals++;sea.energy=Math.min(1,sea.energy+.18);sea.gut=Math.min(1,sea.gut+.3);
      }
      if(r<.28||r>5)sea.place(i,[2.8*cos(sea.t*.07+i),2.8*sin(sea.t*.07+i)]);
    });
  }
}
