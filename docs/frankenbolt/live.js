/* One signed packet. Only the environment knows the requested interval. */
globalThis.Franken = (() => {
  const {createTwin,seed} = globalThis.FrankenParts;
  const ops = {add:(a,b)=>a+b, mul:(a,b)=>a*b, half:a=>-a, select:(f,a,b)=>f?a:b};
  function value(v){
    if(typeof v!=='string') return v;
    const [a,b=1]=v.split('/');
    return a/b;
  }
  // Expand the compiler's relay instruction at each new site. Keep the gate,
  // seam and positive detector. Renumber their slots after each splice.
  function lower(body,exitSeam=false){
    const n=body.length;
    const indices=body.map((_,i)=>i);
    for(const [i,p] of body.entries()){
      const q=body[(i+1)%n];
      if(Math.abs(p.x-q.x)+Math.abs(p.y-q.y)!==1) throw Error('Open contact');
    }
    const byName = name=>seed.steps.find(([d])=>seed.names[d]==='root/'+name);
    const shift = s=>s>=4?s+n-4:s;
    const steps=['c0','c3','square','sum','lamp'].map(name=>{
      const [d,op,args]=byName(name);
      return [shift(d),op,args.map(([s,k,v])=>[name==='c3' && s===3?n-1:shift(s),k,value(v)])];
    });
    const [,op,args]=byName('c1');
    for(const i of indices.slice(1,-1)){
      steps.push([i+1,op,args.map(([s,k,v])=>[s===1?i:s,k,value(v)])]);
    }
    if(exitSeam){
      // Move the inversion from the incoming to the outgoing edge of
      // the readout site. Both still have exactly one tick of transport.
      const head=steps.find(([d])=>d===1),next=steps.find(([d])=>d===2);
      head[1]='add';head[2].push([-1,0,0]);
      next[1]='half';next[2].length=1;
    }
    return steps;
  }
  const cell=(id,x,y)=>({id,x,y,v:0});
  class Ring {
    constructor(){
      this.body=[cell('A',0,0),cell('B',1,0),cell('C',1,1),cell('D',0,1)];
      this.steps=lower(this.body);
      this.started=false;
      this.spare=[];
      this.serial=4;
    }
    advance(){
      const old=[false,...this.body.map(c=>c.v)], row=[false];
      for(const [dest,op,args] of this.steps){
        row[dest]=ops[op](...args.map(([s,k,v])=>s<0||(!this.started&&k)?v:k?old[s]:row[s]));
      }
      this.started=true;
      this.body.forEach((c,i)=>c.v=row[i+1]);
      return row[this.body.length+3]===1;
    }
    packet(){
      const i=this.body.findIndex(c=>c.v);
      if(i<0) return null;
      const {id,v}=this.body[i];
      return {id,v,i,phase:i+((this.exitSeam && i>0 ? v>0 : v<0)?this.body.length:0)};
    }
    // At the first step after a confirmed beat, prefer a route that
    // starts readout -> occupied cell. No clock, target phase or wait counter.
    fold(n,allowReverse=true,bend=false,orient=false){
      if(![4,6,8].includes(n)) throw Error('Unsupported body');
      const old=this.body, m=old.length, delta=Math.abs(n-m);
      const fresh=this.spare.flat().slice(0,delta);
      if(n>m) while(fresh.length<delta)
        fresh.push(cell(String.fromCharCode(65+this.serial++),-1,-1));
      const choices=[];
      // Each candidate folds a contiguous empty strip into or out of
      // the perimeter. No packet is copied.
      const k=old.findIndex(c=>c.v);
      // The forecast for this tick is committed. The next layout needs the
      // carrier one step past its detector. If the detector itself is occupied,
      // bind slot zero to its predecessor before choosing the empty strip.
      const routes=[bend && orient && k===0 ? [old.at(-1),...old.slice(0,-1)] : old];
      if(bend && k>1) routes.push([old[0],...old.slice(1,k+1).reverse(),...old.slice(k+1)]);
      for(const source of routes)for(let edge=1;edge<=Math.min(m,n);edge++){
        const path=source.slice();
        const parked=path.splice(edge,Math.max(0,m-n),...(n>m?fresh:[]));
        if(parked.some(c=>c.v)) continue;
        for(const flip of allowReverse?[false,true]:[false]){
          const route=flip?[path[0],...path.slice(1).reverse()]:path;
          for(const mirrored of [false,true]){
            const xy=route.map((_,i)=>{
              const j=mirrored?(n-i)%n:i;
              return j<n/2?[j,0]:[n-1-j,1];
            });
            const moved=route.filter((c,i)=>old.includes(c) &&
              (c.x!==xy[i][0]||c.y!==xy[i][1])).length;
            choices.push({route,parked,xy,edge,flip,mirrored,moved,bent:source!==old,
              cost:(route[1].v?0:100)+4*moved+Number(flip)+2*Number(source!==old)});
          }
        }
      }
      const best=choices.sort((a,b)=>a.cost-b.cost)[0];
      if(!best) return false;
      const pool=n>m?this.spare.flat().slice(delta):best.parked.concat(this.spare.flat());
      this.spare=[];
      for(let i=0;i<pool.length;i+=2)this.spare.push(pool.slice(i,i+2));
      this.body=best.route;
      this.body.forEach((c,i)=>{[c.x,c.y]=best.xy[i]});
      this.exitSeam=orient && this.body[1].v<0;
      this.steps=lower(this.body,this.exitSeam);
      this.join={edge:best.edge,flip:best.flip,moved:best.moved,bent:best.bent,
        path:this.body.map(c=>c.id).join(''),seam:this.exitSeam?
          this.body[0].id+'→'+this.body[1].id:this.body.at(-1).id+'→'+this.body[0].id};
      return true;
    }
    splice(n){
      // Push the right edge out by one grid square, or tuck it back.
      // Never retire a site carrying the packet.
      if(![4,6,8].includes(n)) throw Error('Unsupported body');
      const old=this.body.length;
      const keep=Math.min(n,old)/2;
      if(this.body.slice(keep,old-keep).some(c=>c.v)) return false;
      while(this.body.length>n){
        this.spare.push(this.body.splice(this.body.length/2-1,2));
      }
      while(this.body.length<n){
        const x=this.body.length/2;
        const pair=this.spare.pop() || [0,1].map(y=>cell(String.fromCharCode(65+this.serial++),x,y));
        this.body.splice(x,0,...pair);
      }
      this.steps=lower(this.body);
      return true;
    }
  }

  class Brain {
    constructor(mode='live'){
      this.mode=mode;
      this.ring=new Ring();
      this.t=-1; this.last=null; this.gap=null; this.repeat=0;
      this.error=false; this.plan=null; this.hold=0;
    }
    forecast(){
      this.t++;
      this.held=this.hold>0;
      if(this.held) this.hold--;
      this.pred=!this.held && this.ring.advance();
      this.edit=null;
      if(this.plan){
        const {target,at}=this.plan, from=this.ring.body.length, before=this.ring.packet();
        const geometric=['fold','forward','bend','orient','position'].includes(this.mode);
        const bend=['bend','position'].includes(this.mode);
        const orient=['orient','position'].includes(this.mode);
        if(geometric?this.ring.fold(target/2,this.mode!=='forward',bend,orient):this.ring.splice(target/2)){
          const inherited=this.ring.packet();
          if(this.mode==='reset'){
            this.ring.body.forEach((c,i)=>c.v=+(i===0));
          }
          // Keep the output already committed this tick. Lag the next
          // transport advances if the inherited packet is ahead of the beat.
          const phase=geometric?null:this.ring.packet()?.phase;
          if(!geometric && this.mode!=='raw' && this.mode!=='reset' && phase!=null)
            this.hold=(phase-(this.t-at)%target+target)%target;
          this.edit={at,from,to:target/2,before,inherited,after:this.ring.packet(),hold:this.hold};
          if(geometric)this.edit.join=this.ring.join;
          this.plan=null;
        }
      }
      return this.pred;
    }
    sense(beat){
      const surprise=beat!==this.pred;
      if(surprise && this.mode!=='muted') this.error=true;
      if(beat){
        if(this.last!==null){
          const gap=this.t-this.last;
          this.repeat=gap===this.gap?this.repeat+1:1;
          this.gap=gap;
          if(this.repeat>=2 && this.error && !this.plan && this.mode!=='fixed'
              && gap>=8 && gap<=16 && gap%4===0){
            if(gap!==this.ring.body.length*2 || (!this.pred && ['live','position'].includes(this.mode))){
              this.plan={target:gap,at:this.t};
            }
            this.error=false;
          }
        }
        this.last=this.t;
      }
      return surprise;
    }
  }

  class World {
    constructor(mode='live'){
      this.brain=new Brain(mode);
      this.twin=createTwin({start:[.32,.825]});
      this.dir=1;
    }
    // Optional simulated command port. The clock keeps running while parked.
    growEar(){
      this.listener=new globalThis.Knocks.Listener();
      this.parked=false;
      return this.listener;
    }
    hearWord(pulses){
      const read=this.listener.hear(pulses);
      if(read.answer==='stop')this.parked=true;
      if(read.answer==='here')this.parked=false;
      return read;
    }
    tick(beat){
      const b=this.brain, pred=b.forecast();
      const x=this.twin.observe().position[0];
      if(x>2.42) this.dir=-1;
      if(x<.38) this.dir=1;
      const cmd={speed:pred && !this.parked ? .72 : 0,heading:this.dir>0?0:Math.PI};
      const surprise=b.sense(beat);
      for(let j=0;j<40;j++) this.twin.step(cmd);
      const obs=this.twin.observe();
      return {t:b.t,beat,pred,surprise,edit:b.edit,hold:b.held,gap:b.gap,repeat:b.repeat,
        plan:b.plan,n:b.ring.body.length,packet:b.ring.packet(),x:obs.position[0],
        velocity:obs.velocity[0],drive:this.dir*cmd.speed};
    }
  }
  class Lamp {
    constructor(){this.next=0;this.last=null;this.interval=8;this.auto=true;this.skip=false;}
    set(n,t){
      this.auto=false;this.interval=n;
      if(this.last!==null) this.next=Math.max(t+1,this.last+n);
    }
    sample(t){
      if(t!==this.next) return false;
      if(this.auto) this.interval=t>=24 && t<84?12:8;
      this.last=t;this.next=t+this.interval;
      const beat=!this.skip;
      this.skip=false;
      return beat;
    }
  }
  return {Ring,Brain,World,Lamp};
})();
