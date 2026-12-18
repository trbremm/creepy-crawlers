import {Endocrine} from './quill_glands.mjs';

// A trace per ear and a silent twin to subtract the strip's resting drift.
// Only the observed change in hunger teaches the contacts.
export class Anticipation extends Endocrine {
  constructor(card,weights=[0,0],cut={},prior=null){
    super(card.parent,prior?.core,cut);
    this.rule=card.trace;
    this.weights=(prior?.weights??weights).slice();
    this.ears=[0,1,2].map((_,i)=>{
      const c=new EffortCell(card.parent.parent.parent.seed);
      if(prior)c.h.set(prior.ears[i]);
      return c;
    });
  }
  save(){
    return {core:super.save(),weights:this.weights.slice(),ears:this.ears.map(c=>[...c.h])};
  }
  step(x,body,skills,learn=false){
    const {scale,rate}=this.rule;
    const rest=this.ears[2].step(0);
    const change=body.hunger-(this.previous?.[3]??body.hunger);
    let forecast=0;
    for(let i=0;i<2;i++){
      const trace=this.ears[i].step(.5*x[16+i])-rest;
      const eligibility=this.cut.erase?0:Math.min(1,Math.max(0,scale*trace));
      forecast+=this.weights[i]*eligibility;
      if(learn && change!==0)
        this.weights[i]+=rate*eligibility*(Math.sign(change)-this.weights[i]);
    }
    // A proposed local reset. No access to food position or meal events.
    if(this.cut.reset && change<0){
      for(const c of this.ears.slice(0,2))c.h.set(this.ears[2].h);
      forecast=0;
    }
    this.release=Math.min(1,Math.max(0,forecast));
    return super.step(x,body,skills,[this.release,0]);
  }
}
