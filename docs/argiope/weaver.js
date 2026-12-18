// One spoke per part of the selected experiment, plus the outer frame.
(() => {
  const cv = document.getElementById('weaver');
  const g = cv.getContext('2d'), pen = Pyro.kit(g);
  const x = 420, y = 190;
  const spokes = 18;
  function point(i,r) {
    const t = i * Math.PI*2/spokes + .07;
    return [x+1.35*r*Math.cos(t), y+r*Math.sin(t)];
  }
  function draw(card) {
    pen.ground(cv.width,cv.height,54);
    const count = card ? Number(card.dataset.parts) : 0;
    for (let i=0;i<spokes;i++) {
      pen.thread([x,y],point(i,500),{sag:3,a:.44,w:2});
      for (let r=45;r<390;r+=24) {
        const a=point(i,r), b=point(i+1,r);
        const mid=[(a[0]+b[0]+x*.11)/2.11,(a[1]+b[1]+y*.11)/2.11];
        g.strokeStyle=Pyro.ink(.39); g.lineWidth=1.5;
        g.beginPath(); g.moveTo(...a); g.quadraticCurveTo(...mid,...b); g.stroke();
      }
    }
    for (let i=0;i<count;i++) {
      const p=point(Math.floor(spokes*i/count),141);
      pen.smudge(...p,36,36,{tint:'ember'});
      pen.ball(...p,11,{wash:Pyro.tint('ember',.75)});
    }
    g.save(); g.translate(x,y); g.rotate(.22);
    pen.smudge(9,12,74,95);
    for(const side of [-1,1]) {
      [[46,-66,113,-124],[61,-43,146,-87],[56,42,128,100],[32,75,95,134]].forEach(([a,b,c,d],i)=>{
        const joint=[side*a,b];
        pen.leg([[side*9,i*6-23],joint,[side*c,d]],4,{seed:57+i});
        pen.ball(...joint,5);
      });
    }
    pen.ball(0,23,31,{ry:48,wash:Pyro.tint('ochre',.48)});
    for(let i=-1;i<4;i++) {
      const w=29-Math.abs(i-1)*4;
      pen.line([[-w,i*14+10],[-5,i*14+14],[w,i*14+8]],{w:6,a:.85,seed:81+i});
    }
    pen.ball(0,-29,19,{wash:Pyro.tint('ember',.45)});
    for (const a of [-9,-3,3,9]) pen.knot(a,-38,3);
    g.restore();
  }
  const cards=[...document.querySelectorAll('[data-parts]')];
  for (const card of cards) {
    for(const event of ['focus','mouseenter']) card.addEventListener(event,()=>draw(card));
  }
  document.getElementById('find').addEventListener('filtered',()=>draw(cards.find(c=>!c.hidden)));
  draw(cards.find(c=>!c.hidden));
})();
