// Short sensor-driven corrections upstream of pace, delay and energy.
// The observer sees delayed packets and tracked motion, never the intervention.
export class MidRoll {
  constructor(){
    this.remaining=0;
    this.count=0;
    this.cooldown=0;
  }
  step(command,packets,pose){
    const gyro=packets.find(p=>p.sensor==='gyro');
    const accel=packets.find(p=>p.sensor==='accelerometer');
    const encoder=packets.find(p=>p.sensor==='encoder');
    const spin=gyro ? gyro.values.yaw*Math.PI/180 : 0;
    const kick=spin-(this.spin??spin);
    this.spin=spin;
    // The encoder arrives one frame before the matching tracked pose.
    const c=Math.cos(pose.th), s=Math.sin(pose.th);
    const forward=c*pose.velocity[0]+s*pose.velocity[1];
    const slip=this.encoder ? this.encoder.y/100-forward : 0;
    this.encoder=encoder?.values;
    const shove=(accel?.values.x??0)*9.80665;
    if(this.cooldown>0)this.cooldown--;
    else if(Math.abs(kick)>.8)this.fire('Counter-turn',0,-Math.sign(kick)*95,7);
    else if(Math.abs(shove)>3.5)this.fire('Rebalance',0,-Math.sign(shove*forward)*75,6);
    else if(Math.abs(slip)>.11)this.fire('Regain grip',-Math.sign(slip)*55,0,6);
    if(!this.remaining)return command;
    const gain=this.remaining--/this.duration;
    return command.map((v,i)=>Math.max(-255,Math.min(255,
      v+gain*(this.thrust+(i?-this.turn:this.turn)))));
  }
  fire(label,thrust,turn,ticks){
    this.label=label;
    this.count++;
    this.turn=turn;
    this.thrust=thrust;
    this.duration=this.remaining=ticks;
    this.cooldown=18;
  }
}

// Controlled disturbances of the simulated body only. No controller writes.
export function disturb(ball,kind,side=1){
  const c=Math.cos(ball.th), s=Math.sin(ball.th);
  if(kind==='slip'){
    const sign=Math.sign(c*ball.velocity[0]+s*ball.velocity[1])||1;
    ball.rim=[ball.rim[0]+sign*.32*c,ball.rim[1]+sign*.32*s];
  }else if(kind==='brush'){
    ball.yawRate+=side*2.6;
    ball.velocity=ball.velocity.map(v=>.85*v);
  }else if(kind==='nudge'){
    ball.velocity=[ball.velocity[0]-side*.2*s,ball.velocity[1]+side*.2*c];
  }else throw new RangeError('Unknown disturbance');
}
