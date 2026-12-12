for (const section of document.querySelectorAll('[data-pair-replay]')) {
  const control = name => section.querySelector('[data-replay-' + name + ']');
  const arm = control('arm'), scene = control('case'), time = control('time');
  const canvas = control('plot'), reading = control('readout');
  const pen = Pyro.kit(canvas.getContext('2d'));
  fetch(section.dataset.pairReplay).then(response => response.json()).then(data => {
    data.method.forEach(({scene: s}, index) => {
      const gap = (s.gap * 100).toFixed(1), side = s.kick > 0 ? '+' : '−';
      const description = s.kind ? s.kind + (s.side > 0 ? ' +' : ' −') : gap + ' cm, gust ' + side;
      scene.add(new Option('Seed ' + s.seed + ', ' + description, index));
    });
    function render() {
      const row = data[arm.value][Number(scene.value)];
      const step = Number(time.value);
      const frame = row.trace[step];
      // Use the same bounds for all controllers in a matched case.
      const positions = Object.values(data).flatMap(rows => rows[Number(scene.value)].trace.flatMap(step => step.p));
      const bounds = [0,1].map(axis => {
        const values = positions.map(p => p[axis]);
        return [Math.min(...values),Math.max(...values)];
      });
      const scale = Math.min(...bounds.map(([lo,hi],i) => ([480,210][i])/(hi-lo || 1)));
      const project = p => [260 + scale*(p[0]-(bounds[0][0]+bounds[0][1])/2),
                            125 - scale*(p[1]-(bounds[1][0]+bounds[1][1])/2)];
      pen.ground(520,250);
      for (let bird=0; bird<2; bird++) {
        const path = row.trace.slice(0,step+1).map(sample=>project(sample.p[bird]));
        if (path.length>1) pen.line(path,{ends:false,w:1.5});
        const [x,y] = path[path.length-1];
        pen.ball(x,y,5,{seed:12+bird,wash:Pyro.tint(bird?'rust':'sea',0.6)});
        pen.label(String(bird+1),x+8,y);
      }
      const gap = Math.hypot(...frame.p[0].map((x,i)=>x-frame.p[1][i]));
      reading.textContent = frame.t.toFixed(2)+' s · Separation '+(gap*100).toFixed(2)+' cm · Episode '+(row.pass?'passed':'failed');
      if (row.metrics.rejoinTime !== undefined) {
        const m = row.metrics;
        const recovery = m.timeout ? 'Rejoin timed out'
          : row.scene.kick && m.origin === 1 ? 'No outward excursion'
          : 'Rejoin ' + (m.rejoinTime * 1000).toFixed(1) + ' ms';
        reading.textContent += ' · ' + recovery + ' · Closest ' + (m.minimum * 100).toFixed(2) + ' cm';
      }
    }
    [arm,scene,time].forEach(input=>input.addEventListener('input',render));
    render();
  }).catch(()=>{reading.textContent='Recorded flight paths unavailable.';});
}
