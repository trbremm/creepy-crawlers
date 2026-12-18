// Shared by the browser and the offline Dreamscape guest.
// The five sensory patterns are silence, two drafts and two odor channels.
// The tissue receives no map, hidden branch, room type or purpose of a motor.
(function(root){
  class Fork {
    constructor(card,seed,saved){
      this.g=card;
      this.seed=seed;
      this.pending=[];
      this.w=saved ? structuredClone(saved) :
        Array.from({length:5},()=>Array.from({length:6},()=>[0,0]));
      this.drives=Array.from({length:6},()=>new root.EffortCell(card.field));
    }
    random(){
      this.seed=(Math.imul(this.seed,1664525)+1013904223)>>>0;
      return this.seed/4294967296;
    }
    fire(sense,need,train=false,cut=-1){
      // A motor burst has a fresh onset. Only the contacts survive a trip.
      const noise=train && this.random()<this.g.explore;
      let best=-Infinity, motor=-1;
      const scores=this.drives.map((c,i)=>{
        const [food,work]=this.w[sense][i];
        const u=noise ? this.random()*.48 :
          Math.max(-.49,Math.min(.49,.35*(need*food-work)));
        c.h.fill(0);
        c.step(u); c.step(u);
        const v=c.step(u);
        if(i!==cut && v>best){best=v; motor=i;}
        return v;
      });
      if(train && this.g.delayed){
        // A random motor pulse breaks the preceding eligibility chain.
        if(noise)this.pending.length=0;
        this.pending.push({contact:this.w[sense][motor],effort:0});
      }
      return {motor,scores};
    }
    update(sense,motor,food,work,after,rate=this.g.rate){
      if(this.g.delayed){
        this.pending.at(-1).effort=work;
        if(after!==null && this.pending.length<5)return;
        this.settle(food);
        return;
      }
      // Relay the next winning contacts back one decision. Only settled
      // digestion and measured work arrive from outside the tissue.
      const next=after===null ? [0,0] : this.w[after][this.fire(after,1).motor];
      const contact=this.w[sense][motor];
      contact[0]+=rate*(food+this.g.retention*next[0]-contact[0]);
      contact[1]+=rate*(work+this.g.retention*next[1]-contact[1]);
    }
    settle(food){
      let effort=0;
      while(this.pending.length){
        const tag=this.pending.pop();
        effort=tag.effort+this.g.retention*effort;
        tag.contact[0]+=this.g.rate*(food-tag.contact[0]);
        tag.contact[1]+=this.g.rate*(effort-tag.contact[1]);
        food*=this.g.retention;
      }
    }
    save(){return {seed:this.seed,w:structuredClone(this.w)};}
  }
  root.QuillFork=Fork;
})(window);
