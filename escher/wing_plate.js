([front, rear]) => {
  const canvas = document.createElement('canvas');
  canvas.width = 800;
  canvas.height = 560;
  const g = canvas.getContext('2d', {willReadFrequently:true});
  const kit = DaVinci.facets({ctx:g});
  // Replace pen marks with silhouettes in the local coordinates of each form.
  const draw = {
    wing: () => kit.tube([[0,0],[20,0],[53,-2],[68,0],[73,3]], [4,10,12,7,0]),
    antenna: () => {
      kit.leg([[0,0],[19,-4],[33,0]],1.6);
      kit.knot(33,0,2.1);
    },
    plate: () => kit.ball(0,0,10,{ry:19.5}),
    skull: () => kit.ball(0,0,17,{ry:18}),
    eye: () => kit.knot(0,0,4)
  };
  function render(rows, skip=-1) {
    g.fillStyle = '#dceef3';
    g.fillRect(0,0,800,560);
    rows.forEach(([name,x,y,sx,sy,angle], i) => {
      if (i === skip || (skip === 'both' && name === 'wing')) return;
      g.save();
      g.setTransform(4,0,0,4,375,280);
      g.translate(x,y);
      g.rotate(angle*Math.PI/180);
      g.scale(sx,sy);
      draw[name]();
      g.restore();
    });
    return new Uint32Array(g.getImageData(0,0,800,560).data.buffer);
  }
  const equal = (a,b) => a.every((v,i) => v === b[i]);
  if (!equal(render(front,'both'),render(rear,'both'))) throw Error('body changed');
  const plate = document.createElement('canvas');
  plate.width = 800;
  plate.height = 1120;
  const ctx = plate.getContext('2d');
  // Count interior colours only. Edge smoothing can fake extra colours.
  const checks = [front,rear].map((rows,index) => {
    const full = render(rows);
    const counts = rows.map(([name],i) => {
      const removed = render(rows,i);
      const colours = new Map();
      let delta = 0;
      full.forEach((v,j) => {
        if (v === removed[j]) return;
        delta++;
        if ([1,-1,800,-800].every(d => full[j+d] === v))
          colours.set(v,(colours.get(v)||0)+1);
      });
      if (colours.size < 2) throw Error(name+' hidden or flat');
      return [name,delta,...[...colours.values()].sort((a,b)=>b-a)];
    });
    if (!equal(render(rows),full)) throw Error('restore failed');
    ctx.drawImage(canvas,0,index*560);
    ctx.fillStyle = '#233568';
    ctx.font = 'bold 24px Georgia';
    ctx.fillText('Wings on segment '+(index ? 5 : 1),510,index*560+55);
    return counts;
  });
  return {checks,png:plate.toDataURL()};
}
