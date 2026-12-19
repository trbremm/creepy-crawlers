// Continuous Compass phenotype. Only the simulator imports this module.
import {tissue} from './voice.mjs';
import {motion} from './chorus-motion.mjs';
import {integrator} from './chronos-integrator.mjs';
import {ink} from './compass-ink.mjs';
import {school,develop} from './value.mjs';
import {cord} from './compass-cord.mjs';
import {velocity,vector,dot} from './velocity.mjs';

const sigmoid=x=>(1+Math.tanh(x))/2;
const mean=a=>(a[0]+a[1])/2;
const magnitude=a=>Math.hypot(...a);

export function symphony(config,saved,cut={}){
  const {board,practice}=config,g=board.symphony;
  if(!g||board.bridge.shape.join()!=='5,5,7')throw Error('Missing Symphony anatomy');
  const body=board.body;
  const spine=cord(board,saved?.cord,{offset:true,reverse:true});
  const tree=tissue(g.tree,saved?.tree);
  const field=tissue(g.mesh,saved?.field);
  const steering=tissue(g.mesh,saved?.steering);
  const local=structuredClone(saved?.local??{last:null,heading:0,attention:1,write:1});
  const halves=board.orientation.map((sign,i)=>{
    const old=saved?.halves[i],ear=structuredClone(body.ears);
    ear.motor.spin*=sign;
    const ears=motion(ear,body.leaf,old?.ears);
    const impulse=integrator(body.integration,old?.impulse);
    const gland=velocity(g,old?.velocity,cut);
    const paint=ink(body.ink,{},old?.paint);
    const inquiry=develop(body,school(body.value,practice[i]),old?.inquiry);
    let onset=old?.onset??null;
    let strain=old?.strain?.slice()??[0,0];
    function propose(sample,dt,gap){
      if(gap){
        strain=[0,0];gland.gap();ears.discard();inquiry.discard();paint.gap();onset=null;
      }
      const heard=ears.step(sample,dt,body.integration.gap,true);
      const im=impulse.step(heard.input,dt,heard.turn);
      const v=gland.observe(sample,dt,im),trace=heard.trace;
      const [vx,vy,ax,ay,ex,ey,miss,ix,iy,ux,uy,px,py]=cut.unplug?
        v.signals.map(()=>0):v.signals;
      // An integration window assigns displacement credit. It never gates
      // the actuator or prevents another bid while a return is outstanding.
      inquiry.tick();
      if(onset!==null&&sample.t-onset>=g.observation){
        const moved=magnitude(sample.velocity)>body.body.response;
        inquiry.spend();inquiry.hear(moved);
        trace.outcome=ears.hear(moved,sample.position,local.write);
        onset=null;
      }
      if(onset===null&&trace.complete){
        ears.ask(trace.leaf,sample.position);
        onset=sample.t;
      }
      const echo=paint.feedback();
      const ret=spine.read(i).map((v,k)=>v+echo[k]);
      const novelty=1/Math.sqrt(1+trace.visits);
      // Two opponent pairs with the same common afferent pressure.
      // Fork controls keep the afferent learning and raw IMU stream intact.
      const sectors=[miss+ex,miss-ex,miss+ey,miss-ey];
      const common=sectors.reduce((a,b)=>a+b,0)/4;
      const contrast=[0,2].map(k=>(sectors[k]-sectors[k+1])/2);
      const surprise=cut.contrastOnly?0:Math.tanh(local.attention*common/g.velocityScale);
      const {drive}=inquiry.pressure(im.doubt+trace.doubt+g.coupling*surprise,ret);
      const [seek,recall,hold]=drive;
      const direction=vector(1,ears.heading());
      const residual=contrast.map(v=>cut.meanOnly?0:Math.tanh(local.attention*v/g.velocityScale));
      const motion=[vx,vy].map((v,k)=>Math.tanh((v+g.forecast*[px,py][k]+
          [ax,ay][k]*.4)/g.speedScale));
      const effortMismatch=magnitude([ix-ux*g.speedScale/body.body.speed,
        iy-uy*g.speedScale/body.body.speed]);
      const resistance=dot(residual,direction);
      // Slowly adapting antagonists. Repeated unfulfilled intent loads
      // the opposite terminal, including when both velocity traces are zero.
      strain=strain.map((v,k)=>v+(-Math.expm1(-dt/g.decay))*
        (Math.tanh(([ix,iy][k]-[vx,vy][k])/g.velocityScale)-v));
      const bend=g.turn*(direction[0]*residual[1]-direction[1]*residual[0]);
      const bias=vector(1,ears.heading()+bend);
      // Independent contacts. The relays can excite antagonists simultaneously.
      const inputs=[
        (seek+g.coupling*novelty)*bias[0]+recall*motion[0]-g.coupling*residual[0]-g.strain*strain[0],
        (seek+g.coupling*novelty)*bias[1]+recall*motion[1]-g.coupling*residual[1]-g.strain*strain[1],
        seek-hold+g.coupling*resistance,hold+surprise*g.coupling+effortMismatch,
        surprise+im.doubt,recall-hold+trace.doubt,novelty-recall,
        echo[0]+surprise,echo[1]+bend
      ];
      inputs.forEach((v,k)=>{
        const id=g.contacts[k],u=cut.side===i?0:v;
        const sheet=k<2&&!cut.join?steering:field;
        sheet.excite(id+i*150,u);
        if(!cut.single)sheet.excite(24-id+i*150,-u);
      });
      return {im,v,drive,trace,inputs,afferents:[vx,vy,ax,ay,...residual,surprise,
        ix,iy,ux,uy,px,py,heard.turn,...echo.slice(0,3)]};
    }
    function express(p,heading,speed,mix,sample){
      const intent=vector(g.speedScale*speed/body.body.speed,heading);
      const forecasts=gland.predict(intent);
      paint.listen(p.drive.map((q,k)=>q+[mix.expression,mix.exploration,mix.turn][k]));
      const lamps=paint.mark(ears.taps(body.ink.taps),impulse.save().v,heading,sample.light);
      return {heading,speed,mind:{ink:lamps,velocity:{...p.v,forecasts,intentNext:intent},
        impulse:p.im,chorus:p.trace,drive:p.drive}};
    }
    return {propose,express,save:()=>({onset,strain,ears:ears.save(),impulse:impulse.save(),
      velocity:gland.save(),paint:paint.save(),inquiry:inquiry.save()})};
  });
  function step(sample){
    const elapsed=local.last===null?0:sample.t-local.last;
    const gap=sample.reconnected||elapsed<=0||elapsed>body.integration.gap;
    if(gap){tree.clearMotion();field.clearMotion();steering.clearMotion();}
    local.last=sample.t;
    const proposals=halves.map(h=>h.propose(sample,gap?0:elapsed,gap));
    field.step({});
    steering.step({});
    const bids=field.displacement(g.contacts.map(i=>75+i));
    [bids[0],bids[1]]=(cut.join?field:steering).displacement([75,79]);
    // Local resonators on the shared bilateral bus. Signed return flow
    // through family stems and a central cube can bias each output.
    const senses=proposals[0].afferents.map((_,k)=>mean(proposals.map((p,i)=>
      cut.side===i?0:p.afferents[k])));
    [...(cut.deafferent?senses.map(()=>0):senses),...bids].forEach((v,k)=>tree.excite(8*k,Math.tanh(v)));
    tree.step({},{split:cut.root});
    const returns=tree.displacement(bids.map((_,i)=>8*(i+senses.length)+4));
    const center=g.tree.shape[2]*4-8;
    const root=tree.displacement(Array.from({length:8},(_,k)=>center+k));
    const [x,y,a,b,c,d,e,f,r]=bids.map((v,i)=>{
      const [plus,minus]=g.readout[i];
      const shared=cut.localOnly?0:g.trunk*(root[plus]-root[minus]);
      return v+(cut.flat?0:g.branch*returns[i]+shared);
    });
    const mix={propulsion:sigmoid(g.drive*a),inhibition:sigmoid(g.drive*b),
      attention:sigmoid(c),memory:sigmoid(d),exploration:sigmoid(e),
      expression:Math.tanh(f),turn:Math.tanh(r)};
    local.attention=1+g.attention*(2*mix.attention-1);
    local.write=1+g.write*(2*mix.memory-1);
    // Opposed drive and inhibition modulate a continuous two-axis vector.
    // No quiet test, forced roll width, discrete bearing or winning class.
    const gain=1+mix.propulsion+mix.exploration-1.6*mix.inhibition;
    const speed=body.body.speed*Math.tanh(g.drive*Math.hypot(x,y)*Math.max(0,gain));
    if(x||y)local.heading=Math.atan2(y,x)+g.turn*mix.turn;
    const commands=halves.map((h,i)=>h.express(proposals[i],local.heading,speed,mix,sample));
    const wave=spine.advance(commands,proposals.map(p=>p.drive));
    const [first,other]=commands.map(c=>c.mind);
    const share=k=>first.ink[k].map((v,i)=>Math.round(mean([v,other.ink[k][i]])));
    const light={...first.ink,rgb:share('rgb'),line:share('line'),color:share('color')};
    return {speed,heading:local.heading,mind:{...first,other,firstInk:first.ink,ink:light,
      wave,mix,action:'continuous'}};
  }
  return {step,save:()=>({local:structuredClone(local),halves:halves.map(h=>h.save()),
                         tree:tree.save(),field:field.save(),steering:steering.save(),cord:spine.save()})};
}
