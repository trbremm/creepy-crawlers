/** Thin relief under a ball. Horizontal swept contacts come from the planar
 * twin. Spin and tangential contact impulses are integrated here in SI. */
import {createTwin,DEFAULT} from '../docs/sphero/twin.mjs';
import {instruments} from './dreamscape_telemetry.mjs';
import {slopeAt} from '../docs/sphero/spatial.mjs';

const G=9.80665, inertia=.4;
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
const scale=(a,k)=>a.map(v=>v*k);
const add=(a,b)=>a.map((v,i)=>v+b[i]);
const norm=a=>Math.hypot(...a);
const cap=(a,k)=>norm(a)>k?scale(a,k/norm(a)):a;
const lift=([x,y],[a,b])=>[x,y,x*a+y*b];
export const relief=([x,y])=>.00023*Math.sin(62*x)*Math.cos(49*y)+.00011*Math.sin(96*y+30*x);
export const grip=([x,y])=>Math.sin(54*x+12*y)*Math.cos(51*y) > .28 ? .003 : .32;

export function terrainTwin(options,prior,{height=relief,friction=grip,telemetry=false}={}){
  // Disable the planar motor. Pass the actual traction force only once.
  let twin=createTwin({...options,parameters:{...options.parameters,traction:0}});
  const {dt,radius:r,motorTau,rollingDrag}=twin.config;
  const sensors=telemetry?instruments(twin.config,prior):null;
  const grade=p=>slopeAt(height,p);
  let body=twin.snapshot().robot;
  if(prior&&(!Array.isArray(prior.omega)||prior.omega.length!==3||!prior.omega.every(Number.isFinite)))
    throw Error('missing terrain spin');
  let omega=prior?.omega?.slice()??[0,0,0];
  const metrics={steps:0,slipping:0,maxSlip:0,contacts:0,peakGrade:0,peakVerticalG:0,peakYaw:0};
  function observe(accelZ=0){
    const sample=twin.observe();
    sample.omega=omega.slice();
    sample.imu={accelerometer:[...scale(sample.acceleration,1/G),1+accelZ/G],
      gyroscope:scale(omega,180/Math.PI)};
    if(sensors){
      const event=twin.contactCount('wall')>metrics.contacts?twin.events().at(-1):null;
      sensors.read(sample,event);
    }
    return sample;
  }
  function* advance(command,{surfaceDrag,surfaceAcceleration},ticks,shared=false){
    const initial=body.velocity;
    let last=null;
    const peers=new Set();
    if(shared)metrics.peerTicks??=0;
    const startZ=lift(body.velocity,grade(body.position))[2];
    for(let i=0;i<ticks;i++){
      const p=body.position,s=grade(p),d=1+norm(s)**2;
      const n=scale([-s[0],-s[1],1],1/Math.sqrt(d));
      const v=lift(body.velocity,s), rim=scale(cross(omega,n),r);
      const target=lift([command.speed*Math.cos(command.heading),command.speed*Math.sin(command.heading)],s);
      // Torque is set so full grip on a level floor has the old motor time constant.
      const drive=scale(cap(scale(add(target,scale(rim,-1)),1/motorTau),DEFAULT.traction),1+inertia);
      const gravity=lift(scale(s,-G/d),s);
      const external=add(gravity,add(lift(surfaceAcceleration,s),scale(v,-(rollingDrag+surfaceDrag))));
      const freeRim=add(rim,scale(drive,dt/inertia));
      const freeBody=add(v,scale(external,dt));
      // Equal and opposite impulses change translation by J/m and rim speed
      // by -J/(m*k). Coulomb saturation leaves real relative slip.
      const needed=scale(add(freeRim,scale(freeBody,-1)),inertia/(1+inertia));
      const impulse=cap(needed,friction(p)*G*dt/Math.sqrt(d));
      const slip=norm(add(needed,scale(impulse,-1)))*(1+1/inertia);
      omega=add(omega,scale(cross(n,add(scale(drive,dt),scale(impulse,-1))),1/(inertia*r)));
      sensors?.advance(omega,drive);
      twin.step(command,{surfaceAcceleration:add(external,scale(impulse,1/dt)).slice(0,2)},false);
      body=twin.snapshot().robot;
      if(shared){
        if(twin.contactCount('wall')){
          last=twin.events().at(-1);
          metrics.contacts+=twin.contactCount('wall');
        }
        const b=yield {p:body.position,v:body.velocity,restitution:twin.config.restitution};
        for(const id of b.peers)peers.add(id);
        metrics.contacts+=b.walls;
        last=b.event??last;
        // Rebase just the planar integrator after a correction or wall event.
        // Spin, drive energy and orientation stay with the same shell.
        if(b.changed||twin.contactCount('wall'))
          twin=createTwin({parameters:twin.config,start:b.p,velocity:b.v});
      }
      metrics.steps++;
      if(slip>1e-8)metrics.slipping++;
      metrics.maxSlip=Math.max(metrics.maxSlip,slip);
      metrics.peakGrade=Math.max(metrics.peakGrade,norm(s));
    }
    const az=(lift(body.velocity,grade(body.position))[2]-startZ)/(ticks*dt);
    const sample=observe(az);
    if(shared){
      if(peers.size)metrics.peerTicks++;
      sample.acceleration=scale(add(body.velocity,scale(initial,-1)),1/(ticks*dt));
      sample.imu.accelerometer=[...scale(sample.acceleration,1/G),1+az/G];
      sensors.read(sample,last);
    }else metrics.contacts=twin.contactCount('wall');
    metrics.peakVerticalG=Math.max(metrics.peakVerticalG,Math.abs(az/G));
    metrics.peakYaw=Math.max(metrics.peakYaw,Math.abs(sample.imu.gyroscope[2]));
    return sample;
  }
  const interval=(...args)=>advance(...args).next().value;
  return {config:twin.config,observe,interval,advance,metrics};
}
