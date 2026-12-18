"use strict";
// Analysis by synthesis. No access to editor, plan, example list or storage.
// Work in the generated board coordinates. A candidate must account for every pixel.
async function describeInk(image) {
  const {width:w,height:h,data}=image;
  if(w!==1200 || h!==780) throw Error("Use a full 1200 by 780 Garden print.");
  const sheet=document.createElement("canvas");
  sheet.width=w;sheet.height=h;
  const c=sheet.getContext("2d",{willReadFrequently:true});
  const pixels=()=>new Uint32Array(c.getImageData(0,0,w,h).data.buffer);
  const target=new Uint32Array(data.buffer,data.byteOffset,w*h);
  Pyro.kit(c).ground(w,h);
  const bare=pixels();
  // One connected horizontal projection per motif in the bounded family.
  let n=0, gap=100;
  for(let x=0;x<w;x++){
    let ink=false;
    for(let i=x;i<target.length;i+=w) if(target[i]!==bare[i]){ink=true;break;}
    if(ink){if(gap>8)n++;gap=0;}else gap++;
  }
  if(n<1 || n>4) throw Error("I need one to four separated motifs on this paper.");
  const palette=Object.entries(paints).map(([name,value])=>[name,parseInt(value.slice(1),16)]);
  const names=["luma","mora","nira","pavo"],caps=["dawn","dusk","noon","night"];
  const defs=[],uses=[],known=new Map();
  let attempts=0;
  for(let i=0;i<n;i++){
    const left=i?Math.floor(60+1080*i/n):0;
    const right=i===n-1?w:Math.floor(60+1080*(i+1)/n);
    const colors=new Map();
    for(let y=0;y<h;y++) for(let x=left;x<right;x++){
      const j=y*w+x;
      if(target[j]===bare[j])continue;
      const k=j*4,rgb=(data[k]<<16)+(data[k+1]<<8)+data[k+2];
      colors.set(rgb,(colors.get(rgb)||0)+1);
    }
    const seen=palette.filter(([,rgb])=>colors.get(rgb)>8)
      .sort((a,b)=>colors.get(b[1])-colors.get(a[1])).map(([name])=>name);
    function* candidates(){
      // Large regions in two paints favour an attached flower. This only
      // changes search order. Pixel verification remains mandatory.
      if(seen.includes("gold") && seen.length>1){
        for(const color of seen.filter(x=>x!=="gold")) for(let k=3;k<=8;k++)
          yield {body:"a "+color+" straight stem with "+k+" leaves on the left",cap:"a gold flower with 8 petals"};
      }
      for(const color of seen){
        for(const kind of ["circle","square","triangle","oval","star","rectangle"])
          yield {body:"a "+color+" "+kind};
        for(let count=3;count<=12;count++) yield {body:"a "+color+" flower with "+count+" petals"};
      }
      for(const color of seen) for(let k=3;k<=8;k++){
        if(seen.includes("gold")) yield {body:"a "+color+" straight stem with "+k+" leaves on the left",cap:"a gold flower with 8 petals"};
        yield {body:"a "+color+" tentacle curling right with "+k+" suckers on the left"};
        for(const side of ["left","right"]) yield {body:"a "+color+" straight stem with "+k+" leaves on the "+side};
      }
    }
    let found;
    outer: for(const obj of candidates()){
      const {body,cap}=obj;
      const text=body+(cap?". Draw "+cap+" at the tip":"");
      const scene=describe(text).scene;
      for(const mirror of [false,true]){
        if(++attempts%12===0) await new Promise(resolve=>setTimeout(resolve,0));
        const items=Array(n).fill(null);
        items[i]={scene,mirror,scale:1,angle:0};
        Garden.render(sheet,{items});
        const actual=pixels();
        let same=true;
        for(let y=0;y<h && same;y++) for(let j=y*w+left;j<y*w+right;j++)
          if(actual[j]!==target[j]){same=false;break;}
        if(same){found={body,cap,mirror};break outer;}
      }
    }
    if(!found)throw Error("I cannot reconstruct motif "+(i+1)+" exactly. Try an unscaled study or a supported shape.");
    const {body,cap,mirror}=found,key=body+"|"+(cap||"");
    if(!known.has(key)){
      let name=names[i];
      defs.push("A "+name+" is "+body+".");
      if(cap){
        defs.push("A "+caps[i]+" is "+cap+".");
        defs.push("A "+name+"bud is a "+name+" with a "+caps[i]+" at its tip.");
        name+="bud";
      }
      known.set(key,name);
    }
    uses.push("a "+(mirror?"mirrored ":"")+known.get(key));
  }
  const text=defs.concat("Draw "+uses.join(" beside ")+".").join("\n");
  const steps=Garden.parse(text);
  Garden.render(sheet,Garden.compile(steps,steps.map(()=>24)));
  if(!pixels().every((v,i)=>v===target[i])) throw Error("The reconstruction differs. No verified description.");
  return {text,attempts,n};
}
