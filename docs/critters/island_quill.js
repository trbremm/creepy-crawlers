// Ground-level sensory patches for the original Ink Critters world.
// Each pair consists of existing bushes. No food or pose is written here.
(function(root){
  const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  const names=['west bush','east bush','pine lookout','fern lookout','wind ridge','rest'];
  function groves(berries,clear,seed){
    const groups=new Map();
    for(const b of berries){
      const k=b.slice(3,5).join(',');
      if(!groups.has(k))groups.set(k,[]);
      groups.get(k).push(b);
    }
    const bushes=[...groups.values()], found=[];
    for(const a of bushes){
      const left=a[0].slice(3,5);
      let best=null, nearest=Infinity;
      for(const b of bushes){
        const right=b[0].slice(3,5), d=distance(left,right);
        if(right[0]-left[0]<4 || d<7 || d>=nearest || d>25)continue;
        const u=(right[0]-left[0])/d,v=(right[1]-left[1])/d;
        const point=(x,y)=>[left[0]+x*u-y*v,left[1]+x*v+y*u];
        for(const sign of [1,-1]){
          const nodes=[left,right,point(d*.28,sign*1.6),point(d*.72,sign*1.6),point(d*.5,sign*4.6)];
          if(!nodes.slice(2).every(clear))continue;
          best={nodes,bushes:[a,b],wind:(seed+found.length)&1};
          nearest=d;
          break;
        }
      }
      if(best)found.push(best);
    }
    return found;
  }
  class IslandQuill extends root.Quill {
    constructor(){
      super();
      const p=root.FORK_PUPIL;
      this.fork=new root.QuillFork(p.card,1,p.normal);
      this.trip=null;
      this.path=[];
      this.meals=0;
      this.looks=0;
      this.climbs=0;
      this.turns=0;
      this.pull=0;
      const drive=this.channels.find(c=>c.name==='seek').drive;
      const propagate=drive.step.bind(drive);
      drive.step=input=>propagate(Math.min(.5,input+this.pull));
    }
    choose(sense,need,tick){
      const {motor:m,scores}=this.fork.fire(sense,need);
      if(m===5){this.trip=null;return;}
      this.trip.motor=m;
      this.trip.strength=Math.min(.18,Math.max(0,4*scores[m]));
      this.trip.since=tick;
      this.path.push(names[m]);
    }
    target(pos,hunger,tick,patches,windFlip){
      const need=Math.min(1,hunger*10);
      if(hunger<.01 || (this.trip && tick-this.trip.since>550))this.trip=null;
      if(!this.trip){
        if(!patches.length || tick<(this.nextCheck||0) || hunger<.1)return null;
        this.nextCheck=tick+20;
        const patch=patches.reduce((a,b)=>distance(pos,a.nodes[4])<=distance(pos,b.nodes[4])?a:b);
        this.trip={patch};
        this.path=[];
        this.choose(0,need,tick);
      }
      if(!this.trip)return null;
      const {patch,motor}=this.trip;
      const target=patch.nodes[motor];
      if(distance(pos,target)<(motor<2 ? .7 : 1.55)){
        if(motor<2){
          // A depleted bush may remain in memory until physically checked.
          if(!patch.bushes[motor].some(b=>tick>=b[2]))this.trip=null;
        }else{
          const wind=patch.wind^windFlip;
          if(motor===4){
            this.climbs++;
            this.choose(1+wind,need,tick);
          }else{
            this.looks++;
            const count=patch.bushes.map(group=>group.filter(b=>tick>=b[2]).length);
            // Equal ripeness gives a tie. The downwind sample is misleading.
            const side=count[0]===count[1]?patch.wind:Number(count[1]>count[0]);
            this.choose(3+(motor-2===wind?side:1-side),need,tick);
          }
        }
      }
      return this.trip ? patch.nodes[this.trip.motor] : null;
    }
    ate(berry){
      if(this.trip && this.trip.motor<2 && this.trip.patch.bushes[this.trip.motor].includes(berry))
        this.meals++;
      this.trip=null;
    }
  }
  root.IslandQuill=IslandQuill;
  root.quillGroves=groves;
})(window);
