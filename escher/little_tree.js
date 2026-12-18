// A supplied composition. Every daub takes its centreline from the frozen pen.
({profile,marks,seed,swap=false} )=>{
  const canvas=document.createElement('canvas'),W=canvas.width=1200,H=canvas.height=900;
  const g=canvas.getContext('2d',{willReadFrequently:true});
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const jitter=()=>rand()*2-1;
  const {palette,counts,grain,angle}=profile;
  const pick=score=>palette.filter((p,i)=>counts[i]>50).sort((a,b)=>score(...b)-score(...a))[0];
  const paper=pick((r,g,b)=>r+g+b), bark=pick((r,g,b)=>-r-g-b);
  const sky=pick((r,g,b)=>b-r),deep=pick((r,g,b)=>b+g-2.6*r);
  const yellow=pick((r,g,b)=>r+g-2*b),moss=pick((r,g,b)=>g-.7*r-.8*b-.5*Math.abs(r-g)-.14*r);
  const rust=pick((r,g,b)=>r-g-.1*b);
  const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
  const rgb=(p,v=0)=>'rgb('+p.map(x=>Math.round(x+v)).join(',')+')';
  const blue=swap?yellow:sky,gold=swap?sky:yellow;
  const light=mix(paper,[255,246,209],.53);
  g.fillStyle=rgb(paper);g.fillRect(0,0,W,H);
  let strokes=0;
  function brush(x,y,u,v,width,colour,bend=0,wet=.7,cue=1,taper=.32){
    const dx=u-x,dy=v-y,len=Math.hypot(dx,dy),nx=-dy/len,ny=dx/len;
    if(len<.2)return;
    const points=marks[cue].map(([t,q])=>[x+dx*t+nx*q*bend,y+dy*t+ny*q*bend,t]);
    strokes++;
    const hairs=Math.ceil(width*1.35+4);
    for(let i=0;i<hairs;i++){
      const offset=jitter()*.5,edge=Math.abs(offset)*2;
      const start=Math.floor(rand()**2*(1+4*edge)),end=32-Math.floor(rand()**2*(2+5*edge));
      const drag=jitter()*width*.13;
      g.beginPath();
      for(let j=start;j<=end;j++){
        const [px,py,t]=points[j],z=width*offset*(1-t*taper)+drag*t+jitter()*.46;
        const f=width*.25*offset*Math.sin(i*3.1);
        g.lineTo(px+nx*z-ny*f,py+ny*z+nx*f);
      }
      g.strokeStyle=rgb(colour,jitter()*(13+grain*2));
      g.lineWidth=.35+rand()*(wet*2.9+.38);
      g.globalAlpha=(.28+.7*rand())*wet;
      g.stroke();
    }
  }
  function sweep(x,y,span,w,a,col,wet=.8,bow=0){
    const dx=Math.cos(a)*span/2,dy=Math.sin(a)*span/2;
    brush(x-dx,y-dy,x+dx,y+dy,w,col,bow,wet,1,.08);
  }
  const drift=angle*.68;
  // Open canvas around a field of crossing sky strokes.
  for(let i=0;i<195;i++){
    const a=rand()*6.283,r=Math.sqrt(rand()),x=600+450*r*Math.cos(a),y=440+337*r*Math.sin(a);
    const tint=mix(blue,light,.12+rand()*.46);
    sweep(x,y,145+rand()*290,38+rand()*100,drift+jitter()*.31,
      mix(tint,paper,r>.86?.42:0),.37+rand()*.41,jitter()*23);
  }
  for(let i=0;i<65;i++){
    const x=135+rand()*940,y=130+rand()*530;
    sweep(x,y,100+rand()*230,25+rand()*100,drift+jitter()*.19,
      mix(blue,deep,rand()),.2+rand()*.45,jitter()*17);
  }
  for(let i=0;i<40;i++){
    sweep(565+jitter()*215,503+jitter()*138,160+rand()*160,44+rand()*80,
      drift+jitter()*.25,mix(light,paper,rand()*.6),.42,jitter()*14);
  }
  // Bank with broken earth, slanting grass and roots.
  for(let i=0;i<370;i++){
    const t=jitter(),x=568+t*368,h=(1-t*t),y=645+31*t*t+rand()*104*h;
    sweep(x,y,12+rand()*105,6+rand()*36,drift+jitter()*.56,
      mix(mix(bark,rust,rand()),paper,(y-645)/125),.38+rand()*.56,jitter()*5);
  }
  for(let i=0;i<225;i++){
    const t=jitter(),x=575+t*365,y=623+49*t*t+rand()*42;
    sweep(x,y,23+rand()*122,4+rand()*20,-.08+.22*t+jitter()*.21,
      mix(mix(bark,moss,rand()),paper,rand()*.54),.77,jitter()*5);
  }
  const tips=[];
  function limb(x,y,a,len,w,level,curve){
    const dx=Math.cos(a)*len,dy=Math.sin(a)*len,u=x+dx,v=y+dy;
    const tone=mix(bark,rust,.06+rand()*.22);
    // Wet paint at the joint bridges the dry ends of the bristles.
    g.globalAlpha=.91;g.strokeStyle=rgb(tone);g.lineWidth=w*.47;
    g.beginPath();
    for(const [t,q] of marks[1])g.lineTo(x+dx*t-dy/len*q*curve,y+dy*t+dx/len*q*curve);
    g.stroke();
    brush(x,y,u,v,w,tone,curve,.99,1,.49);
    brush(x+w*.24,y,u+w*.12,v,w*.27,mix(tone,paper,.42),curve,.88,1,.6);
    brush(x-w*.18,y,u-w*.1,v,w*.36,mix(bark,[20,10,26],.41),curve,.96,1,.38);
    if(!level){tips.push([u,v]);return;}
    const fork=.37+rand()*.38;
    limb(u,v,a+fork,len*(.56+.22*rand()),w*.54,level-1,jitter()*len*.11);
    limb(u,v,a-fork*.81,len*(.5+.25*rand()),w*.49,level-1,jitter()*len*.13);
    if(level>1)limb(u,v,a+.06,len*.73,w*.44,level-1,jitter()*len*.12);
  }
  const root=[523,647];
  brush(...root,526,484,55,bark,23,1,1,.48);
  brush(536,648,536,484,15,mix(bark,paper,.45),22,.84,1,.75);
  for(let i=0;i<9;i++)brush(520+jitter()*12,594+rand()*40,524+jitter()*128,659+jitter()*10,
    8+rand()*18,mix(bark,rust,rand()*.44),jitter()*13,.95,1,.92);
  limb(526,495,-1.25,121,32,3,14);
  limb(525,509,-2.36,131,24,3,-19);
  limb(524,482,-.62,136,22,3,19);
  function foliage(x,y,col,size,wet){
    const l=(12+rand()*55)*size;
    sweep(x,y,l,(6+rand()*24)*size,drift+jitter()*.49,col,wet,jitter()*l*.12);
  }
  for(const [x,y] of tips.sort((a,b)=>b[1]-a[1])){
    for(let j=0;j<21;j++){
      const t=jitter(),s=jitter(),px=x+t*54+27,py=y+s*32-t*16;
      const base=mix(moss,gold,.48+rand()*.52);
      const colour=s>.38?mix(base,bark,rand()*.49):mix(base,light,rand()*.4);
      foliage(px,py,colour,.5+rand()*1.34,.66+rand()*.33);
    }
  }
  for(const [x,y] of tips){
    for(let j=0;j<15;j++){
      const t=jitter(),s=jitter(),px=x+t*66+42,py=y+s*37-t*23-17;
      foliage(px,py,mix(gold,light,rand()**3*.83),.15+rand()*.85,.96);
    }
  }
  for(let i=0;i<260;i++){
    const t=jitter(),x=564+t*332,y=628+t*t*42+jitter()*14;
    const k=rand();
    sweep(x,y,8+rand()*37,2+rand()*7,k>.46?drift+jitter()*.4:-.06,
      mix(moss,k>.72?gold:paper,rand()*.87),.86,jitter()*3);
  }
  for(let i=0;i<100;i++){
    const x=800+rand()*230,y=240+rand()*316;
    foliage(x,y,mix(gold,paper,rand()*.5),.09+rand()*.35,.87);
  }
  // Fixed loom, with relief amplitude measured from the reference.
  const pixels=g.getImageData(0,0,W,H),d=pixels.data;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const i=4*(y*W+x);
    const weave=Math.sin(x*2.3)*Math.cos(y*2.08)+.53*Math.sin(y*2.07)+.35*Math.cos(x*2.31);
    const z=grain*(weave*1.88+jitter()*1.87);
    for(let k=0;k<3;k++)d[i+k]+=z;
  }
  g.putImageData(pixels,0,0);
  return {url:canvas.toDataURL(),strokes,swatches:{paper,bark,sky,deep,yellow,moss,rust}};
}