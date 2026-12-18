// One local prediction per eye. No exposure to room number, correctness,
// future samples, motor labels or planner. The existing field owns the choice.
import '../docs/style/effortcell_parts.js';
import cells from '../docs/style/effortcell.js';
globalThis.window = globalThis;
globalThis.EffortCell = cells.EffortCell;
await import('../docs/critters/quill.js');

export class Pupil extends Quill {
  constructor(card, memory, writable=true) {
    super(card.parent);
    this.rule=card.contact;
    this.writable=writable;
    this.links=memory ? memory.slice() : [0,0];
    this.pending=null;
    this.age=0;
    this.gain=1;
    const drive=this.channels.find(c=>c.name==='flee').drive;
    const propagate=drive.step.bind(drive);
    drive.step=u=>propagate(Math.min(.5,u*this.gain));
  }
  step(x,body,skills) {
    const {threshold,delay,rate,depth}=this.rule;
    if(this.pending && --this.pending.left===0){
      const i=this.pending.eye;
      const later=x[5]>threshold ? 1 : -1;
      if(this.writable) this.links[i]+=rate*(later-this.links[i]);
      this.pending=null;
    }
    const visible=x[5]>threshold;
    const eye=x[3]===x[4] ? null : Number(x[4]>x[3]);
    if(visible && !this.age && eye!==null && !this.pending)
      this.pending={eye,left:delay};
    // Attenuate uncertain onsets only. Persistent evidence outlives the trace.
    this.gain=eye===null ? 1 : 1+depth*this.links[eye]*Math.exp(-this.age/delay);
    this.age=visible ? this.age+1 : 0;
    return super.step(x,body,skills);
  }
  save(){
    return {...super.save(),links:this.links.slice(),age:this.age,pending:structuredClone(this.pending)};
  }
  restore(s){
    super.restore(s);
    this.links=s.links.slice(); this.age=s.age; this.pending=structuredClone(s.pending);
    return this;
  }
}
