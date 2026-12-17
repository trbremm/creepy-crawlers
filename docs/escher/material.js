// Every sample reads the same unaltered drawing. No path, outline or image
// is painted for the material. The lamp vector comes from Escher's light field.
function materialStudy(ctx) {
  const pupil=develop(wavePupil.board,wavePupil.state);
  const scene={mode:'paper',x:448,y:285,radius:157,gap:210,reverse:false,plain:false};
  const W=ctx.canvas.width,H=ctx.canvas.height;
  const clamp=(n,m)=>Math.max(0,Math.min(m,n));
  function apply(time,dark,cut='') {
    const {mode,x,y,radius:R,gap,reverse,plain}=scene;
    if(mode==='paper') return;
    const wave=mode==='water',metal=mode==='silver';
    const A=wave?R*2.35:R*1.35;
    const L=Math.floor(Math.max(0,x-A-gap/2)),T=Math.floor(Math.max(0,y-A));
    const B=Math.ceil(Math.min(H,y+A)),D=Math.ceil(Math.min(W,x+A+gap/2));
    const frame=ctx.getImageData(0,0,W,H), out=frame.data, src=out.slice();
    const lx=-Math.cos(dark),ly=-Math.sin(dark);
    // Evaluate each distinct pair once per frame. Interpolate signed
    // displacements between the discrete motor responses.
    const response=[];
    if(wave) for(let i=0;i<7;i++) for(let j=0;j<7;j++)
      response.push((pupil.respond(i,j)-6)/3);
    function mix(a,b) {
      const i=clamp(3+3*a,6),j=clamp(3+3*b,6);
      const u=Math.min(5,Math.floor(i)),v=Math.min(5,Math.floor(j));
      const f=i-u,h=j-v,k=u*7+v;
      return (1-f)*((1-h)*response[k]+h*response[k+1])+f*((1-h)*response[k+7]+h*response[k+8]);
    }
    function ripple(d) {
      if(d>=A) return 0;
      const fall=1-(d/A)**2;
      return Math.sin(d*.079-time*4.4)*fall*fall*Math.min(1,d/26)/(d||1);
    }
    for(let row=T;row<B;row++) for(let col=L;col<D;col++) {
      const X=col-x,Y=row-y;
      let u=col,v=row,shine=0,shade=0,cool=0;
      if(wave) {
        const ax=X+gap/2,bx=X-gap/2;
        const a=ripple(Math.hypot(ax,Y)),b=cut==='one'?0:ripple(Math.hypot(bx,Y))*(reverse?-1:1);
        if(!a&&!b) continue;
        const dx=mix(a*ax,b*bx),dy=mix(a*Y,b*Y);
        if(Math.abs(dx)+Math.abs(dy)<1e-8) continue;
        u+=dx*13;v+=dy*13;
        const slope=dx*lx+dy*ly;
        shine=Math.max(0,slope)*.63;
        shade=Math.max(0,-slope)*.37;
        cool=.16*(dx*dx+dy*dy);
      } else {
        const r2=(X*X+Y*Y)/(R*R);
        if(r2>=1.82) continue;
        const t=(X*lx+Y*ly)/R, cross=(X*ly-Y*lx)/R;
        const shadow=(t+.16)**2+cross*cross;
        if(r2>=1) {
          if(shadow>=1.3) continue;
          shade=(metal ? .52 : .32)*clamp((1.3-shadow)*2.5,1);
          if(!metal) shine=.46*Math.exp(-90*(shadow-.91)**2-3*cross*cross)*Math.max(0,-t);
        } else {
          const z=Math.sqrt(1-r2);
          const f=metal?-(1.4+1.6*z):1-.54*z;
          u=x+X*f;v=y+Y*f;
          const glint=Math.exp(-100*(t-.56)**2-29*(cross+.16)**2);
          const rim=Math.exp(-400*(r2-.91)**2);
          if(metal) {
            const band=Math.tanh(14*(t+.31*cross*cross+.05));
            shade=.19+.35*band+.17*Math.cos(11*t+3*cross*cross);
            shine=.46*Math.exp(-110*(t+.18+.3*cross*cross)**2)+glint+.35*rim;
            cool=.4;
          } else {
            shade=.05+.44*(1-z)**2+.12*Math.max(t,0);
            shine=.96*glint+.52*rim*Math.abs(t)+.54*Math.exp(-75*(t+.76)**2-4*cross*cross);
            cool=.11+.13*(1-z);
          }
        }
      }
      if(plain||cut==='bendOnly') shine=shade=cool=0;
      if(cut==='noBend') {u=col;v=row;}
      u=clamp(u,W-1.001);v=clamp(v,H-1.001);
      const i=Math.floor(u),j=Math.floor(v),fx=u-i,fy=v-j;
      const base=4*(i+j*W),dst=4*(col+row*W);
      for(let c=0;c<3;c++) {
        const k=base+c;
        const ink=(1-fy)*((1-fx)*src[k]+fx*src[k+4])+fy*((1-fx)*src[k+W*4]+fx*src[k+W*4+4]);
        const value=ink*(1-shade)+cool*(c===0?-65:c===1?10:69);
        out[dst+c]=value+(255-value)*Math.min(1,shine);
      }
    }
    ctx.putImageData(frame,0,0,L,T,D-L,B-T);
  }
  return {scene,apply};
}
