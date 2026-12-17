"use strict";
// Controlled print channel. Classification only receives pixels at fixed pitch.
const PrintReader=(()=>{
  const alphabet=" abcdefghijklmnopqrstuvwxyz0123456789.,";
  const w=19,h=28;
  function print(text,font="monospace"){
    const sheet=document.createElement("canvas");
    sheet.width=w*text.length; sheet.height=h;
    const c=sheet.getContext("2d",{willReadFrequently:true});
    c.font="20px "+font;
    c.textAlign="center";
    for(let i=0;i<text.length;i++) c.fillText(text[i],w*i+9,21);
    return sheet;
  }
  function bits(sheet,i){
    const rgba=sheet.getContext("2d").getImageData(w*i,0,w,h).data;
    const a=[];
    for(let k=3;k<rgba.length;k+=4) a.push(rgba[k]>96?1:0);
    return a.join("");
  }
  const bank=print(alphabet);
  const known=new Map([...alphabet].map((c,i)=>[bits(bank,i),c]));
  function read(sheet){
    if(sheet.height!==h || sheet.width%w) throw Error("Check the printed grid.");
    let out="";
    for(let i=0;i<sheet.width/w;i++) out+=known.get(bits(sheet,i))??"?";
    return out;
  }
  function channel(text,font){
    const lines=text.normalize("NFKC").toLowerCase().split("\n");
    if(text.length>2400 || lines.length>32 || lines.some(s=>s.length>400))
      throw Error("Use up to 32 short lines.");
    return lines.map(line=>{
      if(!line) return "";
      const result=read(print(line,font));
      if(result.includes("?")) throw Error("Unrecognised print. Use letters, numbers, commas and periods.");
      return result;
    }).join("\n");
  }
  return {print,read,bits,channel,alphabet};
})();
