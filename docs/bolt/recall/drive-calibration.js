import { PairedResponseCalibration, straight, crossed } from '../../catalog/calibration/paired-response.js';

// A copy of each applied drive pulse travels through the nominal actuator
// and yaw time constants. Only the two response coefficients are plastic.
export class DriveCalibration {
  constructor(response=[1,1]) {
    // Both drives share the local forward frame. Cross the right yaw join.
    this.links=new PairedResponseCalibration(response,[straight,crossed]);
    this.clearTransient();
  }
  get response(){ return this.links.response; }
  clearTransient() {
    this.drive=[0,0];
    this.yaw=[0,0];
    this.links.clearTransient();
  }
  observe(packets) {
    for(const packet of packets){
      if(packet.sensor==='gyro')this.links.observe(packet.tick,packet.values.yaw*Math.PI/180);
    }
  }
  issue(command) {
    return command.map((v,i)=>Math.round(Math.max(-255,Math.min(255,v/this.response[i]))));
  }
  applied(command,dt) {
    for(let i=0;i<2;i++){
      this.drive[i]+=-Math.expm1(-dt/0.09)*(command[i]/255-this.drive[i]);
      this.yaw[i]+=dt*(12*this.drive[i]-4.5*this.yaw[i]);
    }
    this.links.advance(...this.yaw);
  }
}
