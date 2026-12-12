// Sparse quadtree. The contact port receives only a touched centre,
// never the layout. Travel samples come from the delayed position.
export const widths=[.0625,.125,.25];
const key=([x,y],size)=>Math.floor(x/size)+','+Math.floor(y/size);
const middle=(point,size)=>point.map(v=>(Math.floor(v/size)+.5)*size);

export class Terrain {
  constructor(brain,parts,Register){
    brain.load(parts.consts);
    this.ring=()=>new brain.BitRing(parts.parts.bit_ring_b4_s2,3);
    this.levels=widths.map(()=>new Map());
    this.visits=new Register();
    this.clock=0;
  }
  write(point,blocked){
    let child=null;
    for(const [level,size] of widths.entries()){
      const id=key(point,size), cells=this.levels[level];
      if(!cells.has(id))cells.set(id,{center:middle(point,size),size,children:new Set(),
        get signal(){
          const out=this.bit?.out;
          return out ? (out[0]+out[1]+out[2])/3 : 0;
        }});
      const cell=cells.get(id);
      if(child)cell.children.add(child);
      // A positive child promotes the warning one level. Travel through
      // a sibling cannot erase it. Settle the shelf bit in memory time.
      const warning=child ? child.signal>.3 : blocked;
      if(warning && cell.signal<=.3){
        const bit=this.ring();
        for(let t=0;t<63;t++)bit.step(t<3 ? .9 : 0);
        cell.bit=bit;
      }
      if(!blocked){
        const coverage=child ? [...cell.children].reduce((n,c)=>n+(c.coverage??0),0)/4 : 1;
        cell.coverage=coverage;
        this.visits.write(cell,coverage,this.clock);
      }
      child=cell;
    }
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
    if(!d2)return null;
    let first=Infinity, found=null;
    function inspect(cell){
      if(cell.signal<=.3)return;
      const x=cell.center[0]-from[0], y=cell.center[1]-from[1];
      const t=(x*dx+y*dy)/d2, u=Math.max(0,Math.min(1,t));
      if(Math.hypot(x-u*dx,y-u*dy)>.12+cell.size/Math.SQRT2)return;
      if(cell.children.size){cell.children.forEach(inspect);return;}
      if(t>0 && t<1 && t<first){first=t;found=cell.center;}
    }
    this.levels.at(-1).forEach(inspect);
    return found;
  }
}
