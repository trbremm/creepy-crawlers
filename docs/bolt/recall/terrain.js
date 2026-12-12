import {upward,route,address} from './curved.js';
// Sparse quadtree. The contact port receives only a touched centre,
// never the layout. Travel samples come from the delayed position.
export const widths=[.0625,.125,.25];
const key=([x,y],size)=>Math.floor(x/size)+','+Math.floor(y/size);
const middle=(point,size)=>point.map(v=>(Math.floor(v/size)+.5)*size);

export class Terrain {
  constructor(brain,parts,Register,router){
    this.router=router;
    this.mode='both';
    this.banks=Array.from({length:6},()=>Array(128).fill(null));
    this.reads=0;
    brain.load(parts.consts);
    this.ring=()=>new brain.BitRing(parts.parts.bit_ring_b4_s2,3);
    this.levels=widths.map(()=>new Map());
    this.visits=new Register();
    this.clock=0;
  }
  store(cell){
    if(cell.signal>.3)return;
    const bit=this.ring();
    for(let t=0;t<63;t++)bit.step(t<3 ? .9 : 0);
    cell.bit=bit;
  }
  write(point,blocked){
    let child=null;
    const path=[];
    for(const [level,size] of widths.entries()){
      const id=key(point,size), cells=this.levels[level];
      if(!cells.has(id))cells.set(id,{center:middle(point,size),size,children:new Set(),
        get signal(){
          const out=this.bit?.out;
          return out ? (out[0]+out[1]+out[2])/3 : 0;
        }});
      const cell=cells.get(id);
      path.push(cell);
      if(child)cell.children.add(child);
      if(!blocked){
        const coverage=child ? [...cell.children].reduce((n,c)=>n+(c.coverage??0),0)/4 : 1;
        cell.coverage=coverage;
        this.visits.write(cell,coverage,this.clock);
      }
      child=cell;
    }
    if(!blocked)return;
    const [leaf]=route(this.router,[address(point)]);
    if(leaf===undefined)return;
    const bank=this.banks[Math.floor(point[1]*4)];
    const base=leaf&~15;
    const [place,,region]=path;
    bank[leaf]=place;
    this.store(place);
    const bits=bank.slice(base,base+16).map(cell=>Number(cell?.signal>.3));
    const [root,...patches]=upward(bits);
    // Drive each occupied patch from its own learned output. The
    // contact address alone cannot promote a warning.
    for(const patch of region.children){
      const index=(address(patch.center)-base)>>2;
      if(patches[index]>0)this.store(patch);
    }
    this.lastWarning={root,patches};
    if(root>0)this.store(region);
  }
  travel(point){
    const id=key(point,widths[0]);
    if(this.last===id)return;
    this.last=id;
    this.clock++;
    this.write(point,false);
  }
  familiarity(point){
    // Back off to the enclosing region if the exact place is new.
    for(const [level,size] of widths.entries()){
      const cell=this.levels[level].get(key(point,size));
      const record=cell && this.visits.read(cell);
      if(record)return record.recentMean;
    }
    return 0;
  }
  recall(from,to){
    const dx=to[0]-from[0],dy=to[1]-from[1],d2=dx*dx+dy*dy;
    this.reads=0;
    if(!d2)return null;
    let first=Infinity, found=null;
    for(const region of this.levels[2].values()){
      if(this.mode==='quiet-up' || region.signal<=.3)continue;
      const [cx,cy]=region.center;
      const u=Math.max(0,Math.min(1,((cx-from[0])*dx+(cy-from[1])*dy)/d2));
      if(Math.hypot(cx-from[0]-u*dx,cy-from[1]-u*dy)>.12+region.size/Math.SQRT2)continue;
      const base=address(region.center)&~15;
      const bank=this.banks[Math.floor(cy*4)];
      const requests=[];
      for(let quadrant=0;quadrant<4;quadrant++){
        const point=[cx+(quadrant&1 ? 1 : -1)/16,cy+(quadrant&2 ? 1 : -1)/16];
        const patch=this.levels[1].get(key(point,widths[1]));
        if(!patch || patch.signal<=.3)continue;
        for(let i=0;i<4;i++)requests.push(base+4*quadrant+i);
      }
      const delivered=route(this.router,requests,this.mode==='quiet-down');
      this.reads+=delivered.length;
      for(const leaf of delivered){
        const cell=bank[leaf];
        if(!cell || cell.signal<=.3)continue;
        const x=cell.center[0]-from[0], y=cell.center[1]-from[1];
        const t=(x*dx+y*dy)/d2;
        if(t<=0 || t>=1 || t>=first)continue;
        if(Math.hypot(x-t*dx,y-t*dy)>.12+cell.size/Math.SQRT2)continue;
        first=t;
        found=cell.center;
      }
    }
    return found;
  }
}
