// World angular velocity, shell-to-world quaternion in xyzw order.
const deg=180/Math.PI;
export function instruments(config,prior){
  const {dt,mass}=config;
  let q=prior?prior.telemetry.quaternion.slice():[0,0,0,1];
  let charge=prior?prior.charge:1;
  if(Math.abs(Math.hypot(...q)-1)>1e-8||!(charge>=0&&charge<=1))
    throw Error('bad telemetry checkpoint');
  function advance(omega,drive){
    const rate=Math.hypot(...omega),half=rate*dt/2;
    const [a,b,c]=omega.map(w=>rate?w*Math.sin(half)/rate:0),d=Math.cos(half);
    const [x,y,z,w]=q;
    const next=[d*x+a*w+b*z-c*y,d*y+b*w+c*x-a*z,d*z+c*w+a*y-b*x,d*w-a*x-b*y-c*z];
    const length=Math.hypot(...next);
    q=next.map(v=>v/length);
    // Virtual 1 Wh pack, 0.2 W electronics plus resistive motor load.
    const watts=.2+2*(mass*Math.hypot(...drive))**2;
    charge=Math.max(0,charge-watts*dt/3600);
  }
  function read(sample,event){
    const [x,y,z,w]=q;
    const pitch=Math.asin(Math.max(-1,Math.min(1,2*(w*y-z*x))))*deg;
    const roll=Math.atan2(2*(w*x+y*z),1-2*(x*x+y*y))*deg;
    const yaw=Math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))*deg;
    const p={quaternion:q.slice(),attitude:[pitch,roll,yaw],north:[(90-yaw+360)%360],
      voltage:[3+1.2*charge],charger:[1,0,0],
      battery:charge>.2?[1,0,0]:charge>.05?[0,1,0]:[0,0,1],
      accel_one:[Math.hypot(...sample.imu.accelerometer)]};
    if(event){
      // Last impact in the interval. Delta v over one physics step in g,
      // axis flags, absolute impulse components in mN s, approach in cm/s.
      const [u,v]=event.postVelocity.map((s,i)=>s-event.preVelocity[i]);
      p.collision=[u/dt/9.80665,v/dt/9.80665,0,Number(u!==0),Number(v!==0),
        1000*mass*Math.abs(u),1000*mass*Math.abs(v),0,100*event.closingSpeed];
    }
    sample.telemetry=p;
    sample.charge=charge;
  }
  return {advance,read};
}
