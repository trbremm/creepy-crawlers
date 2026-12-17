// Shared anatomy. Only the spine comes from the walk grower. Ignore its limbs.
function assemble({spec,forms}) {
  const segments = spec.segment.count;
  const card = {body:{segments,locomotion:'walk',legs_per_segment:2}};
  const shape = {spine:{piece_length:86/segments,width:39},limbs:{length:1}};
  const spine = DaVinci.build({card,shape}).pieces;
  const rows = forms.animal.flatMap(([layer])=>forms[layer]);
  let k=0;
  for (const row of rows) {
    if (row[0]==='plate') row[1]=spine[k++].at[0];
    if (row[0]==='wing') row[1]=spine[spec.wing.mount-1].at[0];
  }
  if(k!==segments) throw Error('segment count');
  return forms;
}

function surface(w,h) {
  const canvas=document.createElement('canvas');
  canvas.width=w;
  canvas.height=h;
  return canvas.getContext('2d',{willReadFrequently:true});
}

// Average small patches of teacher ink at known local positions.
function samples({mode,tube,test}) {
  const g=surface(360,300), kit=DaVinci[mode](Pyro.kit(g));
  const w=test?17:24, h=test?15:19;
  g.setTransform(6,0,0,6,180,150);
  if(tube) kit.tube([-1,-.5,0,.5,1].map(x=>[x*w,0]),h);
  else kit.ball(0,0,w,{ry:h});
  const data=[];
  for(let j=0;j<12;j++) for(let i=0;i<16;i++) {
    const x=i+(test ? .23 : 0), y=j+(test ? .19 : 0);
    const u=(x+.5)/8-1, v=(y+.5)/6-1;
    if(!tube && u*u+v*v>.9) continue;
    const px=g.getImageData(174+6*u*w,144+6*v*h,12,12).data;
    const rgb=[0,0,0];
    let n=0;
    for(let k=0;k<px.length;k+=4) if(px[k+3]>245) {
      for(let c=0;c<3;c++) rgb[c]+=px[k+c];
      n++;
    }
    if(n>70) data.push([x,y,rgb.map(a=>Math.round(a/n))]);
  }
  return data;
}

// DaVinci reference adapted from wing_plate.js at 1737c23b.
function reference(kit,name) {
  const draw={
    wing:()=>kit.tube([[0,0],[20,0],[53,-2],[68,0],[73,3]],[4,10,12,7,0]),
    antenna:()=>{kit.leg([[0,0],[19,-4],[33,0]],1.6);kit.knot(33,0,2.1);},
    plate:()=>kit.ball(0,0,10,{ry:19.5}),
    skull:()=>kit.ball(0,0,17,{ry:18}),
    eye:()=>kit.knot(0,0,4)
  };
  draw[name]();
}

function escher(g,strokes,paint,mode) {
  const ink=mode==='pen'?'#492815':'#111839';
  for(const [index,{points,width,fill}] of strokes.entries()) {
    g.beginPath();
    points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
    if(index===0 && paint?.bands) {
      // Canvas save/restore does not preserve the current path.
      hatch(g,points,paint);
      g.beginPath();
      points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
    } else if(index===0 && paint) {
      g.save();
      g.clip();
      const bounds=k=>points.map(p=>p[k]);
      const x=Math.min(...bounds(0)), y=Math.min(...bounds(1));
      const w=(Math.max(...bounds(0))-x)/16,h=(Math.max(...bounds(1))-y)/12;
      paint.forEach((colour,i)=>{
        g.fillStyle=colour;
        g.fillRect(x+i%16*w,y+Math.floor(i/16)*h,w+.3,h+.3);
      });
      g.restore();
    } else if(fill!=='air') {
      g.fillStyle=fill==='paper'?'#fff5cd':ink;
      g.fill();
    }
    g.strokeStyle=fill==='paper' && width<.5?'white':ink;
    g.lineWidth=width;
    g.stroke();
  }
}

function compare({mode,plans,paints,strokes}) {
  const w=590,h=444, sheet=surface(w*2,h*2+78);
  const bg=mode==='pen'?'#f8eaca':'#e3f2f6';
  sheet.fillStyle=bg;
  sheet.fillRect(0,0,w*2,h*2+78);
  const checks=[];
  for(const artist of [0,1]) {
    const g=surface(w,h),kit=DaVinci[mode](Pyro.kit(g));
    const text=mode==='pen'?'#63351a':'#233568';
    sheet.fillStyle=text;
    sheet.font='bold 30px Georgia';
    sheet.textAlign='center';
    sheet.fillText(artist?'Escher':'DaVinci',artist*w+w/2,40);
    sheet.font='16px Georgia';
    sheet.fillText(artist?(paints.plate.bands?'Learned crosshatching':'Learned strokes and colour tiles'):(mode==='pen'?'Pen and wash':'Cut facets'),artist*w+w/2,65);
    function render(rows,skip) {
      g.fillStyle=bg;
      g.fillRect(0,0,w,h);
      rows.forEach(([name,x,y,sx,sy,angle],i)=>{
        if(skip===i || (skip==='both' && name==='wing')) return;
        g.save();
        g.setTransform(3,0,0,3,278,236);
        g.translate(x,y);
        g.rotate(angle*Math.PI/180);
        g.scale(sx,sy);
        if(artist) escher(g,strokes[name],paints[name],mode);
        else reference(kit,name);
        g.restore();
      });
      return new Uint32Array(g.getImageData(0,0,w,h).data.buffer);
    }
    const delta=(a,b)=>a.reduce((n,v,i)=>n+(v!==b[i]),0);
    if(delta(...plans.map(rows=>render(rows,'both')))) throw Error('body drift');
    const pair=plans.map((rows,index)=>{
      const full=render(rows);
      const visible=rows.map((_,i)=>delta(full,render(rows,i)));
      if(Math.min(...visible)<=0 || delta(full,render(rows))) throw Error('hidden or unstable');
      if(full.some((v,i)=>(i%w===0||i%w===w-1||i<w||i>=full.length-w)&&v!==full[0])) throw Error('crop');
      sheet.drawImage(g.canvas,w*artist,78+index*h);
      sheet.textAlign='left';
      sheet.font='bold 17px Georgia';
      sheet.fillText('Segment '+(index?5:1),w*artist+24,110+index*h);
      checks.push({artist,index,visible});
      return full;
    });
    checks.push({artist,changed:delta(...pair),wingless:0});
  }
  sheet.fillStyle='#70503035';
  sheet.fillRect(w,12,1,2*h+54);
  sheet.fillRect(18,h+78,2*w-36,1);
  return {checks,png:sheet.canvas.toDataURL()};
}
