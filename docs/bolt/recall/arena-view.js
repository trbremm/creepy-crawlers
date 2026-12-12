import { patch, stoneRadius } from './course.js';
import { targetTolerance } from './target.js';

export function arenaView(canvas, arena) {
  const width = canvas.width, height = canvas.height;
  const scale = width / arena.width;
  const ctx = canvas.getContext('2d');
  const pen = Pyro.kit(ctx);
  const point = ([x, y]) => [x * scale, y * scale];
  const sphereRadius = arena.radius * scale;
  const beaconRadius = targetTolerance * scale;
  const wash = Pyro.tint('moss', .24), ghostInk = Pyro.tint('ash', .87);

  // The floor is static. Bake the wood grain and hatch marks once.
  const floor = document.createElement('canvas');
  floor.width = width;
  floor.height = height;
  const ground = floor.getContext('2d');
  const engraving = Pyro.kit(ground);
  engraving.ground(width, height, 4);
  engraving.grid(8, 8, width - 16, height - 16, scale / 4, { a: .21, w: 1 });
  const [x, y] = point([patch.x, patch.y]);
  const rx = patch.rx * scale, ry = patch.ry * scale;
  ground.save();
  ground.beginPath();
  ground.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  ground.clip();
  ground.fillStyle = Pyro.tint('sea', .12);
  ground.fillRect(x - rx, y - ry, 2 * rx, 2 * ry);
  engraving.hatch(x - rx, y - ry, 2 * rx, 2 * ry, {
    gap: 9, ang: -.86, seed: 11, col: Pyro.tint('sea', .46), w: 1.15,
  });
  ground.restore();
  engraving.circle(x, y, rx, { ry, seed: 19, col: Pyro.tint('sea', .58), w: 1.3 });
  engraving.line([[5, 5], [width - 5, 5], [width - 5, height - 5], [5, height - 5]], {
    close: true, a: .36, w: 1.6, seed: 24,
  });

  function beacon(goal, order, pilots) {
    const [x, y] = point(goal);
    const active = pilots.some(pilot => pilot.index === order);
    const cleared = pilots.every(pilot => pilot.index > order);
    const tone = cleared ? 'moss' : 'ember';
    if (active) pen.smudge(x, y, 19, 19, { tint: tone, a: .4 });
    pen.circle(x, y, beaconRadius, {
      seed: 23 + order, col: active ? Pyro.tint(tone, .94) : Pyro.ink(.7), w: active ? 2.5 : 1.6,
    });
    if (cleared) pen.knot(x, y, 2.7);
    const below = y < 36;
    const labelX = Math.max(12, Math.min(width - 12, x));
    pen.label(String(order + 1), labelX, below ? y + 22 : y - 10, {
      align: 'center', bold: active, size: 17,
    });
  }

  return (pilots, course, cells, sound) => {
    ctx.drawImage(floor, 0, 0);
    if(cells){
      ctx.save();
      for(const cell of cells.values()){
        const [x,y]=point(cell.center), w=cell.size*scale;
        const blocked=cell.signal>.3;
        ctx.fillStyle=blocked?'rgba(181,59,22,.44)':'rgba(38,113,73,'+(.16+.27*cell.coverage)+')';
        ctx.fillRect(x-w/2,y-w/2,w,w);
        ctx.strokeStyle=blocked?'#9a3218':'rgba(28,85,58,.65)';
        ctx.lineWidth=blocked?2:1;
        ctx.strokeRect(x-w/2,y-w/2,w,w);
      }
      ctx.restore();
    }
    for (let i = 1; i < course.length; i++) {
      pen.thread(point(course[i - 1]), point(course[i]), { seed: i, a: .32, w: 1.3 });
    }
    for(const center of pilots[0].stones){
      const [x,y]=point(center), r=stoneRadius*scale;
      pen.smudge(x+3,y+6,r*1.3,r,{a:.42});
      // A dark, faceted rock with a scored face, distinct from both pilots.
      ctx.save();
      ctx.translate(x,y);
      ctx.rotate(.28*Math.sin(x+y));
      ctx.scale(r,r);
      ctx.beginPath();
      for(const [u,v] of [[-.94,-.35],[-.5,-.88],[.24,-.96],[.87,-.47],[.98,.24],[.48,.88],[-.36,.94],[-.9,.45]])ctx.lineTo(u,v);
      ctx.closePath();
      ctx.fillStyle='#755443'; ctx.fill();
      ctx.strokeStyle='#402b20'; ctx.lineWidth=.09; ctx.stroke();
      ctx.clip();
      ctx.fillStyle='#b1906b';
      ctx.beginPath(); ctx.moveTo(-1,-1);ctx.lineTo(.9,-1);ctx.lineTo(.39,.1);
      ctx.lineTo(-.56,.33);ctx.lineTo(-1,-.15);ctx.fill();
      ctx.strokeStyle='rgba(46,27,17,.56)';ctx.lineWidth=.04;
      for(let u=-2;u<2;u+=.18){
        ctx.beginPath();ctx.moveTo(u,.26);ctx.lineTo(u-.62,1);ctx.stroke();
      }
      ctx.restore();
    }
    if(cells)for(const cell of cells.values()){
      if(cell.signal<=.3)continue;
      const [x,y]=point(cell.center);
      pen.circle(x,y,5,{col:'#a43b1c',seed:21,w:3});
    }
    if(sound){
      for(const sample of sound.places){
        const [u,v]=point(sample.center);
        const r=2+Math.min(4,Math.abs(sample.cycles)*1.6);
        pen.ball(u,v,r,{fill:sample.cycles>=0?'#377687':'#aac7c9',w:.7,n:3});
      }
      const [x,y]=point(sound.source);
      for(const radius of [10,17,25])pen.circle(x,y,radius,{col:'#aa4a16',a:.7,w:1.6});
      pen.ball(x,y,5,{fill:'#d37628'});
    }
    const mark=pilots[0].selfMemory?.last;
    if(mark){
      const [x,y]=point(mark.pos);
      for(const size of [5,10,15])pen.circle(x,y,size*(.7+.5*mark.strength),
        {col:'#236680',seed:22+size,w:pilots[0].easing?2.6:1.6});
    }
    if(pilots[0].retreat){
      const [x,y]=point(pilots[0].retreat);
      pen.circle(x,y,6,{col:'#a43b1c',seed:25,w:2});
    }
    if(pilots[0].detour){
      const [x,y]=point(pilots[0].detour);
      pen.circle(x,y,7,{col:Pyro.tint('moss',.95),seed:17,w:2});
    }
    course.forEach((goal, i) => beacon(goal, i, pilots));
    pilots.forEach((pilot, i) => {
      const [x, y] = point(pilot.ball.pos);
      const points = pilot.path.slice(-96).map(point);
      const ghost = i === 1;
      pen.trail([...points, [x, y]], { tint: ghost ? 'ash' : 'moss', w: ghost ? 2.5 : 3.8, a: .81 });
    });

    pilots.forEach((pilot, i) => {
      const [x, y] = point(pilot.ball.pos);
      const ghost = i === 1;
      const r = sphereRadius;
      if(!ghost && pilot.midroll?.cooldown>0){
        pen.circle(x,y,r+7+(18-pilot.midroll.cooldown)*.8,
          {col:Pyro.tint('moss',pilot.midroll.cooldown/18),seed:11,w:2});
      }
      if (ghost) {
        pen.circle(x, y, r + 4, { col: ghostInk, seed: 13, w: 2.1 });
      } else {
        pen.smudge(x + 2, y + 7, r * 1.5, r * .8, { a: .34 });
        pen.ball(x, y, r, { wash, seed: 6, w: 2.45, sa: .61 });
      }
      const dx = Math.cos(pilot.ball.th), dy = Math.sin(pilot.ball.th);
      const start = ghost ? r + 4 : r * .32;
      const end = r + (ghost ? 11 : 10);
      pen.arrow(x + dx * start, y + dy * start, x + dx * end, y + dy * end, {
        col: ghost ? ghostInk : Pyro.ink(.9), head: ghost ? 4.5 : 6, w: ghost ? 1.65 : 2.2, seed: 9,
      });
    });
  };
}
