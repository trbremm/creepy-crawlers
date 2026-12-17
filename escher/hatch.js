// Read the teacher's pen before clipping. No creature or image coordinates
// are retained by the pupil. Stroke batches identify the two pen passes.
function demonstrations({radius,tube}) {
  const g=surface(360,360);
  const kit=DaVinci.pen(Pyro.kit(g));
  g.translate(180,180);
  let start, batch=[];
  const passes=[];
  for(const name of ['moveTo','quadraticCurveTo','stroke']) {
    const original=g[name].bind(g);
    g[name]=(...args)=>{
      if(name==='moveTo') start=args;
      if(name==='quadraticCurveTo') batch.push([...start,...args]);
      if(name==='stroke' && batch.length) {
        passes.push(batch);
        batch=[];
      }
      return original(...args);
    };
  }
  if(tube) kit.tube([[0,0],[62,0]],radius);
  else kit.ball(0,0,26,{ry:radius});
  if(passes.length!==2) throw Error('unexpected pen');
  return passes;
}

// Integrate local dx/dy down the paper. Spacing and whether to lift
// the pen come from the pupil. No family has a built-in direction.
function hatch(g,points,{bands,line,wash=true,pressure=.78},omit=-1) {
  const axis=k=>points.map(p=>p[k]);
  const left=Math.min(...axis(0)),right=Math.max(...axis(0));
  const top=Math.min(...axis(1)),bottom=Math.max(...axis(1));
  g.save();
  g.fillStyle='#f0d7a8';
  if(wash) g.fill();
  g.clip();
  g.strokeStyle='#492815';
  g.globalAlpha=pressure;
  g.lineJoin='round';
  g.lineWidth=.74;
  bands.forEach(({actions,pitch},pass)=>{
    if(pass===omit) return;
    const dy=(bottom-top)/actions.length;
    g.beginPath();
    for(let start=left-2*(bottom-top);start<right+2*(bottom-top);start+=pitch) {
      let x=start, lifted=true;
      actions.forEach((action,i)=>{
        if(!action) { lifted=true; return; }
        const y=top+i*dy, dx=(action-8)*.2*dy;
        if(lifted) g.moveTo(x,y);
        for(const [u,v] of line) g.lineTo(x+u*dx-v*dy,y+u*dy+v*dx);
        x+=dx;
        lifted=false;
      });
    }
    g.stroke();
  });
  g.restore();
}

// Count actual shared ink, excluding the silhouette, guides and spot marks.
function witness({stroke,paint}) {
  const {points}=stroke;
  function mask(omit) {
    const g=surface(860,460);
    g.setTransform(8,0,0,8,210,230);
    g.beginPath();
    points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));
    hatch(g,points,paint,omit);
    const pixels=g.getImageData(0,0,860,460).data;
    const set=new Set();
    for(let i=0;i<pixels.length;i+=4)
      if(pixels[i+3]===255 && pixels[i]<170) set.add(i/4);
    return set;
  }
  const first=mask(1),second=mask(0);
  let overlap=0;
  for(const i of first) if(second.has(i)) overlap++;
  return {first:first.size,second:second.size,overlap};
}

// Same Escher loop, camera and line organ in each cell.
function stages({stroke,paint,inverted}) {
  const g=surface(1120,382);
  g.fillStyle='#f8eaca';
  g.fillRect(0,0,1120,382);
  const titles=['First pass','Second pass','Together','Depth flipped'];
  titles.forEach((title,i)=>{
    const x=140+280*i;
    g.fillStyle='#63351a';
    g.font='bold 22px Georgia';
    g.textAlign='center';
    g.fillText(title,x,46);
    g.save();
    g.translate(x,212);
    g.scale(7,7);
    function contour() {
      g.beginPath();
      stroke.points.forEach(([a,b],j)=>j?g.lineTo(a,b):g.moveTo(a,b));
      g.closePath();
    }
    contour();
    hatch(g,stroke.points,i===3?inverted:paint,i===0?1:i===1?0:-1);
    contour();
    g.strokeStyle='#492815';
    g.lineWidth=1;
    g.stroke();
    g.restore();
  });
  return g.canvas.toDataURL();
}
