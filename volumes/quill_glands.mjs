import {Pupil} from './quill_school.mjs';
import {glands} from './aster_glands.mjs';

// The same vertex indices carry neural state and both Aster fluids.
// Coordinates are a designed embedding. EffortCell exports no positions.
export class Endocrine extends Pupil {
  constructor(card, prior=null, cut={}) {
    super(card.parent, null, false);
    this.cut=cut;
    this.edges=[];
    const xyz=[], bonds=[];
    for(const [name,z,receptor] of card.strips){
      const drive=this.channels.find(c=>c.name===name).drive;
      const start=xyz.length;
      for(let i=0;i<drive.n;i++){
        const angle=i%16*Math.PI/8;
        xyz.push([.45*Math.cos(angle),.45*Math.sin(angle),z*(1-.12*drive.s.sl[i])]);
      }
      // Only afferent synapses. Recurrent links retain their calibration.
      for(let j=0;j<drive.w.length;j++){
        const a=drive.J[j], b=drive.I[j];
        if(!drive.s.isf[a] || drive.s.isf[b]) continue;
        bonds.push([start+a,start+b]);
        this.edges.push({drive,j,w:drive.w[j],receptor,name});
      }
    }
    this.board={geometry:{xyz},bonds,caps:card.caps};
    this.organ=glands(this.board,prior?.organ);
    if(prior) super.restore(prior.tissue);
  }
  save(){
    return {organ:structuredClone(this.organ.state),tissue:super.save()};
  }
  step(x,body,skills,needs){
    const {gains}=this.organ.read(this.cut);
    this.edges.forEach(({drive,j,w,receptor,name},i)=>{
      const [a,,b]=gains[i];
      const polarity=this.cut.swap ? -receptor : receptor;
      drive.w[j]=this.cut.disconnect===name ? w : w*(1+polarity*((a-1)-(1-b)));
    });
    const answer=super.step(x,body,skills);
    // One-tick causal delay. Only the polar cap vertices can secrete.
    const dose=needs.map(v=>Array(this.edges.length).fill(v));
    this.organ.settle(...dose,.02,this.cut);
    return answer;
  }
}
