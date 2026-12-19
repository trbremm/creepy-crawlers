import {anchors,cove,types,size,radius} from './lagoon.mjs';
const {sin,cos,hypot,abs,tanh}=Math;
const {ink,tint}=Pyro;
export function artist(view,nerves){
  const c=view.getContext('2d'),h=nerves.getContext('2d'),P=Pyro.kit(c);
  const dye=document.createElement('canvas');dye.width=dye.height=64;
  const g=dye.getContext('2d'),bits=g.createImageData(64,64);
  let cx=0,cy=0,z=110;
  const xy=([x,y])=>[450+z*(x-cx),312-z*(y-cy)];
  const point=e=>{
    const b=view.getBoundingClientRect();
    return [cx+((e.clientX-b.left)*900/b.width-450)/z,cy-((e.clientY-b.top)*624/b.height-312)/z];
  };
  function text(ctx,s,x,y,n=21,align='left',col=ink(.95)){
    ctx.fillStyle=col;ctx.textAlign=align;ctx.textBaseline='middle';
    ctx.font='bold '+n+'px Georgia, serif';ctx.fillText(s,x,y);
  }
  function shade(x,y,r,name,a){
    c.fillStyle=tint(name,a);c.beginPath();c.arc(x,y,r,0,7);c.fill();
  }
  function draw(sea,twin,ui){
    const w=sea.environment,arms=sea.arms,objs=w.points(sea),t=sea.t;
    z=ui.camera?.scale??(ui.wide?66:137);
    [cx,cy]=ui.camera?.center??(ui.wide?[0,0]:sea.center);
    P.ground(900,624,7);
    const origin=xy([0,0]);
    shade(...origin,z*radius,'sea',.16);
    for(let i=0;i<5;i++)P.circle(...origin,z*(radius+.045*i),{seed:21+i,a:.38,w:1.6});
    const [sx,sy]=xy(cove);
    shade(sx,sy,z*.98,'ash',.22);
    for(let i=0;i<6;i++)P.circle(sx,sy,z*(.53+i*.085),{ry:z*(.42+i*.087),seed:i+7,a:.14,w:1});
    for(let i=0;i<13;i++){
      const a=1+i*.23;
      P.ball(sx+z*.87*cos(a),sy-z*.88*sin(a),z*(.09+.045*cos(6*a)),{ry:z*.09,seed:123+i,wash:tint('ash',.24)});
    }
    for(let i=0;i<44;i++){
      const r=radius+.13*sin(i*7),a=i*2.4,[x,y]=xy([r*cos(a),r*sin(a)]);
      if(x<-45||x>945||y<-45||y>669)continue;
      P.scribble(x,y,7+i%15,{seed:i*5,n:12,a:.3});
      for(let j=0;j<4;j++){
        const b=a+j*.203-.28,len=z*(.26+.2*sin(i+j));
        P.nervous([[x,y],[x-.4*len*cos(b)+6*sin(.04*t+i),y+.45*len*sin(b)],[x-len*cos(b),y+len*sin(b)]],{seed:111*i+j,w:1.35,a:.48});
      }
    }
    if(ui.plume){
      w.plume.forEach((v,i)=>{
        const k=4*(i%64+(63-(i>>6))*64);
        bits.data[k]=122;bits.data[k+1]=61;bits.data[k+2]=92;bits.data[k+3]=135*v/(.035+v);
      });
      g.putImageData(bits,0,0);c.drawImage(dye,...xy([-6.5,6.3]),12.8*z,12.8*z);
    }
    for(const d of w.scentDrops){
      const [x,y]=xy(d.p);
      P.circle(x,y,6+((100-d.life)%25)*1.6,{a:.6*d.life/100,seed:78});
    }
    const [vx,vy]=w.current;
    for(let k=0;k<95;k++){
      const x=((k*279.37+ui.water[0]*z+450-cx*z)%950+950)%950-25;
      const y=((k*73.71-ui.water[1]*z+312+cy*z)%680+680)%680-28;
      if(hypot(x-origin[0],y-origin[1])>radius*z)continue;
      P.thread([x,y],[x-3-22*vx,y+22*vy],{seed:k,a:.29,sag:1.8});
    }
    if(w.linked)P.thread(xy(objs[4]),xy(objs[5]),{w:3,a:.95,sag:6});
    objs.forEach((p,i)=>{
      if(w.dwell[i])return;
      const [x,y]=xy(p),r=z*size(i);
      if(types[i]==='stem'){
        const base=xy(i<16||i%3===1?anchors[i]:objs[i-1]);
        const mid=[(x+base[0])/2+7*sin(.023*t+i),(y+base[1])/2];
        P.tube([base,mid,[x,y]],[4,3,2],{seed:i+26,wash:tint('moss',.6)});
        for(const a of [-1,1])P.ball(mid[0]+8*a,mid[1]-5,11,{ry:4,rot:-.55*a,seed:i,wash:tint('moss',.55),n:8});
      }
      P.ball(x,y,Math.max(6,r),{seed:65+i,wash:tint(({food:'ember',rock:'ash',stem:'moss'})[types[i]],.64)});
      if(types[i]==='food')P.circle(x,y,r+5+sin(.08*t),{a:.55,seed:i});
      if(types[i]==='rock')for(let j=-2;j<=2;j++)P.thread([x,y+.6*r],[x+.34*j*r,y-r*.6],{seed:i+j,sag:1,a:.6});
    });
    if(twin){
      for(const row of twin.arms)P.line(row.map(xy),{a:.6,w:3,ends:false});
      P.circle(...xy(twin.center),z*.29,{w:3,a:.65});
    }
    const [x,y]=xy(sea.center),a=sea.d.qpos[2];
    const local=(u,v)=>[x+z*(u*cos(a)-v*sin(a)),y-z*(u*sin(a)+v*cos(a))];
    for(let i=7;i>=0;i--){
      const pts=arms[i].map(xy);
      P.tube(pts,pts.map((_,k)=>z*(.071-.0058*k)),{seed:i+24,wash:tint(ui.arm===i?'ember':'ochre',ui.arm===i?.6:.32)});
      for(let j=0;j<8;j++){
        const [u,v]=pts[j].map((p,k)=>(p+pts[j+1][k])/2);
        P.circle(u,v,Math.max(2,z*.025),{seed:i*10+j,a:.68});
        P.knot(u,v,z*.02,sea.cmd?.suck[i][j]??.12);
        if(sea.last?.touch[i][j])shade(u,v,z*.04,'ember',.88);
      }
      if(ui.arm===i){P.ball(...pts[8],14,{n:1});text(c,String(i+1),...pts[8],21,'center')}
    }
    P.smudge(...local(-.27,-.05),z*.63,z*.34,{a:.24,rot:-a});
    P.ball(...local(-.32,0),z*.54,{ry:z*.32,rot:-a,seed:7,wash:tint('plum',.33),n:80});
    for(let k=0;k<11;k++){
      const v=.24-.044*k,u=-.32-.49*Math.sqrt(1-(v/.32)**2);
      P.thread(local(u,v),local(u+.17,v-.045),{sag:1.9,a:.48,seed:k+15});
    }
    P.ball(x,y,z*.235,{seed:28,wash:tint('ochre',.4)});
    sea.brain.lobes.forEach((l,i)=>shade(...local(-.37+.17*cos(i*.785),.17*sin(i*.785)),z*.042,'plum',.1+.86*abs(l.odor?.bulb??0)));
    for(const v of [-.18,.18]){
      P.ball(...local(-.04,v),z*.087,{seed:9,n:2});P.knot(...local(-.017,v),z*.045);
    }
    if(sea.hand)P.thread(xy(arms[sea.hand.i][sea.hand.k]),xy(sea.hand.p),{a:.92,w:2});
    if(w.light<.24){c.fillStyle=tint('ash',.31*(1-w.light/.24));c.fillRect(0,0,900,624)}
    if(ui.wide)text(c,'Cove',sx,sy,19,'center');
    else if(hypot(sx-450,sy-312)<400)text(c,'Cove',sx,sy,19,'center');
    P.arrow(54,47,54+44*vx,47-44*vy,{w:2,a:.85});
    text(c,'Tide',25,87,20);
    if(ui.plume)text(c,'Scent plume',875,36,22,'right',tint('plum',1));
    hud(sea,ui.arm);
  }
  function hud(sea,selected){
    const s=sea.last,lobes=sea.brain.lobes,field=lobes[0].field;
    h.fillStyle='#f0e2c6';h.fillRect(0,0,900,336);
    h.fillStyle=ink(.7);h.fillRect(0,0,900,2);
    const labels=['Sight','Scent','Touch','Head','Ring','Arm','Bend','Grip'];
    const ys=[52,81,110,146,175,219,277,309];
    labels.forEach((name,i)=>text(h,name,18,ys[i],24));
    text(h,'ARM',18,21,21);
    for(let i=0;i<8;i++){
      const x=172+95*i,l=lobes[i];
      if(i===selected){h.fillStyle=tint('ember',.14);h.fillRect(x-45,2,90,332)}
      text(h,String(i+1),x,21,22,'center');
      const bar=(j,v,name)=>{
        h.fillStyle=ink(.12);h.fillRect(x-35,ys[j]-5,70,10);
        h.fillStyle=tint(name,.95);h.fillRect(x-(j===6?0:35),ys[j]-5,(j===6?35:70)*v,10);
      };
      bar(0,tanh(2*(s?.eye[i]??0)),'sea');
      bar(1,s?Math.max(s.nose[i],...s.chemical[i]):0,'plum');
      bar(2,s?s.touch[i].reduce((a,b)=>a+b)/8:0,'ember');
      const dot=(u,v,r,color)=>{h.fillStyle=color;h.beginPath();h.arc(u,v,r,0,7);h.fill()};
      h.fillStyle=ink(.42);h.fillRect(x-1,145,2,53);h.fillRect(x-47,174,95,2);
      dot(x,146,4+8*abs(l.mantle[0][0]),tint('sea',.94));
      dot(x,175,4+8*tanh(6*abs(field?.[i*9+1]??0)),tint('moss',.98));
      const cells=[];
      for(let j=0;j<15;j++){
        const level=Math.floor(Math.log2(j+1)),u=x+((j+1.5)/2**level-1.5)*83,v=198+level*18,b=l.tree?.[j];
        if(j){h.beginPath();h.moveTo(...cells[(j-1)>>1]);h.lineTo(u,v);h.strokeStyle=ink(.7);h.stroke()}
        cells.push([u,v]);dot(u,v,2.7+1.8*abs(b?.p??0),ink(.8));
        if(b?.bud)dot(u+3,v-5,3.2,tint('ember',1));
      }
      bar(6,sea.cmd?sea.cmd.torque[i].reduce((a,b)=>a+b)/1.92:0,'sea');
      bar(7,sea.cmd?sea.cmd.suck[i].reduce((a,b)=>a+b)/8:0,'ochre');
    }
  }
  return {draw,point};
}
