import {smell} from './olfactory.mjs';
import {nest} from './nest.mjs';
import {relay} from './ring.mjs';
import {sampleSkin,readSkin} from './touch_trace.mjs';
import {step as pressureStep} from './pressure_only.mjs';
import {stimulate} from './pressure.js';
import {regulate,launch} from './retention.js';
import {channel,advance} from './routes.js';
import {grow as growRhythm,echo,credit} from './rhythm.js';
import {tissue as materialTissue,deform,transmit} from './material.js';
import {growMantle,mantle} from './mantle.js';
import {progress,sensitivity} from './curiosity.js';
import {organ,sample,contacts,reinforce,effective,acclimate} from './reward.js';
import {tissue,update} from './forecast.js';
// The Ink motor arm, in its original x,z plane. Replace only its fixed base.
// All nine bodies (mantle and eight chains) share one mass matrix.
export const angles = Array.from({length:8}, (_,i) => (i-3.5)*.57);
const slides = '<joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 0 1"/>';
export function model(xml) {
  const links = xml.slice(xml.indexOf('<body name="s0"'),xml.indexOf('<body name="f0"')).trim().replace(/<\/body>$/, '');
  const drives = xml.split('<actuator>')[1].split('</actuator>')[0];
  const copy = (s,i) => s.replace(/(name|joint|body)="/g, '$1="arm'+i+'_');
  return `<mujoco><compiler angle="radian"/>
    <option timestep=".002" gravity="0 0 0" integrator="implicitfast" density="24" viscosity=".015"/>
    <worldbody><body name="mantle">${slides}<joint axis="0 -1 0"/>
    <geom type="ellipsoid" pos="-.32 0 0" size=".54 .23 .32" mass="12" contype="0" conaffinity="0"/>
    ${angles.map((a,i)=>`<body pos="${.22*Math.cos(a)} 0 ${.22*Math.sin(a)}"
      axisangle="0 -1 0 ${a+Math.PI/2}">${copy(links,i)}</body>`).join('')}
    </body>
    ${angles.map((_,i)=>`<body name="food${i}">${slides}
      <geom type="sphere" size=".055" mass=".1" contype="2" conaffinity="1" friction="1 .01 .001"/></body>`).join('')}
    </worldbody><actuator>${angles.map((_,i)=>copy(drives,i)).join('')}</actuator></mujoco>`;
}

const zeros = n => Array(n).fill(0);
export class Cortex {
  constructor(nodes,plasticity=null) {
    this.plasticity=plasticity;
    this.cut={};
    this.nodes = nodes;
    this.lobes = angles.map(()=>({history:[zeros(32),zeros(32),zeros(32)], expected:zeros(32)}));
    if(plasticity?.reward)this.reward=organ();
    if(plasticity?.satisfaction)this.reward.satisfaction=0;
    if(plasticity)for(const l of this.lobes){
      if(this.reward)l.contacts=contacts(nodes);
      if(plasticity.curiosity)l.interest={fast:0,slow:0,level:0};
      if(plasticity.routes)l.channel=channel(plasticity.routes);
      if(plasticity.rhythm)l.rhythm=Array.from({length:32},(_,j)=>growRhythm(plasticity.rhythm.seed,32*this.lobes.indexOf(l)+j));
      if(plasticity.material)l.material=materialTissue();
      if(plasticity.mantle)l.mantle=growMantle();
      l.learn=tissue(plasticity.depth);
      if(plasticity.glands)l.fluid={fast:0,slow:0};
    }
  }
  // Continuous extension of volumes/genome_colonies.cjs signal(). Each cell
  // has an adapting receptor. Homologous cells share weak lateral input.
  step(s) {
    if(this.plasticity?.nest?.scent)s=smell(this,s);
    if(this.plasticity?.nest)s=nest(this,s);
    if(this.plasticity?.ring)s=relay(this,s);
    const inputsByLobe=angles.map((_,i)=>[...s.touch[i], ...s.angle[i], ...s.speed[i],
        s.eye[i], s.turn, s.hunger, s.effort, s.depletion, s.curiosity, s.pressure[i], s.shadow[i]]);
    const internal=this.plasticity?.pressureOrgan?
      stimulate(this.lobes,this.plasticity.pressureOrgan,this.cut):null;
    const organGene=this.plasticity?.curiosity;
    const attention=this.lobes.map((l,i)=>{
      if(!organGene)return s.curiosity;
      const level=this.cut.noInterest?0:(this.cut.interest?.[i]??l.interest.level);
      progress(l,inputsByLobe[i],organGene);
      return sensitivity(s.curiosity,level,organGene);
    });
    const prediction=this.plasticity?update(this.lobes,inputsByLobe,this.plasticity,this.cut):null;
    const next = this.lobes.map(({history,expected},i)=>{
      const raw=inputsByLobe[i];
      const shunt=this.plasticity?.pressureOrgan?.shunt;
      const conductance=!shunt||this.cut.noPressure||this.cut.noShunt?0:
        (this.cut.tonic?.[i]??shunt*Math.abs(this.lobes[i].cavity.gauge));
      const neighbour = j=>this.lobes[(i+j+8)%8].history[0];
      return this.nodes.map(({id,hold,sense,gain,inputs})=>{
        const error = raw[id]-expected[id];
        expected[id] += .025*error;
        let sum = 0;
        for(let k=0;k<inputs.length;k++){
          const e=inputs[k];
          const weight=this.reward?e.weight+this.lobes[i].contacts[id][k].change:e.weight;
          sum+=weight*history[e.delay-1][e.from]*transmit(this.lobes[i],e.from,this.plasticity?.material,this.cut);
        }
        const lateral = s.stem?0:.09*(neighbour(-1)[id]+neighbour(1)[id]);
        const rhythm=this.plasticity?.rhythm;
        const extra=rhythm?echo(this.lobes[i].rhythm[id],history,id,rhythm,this.cut):0;
        return Math.tanh(hold*history[0][id]+gain*sum/(1+conductance)+lateral+extra+
          sense*((internal?.[i]??0)+.45*raw[id]+attention[i]*(prediction?error-prediction[i][id]:error)));
      });
    });
    if(this.reward){
      const level=this.cut.blockReward?0:(this.cut.dose??effective(this.reward,this.plasticity.satisfaction,this.cut.bypass));
      if(this.plasticity.satisfaction)acclimate(this.reward,this.plasticity.satisfaction);
      this.lobes.forEach((l,i)=>reinforce(l,this.nodes,next[i],this.plasticity.reward,level,this.cut.freeze));
    }
    next.forEach((v,i)=>{const h=this.lobes[i].history; h.pop(); h.unshift(v);});
    if(this.plasticity?.mantle){
      const g=this.plasticity.material;
      const route=this.plasticity.routes;
      const illumination=route?.coupled?s.eye.reduce((a,b)=>a+b,0)/8:0;
      let eyes=s.eye;
      if(route){
        const decay=route.retention&&!this.cut.immature?regulate(this.lobes,route,s,illumination,this.cut):null;
        const flow=s.eye.map((v,i)=>advance(this.lobes[i].channel,route,s.pulse??0,v,this.cut.transplant?{...this.cut,gains:this.cut.transplant[i]}:this.cut,illumination,decay));
        if(route.retention?.expect)this.lobes.forEach(({retention:c},i)=>{
          if(c?.launch)launch(c,route.retention.expect,flow[i]);
        });
        const graft=this.plasticity.grove;
        if(graft){
          const {sheet,hold,sensitivity}=graft;
          const h=this.lobes[0].grove??={p:sheet.sites.map(()=>0),terminal:0};
          const ports=(s.pair??[]).map((j,i)=>[sheet.banks[i].leaves[j].port,1]);
          h.p=pressureStep(sheet,h.p,ports);
          h.terminal=hold*h.terminal+h.p[sheet.out];
          const opening=this.cut.blindGrove?0:Math.tanh(sensitivity*h.terminal);
          eyes=s.eye.map((v,i)=>v*(1+Math.sign(angles[i])*opening)/2);
        }else eyes=s.eye.map((v,i)=>v*flow[this.cut.reverseValve?7-i:i]);
      }
      const surf=this.plasticity.surf;
      const touch=surf&&!this.cut.muteSurf?s.touch.map((v,i)=>v.map((x,j)=>
        x+(this.lobes[i].surf?.[surf.bank[j].output]??0))):s.touch;
      const out=mantle(this.lobes,route?{...s,eye:eyes,touch}:s,this.plasticity.mantle,this.cut,g);
      if(g&&!this.cut.rigid&&!this.cut.holdMaterial)this.lobes.forEach(l=>{
        l.material.forEach((m,j)=>{
          const x=l.history[0][j];
          deform(m,x,!this.cut.elasticOnly);
          if(l.rhythm)credit(l.rhythm[j],x,m,this.plasticity.rhythm,this.cut);
        });
      });
      return out;
    }
    // Fixed readout. Opposing motor terminals and left/right funnel fibres.
    const mean = f=>next.reduce((sum,v,i)=>sum+f(v,i),0)/8;
    return {
      torque:next.map(v=>angles.map((_,k)=>.12*(v[k]-v[15-k]))),
      suck:next.map(v=>angles.map((_,k)=>Math.max(0,v[16+k]))),
      jet:mean(v=>Math.abs(v[25]-v[27])/2),
      steer:mean((v,i)=>Math.sign(angles[i])*(v[29]-v[31]))
    };
  }
}

// Quadratic cross-flow resistance at each capsule midpoint. Compute velocities
// from current joint coordinates before each physics step (no stale poses).
// Water removes power drag * |normal speed|^3 plus optional linear * speed^2.
export function crossflow(d,ids,drag,linear=0) {
  const q=d.qpos,v=d.qvel,f=d.xfrc_applied;
  let loss=0;
  for(let i=0;i<8;i++){
    let a=q[2]+angles[i],w=v[2];
    let vx=v[0]-.22*w*Math.sin(a),vz=v[1]+.22*w*Math.cos(a);
    for(let k=0;k<8;k++){
      const j=3+8*i+k,b=6*ids[i][k];
      a-=q[j]; w-=v[j]; // local +y hinges, mantle yaw about -y
      const nx=-Math.sin(a),nz=Math.cos(a);
      const u=vx*nx+vz*nz+.1*w;
      const force=-(linear+drag*Math.abs(u))*u;
      f[b]+=force*nx; f[b+2]+=force*nz;
      loss-=force*u;
      vx+=.2*w*nx; vz+=.2*w*nz;
    }
  }
  return loss;
}

export class Sea {
  constructor(mj, xml, nodes, plasticity=null, environment=null) {
    this.environment=environment;
    this.plasticity=plasticity;
    // Historical research scripts keep their original tank. The toy selects arms.
    this.mj=mj;
    this.m=mj.MjModel.from_xml_string(environment?environment.model(model(xml)):model(xml));
    this.originalDamping=this.m.dof_damping.slice(3,67);
    this.drive='jet';
    this.d=new mj.MjData(this.m);
    this.nodes=nodes;
    this.ids=angles.map((_,i)=>angles.map((_,k)=>mj.mj_name2id(this.m,1,'arm'+i+'_s'+k)));
    this.reset();
  }
  get drive(){return this._drive;}
  set drive(mode){
    if(!['arms','off','jet'].includes(mode))throw Error('Unknown swim mode');
    this._drive=mode;
    for(let i=0;i<64;i++)
      this.m.dof_damping[3+i]=this.originalDamping[i]*(mode==='jet'?1:.25);
  }
  reset() {
    this.mj.mj_resetData(this.m,this.d);
    this.brain=new Cortex(this.nodes,this.plasticity);
    Object.assign(this,{t:0,power:1,energy:.86,gut:.55,curiosity:.55,effort:0,meals:0,hand:null,shadow:null,cmd:null});
    angles.forEach((a,i)=>this.place(i,[2.15*Math.cos(a),2.15*Math.sin(a)]));
    this.mj.mj_forward(this.m,this.d);
  }
  place(i,p) {
    this.d.qpos.set(p,67+2*i);
    this.d.qvel.fill(0,67+2*i,69+2*i);
  }
  point(b) {return [this.d.xpos[3*b],this.d.xpos[3*b+2]];}
  get massCenter(){return [this.d.subtree_com[3],this.d.subtree_com[5]];}
  get center() {return this.point(1);}
  get food() {return angles.slice(0,this.foodCount??8).map((_,i)=>Array.from(this.d.qpos.slice(67+i*2,69+i*2)));}
  get arms() {
    return this.ids.map(ids=>{
      const p=ids.map(b=>this.point(b)), b=ids[7], r=this.d.xmat;
      p.push([p[7][0]-.2*r[9*b+2],p[7][1]-.2*r[9*b+8]]);
      return p;
    });
  }
  sense() {
    const d=this.d,[x,z]=this.center, food=this.food;
    const touch=this.ids.map(()=>zeros(8)), pressure=zeros(8);
    const contacts=d.ncon?d.contact:null;
    for(let n=0;n<d.ncon;n++){
      const c=contacts.get(n);
      for(const g of c.geom) {
        const index=g-1;
        if(index>=0 && index<64) {
          const i=index>>3;
          touch[i][index%8]=1;
          pressure[i]+=Math.max(0,-c.dist)*60;
        }
      }
      c.delete?.();
    }
    contacts?.delete?.();
    const parts = arr=>angles.map((_,i)=>Array.from(arr.slice(3+i*8,11+i*8)));
    const retina = points=>angles.map(a=>points.reduce((sum,[u,v])=>{
      const r=Math.hypot(u-x,v-z), delta=Math.atan2(v-z,u-x)-d.qpos[2]-a;
      return sum+Math.max(0,Math.cos(delta))**12/(1+r*r);
    },0));
    if(this.hand) pressure[this.hand.i]+=this.hand.load;
    return {touch,pressure,angle:parts(d.qpos),speed:parts(d.qvel),turn:d.qvel[2],
      eye:retina(food),shadow:retina(this.shadow?[this.shadow]:[]),hunger:1-this.gut,
      depletion:1-this.energy,effort:this.effort,curiosity:this.curiosity};
  }
  step(silent=false) {
    const d=this.d, s=this.sense();
    const skin=this.plasticity?.touchTrace;
    this.environment?.illuminate(this,s);
    if(skin)readSkin(this.brain,skin,s.touch);
    this.last=s;
    if(this.brain.reward&&(this.hand||this.drive==='jet'||silent))
      sample(this.brain.reward,this.plasticity.reward,null,false);
    const request=silent?null:this.brain.step(s);
    const cmd=this.cmd=request&&this.drive!=='jet'?{...request,jet:0,steer:0}:request;
    const power = this.power = Math.min(1,this.energy/.08);
    d.ctrl.fill(0);
    if(cmd) for(let i=0;i<8;i++){
      d.ctrl.set(cmd.torque[i],16*i);
      d.ctrl.set(cmd.suck[i],16*i+8);
    }
    for(let i=0;i<d.ctrl.length;i++) d.ctrl[i]*=power;
    let work=0;
    this.waterLoss=0;
    for(let j=0;j<10;j++){
      d.xfrc_applied.fill(0);
      if(this.drive==='arms')this.waterLoss+=.002*crossflow(d,this.ids,12,this.extraResistance??0);
      if(cmd&&this.drive==='jet'){
        const f=45*power*cmd.jet, a=d.qpos[2]+cmd.steer;
        d.xfrc_applied[6]=f*Math.cos(a);
        d.xfrc_applied[8]=f*Math.sin(a);
        d.xfrc_applied[10]=-f*.35*Math.sin(cmd.steer);
      }
      if(this.hand){
        const h=this.hand, b=this.ids[h.i][h.k], p=this.point(b);
        const force=h.p.map((v,k)=>65*(v-p[k]));
        h.load=Math.hypot(...force)/30;
        d.xfrc_applied[6*b]+=force[0]/Math.max(1,h.load);
        d.xfrc_applied[6*b+2]+=force[1]/Math.max(1,h.load);
      }
      this.environment?.forces(this,j);
      this.mj.mj_step(this.m,d);
      if(skin)sampleSkin(this.brain,skin,d,j);
      for(let k=3;k<67;k++) work+=Math.abs(d.qfrc_actuator[k]*d.qvel[k])*.002;
    }
    this.mj.mj_forward(this.m,d);
    if(this.brain.reward)sample(this.brain.reward,this.plasticity.reward,this.massCenter,
      this.drive!=='jet'&&!this.hand&&work>1e-10);
    this.effort=work+.4*power*(cmd?.jet||0);
    this.energy=Math.max(0,this.energy-.00003-.00007*this.effort);
    this.gut=Math.max(0,this.gut-.0003);
    const [x,z]=this.center;
    if(this.environment)this.environment.digest(this);
    else if(!this.plasticity?.routes?.retention?.taste)this.food.forEach(([u,v],i)=>{
      // A moving window of drifting food. Recycle only outside the viewport.
      const distance=Math.hypot(u-x,v-z);
      if(distance>5){
        const a=i*2.4+this.t*.031;
        this.place(i,[x+3.4*Math.cos(a),z+3.4*Math.sin(a)]);
      }
      if(distance<.22){
        this.meals++;
        this.gut=Math.min(1,this.gut+.3);
        this.energy=Math.min(1,this.energy+.25);
        const a=this.meals*2.4;
        this.place(i,[x+3*Math.cos(a),z+3*Math.sin(a)]);
      }
    });
    this.t++;
  }
  save(){
    const {t,energy,gut,curiosity,effort,meals,hand,shadow}=this;
    const d=this.d;
    return structuredClone({...(this.drive==='jet'?{}:{drive:this.drive}),...(this.plasticity?{version:2,plasticity:this.plasticity}:{version:1}),t,energy,gut,curiosity,effort,meals,hand,shadow,
      ...(this.foodCount===undefined?{}:{foodCount:this.foodCount}),
      ...(this.brain.reward?{swimReward:this.brain.reward}:{}),
      lobes:this.brain.lobes,q:[...d.qpos],v:[...d.qvel],warm:[...d.qacc_warmstart],ctrl:[...d.ctrl]});
  }
  restore(snapshot){
    if(snapshot.version!==(this.plasticity?2:1)||this.plasticity&&
      JSON.stringify(snapshot.plasticity)!==JSON.stringify(this.plasticity))throw Error('Unknown birth');
    const {lobes,q,v,warm,ctrl,version,plasticity,swimReward,...state}=structuredClone(snapshot);
    this.reset();
    this.foodCount=snapshot.foodCount;
    this.drive=snapshot.drive??'jet';
    Object.assign(this,state);
    if(this.brain.reward)this.brain.reward=swimReward;
    this.brain.lobes=lobes;
    const d=this.d;
    d.qpos.set(q); d.qvel.set(v); d.ctrl.set(ctrl); d.qacc_warmstart.set(warm);
    this.mj.mj_forward(this.m,d);
    d.qacc_warmstart.set(warm);
  }
  close(){this.d.delete();this.m.delete();}
}
