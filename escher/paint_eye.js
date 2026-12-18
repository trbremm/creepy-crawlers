// Reduce the whole image to swatches and a few spatial statistics.
async url=>{
  const im=new Image(); im.src=url; await im.decode();
  const c=document.createElement("canvas"),w=c.width=960,h=c.height=Math.round(960*im.height/im.width);
  const ctx=c.getContext("2d");ctx.drawImage(im,0,0,w,h);
  const d=ctx.getImageData(0,0,w,h).data;
  const samples=[], lum=new Float32Array(w*h);
  for(let i=0;i<lum.length;i++){
    const [r,g,b]=d.subarray(4*i,4*i+3);
    lum[i]=.3*r+.6*g+.1*b;
    if(i%37===0)samples.push([r,g,b]);
  }
  let xx=0,yy=0,xy=0,grain=0,n=0;
  for(let y=9;y<h-9;y++)for(let x=9;x<w-9;x++){
    const i=y*w+x,a=lum[i+8]-lum[i-8],b=lum[i+8*w]-lum[i-8*w];
    if(a*a+b*b<1800){xx+=a*a;yy+=b*b;xy+=a*b;}
    grain+=Math.abs(lum[i]-(lum[i-1]+lum[i+1]+lum[i-w]+lum[i+w])/4);n++;
  }
  const dist=([r,g,b],[x,y,z])=>(r-x)**2+(g-y)**2+(b-z)**2;
  let palette=[samples[0]], counts;
  const nearest=samples.map(()=>Infinity);
  while(palette.length<24){
    const last=palette.at(-1);
    let far=0;
    samples.forEach((s,i)=>{
      nearest[i]=Math.min(nearest[i],dist(s,last));
      if(nearest[i]>nearest[far])far=i;
    });
    if(nearest[far]<4)break;
    palette.push(samples[far]);
  }
  for(let pass=0;pass<14;pass++){
    const sums=palette.map(()=>[0,0,0]); counts=palette.map(()=>0);
    for(const s of samples){
      let j=0;
      for(let k=1;k<palette.length;k++)if(dist(s,palette[k])<dist(s,palette[j]))j=k;
      counts[j]++;s.forEach((v,k)=>sums[j][k]+=v);
    }
    palette=sums.map((p,j)=>counts[j]?p.map(v=>v/counts[j]):palette[j]);
  }
  return {palette:palette.map(p=>p.map(Math.round)),counts,
    grain:+(grain/n).toFixed(3),angle:+(Math.atan2(-2*xy,yy-xx)/2).toFixed(3)};
}