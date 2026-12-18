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
  // Local leave-one-out squared-error savings. Score signed detail relative
  // to the patch mean, independently of the caption and drawing readouts.
  function savings(rows,indices){
    const s=new Float64Array(roots), values=new Float64Array(rows.length);
    for(let slot=0;slot<g.slots.length;slot++){
      const group=indices.map(i=>rows[i].ports[slot]);
      const count=Array(g.slots[slot]).fill(0);
      for(const id of group)count[id]++;
      const sums=new Float64Array(count.length);
      for(let r=0;r<roots;r++){
        let delta=0;
        for(let k=0;k<c;k++)for(let j=0;j<area;j++){
          sums.fill(0);
          let total=0;
          for(let i=0;i<rows.length;i++){
            const rgb=rows[i].rgb;
            let mean=0;
            for(let u=0;u<area;u++)mean+=rgb[pixel(r,u)*c+k]/area;
            const v=rgb[pixel(r,j)*c+k]-mean;
            values[i]=v;
            sums[group[i]]+=v;
            total+=v;
          }
          for(let i=0;i<rows.length;i++){
            const id=group[i], v=values[i];
            if(count[id]<2)continue;
            const base=(total-v)/(rows.length-1);
            const conditional=(sums[id]-v)/(count[id]-1);
            delta+=(v-base)**2-(v-conditional)**2;
          }
        }
        s[r]=Math.max(s[r],delta);
      }
    }
    return s;
  }
  // The mean-color receptor alone is blind to equal-mean textures.
  // Route range through the same depth and spatial links before division.
  function request(rows,price,split=false){
    if(d.arm!=="ask"||!Number.isFinite(price)||price<0||
       !Array.isArray(rows)||rows.length!==d.interval)throw Error("bad request");
    const inputs=rows.map(({rgb})=>{
      pool(rgb); // validate first exposure
      const x=new Float64Array(mesh.count*c);
      for(let r=0;r<roots;r++)for(let k=0;k<c;k++){
        let lo=255,hi=0;
        for(let j=0;j<area;j++){
          const v=rgb[pixel(r,j)*c+k];
          lo=Math.min(lo,v);hi=Math.max(hi,v);
        }
        // Only unsplit regions compete for new tissue.
        if(!leaves[r])x[mesh.start[r]*c+k]=(hi-lo)/255;
      }
      return x;
    });
    return pupil.compete(inputs,price,split);
  }
  function practice(experience){
    const displaced=d.arm==="displaced";
    const paired=d.arm==="ask"||d.arm==="agreement"||d.arm==="average";
    const rows=(displaced||d.arm==="informed"||paired)?experience.rows:experience;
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
    const eligible=[];
    for(let r=0;r<roots;r++){
      quiet[r]=peak[r]<d.quiet?Math.min(d.patience,quiet[r]+1):0;
      if(displaced)next[r]=forced[(r+roots/2)%roots];
      else if(d.arm!=="full" && d.arm!=="small"){
        if(peak[r]>d.divide){
          if(d.capacity && !leaves[r])eligible.push(r);
          else next[r]=1;
        }
        if(leaves[r] && (d.capacity || d.arm==="adaptive" || d.arm==="unprotected") && quiet[r]===d.patience){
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
    if(d.capacity){
      // Quiet and contact protection are unchanged. Only vacancies are
      // contested. The examiner's mask exists exclusively in the control.
      const blocked=d.arm==="informed"?array(experience.blocked,1):null;
      const ids=rows.map((_,i)=>i);
      if(d.arm==="scrambled"){
        let seed=g.founder.seed;
        for(let i=ids.length-1;i>0;i--){
          seed=(Math.imul(seed,1664525)+1013904223)>>>0;
          const j=seed%(i+1);
          [ids[i],ids[j]]=[ids[j],ids[i]];
        }
      }
      let score=new Float64Array(roots);
      if(paired){
        const views=experience.views;
        if(!Array.isArray(views)||views.length!==rows.length||
           !views.every(v=>(d.arm==="ask" && v===null)||Array.isArray(v)&&v.length===w*h*c&&
             v.every(x=>Number.isInteger(x)&&x>=0&&x<=255)))throw Error("bad second exposure");
        if(d.arm==="average"){
          const means=rows.map(({ports,rgb},i)=>({ports,rgb:rgb.map((v,j)=>(v+views[i][j])/2)}));
          score=savings(means,ids);
        }else{
          score=savings(rows,ids);
          for(let r=0;r<roots;r++)for(let i=0;i<rows.length;i++)for(let k=0;k<c;k++){
            if(views[i]===null)continue;
            let sum=0,squares=0;
            for(let j=0;j<area;j++){
              const p=pixel(r,j)*c+k;
              const diff=rows[i].rgb[p]-views[i][p];
              sum+=diff;squares+=diff*diff;
            }
            score[r]-=squares-sum*sum/area;
          }
        }
      }else if(d.arm==="predict"||d.arm==="scrambled")score=savings(rows,ids);
      eligible.sort((a,b)=>score[b]-score[a]||peak[b]-peak[a]||a-b);
      let free=d.capacity-next.reduce((a,b)=>a+b,0);
      if(free<0)throw Error("over capacity");
      for(const r of eligible){
        if(!free)break;
        if(blocked?.[r])continue;
        next[r]=1;splits++;free--;
      }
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
  return {request,practice,save,draw,describe,exchange:(a,b)=>pupil.exchange(a,b)};
}
