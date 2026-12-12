// Efference copy of a reflex request. Column = direction in the pilot's
// frame. Channel = propulsion or steering. No external cause is supplied.
export class Startle {
  constructor(engine,parts){
    this.ring=new engine.Ring(parts.rings[0],parts.meta.rule);
    this.meta=parts.meta;
    this.clear();
  }
  clear(){
    this.ring.reset();
    this.last=null;
    this.remaining=0;
    this.tick=0;
  }
  request(pos,thrust,turn){
    if(!thrust && !turn)return;
    const {N,sig,PON}=this.meta;
    const angle=Math.atan2(turn,thrust);
    const kind=Number(Math.abs(turn)>Math.abs(thrust));
    this.input=Array.from({length:N},(_,i)=>{
      const d=((i-angle*N/(2*Math.PI)+1.5*N)%N)-N/2;
      const pair=[0,0];
      pair[kind]=Math.exp(-.5*(d/sig)**2);
      return pair;
    });
    this.remaining=PON;
    this.last={pos:pos.slice(),thrust,turn,strength:0};
  }
  step(){
    // One plastic update per 100 ms of simulated motion. Preserve a pulse
    // for the school duration even on the last tick of an encounter.
    if(this.tick++%5)return;
    const input=this.remaining ? this.input : Array.from({length:this.meta.N},()=>[0,0]);
    const out=this.ring.step(input);
    if(this.remaining){
      this.last.strength=Math.min(1,Math.max(this.last.strength,...out));
      this.remaining--;
    }
  }
  // An old response invites a brief easing of common drive. Differential
  // steering and the current reflex retain authority. No detour is proposed.
  ease(command,pose){
    if(!this.last)return command;
    const delta=this.last.pos.map((v,i)=>v-pose.pos[i]);
    const range=Math.hypot(...delta);
    const approach=delta[0]*pose.velocity[0]+delta[1]*pose.velocity[1];
    if(range>.13 || approach<=0)return command;
    const common=(command[0]+command[1])*.5;
    const reduction=common*.2*this.last.strength;
    return command.map(v=>v-reduction);
  }
}
