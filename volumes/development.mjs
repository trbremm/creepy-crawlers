// The only continuing state is the live topology, local quiet clocks and contacts.
import {develop} from './shared_picture.mjs';

export function germinate(board, saved, mode="live"){
  const g=board.gene, d=g.development, [w,h,c,depth]=g.shape;
  const span=d.span, area=span*span, cols=w/span, roots=w*h/area, stride=g.contacts*c;
  function array(values,max){
    if(!Array.isArray(values)||values.length!==roots||
       !values.every(x=>Number.isSafeInteger(x)&&x>=0&&x<=max))throw Error("invalid anatomy");
    return values.slice();
  }
  let leaves=saved==null?Array(roots).fill(+(d.arm==="full")):array(saved.leaves,1);
  let quiet=saved==null?Array(roots).fill(0):array(saved.quiet,d.patience);
  let age=saved==null?0:saved.age;
  if(!Number.isSafeInteger(age)||age<0||age%d.interval||
     (saved!=null && typeof saved.weights!=="string"))throw Error("invalid lifetime");
  const pixel=(r,j)=>((Math.floor(r/cols)*span+Math.floor(j/span))*w+(r%cols)*span+j%span);

  function layout(mask){
    const owner=new Uint32Array(w*h), start=[], sizes=[];
    for(let r=0;r<roots;r++){
      start.push(sizes.length);
      for(let j=0;j<area;j++){
        if(j===0||mask[r])sizes.push(mask[r]?1:area);
        owner[pixel(r,j)]=sizes.length-1;
      }
    }
    const pairs=[], seen=new Set();
    function link(i,j){
      const a=owner[i],b=owner[j], key=Math.min(a,b)*sizes.length+Math.max(a,b);
      if(a!==b&&!seen.has(key)){seen.add(key);pairs.push([a,b]);}
    }
    for(let i=0;i<owner.length;i++){
      if(i%w)link(i,i-1);
      if(i>=w)link(i,i-w);
    }
    return {start,owner,pairs,sizes,count:sizes.length};
  }
  let mesh=layout(leaves);
  function open(weights){
    const local={...g,shape:[mesh.count,1,c,depth]};
    return develop({...board,gene:local},weights,mode,mesh.pairs);
  }
  let pupil=open(saved?.weights);

  function pool(rgb){
    if(rgb.length!==w*h*c||!rgb.every(v=>Number.isInteger(v)&&v>=0&&v<=255))
      throw Error("invalid exposure");
    const result=Array(mesh.count*c).fill(0);
    for(let p=0;p<w*h;p++)for(let k=0;k<c;k++)result[mesh.owner[p]*c+k]+=rgb[p*c+k];
    return result.map((v,i)=>Math.round(v/mesh.sizes[Math.floor(i/c)]));
  }
  function draw(ids,split){
    const pixels=pupil.draw(ids,split);
    return Array.from({length:w*h*c},(_,i)=>pixels[mesh.owner[Math.floor(i/c)]*c+i%c]);
  }
  function describe(rgb,split){return pupil.describe(pool(rgb),split);}
  function counts(){
    return {patches:mesh.count,sites:mesh.count*c*depth,contacts:mesh.count*stride,
            spatialEdges:mesh.pairs.length*c*depth};
  }
  function practice(experience){
    const displaced=d.arm==="displaced";
    const rows=displaced?experience.rows:experience;
    if(!Array.isArray(rows)||rows.length!==d.interval)throw Error("one complete exposure interval required");
    // Disagreement among receptors sharing a site. No access to cue meanings,
    // exam labels, the phase name or a desired number of cells.
    const peak=new Float64Array(roots);
    for(const {rgb} of rows){
      if(rgb.length!==w*h*c)throw Error("invalid input size");
      for(let r=0;r<roots;r++)for(let k=0;k<c;k++){
        let lo=255,hi=0;
        for(let j=0;j<area;j++){
          const v=rgb[pixel(r,j)*c+k];
          lo=Math.min(lo,v);hi=Math.max(hi,v);
        }
        peak[r]=Math.max(peak[r],(hi-lo)/255);
      }
    }
    const before=counts(), next=leaves.slice();
    const weights=new Float32Array(Uint8Array.from(atob(pupil.save()),x=>x.charCodeAt(0)).buffer);
    const forced=displaced?array(experience.control,1):null;
    let protectedCount=0, splits=0, merges=0;
    for(let r=0;r<roots;r++){
      quiet[r]=peak[r]<d.quiet?Math.min(d.patience,quiet[r]+1):0;
      if(displaced)next[r]=forced[(r+roots/2)%roots];
      else if(d.arm!=="full" && d.arm!=="small"){
        if(peak[r]>d.divide)next[r]=1;
        if(leaves[r] && (d.arm==="adaptive" || d.arm==="unprotected") && quiet[r]===d.patience){
          let disagreement=0;
          for(let t=0;t<stride;t++){
            const start=mesh.start[r]*stride+t;
            let mean=0;
            for(let j=0;j<area;j++)mean+=weights[start+j*stride]/area;
            for(let j=0;j<area;j++)disagreement=Math.max(disagreement,Math.abs(weights[start+j*stride]-mean));
          }
          if(d.arm==="unprotected" || disagreement<=d.protect)next[r]=0;
          else protectedCount++;
        }
      }
      if(next[r]>leaves[r])splits++;
      if(next[r]<leaves[r])merges++;
    }
    if(splits||merges){
      const enlarged=layout(next), inherited=new Float32Array(enlarged.count*stride);
      for(let r=0;r<roots;r++)for(let j=0;j<area;j++){
        const a=(mesh.start[r]+(leaves[r]?j:0))*stride;
        const b=(enlarged.start[r]+(next[r]?j:0))*stride;
        for(let t=0;t<stride;t++)inherited[b+t]+=weights[a+t]/(next[r]?1:area);
      }
      mesh=enlarged;leaves=next;
      let raw="";
      for(const byte of new Uint8Array(inherited.buffer))raw+=String.fromCharCode(byte);
      pupil=open(btoa(raw));
    }
    pupil.practice(rows.map(({rgb,ports})=>({ports,rgb:pool(rgb)})));
    age+=rows.length;
    return {age,before,after:counts(),splits,merges,protectedCount,leaves:leaves.slice()};
  }
  function save(){return {age,leaves:leaves.slice(),quiet:quiet.slice(),weights:pupil.save()};}
  return {practice,save,draw,describe,exchange:(a,b)=>pupil.exchange(a,b)};
}
