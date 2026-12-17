// The only clock is the drawing clock. No simulation or behaviour commands.
function studio(canvas,assets) {
  const tau=Math.PI*2, ink='#462716', ground=Pyro.kit(canvas.getContext('2d'));
  const {rows,strokes}=assets;
  const brain=key=>develop(assets[key].board,assets[key].state);
  const hatcher=brain('hatch'), lamp=brain('sun'), tools=brain('tools');
  const bound=x=>Math.max(0,Math.min(15,x));
  const read=(x,y)=>tools.respond(bound(x),y);
  const sheet=canvas.getContext('2d');
  const layers=[surface(900,760),surface(900,760)];
  const settings={sun:225,depth:8,bend:0,mount:1,pair:false,time:0,feedback:true,cut:''};
  let centres=[600,600],rig=null;
  function useRig(next) {
    rig=next;
    settings.travel=0;
    settings.release=null;
    settings.still=false;
    reset();
  }
  function reset(separation=230,offset=0) {
    centres=[600+offset-separation/2,600+offset+separation/2];
  }

  // Orient each part in a joint frame. The first spine point stays fixed.
  function pose(clock,side) {
    const plates=rows.filter(r=>r[0]==='plate');
    const pitch=plates[0][1]-plates[1][1];
    let x=plates[0][1],y=0,k=0;
    const bones=plates.map((p,i)=>{
      const a=i*(settings.bend*.025+.054*Math.sin(clock*1.65-i*.42));
      if(i) {x-=pitch*Math.cos(a);y-=pitch*Math.sin(a);}
      return [x,y,a];
    });
    return rows.map(([name,u,v,sx,sy,degrees])=>{
      let angle=degrees*tau/360;
      if(name==='plate') [u,v,angle]=bones[k++];
      if(name==='wing') {
        const [bx,by,a]=bones[settings.mount-1], pulse=Math.sin(clock*4.1);
        u=bx-v*Math.sin(a);
        v=by+v*Math.cos(a);
        angle+=a+Math.sign(sy)*(.16+.27*pulse);
        sx*=.89+.11*pulse;
      }
      if(name==='antenna') angle+=.12*Math.sin(clock*2.7+sy);
      return [name,u*side,v,sx,sy*side,side===1?angle:Math.PI-angle];
    });
  }

  function draw() {
    const {sun,pair,time,cut}=settings;
    // The light organ sees normal and lamp separately. Interpolate between
    // adjacent trained lamps at the circular seam as well as in the interior.
    const sector=(sun%360+360)%360/30, j=Math.floor(sector), t=sector-j;
    const ring=Array.from({length:16},(_,i)=>
      (1-t)*lamp.respond(i,j)+t*lamp.respond(i,(j+1)%12));
    let dx=0,dy=0;
    ring.forEach((v,i)=>{dx+=v*Math.cos(i*tau/16);dy+=v*Math.sin(i*tau/16);});
    const dark=Math.atan2(dy,dx);
    const weights=Array.from({length:8},(_,i)=>read(i,0));
    const grain=Array.from({length:16},(_,i)=>read(i,2));
    const passes=[0,5].map(x=>Array.from({length:12},(_,i)=>hatcher.respond(x,i)));
    const paints={};
    for(const [name,radius] of Object.entries(assets.radii)) {
      paints[name]={line:assets.line,bands:passes.map((actions,k)=>({
        actions,pitch:2+hatcher.respond(10+5*k,radius-9)/4
      }))};
    }
    const focus=read(13,10);
    const distance=read(settings.depth,4);
    const interpolate=(arr,n)=>{
      const f=Math.floor(n), r=n-f;
      return arr[f%arr.length]*(1-r)+arr[(f+1)%arr.length]*r;
    };
    function shade(g,name,angle,sx,sy,material) {
      const [loop,...details]=strokes[name], pts=loop.points;
      const path=new Path2D();
      pts.forEach(([x,y],i)=>i?path.lineTo(x,y):path.moveTo(x,y));
      path.closePath();
      const rot=Math.atan2(Math.sin(dark-angle)*sy,Math.cos(dark-angle)*sx)-tau/4;
      const c=Math.cos(rot),s=Math.sin(rot);
      const local=pts.map(([x,y])=>[x*c+y*s,-x*s+y*c]);
      const ys=local.map(p=>p[1]),xs=local.map(p=>p[0]);
      const top=Math.min(...ys),bottom=Math.max(...ys);
      const left=Math.min(...xs),right=Math.max(...xs);
      const wing=material===undefined?name==='wing':material==='thin';
      g.save();
      g.clip(path);
      g.rotate(rot);
      g.fillStyle=wing?'#faebce':'#ffedc8';
      g.fillRect(left,top,right-left,bottom-top);
      if(cut!=='value') {
        const grad=g.createLinearGradient(0,top,0,bottom);
        for(let i=0;i<=8;i++) {
          const a=Math.acos(i/4-1);
          const val=(interpolate(ring,16+(dark+a)*16/tau)+interpolate(ring,16+(dark-a)*16/tau))/2;
          grad.addColorStop(i/8,Pyro.tint(wing?'sea':'ochre',val*.061));
        }
        g.fillStyle=grad;
        g.fillRect(left,top,right-left,bottom-top);
      }
      if(cut!=='texture') {
        const strength=grain[(wing?8:0)+Math.min(7,Math.round(Math.max(...ring)))];
        g.beginPath();
        local.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
        hatch(g,local,{...paints[name],wash:false,pressure:strength/16});
        g.fillStyle=ink;
        for(let i=0;i<130;i++) {
          const u=(i*.618034)%1,v=(i*.414214)%1;
          const amount=grain[(wing?8:0)+Math.round(v*7)];
          if((i*37)%29>=amount) continue;
          g.beginPath();
          g.arc(left+u*(right-left),top+v*(bottom-top),.14+.15*v,0,tau);
          g.fill();
        }
      }
      g.restore();
      g.lineCap='round';
      g.strokeStyle=ink;
      // Stroke new profiles in the part's rotating frame without stretching the nib.
      const kx=loop.profile?sx:1, ky=loop.profile?sy:1;
      g.save();
      if(loop.profile) g.scale(1/kx,1/ky);
      for(let i=1;i<pts.length;i++) {
        const [x,y]=pts[i-1],[u,v]=pts[i];
        const normal=angle+Math.atan2(-(u-x)*sx,(v-y)*sy)+(sy<0?Math.PI:0);
        const value=interpolate(ring,16+normal*16/tau);
        const weight=cut==='weight'?1.1:.42+interpolate(weights,value)*.15;
        g.lineWidth=weight;
        g.beginPath(); g.moveTo(x*kx,y*ky); g.lineTo(u*kx,v*ky); g.stroke();
      }
      g.restore();
      if(cut!=='detail') {
        if(!loop.profile) escher(g,details,null,'pen');
        else {
          g.save();
          if(name!=='thorax') g.clip(path);
          for(const detail of details) {
            if(detail.paint) {
              g.beginPath();
              detail.points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
              g.fillStyle=detail.paint==='ink'?ink:detail.paint==='paper'?'#ffedc8':Pyro.tint(detail.paint,.86);
              g.fill();
            }
            escher(g,[detail],null,'pen');
          }
          g.restore();
        }
      }
    }

    function creature(index) {
      const g=layers[index],side=index?-1:1;
      const scale=pair?(index?2.85/(1+settings.depth/38):2.85):3.85;
      g.clearRect(0,0,900,760);
      const clock=time+index*.8;
      const rigPose=rig?.project({time:clock,bend:settings.bend,travel:settings.travel,
        release:settings.release,still:settings.still},side);
      const skeleton=rigPose?.skeleton ?? pose(clock,side);
      // Frame by the projected pen, independently of colour and pressure.
      const bounds=[];
      for(const [name,x,y,sx,sy,a] of skeleton)
        for(const stroke of strokes[name]) for(const [u,v] of stroke.points)
          bounds.push([x+u*sx*Math.cos(a)-v*sy*Math.sin(a),y+u*sx*Math.sin(a)+v*sy*Math.cos(a)]);
      const mid=k=>{
        const values=bounds.map(p=>p[k]);
        return (Math.min(...values)+Math.max(...values))/2;
      };
      const ox=450-(pair?0:scale*mid(0)),oy=380-scale*mid(1);
      for(const [name,x,y,sx,sy,a,material,id] of skeleton) {
        if(rigPose && id===settings.omit) continue; // keep the camera fixed for visibility checks
        g.save();
        g.translate(ox+scale*x,oy+scale*y);
        g.rotate(a);
        g.scale(scale*sx,scale*sy);
        if(paints[name]) shade(g,name,a,sx,sy,material);
        else {
          if(name==='eye' && cut!=='accent') {
            g.fillStyle=Pyro.tint('ember',focus/18);
            g.beginPath();g.arc(0,0,7,0,tau);g.fill();
          }
          escher(g,strokes[name],null,'pen');
        }
        g.restore();
      }
      // Measure the actual ink envelope, including antennae and pressure.
      const pixels=g.getImageData(0,0,900,760).data;
      let l=900,r=0,b=0,h=760;
      for(let i=3;i<pixels.length;i+=4) if(pixels[i]>80) {
        const u=(i>>2)%900,v=Math.floor((i>>2)/900);
        l=Math.min(l,u);r=Math.max(r,u);b=Math.max(b,v);h=Math.min(h,v);
      }
      const centre=pair?centres[index]:600;
      sheet.save();
      if(index && cut!=='distance') sheet.globalAlpha=distance/15;
      sheet.drawImage(g.canvas,centre-450,10);
      if(settings.bones && rigPose) {
        const xy=([x,y])=>[centre+ox-450+side*x*scale,10+oy+y*scale];
        sheet.lineWidth=3;
        for(const link of rigPose.anchors) {
          sheet.strokeStyle=link.kind==='free'?'#ad3518':'#75421b';
          sheet.setLineDash(link.kind==='free'?[6,6]:[]);
          sheet.beginPath();
          for(const pt of [rigPose.frames[link.parent],link.anchor,link.tip,rigPose.frames[link.child]])
            sheet.lineTo(...xy(pt));
          sheet.stroke();
          sheet.setLineDash([]);
          sheet.fillStyle=link.kind==='lock'?'#fff5ce':'#c66425';
          sheet.beginPath();sheet.arc(...xy(link.anchor),7,0,tau);sheet.fill();sheet.stroke();
        }
      } else if(settings.bones) {
        sheet.strokeStyle='#93351a';
        sheet.lineWidth=3;
        const joints=skeleton.filter(p=>p[0]==='plate');
        for(const part of skeleton.filter(p=>p[0]==='wing')) {
          const [,u,v,sx,,a]=part;
          const [,x,y]=joints[settings.mount-1];
          sheet.beginPath();
          sheet.moveTo(centre+ox-450+x*scale,oy+10+y*scale);
          sheet.lineTo(centre+ox-450+u*scale,oy+10+v*scale);
          sheet.lineTo(centre+ox-450+(u+63*sx*Math.cos(a))*scale,oy+10+(v+63*sx*Math.sin(a))*scale);
          sheet.stroke();
        }
        sheet.beginPath();
        joints.forEach(([,x,y])=>sheet.lineTo(centre+ox-450+x*scale,oy+10+y*scale));
        sheet.stroke();
        joints.forEach(([,x,y],i)=>{
          sheet.fillStyle=i+1===settings.mount?'#af431b':'#f9e1b4';
          sheet.beginPath();
          sheet.arc(centre+ox-450+x*scale,oy+10+y*scale,10,0,tau);
          sheet.fill();sheet.stroke();
        });
      }
      sheet.restore();
      const head=rigPose?skeleton.find(p=>p[7]===rigPose.root):skeleton.find(p=>p[0]==='skull');
      return {left:centre+l-450,right:centre+r-450,top:h+10,bottom:b+10,skeleton,...(rigPose?{rigPose}:{}),
        head:[centre+ox-450+head[1]*scale,10+oy+head[2]*scale],scale};
    }
    ground.ground(1200,780);
    const subjects=[creature(0)];
    let gap=null,offset=null;
    if(pair) {
      subjects.push(creature(1));
      gap=subjects[1].left-subjects[0].right;
      offset=(subjects[0].left+subjects[1].right)/2-600;
      if(settings.feedback) {
        const spread=8*(read(5+gap/8,6)-7),shift=8*(read(7+offset/8,8)-7);
        centres[0]+=shift-spread/2;
        centres[1]+=shift+spread/2;
      }
    }
    return {gap,offset,ring,dark,subjects};
  }
  return {settings,draw,reset,useRig};
}
