import {Garden,homes} from './garden.mjs';
import {blank,tide,samplePlume} from './plume.mjs';
import {Sea,angles} from './free.js';

const {cos,sin,hypot}=Math;
export const foods=[0,1,8,9,10,11],radius=4.35;
export const phases=['First light','Foraging tide','Tangled stems','Night water','Turning tide'];
export const cove=[-2.45,1.35];
const polar=(r,a)=>[r*cos(a),r*sin(a)];
export const anchors=[...homes,...Array.from({length:4},(_,i)=>polar(2.45,.9+i*1.57)),
  ...Array.from({length:4},(_,i)=>polar(3.35,.2+i*1.57)),
  ...Array.from({length:12},(_,i)=>polar(3.87-.34*(i%3),1.03+Math.floor(i/3)*1.57))];
export const types=anchors.map((_,i)=>foods.includes(i)?'food':i>=16||i>=2&&i<=5?'stem':'rock');
export const size=i=>i<8?.055:i<12?.078:i<16?.24:.095;
const link=(q,f,i,j,rest,k)=>{
  const a=67+2*i,b=67+2*j,x=q[b]-q[a],y=q[b+1]-q[a+1],r=hypot(x,y);
  const g=k*(r-rest)/Math.max(r,.001);
  f[a]+=g*x;f[a+1]+=g*y;f[b]-=g*x;f[b+1]-=g*y;
};
export class Lagoon extends Garden{
  constructor(kind='rich'){
    super(kind);
    this.settings={current:1,sun:1,source:1,scarce:false,phase:-1};
    this.stream=0;this.next=0;this.dwell={};this.scentDrops=[];
    this.phase=0;this.current=[0,0];this.light=1;this.shelter=1;
  }
  model(xml){
    const extra=anchors.slice(8).map((_,j)=>{
      const i=j+8;
      return '<body name="pool'+i+'"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 0 1"/>'+
        '<geom type="sphere" size="'+size(i)+'" mass="'+(i<12?.13:i<16?4:.16)+'" friction="'+(i%2?.35:1.55)+' .01 .001" contype="2" conaffinity="1"/></body>';
    });
    return super.model(xml).replace('</worldbody>',extra.join('')+'</worldbody>');
  }
  points(sea){
    const q=sea.d.qpos;
    return anchors.map((_,i)=>[q[67+2*i],q[68+2*i]]);
  }
  setup(sea){
    anchors.forEach((p,i)=>sea.place(i,p));
    sea.mj.mj_forward(sea.m,sea.d);
    this.plume=blank();
    for(let i=0;i<90;i++)this.plume=tide(this.plume,[0,0],this.sources(sea));
  }
  sources(sea){
    const all=this.points(sea);
    return foods.map(i=>all[i]).filter(p=>hypot(...p)<5).concat(this.scentDrops.map(d=>d.p));
  }
  put(sea,i,p){
    const m=Math.max(1,hypot(...p)/(radius-.12));
    sea.place(i,p.map(x=>x/m));
    delete this.dwell[i];
    sea.mj.mj_forward(sea.m,sea.d);
  }
  feed(sea,p){this.put(sea,foods[this.next++%foods.length],p)}
  illuminate(sea,s){
    const {settings:o}=this,t=sea.t,age=t%350;
    const phase=this.phase=o.phase<0?Math.floor(t/350)%5:o.phase;
    const quiet=this.kind==='quiet',wild=this.kind==='chaotic';
    const fade=phase===3?Math.max(.018,1-age/80):1;
    const [x,y]=sea.center;
    const cover=this.shelter=1-.93*Math.exp(-((x-cove[0])**2+(y-cove[1])**2)/.85);
    this.light=o.sun*cover*fade*(phase===0?.48:1)*(quiet?.4:1)*(.88+.12*cos(t*.14));
    this.flow=o.current*cover*(quiet?.25:wild?1.6:1)*[.09,.49,.39,.07,.63][phase];
    const a=phase===4?Math.PI+t*.013:wild?t*.15+sin(t*.19):t*.013;
    this.current=[this.flow*cos(a),this.flow*sin(a)];
    this.stiff=phase===4;
    this.linked=phase===2;
    const objects=this.points(sea);
    s.eye=angles.map(theta=>this.light*objects.reduce((v,[u,w],i)=>{
      if(hypot(u,w)>5)return v;
      const r=hypot(u-x,w-y),b=Math.atan2(w-y,u-x)-sea.d.qpos[2]-theta;
      return v+(i<12?1:.38)*Math.max(0,cos(b))**12/(1+r*r);
    },0));
    this.noSource=!o.source;
    samplePlume(sea,this,s);
    this.scentDrops=this.scentDrops.filter(d=>--d.life>0);
  }
  forces(sea,j){
    super.forces(sea,j);
    const {qpos:q,qvel:v,qfrc_applied:f}=sea.d;
    // Soft bank, tethers and relative drag. Arms are free to cross the bank.
    function bank(n,r,k){
      const d=hypot(q[n],q[n+1]);
      if(d>r)for(let a=n;a<=n+1;a++)f[a]-=k*((d-r)*q[a]/d+.12*v[a]);
    }
    bank(0,radius-1.05,46);
    for(let i=0;i<anchors.length;i++){
      const n=67+2*i;
      if(this.dwell[i]>sea.t){
        f[n]=f[n+1]=0;continue;
      }
      bank(n,radius-size(i),9);
      if(i<8)continue;
      const k=i<12?0:i<16?(this.stiff?.8:16):i%3===1?10:1;
      const r=hypot(q[n]-q[0],q[n+1]-q[1]);
      for(let d=0;d<2;d++){
        const w=.38*(v[d]-v[n+d])/(1+3*r*r);
        f[n+d]+=w+.37*(this.current[d]-v[n+d])+k*(anchors[i][d]-q[n+d]);
        f[d]-=w;
      }
      if(i>=16&&i%3!==1)link(q,f,i-1,i,.34,this.stiff?42:9);
    }
  }
  digest(sea){
    for(const i of foods){
      if(this.dwell[i]){
        if(sea.t>=this.dwell[i])this.put(sea,i,polar(3.5,++this.stream*2.4));
        continue;
      }
      const q=sea.d.qpos,n=67+2*i;
      if(hypot(q[n]-q[0],q[n+1]-q[1])<.28){
        sea.meals++;
        sea.energy=Math.min(1,sea.energy+.18);sea.gut=Math.min(1,sea.gut+.3);
        sea.place(i,[10+i,10]);
        this.dwell[i]=sea.t+(this.settings.scarce?850:145);
      }
    }
  }
}
export function grow(mj,seed){
  const pool=new Lagoon(),sea=new Sea(mj,seed.xml,seed.nodes,seed.plasticity,pool);
  sea.drive='arms';pool.setup(sea);
  return sea;
}
export function save(sea){
  const {last,cmd,environment}=sea;
  return {body:sea.save(),extra:structuredClone({last,cmd,environment,cut:sea.brain.cut})};
}
export function restore(sea,story){
  sea.restore(story.body);
  const {last,cmd,environment,cut}=structuredClone(story.extra);
  Object.assign(sea,{last,cmd,environment:Object.assign(new Lagoon(environment.kind),environment)});
  sea.brain.cut=cut;
}
