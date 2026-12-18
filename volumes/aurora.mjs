import {develop as parent} from './lumen_release.mjs';

// Signed addresses guard against wraparound. Age on access is equivalent
// to decaying every unvisited cell at each sensory tick.
export function develop(board,saved){
  const {trail,...base}=saved??{};
  const core=parent(board,saved?base:undefined);
  const {directions:n,side,spacing}=board.inquiry,g=board.trail;
  const mod=x=>((x%side)+side)%side;
  const key=(x,y)=>mod(x)*side+mod(y);
  const axes=Array.from({length:n},(_,i)=>[Math.cos(2*Math.PI*i/n),Math.sin(2*Math.PI*i/n)]);
  const s=saved?structuredClone(trail):{ticks:0,sites:{},wave:Array(n).fill(0)};
  const unit=x=>Number.isFinite(x)&&x>=0&&x<=1;
  if(!s||s.ticks!==(base.inquiry?.ticks??0)||!Array.isArray(s.wave)||
      s.wave.length!==n||!s.wave.every(unit)||!s.sites||Array.isArray(s.sites))
    throw Error('Invalid trail');
  for(const [id,c] of Object.entries(s.sites)){
    if(![c.x,c.y,c.tick].every(Number.isSafeInteger)||String(key(c.x,c.y))!==id||
       c.tick<1||c.tick>s.ticks||!unit(c.value))throw Error('Invalid trail site');
  }
  function read(x,y){
    const c=s.sites[key(x,y)];
    return c&&c.x===x&&c.y===y?c.value*g.retention**(s.ticks-c.tick):0;
  }
  return {
    dream:core.dream,
    save:()=>({...core.save(),trail:structuredClone(s)}),
    sense(p,cut={}){
      const o=core.sense(p,cut);
      s.ticks++;
      if(cut.disconnected||cut.sensor==='velocity'||!p.ports?.velocity)return o;
      const [x,y]=o.inquiry.xy.map(z=>Math.round(z/spacing));
      const here=read(x,y);
      if(!cut.freeze&&!cut.noWrite&&!cut.noTrailWrite){
        s.sites[key(x,y)]={x,y,tick:s.ticks,value:here+g.uptake*(1-here)};
        s.wave=axes.map(([u,v],i)=>{
          const near=read(x+Math.round(u),y+Math.round(v));
          return (1-2*g.spread)*near+g.spread*(s.wave[(i+n-1)%n]+s.wave[(i+1)%n]);
        });
      }
      if(cut.muteTrail)return o;
      let u=Math.cos(o.heading),v=Math.sin(o.heading);
      axes.forEach(([a,b],i)=>{
        const load=2*g.coupling*s.wave[(i+(cut.reverseTrail?n/2:0))%n]/n;
        u-=load*a;v-=load*b;
      });
      const heading=Math.atan2(v,u);
      return {...o,heading,actions:{...o.actions,roll:[o.speed,heading]}};
    }
  };
}
