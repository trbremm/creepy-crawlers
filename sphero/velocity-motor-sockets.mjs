import {Disk} from './shear-disk.mjs';

// Each active socket has a fixed velocity label. Its local shear writes
// directly into the directional receptors of the existing motor ring.
export class VelocitySockets {
  constructor(model,mode,horizon,policy=null){
    this.face=new Disk(.025,1.5);
    this.model=model;
    this.mode=mode;
    this.horizon=horizon;
    this.reads=0;
    this.policy=policy;
  }
  sense(pose,packet){
    if(!this.field || (packet && packet.tick%8===0)){
      this.field=this.face.patch(...pose.velocity);
    }else if(packet){
      const f=packet.values.y*9.80665*.02,s=packet.values.x*9.80665*.02;
      const c=Math.cos(pose.th),h=Math.sin(pose.th);
      this.field=this.face.transfer(this.field,c*f-h*s,h*f+c*s);
    }
  }
  step(motor,step,pose,goal,prev){
    if(this.mode==='muted')return step(pose,goal,prev);
    if(this.mode==='centroid'){
      const v=this.face.read(this.field);this.reads++;
      return step(pose,[goal[0]-this.horizon*v.x,goal[1]-this.horizon*v.y],prev);
    }
    const c=Math.cos(pose.th),s=Math.sin(pose.th);
    const dx=goal[0]-pose.pos[0],dy=goal[1]-pose.pos[1],x=c*dx+s*dy,y=-s*dx+c*dy;
    const gain=r=>1+(this.model.sensitivity-1)/(1+(r/this.model.reach)**2);
    const base=gain(Math.hypot(x,y));
    const arrow=Float64Array.from(motor.ports,p=>base*(x*p.c+y*p.s));
    let range=0;
    for(const [key,mass] of this.field){
      const [vx,vy]=this.face.position(key),a=c*vx+s*vy,b=-s*vx+c*vy;
      const mix=this.policy?Math.min(1,Math.hypot(vx,vy)/0.45):0;
      const duration=this.policy?(1-mix)*this.policy.slowTime+mix*this.policy.fastTime:this.horizon;
      const strength=this.policy?(1-mix)*this.policy.slowGain+mix*this.policy.fastGain:1;
      const k=this.mode==='reversed'?-duration:duration;
      const u=x-k*a,v=y-k*b,r=Math.hypot(u,v),scale=gain(r);
      range+=mass*r*scale;
      for(let i=0;i<motor.ports.length;i++){
        const p=motor.ports[i];
        // Paired sectors receive opposite polarities. For the sparse test,
        // omit both writes if the axis is over 45 degrees from the socket.
        if(this.mode.startsWith('sparse') && (a*p.c+b*p.s)**2 < .5*(a*a+b*b))continue;
        arrow[i]+=mass*strength*(scale*(u*p.c+v*p.s)-base*(x*p.c+y*p.s));
      }
    }
    return step(pose,goal,prev,{arrow,range:this.mode==='sparseDirection'?base*Math.hypot(x,y):range});
  }
}
