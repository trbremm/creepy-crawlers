// A shared receptive field drives a sheet of candidate visual addresses.
// The motion pupil receives successive displacements, never camera coordinates.
import {germinate} from './development.mjs';
import {develop} from './escher.mjs';
import {tissue} from './voice.mjs';

export function track(board, picture, saved, cut={}) {
  const g=board.gene, r=g.radius, side=2*r+1, n=side*side;
  const eye=germinate(board.picture,picture);
  const motion=develop(board.motion,saved?.motion);
  const map=tissue(board.sheet);
  const front=Array.from({length:n},(_,i)=>i),back=front.map(i=>i+(board.sheet.shape[2]-1)*n);
  const gain=map.pulse(front,front.map(()=>1),back)[0];
  const offsets=front.map(i=>[i%side-r,Math.floor(i/side)-r]);
  const index=(p,dx,dy)=>((Math.floor(p/80)+dy+80)%80)*80+(p%80+dx+80)%80;
  const shifted=offsets.map(([x,y])=>Uint16Array.from({length:6400},(_,i)=>index(i,x,y)));
  // Average balanced emissions of the saved contacts. No test frame enters here.
  const template=new Float64Array(6400);
  for(let i=0;i<12;i++){
    const image=eye.draw([i%4,i%3,(i+1)%3],cut.form);
    for(let j=0;j<image.length;j++) template[Math.floor(j/3)]+=image[j]/36;
  }
  function normalize(v){
    const mean=v.reduce((s,x)=>s+x,0)/v.length;
    let norm=0;
    for(let i=0;i<v.length;i++){v[i]-=mean;norm+=v[i]*v[i];}
    norm=Math.sqrt(norm)||1;
    for(let i=0;i<v.length;i++)v[i]/=norm;
  }
  normalize(template);
  function locate(rgb){
    if(rgb.length!==19200 || !rgb.every(x=>Number.isInteger(x)&&x>=0&&x<256))
      throw Error('Expected 80 square RGB');
    const light=Float64Array.from(template,(_,i)=>(rgb[3*i]+rgb[3*i+1]+rgb[3*i+2])/3);
    normalize(light);
    return address(light,template,false);
  }
  function address(light,filter,paired){
    const input=shifted.map(address=>{
      let sum=0;
      for(let j=0;j<address.length;j++)sum+=filter[j]*light[address[j]];
      return sum;
    });
    const output=map.pulse(front,input,back,{split:cut.position});
    if(paired)for(let i=0;i<n;i++)output[i]=Math.abs(output[i]);
    const best=front.reduce((a,b)=>output[a]>=output[b]?a:b);
    const peak=output[best]/gain;
    if(paired)return {seen:peak>=g.contrast?offsets[best]:null,peak};
    return {winner:peak>=g.floor?best:null,peak};
  }

  // A paired exposure asks where two known contrasts occurred.
  // Both position maps receive the entire change; no part boxes.
  let previous=null,filters=null;
  function difference(rgb){
    if(rgb.length!==19200)throw Error('wrong exposure');
    if(!previous){previous=rgb;return null;}
    if(cut.register){
      const light=image=>{
        const values=Float64Array.from(template,(_,i)=>image[3*i]+image[3*i+1]+image[3*i+2]);
        normalize(values);
        return values;
      };
      // Reuse the same sheet for camera motion, with the earlier view as query.
      const move=address(light(rgb),light(previous),false);
      if(move.winner===null){previous=null;return [null,null];}
      const inverse=shifted[n-1-move.winner];
      previous=previous.map((_,j)=>previous[3*inverse[Math.floor(j/3)]+j%3]);
    }
    const field=Float64Array.from(template,(_,i)=>{
      const j=i*3;
      return rgb[j]+rgb[j+1]+rgb[j+2]-previous[j]-previous[j+1]-previous[j+2];
    });
    previous=null;
    normalize(field);
    if(!filters){
      const base=eye.draw([0,0,0],cut.form);
      filters=[[1,0,0],[0,1,0]].map(ids=>{
        const alt=eye.draw(ids,cut.form);
        const f=Float64Array.from(template,(_,i)=>{
          const j=i*3;
          return alt[j]+alt[j+1]+alt[j+2]-base[j]-base[j+1]-base[j+2];
        });
        normalize(f);
        return f;
      });
    }
    return filters.map(f=>address(field,f,true));
  }
  let last=saved?.last??null, pending=saved?.pending??null, future=saved?.future??null;
  const delta=(a,b)=>{
    const x=b[0]-a[0], y=b[1]-a[1];
    return Math.max(Math.abs(x),Math.abs(y))<=1 ? 3*(y+1)+x+1 : null;
  };
  function step(rgb,learn=false){
    const {winner,peak}=locate(rgb);
    const seen=winner===null?null:offsets[winner];
    const forecast=future;
    const move=last && seen ? delta(last,seen) : null;
    if(learn && pending && move!==null)
      for(let i=0;i<g.repeats;i++)motion.practice(pending,move,false);
    pending=null;future=null;
    if(move!==null){
      pending=Array.from({length:25},(_,i)=>+(i===move));
      const d=motion.look(pending,{split:cut.motion}).action;
      if(d<9)future=[seen[0]+d%3-1,seen[1]+Math.floor(d/3)-1];
    }
    last=seen;
    let ports=null;
    if(!learn && winner!==null){
      const ids=shifted[cut.fixed?r*side+r:winner];
      const aligned=rgb.map((_,j)=>rgb[3*ids[Math.floor(j/3)]+j%3]);
      ports=eye.describe(aligned,cut.picture).ports;
    }
    return {seen,peak,forecast,ports};
  }
  return {step,difference,save:()=>({last,pending,future,motion:motion.save()})};
}
