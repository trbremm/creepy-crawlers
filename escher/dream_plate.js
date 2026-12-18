// A drawing accepts a public report, never a specimen or investigator.
function artist(ctx,{board,memory,pictures}){
  const ask=organs(board,memory), kit=Pyro.kit(ctx);
  const pts=[[107,212],[336,147],[564,280],[793,208]];
  const brown="#452717", rust="#a5401e", teal="#245957";
  function label(msg,x,y,size,color=brown){
    ctx.fillStyle=color;ctx.textAlign="center";ctx.font="bold "+size+"px Georgia";ctx.fillText(msg,x,y);
  }
  function insect(i,value,held){
    const [x,y]=pts[i];
    const on=value===1,unknown=value===null;
    const shade=unknown?"#856744":on?rust:teal;
    const rows=pictures.Comet.map(s=>Array.from(s,c=>Number(c==="#")));
    // One supplied icon. Predicted activity opens both wings. The binding
    // of on/off to span and the body decoration are illustrative.
    const span=on?32:16;
    const badge=rows[0];
    const witness=Array(span+1).fill(0);
    badge.forEach((v,j)=>witness[j*span/16]=v);
    const plan=anatomy(ask,{badge,witness,span});
    const marks=draw(ask,rows,plan,span,{bridge:true});
    ctx.save();ctx.translate(x,y);
    ctx.globalAlpha=unknown?.4:1;
    const glow=ctx.createRadialGradient(0,0,2,0,0,100);
    glow.addColorStop(0,on?"#f6af28cc":"#fff7dd88");glow.addColorStop(1,"#fff4c900");
    ctx.fillStyle=glow;ctx.fillRect(-102,-102,204,204);
    for(const side of [-1,1]){
      ctx.save();ctx.scale(side,1);ctx.rotate(on?-.13:.31);
      ctx.fillStyle=shade;
      marks.forEach((row,j)=>row.forEach((v,k)=>{
        if(v)ctx.fillRect(6+2.42*k,-37+3.45*j,2.65,3.55);
      }));
      ctx.restore();
    }
    ctx.lineWidth=2;ctx.strokeStyle=brown;
    for(const side of [-1,1]){
      ctx.beginPath();ctx.moveTo(0,-25);ctx.quadraticCurveTo(6*side,-49,17*side,-48);ctx.stroke();
    }
    ctx.fillStyle=brown;ctx.beginPath();ctx.ellipse(0,-2,8,33,0,0,Math.PI*2);ctx.fill();
    ctx.fillStyle=on?"#ffdb5b":"#e6ba7b";ctx.beginPath();ctx.ellipse(0,19,6,9,0,0,Math.PI*2);ctx.fill();
    if(held){ctx.strokeStyle=brown;ctx.lineWidth=2;ctx.setLineDash([3,5]);ctx.beginPath();ctx.arc(0,0,87,0,Math.PI*2);ctx.stroke();}
    ctx.restore();
    label("ABCD"[i]+" · "+(unknown?"?":on?"on":"off"),x,y+71,23,shade);
  }
  function arrow([i,j,lag]){
    const [x,y]=pts[i], [u,v]=pts[j];
    const angle=Math.atan2(v-y,u-x), len=Math.hypot(u-x,v-y)-184;
    ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.translate(92,0);
    ctx.strokeStyle=brown;ctx.lineWidth=3;
    if(lag===2)ctx.setLineDash([7,5]);
    ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(len,0);ctx.stroke();
    ctx.setLineDash([]);ctx.beginPath();ctx.moveTo(len-10,-6);ctx.lineTo(len,0);ctx.lineTo(len-10,6);ctx.stroke();
    ctx.restore();
  }
  return ({frame,locks,edges,title,caption,footer})=>{
    ctx.reset();kit.ground(900,510,21);
    label(title,450,36,28);
    edges.forEach(arrow);
    frame.forEach((v,i)=>insect(i,v,locks[i]!==null));
    label(caption,450,421,24);
    label(footer,450,466,21,teal);
  };
}
