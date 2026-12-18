// External school. This camera supplies lessons, never a drawing or reply.
window.makeCamera=async function(source){
  // Only lesson construction uses references. The pupil sees numerical exposures.
  const puppy=new Image();
  puppy.src="data:image/gif;base64,"+source;
  await puppy.decode();
  function exposure(a,b,c,soft){
    const sheet=document.createElement("canvas");
    sheet.width=sheet.height=80;
    const ctx=sheet.getContext("2d",{willReadFrequently:true});
    ctx.fillStyle="white";ctx.fillRect(0,0,80,80);
    if(a===0){
      const h=64*puppy.height/puppy.width;
      ctx.imageSmoothingQuality="high";
      ctx.drawImage(puppy,8,40-h/2,64,h);
    }else{
      ctx.font='52px "Segoe UI Emoji"';ctx.fillStyle="black";
      const token=["","🐕","🐈","🐇"][a],m=ctx.measureText(token);
      ctx.fillText(token,40+(m.actualBoundingBoxLeft-m.actualBoundingBoxRight)/2,
                    40+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);
    }
    const rgb=Array.from(ctx.getImageData(0,0,80,80).data).filter((_,i)=>i%4!==3);
    for(let y=0;y<80;y++)for(let x=0;x<80;x++){
      const i=3*(80*y+x);
      let color=null;
      if(b&&Math.min(x,y,79-x,79-y)<3)color=b===1?[210,48,57]:[36,98,190];
      if(c&&(x-(c===1?13:66))**2+(y-5)**2<=4)color=[28,24,17];
      if(color)for(let j=0;j<3;j++)rgb[i+j]=color[j];
    }
    if(soft)for(let y=0;y<80;y+=2)for(let x=0;x<80;x+=2)for(let j=0;j<3;j++){
      const i=3*(80*y+x)+j;
      rgb[i]=rgb[i+3]=rgb[i+240]=rgb[i+243]=Math.round((rgb[i]+rgb[i+3]+rgb[i+240]+rgb[i+243])/4);
    }
    return {ports:[a,b,c],rgb};
  }
  return exposure;
};
